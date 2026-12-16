import test from "node:test";
import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import { streamIsoParts } from "./iso-engine.mjs";

const tag = "v13.4.8.1.18-release-2026-12-14";
const filepart = (n) => `SunshineOS_13.4.8.1.18_Release_2026-12-14.iso.part${String(n).padStart(2, "0")}`;
const asset = (name) => `https://github.com/tak0dan/SunshineOS/releases/download/${tag}/${name}`;
const bytes = (...values) => new Uint8Array(values);
function response(data, status = 200) {
  return { ok: status >= 200 && status < 300, status, body: new ReadableStream({
    start(controller) { for (const chunk of data) controller.enqueue(chunk); controller.close(); },
  }) };
}
function setup(parts, answers) {
  const written = [];
  const progress = [];
  const release = {
    tag,
    sha256: createHash("sha256").update(Buffer.concat(parts.flatMap(([, chunks]) => chunks.map((chunk) => Buffer.from(chunk))))).digest("hex"),
    parts: parts.map(([name, data]) => ({ url: asset(name), size: data.reduce((n, c) => n + c.length, 0) })),
  };
  const fetchImpl = async (url, options) => {
    assert.equal(options.mode, "cors");
    assert.equal(options.cache, "no-store");
    return answers ? answers(url) : response(parts.find(([name]) => url.endsWith(name))[1]);
  };
  const writer = {
    async write(chunk) { written.push(...chunk); },
    async close() { this.closed = true; },
    async abort(error) { this.aborted = error; },
  };
  return { release, fetchImpl, writer, written, progress, onProgress: (item) => progress.push(item) };
}

test("streams multiple parts in order, reports progress, and closes the file", async () => {
  const s = setup([[filepart(1), [bytes(1, 2), bytes(3)]], [filepart(2), [bytes(4, 5)]]]);
  const result = await streamIsoParts(s.release, s);
  assert.deepEqual(s.written, [1, 2, 3, 4, 5]);
  assert.equal(s.writer.closed, true);
  assert.deepEqual(result, { loaded: 5, total: 5, sha256: s.release.sha256 });
  assert.equal(s.progress.at(-1).loaded, 5);
  assert.equal(s.writer.aborted, undefined);
});

test("rejects missing parts before requesting or writing", async () => {
  const s = setup([]); s.release.parts = [];
  await assert.rejects(streamIsoParts(s.release, s), /does not have downloadable parts/);
  assert.deepEqual(s.written, []);
});

test("rejects missing or malformed SHA-256 metadata before requesting a part", async () => {
  for (const digest of [undefined, "abc", "g".repeat(64)]) {
    const s = setup([[filepart(1), [bytes(1)]]]);
    s.release.sha256 = digest;
    let called = false;
    s.fetchImpl = async () => { called = true; };
    await assert.rejects(streamIsoParts(s.release, s), /valid SHA-256 checksum/);
    assert.equal(called, false);
  }
});

test("rejects a same-size payload with the wrong SHA-256 and aborts the partial file", async () => {
  const s = setup([[filepart(1), [bytes(1, 2, 3)]]]);
  s.release.sha256 = "0".repeat(64);
  await assert.rejects(streamIsoParts(s.release, s), /failed SHA-256 verification/);
  assert.equal(s.writer.closed, undefined);
  assert.match(s.writer.aborted.message, /failed SHA-256/);
});

test("rejects malformed, zero, unsafe, and mismatched part metadata", async (t) => {
  const cases = [
    [null, /invalid download metadata/],
    [{ url: asset(filepart(1)), size: 0 }, /invalid download metadata/],
    [{ url: asset(filepart(1)), size: Number.MAX_SAFE_INTEGER + 1 }, /invalid download metadata/],
    [{ url: "https://attacker.example/a.iso.part01", size: 1 }, /not a trusted/],
    [{ url: `https://github.com/attacker/SunshineOS/releases/download/${tag}/${filepart(1)}`, size: 1 }, /not a trusted/],
    [{ url: `https://github.com/tak0dan/SunshineOS/releases/download/other/${filepart(1)}`, size: 1 }, /not a trusted/],
    [{ url: asset("other%2F" + filepart(1)), size: 1 }, /not a trusted/],
  ];
  for (const [part, pattern] of cases) await t.test(String(part?.url), async () => {
    const s = setup([]); s.release.parts = [part];
    let called = false; s.fetchImpl = async () => { called = true; };
    await assert.rejects(streamIsoParts(s.release, s), pattern);
    assert.equal(called, false);
  });
});

test("reports cross-origin/network blocks with script fallback", async () => {
  const s = setup([[filepart(1), [bytes(1)]]], async () => { throw new TypeError("Failed to fetch"); });
  await assert.rejects(streamIsoParts(s.release, s), /cross-origin access was blocked.*download script/);
  assert.deepEqual(s.written, []);
  assert.equal(s.writer.closed, undefined);
  assert.match(s.writer.aborted.message, /cross-origin access was blocked/);
});

test("rejects HTTP errors, missing streams, truncated data, and oversized data", async (t) => {
  const cases = [
    [() => response([], 404), /HTTP 404/],
    [async () => ({ ok: true, status: 200 }), /HTTP 200/],
    [() => response([bytes(1)]), /wrong size/],
    [() => response([bytes(1, 2, 3)]), /larger than expected/],
  ];
  for (const [answer, pattern] of cases) await t.test(pattern.source, async () => {
    const s = setup([[filepart(1), [bytes(1, 2)]]], answer);
    await assert.rejects(streamIsoParts(s.release, s), pattern);
    assert.equal(s.writer.closed, undefined);
    assert.ok(s.writer.aborted);
  });
});

test("cancels the active response stream and aborts the output writer", async () => {
  const s = setup([[filepart(1), [bytes(1, 2)]]]);
  const controller = new AbortController();
  s.fetchImpl = async (_url, { signal }) => {
    assert.equal(signal, controller.signal);
    return { ok: true, status: 200, body: new ReadableStream({ start(c) {
      c.enqueue(bytes(1));
      setTimeout(() => controller.abort(new DOMException("Canceled", "AbortError")), 0);
    } }) };
  };
  await assert.rejects(streamIsoParts(s.release, { ...s, signal: controller.signal }), { name: "AbortError" });
  assert.equal(s.writer.closed, undefined);
  assert.equal(s.writer.aborted.name, "AbortError");
});

test("seeded randomized hostile URLs never reach fetch", async () => {
  let seed = 0x5eed1234;
  const random = () => { seed = (1664525 * seed + 1013904223) >>> 0; return seed; };
  for (let i = 0; i < 250; i++) {
    const s = setup([]);
    const host = ["attacker.example", "github.com.evil.test", "github.com", ""] [random() % 4];
    const owner = ["tak0dan", "attacker", "%2e%2e"] [random() % 3];
    s.release.parts = [{ url: `https://${host}/${owner}/SunshineOS/releases/download/${tag}/f${random()}.iso.part01`, size: 1 }];
    let called = false; s.fetchImpl = async () => { called = true; };
    await assert.rejects(streamIsoParts(s.release, s));
    assert.equal(called, false, `hostile URL #${i}`);
  }
});
