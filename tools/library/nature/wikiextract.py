"""Turn the first sentences of Wikipedia articles (class.tsv from wikiscan) into groups: wikisets.pickle"""
import re, math, pickle, collections, sys
from common import *

HERE = os.path.dirname(os.path.abspath(__file__))
CUT = re.compile(r"(?:\. | in the (?!shape)| in (?=[A-Z])| from | that | which | with | found | native | endemic | belonging | known | on | by | described | used | made | and is | \(| whose | where | to | for | of the | within | at | consisting | when | because | having | has | is | are | was |; | ¶)")
SP = re.compile(r'\b(species|subspecies|genus|genera)\b')
LATSUF = re.compile(r'(us|a|um|is|ii|i|e|ae|ensis|oides|ata|ans|ens|or|on|os|es|ps|x|n|r|as)$')
def latin(n):
    t = n.split()
    if len(t) < 2 or len(t) > 4: return False
    if not re.match(r'^[A-Z][a-z]+$', t[0]): return False
    if not all(re.match(r'^(?:[a-z-]+|subsp\.|var\.|ssp\.)$', x) for x in t[1:]): return False
    l = t[-1]
    z = zipf_frequency(l, 'en')
    if z >= 3.4: return False
    if z < 2.2: return bool(LATSUF.search(l))
    return bool(re.search(r'(us|um|is|ii|ensis|oides|ata|atus|ae)$', l)) and zipf_frequency(t[0].lower(), 'en') < 3.6
def load_groups():
    G = []
    for l in open(HERE + '/wikigroups.txt', encoding='utf8'):
        l = l.rstrip('\n')
        if not l or l[0] == '#': continue
        k, w, c, q, rx = l.split('|', 4)
        full = rx.startswith('~'); gen = 'G:' in rx[:4]
        rx = rx.lstrip('~').replace('G:', '')
        G.append((k, w, c, int(q), re.compile(rx, re.I), full, gen))
    return G
REG = """Australia|New Zealand|New Guinea|Indonesia|Borneo|Malaysia|Philippines|Thailand|Vietnam|China|Taiwan|Japan|India|Sri Lanka|Nepal|Pakistan|Iran|Turkey|Russia|Europe|Great Britain|Ireland|Spain|Italy|Greece|France|Germany|Africa|
South Africa|Madagascar|Kenya|Tanzania|Ethiopia|Uganda|Nigeria|Cameroon|Ghana|Congo|Angola|Zambia|Namibia|Morocco|Egypt|Mexico|California|Texas|Florida|Arizona|Hawaii|Alaska|Canada|United States|North America|Central America|South America|Brazil|
Argentina|Chile|Peru|Ecuador|Colombia|Venezuela|Bolivia|Costa Rica|Panama|Guatemala|Cuba|Jamaica|Hispaniola|Caribbean|Asia|Southeast Asia|Papua New Guinea|Queensland|Western Australia|New South Wales|Tasmania|Myanmar|Laos|Cambodia|Korea|Mongolia|Kazakhstan|
Israel|Arabian Peninsula|Yemen|Socotra|Portugal|Scandinavia|Norway|Sweden|Poland|Paraguay|Uruguay|Honduras|Nicaragua|Puerto Rico|Bangladesh|Bhutan|Himalayas|Mediterranean|Indian Ocean|Pacific Ocean|Atlantic Ocean|Red Sea|Gulf of Mexico|New Caledonia|Fiji|Solomon Islands|
Zimbabwe|Mozambique|Malawi|Botswana|Gabon|Ivory Coast|Sierra Leone|Liberia|Senegal|Sudan|Somalia|Algeria|Tunisia|Seychelles|Mauritius|Oregon|Washington|Nevada|Utah|Colorado|New Mexico|Virginia|North Carolina|Tennessee|Alabama|Ontario|Quebec|British Columbia|Amazon|Andes|Alps|Sahara""".replace('\n', '').split('|')
REGRX = re.compile(r'\b(' + '|'.join(sorted(map(re.escape, REG), key=len, reverse=True)) + r')\b(?! (?:Ocean|Sea|University|Museum))')
RANGE = re.compile(r'\b(endemic to|native to|found|occurs?|occurring|known from|distributed|distribution|widespread|common|indigenous to|inhabits|lives|resident|breeds|breeding|range|ranges|grows|growing|restricted to|species of [a-z -]+ (?:in|from))\b')
SYN = {'United States': ['US', 'USA']}

def clean(n):
    n = re.sub(r"'{2,}", '', n); n = re.sub(r'\s*\([^)]*\)', '', n); n = n.replace('"', '').replace('\u201c', '').replace('\u201d', '')
    return re.sub(r'\s+', ' ', n).strip(" ,.;:'")

def names(title, bolds, between, pred):
    t = clean(title)
    fs = pred.split('. ')[0]
    L = [t]
    for b in bolds:
        c = clean(b)
        if 1 < len(c) <= 45 and (b in between or b in fs or c.lower() == t.lower()) and not re.search(r'[\[\]{}<>=/]|\d{4}', c): L.append(c)
    if bolds:
        c = clean(bolds[0])
        if 1 < len(c) <= 45 and not re.search(r'[\[\]{}<>=/]', c): L.append(c)
    # unbolded "also known as x, y or z"
    m = re.search(r"(?:also |commonly |or |otherwise |popularly )?(?:known as|called)(?: the)? ([^.;(]{3,90})", between)
    out = []
    seen = set()
    for x in L:
        x = re.sub(r'^(the|a|an) ', '', x, flags=re.I)
        if norm(x) in seen or not x: continue
        seen.add(norm(x)); out.append(x)
    return out

def run():
    G = load_groups()
    sets = collections.defaultdict(list); reg = collections.defaultdict(list)
    n = 0
    ANIM = {}
    for l in open(WORK + '/class.tsv', encoding='utf8', errors='replace'):
        p = l.rstrip('\n').split('\t')
        if len(p) < 5: continue
        title, size, bolds, between, pred = p[0], int(p[1]), p[2].split(';') if p[2] else [], p[3], p[4]
        if title.startswith(('List of', 'Lists of', 'Index of', 'Outline of', 'Glossary of', 'Timeline of')) or size < 120: continue
        if re.search(r'\((film|album|song|band|disambiguation|TV series|novel|surname|given name|book|musician|video game|magazine|company|character)\)', title): continue
        pred = pred.replace("''", '')
        m = CUT.search(pred, 8)
        head = pred[:m.start()] if m else pred[:140]
        head = head[:150]
        low = None
        ismany = pred[:60]
        sp = bool(SP.search(pred[:150]))
        genus = bool(re.search(r'\bgenus\b|\bgenera\b|\bfamily of\b|\border of\b|\btribe of\b|\bsubfamily\b', head))
        hit = []
        for k, w, c, q, rx, full, gen in G:
            if genus and not gen: continue
            if rx.search(pred if full else head): hit.append(k)
        if not hit: continue
        N = names(title, bolds, between, pred)
        if not N: continue
        eng = [x for x in N if not latin(x)]
        lat = [x for x in N if latin(x)]
        disp = eng[0] if eng else lat[0]
        rest = [x for x in eng[1:] + lat if x != disp]
        e = (cap(disp), [cap(x) for x in rest], size, 1 if eng else 0)
        for k in hit: sets[k].append(e)
        if sp or 'breed' in head or 'tree' in head or 'plant' in head:
            f = pred
            r = set()
            for s in re.split(r'(?<=[a-z])\. ', f):
                if RANGE.search(s):
                    r.update(REGRX.findall(s))
            if r:
                for k in hit:
                    if k in RG:
                        for x in r: reg[(k, x)].append(e)
        n += 1
    return sets, reg, n

RG = set('bird mammal reptile frog fish plant tree butterfly moth insect spider snail shrub flower lizard snake bat rodent shark beetle orchid mushroom amphibian parrot raptor grass cactus'.split())
if __name__ == '__main__':
    sets, reg, n = run()
    pickle.dump((dict(sets), dict(reg)), open(WORK + '/wikiraw.pickle', 'wb'))
    print(n)
    print(' · '.join(f'{k}:{len(v)}/{sum(e[3] for e in v)}' for k, v in sorted(sets.items(), key=lambda x: -len(x[1]))))
    r = sorted(((len(v), sum(e[3] for e in v), k) for k, v in reg.items()), reverse=True)
    print(len(r), sum(1 for a in r if a[1] >= 20), ' · '.join(f'{k[0]}-{k[1]}:{a}/{b}' for a, b, k in r[:60]))
