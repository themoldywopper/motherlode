"""Shared helpers for the "places" library scripts (geography, people, history, sport, companies)."""
import json, math, os, re, unicodedata
from functools import lru_cache
from unidecode import unidecode
SRC = '/home/claude/build/src/places'
MISC = '/home/claude/build/raw/misc'
WIKI = '/home/claude/build/work/wiki2'
OUT = '/home/claude/build/questions'

_ART = re.compile(r'^(the|a|an) ')
@lru_cache(maxsize=400000)
def norm(s):
    s = unidecode(s).lower().replace('&', ' and ')
    s = re.sub(r"['’`.]", '', s)
    s = re.sub(r'[^a-z0-9]+', ' ', s).strip()
    s = _ART.sub('', s)
    return s
def fold(s):
    n = norm(s).replace(' ', '')
    return n[:-1] if len(n) > 4 and n.endswith('s') and not n.endswith('ss') else n

LATIN = re.compile(r"^[A-Za-zÀ-ɏḀ-ỿ0-9 .,'’&/()!+\-–:]+$")
def is_latin(s): return bool(LATIN.match(s))

BAD = re.compile(r'\b(nigger|faggot|fuck|shit|cunt|whore|porn\w*|rape|rapist|sex offender|slut|penis|vagina|pedophil\w*|paedophil\w*)\b', re.I)

def an(word):
    w = word.strip()
    l = w.lower()
    if re.match(r'(uni([^nm]|$)|use|usa|u\.s|us |uk|ukrain|urug|uta|euro|one|ugand|uzb|ufo|ewe)', l): return 'a ' + w
    if re.match(r'(hour|honest|heir|honou?r|mp3|nba|nfl|nhl|mlb|f1|s&p|ipl|mp\b|mls)', l): return 'an ' + w
    return ('an ' if l[:1] in 'aeiou' else 'a ') + w

class Family:
    """Collects questions of one or more template families and writes one JSONL file."""
    def __init__(self, fname, cap=1300):
        self.fname, self.rows, self.keys, self.cap = fname, [], set(), cap
        self.drops = {}
    def drop(self, why): self.drops[why] = self.drops.get(why, 0) + 1
    def add(self, key, p, c, fam, q, answers, alt=(), complete=False, word=False, minimum=None, maxn=4000):
        """answers: list of 'Name|alias' strings or (name, [aliases]) sorted by popularity."""
        if key in self.keys: self.drop('dupkey'); return False
        p = re.sub(r'\s+', ' ', p).strip()
        if len(p) > 80 or not p.startswith('Name '): self.drop('prompt'); return False
        out, seen = [], {}
        items = []
        for a in answers:
            if isinstance(a, str): parts = a.split('|')
            else: parts = [a[0]] + list(a[1])
            name = re.sub(r'\s+', ' ', parts[0].replace('|', '/')).strip(' ,;')
            if not name or len(name) > 70 or BAD.search(name): continue
            f = fold(name)
            if not f:  continue
            items.append((name, f, parts[1:]))
        names = set()
        for name, f, al in items:
            if f in names: continue
            names.add(f)
        used = set()
        for name, f, al in items:
            if f in seen:
                # merge aliases into the first entry
                out[seen[f]][1].extend(al); continue
            seen[f] = len(out); out.append([name, list(al)])
            if len(out) >= maxn: break
        lines = []
        for name, al in out:
            f0 = fold(name); al2 = []; s2 = {f0}
            for x in al:
                x = re.sub(r'\s+', ' ', (x or '').replace('|', '/')).strip(' ,;')
                if not x or len(x) > 60: continue
                fx = fold(x)
                if len(fx) < 2 or fx in s2 or fx in names or fx in used or BAD.search(x): continue
                s2.add(fx); used.add(fx); al2.append(x)
                if len(al2) >= 12: break
            lines.append('|'.join([name] + al2))
        lo = minimum or (12 if complete else 20)
        if len(lines) < lo: self.drop('few'); return False
        r = {'key': key, 'p': p}
        if alt: r['alt'] = [a for a in alt if a != p][:4]
        r.update({'c': c, 'fam': fam, 'q': max(1, min(5, int(q)))})
        if word: r['word'] = True
        r['a'] = lines
        self.rows.append(r); self.keys.add(key); return True
    def write(self):
        path = f'{OUT}/places-{self.fname}.jsonl'
        tmp = path + '.tmp'
        with open(tmp, 'w') as f:
            for r in self.rows: f.write(json.dumps(r, ensure_ascii=False) + '\n')
        os.replace(tmp, path)
        fams = {}
        for r in self.rows: fams[r['fam']] = fams.get(r['fam'], 0) + 1
        n = sum(len(r['a']) for r in self.rows)
        print(f"{self.fname}: {len(self.rows)} questions, {n} answers, q={ {q: sum(r['q']==q for r in self.rows) for q in range(1,6)} } fams={fams} drops={self.drops}", flush=True)

# ---------- countries ----------
COUNTRY_EN = {}
def countries():
    """iso2 -> dict(name, the, aliases, continent, pop ...) built from geonamescache (CC BY 4.0)."""
    import geonamescache
    g = geonamescache.GeonamesCache()
    cs = g.get_countries()
    fix = {'CZ':'Czech Republic','MK':'North Macedonia','SZ':'Eswatini','CI':'Ivory Coast','CD':'DR Congo','CG':'Republic of the Congo','CV':'Cape Verde','TL':'East Timor','MM':'Myanmar','VA':'Vatican City','PS':'Palestine','TR':'Turkey','KR':'South Korea','KP':'North Korea','FM':'Micronesia','GM':'Gambia','BS':'Bahamas','NL':'Netherlands','US':'United States','GB':'United Kingdom','AE':'United Arab Emirates','LA':'Laos','SY':'Syria','RU':'Russia','IR':'Iran','VN':'Vietnam','TZ':'Tanzania','BO':'Bolivia','VE':'Venezuela','MD':'Moldova','BN':'Brunei','ST':'São Tomé and Príncipe','PH':'Philippines','MV':'Maldives','SB':'Solomon Islands','MH':'Marshall Islands','KM':'Comoros','DO':'Dominican Republic','CF':'Central African Republic'}
    for k, v in cs.items():
        if k in fix: v['name'] = fix[k]
    return cs
THE = {'NL','US','GB','AE','PH','BS','GM','MV','SB','MH','KM','DO','CF','CD','CG','CZ','FK','KY','FO','VI','VG','TC','CK','VA'}
def cname(cs, k):
    n = cs[k]['name']
    return ('the ' + n) if k in THE and k not in ('VA',) else n
UN193 = set('''AF AL DZ AD AO AG AR AM AU AT AZ BS BH BD BB BY BE BZ BJ BT BO BA BW BR BN BG BF BI CV KH CM CA CF TD CL CN CO KM CG CD CR CI HR CU CY CZ DK DJ DM DO EC EG SV GQ ER EE SZ ET FJ FI FR GA GM GE DE GH GR GD GT GN GW GY HT HN HU IS IN ID IR IQ IE IL IT JM JP JO KZ KE KI KP KR KW KG LA LV LB LS LR LY LI LT LU MG MW MY MV ML MT MH MR MU MX FM MD MC MN ME MA MZ MM NA NR NP NL NZ NI NE NG MK NO OM PK PW PA PG PY PE PH PL PT QA RO RU RW KN LC VC WS SM ST SA SN RS SC SL SG SK SI SB SO ZA SS ES LK SD SR SE CH SY TJ TZ TH TL TG TO TT TN TR TM TV UG UA AE GB US UY UZ VU VE VN YE ZM ZW'''.split())
SOV = UN193 | {'VA', 'PS', 'XK', 'TW'}
# how well a general worldwide audience knows a country (1..5) — used for q
FAME = {}
for lvl, codes in {5:'US GB FR DE IT ES IN CN JP AU CA BR MX RU',4:'IE NL BE CH AT SE NO DK FI PT GR TR PL EG ZA NZ AR KR ID TH PH PK NG IL SA AE UA VN MY SG CU JM',3:'CZ HU RO BG HR RS SK SI IS LU EE LV LT BY AL MT CY MA DZ TN KE ET GH TZ UG ZW IR IQ SY LB JO KW QA OM AF BD LK NP MM KH TW HK KP CO PE CL VE EC BO UY PY PA CR GT DO PR HT KZ GE AM AZ UZ MN SN CI CD CM ZM MZ AO MG SD LY MC VA PS'}.items():
    for c in codes.split(): FAME[c] = lvl
def fame(c): return FAME.get(c, 2)

LETTERS = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
@lru_cache(maxsize=300000)
def zipf(s, lang='en'):
    from wordfreq import zipf_frequency
    return zipf_frequency(s, lang)

EA_SUR = set("""Wang Li Zhang Liu Chen Yang Huang Zhao Wu Zhou Xu Sun Ma Zhu Hu Guo He Gao Lin Luo Zheng Liang Xie Song Tang Deng Han Feng Cao Peng Zeng Xiao Tian Dong Pan Yuan Cai Jiang Yu Du Ye Cheng Wei Su Lu Lü Ding Ren Shen Yao Zhong Cui Tan Fan Jin Shi Liao Jia Xia Fu Fang Zou Xiong Bai Meng Qin Qiu Hou Yan Xue Lei Long Shao Gong Wan Qian Dai Mo Kong Chang Tao Jiao Ge Hao Zhan Hong Sui Kim Lee Park Choi Jung Jeong Kang Cho Yoon Yun Jang Lim Im Oh Seo Shin Kwon Hwang Ahn An Hong Yoo Yu Ko Moon Son Bae Baek Heo Nam Noh Ha Ryu Jeon Pak Ri Rim Nguyễn Nguyen Trần Tran Lê Phạm Pham Hoàng Huỳnh Phan Vũ Võ Đặng Bùi Đỗ Hồ Ngô Dương Lý Đinh Trương Lư Ng Chan Cheung Wong Leung Lau Kwok Ho Chow""".split())
def surname_aliases(entries):
    """entries: [[name, aliases]] in fame order; adds the bare surname as an alias for the best-known holder of it."""
    seen = {}; full = {fold(e[0]) for e in entries}
    for e in entries:
        ws = e[0].split()
        if len(ws) < 2 or ws[0] in EA_SUR and len(ws) <= 4: continue
        s = ws[-1]
        if re.match(r'^(Jr\.?|Sr\.?|II|III|IV)$', s) and len(ws) > 2: s = ws[-2]
        s2 = None
        if len(ws) > 2 and ws[-2].lower() in ('van','de','da','di','der','von','dos','del','le','la','ter','ten','el','al','bin','ben','st','mac'): s2 = ws[-2] + ' ' + s
        f = fold(s)
        if f in seen or f in full or len(f) < 3 or not s[:1].isupper(): continue
        seen[f] = 1; e[1] = list(e[1]) + ([s2] if s2 else []) + [s]
    return entries
