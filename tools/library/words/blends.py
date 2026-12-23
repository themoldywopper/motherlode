"""Short-word puzzles: N letters plus a two-letter start, end or pair; suffix plus first letter; parts of speech by letter."""
from base import *
B = load(); W = B['W']; L = B['level']; LEM = B['lem']; SYN = B['syn']
ORDER = sorted(W, key=lambda w: (-W[w], len(w), w))
FAMSET = {w for w in ORDER if W[w] >= 2.6 and L[w] <= 70}
nfam = lambda a: sum(w in FAMSET for w in a)
num = {4: 'four', 5: 'five', 6: 'six', 7: 'seven', 8: 'eight'}
AZ = 'abcdefghijklmnopqrstuvwxyz'
Z = Writer('blends'); kept = []
def add(key, p, a, fam, q, alt=None, thr=.6, word=True, mn=20):
    s = set(a[:350])
    for t in kept:
        if min(len(s), len(t)) > .55 * max(len(s), len(t)) and len(s & t) > thr * len(s | t): return
    if Z.add(key, p, a, fam, q, alt=alt, word=word, minimum=mn): kept.append(s)
for n in (5, 4, 6, 7):
    ws = [w for w in ORDER if len(w) == n]
    st = collections.defaultdict(list); en = collections.defaultdict(list); mid = collections.defaultdict(list)
    for w in ws:
        st[w[:2]].append(w); en[w[-2:]].append(w)
        for i in range(1, n - 2): mid[w[i:i + 2]].append(w)
    lim = {5: (150, 90, 90), 4: (60, 45, 40), 6: (110, 60, 50), 7: (90, 30, 0)}[n]; need = {4: 11, 5: 13, 6: 20, 7: 26}[n]
    for tab, k, m in ((st, 'starts', lim[0]), (en, 'ends', lim[1]), (mid, 'contains', lim[2])):
        c = sorted(((nfam(a), s) for s, a in tab.items() if nfam(a) >= need and len(a) >= 20), reverse=True)
        for f, s in c[:m]:
            if k == 'ends' and s in ('ed', 'es', 'ts', 'ns', 'rs', 'ds', 'ls', 'ks', 'ps', 'ms', 'gs', 'ws', 'ys') and n > 4: continue
            a = list(dict.fromkeys(tab[s])); t = {'starts': f'that starts with {s.upper()}', 'ends': f'that ends with {s.upper()}', 'contains': f'with {s.upper()} in the middle'}[k]
            add(f'word|len={n}|{k}={s}', f'Name a {num[n]}-letter word {t}', a, f'word.len{n}.{k}', 4 if f >= 2 * need else 3)
SUF = 'ness less ful able ible ment tion sion ist ism ous ive ish ly ity er or ant ent ance ence ship ize ise ify ate age ary ory ure al ic ty cy en et le ing ed est ine ide ial'.split()
by = collections.defaultdict(list)
for w in ORDER:
    for s in SUF:
        if w.endswith(s) and len(w) > len(s) + 1: by[(s, w[0])].append(w)
for (s, l), a in sorted(by.items(), key=lambda x: -nfam(x[1])):
    if len(s) < 3: continue
    f = nfam(a)
    if f < 14 or len(a) < 30 or len(a) > 2200: continue
    add(f'word|starts={l}|ends={s}', f'Name a word that starts with {l.upper()} and ends with {s.upper()}', a, 'word.suffix.start', 4 if f >= 40 else 3)
# parts of speech, checked against WordNet
pos = {}
for w, ids in LEM.items():
    if w in W and any(w in SYN[i][2] for i in ids): pos[w] = {i[0] for i in ids if w in SYN[i][2]}
for p, nm, art in (('a', 'adjective', 'an'), ('v', 'verb', 'a'), ('r', 'adverb', 'an')):
    ws = [w for w in ORDER if p in pos.get(w, ()) and len(w) > 2]
    for l in AZ:
        a = [w for w in ws if w[0] == l]; f = nfam(a)
        if f >= 10 and 20 <= len(a) <= 2600: add(f'word|pos={nm}|starts={l}', f'Name {art} {nm} that starts with {l.upper()}', a, f'word.{nm}', 5 if f >= 100 else 4 if f >= 30 else 3)
Z.save()
