"""Shared vocabulary for the "words" part of the MOTHERLODE answer library.

Builds one cached pickle with: a clean English word list, popularity scores
(wordfreq), WordNet, the Moby thesaurus, CMU pronunciations, phrases with
bigram counts, spelling variants and inflections.
Run any family script; the cache is made on first use.
"""
import json, math, os, pickle, re, sys, csv, collections
SRC = os.environ.get('WORDS_SRC', '/home/claude/build/src/words')
OUT = os.environ.get('WORDS_OUT', '/home/claude/build/questions')
X = SRC + '/x'; RAW = SRC + '/raw'
CACHE = SRC + '/base.pickle'

# ---------- words that must never be shown -------------------------------
BAD_RE = re.compile(r"""^(?:
 .*fuck.*|(?:bull|horse|bat|chicken|dip|dog|ape|pig)?shit.*|.*shit(?:s|ty|ted|ting|ter|ters|head|heads|faced|hole|holes|house|houses|load|loads|less|list|lists|stain|stains)?|.*cunt.*|.*nigg[aeru].*|nigra.*|.*fag+ot.*|fags?|fagg.*|fagin.*|.*whor(?:e|es|ed|ing|ish|edom|edoms|emonger.*|eson.*|ehouse.*|ishly|ishness.*).*|sluts?|slutt.*|.*bitch.*
 |wank.*|twats?|twatt?e.*|jizz.*|.*porno?.*|masturbat.*|dildo.*|.*(?:blow|hand|rim)jobs?|.*cock(?:s?uck).*|cocks?|cockhead.*|.*asshole.*|.*arsehole.*|arses?|arsed|asses|ass|asswipe.*|.*(?:bad|dumb|jack|smart|hard|kick|lard|wise|fat|half)ass(?:es|ed|ery)?|tits?|titt.*|puss(?:y|ies)|pussyfoot.*|penis.*|penes|penile|phall.*|vagin.*|vulv.*|clit.*|scrot(?:a|al|um|ums)|testic(?:le|les|ular)|testes|testis|anus.*|anal|anally|anilingus|rect(?:um|ums|al|ally)|semen.*|seminal.*|ejaculat.*|orgasm.*|org(?:y|ies|iastic.*|iast.*)|erotic.*|erotis.*|eroti[zc].*|erotolog.*|horn(?:y|ier|iest|ily|iness.*)|rap(?:e|ed|es|ist|ists|er|ers|ing)|molest.*|incest.*|(?:pa?edo).*|sodom.*|bugger.*|bestialit.*|fellat.*|cunnil.*|fornicat.*|prostitut.*|brothel.*|pimp(?:s|ed|ing|mobile|mobiles)?|hookers?|harlot.*|strumpet.*|trollop.*|floozy|floozie.*|hussy|hussies|bordello.*|gigolo.*|concubin.*|condom.*|contracept.*|coit.*|copulat.*|intercourse.*|sex.*|.*sexual.*|.*sexes|unsex.*|oversex.*|undersex.*|desex.*|bisex.*|intersex.*|aphrodis.*|libid.*|.*genital.*|foreskin.*|prepuc.*|smegma.*|labi(?:a|al|um)|nippl.*|boobs?|boobi.*|booby|boner.*|bollock.*|bollox.*|ballsy|ballocks.*|jism.*|gism.*|cum|cums|cumming|spunk.*|slag|slags|slagged|slagging|skank.*|tart(?:s|ed|ing|y|ier|iest)?|minge.*|minging|muff(?:s|ed|ing)?|quim.*|knockers|hooters|crotch.*|groin.*|pubic|pubes.*|pubis|buttock.*|butthole.*|butts?|buttfu.*|bung ?hole.*|turd.*|craps?|crapp.*|crapol.*|pisse?s?|piss.*|fart.*|poop.*|poo|poos|pooed|pooing|feces|faeces|faecal|fecal|excrement.*|shat|shite.*|damnedest|goddam.*|bastard.*|nonce|nonces|perv|pervs|pervert.*|pervy|kinky|kinki.*|fetish.*|dominatri.*|sadomaso.*|sadis[tm].*|masochis.*|bdsm|voyeur.*|striptease.*|stripteas.*|stripper.*|lapdanc.*|nude|nudes|nudi.*|nudity|nudis.*|horndog.*|hentai.*|milf.*|gangbang.*|deepthroat.*|douche.*|douch.*|enema.*|tampon.*|bukkake|bdsm|blumpkin|shemale.*|tranny|trannies|trannie.*|transves.*|hermaphrod.*|eunuch.*|castrat.*|circumcis.*|syphil.*|gonorr.*|herpes.*|chlamydia.*|vd
 |kikes?|spic|spics|spick.*|chinks?|chinky.*|chinkie.*|gook|gooks|gooky.*|wops?|dago.*|coons?|darky|darkie.*|darkey.*|paki|pakis|dyke|dykes|dykey|lesbo.*|lesb|lesbi.*|lez|lezz.*|lezes|homos?|poof.*|poove.*|pooft.*|pansies|retard|retards|retardate.*|retarded|spastic.*|spaz.*|spazz.*|cripple.*|gyp|gyps|gypped|gypping|gypper.*|gipp.*|negro.*|negress.*|negroid.*|squaw.*|redskin.*|halfbreed.*|heeb.*|hebe|hebes|hebephren.*|yid|yids|kraut|krauts|wetback.*|beaner.*|raghead.*|towelhead.*|golliwog.*|gollywog.*|wogs?|woggish|kaf+irs?|kaffir.*|caffre.*|honk(?:ie|ies|y|eys?)|whitey.*|jew|jews|jewed|jewing|goy|goys|goyim|goyish|shiksa.*|shikse.*|shegetz|shkotzim|shvart.*|schvart.*|schwartze.*|sheeny|sheenie.*|yids|papist.*|popery|popish.*|jesuitic.*|mulatto.*|octoroon.*|quadroon.*|mongoloid.*|mongol|mongols|mongolism.*|cretin.*|coolie.*|cooly|injun.*|jap|japs|japped|japping|nip|nips|polack.*|pollack|bohunk.*|hunkie|hunky|honkie.*|gringo.*|greaseball.*|spade?o|sambo.*|pickaninn.*|piccaninn.*|picanin.*|hottentot.*|bint|bints|nazi.*|naziism.*|jihad.*|genocid.*|pederast.*|paederast.*|catamite.*|ephebe.*|nymphet.*|nympho.*|lolita.*|jailbait.*|necrophil.*|coprophil.*|coprophag.*|urolagni.*|zoophil.*|frotteur.*|frottage.*|onanis.*|onanist.*|sapphi[cs].*|tribad.*|bawd.*|bimbo.*|bonk(?:ed|ing|s)?|shag(?:s|ged|ging|ger|gers)?|shagg(?:er|ers|ing)|rogering|screwup|knob(?:head|heads)|prick(?:s)?|pricked|dicks?|dickhead.*|dicked|dicking|dickie|dickey|willy|willies|wang|wangs|dong|dongs|schlong.*|schmuck.*|shmuck.*|putz.*|schmo.*|pecker|peckers|peckerwood.*|johnson|johnsons|todger.*|goolie.*|gonad.*|bazoom.*|hooter|cojones|merde.*|mofo.*|mutha.*|motherfuck.*|ho|hos|hoes|hoer|thot|thots|skeet|snatch|camel ?toe.*|suicid.*|lynch.*|molotov|holocaust.*|slave.*|slavery|enslav.*|abortion.*|abort(?:ed|ing|s)?|aborticid.*|abortuar.*|miscarr.*|infanticid.*|lezzy|bulldyke.*|bulldike.*|diesel ?dyke|cottaging|dogging|swinger|swingers|escort ?agency
 )$""", re.X)
OK = set("""cockpit cockatoo cockle cockroach cocktail cockney cocky cockerel peacock woodcock hancock shuttlecock snatched pansy
 rapeseed seminar seminars seminary seminarian seminaries slaves""".split())
BAD_PHRASE = re.compile(r"\b(sex|sexual|porn|rape|nude|naked|breasts?|boobs?|ass|arse|cock|dick|penis|vagina|anal|anus|rectal|genitals?|prostitut\w*|whores?|sluts?|bitch|bastard|shit|fuck\w*|piss|crap|nigg\w*|negro|squaw|gypsy|jew|jews|nazi|hitler|erotic|incest|suicide|lynch|slave|masturbat\w*|condom|venereal|intercourse|abortion|orgasm|semen|testic\w*|pubic|urinary|urethral?|bowel|fecal|faecal|menstrual|vulvar?|uter\w+|cervical|dago|wop|kaffir|kafir|hottentot|homosexual|lesbian|gay|retard\w*|spastic|idiot savant|mongoloid|cripple\w*|bugger|tit|tits|pussy|hooker|brothel|pimp|kinky|fetish|strip club|lap dance|call girl|child abuse|child molest\w*|call house|cat house|disorderly house|fanny|knob|bonk|screw up|douche)\b", re.I)

def load_bad():
    s = set()
    for l in open(RAW + '/ldnoobw_en.txt'):
        l = l.strip().lower()
        if l: s.add(l)
    # LDNOOBW is broad; these entries are ordinary words
    s -= {'suck', 'sucks', 'domination', 'grope', 'strapon', 'xx', 'xxx', 'butt', 'neonazi', 'big black', 'bondage', 'topless', 'taste my'}
    return s
_BAD = None
def bad(w):
    global _BAD
    if _BAD is None: _BAD = load_bad()
    w = w.lower()
    if w in OK: return False
    return w in _BAD or bool(BAD_RE.match(w))
def bad_phrase(p):
    p = p.lower()
    if bad(p) or BAD_PHRASE.search(p.replace('-', ' ')): return True
    return any(bad(t) for t in re.split(r"[ \-]", p))

CAP = {10: 9, 20: 9, 35: 6, 40: 4.6, 50: 4.1, 55: 3.7, 60: 3.4, 70: 3.0, 80: 2.5, 95: 2.3}
NEWWORDS = """selfie selfies podcast podcasts podcasting blog blogs blogger bloggers blogging vlog vlogs vlogger vloggers emoji emojis email emails emailed emailing
 app apps hashtag hashtags crypto smartphone smartphones laptop laptops website websites webpage webpages webcam webcams wifi online offline download downloads downloaded downloading
 upload uploads uploaded uploading username usernames password passwords login logins chatbot chatbots meme memes viral influencer influencers streaming livestream livestreams
 unfollow unfollowed unfriend unfriended retweet retweets retweeted playlist playlists screenshot screenshots touchscreen touchscreens smartwatch smartwatches
 startup startups crowdfunding crowdsource crowdsourced paywall paywalls clickbait binge ringtone ringtones voicemail voicemails firewall firewalls malware spyware ransomware
 cybersecurity cyberspace cyberbullying lockdown lockdowns coronavirus staycation brunch brunches hangry flexitarian vegan vegans veganism gluten quinoa hummus sriracha
 karaoke anime manga sudoku parkour pilates zumba taekwondo jiujitsu snowboarding skateboarding wakeboarding kitesurfing kiteboarding paintball pickleball
 superfood superfoods smoothie smoothies cupcake cupcakes barista baristas latte lattes mocha mochas cappuccino cappuccinos macchiato macchiatos frappe frappes
 babysitter babysitters babysitting bestie besties bromance frenemy frenemies glamping upcycle upcycled upcycling photobomb photobombed drone drones
 geocaching geotag microchip microchips nanotech biotech fintech edtech gamer gamers gaming gameplay multiplayer cosplay cosplayer cosplayers fandom fandoms
 fanbase spoiler spoilers prequel prequels reboot reboots rebooted sitcom sitcoms biopic biopics romcom romcoms mocktail mocktails mixtape mixtapes
 healthcare childcare homeschool homeschooled homeschooling eco carpool carpooling rideshare minivan minivans motorhome motorhomes sunblock lipgloss
 hoodie hoodies onesie onesies jeggings leggings flipflop flipflops tracksuit tracksuits scrunchie scrunchies hairspray manicure pedicure""".split()

def build():
    from wordfreq import zipf_frequency, top_n_list
    B = {}
    level = {}
    d = X + '/wordlist-english-1.2.1/package/'
    for f in os.listdir(d):
        m = re.match(r'(\w+)-words-(\d+)\.json', f)
        if not m: continue
        n = int(m[2])
        for w in json.load(open(d + f)):
            if re.fullmatch('[a-z]+', w) and level.get(w, 999) > n: level[w] = n
    for w in open(RAW + '/enable1.txt'):
        w = w.strip()
        if re.fullmatch('[a-z]+', w): level.setdefault(w, 80)
    for w in NEWWORDS: level.setdefault(w, 35)
    arr = json.load(open(X + '/an-array-of-english-words-2.0.0/package/index.json'))
    for w in arr:
        if w not in level and zipf_frequency(w, 'en') > 0: level[w] = 95
    single_ok = {'a', 'i'}
    W = {}
    for w, l in level.items():
        if len(w) < 2 and w not in single_ok: continue
        if len(w) > 2 and not re.search('[aeiouy]', w) and w not in ('hmm', 'shh', 'psst', 'brr', 'brrr', 'pst', 'nth', 'pfft', 'phpht', 'tsk', 'tsks', 'cwm', 'cwms', 'crwth', 'crwths', 'zzz', 'hm', 'mm', 'sh', 'psst'): continue
        if bad(w): continue
        z = min(zipf_frequency(w, 'en'), CAP[l])
        W[w] = round(z if z > 0 else (1.0 - l / 100), 3)
    B['level'] = level
    # drop lower-cased proper nouns, abbreviations and stray two-letter strings
    caps = set(); lows = set()
    for fn in ('noun', 'verb', 'adj', 'adv'):
        for line in open(X + '/wordnet-db-3.1.14/package/dict/data.' + fn):
            if line.startswith('  '): continue
            t = line.split()
            for i in range(int(t[3], 16)):
                w = re.sub(r'\(\w+\)$', '', t[4 + 2 * i])
                (lows if w.islower() else caps).add(w.lower())
    first = collections.Counter()
    for r in csv.DictReader(open(RAW + '/bn_hadley.csv')): first[r['name'].lower()] += float(r['percent'])
    sur = {r['name'].lower(): int(r['count']) for r in csv.DictReader(open(RAW + '/surnames.csv')) if r['count'].isdigit()}
    two = set('aa ab ad ae ag ah ai al am an ar as at aw ax ay ba be bi bo by de do ed ef eh el em en er es et ex fa fe go gi gu ha he hi hm id if in io is it ja jo ka ki ko ky la li lo ma me mi mm mo mu my na ne no nu ny ob od oe of oh oi om on op or os ou ow ox oy pa pe pi po qi re sh si so st ta te ti to ug uh um un up ur us ut we wo xi xu ya ye yo yu za zo da di ee ea ch'.split())
    drop = set('''english german germans greek greeks dutch swiss egyptian roman romans french italian christians olympics ios uk aka etc iii vii viii vol sept nov dec mph lbs pdf usa usb christian los las del der van von les des und que est ltd inc jan feb aug oct tues wed thurs avon mrs messrs approx
        easter xmas yankee yankees facebook youtube twitter hong costa sri orleans vegas philippines bros gen sec'''.split())
    for w in list(W):
        if len(w) == 2 and w not in two: del W[w]; continue
        l = level[w]
        if w in drop: del W[w]; continue
        if l >= 60 and w not in lows:
            if w in caps or (w.endswith('s') and w[:-1] in caps and w[:-1] not in lows): del W[w]; continue
            if first[w] > 0.02 or sur.get(w, 0) > 20000: del W[w]; continue
        if l == 95 and w not in lows and (first[w] > 0 or sur.get(w, 0) > 1500): del W[w]
    B['W'] = W; B['first'] = first; B['sur'] = sur; B['wncaps'] = caps - lows
    # inflections (AGID)
    infl = collections.defaultdict(set); lemma = collections.defaultdict(set)
    for line in open(RAW + '/agid.txt', encoding='latin-1'):
        m = re.match(r"^([a-z]+) ([NVA])(\??): (.*)$", line.strip())
        if not m: continue
        for form in re.findall(r"[a-z]+", re.sub(r"\{[^}]*\}", '', m[4])):
            if form in W:
                infl[(m[1], m[2])].add(form); lemma[form].add((m[1], m[2]))
    B['infl'] = dict(infl); B['lemma'] = dict(lemma)
    # spelling variants
    var = collections.defaultdict(set)
    for line in open(RAW + '/varcon.txt', encoding='latin-1'):
        line = line.split('#')[0].split('|')[0].strip()
        if ' / ' not in line: continue
        ws = [re.sub(r"^[^:]*: ", '', p).strip() for p in line.split(' / ')]
        ws = [w for w in ws if re.fullmatch('[a-z]+', w)]
        for a in ws:
            for b in ws:
                if a != b: var[a].add(b)
    B['var'] = dict(var)
    # CMU
    pron = collections.defaultdict(list)
    for line in open(X + '/cmu-pronouncing-dictionary-3.0.0/package/index.js'):
        m = re.match(r'\s*"([a-z]+)(?:\(\d\))?": "([A-Z0-9 ]+)"', line)
        if m: pron[m[1]].append(m[2].split())
        else:
            m = re.match(r'\s*([a-z]+): "([A-Z0-9 ]+)"', line)
            if m: pron[m[1]].append(m[2].split())
    B['pron'] = dict(pron)
    # WordNet
    syn = {}; lem = collections.defaultdict(list)
    names = {'n': 'noun', 'v': 'verb', 'a': 'adj', 'r': 'adv'}
    wd = X + '/wordnet-db-3.1.14/package/dict/'
    for p, fn in names.items():
        for line in open(wd + 'data.' + fn):
            if line.startswith('  '): continue
            head, _, gloss = line.partition(' | ')
            t = head.split()
            off, lexf, cnt = t[0], int(t[1]), int(t[3], 16)
            ws = [re.sub(r'\(\w+\)$', '', t[4 + 2 * i]).replace('_', ' ') for i in range(cnt)]
            i = 4 + 2 * cnt; pc = int(t[i]); i += 1; ptr = []
            for k in range(pc):
                pp = t[i + 2]; pp = 'a' if pp == 's' else pp
                ptr.append((t[i], pp + t[i + 1], t[i + 3])); i += 4
            syn[p + off] = (p, lexf, ws, ptr, gloss.strip())
        for line in open(wd + 'index.' + fn):
            if line.startswith('  '): continue
            t = line.split(); w = t[0].replace('_', ' ')
            n = int(t[2]); lem[w] += [p + o for o in t[-n:]]
    tag = collections.Counter()
    for line in open(wd + 'index.sense'):
        k, off, sn, c = line.split()
        w, r = k.split('%'); p = 'nvara'[int(r[0]) - 1]
        tag[(w.replace('_', ' '), p + off)] = int(c)
    B['syn'] = syn; B['lem'] = dict(lem); B['tag'] = dict(tag)
    # Moby thesaurus
    moby = {}
    for line in open(RAW + '/moby_thes.txt', encoding='utf-8', errors='replace'):
        t = [x.strip() for x in line.rstrip('\n').split(',') if x.strip()]
        if len(t) > 2: moby[t[0]] = t[1:]
    B['moby'] = moby
    # bigrams
    big = {}
    for line in open(X + '/ws/wordsegment/bigrams.txt', encoding='utf-8'):
        a, _, c = line.rstrip('\n').partition('\t')
        big[a.lower()] = big.get(a.lower(), 0) + int(c)
    for line in open(X + '/sym/symspellpy/frequency_bigramdictionary_en_243_342.txt', encoding='utf-8-sig'):
        t = line.split()
        if len(t) == 3:
            k = t[0] + ' ' + t[1]
            if k not in big: big[k] = int(t[2])
    B['big'] = big
    # Moby compound phrases (lower-case only)
    comp = set()
    for line in open(X + '/mw/mwords/256772co.mpo', encoding='latin-1'):
        w = line.strip()
        if re.fullmatch(r"[a-z]+(?:[ \-'][a-z]+)+", w): comp.add(w)
    B['comp'] = comp
    return B

_B = None
def load():
    global _B
    if _B is None:
        if os.path.exists(CACHE): _B = pickle.load(open(CACHE, 'rb'))
        else:
            _B = build(); pickle.dump(_B, open(CACHE + '.tmp', 'wb'), protocol=4); os.replace(CACHE + '.tmp', CACHE)
    return _B

class Writer:
    """Collects questions of one file, checks them and writes JSONL."""
    def __init__(self, family):
        self.f = family; self.rows = []; self.keys = set(); self.sigs = []
    def add(self, key, p, a, fam, q, c='words', alt=None, word=False, minimum=20):
        if key in self.keys: return False
        seen = set(); out = []
        for e in a:
            k = e.split('|')[0].lower()
            if k in seen: continue
            seen.add(k); out.append(e)
        if len(out) < minimum: return False
        assert len(p) <= 80 and p.startswith('Name '), p
        r = {'key': key, 'p': p}
        if alt: r['alt'] = alt
        r.update({'c': c, 'fam': fam, 'q': q})
        if word: r['word'] = True
        r['a'] = out
        self.keys.add(key); self.rows.append(r)
        return True
    def save(self):
        fn = f'{OUT}/words-{self.f}.jsonl'
        with open(fn + '.tmp', 'w') as o:
            for r in self.rows: o.write(json.dumps(r, ensure_ascii=False, separators=(',', ':')) + '\n')
        os.replace(fn + '.tmp', fn)
        n = sum(len(r['a']) for r in self.rows)
        print(f'{self.f}: {len(self.rows)} questions, {n} answers, {os.path.getsize(fn)/1e6:.1f} MB')

def an(letter_or_word, spelled=False):
    """a / an before a spelled-out letter or a normal word."""
    s = letter_or_word
    if spelled: return 'an' if s[0].upper() in 'AEFHILMNORSX' else 'a'
    return 'an' if s[0].lower() in 'aeiou' else 'a'

if __name__ == '__main__':
    B = load()
    print({k: len(v) for k, v in B.items()})
    W = B['W']
    print(sorted(W, key=W.get, reverse=True)[:60])
