// Runs every test one after the other. First time: npm install --prefix functions && npm install --prefix tests
import { spawnSync } from 'node:child_process'; import fs from 'node:fs'; import path from 'node:path';
const dir = import.meta.dirname, root = path.dirname(dir), list = [['Prepare', '../tools/build.mjs'], ['Library', '../tools/library/check.mjs'], ['Answer matching', 'engine-test.mjs'], ['Autocorrect in a race', 'autocorrect-test.mjs'], ['No repeats', 'no-repeats.mjs'], ['Database rules', 'rules-test.mjs'], ['Multiplayer', 'mp-test.mjs']]; let bad = 0;
for (const [name, file] of list) { const f = path.join(dir, file); if (!fs.existsSync(f)) continue; console.log(`\n=== ${name} ===`); const r = spawnSync(process.execPath, [f], { cwd: root, stdio: 'inherit' }); if (r.status !== 0) { bad++; console.log(`>>> ${name} FAILED`); } }
console.log(bad ? `\n${bad} test group(s) failed.` : '\nAll tests passed.'); process.exit(bad ? 1 : 0);
