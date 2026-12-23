"""Princeton WordNet 3.1 loader (npm wordnet-db) with sense frequencies and cross-language coverage counts."""
import re, math, os, pickle, zipfile, collections
from common import SRC, RAW, WORK, pop, cap, bad

D = SRC + '/wn31/package/dict/'
LEX = """adj.all adj.pert adv.all noun.Tops noun.act noun.animal noun.artifact noun.attribute noun.body noun.cognition noun.communication noun.event
noun.feeling noun.food noun.group noun.location noun.motive noun.object noun.person noun.phenomenon noun.plant noun.possession noun.process noun.quantity
noun.relation noun.shape noun.state noun.substance noun.time verb.body verb.change verb.cognition verb.communication verb.competition verb.consumption
verb.contact verb.creation verb.emotion verb.motion verb.perception verb.possession verb.social verb.stative verb.weather adj.ppl""".split()

class Syn:
    __slots__ = ('id', 'pos', 'lex', 'lem', 'ptr', 'gloss')

def load():
    pk = WORK + '/wn.pickle'
    if os.path.exists(pk):
        return pickle.load(open(pk, 'rb'))
    syn = {}
    for pos, fn in (('n', 'noun'), ('v', 'verb'), ('a', 'adj'), ('r', 'adv')):
        for l in open(D + 'data.' + fn, encoding='latin1'):
            if l[0] == ' ':
                continue
            body, _, gloss = l.partition('|')
            t = body.split()
            s = Syn(); s.pos = pos; s.id = pos + t[0]; s.lex = LEX[int(t[1])]; s.gloss = gloss.strip()
            n = int(t[3], 16); i = 4; s.lem = []
            for _ in range(n):
                s.lem.append(re.sub(r'\((?:a|p|ip)\)$', '', t[i])); i += 2
            m = int(t[i]); i += 1; s.ptr = []
            for _ in range(m):
                pp = 'a' if t[i + 2] == 's' else t[i + 2]
                s.ptr.append((t[i], pp + t[i + 1], t[i + 3])); i += 4
            syn[s.id] = s
    sense = collections.defaultdict(list)
    P = {'1': 'n', '2': 'v', '3': 'a', '4': 'r', '5': 'a'}
    for l in open(D + 'index.sense', encoding='latin1'):
        k, off, num, cnt = l.split()
        lem, _, r = k.partition('%')
        sense[lem.lower()].append((P[r[0]] + off, int(num), int(cnt)))
    # languages that have a word for the synset (Open Multilingual Wordnet), keyed by PWN 3.0 offsets
    m30 = {}; m31 = {}
    for l in open(SRC + '/ili30.tab'):
        a, b = l.split(); m30[b.replace('-s', '-a')] = a
    for l in open(SRC + '/ili31.tab'):
        a, b = l.split(); m31[a] = b.replace('-s', '-a')
    langs = collections.defaultdict(set)
    z = zipfile.ZipFile(RAW + '/misc/omw_src.zip')
    for n in z.namelist():
        g = re.search(r'/wn-data-(\w+)\.tab$', n)
        if not g or g.group(1) == 'eng':
            continue
        lang = g.group(1)
        for l in z.read(n).decode('utf8', 'replace').split('\n'):
            if l[:1] == '#' or '\t' not in l:
                continue
            a = l.split('\t')
            if 'lemma' not in a[1]:
                continue
            i = m30.get(a[0].replace('-s', '-a'))
            j = m31.get(i) if i else None
            if j:
                langs[j[-1] + j[:-2]].add(lang)
    nl = {k: len(v) for k, v in langs.items()}
    o = (syn, dict(sense), nl)
    pickle.dump(o, open(pk, 'wb'), protocol=4)
    return o

syn, sense, nlang = load()
hypo = collections.defaultdict(list); inst = collections.defaultdict(list); mero = collections.defaultdict(list)
for _s in syn.values():
    for _p, _t, _x in _s.ptr:
        if _p == '~': hypo[_s.id].append(_t)
        elif _p == '~i': inst[_s.id].append(_t)
        elif _p[0] == '%': mero[_s.id].append((_p, _t))

W = [1, .35, .2, .12, .08, .06, .05, .04, .03, .03]
def share(lem, sid):
    ss = sense.get(lem.lower())
    if not ss:
        return 0.5
    tot = 0; me = None
    for i, num, cnt in ss:
        w = W[min(num - 1, 9)]
        if i[0] != sid[0]: w *= 0.6
        v = cnt + 1.5 * w
        tot += v
        if i == sid: me = v
    return (me if me is not None else 0.05) / tot

import json as _json
FUNC = set("""must can might may will shall would could should or in at as it us who he she we me my an am are is was were be do did does so to on off by if of up out down over no not and but for from
with that this than then there here when where why how what which all any some each both few more most other such own same too very just also only even back now well way get got go make made one two three
right left lot like about after before see say said new first last long little good great own still take come came know think look want give use find tell ask work seem feel try leave call""".split())
FUNC2 = set("must can might may will shall would could should or in at as it us who he she we me my an am are is was were be do did does so to on off by if of and but for from with that this".split())
def _names():
    z = zipfile.ZipFile(RAW + '/misc/corpora.zip'); o = set()
    for n in z.namelist():
        if re.search(r'humans/(firstNames|first_names|englishFirstNames|lastNames)?.*[nN]ames?.*\.json$', n):
            try: j = _json.loads(z.read(n))
            except Exception: continue
            st = [j]
            while st:
                x = st.pop()
                if isinstance(x, dict): st += x.values()
                elif isinstance(x, list): st += x
                elif isinstance(x, str) and re.match(r'^[A-Z][a-z]+$', x): o.add(x.lower())
    return o
NAMES = _names()
KEEPN = set("""rose lily daisy iris violet olive basil rosemary ginger robin jade ruby pearl amber opal coral ivy hazel holly heather jasmine poppy sage iris jay martin drake wren raven dove lark
crystal diamond emerald garnet cherry clementine olive basil forest river bay cliff dale glen heath brook marsh ford baker butcher cook carpenter mason miller tailor weaver fisher hunter shepherd potter
smith cooper sawyer farmer gardener archer knight king queen prince duke bishop abbot pope priest judge marshall major page porter butler chandler wolf fox lamb bear bull buck hawk swan finch crane
rice bean berry pepper lemon rice cotton silk wood stone steel iron gold silver copper brown green white black gray grey blue bridge church hall house park garden field hill lake moss reed bush branch root
rock sand clay snow frost winter summer spring storm gale rain bell horn harp fife drum ball bow lance spear shield bolt nail lock key post pole barrel case mug cup plate dish table hood cape
heart hand foot shin head love joy hope grace faith charity pride grief penny pound mark crown sterling guinea noble royal bird bass pike perch roach sole ray cat dog horse sun moon star mars venus mercury jupiter saturn""".split())

def lscore(lem, sid):
    l = lem.lower(); p = pop(lem.replace('_', ' ')) + 0.9 * math.log10(share(lem, sid))
    if len(l) <= 2: p -= 4.5
    elif l in FUNC2: p -= 3
    elif l in FUNC: p -= 1.2
    elif l in NAMES and l not in KEEPN: p -= 1.5
    elif len(l) == 3 and lem.isupper() : p -= 1.0
    return p

def score(sid):
    s = syn[sid]; best = None
    d = lscore(display(sid)[0].replace(' ', '_'), sid)
    m = max(lscore(l, sid) for l in s.lem)
    return max(d, m - 0.7) + 0.03 * nlang.get(sid, 0)

LATIN = re.compile(r'^[A-Z][a-z]+(_[a-z]+)+$')
def is_latin(l, s):
    if s.lex not in ('noun.animal', 'noun.plant'): return False
    if re.search(r'^(genus|family|order|class|phylum|suborder|subfamily|tribe|division)_', l): return True
    return False

def display(sid):
    """(display, aliases)"""
    s = syn[sid]
    L = list(dict.fromkeys(s.lem))
    if s.lex in ('noun.animal', 'noun.plant') and len(L) > 1:
        eng = [l for l in L if not (LATIN.match(l) and latinish(l))]
        if eng:
            best = max(eng, key=lambda l: lscore(l, sid) + (1.2 if l == eng[0] else 0))
            rest = [l for l in L if l != best]
            return cap(best.replace('_', ' ')), [cap(x.replace('_', ' ')) for x in rest]
    best = max(L, key=lambda l: lscore(l, sid) + (1.2 if l == L[0] else 0))
    return cap(best.replace('_', ' ')), [cap(x.replace('_', ' ')) for x in L if x != best]

from wordfreq import zipf_frequency
def latinish(l):
    t = l.split('_')
    return zipf_frequency(t[-1], 'en') < 3.3 or bool(re.search(r'(us|a|um|is|ii|i|e|ae|ensis|oides|ata)$', t[-1])) and len(t) == 2 and zipf_frequency(t[0], 'en') < 3.2

def closure(roots, stop=(), leaves=False):
    out = {}; st = [r for r in ([roots] if isinstance(roots, str) else roots)]
    stop = set(stop); first = set(st)
    while st:
        x = st.pop()
        for h in hypo.get(x, ()):
            if h not in out and h not in stop:
                out[h] = 1; st.append(h)
    for r in first: out.pop(r, None)
    return list(out)

def sid(lemma, n=1, pos='n'):
    """synset of lemma, sense number n"""
    for i, num, c in sense[lemma.lower().replace(' ', '_')]:
        if i[0] == pos and num == n: return i
    raise KeyError(lemma)
def tag(i):
    """readable id lemma.n"""
    l = syn[i].lem[0]
    for j, num, c in sense[l.lower()]:
        if j == i: return f'{l}.{num}'
    return l + '.?'
