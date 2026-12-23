// The same referee as an ordinary web server, for hosting it somewhere other than Cloud Functions (any host that runs Node 22 or newer).
// Settings (environment variables):
//   FIREBASE_SERVICE_ACCOUNT  the whole service-account JSON as text (or GOOGLE_APPLICATION_CREDENTIALS = path to that file)
//   FIREBASE_DATABASE_URL     for example https://my-game-default-rtdb.asia-southeast1.firebasedatabase.app
//   ALLOWED_ORIGIN            your website address, for example https://my-game.web.app (several: separate with commas; empty = any)
//   PORT                      set by most hosts automatically (default 8080)
// The website finds it through refereeUrl in public/config.js.
import http from 'node:http'; import { pathToFileURL } from 'node:url';
import { initializeApp, getApps, cert, applicationDefault } from 'firebase-admin/app'; import { getAuth } from 'firebase-admin/auth';
import { getReferee } from './boot.js'; import { RefError, httpOf } from './referee/errors.js';

export function startServer({ port = Number(process.env.PORT) || 8080, host = '0.0.0.0' } = {}) {
  if (!getApps().length) {
    const raw = process.env.FIREBASE_SERVICE_ACCOUNT, databaseURL = process.env.FIREBASE_DATABASE_URL, projectId = process.env.GCLOUD_PROJECT || (raw ? JSON.parse(raw).project_id : undefined), emulated = !!process.env.FIREBASE_DATABASE_EMULATOR_HOST;
    if (!databaseURL) throw new Error('FIREBASE_DATABASE_URL is missing. Copy it from Firebase console → Realtime Database.');
    initializeApp({ databaseURL, projectId, ...(emulated ? {} : { credential: raw ? cert(JSON.parse(raw)) : applicationDefault() }) });
  }
  const allowed = (process.env.ALLOWED_ORIGIN || '').split(',').map(s => s.trim().replace(/\/$/, '')).filter(Boolean);
  const server = http.createServer(async (req, res) => {
    const origin = req.headers.origin, ok = !allowed.length || allowed.includes(origin);
    if (origin && ok) { res.setHeader('Access-Control-Allow-Origin', origin); res.setHeader('Vary', 'Origin'); res.setHeader('Access-Control-Allow-Headers', 'Authorization, Content-Type'); res.setHeader('Access-Control-Allow-Methods', 'POST, OPTIONS'); res.setHeader('Access-Control-Max-Age', '3600'); }
    const send = (code, body) => { res.writeHead(code, { 'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': 'no-store' }); res.end(body === undefined ? '' : JSON.stringify(body)); };
    if (req.method === 'OPTIONS') return send(204); const path = (req.url || '/').split('?')[0];
    if (req.method === 'GET') return path === '/' || path === '/health' ? send(200, { ok: true, service: 'motherlode-referee' }) : send(404, { error: { code: 'not-found', message: 'Not found.' } });
    if (req.method !== 'POST' || path !== '/api') return send(404, { error: { code: 'not-found', message: 'Not found.' } });
    if (origin && !ok) return send(403, { error: { code: 'bad-origin', message: 'This website is not on the allowed list of the referee.' } });
    try {
      let size = 0; const parts = []; for await (const c of req) { size += c.length; if (size > 10000) throw new RefError('bad-request', 'That message is too long.'); parts.push(c); }
      let body; try { body = JSON.parse(Buffer.concat(parts).toString('utf8') || '{}'); } catch { throw new RefError('bad-request', 'That message could not be read.'); }
      const token = /^Bearer (.+)$/.exec(req.headers.authorization || '')?.[1]; if (!token) throw new RefError('signed-out', 'Please sign in first.');
      const who = await getAuth().verifyIdToken(token).catch(() => { throw new RefError('signed-out', 'Your sign-in has expired. Please sign in again.'); });
      const { action, data } = body.data && typeof body.data === 'object' ? body.data : body;
      send(200, { result: await getReferee().handle(who.uid, action, data) });
    } catch (e) {
      if (!(e instanceof RefError)) console.error('referee error', e); const code = e instanceof RefError ? e.code : 'internal';
      if (!res.headersSent) send(httpOf(code)[1], { error: { status: httpOf(code)[0].toUpperCase().replace(/-/g, '_'), message: e instanceof RefError ? e.message : 'Something went wrong in the mine. Please try again.', details: { code, ...(e.details || {}) } } });
    }
  });
  return new Promise((ok, no) => { server.once('error', no); server.listen(port, host, () => { console.log(`MOTHERLODE referee is listening on port ${server.address().port}`); ok(server); }); });
}
if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) startServer().catch(e => { console.error(e.message); process.exit(1); });
