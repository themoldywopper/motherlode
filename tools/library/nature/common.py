"""Shared helpers for the "nature" part of the MOTHERLODE answer library."""
import json, math, os, re, unicodedata, functools
from wordfreq import zipf_frequency

BUILD = os.environ.get('ML_BUILD', '/home/claude/build')
SRC = BUILD + '/src/nature'
RAW = BUILD + '/raw'
WORK = BUILD + '/work/nature'
OUT = BUILD + '/questions'
os.makedirs(WORK, exist_ok=True)
os.makedirs(OUT, exist_ok=True)

_bad = r"""nigger nigga negro negress darky darkie coon spade(?!foot) kike yid jap nip chink gook wop dago spic greaser wetback
honky whitey redskin squaw injun savage half-breed halfbreed mulatto octoroon quadroon mongoloid cripple retard moron imbecile idiot cretin
tranny faggot fag dyke queer pansy fairy slut whore hooker harlot strumpet trollop prostitute bitch bastard cunt twat fuck\w* shit\w* piss\w* arse asshole dick cock-?sucker
prick pussy tit tits titty boob boobs penis phallus vagina vulva clitoris scrotum testicle testis testes semen sperm orgasm ejaculat\w* erection masturbat\w* coitus copulat\w*
intercourse fornicat\w* sodom\w* rape rapist incest pedophil\w* paedophil\w* porn\w* erotic\w* sex sexual sexy condom dildo anus rectum rectal anal genital\w* genitalia
nazi hitler holocaust genocide lynch\w* suicide suicidal heroin cocaine crack\ cocaine cannabis marijuana marihuana hashish opium morphine lsd ecstasy methamphetamine amphetamine crystal\ meth angel\ dust
crackhead junkie dope\ fiend bong roach\ clip speedball skag smack\ dealer concubine catamite hermaphrodite eunuch castrat\w* cuckold whoremaster pimp madam\ of bawd\w* brothel cathouse whorehouse bordello bagnio
kaffir kafir gypsy gipsy hottentot bushman pickaninny piccaninny mammy uncle\ tom oreo jew\w* shylock polack kraut hun boche frog\ eater limey pommy paki slant-eye oriental\ person
dwarfism midget freak spastic mong lunatic asylum homo lesbian gay sapphist sodomite pederast transvestite transsexual nymphomaniac satyr
crap turd poop feces faeces excrement douche enema butt buttocks bum nookie nooky blowjob fellatio cunnilingus foreplay lovemaking venereal gonorrhea gonorrhoea syphilis chlamydia herpes\ genitalis
torture\ chamber gas\ chamber slave slavery slaver bondage hooters knockers jerk-off wank\w* spunk
cooch nude nudity naked stripper striptease pole\ dancer callgirl call\ girl streetwalker
abortion miscarriage stillbirth aborticide feticide infanticide
""".split('\n')
_badre = re.compile(r"(?<![\w])(?:" + '|'.join(w.replace('\\ ', ' ').replace(' ', r'[ _-]') for line in _bad for w in re.findall(r'(?:\\ |[^ ])+', line)) + r")(?:s|es)?(?![\w])", re.I)
_badok = re.compile(r"\b(sex kitten zz|blue tit|great tit|coal tit|sea spade|frog|gypsy moth|jewel\w*|jewfish|cock|peacock|spade|spades|spadefoot|butt joint|dwarf|dick test)\b", re.I)

def bad(s):
    t = s.replace('_', ' ')
    if _badre.search(t):
        return not _badok.search(t)
    return False

def deacc(s):
    s = unicodedata.normalize('NFKD', s)
    return ''.join(ch for ch in s if not unicodedata.combining(ch))

@functools.lru_cache(maxsize=2000000)
def norm(s):
    s = deacc(s).lower().replace('&', ' and ').replace("'", '').replace('\u2019', '')
    s = re.sub(r'[^\w]+', ' ', s).strip()
    s = re.sub(r'^(?:a|an|the) (?=\w)', '', s)
    s = s.replace(' ', '')
    if len(s) > 4 and s.endswith('s') and not s.endswith('ss'):
        s = s[:-1]
    return s

# --- popularity -------------------------------------------------------------
_phr = None
def _load_phr():
    """phrase.tsv: phrase<TAB>count of occurrences in Wikipedia introductions (see phrasecount.go)"""
    global _phr
    _phr = {}
    fn = WORK + '/phrase.tsv'
    if os.path.exists(fn):
        for l in open(fn, encoding='utf8'):
            a = l.rstrip('\n').split('\t')
            if len(a) >= 2:
                _phr[a[0]] = int(a[1])

def phr_key(s):
    return ' '.join(re.findall(r'[a-z0-9]+', deacc(s).lower().replace("'", '').replace('\u2019', '')))

@functools.lru_cache(maxsize=2000000)
def pop(name):
    """zipf-like popularity of a word or phrase"""
    if _phr is None:
        _load_phr()
    n = name.replace('_', ' ')
    toks = re.findall(r"[\w']+", n)
    k = max(1, len(toks))
    z = zipf_frequency(n, 'en')
    if k > 1:
        est = z - 1.25 * (k - 1)
        c = _phr.get(phr_key(n))
        if c is not None:
            # Wikipedia intros hold roughly 5e8 tokens -> zipf = log10(count/5e8*1e9)
            w = math.log10(c + 0.3) + 0.3
            return max(0.0, 0.8 * w + 0.2 * est)
        return max(0.0, est)
    c = _phr.get(phr_key(n))
    if z <= 0 and c is not None:
        return max(0.0, math.log10(c + 0.3) + 0.3) * 0.8
    return z

def cap(s):
    s = s.strip()
    return s[:1].upper() + s[1:] if s else s

def an(word):
    w = word.lower()
    if re.match(r'(uni([^nm]|$)|use|usu|ut[ei]|eu|ur[aeio]|one\b|once)', w): return 'a'
    if re.match(r'(hour|honest|heir|honou?r|herb\b)', w): return 'an'
    return 'an' if w[:1] in 'aeiou' else 'a'

class Writer:
    seen_keys = set()
    def __init__(self, family_file):
        self.path = f'{OUT}/nature-{family_file}.jsonl'
        self.tmp = self.path + '.tmp'
        self.f = open(self.tmp, 'w', encoding='utf8')
        self.n = 0
        self.nans = 0
        self.nal = 0
        self.sigs = []
    def add(self, key, p, c, fam, q, entries, alt=None, word=False, minn=20, maxn=6000):
        """entries: iterable of (display, aliases, score)"""
        if key in Writer.seen_keys:
            return False
        ents = sorted(entries, key=lambda e: -e[2])
        used = {}
        out = []
        for d, al, s in ents:
            d = re.sub(r'\s+', ' ', d.replace('|', '/')).strip()
            if not d or bad(d):
                continue
            nd = d.lower() if word else norm(d)
            if not nd or nd in used:
                if nd in used:
                    i = used[nd]
                    for x in al:
                        out[i][1].append(x)
                continue
            used[nd] = len(out)
            out.append([d, list(al)])
        if len(out) < minn:
            return False
        a = []
        claimed = dict(used)
        for i, (d, al) in enumerate(out):
            keep = []
            for x in al:
                x = re.sub(r'\s+', ' ', x.replace('|', '/')).strip()
                nx = x.lower() if word else norm(x)
                if not nx or bad(x) or nx in claimed:
                    continue
                claimed[nx] = i
                keep.append(x)
            a.append('|'.join([d] + keep[:14]))
            self.nal += len(keep[:14])
        a = a[:maxn]
        assert p.startswith('Name ') and len(p) <= 80, p
        o = {'key': key, 'p': p, 'c': c, 'fam': fam, 'q': q, 'a': a}
        if alt: o['alt'] = alt
        if word: o['word'] = True
        self.f.write(json.dumps(o, ensure_ascii=False) + '\n')
        Writer.seen_keys.add(key)
        self.n += 1
        self.nans += len(a)
        return True
    def close(self):
        self.f.close()
        os.replace(self.tmp, self.path)
        print(f'{os.path.basename(self.path)}: {self.n} questions, {self.nans} answers, {self.nal} aliases')
