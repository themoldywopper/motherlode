// One entry point for everything online: accounts, shop, saved digs and multiplayer.
//   const backend = await createBackend(window.MOTHERLODE_CONFIG)
import { offlineBackend } from './offline.js';

/** Small JSON store: localStorage in the browser, memory where that is not available. */
function makeStorage(prefix = 'ml.net.') {
  const mem = new Map(); let ls = null; try { ls = globalThis.localStorage || null; if (ls) { ls.setItem(prefix + 't', '1'); ls.removeItem(prefix + 't'); } } catch { ls = null; }
  return { get(k, d) { try { const v = ls ? ls.getItem(prefix + k) : mem.get(k); return v == null ? d : JSON.parse(v); } catch { return d; } }, set(k, v) { const s = JSON.stringify(v); mem.set(k, s); try { if (ls) ls.setItem(prefix + k, s); } catch { /* storage full: memory only */ } } };
}

export async function createBackend(config = {}) {
  const f = config && config.firebase; if (!f || !f.apiKey || !f.projectId) return offlineBackend();
  const [fb, { createAccount }, { createMultiplayer }] = await Promise.all([import('../vendor/firebase.js'), import('./account.js'), import('./multiplayer.js')]);
  const firebase = Object.fromEntries(Object.entries({ ...f, databaseURL: f.databaseURL || `https://${f.projectId}-default-rtdb.firebaseio.com` }).filter(e => e[1]));
  const app = config.appName ? fb.initializeApp(firebase, config.appName) : fb.initializeApp(firebase), auth = fb.initializeAuth(app, { persistence: [fb.indexedDBLocalPersistence, fb.browserLocalPersistence, fb.inMemoryPersistence] }), db = fb.getDatabase(app);
  const E = config.emulator; if (E) { if (E.auth) fb.connectAuthEmulator(auth, E.auth, { disableWarnings: true }); if (E.database) fb.connectDatabaseEmulator(db, E.database.host, E.database.port); }

  const cx = { fb, app, auth, db, config, storage: config.storage || makeStorage(), online: false, offset: 0, step: E && E.step, pulse: E && E.pulse, serverNow: () => Date.now() + cx.offset, onOnline: () => {} };
  const watchers = new Set();
  fb.onValue(fb.ref(db, '.info/serverTimeOffset'), s => { cx.offset = s.val() || 0; });
  fb.onValue(fb.ref(db, '.info/connected'), s => { const on = s.val() === true; if (on === cx.online) return; cx.online = on; for (const cb of [...watchers]) cb(on); if (on) cx.onOnline(); });
  // Phones freeze sockets in the background; coming back to the page reconnects at once.
  if (typeof window !== 'undefined' && window.addEventListener && !E) { window.addEventListener('online', () => fb.goOnline(db)); }

  const account = createAccount(cx); cx.mergeSeen = account.mergeSeen; const mp = createMultiplayer(cx);
  const { mergeSeen, ...rest } = account;
  return {
    mode: 'firebase', ...rest, mp,
    /** cb(true|false) whenever the live connection comes or goes. */
    onConnection(cb) { watchers.add(cb); queueMicrotask(() => watchers.has(cb) && cb(cx.online)); return () => watchers.delete(cb); },
    get online() { return cx.online; },
    /** Used by the tests to pull the plug and plug it back in. */
    goOffline: () => fb.goOffline(db), goOnline: () => fb.goOnline(db), dispose: async () => { if (cx.closed) return; cx.closed = true; mp.dispose(); fb.goOffline(db); await fb.deleteApp(app); },
  };
}
