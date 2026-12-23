// Starts everything the game talks to on this computer: the Auth emulator, the database, and two copies of the referee.
import fs from 'node:fs'; import http from 'node:http'; import path from 'node:path'; import { fork } from 'node:child_process'; import { fileURLToPath } from 'node:url';
import { startFakeRtdb } from './fake-rtdb.mjs'; import { startAuth } from './fake-auth.mjs'; import { createBackend } from '../public/js/net/backend.js'; import * as fb from '../public/js/vendor/firebase.js';
export { fb };
export const PROJECT = 'demo-motherlode', DB_URL = `https://${PROJECT}-default-rtdb.firebaseio.com`, root = path.dirname(path.dirname(fileURLToPath(import.meta.url)));
export const sleep = ms => new Promise(r => setTimeout(r, ms));
let passed = 0, failed = 0;
export function ok(cond, name, extra) { if (cond) { passed++; if (process.env.VERBOSE) console.log('  ok   ' + name); } else { failed++; console.log('  FAIL ' + name + (extra === undefined ? '' : ' → ' + JSON.stringify(extra).slice(0, 500))); } return !!cond; }
export const section = s => console.log('• ' + s);
export async function rejects(p, code, name) { try { const v = await p; return ok(false, name, { resolved: v === undefined ? 'undefined' : v }); } catch (e) { return ok(!code || (code instanceof RegExp ? code.test(e.code + ' ' + e.message) : e.code === code), name, { code: e.code, message: e.message }); } }
export async function until(fn, ms = 8000, name = 'condition') { const end = Date.now() + ms; let v; for (;;) { v = await fn(); if (v) return v; if (Date.now() > end) throw new Error('Timed out waiting for ' + name); await sleep(15); } }
export function summary(label) { console.log(`${failed ? 'FAILED' : 'PASSED'}: ${label}, ${passed} checks passed${failed ? `, ${failed} failed` : ''}`); return failed; }
const memoryStorage = () => { const m = new Map(); return { get: (k, d) => m.has(k) ? JSON.parse(m.get(k)) : d, set: (k, v) => m.set(k, JSON.stringify(v)) }; };

export async function startWorld({ referees = ['function', 'standalone'], env = {}, latency = 0 } = {}) {
  const rules = JSON.parse(fs.readFileSync(path.join(root, 'database.rules.json'), 'utf8')), [auth, rtdb] = await Promise.all([startAuth({ project: PROJECT }), startFakeRtdb({ rules, latency })]), kids = [], ports = [];
  await Promise.all(referees.map(async kind => {
    const kid = fork(path.join(root, 'tests/host.mjs'), [], { stdio: ['ignore', process.env.VERBOSE ? 'inherit' : 'ignore', 'inherit', 'ipc'], env: { ...process.env, HOST_KIND: kind, MOTHERLODE_FAST: '1', GCLOUD_PROJECT: PROJECT, FIREBASE_CONFIG: JSON.stringify({ projectId: PROJECT, databaseURL: DB_URL }), FIREBASE_DATABASE_URL: DB_URL, FIREBASE_DATABASE_EMULATOR_HOST: `127.0.0.1:${rtdb.port}`, FIREBASE_AUTH_EMULATOR_HOST: `127.0.0.1:${auth.port}`, ...env } });
    kids.push(kid); ports.push(await new Promise((yes, no) => { kid.once('message', m => yes(m.port)); kid.once('exit', c => no(new Error('referee stopped, code ' + c))); }));
  }));
  // Requests alternate between the copies, like Cloud Functions with several instances.
  let n = 0; const calls = { total: 0, byAction: {} }; const proxy = http.createServer((req, res) => {
    const port = ports[n++ % ports.length], parts = []; req.on('data', c => parts.push(c)); req.on('end', () => {
      const body = Buffer.concat(parts); calls.total++; try { const a = JSON.parse(body).data.action; calls.byAction[a] = (calls.byAction[a] || 0) + 1; } catch { /* odd request */ }
      const up = http.request({ host: '127.0.0.1', port, path: req.url, method: req.method, headers: { ...req.headers, host: `127.0.0.1:${port}` } }, r => { res.writeHead(r.statusCode, r.headers); r.pipe(res); }); up.on('error', () => { res.writeHead(502); res.end(); }); up.end(body);
    });
  });
  if (ports.length) await new Promise(r => proxy.listen(0, '127.0.0.1', r)); const refereeUrl = ports.length ? `http://127.0.0.1:${proxy.address().port}` : ''; let id = 0; const open = [];
  const firebase = { apiKey: 'demo-key', authDomain: 'localhost', projectId: PROJECT, databaseURL: DB_URL, appId: 'demo' };
  return {
    auth, rtdb, refereeUrl, calls, ports,
    /** A player's browser: the real client with its own storage. */
    async client(opts = {}) { const b = await createBackend({ firebase, appName: 'player' + ++id, refereeUrl, emulator: { auth: auth.url, database: { host: '127.0.0.1', port: rtdb.port }, step: 60, pulse: 250 }, storage: opts.storage || memoryStorage() }); open.push(b); await until(() => b.online, 8000, 'connection'); return b; },
    /** A cheater: the bare Firebase SDK signed in with real credentials, free to send anything. */
    async raw(email, password) {
      const app = fb.initializeApp(firebase, 'raw' + ++id), a = fb.initializeAuth(app, { persistence: fb.inMemoryPersistence }), db = fb.getDatabase(app); fb.connectAuthEmulator(a, auth.url, { disableWarnings: true }); fb.connectDatabaseEmulator(db, '127.0.0.1', rtdb.port); if (email) await fb.signInWithEmailAndPassword(a, email, password); open.push({ dispose: async () => { fb.goOffline(db); await fb.deleteApp(app); } });
      const tryIt = async p => { try { await p; return true; } catch (e) { if (/permission.?denied|invalid/i.test(e.code + ' ' + e.message)) return false; throw e; } };
      return { uid: a.currentUser && a.currentUser.uid, auth: a, db, ts: fb.serverTimestamp(), inc: fb.increment, set: (p, v) => tryIt(fb.set(fb.ref(db, p), v)), update: m => tryIt(fb.update(fb.ref(db), m)), read: p => tryIt(fb.get(fb.ref(db, p))), get: async p => (await fb.get(fb.ref(db, p))).val(), token: () => a.currentUser.getIdToken() };
    },
    async close() { await Promise.all(open.map(b => Promise.race([b.dispose(), sleep(1500)]).catch(() => {}))); kids.forEach(k => k.disconnect()); proxy.close(); await Promise.race([Promise.all([auth.close(), rtdb.close()]), sleep(2000)]); },
  };
}
