// Thin layer over the Realtime Database (firebase-admin). The match logic only ever talks to this interface.
export function adminStore(db) {
  const at = p => db.ref(p);
  return {
    get: async p => (await at(p).once('value')).val(),
    set: (p, v) => at(p).set(v),
    update: map => db.ref().update(map),
    newId: () => db.ref().push().key,
    /** Child keys that start with a prefix (cheap: uses the key order). */
    keys: async (p, prefix) => Object.keys((await at(p).orderByKey().startAt(prefix).endAt(prefix + '\uf8ff').once('value')).val() || {}),
    /** Oldest children of an index node of the form {key: timestamp}. */
    older: async (p, before, limit) => (await at(p).orderByValue().endAt(before).limitToFirst(limit).once('value')).val() || {},
    /**
     * Atomic read-change-write. fn(current|null) returns the new value, or undefined to leave everything as it is.
     * The SDK may call fn first with null just because nothing is cached; answering null then makes it ask the server.
     */
    async tx(p, fn) {
      let kept = false;
      const r = await at(p).transaction(cur => {
        const next = fn(cur === null || cur === undefined ? null : structuredClone(cur)); kept = next === undefined;
        return kept ? (cur === null || cur === undefined ? null : undefined) : next;
      }, undefined, false);
      return { committed: r.committed && !kept, value: r.snapshot ? r.snapshot.val() : null };
    },
  };
}

/** Same interface in plain memory, for fast simulations and unit tests. Slices the event loop so races can really happen. */
export function memoryStore(clock = Date.now) {
  let root = {}, n = 0; const split = p => p.split('/').filter(Boolean), wait = () => new Promise(r => setImmediate(r));
  const read = p => { let v = root; for (const k of split(p)) { if (v === null || typeof v !== 'object') return null; v = v[k]; if (v === undefined) return null; } return v; };
  const clean = v => { if (v === null || v === undefined) return null; if (typeof v !== 'object') return v; const o = {}; let any = false; for (const k of Object.keys(v)) { const c = clean(v[k]); if (c !== null) { o[k] = c; any = true; } } return any ? o : null; };
  const write = (p, v) => { const ks = split(p); v = clean(v); if (!ks.length) { root = v || {}; return; } const trail = [root]; let o = root; for (const k of ks.slice(0, -1)) { if (o[k] === null || typeof o[k] !== 'object') { if (v === null) return; o[k] = {}; } o = o[k]; trail.push(o); } const last = ks.at(-1); if (v === null) delete o[last]; else o[last] = v; for (let i = trail.length - 1; i > 0; i--) if (!Object.keys(trail[i]).length) delete trail[i - 1][ks[i - 1]]; };
  const copy = v => v === null ? null : arrays(structuredClone(v));
  const arrays = v => { if (v === null || typeof v !== 'object') return v; const ks = Object.keys(v); for (const k of ks) v[k] = arrays(v[k]); const nums = ks.map(Number); if (ks.length && nums.every(x => Number.isInteger(x) && x >= 0) && ks.length > Math.max(...nums) / 2) { const a = []; for (const k of ks) a[k] = v[k]; return a; } return v; };
  return {
    get: async p => { await wait(); return copy(read(p)); }, set: async (p, v) => { await wait(); write(p, v); }, update: async m => { await wait(); for (const [p, v] of Object.entries(m)) write(p, v); },
    newId: () => 'm' + clock().toString(36) + (n++).toString(36).padStart(5, '0'),
    keys: async (p, prefix) => { await wait(); return Object.keys(read(p) || {}).filter(k => k.startsWith(prefix)); },
    older: async (p, before, limit) => { await wait(); return Object.fromEntries(Object.entries(read(p) || {}).filter(e => e[1] <= before).sort((a, b) => a[1] - b[1]).slice(0, limit)); },
    async tx(p, fn) {
      for (;;) {
        await wait(); const seen = JSON.stringify(read(p)), next = fn(copy(read(p))); await wait();
        if (next === undefined) return { committed: false, value: copy(read(p)) };
        if (JSON.stringify(read(p)) !== seen) continue; write(p, next); return { committed: true, value: copy(read(p)) };
      }
    },
    dump: () => structuredClone(root),
  };
}
