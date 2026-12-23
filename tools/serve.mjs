// A tiny web server for trying the site on your own computer:  npm start  →  http://localhost:5173
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
const root = path.join(path.dirname(path.dirname(fileURLToPath(import.meta.url))), 'public'), port = Number(process.env.PORT) || 5173;
if (!fs.existsSync(path.join(root, 'data/manifest.json')) && !process.env.NO_BUILD) await import('./build.mjs');
const type = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.css': 'text/css; charset=utf-8', '.json': 'application/json', '.svg': 'image/svg+xml', '.png': 'image/png', '.woff2': 'font/woff2', '.webmanifest': 'application/manifest+json', '.txt': 'text/plain; charset=utf-8' };
http.createServer((req, res) => {
  let p; try { p = decodeURIComponent(new URL(req.url, 'http://x').pathname); } catch { res.writeHead(400).end(); return; } if (p.endsWith('/')) p += 'index.html'; const f = path.join(root, path.normalize(p)); if (!f.startsWith(root)) { res.writeHead(403).end(); return; }
  fs.stat(f, (e, s) => { if (e || !s.isFile()) { res.writeHead(404, { 'Content-Type': 'text/plain' }).end('Not found'); return; } res.writeHead(200, { 'Content-Type': type[path.extname(f)] || 'application/octet-stream', 'Content-Length': s.size, 'Cache-Control': 'no-cache' }); fs.createReadStream(f).pipe(res); });
}).listen(port, () => console.log(`MOTHERLODE is running. Open http://localhost:${port} in your browser. Press Ctrl+C to stop.`));
