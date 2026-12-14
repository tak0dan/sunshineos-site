import assert from 'node:assert/strict';
import { once } from 'node:events';
import test, { afterEach } from 'node:test';
import { createServer } from './server.mjs';

const validPath = '/iso-engine/v13.4.8.1.18-release-2026-12-14/SunshineOS_13.4.8.1.18_Release_2026-12-14.iso.part01';
const body = Buffer.from('ISO-part-data');
const servers = new Set();

async function listen(options = {}) {
  const server = createServer(options);
  servers.add(server);
  server.listen(0, '127.0.0.1');
  await once(server, 'listening');
  return `http://127.0.0.1:${server.address().port}`;
}

afterEach(async () => {
  await Promise.all([...servers].map((server) => new Promise((resolve) => server.close(resolve))));
  servers.clear();
});

test('health endpoint is no-store JSON and does not contact the release host', async () => {
  let upstreamCalls = 0;
  const base = await listen({ fetchImpl: async () => { upstreamCalls++; throw new Error('unexpected upstream'); } });
  const response = await fetch(`${base}/iso-engine/health`);
  assert.equal(response.status, 200);
  assert.deepEqual(await response.json(), { status: 'ok' });
  assert.equal(response.headers.get('cache-control'), 'no-store');
  assert.equal(upstreamCalls, 0);
});

test('one Node site process serves the page, release metadata, and the engine health route', async () => {
  const base = await listen({ siteRoot: new URL('..', import.meta.url).pathname });
  const page = await fetch(`${base}/`);
  assert.equal(page.status, 200);
  assert.match(page.headers.get('content-type'), /text\/html/);
  assert.match(await page.text(), /Download with in-page engine/);

  const metadata = await fetch(`${base}/release.json`);
  assert.equal(metadata.status, 200);
  assert.match(metadata.headers.get('content-type'), /application\/json/);
  assert.equal(metadata.headers.get('cache-control'), 'no-cache');

  const health = await fetch(`${base}/iso-engine/health`);
  assert.equal(health.status, 200);
  assert.deepEqual(await health.json(), { status: 'ok' });
});

test('static serving rejects traversal, missing files, and unsupported methods', async () => {
  const base = await listen({ siteRoot: new URL('..', import.meta.url).pathname });
  for (const path of ['/%2e%2e/etc/passwd', '/missing-file']) {
    assert.equal((await fetch(`${base}${path}`)).status, 404, path);
  }
  const post = await fetch(`${base}/`, { method: 'POST' });
  assert.equal(post.status, 405);
  assert.equal(post.headers.get('allow'), 'GET, HEAD');
});

test('valid part streams bytes and forwards only the range request', async () => {
  let request;
  const base = await listen({ fetchImpl: async (url, options) => {
    request = { url, options };
    return new Response(body, { status: 206, headers: {
      'content-type': 'application/octet-stream', 'content-length': String(body.length),
      'content-range': `bytes 0-${body.length - 1}/${body.length}`, 'accept-ranges': 'bytes',
      'set-cookie': 'must-not-forward=1',
    } });
  } });
  const response = await fetch(`${base}${validPath}`, { headers: { Range: 'bytes=0-4' } });
  assert.equal(response.status, 206);
  assert.deepEqual(Buffer.from(await response.arrayBuffer()), body);
  assert.equal(request.options.method, 'GET');
  assert.equal(request.options.headers.Range, 'bytes=0-4');
  assert.equal(request.options.redirect, 'follow');
  assert.match(request.url, /releases\/download\/v13\.4\.8\.1\.18-release-2026-12-14\//);
  assert.equal(response.headers.get('accept-ranges'), 'bytes');
  assert.equal(response.headers.get('set-cookie'), null);
});

test('HEAD reaches upstream without returning a body', async () => {
  let method;
  const base = await listen({ fetchImpl: async (_url, options) => {
    method = options.method;
    return new Response(null, { status: 200, headers: { 'content-length': '13' } });
  } });
  const response = await fetch(`${base}${validPath}`, { method: 'HEAD' });
  assert.equal(response.status, 200);
  assert.equal(method, 'HEAD');
  assert.equal(await response.text(), '');
  assert.equal(response.headers.get('content-length'), '13');
});

test('invalid methods and malformed or unsafe paths are rejected before upstream access', async () => {
  let upstreamCalls = 0;
  const base = await listen({ fetchImpl: async () => { upstreamCalls++; return new Response(body); } });
  const wrongMethod = await fetch(`${base}${validPath}`, { method: 'POST' });
  assert.equal(wrongMethod.status, 405);
  assert.equal(wrongMethod.headers.get('allow'), 'GET, HEAD');
  assert.equal((await fetch(`${base}${validPath}`, { method: 'OPTIONS' })).status, 405);

  for (const path of [
    '/iso-engine/not-a-tag/SunshineOS_13.4.8.1.18_Release_2026-12-14.iso.part01',
    '/iso-engine/v13.4.8.1.18-release-2026-12-14/../../etc/passwd',
    '/iso-engine/v13.4.8.1.18-release-2026-12-14/SunshineOS_13.4.8.1.18_Release_2026-12-14.iso.part0',
    '/iso-engine/v13.4.8.1.18-release-2026-12-14%2Fother/SunshineOS_13.4.8.1.18_Release_2026-12-14.iso.part01',
  ]) {
    const response = await fetch(`${base}${path}`);
    assert.equal(response.status, 404, path);
  }
  assert.equal(upstreamCalls, 0);
});

test('query parameters cannot change the validated upstream release path', async () => {
  let upstreamUrl;
  const base = await listen({ fetchImpl: async (url) => { upstreamUrl = url; return new Response(body); } });
  const response = await fetch(`${base}${validPath}?url=https://attacker.example`);
  assert.equal(response.status, 200);
  assert.match(upstreamUrl, /github\.com\/tak0dan\/SunshineOS\/releases\/download\//);
  assert.doesNotMatch(upstreamUrl, /attacker\.example/);
});

test('seeded randomized invalid tags and filenames never reach GitHub', async () => {
  let upstreamCalls = 0;
  const base = await listen({ fetchImpl: async () => { upstreamCalls++; return new Response(body); } });
  let state = 0x5eed1234;
  const random = () => ((state = (Math.imul(state, 1664525) + 1013904223) >>> 0) / 0x100000000);
  const alphabet = 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_./%';
  for (let i = 0; i < 80; i++) {
    const token = () => Array.from({ length: 1 + Math.floor(random() * 48) }, () => alphabet[Math.floor(random() * alphabet.length)]).join('');
    const response = await fetch(`${base}/${token()}/${token()}`);
    assert.ok(response.status === 400 || response.status === 404, `random negative case ${i}: ${response.status}`);
  }
  assert.equal(upstreamCalls, 0);
});

test('upstream HTTP errors are passed through and network failures become 502', async () => {
  const base = await listen({ fetchImpl: async (url) => {
    if (url.includes('.part02')) return new Response('missing part', { status: 404 });
    throw new Error('network unavailable');
  } });
  const missing = await fetch(`${base}/iso-engine/v13.4.8.1.18-release-2026-12-14/SunshineOS_13.4.8.1.18_Release_2026-12-14.iso.part02`);
  assert.equal(missing.status, 404);
  assert.equal(await missing.text(), 'missing part');
  const failed = await fetch(`${base}${validPath}`);
  assert.equal(failed.status, 502);
  assert.equal(await failed.text(), 'Release source unavailable');
});
