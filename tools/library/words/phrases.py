"""Compound words and phrases: 'starts with FIRE', 'ends with BALL', and WordNet 'kinds of'."""
from base import *
from wordfreq import zipf_frequency
B = load(); W = B['W']; L = B['level']; SYN = B['syn']; LEM = B['lem']; BIG = B['big']; TAG = B['tag']; LM = B['lemma']
def fold(s): return re.sub(r"[ \-']", '', s)
TOT = 1.0247e12
def zbig(c): return math.log10(c / TOT * 1e9)
nouns = {w for w, ids in LEM.items() if ids[0][0] == 'n' or any(i[0] == 'n' for i in ids)}
STOP = set('a an the and or of to in on at by for with from as is are was were be been it its this that these those he she we they you i my your his her our their not no if but so than then has have had do does did will would can could may might must shall should all any some each every both few many more most other such what which who whom whose when where why how also only just very too here there new used using via per etc re vs one two three click view'.split())
uni = {}
for line in open(X + '/ws/wordsegment/unigrams.txt', encoding='utf-8'):
    a, _, c = line.rstrip('\n').partition('\t')
    if a in W: uni[a] = int(c)
P = {}                                   # folded -> [display, popularity]
def put(s, z):
    if bad_phrase(s) or len(s) > 32 or len(s) < 4: return
    k = fold(s)
    if k in P:
        if z > P[k][1]: P[k][1] = z
        return
    P[k] = [s, z]
for w, z in W.items():
    if len(w) >= 4: put(w, z)
def est(t):                               # popularity of a phrase from its bigrams
    zs = []
    for a, b in zip(t, t[1:]):
        c = BIG.get(a + ' ' + b, 0)
        zs.append(zbig(c) if c else None)
    if all(z is not None for z in zs): return round(min(zs) - .5 * (len(t) - 2), 2)
    m = min(zipf_frequency(x, 'en') for x in t)
    return round(max(.05, min(1.6, .32 * m) - .3 * sum(z is None for z in zs) * (len(t) - 2)), 2)
npl = 0
for w, ids in LEM.items():
    if ' ' in w or '-' in w:
        # keep only phrases that WordNet writes in lower case
        if not any(w in SYN[i][2] for i in ids): continue
        if not re.fullmatch(r"[a-z]+(?:[ \-'][a-z]+)+", w): continue
        t = re.split(r"[ \-]", w)
        if len(t) > 4: continue
        put(w, est([x.replace("'", '') for x in t]) + .15)
for w in B['comp']:
    t = re.split(r"[ \-]", w)
    if len(t) > 2 and set(t[1:-1]) & {'the', 'a', 'an', 'one', "one's", 'your', 'his', 'my', 'their', 'for', 'at', 'from', 'with', 'as', 'or'}: continue
    if t[0] in ('in', 'on', 'by', 'any') and len(t) > 2: continue
    if len(t) > 3 or any(len(x) < 2 for x in t) or not all(x.replace("'", '') in W or x in ('a', 'the') for x in t): continue
    if t[0] in STOP and t[0] not in ('all', 'one', 'two', 'three', 'any', 'no', 'in', 'on', 'by', 'every', 'some', 'new', 'other', 'here', 'there', 'after', 'over'): continue
    put(w, est([x.replace("'", '') for x in t]))
# Wikipedia article titles written in lower case ("Fire hydrant") are real, current phrases (CC BY-SA)
SPAM = re.compile(r'\b(teens?|bondage|posing|milf|swingers?|erotica?|orgy|gay|lesbian|list|index|timeline|outline|comparison|history of)\b')
TI = SRC + '/titles.tsv'
for line in open(TI, encoding='utf-8') if os.path.exists(TI) else ():
    w, _, by = line.rstrip('\n').partition('\t')
    w = w.lower(); t = re.split(r"[ \-]", w)
    if int(by or 0) < 700 or not all(x in W and L[x] <= 70 for x in t) or SPAM.search(w): continue
    if t[0] in STOP - {'all', 'one', 'two', 'three', 'no', 'new', 'every', 'here', 'both', 'how', 'only'}: continue
    put(w, est(t) + min(.5, .12 * math.log10(int(by) / 500))); npl += 1
P = {k: v for k, v in P.items() if not SPAM.search(v[0])}
print('phrases', len(P), 'collocations', npl)
# plurals folded by the engine are dropped when the singular is present
NOBASE = set('gay sexy drug drugs marijuana kill killer murder blood dead death die gun jew teen girl girls virgin sin hell rape corpse weed womb bomb terror horny breast bosom hooker slave idiot'.split()) - {'blood', 'dead', 'death', 'bomb', 'kill', 'die'}
def dropplural(ks):
    s = set(ks); out = []
    for k in ks:
        if k.endswith('s') and not k.endswith('ss') and (k[:-1] in s or k.endswith('es') and k[:-2] in s or k.endswith('ies') and k[:-3] + 'y' in s): continue
        out.append(k)
    return out
byp = collections.defaultdict(list); bys = collections.defaultdict(list)
for k in P:
    for n in range(3, 9):
        if len(k) > n: byp[k[:n]].append(k); bys[k[-n:]].append(k)
def inflected(w): return any(b != w and b in W and W[b] >= 2.5 for b, p in LM.get(w, ())) and not (TAG.get((w, (LEM.get(w) or ['x'])[0]), 0) >= 5 and not w.endswith('s'))
base = [w for w in W if 3 <= len(w) <= 8 and W[w] >= 3.4 and L[w] <= 40 and w not in STOP and w not in NOBASE and not inflected(w)]
# a "real compound": the remainder is itself a word
def real_start(w, k): r = k[len(w):]; return ' ' in P[k][0] or '-' in P[k][0] or (r in W and len(r) >= 3 and W[r] >= 2.6 and L[r] <= 60)
def real_end(w, k): r = k[:-len(w)]; return ' ' in P[k][0] or '-' in P[k][0] or (r in W and len(r) >= 2 and W[r] >= 2.6 and L[r] <= 60)
SUFFIXY = set('able ment ness less like ship ward wise ing ion age ate ant ent ism ist ish ous ive ity ize ise ted ting ring king ling sing ping wing man men ten den ton son red hood'.split()) - {'king', 'wing', 'ring', 'man', 'son', 'hood', 'ship', 'red', 'like'}
H = Writer('phrases')
kept = []
def near(a):
    s = set(a[:400])
    for t in kept:
        if len(s & t) > .55 * min(len(s), len(t)) and len(s & t) / len(s | t) > .5: return True
    kept.append(s); return False
def build(tab, real, how):
    c = []
    for w in base:
        if bad(w): continue
        ks = tab.get(w, []) if len(w) >= 3 else []
        if len(ks) < 20: continue
        # literal matches must really carry the word, not only its letters
        cut = (lambda k: P[k][0][len(w):len(w) + 1] in (' ', '-') or real(w, k) or (k in W)) if how == 's' else (lambda k: P[k][0][-len(w) - 1:-len(w)] in (' ', '-') or real(w, k) or (k in W))
        ks = dropplural(sorted((k for k in ks if cut(k)), key=lambda k: (-P[k][1], len(k), k)))
        rl = [k for k in ks if real(w, k)]
        fm = sum(P[k][1] >= 2.2 for k in rl)
        if len(ks) < 20 or len(rl) < 15 or fm < 6 or len(rl) < (.62 if len(w) == 3 else .5) * len(ks): continue
        c.append((fm, w, ks, len(rl)))
    c.sort(key=lambda x: -x[0])
    return c
def display(k): return P[k][0]
st = build(byp, real_start, 's'); en = build(bys, real_end, 'e')
print('candidates', len(st), len(en))
for fm, w, ks, rl in st[:950]:
    a = [display(k) for k in ks][:1500]
    if near(a): continue
    H.add(f'phrase|starts={w}', f'Name a word or phrase that starts with {w.upper()}', a, 'phrase.start', 5 if fm >= 40 else 4 if fm >= 16 else 3, alt=[f'Name a compound word or saying beginning with {w.upper()}'])
for fm, w, ks, rl in en[:1250]:
    if w in SUFFIXY: continue
    a = [display(k) for k in ks][:1500]
    if near(a): continue
    H.add(f'phrase|ends={w}', f'Name a word or phrase that ends with {w.upper()}', a, 'phrase.end', 5 if fm >= 40 else 4 if fm >= 16 else 3, alt=[f'Name something that ends with the word {w.upper()}'])
H.save()
