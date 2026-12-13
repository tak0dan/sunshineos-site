import http from 'node:http';
import { pipeline } from 'node:stream/promises';
import { Readable } from 'node:stream';

const port = Number(process.env.PORT || 3000);
const allowedOrigin = process.env.ALLOWED_ORIGIN || '';
const tagPattern = /^v[0-9]+(?:\.[0-9]+){2,}(?:-[a-zA-Z0-9.-]+)?$/;
const filePattern = /^SunshineOS(?:-[A-Za-z]+)?_[0-9.]+_(?:Release|Beta|Testing)_\d{4}-\d{2}-\d{2}\.iso\.part(?:0*[1-9][0-9]*)$/;

const server = http.createServer(async (req, res) => {
  if (allowedOrigin && req.headers.origin && req.headers.origin !== allowedOrigin) {
    res.writeHead(403).end('Origin not allowed');
    return;
  }
  if (req.method === 'OPTIONS') {
    res.writeHead(204, {
      'Access-Control-Allow-Origin': allowedOrigin || 'null',
      'Access-Control-Allow-Methods': 'GET, HEAD, OPTIONS',
      'Access-Control-Allow-Headers': 'Range',
      'Access-Control-Max-Age': '600',
      Vary: 'Origin',
    }).end();
    return;
  }
  if (req.method !== 'GET' && req.method !== 'HEAD') {
    res.writeHead(405, { Allow: 'GET, HEAD, OPTIONS' }).end('Method not allowed');
    return;
  }

  let pathname;
  try { pathname = decodeURIComponent(new URL(req.url, 'http://localhost').pathname); }
  catch { res.writeHead(400).end('Bad path'); return; }
  if (pathname === '/health' && req.method === 'GET') {
    res.writeHead(200, { 'Content-Type': 'application/json', 'Cache-Control': 'no-store' }).end('{"status":"ok"}');
    return;
  }
  const match = pathname.match(/^\/([^/]+)\/([^/]+)$/);
  if (!match || !tagPattern.test(match[1]) || !filePattern.test(match[2])) {
    res.writeHead(404).end('Unknown release part');
    return;
  }

  const upstreamUrl = `https://github.com/tak0dan/SunshineOS/releases/download/${encodeURIComponent(match[1])}/${encodeURIComponent(match[2])}`;
  const headers = { 'User-Agent': 'SunshineOS-in-page-download-engine/1.0' };
  if (req.headers.range) headers.Range = req.headers.range;
  try {
    const upstream = await fetch(upstreamUrl, { method: req.method, headers, redirect: 'follow', signal: AbortSignal.timeout(60 * 60 * 1000) });
    const passHeaders = new Headers();
    for (const name of ['accept-ranges', 'content-length', 'content-range', 'content-type', 'last-modified', 'etag']) {
      const value = upstream.headers.get(name);
      if (value) passHeaders.set(name, value);
    }
    passHeaders.set('Cache-Control', 'no-store');
    if (allowedOrigin) {
      passHeaders.set('Access-Control-Allow-Origin', allowedOrigin);
      passHeaders.set('Vary', 'Origin');
      passHeaders.set('Access-Control-Expose-Headers', 'Content-Length, Content-Range, Accept-Ranges');
    }
    res.writeHead(upstream.status, Object.fromEntries(passHeaders));
    if (req.method === 'HEAD' || !upstream.body) { res.end(); return; }
    await pipeline(Readable.fromWeb(upstream.body), res);
  } catch (error) {
    if (!res.headersSent) res.writeHead(502, { 'Content-Type': 'text/plain; charset=utf-8' });
    if (!res.destroyed) res.end('Release source unavailable');
    console.error('release proxy failed:', error.message);
  }
});

server.listen(port, '0.0.0.0', () => console.log(`ISO part proxy listening on ${port}`));
