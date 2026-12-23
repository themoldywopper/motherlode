// Rebuilds public/js/vendor/firebase.js (the Firebase web SDK, only the parts the game uses). Needed only to update the SDK:
//   npm i --no-save firebase esbuild && node tools/vendor-firebase.mjs
import path from 'node:path'; import fs from 'node:fs'; import { createRequire } from 'node:module'; import { fileURLToPath } from 'node:url';
const root = path.dirname(path.dirname(fileURLToPath(import.meta.url))), from = process.env.MODULES || path.join(root, 'node_modules'), req = createRequire(path.join(from, 'x.js')), esbuild = req('esbuild');
const entry = `
export { initializeApp, deleteApp } from 'firebase/app';
export { initializeAuth, indexedDBLocalPersistence, browserLocalPersistence, inMemoryPersistence, connectAuthEmulator, onAuthStateChanged, createUserWithEmailAndPassword, signInWithEmailAndPassword, signInAnonymously, signOut, sendPasswordResetEmail, updateProfile, EmailAuthProvider, linkWithCredential } from 'firebase/auth';
export { getDatabase, connectDatabaseEmulator, ref, get, set, update, push, onValue, onDisconnect, runTransaction, serverTimestamp, increment, query, orderByChild, orderByKey, startAt, endAt, limitToLast, goOffline, goOnline } from 'firebase/database';`;
const version = JSON.parse(fs.readFileSync(path.join(from, 'firebase/package.json'), 'utf8')).version, out = path.join(root, 'public/js/vendor/firebase.js');
await esbuild.build({ stdin: { contents: entry, resolveDir: path.dirname(from) }, bundle: true, minify: true, format: 'esm', platform: 'browser', target: ['es2020'], outfile: out, legalComments: 'none', banner: { js: `/* Firebase JavaScript SDK ${version} — Copyright Google LLC — Apache License 2.0 — https://github.com/firebase/firebase-js-sdk */` } });
console.log('firebase', version, (fs.statSync(out).size / 1024).toFixed(0) + ' KB');
