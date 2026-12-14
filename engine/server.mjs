import http from 'node:http';
import path from 'node:path';
import { createReadStream } from 'node:fs';
import { stat } from 'node:fs/promises';
import { pipeline } from 'node:stream/promises';
import { Readable } from 'node:stream';
import { pathToFileURL } from 'node:url';

const tagPattern = /^v[0-9]+(?:\.[0-9]+){2,}(?:-[a-zA-Z0-9.-]+)?$/;
const filePattern = /^SunshineOS(?:-[A-Za-z]+)?_[0-9.]+_(?:Release|Beta|Testing)_\d{4}-\d{2}-\d{2}\.iso\.part(?:0*[1-9][0-9]*)$/;

const mimeTypes = new Map([
  ['.css', 'text/css; charset=utf-8'], ['.html', 'text/html; charset=utf-8'],
  ['.ico', 'image/x-icon'], ['.jpeg', 'image/jpeg'], ['.jpg', 'image/jpeg'],
  ['.js', 'text/javascript; charset=utf-8'], ['.json', 'application/json; charset=utf-8'],
  ['.md', 'text/markdown; charset=utf-8'], ['.png', 'image/png'], ['.sh', 'text/plain; charset=utf-8'],
  ['.svg', 'image/svg+xml'], ['.txt', 'text/plain; charset=utf-8'], ['.webp', 'image/webp'],
  ['.woff2', 'font/woff2'],
]);

function sendText(res, status, message, headers = {}) {
  res.writeHead(status, { 'Content-Type': 'text/plain; charset=utf-8', 'X-Content-Type-Options': 'nosniff', ...headers });
  res.end(message);
}

export function createServer({
  fetchImpl = fetch,
  siteRoot = process.env.SITE_ROOT || process.cwd(),
} = {}) {
  const root = path.resolve(siteRoot);
  return http.createServer(async (req, res) => {
  const pathname = (() => {
    try { return decodeURIComponent(new URL(req.url, 'http://localhost').pathname); }
    catch { return null; }
  })();
  if (!pathname) { sendText(res, 400, 'Bad path'); return; }

  if (!pathname.startsWith('/iso-engine/')) {
    if (req.method !== 'GET' && req.method !== 'HEAD') {
      sendText(res, 405, 'Method not allowed', { Allow: 'GET, HEAD' });
      return;
    }
    const relative = pathname === '/' ? 'index.html' : pathname.slice(1);
    let file = path.resolve(root, relative);
    if (file !== root && !file.startsWith(root + path.sep)) { sendText(res, 404, 'Not found'); return; }
    try {
      let info = await stat(file);
      if (info.isDirectory()) { file = path.join(file, 'index.html'); info = await stat(file); }
      if (!info.isFile()) { sendText(res, 404, 'Not found'); return; }
      const extension = path.extname(file).toLowerCase();
      res.writeHead(200, {
        'Content-Type': mimeTypes.get(extension) || 'application/octet-stream',
        'Content-Length': info.size,
        'X-Content-Type-Options': 'nosniff',
        'Referrer-Policy': 'strict-origin-when-cross-origin',
        'Cache-Control': path.basename(file) === 'release.json' ? 'no-cache' : 'public, max-age=300',
      });
      if (req.method === 'HEAD') { res.end(); return; }
      await pipeline(createReadStream(file), res);
    } catch (error) {
      if (!res.headersSent) sendText(res, 404, 'Not found');
    }
    return;
  }

  if (req.method !== 'GET' && req.method !== 'HEAD') {
    sendText(res, 405, 'Method not allowed', { Allow: 'GET, HEAD' });
    return;
  }

  const enginePath = pathname.slice('/iso-engine'.length);
  if (enginePath === '/health' && req.method === 'GET') {
    res.writeHead(200, { 'Content-Type': 'application/json', 'Cache-Control': 'no-store' }).end('{"status":"ok"}');
    return;
  }
  const match = enginePath.match(/^\/([^/]+)\/([^/]+)$/);
  if (!match || !tagPattern.test(match[1]) || !filePattern.test(match[2])) {
    sendText(res, 404, 'Unknown release part');
    return;
  }

  const upstreamUrl = `https://github.com/tak0dan/SunshineOS/releases/download/${encodeURIComponent(match[1])}/${encodeURIComponent(match[2])}`;
  const headers = { 'User-Agent': 'SunshineOS-in-page-download-engine/1.0' };
  if (req.headers.range) headers.Range = req.headers.range;
  try {
    const upstream = await fetchImpl(upstreamUrl, { method: req.method, headers, redirect: 'follow', signal: AbortSignal.timeout(60 * 60 * 1000) });
    const passHeaders = new Headers();
    for (const name of ['accept-ranges', 'content-length', 'content-range', 'content-type', 'last-modified', 'etag']) {
      const value = upstream.headers.get(name);
      if (value) passHeaders.set(name, value);
    }
    passHeaders.set('Cache-Control', 'no-store');
    res.writeHead(upstream.status, Object.fromEntries(passHeaders));
    if (req.method === 'HEAD' || !upstream.body) { res.end(); return; }
    await pipeline(Readable.fromWeb(upstream.body), res);
  } catch (error) {
    if (!res.headersSent) res.writeHead(502, { 'Content-Type': 'text/plain; charset=utf-8' });
    if (!res.destroyed) res.end('Release source unavailable');
    console.error('release source request failed:', error.message);
  }
  });
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  const port = Number(process.env.PORT || 8080);
  createServer().listen(port, '0.0.0.0', () => console.log(`SunshineOS site and browser download source listening on ${port}`));
}
