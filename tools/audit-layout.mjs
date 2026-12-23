// Headless Chrome audit of every page in every language at five widths: horizontal overflow, elements sticking out of the viewport,
// controls smaller than 44x44 CSS px (switcher and menu included), script errors, <html lang>. Needs Node 20+ (with --experimental-websocket; built in from 22) and Chrome.
// usage: node --experimental-websocket tools/audit-layout.mjs [--shots DIR] [--chrome PATH] [--langs en,uk,es,fr] [--widths 360,390,768,1280,1920]
import { spawn } from "node:child_process";
import { createServer } from "node:http";
import { readFileSync, existsSync, mkdirSync, writeFileSync, mkdtempSync, rmSync } from "node:fs";
import { join, extname, resolve, dirname } from "node:path";
import { tmpdir } from "node:os";
import { fileURLToPath } from "node:url";

const root = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const arg = (n, d) => { const i = process.argv.indexOf("--" + n); return i > 0 ? process.argv[i + 1] : d; };
const chromePath = arg("chrome", "/usr/bin/google-chrome-stable");
const shots = arg("shots", "");
const langs = arg("langs", "en,uk,es,fr").split(",");
const widths = arg("widths", "360,390,768,1280,1920").split(",").map(Number);
const pages = ["", "suns/", "editions/", "systemd/"];
const mime = { ".html": "text/html", ".json": "application/json", ".js": "text/javascript", ".css": "text/css", ".png": "image/png", ".jpg": "image/jpeg", ".woff2": "font/woff2", ".svg": "image/svg+xml" };

const server = createServer((req, res) => {
  let p = decodeURIComponent(req.url.split("?")[0]); if (p.endsWith("/")) p += "index.html";
  const f = join(root, p);
  if (!f.startsWith(root) || !existsSync(f)) { res.writeHead(404); return res.end(); }
  res.writeHead(200, { "content-type": mime[extname(f)] || "application/octet-stream" }); res.end(readFileSync(f));
}).listen(0, "127.0.0.1");
await new Promise(r => server.once("listening", r));
const base = "http://127.0.0.1:" + server.address().port + "/";

const prof = mkdtempSync(join(tmpdir(), "audit-chrome-"));
const chrome = spawn(chromePath, ["--headless=new", "--disable-gpu", "--no-sandbox", "--remote-debugging-port=0", "--user-data-dir=" + prof, "--hide-scrollbars", "about:blank"], { stdio: ["ignore", "ignore", "pipe"] });
const wsUrl = await new Promise((res, rej) => { let b = ""; const t = setTimeout(() => rej(new Error("chrome did not start")), 20000);
  chrome.stderr.on("data", d => { b += d; const m = b.match(/ws:\/\/[^\s]+/); if (m) { clearTimeout(t); res(m[0]); } }); });
const ws = new WebSocket(wsUrl); await new Promise(r => ws.onopen = r);
let id = 0; const pend = new Map(); const events = [];
ws.onmessage = e => { const m = JSON.parse(e.data); if (m.id && pend.has(m.id)) { pend.get(m.id)(m); pend.delete(m.id); } else if (m.method) events.push(m); };
const send = (method, params = {}, sessionId) => new Promise(r => { const i = ++id; pend.set(i, r); ws.send(JSON.stringify({ id: i, method, params, sessionId })); });
const { result: { targetId } } = await send("Target.createTarget", { url: "about:blank" });
const { result: { sessionId } } = await send("Target.attachToTarget", { targetId, flatten: true });
const S = (m, p) => send(m, p, sessionId);
await S("Page.enable"); await S("Runtime.enable");

const AUDIT = `(() => {
  const vw = innerWidth, out = { lang: document.documentElement.lang, title: document.title, sw: document.documentElement.scrollWidth, vw, over: [], small: [] };
  const sel = el => el.tagName.toLowerCase() + (el.id ? "#" + el.id : "") + (el.className && typeof el.className === "string" ? "." + el.className.trim().split(/\\s+/).slice(0, 2).join(".") : "");
  const scrollable = el => { for (let p = el; p && p !== document.body; p = p.parentElement) { const o = getComputedStyle(p).overflowX; if ((o === "auto" || o === "scroll" || o === "hidden") && p !== el) return true; } return false; };
  for (const el of document.querySelectorAll("body *")) {
    const cs = getComputedStyle(el); if (cs.display === "none" || cs.visibility === "hidden" || el.closest("[hidden]")) continue;
    const r = el.getBoundingClientRect(); if (!r.width || !r.height) continue;
    if (r.right > vw + 1 && !scrollable(el) && cs.position !== "fixed" && !el.closest("svg,canvas,.term2,pre")) out.over.push(sel(el) + " right=" + Math.round(r.right));
  }
  const ctl = document.querySelectorAll("header a, header button, #menu a, #menu button, .btn, footer a.fl, footer a.brand, .langs a, .back, button, select, summary");
  for (const el of ctl) {
    const cs = getComputedStyle(el); if (cs.display === "none" || cs.visibility === "hidden" || el.closest("[hidden]") || el.closest("#menu:not(.open)") && !window.__menuOpen) continue;
    const r = el.getBoundingClientRect(); if (!r.width || !r.height) continue;
    if (r.width < 43.5 || r.height < 43.5) out.small.push(sel(el) + " " + Math.round(r.width) + "x" + Math.round(r.height) + " '" + (el.textContent || "").trim().slice(0, 18) + "'");
  }
  return out;
})()`;

const results = []; const errors = [];
for (const lang of langs) for (const pg of pages) for (const w of widths) {
  const url = base + (lang === "en" ? "" : lang + "/") + pg;
  events.length = 0;
  await S("Emulation.setDeviceMetricsOverride", { width: w, height: w < 700 ? 800 : 900, deviceScaleFactor: 1, mobile: w < 700 });
  await S("Page.navigate", { url });
  await new Promise(r => setTimeout(r, w === widths[0] ? 1800 : 1200));
  const run = async (expr) => { const r = await S("Runtime.evaluate", { expression: expr, returnByValue: true }); return r.result.result.value; };
  let menu = null;
  if (w < 1024) { await run("window.__menuOpen=true;var b=document.getElementById('menub');if(b&&!document.getElementById('menu').classList.contains('open'))b.click();0"); await new Promise(r => setTimeout(r, 150)); }
  const a = await run(AUDIT);
  const exc = events.filter(e => e.method === "Runtime.exceptionThrown").map(e => e.params.exceptionDetails.exception?.description || e.params.exceptionDetails.text).slice(0, 2);
  results.push({ lang, pg, w, expect: lang, ...a, exc });
  if (shots && pg === "" && (w === 390 || w === 1920) && (lang === "es" || lang === "fr")) {
    await run("(function(){var b=document.getElementById('menu');if(b)b.classList.remove('open');window.__menuOpen=false;document.querySelectorAll('.rv').forEach(function(e){e.classList.add('in','on','vis')});window.scrollTo(0,0);0})()");
    const m = await S("Page.getLayoutMetrics"); const h = Math.min(Math.ceil(m.result.cssContentSize.height), w < 700 ? 9000 : 6000);
    const s = await S("Page.captureScreenshot", { format: "png", captureBeyondViewport: true, clip: { x: 0, y: 0, width: w, height: h, scale: 1 } });
    mkdirSync(shots, { recursive: true }); writeFileSync(join(shots, `${lang}-${w}.png`), Buffer.from(s.result.data, "base64"));
  }
}
// remembered choice: after an explicit pick the other language pages redirect; without it nothing does (crawlers)
{
  const run = async (expr) => (await S("Runtime.evaluate", { expression: expr, returnByValue: true })).result.result.value;
  const go = async (u) => { await S("Page.navigate", { url: u }); await new Promise(r => setTimeout(r, 1000)); };
  await go(base + "es/suns/"); await run("localStorage.removeItem('sunshine-lang');0"); await go(base + "es/suns/");
  const stay = await run("location.pathname");
  await run("document.querySelector('.langs a[data-l=fr]').click();0"); await new Promise(r => setTimeout(r, 800));
  const saved = await run("localStorage.getItem('sunshine-lang')");
  await go(base + "suns/"); const redirected = await run("location.pathname");
  await run("localStorage.removeItem('sunshine-lang');0");
  const ok = stay === "/es/suns/" && saved === "fr" && redirected === "/fr/suns/";
  console.log((ok ? "OK   " : "FAIL ") + `language memory: no choice stays on ${stay}; click stores "${saved}"; /suns/ then goes to ${redirected}`);
  if (!ok) results.push({ lang: "en", pg: "memory", w: 0, sw: 0, vw: 0, over: [], small: ["language memory failed"], exc: [], expect: "en" });
}
let bad = 0;
for (const r of results) {
  const probs = [];
  if (r.lang !== r.expect) probs.push("<html lang=" + r.lang + ">");
  if (r.sw > r.vw + 1) probs.push("page scrolls sideways (" + r.sw + ">" + r.vw + ")");
  if (r.over.length) probs.push("sticks out: " + [...new Set(r.over)].slice(0, 4).join("; "));
  if (r.small.length) probs.push("small controls: " + [...new Set(r.small)].slice(0, 5).join("; "));
  if (r.exc.length) probs.push("script error: " + r.exc.join(" | "));
  if (probs.length) { bad++; console.log(`FAIL ${r.lang}/${r.pg || "(home)"} @${r.w}: ` + probs.join(" || ")); }
}
console.log(`audited ${results.length} page views (${langs.join(",")} x ${pages.length} pages x ${widths.join("/")}), ${bad} with problems`);
ws.close(); chrome.kill(); server.close(); try { rmSync(prof, { recursive: true, force: true }); } catch (e) {}
process.exit(bad ? 1 : 0);
