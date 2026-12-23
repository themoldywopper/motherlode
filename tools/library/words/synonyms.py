"""Synonyms: 'Name another word for HAPPY'. Moby Thesaurus (public domain) + WordNet, cleaned by closeness."""
from base import *
from wordfreq import zipf_frequency
B = load(); W = B['W']; L = B['level']; SYN = B['syn']; LEM = B['lem']; TAG = B['tag']; MOBY = B['moby']; LM = B['lemma']; INF = B['infl']; VAR = B['var']; PR = B['pron']
MS = {h: set(v) for h, v in MOBY.items() if h.islower()}
rev = collections.defaultdict(set)
for h, v in MS.items():
    for x in v: rev[x].add(h)
kids = collections.defaultdict(list)
for i, s in SYN.items():
    for r, t, _ in s[3]:
        if r in ('@', '@i'): kids[t].append(i)
def low(i): return [w for w in SYN[i][2] if w == w.lower()]
def posof(w): return {i[0] for i in LEM.get(w, [])}
def stem(w):
    w = re.sub(r'[^a-z]', '', w)
    for s in ('fulness', 'lessness', 'ingly', 'edly', 'iness', 'ously', 'ation', 'ition', 'ness', 'ment', 'able', 'ible', 'ally', 'less', 'ful', 'ing', 'ity', 'ous', 'ive', 'ied', 'ily', 'est', 'ion', 'ant', 'ent', 'ism', 'ist', 'ly', 'ed', 'er', 'al', 'ic', 'es', 's', 'y', 'e'):
        if w.endswith(s) and len(w) - len(s) >= 3: return w[:-len(s)]
    return w
def related_form(h, w):
    a, b = stem(h), stem(w)
    if a == b: return True
    if len(h) >= 4 and re.search(rf'\b{re.escape(h)}', w): return True
    n = min(len(a), len(b)); return n >= 5 and a[:n] == b[:n]
def pz(w):
    if ' ' in w or '-' in w:
        t = re.split(r'[ \-]', w)
        c = [B['big'].get(a + ' ' + b) for a, b in zip(t, t[1:])]
        if all(c): return min(math.log10(x / 1.0247e12 * 1e9) for x in c)
        return .3 * min(zipf_frequency(x, 'en') for x in t)
    return W.get(w, 0)
BADH = set('''thing things stuff something anything nothing everything somebody everybody anybody nobody one ones man men woman women boy girl god lord christ jesus year years day days week month monday name number like get got go going gone went come came put set make made do done have having had take took taken be been being say said tell told see saw seen know known knew think thought use used want wanted need way back time times well just also even still much many more most less least other others another same such own very too rather quite almost already always never often sometimes usually maybe perhaps here there where when why how then than now today tomorrow yesterday tonight soon later early late ago once twice first second third last next above below under over between among through during before after since until while against toward towards across along around behind beside beyond inside outside within without upon about off out up down in on at by for from of to with and or but if because although though however therefore thus hence indeed actually really simply certainly probably possibly especially particularly generally finally recently currently immediately suddenly quickly slowly easily nearly mostly mainly merely truly
 black white indian chinese russian asian european american british english french german spanish african latin roman greek jewish christian muslim islamic negro
 sex gay breast rape virgin drug drugs marijuana cocaine heroin weed gun kill killing murder suicide dead die dying death corpse terrorist terrorism bomb gang prostitute mistress lover naked strip womb bladder bowel urine drunk drunken alcoholic addict addicted junkie idiot moron stupid dumb fool foolish crazy insane mad madness lunatic mental ugly fat obese midget dwarf blind deaf crippled disabled handicapped bastard damn hell crap shit piss snot
 being oh yes no okay ok hey hi hello thanks please ah
 zero two three four five six seven eight nine ten eleven twelve hundred thousand million billion dozen'''.split())
def polarity(w): return bool(re.match(r'(un|in|im|dis|non|anti)', w))
def antonyms(h):
    s = set()
    for i in LEM.get(h, []):
        for r, t, st in SYN[i][3]:
            if r == '!': s |= {x.lower() for x in SYN[t][2]}
    return s
def score(h):
    ids = LEM.get(h, [])
    tot = sum(TAG.get((h, i), 0) for i in ids) + .001
    ph = collections.Counter()
    for k, i in enumerate(ids): ph[i[0]] += TAG.get((h, i), 0) / tot + .02 / (k + 1)
    good = {p for p, v in ph.items() if v >= .18} or {ids[0][0]}
    C = collections.Counter(); wnrel = set()
    for k, i in enumerate(ids):
        if i[0] not in good: continue
        w0 = 1 / (1 + .32 * k)
        for x in low(i):
            if x != h: C[x] += 3.2 * w0; wnrel.add(x)
        for r, t, _ in SYN[i][3]:
            if r == '&':
                for x in low(t): C[x] += 2.0 * w0; wnrel.add(x)
                for r2, t2, _ in SYN[t][3]:
                    if r2 == '&' and t2 != i:
                        for x in low(t2): C[x] += .7 * w0
            elif r in ('@',) and k < 4:
                for x in low(t): C[x] += .8 * w0
                if i[0] == 'v':
                    for sib in kids[t][:60]:
                        for x in low(sib): C[x] += .25 * w0
            elif r == '*' or r == '^' or r == '$':
                for x in low(t): C[x] += 1.0 * w0; wnrel.add(x)
        if i[0] in 'nv' and k < 4 and len(kids[i]) <= 60:
            for t in kids[i]:
                for x in low(t): C[x] += (1.1 if i[0] == 'v' else .8) * w0
    T = MS.get(h, set()) | {h}
    cand = set(MS.get(h, ())) | rev.get(h, set())
    nT = len(T)
    for x in cand:
        if not x.islower(): continue
        TX = MS.get(x)
        if TX:
            c = len(T & TX) / math.sqrt(nT * (len(TX) + 1)); C[x] += 5.0 * c + (.5 if h in TX and x in T else 0)
        else:
            RX = rev.get(x, ())
            c = sum(1 for y in RX if y in T) / math.sqrt(max(4, len(RX)) * nT); C[x] += 4.2 * c
    ant = antonyms(h) | {h}
    for a in list(ant):
        if a in LEM:
            for i in LEM[a]:
                for r, t, st in SYN[i][3]:
                    if r == '!' : pass
    out = []
    for x, s in C.items():
        if s < 1.3 or x in ant or x == h or x in ('queer', 'gay', 'virgin', 'blind drunk', 'colored', 'coloured', 'exotic dancer', 'white', 'black') : continue
        t = re.split(r'[ \-]', x)
        if len(t) > 3 or not re.fullmatch(r"[a-z]+(?:[ \-'][a-z]+)*", x): continue
        if len(t) == 1 and x not in W: continue
        if len(t) > 1 and (pz(x) < .9 and x not in wnrel): continue
        if bad_phrase(x) if len(t) > 1 else bad(x): continue
        if related_form(h, x): continue
        px = posof(x)
        if px and not (px & good): continue
        if not px:
            if len(t) > 1 and s < 1.7: continue
            if len(t) == 1:
                lm = {b for b, p in LM.get(x, ())}
                if lm and x not in lm: continue          # inflected form of another word
                if s < 1.5: continue
        else:
            # skip bare inflections that WordNet lists only by accident (e.g. plurals)
            if len(t) == 1 and any(b != x and p == 'N' for b, p in LM.get(x, ())) and s < 2: continue
        z = pz(x)
        if z >= 4.4 and s < 1.75: continue               # very common word, loose link
        out.append((min(s, 6.0) * .95 + min(z, 5.0) * .62, x, s))
    out.sort(reverse=True)
    res = []; have = set()
    for r, x, s in out:
        if x in have: continue
        al = []
        for v in sorted(VAR.get(x, ()), key=lambda v: -W.get(v, 0)):
            if v in W and v not in have and abs(len(v) - len(x)) <= 3: al.append(v)
        have |= {x, *al}
        res.append('|'.join([x] + al[:4]))
    return res, good
heads = [w for w in W if 3 <= len(w) <= 12 and W[w] >= 3.45 and L[w] <= 40 and w in LEM and w in MS and w not in BADH and not bad(w)]
def headrank(w):
    c = sum(TAG.get((w, i), 0) for i in LEM[w]); pos = posof(w)
    return W[w] + .25 * math.log10(1 + c) + (.55 if 'a' in pos else 0) + (.3 if 'v' in pos else 0)
def infl_form(w):
    lm = LM.get(w, ())
    return any(b != w and b in W for b, p in lm) and not any(TAG.get((w, i), 0) >= 6 for i in LEM[w] if i[0] == 'a')
heads = [w for w in heads if not infl_form(w) and not (w.endswith('ly') and posof(w) == {'r'})]
heads.sort(key=lambda w: -headrank(w))
print('heads', len(heads))
if __name__ == '__main__':
    if len(sys.argv) > 1:
        for h in sys.argv[1:]:
            a, g = score(h); print(h.upper(), g, len(a), '::', '; '.join(a[:26]), ' ... ', '; '.join(a[len(a)//2:len(a)//2+8]), '...', '; '.join(a[-8:]))
        sys.exit()
    S = Writer('synonyms'); kept = []
    for h in heads:
        if len(S.rows) >= 2450: break
        a, good = score(h)
        if len(a) < 20: continue
        a = a[:420]
        s = {x.split('|')[0] for x in a}; t30 = {x.split('|')[0] for x in a[:40]}
        dup = False
        for t, u in kept:
            if len(s & t) > .5 * len(s | t) or len(t30 & u) > 26: dup = True; break
        if dup: continue
        kept.append((s, t30))
        z = W[h]; fam = sum(pz(x.split('|')[0]) >= 3.3 for x in a[:60])
        q = 5 if z >= 4.7 and fam >= 24 else 4 if z >= 4.0 and fam >= 12 else 3
        S.add(f'synonym|{h}', f'Name another word for {h.upper()}', a, 'word.synonym', q, alt=[f'Name a synonym of {h.upper()}'])
    S.save()
