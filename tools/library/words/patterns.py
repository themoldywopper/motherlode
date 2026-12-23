"""Spelling-pattern questions (strict matching: word:true)."""
from base import *
B = load(); W = B['W']; L = B['level']; PR = B['pron']
ORDER = sorted(W, key=lambda w: (-W[w], len(w), w))
FAM = [w for w in ORDER if W[w] >= 2.6 and L[w] <= 70]      # words most adults know
FAMSET = set(FAM)
VOW = set('aeiou')
def pop(ws): return sorted(ws, key=lambda w: (-W[w], len(w), w))
def nfam(ws): return sum(w in FAMSET for w in ws)
AZ = 'abcdefghijklmnopqrstuvwxyz'
def U(s): return s.upper()

def overlap(a, b):
    a, b = set(a), set(b); return len(a & b) / max(1, len(a | b))

# ---------------------------------------------------------------- starts with
S = Writer('starts')
pre = collections.defaultdict(list)
for w in ORDER:
    for n in (1, 2, 3, 4):
        if len(w) > n: pre[w[:n]].append(w)
for l in 'jkqvxyzu':
    if len(pre[l]) <= 4200: S.add(f'word|starts={l}', f'Name a word that starts with {U(l)}', pre[l], 'word.starts1', 5 if l not in 'xq' else 4, word=True)
for p in sorted((p for p in pre if len(p) == 2), key=lambda p: -nfam(pre[p])):
    a = pre[p]
    if nfam(a) >= 18 and 35 <= len(a) <= 4200:
        q = 5 if nfam(a) >= 250 else 4 if nfam(a) >= 60 else 3 if nfam(a) >= 30 else 2
        S.add(f'word|starts={p}', f'Name a word that starts with {U(p)}', a, 'word.starts2', q, word=True, alt=[f'Name a word beginning with {U(p)}'])
c3 = [p for p in pre if len(p) == 3 and nfam(pre[p]) >= 22 and len(pre[p]) >= 40]
c3.sort(key=lambda p: -nfam(pre[p]))
for p in c3[:560]:
    a = pre[p]; n = nfam(a)
    par = pre[p[:2]]
    if len(a) > .7 * len(par): continue
    q = 4 if n >= 45 else 3
    S.add(f'word|starts={p}', f'Name a word that starts with {U(p)}', a, 'word.starts3', q, word=True, alt=[f'Name a word beginning with {U(p)}'])
PREF = '''over under out up down fore after anti auto counter cross down extra hyper inter intra macro mega micro mid mini multi non para poly post pre pro pseudo semi
 sub super tele trans tri ultra uni bio geo hydro photo psycho thermo electro aero astro mono neo ortho self hand head back water fire
 with some any every mis dis en em il im ir un re co contra circum bene mal omni pan peri retro socio techno trans vice hetero homo iso kilo milli nano infra'''.split()
for p in PREF:
    if len(p) < 4: continue
    a = [w for w in ORDER if w.startswith(p) and w != p]
    if p in ('fire', 'water', 'hand', 'head', 'back'): continue   # covered by the phrase questions
    if nfam(a) >= 8 and 25 <= len(a) <= 2600:
        S.add(f'word|starts={p}', f'Name a word that starts with {U(p)}', a, 'word.prefix', 4 if nfam(a) >= 30 else 3, word=True)
S.save()

# ------------------------------------------------------------------ ends with
E_ = Writer('ends')
suf = collections.defaultdict(list)
for w in ORDER:
    for n in (1, 2, 3, 4, 5):
        if len(w) > n: suf[w[-n:]].append(w)
for l in 'abcfhijkmopuvwxz':
    a = suf[l]
    if nfam(a) >= 15 and 40 <= len(a) <= 4200: E_.add(f'word|ends={l}', f'Name a word that ends with {U(l)}', a, 'word.ends1', 5 if nfam(a) > 150 else 3, word=True, alt=[f'Name a word whose last letter is {U(l)}'])
def nested_ok(s, a):
    """skip an ending that is nearly the same set as a longer or shorter one"""
    for k in E_.done:
        if (k.endswith(s) or s.endswith(k)) and overlap(a, E_.done[k]) > .6: return False
    return True
E_.done = {}
c = []
for s, a in suf.items():
    if len(s) < 2: continue
    n = nfam(a)
    if n < (14 if len(s) == 2 else 12) or len(a) < 30 or len(a) > 3600: continue
    # plain plurals and past tenses are dull; keep only a few
    if len(s) >= 3 and (s.endswith('ed') and s not in ('eed', 'need', 'seed', 'reed', 'shed', 'bred') or s.endswith('s') and not s.endswith(('ss', 'us', 'is', 'ous', 'ips', 'ops', 'ics', 'ays', 'ers')) ): continue
    if len(s) >= 4 and s.endswith('ing') : 
        if s not in ('ling', 'king', 'ring', 'ting', 'ping', 'ning', 'thing'): continue
    c.append((n * (1.0 if len(s) == 3 else .8 if len(s) == 2 else .55 if len(s) == 4 else .35), s))
c.sort(reverse=True)
for _, s in c:
    a = suf[s]
    if len(E_.rows) >= 620: break
    if not nested_ok(s, a): continue
    n = nfam(a); E_.done[s] = a
    E_.add(f'word|ends={s}', f'Name a word that ends with {U(s)}', a, 'word.ends2' if len(s) == 2 else 'word.ends3', 5 if n >= 200 and len(s) < 4 else 4 if n >= 40 else 3, word=True, alt=[f'Name a word ending in {U(s)}'])
E_.save()

# ------------------------------------------------------------------- contains
C = Writer('contains')
sub = collections.defaultdict(list)
for w in ORDER:
    seen = set()
    for n in (2, 3, 4):
        for i in range(len(w) - n + 1): seen.add(w[i:i + n])
    for s in seen: sub[s].append(w)
HIDE = {w for w in W if 3 <= len(w) <= 4 and W[w] >= 3.7 and L[w] <= 35 and w not in {'was', 'are', 'has', 'had', 'did', 'his', 'her', 'she', 'him', 'its', 'our', 'who', 'how', 'why', 'got', 'get', 'ing', 'ted', 'ness', 'ally', 'able', 'less', 'ins', 'ups', 'per', 'con', 'pro', 'ion', 'non', 'est', 'era', 'res', 'des', 'ate', 'den', 'sing', 'king', 'ring', 'ling', 'wing', 'ping', 'ding', 'ting', 'men', 'man', 'ship', 'like', 'over', 'ding', 'edge', 'die', 'dies', 'lies', 'ties', 'ages', 'uses', 'used', 'ices', 'ease', 'ants', 'ates', 'ions', 'tern', 'pers', 'ment', 'dent', 'sent', 'ands', 'ends', 'ears', 'ters', 'nets', 'inch', 'ass', 'sin', 'hell', 'sex', 'kill', 'dead', 'gay', 'fat', 'gun', 'bra'}}
EXTRA_HIDE = 'bee eel ape hen owl ant cow pig rat bat cat dog fox elk emu gnu yak ram ewe cod hip lip gum toe shin chin jaw rib leg arm ear eye pie ham egg tea jam oat rum gin ale wine beer sun moon star ice sky sea lake hill cave gem opal ruby pearl gold iron tin zinc pan pot cup mug jar lid bed cot sofa lamp vest coat hat cap tie belt sock shoe boot car bus van cab tram taxi ship boat raft oar bell drum lute lyre harp horn viol ace king queen jack one two six ten nine red tan pink blue grey teal rose lily iris fern moss tree oak elm ash fir pine palm reed corn rice bean pea leek kale'.split()
hide = [w for w in dict.fromkeys(EXTRA_HIDE + pop(HIDE)) if w in W or w in ('viol',)]
for h in hide:
    a = [w for w in sub.get(h, []) if w != h]
    # at least some hits must hide the word in the middle, not just carry it as a prefix
    inner = [w for w in a if not w.startswith(h)]
    if nfam(a) < 14 or len(a) < 30 or len(inner) < 12 or len(a) > 2600: continue
    if overlap(a, pre.get(h, [])) > .6 or overlap(a, suf.get(h, [])) > .6: continue
    if len(C.rows) >= 420: break
    q = 5 if h in EXTRA_HIDE and nfam(a) >= 30 else 4 if nfam(a) >= 25 else 3
    C.add(f'word|contains={h}', f'Name a longer word with {U(h)} hidden inside it', a, 'word.hidden', q, word=True, alt=[f'Name a longer word that contains the word {U(h)}'])
odd = []
for s, a in sub.items():
    n = nfam(a)
    if s in C.keys or f'word|contains={s}' in C.keys or s in W: continue
    if len(s) == 2 and n >= 12 and 30 <= len(a) <= 1600: odd.append((s, a, n))
    if len(s) == 3 and n >= 30 and 60 <= len(a) <= 1500 and not (s.endswith('s') and s[-2] not in 'aeious'):
        if overlap(a, pre.get(s, [])) > .5 or overlap(a, suf.get(s, [])) > .5: continue
        odd.append((s, a, n))
two = sorted([o for o in odd if len(o[0]) == 2], key=lambda o: -o[2])
three = sorted([o for o in odd if len(o[0]) == 3], key=lambda o: -o[2])
for s, a, n in two[:110]:
    C.add(f'word|contains={s}', f'Name a word with the letters {U(s)} side by side', a, 'word.pair', 3 if n >= 40 else 2, word=True, alt=[f'Name a word that contains {U(s)}'])
used = []
for s, a, n in three:
    if len(used) >= 230: break
    if any((s[:2] == t[1:] or s[1:] == t[:2]) and overlap(a, x) > .5 for t, x in used): continue
    used.append((s, a))
    C.add(f'word|contains={s}', f'Name a word with the letters {U(s)} in a row', a, 'word.triple', 4 if n >= 120 else 3, word=True, alt=[f'Name a word that contains {U(s)}'])
C.save()

# --------------------------------------------------------- length and position
N = Writer('length')
byn = collections.defaultdict(list)
for w in ORDER: byn[len(w)].append(w)
num = {2: 'two', 3: 'three', 4: 'four', 5: 'five', 6: 'six', 7: 'seven', 8: 'eight', 9: 'nine', 10: 'ten', 11: '11', 12: '12'}
N.add('word|len=2', 'Name a two-letter word', byn[2], 'word.length', 5, word=True)
N.add('word|len=3', 'Name a three-letter word', byn[3], 'word.length', 5, word=True)
for l in AZ:
    for n in range(3, 11):
        a = [w for w in byn[n] if w[0] == l]; k = nfam(a)
        if k < (12 if n < 5 else 18) or len(a) < 20 or len(a) > 3000: continue
        q = 5 if n in (4, 5) and k >= 60 else 4 if k >= 35 and n < 9 else 3
        N.add(f'word|len={n}|starts={l}', f'Name {"an" if n == 8 else "a"} {num[n]}-letter word that starts with {U(l)}', a, 'word.len.start', q, word=True)
    for n in range(3, 8):
        a = [w for w in byn[n] if w[-1] == l]; k = nfam(a)
        if k < 14 or len(a) < 20 or l in 'sd' and n > 5: continue
        N.add(f'word|len={n}|ends={l}', f'Name a {num[n]}-letter word that ends with {U(l)}', a, 'word.len.end', 4 if k >= 60 else 3, word=True)
    for n, word_ in ((3, 'three'), (5, 'five'), (7, 'seven')):
        a = [w for w in byn[n] if w[n // 2] == l]; k = nfam(a)
        if k >= 14 and len(a) >= 20: N.add(f'word|len={n}|mid={l}', f'Name a {word_}-letter word with {U(l)} in the middle', a, 'word.len.mid', 4 if k >= 50 and n < 7 else 3, word=True)
    for n in (4, 5, 6):
        a = [w for w in byn[n] if w[1] == l]; k = nfam(a)
        if k >= 14 and len(a) >= 20: N.add(f'word|len={n}|second={l}', f'Name a {num[n]}-letter word whose second letter is {U(l)}', a, 'word.len.second', 4 if k >= 80 else 3, word=True)
    if l in 'jkqvwxyzbfghmpc':
        for n in (4, 5, 6, 7):
            a = [w for w in byn[n] if l in w]; k = nfam(a)
            if k >= 14 and len(a) >= 20: N.add(f'word|len={n}|has={l}', f'Name a {num[n]}-letter word that contains {"an" if l in "fhmx" else "a"} {U(l)}', a, 'word.len.has', 4 if k >= 40 else 3, word=True)
N.save()

# ------------------------------------------------------------- starts and ends
P = Writer('startend')
se = collections.defaultdict(list)
for w in ORDER:
    if len(w) > 1: se[w[0] + w[-1]].append(w)
cc = [(nfam(a), k) for k, a in se.items() if nfam(a) >= 22 and 40 <= len(a) <= 2600 and k[1] not in 's']
cc.sort(reverse=True)
for n, k in cc[:360]:
    x, y = k
    p = f'Name a word that starts and ends with {U(x)}' if x == y else f'Name a word that starts with {U(x)} and ends with {U(y)}'
    P.add(f'word|starts={x}|ends={y}', p, se[k], 'word.startend', 4 if n >= 50 else 3, word=True)
P.save()

# ------------------------------------------------------------- double letters
D = Writer('double')
for l in AZ:
    dd = l * 2
    a = [w for w in ORDER if dd in w]; k = nfam(a)
    if 20 <= len(a) and k >= 3:
        if len(a) <= 4500: D.add(f'word|double={l}', f'Name a word with a double {U(l)}', a, 'word.double', 5 if k >= 150 else 4 if k >= 60 else 2, word=True, alt=[f'Name a word that contains {U(dd)}'])
        for s in AZ:
            b = [w for w in a if w[0] == s]; kb = nfam(b)
            if kb >= 16 and len(b) >= 30: D.add(f'word|double={l}|starts={s}', f'Name a word with a double {U(l)} that starts with {U(s)}', b, 'word.double.start', 4 if kb >= 30 else 3, word=True)
        for n in (4, 5, 6):
            b = [w for w in a if len(w) == n]; kb = nfam(b)
            if kb >= 14 and len(b) >= 20: D.add(f'word|double={l}|len={n}', f'Name a {num[n]}-letter word with a double {U(l)}', b, 'word.double.len', 4 if kb >= 30 else 3, word=True)
dbl = re.compile(r'(.)\1')
two2 = [w for w in ORDER if len(dbl.findall(w)) >= 2]
D.add('word|doubles=2', 'Name a word with two different sets of double letters', [w for w in two2 if len(set(dbl.findall(w))) >= 2], 'word.double2', 4, word=True)
for s in AZ:
    b = [w for w in two2 if w[0] == s and len(set(dbl.findall(w))) >= 2]
    if nfam(b) >= 14 and len(b) >= 30: D.add(f'word|doubles=2|starts={s}', f'Name a word starting with {U(s)} that has two different double letters', b, 'word.double2', 3, word=True)
D.save()
