"""Shared helpers for the "culture" question generators (films, TV, music, books, games, food, brands, cars, tech)."""
import functools
import re, json, math, unicodedata, os, sys, random
from collections import defaultdict, Counter
from wordfreq import zipf_frequency
SRC='/home/claude/build/src/culture'; WIKI='/home/claude/build/work/wiki2'; WORK='/home/claude/build/work/culture'; OUT='/home/claude/build/questions'
@functools.lru_cache(maxsize=None)
def strip_acc(s): return ''.join(c for c in unicodedata.normalize('NFKD',s) if not unicodedata.combining(c))
_art=re.compile(r'^(the|a|an) ')
def norm(s):
    s=strip_acc(s).lower().replace('&',' and ').replace("'",'').replace('’','')
    s=re.sub(r'[^\w\s]',' ',s,flags=re.U); s=re.sub(r'\s+',' ',s).strip()
    return _art.sub('',s) or s
@functools.lru_cache(maxsize=None)
def nkey(s): return norm(s).replace(' ','')
BAD=re.compile(r'\b(sex|sexy|sexual|porn\w*|xxx|nude|nudes|naked|slut\w*|whore\w*|bitch\w*|fuck\w*|shit\w*|cunt\w*|nigg\w*|negro\w*|rape|raped|rapist|erotic\w*|orgy|orgasm\w*|penis|vagina\w*|dick|cock|pussy|tits|boobs|hentai|faggot\w*|fag|dyke|retard\w*|incest|masturbat\w*|gigolo|prostitut\w*|stripper\w*|striptease|kinky|horny|milf|bdsm|blowjob|dildo|emmanuelle|playgirl|playmate\w*|lolita|spic|chink|gook|kike|coon|darkie\w*|sambo|tranny|hooker\w*|hustler|deep throat|pedophil\w*|molest\w*|ku klux|nymphomaniac\w*|virgins?|brothel\w*|fetish\w*|swingers?|lust|adulter\w*)\b',re.I)
@functools.lru_cache(maxsize=None)
def bad(s): return bool(BAD.search(s))
ROM={'II':'2','III':'3','IV':'4','V':'5','VI':'6','VII':'7','VIII':'8','IX':'9','X':'10','XI':'11','XII':'12','XIII':'13','XIV':'14','XV':'15'}
NUMW={'0':'zero','1':'one','2':'two','3':'three','4':'four','5':'five','6':'six','7':'seven','8':'eight','9':'nine','10':'ten','11':'eleven','12':'twelve','13':'thirteen','14':'fourteen','15':'fifteen','16':'sixteen','17':'seventeen','18':'eighteen','19':'nineteen','20':'twenty','21':'twenty one','24':'twenty four','27':'twenty seven','28':'twenty eight','30':'thirty','40':'forty','50':'fifty','60':'sixty','99':'ninety nine','100':'one hundred','101':'one hundred and one','1000':'one thousand'}
WNUM={v:k for k,v in NUMW.items()}
@functools.lru_cache(maxsize=None)
def num_variants(t):
    out=set(); toks=t.split(' ')
    a=[ROM.get(x.strip(',:'),x) if i>0 else x for i,x in enumerate(toks)]
    if a!=toks: out.add(' '.join(a))
    b=[NUMW.get(x,x) for x in toks]
    if b!=toks: out.add(' '.join(b))
    c=[WNUM.get(x.lower(),x) if x.lower() not in('one',) else x for x in toks]
    if c!=toks: out.add(' '.join(c))
    return out
@functools.lru_cache(maxsize=None)
def title_aliases(t):
    """Aliases people really type for a work's title: no subtitle, numerals both ways, no 'Part'."""
    out=set()
    for sep in (': ',' – ',' — ',' - ',' ('):
        if sep in t:
            h=t.split(sep)[0].strip(' ,'); tail=t.split(sep,1)[1].strip(' )')
            if len(nkey(h))>=3 and not re.fullmatch(r'(vol|volume|part|the|chapter|episode) ?\w*',h,re.I): out.add(h)
            if sep!=' (' and len(nkey(tail))>=7 and ' ' in tail and not re.match(r'(a|the|an) (novel|story|memoir|movie|film|biography|life|history|true story)\b|(book|part|vol|volume|chapter|episode|no)\b',tail,re.I): out.add(tail)
    for x in [t]+list(out): out|=num_variants(x)
    for x in [t]+list(out):
        if ' Part ' in x: y=x.replace(' Part ',' '); out.add(y); out|=num_variants(y)
        if ', or ' in x: out.add(x.split(', or ')[0])
    out.discard(t); return sorted((x for x in out if len(nkey(x))>=2 and nkey(x)!=nkey(t)),key=len)
@functools.lru_cache(maxsize=None)
def zipf(s): return zipf_frequency(strip_acc(s),'en')
class Fam:
    """Collects the questions of one or more families and writes them as JSON lines."""
    def __init__(s,name): s.name=name; s.q=[]; s.keys=set()
    def add(s,fam,key,p,c,q,ans,alt=(),mn=20,mx=6000,word=False,complete=False):
        """ans: list of (display, [aliases]) sorted from best known to least known."""
        if key in s.keys: return False
        used={}; rows=[]
        for d,al in ans:
            d=re.sub(r'\s+',' ',d.replace('|','/')).strip(); k=nkey(d)
            if not k or bad(d) or k in used or len(d)>90: continue
            used[k]=1; rows.append([d,list(al)])
        if len(rows)<(12 if complete else mn): return False
        rows=rows[:mx]; used={nkey(r[0]) for r in rows}; out=[]
        for d,al in rows:
            z=[d]
            for x in al:
                x=re.sub(r'\s+',' ',x.replace('|','/')).strip(); k=nkey(x)
                if len(k)<2 or k in used or bad(x) or len(x)>90: continue
                used.add(k); z.append(x)
            out.append('|'.join(z))
        assert p.startswith('Name ') and (not p.endswith('.') or re.search(r'\b(Jr|Sr|[A-Z])\.$',p)),p
        if len(p)>80: return False
        o={'key':key,'p':p,'c':c,'fam':fam,'q':int(max(1,min(5,q))),'a':out}
        if alt: o['alt']=[a for a in alt if a!=p]
        if word: o['word']=True
        s.keys.add(key); s.q.append(o); return True
    def write(s):
        fn=f'{OUT}/culture-{s.name}.jsonl'
        with open(fn+'.tmp','w',encoding='utf-8') as f:
            for o in s.q: f.write(json.dumps(o,ensure_ascii=False,separators=(',',':'))+'\n')
        os.replace(fn+'.tmp',fn)
        c=Counter(o['fam'] for o in s.q); print(f'{fn}: {len(s.q)} questions, {sum(len(o["a"]) for o in s.q)} answers',dict(c)); return s
def an(w): return ('an ' if re.match(r'(?i)[aeiou]',w) and not re.match(r'(?i)(uni|use|eu|one|uk\b|ukr)',w) else 'a ')+w
def slug(s): return re.sub(r'[^a-z0-9]+','-',strip_acc(s).lower()).strip('-')
def sample(fam,n=12,seed=1):
    r=random.Random(seed)
    for o in r.sample(fam.q,min(n,len(fam.q))):
        a=[x.split('|')[0] for x in o['a']]; m=len(a)//2
        print(f"q{o['q']} [{len(a)}] {o['p']} :: {a[:5]} … {a[m:m+3]} … {a[-3:]}")
