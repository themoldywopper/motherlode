// Writes database.rules.json. The shop prices and the coin formula are copied into the rules, so the database itself
// refuses free items and invented coins. Runs by itself before every deploy (tools/build.mjs imports it).
import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
import { ALL_ITEMS, DEFAULTS, TYPES } from '../public/js/cosmetics/catalog.js'; import { TIERS, MODES, MAX_DEPTH } from '../public/js/engine/tiers.js';

const root = path.dirname(path.dirname(fileURLToPath(import.meta.url)));
const statsFile = path.join(root, 'library/stats.json'), dailyStart = fs.existsSync(statsFile) ? JSON.parse(fs.readFileSync(statsFile, 'utf8')).dailyStart : null;
export const GUEST_IMPORT_CAP = 20000, DIG_GAP_MS = 40000;

const mine = 'auth != null && auth.uid === $uid', and = (...a) => a.filter(Boolean).join(' && '), int = (x, lo, hi) => `${x}.isNumber() && ${x}.val() % 1 === 0 && ${x}.val() >= ${lo}${hi === undefined ? '' : ` && ${x}.val() <= ${hi}`}`;
const text = (x, lo, hi) => `${x}.isString() && ${x}.val().length >= ${lo} && ${x}.val().length <= ${hi}`;
const deny = { '.validate': false };
const num = (lo, hi) => ({ '.validate': int('newData', lo, hi) });

// ---- a purchase: coins − price, owned/<item> and lastBuy {id, ts, price: {<item>: price}} in one write ------------
// The price table lives under lastBuy/price: every item there only accepts its real price.
const buying = `newData.parent().child('lastBuy').child('ts').val() === now && newData.parent().child('lastBuy').child('id').isString() && !data.parent().child('owned').child(newData.parent().child('lastBuy').child('id').val()).exists() && newData.parent().child('owned').child(newData.parent().child('lastBuy').child('id').val()).val() === true && newData.val() === data.val() - newData.parent().child('lastBuy').child('price').child(newData.parent().child('lastBuy').child('id').val()).val()`;
// ---- a dig: history/<me>/<id>, coins + reward, stats and lastDig {id, ts} in one write ---------------------------
const lastDig = "newData.parent().child('lastDig').child('id')", newRoot = 'newData.parent().parent().parent()';
const digging = `newData.parent().child('lastDig').child('ts').val() === now && ${lastDig}.isString() && !root.child('history').child($uid).child(${lastDig}.val()).exists() && ${newRoot}.child('history').child($uid).child(${lastDig}.val()).child('ts').val() === now`;
// ---- moving guest progress into a brand-new account, once --------------------------------------------------------
const importing = "!data.parent().child('imported').exists() && newData.parent().child('imported').child('ts').val() === now";

const known = TYPES.map(t => `$item.matches(/^${DEFAULTS[t].slice(0, 2)}(${ALL_ITEMS.filter(i => i.type === t).map(i => i.id.slice(2)).join('|')})$/)`).join(' || ');
const NU = 'newData.parent().parent()', OU = 'data.parent().parent()';
const owned = { $item: {
  '.write': and(mine, 'newData.val() === true', '!data.exists()', `((${NU}.child('lastBuy').child('ts').val() === now && ${NU}.child('lastBuy').child('id').val() === $item && ${NU}.child('coins').val() === ${OU}.child('coins').val() - ${NU}.child('lastBuy').child('price').child($item).val()) || (!${OU}.child('imported').exists() && ${NU}.child('imported').child('ts').val() === now))`),
  '.validate': `newData.val() === true && (${known})`,
} };
const price = { $other: deny }; for (const it of ALL_ITEMS) if (it.price > 0) price[it.id] = { '.validate': `newData.val() === ${it.price}` };
const equip = { $other: deny };
for (const type of TYPES) equip[type] = { '.write': and(mine, 'newData.isString()', `(newData.val() === '${DEFAULTS[type]}' || (newData.val().beginsWith('${DEFAULTS[type].slice(0, 2)}') && newData.parent().parent().child('owned').child(newData.val()).val() === true))`), '.validate': 'newData.isString()' };

// ---- history entry: every number is checked against the tiers, and against the account's coins and stats ---------
const E = 'newData', T = `${E}.child('tiers').val()`, count = c => `(7 - ${T}.replace('${c}', '').length)`, U = "root.child('users').child($uid)", N = "newData.parent().parent().parent().child('users').child($uid)";
const day = `${E}.child('day').val()`, isDaily = `${E}.child('mode').val() === 'daily'`;
const x = dailyStart ? `(now - ${Date.parse(dailyStart + 'T00:00:00Z')}) / 86400000` : null;
const dayOk = d => `${d} >= 1 && ${d} % 1 === 0` + (x ? ` && ${d} <= ${x} + 1.6 && ${d} >= ${x} - 0.6` : ' && ' + d + ' <= 100000');
const same = p => `${N}.child('stats').child('${p}').val() === ${U}.child('stats').child('${p}').val()`;
const plus = (p, add) => `${N}.child('stats').child('${p}').val() === ${U}.child('stats').child('${p}').val() + ${add}`;
const serverOnly = ['mpGames', ...Object.keys(MODES).flatMap(m => [`wins/${m}`, `losses/${m}`])];
const digWrite = [
  `!${E}.child('old').exists()`, `${N}.child('lastDig').child('ts').val() === now && ${N}.child('lastDig').child('id').val() === $id`,
  // the question set was booked by this account, and the last dig is at least 40 seconds ago
  `${text(`${E}.child('packId')`, 2, 40)} && root.child('seen').child($uid).child(${E}.child('packId').val()).exists()`, `(!${U}.child('lastDig').exists() || now - ${U}.child('lastDig').child('ts').val() >= ${DIG_GAP_MS})`,
].join(' && ');
// Digs from before the account existed (marked old:true) can come along in the one-time guest import. They never pay coins.
const oldWrite = `${E}.child('old').val() === true && !${U}.child('imported').exists() && ${N}.child('imported').child('ts').val() === now`;
const historyWrite = and(mine, '!data.exists()', `${E}.hasChildren(['mode', 'packId', 'depth', 'tiers', 'coins', 'ts'])`, `${E}.child('packId').val() === $id`, `((${digWrite}) || (${oldWrite}))`); // keyed by question set, so each one pays only once
// The account changes by exactly this dig, nothing else.
const historyStats = [
  plus('digs', 1), plus('totalDepth', `${E}.child('depth').val()`), plus('motherlodes', count(5)), ...TIERS.map(t => plus(`tiers/${t.id}`, count(t.id))),
  `${N}.child('stats').child('best').val() === (${E}.child('depth').val() > ${U}.child('stats').child('best').val() ? ${E}.child('depth').val() : ${U}.child('stats').child('best').val())`, ...serverOnly.map(same),
].join(' && ');
const P = 'newData.parent()', old = `${P}.child('old').exists()`, V = 'newData.val()', PT = `${P}.child('tiers').val()`, pcount = c => `(7 - ${PT}.replace('${c}', '').length)`, psum = f => '(' + TIERS.map(t => `${pcount(t.id)} * ${f(t)}`).join(' + ') + ')';
const NP = "newData.parent().parent().parent().parent().child('users').child($uid)";
const historyFields = {
  mode: { '.validate': `${V} === 'solo' || (${V} === 'daily' && (${old} || (${P}.child('day').isNumber() && ${P}.child('packId').val() === 'd' + ${P}.child('day').val())))` },
  packId: { '.validate': text('newData', 2, 40) },
  day: { '.validate': `newData.isNumber() && ${P}.child('mode').val() === 'daily' && ${dayOk(V)}` },
  tiers: { '.validate': `${text('newData', 7, 7)} && ${V}.matches(/^[-0-5]+$/)` },
  // depth and coins follow from the tiers
  old: { '.validate': `${V} === true` },
  depth: { '.validate': `${int('newData', 0, MAX_DEPTH)} && ${V} >= ${psum(t => t.lo)} && ${V} <= ${psum(t => t.hi)}` },
  coins: { '.validate': `${int('newData', 0, 700)} && (${old} || ${V} === ${psum(t => t.coins)} + (${PT}.contains('-') ? 0 : 20) + (${P}.child('mode').val() === 'daily' ? 50 : 0) && ${NP}.child('coins').val() === ${U}.child('coins').val() + ${V})` },
  ts: { '.validate': `newData.isNumber() && (${V} === now || (${old} && ${V} > 0 && ${V} < now))` },
  $other: deny,
};
const streak = `(${isDaily} ? (${N}.child('stats').child('lastDaily').val() === ${day} && ${U}.child('stats').child('lastDaily').val() < ${day} && ${N}.child('stats').child('streak').val() === (${U}.child('stats').child('lastDaily').val() === ${day} - 1 ? ${U}.child('stats').child('streak').val() + 1 : 1)) : (${same('lastDaily')} && ${same('streak')}))`;

const zeroStats = ['digs', 'best', 'totalDepth', 'motherlodes', 'streak', 'lastDaily', 'mpGames', ...TIERS.map(t => `tiers/${t.id}`)].map(p => `newData.child('${p}').val() === 0`).join(' && ') + " && !newData.child('wins').exists() && !newData.child('losses').exists()";
const I = 'newData.parent()', digs = "newData.child('digs').val()";
const importWrite = [
  mine, '!data.exists()', "newData.child('ts').val() === now", "newData.hasChildren(['ts', 'digs', 'coins', 'spent'])", int("newData.child('digs')", 0, 2000), int("newData.child('coins')", 0, GUEST_IMPORT_CAP),
  `(!${U}.exists() || (${U}.child('stats').child('digs').val() === 0 && !${U}.child('lastBuy').exists()))`, `newData.child('coins').val() === ${I}.child('coins').val() - (${U}.child('coins').exists() ? ${U}.child('coins').val() : 0)`,
  `newData.child('coins').val() + ${TYPES.map(t => `newData.child('spent').child('${t}').val()`).join(' + ')} <= ${digs} * 700`, `newData.child('coins').val() + ${TYPES.map(t => `newData.child('spent').child('${t}').val()`).join(' + ')} <= ${GUEST_IMPORT_CAP}`,
  `${I}.child('stats').child('digs').val() === ${digs}`, `${I}.child('stats').child('best').val() <= ${MAX_DEPTH}`, `${I}.child('stats').child('totalDepth').val() <= ${digs} * ${MAX_DEPTH}`, `${I}.child('stats').child('motherlodes').val() <= ${digs} * 7`, `${I}.child('stats').child('streak').val() <= ${digs}`,
  `${I}.child('stats').child('mpGames').val() <= ${digs}`, ...Object.keys(MODES).flatMap(m => ['wins', 'losses'].map(w => `(!${I}.child('stats').child('${w}').child('${m}').exists() || ${I}.child('stats').child('${w}').child('${m}').val() <= ${digs})`)),
].join(' && ');
const spent = { $other: deny }; // the value of the items that came along, one sum per kind
for (const type of TYPES) spent[type] = { '.validate': `newData.val() === ${ALL_ITEMS.filter(i => i.type === type && i.price > 0).map(i => `(newData.parent().parent().parent().child('owned').child('${i.id}').exists() ? ${i.price} : 0)`).join(' + ') || 0}` };

const presence = member => ({
  online: { $uid: { '.write': and(mine, `${member}.child('players').child($uid).exists()`, 'newData.isBoolean()') } },
  away: { $uid: { '.write': and(mine, `${member}.child('players').child($uid).exists()`, '(!newData.exists() || newData.val() === now)') } },
});
const rules = { rules: {
  '.read': false, '.write': false,
  users: { $uid: {
    '.read': mine,
    name: { '.write': and(mine, 'newData.exists()'), '.validate': `${text('newData', 2, 20)} && !newData.val().beginsWith(' ') && !newData.val().endsWith(' ')` },
    createdAt: { '.write': and(mine, '!data.exists()', 'newData.val() === now'), '.validate': 'newData.isNumber()' },
    coins: { '.write': and(mine, int('newData', 0), `((!data.exists() && newData.val() === 0) || (${buying}) || (${digging}) || (${importing}))`), '.validate': int('newData', 0) },
    owned, equip: { '.write': and(mine, '!data.exists()', "newData.hasChildren(['digger', 'skin', 'trail', 'reveal'])"), ...Object.fromEntries(Object.entries(equip).map(([k, v]) => [k, k === '$other' ? v : { ...v, '.validate': `newData.isString() && (newData.val() === '${DEFAULTS[k]}' || (newData.val().beginsWith('${DEFAULTS[k].slice(0, 2)}') && newData.parent().parent().child('owned').child(newData.val()).val() === true))` }])) },
    stats: { '.write': and(mine, `((!data.exists() && ${zeroStats}) || (${digging}) || (${importing}))`),
      digs: num(0), best: num(0, MAX_DEPTH), totalDepth: num(0), motherlodes: num(0), streak: num(0), lastDaily: num(0), mpGames: num(0),
      tiers: { ...Object.fromEntries(TIERS.map(t => [String(t.id), num(0)])), $other: deny }, wins: { ...Object.fromEntries(Object.keys(MODES).map(m => [m, num(0)])), $other: deny }, losses: { ...Object.fromEntries(Object.keys(MODES).map(m => [m, num(0)])), $other: deny }, $other: deny },
    lastBuy: { '.write': and(mine, "newData.child('ts').val() === now", "newData.child('id').isString()", "!data.parent().child('owned').child(newData.child('id').val()).exists()", "newData.parent().child('owned').child(newData.child('id').val()).val() === true"), id: { '.validate': text('newData', 3, 40) }, ts: { '.validate': 'newData.isNumber()' }, price, $other: deny },
    lastDig: { '.write': and(mine, "newData.child('ts').val() === now", "newData.child('id').isString()", "!root.child('history').child($uid).child(newData.child('id').val()).exists()", "newData.parent().parent().parent().child('history').child($uid).child(newData.child('id').val()).child('ts').val() === now"), id: { '.validate': text('newData', 2, 40) }, ts: { '.validate': 'newData.isNumber()' }, $other: deny },
    imported: { '.write': importWrite, ts: { '.validate': 'newData.isNumber()' }, digs: num(0), coins: num(0), spent, $other: deny },
    $other: deny,
  } },
  history: { $uid: { '.read': mine, '.indexOn': ['ts'], $id: { '.write': historyWrite, '.validate': `${E}.child('old').exists() || (${historyStats} && ${streak})`, ...historyFields } } },
  // Create-only: once a question set is booked it can never be booked again, on any device. This is what rules out repeats.
  seen: { $uid: { '.read': mine, $pack: { '.write': and(mine, '!data.exists()', 'newData.val() === now', '$pack.length <= 40', '$pack.matches(/^[A-Za-z0-9_-]+$/)'), '.validate': 'newData.isNumber()' } } },
  // One entry per player per day; it must match the dig that was just saved.
  daily: { $day: { '.read': "query.orderByChild === 'depth' && query.limitToLast <= 100", '.indexOn': ['depth'], $uid: {
    '.read': mine,
    '.write': and(mine, '!data.exists()', "newData.child('ts').val() === now", "newData.child('name').val() === newData.parent().parent().parent().child('users').child($uid).child('name').val()", "newData.child('dig').isString()", "newData.parent().parent().parent().child('history').child($uid).child(newData.child('dig').val()).child('packId').val() === 'd' + $day", "newData.parent().parent().parent().child('history').child($uid).child(newData.child('dig').val()).child('depth').val() === newData.child('depth').val()"),
    name: { '.validate': text('newData', 2, 20) }, depth: num(0, MAX_DEPTH), dig: { '.validate': text('newData', 2, 40) }, ts: { '.validate': 'newData.isNumber()' }, $other: deny } } },
  reports: { $id: { '.write': "auth != null && !data.exists() && newData.child('uid').val() === auth.uid && newData.child('ts').val() === now && newData.hasChildren(['uid', 'ts', 'packId', 'qid', 'prompt', 'text'])",
    uid: { '.validate': text('newData', 1, 128) }, ts: { '.validate': 'newData.isNumber()' }, packId: { '.validate': text('newData', 1, 40) }, qid: { '.validate': text('newData', 1, 80) }, prompt: { '.validate': text('newData', 1, 160) }, text: { '.validate': text('newData', 1, 90) }, $other: deny } },
  // Multiplayer state is written by the referee only. Players see their own rooms and matches; the secret half (srv) is never readable.
  rooms: { $code: { '.read': "auth != null && data.child('players').child(auth.uid).exists()", ...presence("root.child('rooms').child($code)") } },
  matches: { $id: { pub: { '.read': "auth != null && data.child('players').child(auth.uid).exists()", ...presence("root.child('matches').child($id).child('pub')") } } },
  queue: { $mode: { $uid: { '.read': mine, '.write': and(mine, 'data.exists()', '!newData.exists()') } } },
  active: { $uid: { '.read': mine } },
  // How many digs the busiest player has used, so the question generator knows when to add more.
  usage: { '.read': true, solo: { '.write': 'auth != null && newData.isNumber() && newData.val() === (data.exists() ? data.val() : 0) + 1' } },
  gc: { m: { '.indexOn': '.value' }, r: { '.indexOn': '.value' } },
} };
const json = JSON.stringify(rules, null, 1) + '\n'; fs.writeFileSync(path.join(root, 'database.rules.json'), json);
// The multiplayer bots wear random shop items; they only need the ids.
fs.writeFileSync(path.join(root, 'functions/referee/looks.json'), JSON.stringify(Object.fromEntries(TYPES.map(t => [t, ALL_ITEMS.filter(i => i.type === t).map(i => i.id)]))));
console.log(`Database rules written (${ALL_ITEMS.length} shop items, ${(json.length / 1024).toFixed(0)} KB).`);
