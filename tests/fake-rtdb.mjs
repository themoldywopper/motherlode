// In-memory Realtime Database for the tests. It speaks the same WebSocket protocol as the real service (listen, get, put,
// merge, hash-checked transactions, onDisconnect, server timestamps and increments, sign-in) and enforces database.rules.json,
// so the real Firebase web SDK and firebase-admin connect to it through their normal emulator settings.
import http from 'node:http'; import crypto from 'node:crypto'; import { createRequire } from 'node:module'; import { WebSocketServer } from 'ws';
const targaryen = createRequire(import.meta.url)('targaryen');

const split = p => String(p || '').split('/').filter(Boolean), isObj = v => v !== null && typeof v === 'object';
const nameCompare = (a, b) => { const ia = /^(0|-?[1-9]\d{0,9})$/.test(a) ? +a : null, ib = /^(0|-?[1-9]\d{0,9})$/.test(b) ? +b : null; if (ia !== null && ib !== null) return ia - ib || a.length - b.length; if (ia !== null) return -1; if (ib !== null) return 1; return a < b ? -1 : a > b ? 1 : 0; };
const clean = v => { if (v === null || v === undefined) return null; if (!isObj(v)) return v; if ('.value' in v) return clean(v['.value']); const o = {}; let any = false; for (const k of Object.keys(v)) { if (k === '.priority') continue; const c = clean(v[k]); if (c !== null) { o[k] = c; any = true; } } return any ? o : null; };
const getAt = (root, p) => { let v = root; for (const k of split(p)) { if (!isObj(v)) return null; v = v[k]; if (v === undefined) return null; } return v === undefined ? null : v; };
/** Path-copying write, so older snapshots stay intact. */
function setAt(node, keys, v) { if (!keys.length) return v; const [k, ...rest] = keys, base = isObj(node) ? node : {}, child = setAt(base[k] === undefined ? null : base[k], rest, v), out = { ...base }; if (child === null) delete out[k]; else out[k] = child; return Object.keys(out).length ? out : null; }
/** Lists come back as arrays, the way the SDKs present them. */
function arrays(v) { if (!isObj(v)) return v; const ks = Object.keys(v); for (const k of ks) v[k] = arrays(v[k]); if (ks.length && ks.every(k => /^(0|[1-9]\d*)$/.test(k)) && Math.max(...ks.map(Number)) < 2 * ks.length) { const a = []; for (const k of ks) a[k] = v[k]; return a; } return v; }
const sha = s => crypto.createHash('sha1').update(s, 'utf8').digest('base64');
const f64 = n => { const b = Buffer.alloc(8); b.writeDoubleBE(n); return b.toString('hex'); };
export function hashOf(v) { if (v === null || v === undefined) return ''; if (!isObj(v)) return sha(typeof v + ':' + (typeof v === 'number' ? f64(v) : v)); let s = ''; for (const k of Object.keys(v).sort(nameCompare)) { const h = hashOf(v[k]); if (h) s += ':' + k + ':' + h; } return s ? sha(s) : ''; }
const rank = v => v === null || v === undefined ? 0 : v === false ? 1 : v === true ? 2 : typeof v === 'number' ? 3 : typeof v === 'string' ? 4 : 5;
const cmp = (a, b) => rank(a) - rank(b) || (typeof a === 'number' ? a - b : typeof a === 'string' ? (a < b ? -1 : a > b ? 1 : 0) : 0);
function runQuery(value, q) {
  if (!q || !Object.keys(q).length || !isObj(value)) return value; const by = q.i || '.priority', val = k => by === '.key' ? k : by === '.value' ? value[k] : by === '.priority' ? null : getAt(value[k], by), order = (a, b) => by === '.key' ? nameCompare(a, b) : cmp(val(a), val(b)) || nameCompare(a, b);
  let ks = Object.keys(value).sort(order); const c = (k, v, n, side) => { const d = by === '.key' ? nameCompare(k, String(v)) : cmp(val(k), v); return d || (n === undefined ? 0 : nameCompare(k, n)) || side * 0; };
  if ('sp' in q) ks = ks.filter(k => { const d = c(k, q.sp, q.sn, 1); return q.sin === false ? d > 0 : d >= 0; }); if ('ep' in q) ks = ks.filter(k => { const d = c(k, q.ep, q.en, -1); return q.ein === false ? d < 0 : d <= 0; });
  if (q.l) ks = q.vf === 'r' ? ks.slice(-q.l) : ks.slice(0, q.l); return ks.length ? Object.fromEntries(ks.map(k => [k, value[k]])) : null;
}
const ruleQuery = q => { if (!q || !Object.keys(q).length) return undefined; const by = q.i || '.priority', o = {}; if (by === '.key') o.orderByKey = true; else if (by === '.value') o.orderByValue = true; else if (by !== '.priority') o.orderByChild = by; if (q.l) o[q.vf === 'r' ? 'limitToLast' : 'limitToFirst'] = q.l; if ('sp' in q) o.startAt = q.sp; if ('ep' in q) o.endAt = q.ep; return o; };

export async function startFakeRtdb({ port = 0, rules, latency = 0, host = '127.0.0.1' } = {}) {
  let root = null, tdb = targaryen.database(rules, {}), session = 0; const conns = new Set(), stats = { writes: 0, denied: 0, stale: 0, reads: 0 };
  const now = () => Date.now();
  /** {'.sv': …} placeholders become real values before anything else looks at the data. */
  const resolve = (v, path, t) => { if (!isObj(v)) return v; if ('.sv' in v) { const s = v['.sv']; if (s === 'timestamp') return t; if (isObj(s) && 'increment' in s) { const cur = getAt(root, path); return (typeof cur === 'number' ? cur : 0) + s.increment; } throw new Error('unknown server value'); } const o = {}; for (const k of Object.keys(v)) o[k] = resolve(v[k], path + '/' + k, t); return o; };
  const norm = p => '/' + split(p).join('/');

  function mayRead(auth, path, q) { if (auth === 'admin') return true; return tdb.as(auth).read(norm(path), { now: now(), query: ruleQuery(q) }).allowed; }
  /** ops: [[path, value]] applied together. Returns null when fine, else an error status. */
  function commit(auth, ops, t = now()) {
    ops = ops.map(([p, v]) => [norm(p), clean(resolve(v, p, t))]); for (const [p, v] of ops) { const bad = JSON.stringify(v)?.match(/"[^"]*[.#$[\]/][^"]*":/); if (bad && auth !== 'admin') return 'invalid_key'; if (split(p).some(k => /[.#$[\]]/.test(k))) return 'invalid_path'; }
    if (auth !== 'admin') { const r = tdb.as(auth).update('/', Object.fromEntries(ops.map(([p, v]) => [p.slice(1), v])), t); if (!r.allowed) { stats.denied++; api.lastDenied = r; if (process.env.RTDB_DEBUG) console.error(String(tdb.with({ debug: true, auth }).update('/', Object.fromEntries(ops.map(([p, v]) => [p.slice(1), v])), t).info).slice(0, 9000)); return 'permission_denied'; } }
    let tree = tdb.root; for (const [p, v] of ops) { root = setAt(root, split(p), v); tree = tree.$set(p, v, undefined, t); } tdb = tdb.with({ data: tree, now: t }); stats.writes++; notify(ops.map(o => o[0])); return null;
  }
  function notify(paths) {
    for (const c of conns) for (const l of [...c.listens.values()]) {
      const hit = paths.filter(p => p === l.path || p.startsWith(l.path === '/' ? '/' : l.path + '/') || l.path.startsWith(p === '/' ? '/' : p + '/')); if (!hit.length) continue;
      if (c.auth !== 'admin' && !mayRead(c.auth, l.path, l.q)) { c.listens.delete(l.key); c.push('c', { p: l.path.slice(1), ...(l.q ? { q: l.q } : {}) }); continue; } // lost permission
      if (l.q) { const v = runQuery(getAt(root, l.path), l.q), s = JSON.stringify(v); if (s !== l.sent) { l.sent = s; c.push('d', { p: l.path.slice(1), d: v, t: l.tag }); } continue; }
      if (hit.some(p => l.path.startsWith(p === '/' ? '/' : p + '/') || p === l.path)) c.push('d', { p: l.path.slice(1), d: getAt(root, l.path) }); else if (hit.length === 1) c.push('d', { p: hit[0].slice(1), d: getAt(root, hit[0]) }); else c.push('m', { p: l.path.slice(1), d: Object.fromEntries(hit.map(p => [p.slice(l.path === '/' ? 1 : l.path.length + 1), getAt(root, p)])) });
    }
  }

  const server = http.createServer((req, res) => { res.writeHead(200, { 'Content-Type': 'application/json' }); res.end('{"fake":"rtdb"}'); }), wss = new WebSocketServer({ server });
  wss.on('connection', (ws, req) => {
    let frames = 0, buf = ''; const queue = []; const c = { auth: null, listens: new Map(), od: [], ws,
      raw(o) { const s = JSON.stringify(o); if (!latency) { if (ws.readyState === 1) ws.send(s); return; } queue.push(s); setTimeout(() => { const m = queue.shift(); if (ws.readyState === 1) ws.send(m); }, latency); },
      push(a, b) { c.raw({ t: 'd', d: { a, b } }); }, reply(r, s, d) { c.raw({ t: 'd', d: { r, b: { s, d: d === undefined ? {} : d } } }); } };
    conns.add(c); c.raw({ t: 'c', d: { t: 'h', d: { ts: now(), v: '5', h: req.headers.host, s: 's' + ++session } } });
    ws.on('message', m => { const s = m.toString(); if (!frames && /^\d{1,6}$/.test(s)) { frames = +s; buf = ''; return; } if (frames) { buf += s; if (--frames) return; handle(buf); buf = ''; return; } handle(s); });
    ws.on('error', () => {});
    ws.on('close', () => { conns.delete(c); for (const [p, v] of c.od) commit(c.auth, Object.entries(v)); c.od = []; });
    const go = s => { let m; try { m = JSON.parse(s); } catch { return; } if (m.t !== 'd') return; const { r, a, b } = m.d; try { act(r, a, b); } catch (e) { console.error('fake-rtdb', a, e); c.reply(r, 'internal_error', String(e.message)); } }, handle = latency ? s => setTimeout(go, latency, s) : go;
    const denied = r => c.reply(r, 'permission_denied', 'Permission denied');
    function act(r, a, b) {
      const path = norm(b && b.p);
      switch (a) {
        case 's': case 'appcheck': case 'unappcheck': return c.reply(r, 'ok', '');
        case 'gauth': c.auth = b.cred === 'owner' ? 'admin' : null; return c.auth ? c.reply(r, 'ok', { auth: {} }) : c.reply(r, 'invalid_token', 'bad admin token');
        case 'auth': { let p; try { p = JSON.parse(Buffer.from(b.cred.split('.')[1], 'base64url')); } catch { return c.reply(r, 'invalid_token', 'unreadable'); } if (p.exp * 1000 < now()) return c.reply(r, 'expired_token', 'expired'); const uid = p.user_id || p.sub; c.auth = { uid, provider: p.firebase?.sign_in_provider, token: p }; c.reply(r, 'ok', { auth: c.auth }); return recheck(); }
        case 'unauth': c.auth = null; c.reply(r, 'ok', ''); return recheck();
        case 'g': stats.reads++; if (!mayRead(c.auth, path, b.q)) return denied(r); return c.reply(r, 'ok', runQuery(getAt(root, path), b.q));
        case 'q': { stats.reads++; if (!mayRead(c.auth, path, b.q)) return denied(r); const key = path + '|' + (b.q ? JSON.stringify(b.q) : ''), v = runQuery(getAt(root, path), b.q); c.listens.set(key, { key, path, q: b.q || null, tag: b.t, sent: JSON.stringify(v) }); c.push('d', { p: path.slice(1), d: v, ...(b.t ? { t: b.t } : {}) }); return c.reply(r, 'ok', {}); }
        case 'n': c.listens.delete(path + '|' + (b.q ? JSON.stringify(b.q) : '')); return c.reply(r, 'ok', '');
        case 'p': { if (b.h !== undefined && hashOf(getAt(root, path)) !== b.h) { stats.stale++; return c.reply(r, 'datastale', getAt(root, path)); } const e = commit(c.auth, [[path, b.d]]); return e ? e === 'permission_denied' ? denied(r) : c.reply(r, e, e) : c.reply(r, 'ok', ''); }
        case 'm': { const e = commit(c.auth, Object.entries(b.d).map(([k, v]) => [path + '/' + k, v])); return e ? e === 'permission_denied' ? denied(r) : c.reply(r, e, e) : c.reply(r, 'ok', ''); }
        case 'o': case 'om': { const ops = a === 'o' ? { [path]: b.d } : Object.fromEntries(Object.entries(b.d).map(([k, v]) => [norm(path + '/' + k), v])); if (c.auth !== 'admin') { const t = now(), ok = tdb.as(c.auth).update('/', Object.fromEntries(Object.entries(ops).map(([p, v]) => [p.slice(1), clean(resolve(v, p, t))])), t).allowed; if (!ok) return denied(r); } c.od = c.od.filter(o => !(o[0] === path)); c.od.push([path, ops]); return c.reply(r, 'ok', ''); }
        case 'oc': c.od = c.od.filter(o => !(o[0] === path || o[0].startsWith(path + '/'))); return c.reply(r, 'ok', '');
        default: return c.reply(r, 'error', 'unknown action ' + a);
      }
    }
    function recheck() { for (const l of [...c.listens.values()]) if (!mayRead(c.auth, l.path, l.q)) { c.listens.delete(l.key); c.push('c', { p: l.path.slice(1), ...(l.q ? { q: l.q } : {}) }); } }
  });
  await new Promise((ok, no) => { server.once('error', no); server.listen(port, host, ok); });
  const api = {
    host, port: server.address().port, stats, lastDenied: null, get connections() { return conns.size; },
    /** Direct access for the tests (like the Firebase console). */
    peek: p => arrays(structuredClone(getAt(root, p))), poke: (p, v) => commit('admin', [[p, v]]),
    async close() { for (const c of conns) c.ws.terminate(); wss.close(); await new Promise(r => server.close(r)); },
  };
  return api;
}
