"""First-name and surname questions. Popularity = US Social Security births and US Census counts (public domain)."""
import sys; sys.path.insert(0, '/home/claude/build/src/words/pylib')
from base import *
B = load(); W = B['W']; L = B['level']
AZ = 'abcdefghijklmnopqrstuvwxyz'
NC = SRC + '/names.pickle'
if os.path.exists(NC): tot, dec = pickle.load(open(NC, 'rb'))
else:
    import pyreadr
    df = pyreadr.read_r(X + '/bn/babynames-master/data/babynames.rda')['babynames']
    df['dec'] = (df['year'] // 10 * 10).astype(int)
    tot = {s: g.groupby('name')['n'].sum().astype(int).to_dict() for s, g in df.groupby('sex')}
    dec = {(s, int(d)): g.groupby('name')['n'].sum().sort_values(ascending=False).head(400).index.tolist() for (s, d), g in df.groupby(['sex', 'dec'])}
    pickle.dump((tot, dec), open(NC, 'wb'))
F, M = tot['F'], tot['M']
SKIPN = {'Unknown', 'Baby', 'Infant', 'Male', 'Female', 'Notnamed', 'Unnamed', 'Babyboy', 'Babygirl', 'Boy', 'Girl', 'Christ', 'God', 'Lucifer', 'Adolf', 'Adolph', 'Hitler', 'Isis', 'Gay', 'Gaye', 'Fanny', 'Fannie', 'Dick', 'Dickie', 'Dong', 'Semen', 'Phuc', 'Phuoc', 'Dike', 'Dyke', 'Lolita', 'Osama', 'Randy ', 'Infantof', 'Sexy', 'Jew', 'Jap', 'Aryan', 'Kkk', 'Cinnamon ', 'Messiah '}
def good(n): return n not in SKIPN and not bad(n) and 2 <= len(n) <= 13
def share(a, b, n): return a.get(n, 0) / (a.get(n, 0) + b.get(n, 0))
G = sorted((n for n in F if good(n) and F[n] >= 60 and share(F, M, n) >= .10), key=lambda n: (-F[n], n))
BO = sorted((n for n in M if good(n) and M[n] >= 60 and share(M, F, n) >= .10), key=lambda n: (-M[n], n))
print('girls', len(G), 'boys', len(BO))
num = {3: 'three', 4: 'four', 5: 'five', 6: 'six', 7: 'seven', 8: 'eight', 9: 'nine', 10: 'ten'}
def U(s): return s.upper()

FN = Writer('firstnames')
kept = []
def add(key, p, a, fam, q, alt=None, cap=1500, mn=20, thr=.62, word=True):
    a = a[:cap]; s = set(a[:300])
    for t in kept:
        if min(len(s), len(t)) > .6 * max(len(s), len(t)) and len(s & t) / len(s | t) > thr: return False
    if FN.add(key, p, a, fam, q, c='people', alt=alt, word=word, minimum=mn): kept.append(s); return True
for who, D, lst, tag in (("girl's", F, G, 'girl'), ("boy's", M, BO, 'boy')):
    known = {n for n in lst if D[n] >= 12000}
    k = lambda a: sum(n in known for n in a)
    idx = collections.defaultdict(list)
    for n in lst:
        l = n.lower(); idx['s' + l[0]].append(n); idx['e' + l[-1]].append(n); idx[f'n{len(l)}'].append(n); idx[f'n{len(l)}s{l[0]}'].append(n); idx['x' + l[0] + l[-1]].append(n)
        if len(l) > 2: idx['s' + l[:2]].append(n); idx['e' + l[-2:]].append(n)
        if len(l) > 3: idx['s' + l[:3]].append(n); idx['e' + l[-3:]].append(n)
        for t in {l[i:i + 3] for i in range(1, len(l) - 3)}: idx['c' + t].append(n)
        for t in {l[i] for i in range(len(l) - 1) if l[i] == l[i + 1]}: idx['d' + t].append(n)
        for t in {c for c in l if c in 'jkqvwxyzfbpgh'}: idx['h' + t].append(n)
        if len(l) in (4, 5, 6): idx[f'n{len(l)}e{l[-1]}'].append(n)
    nm = f'{who} name'
    for l in AZ:
        a = idx['s' + l]; add(f'{tag}name|starts={l}', f'Name a {nm} that starts with {U(l)}', a, f'name.{tag}.start', 5 if k(a) >= 12 else 3)
    for l in AZ:
        a = idx['e' + l]
        if k(a) >= 6: add(f'{tag}name|ends={l}', f'Name a {nm} that ends with {U(l)}', a, f'name.{tag}.end', 5 if k(a) >= 25 else 4)
    for n in range(3, 11): 
        a = idx[f'n{n}']; add(f'{tag}name|len={n}', f'Name {"an" if False else "a"} {nm} with {num[n]} letters', a, f'name.{tag}.len', 5 if n < 8 else 4)
    for key in sorted(idx, key=lambda x: (-k(idx[x]), x)):
        a = idx[key]; f = k(a)
        if len(a) < 20: continue
        if key[0] == 's' and len(key) == 3 and f >= 5: add(f'{tag}name|starts={key[1:]}', f'Name a {nm} that starts with {U(key[1:])}', a, f'name.{tag}.start2', 4 if f >= 10 else 3)
        elif key[0] == 's' and len(key) == 4 and f >= 5: add(f'{tag}name|starts={key[1:]}', f'Name a {nm} that starts with {U(key[1:])}', a, f'name.{tag}.start3', 4 if f >= 9 else 3)
        elif key[0] == 'e' and len(key) in (3, 4) and f >= 6: add(f'{tag}name|ends={key[1:]}', f'Name a {nm} that ends with {U(key[1:])}', a, f'name.{tag}.end2', 4 if f >= 12 else 3)
        elif key[0] == 'c' and f >= 9: add(f'{tag}name|contains={key[1:]}', f'Name a {nm} with {U(key[1:])} in the middle', a, f'name.{tag}.mid', 3)
        elif key[0] == 'd' and f >= 5: add(f'{tag}name|double={key[1:]}', f'Name a {nm} with a double {U(key[1:])}', a, f'name.{tag}.double', 4)
        elif key[0] == 'h' and f >= 8: add(f'{tag}name|has={key[1:]}', f'Name a {nm} that contains the letter {U(key[1:])}', a, f'name.{tag}.has', 4)
        elif re.fullmatch('n\\ds[a-z]', key) and f >= 6: add(f'{tag}name|len={key[1]}|starts={key[3]}', f'Name {"a"} {nm} with {num[int(key[1])]} letters that starts with {U(key[3])}', a, f'name.{tag}.lenstart', 4 if f >= 9 else 3)
        elif re.fullmatch('n\\de[a-z]', key) and f >= 6: add(f'{tag}name|len={key[1]}|ends={key[3]}', f'Name {"a"} {nm} with {num[int(key[1])]} letters that ends with {U(key[3])}', a, f'name.{tag}.lenend', 4 if f >= 12 else 3)
        elif key[0] == 'x' and f >= 7: add(f'{tag}name|starts={key[1]}|ends={key[2]}', f'Name a {nm} that starts with {U(key[1])} and ends with {U(key[2])}', a, f'name.{tag}.startend', 4 if f >= 9 else 3)
    s = 'F' if tag == 'girl' else 'M'
    for d in range(1880, 2020, 10):
        a = [n for n in dec[(s, d)] if good(n)]
        if d in (1880, 1910, 1930, 1950, 1970, 1980, 1990, 2000, 2010): add(f'{tag}name|decade={d}', f'Name one of the 200 most popular US {tag}s\' names of the {d}s', [n for n in a[:200]], f'name.{tag}.decade', 4 if d >= 1950 else 3, thr=.75, word=False)
        for l in 'ABCDEGHJKLMNRST':
            b = [n for n in a[:400] if n[0] == l]
            if len(b) >= 20 and d in (1920, 1950, 1980, 2010): add(f'{tag}name|decade={d}|starts={l.lower()}', f'Name a US top-400 {tag}s\' name of the {d}s that starts with {l}', b, f'name.{tag}.decade', 3, thr=.6)
# both
uni = sorted((n for n in F if good(n) and n in M and F[n] >= 400 and M[n] >= 400 and .12 <= share(F, M, n) <= .88), key=lambda n: -min(F[n], M[n]))
add('unisexname', 'Name a first name that is used for both boys and girls', uni, 'name.unisex', 5, word=False)
for l in AZ: add(f'unisexname|starts={l}', f'Name a unisex first name that starts with {U(l)}', [n for n in uni if n[0].lower() == l], 'name.unisex', 4)
for l in 'aeilnnrsty': add(f'unisexname|ends={l}', f'Name a unisex first name that ends with {U(l)}', [n for n in uni if n[-1] == l], 'name.unisex', 4)
for n in (3, 4, 5, 6, 7): add(f'unisexname|len={n}', f'Name a unisex first name with {num[n]} letters', [x for x in uni if len(x) == n], 'name.unisex', 4)
ALL = collections.Counter()
for n in set(F) | set(M):
    if good(n): ALL[n] = F.get(n, 0) + M.get(n, 0)
allp = [n for n, c in ALL.most_common() if c >= 60]
add('firstname|palindrome', 'Name a first name that reads the same backwards', [n for n in allp if n.lower() == n.lower()[::-1] and len(n) > 2], 'name.special', 4, word=True)
lown = {w for w, ids in B['lem'].items() if any(any(x == w for x in B['syn'][i][2]) for i in ids)}
wordy = [n for n in allp if ALL[n] >= 800 and n.lower() in lown and W.get(n.lower(), 0) >= 2.9 and L.get(n.lower(), 99) <= 55]
add('firstname|word', 'Name a first name that is also an ordinary English word', wordy, 'name.special', 5, word=False)
for l in AZ: add(f'firstname|word|starts={l}', f'Name a first name starting with {U(l)} that is also an ordinary word', [n for n in wordy if n[0].lower() == l], 'name.special', 4)
rev = [n for n in allp if ALL[n] >= 300 and n[::-1].capitalize() != n and ALL.get(n[::-1].capitalize(), 0) >= 100]
add('firstname|reverse', 'Name a first name that spells another name backwards', rev, 'name.special', 3)
PLANT = 'Rose Lily Daisy Violet Iris Jasmine Poppy Heather Ivy Holly Hazel Willow Fern Olive Rosemary Dahlia Azalea Camellia Magnolia Marigold Zinnia Primrose Petunia Bryony Clover Lavender Lilac Laurel Myrtle Rowan Juniper Saffron Sage Basil Ginger Aspen Ash Briar Cedar Linden Hyacinth Narcissus Amaryllis Tansy Blossom Orchid Lotus Veronica Angelica Viola Calla Daphne Erica Heath Acacia Aster Begonia Cassia Cicely Clementine Cherry Flora Forrest Bay Bud Buddy Leaf Oak Palmer Reed Rue Senna Sorrel Verbena Yarrow Yew Vine Jacinta Jacaranda Lupin Gardenia Freesia Fuchsia Anise Peony Pansy Rosa Susanna Tamar Hadassah Jessamine Rosalind Ayana Nasrin Yasmin Yasmine Jasmin Lantana Melissa Lobelia Eglantine Ivory Moss Birch Elm Elmer Alder Perry Mimosa Oleander Tulip Sakura Hana Padma Kamala Leilani Olivia Lili Lillie Lilly'.split()
PLANT = [n for n in dict.fromkeys(PLANT) if n not in ('Forrest', 'Ivory', 'Elmer', 'Perry', 'Palmer', 'Ayana', 'Moss') ]
add('firstname|plant', 'Name a first name that is also a flower, tree or plant', sorted(PLANT, key=lambda n: -ALL[n]), 'name.theme', 5, word=False)
GEM = 'Ruby|Rubi;Pearl|Perla;Amber;Jade;Crystal|Krystal;Emerald;Opal;Diamond;Sapphire;Garnet;Beryl;Jasper;Coral;Topaz;Onyx;Gemma|Gem|Jemma;Esmeralda;Goldie|Gold;Silver;Sterling;Amethyst;Agate;Ivory;Jewel|Jewell;Mercury;Flint;Slate;Rocky;Stone;Clay;Cliff;Crystal;Margaret;Peridot;Pierre;Peter;Steele|Steel;Ebony;Jett|Jet;Platinum;Azure;Lapis;Citrine;Marble;Copper;Sandy;Petra;Rhodes;Quartz;Zircon;Cobalt;Kai;Mica;Tiffany;Bijou;Precious'.split(';')
GEM = [g for g in dict.fromkeys(GEM) if g.split('|')[0] not in ('Margaret', 'Pierre', 'Peter', 'Kai', 'Rhodes', 'Tiffany', 'Azure', 'Petra', 'Bijou', 'Cliff')]
add('firstname|gem', 'Name a first name that is also a gem, metal, rock or mineral', sorted(GEM, key=lambda n: -ALL[n.split('|')[0]]), 'name.theme', 4, word=False)
VIRT = 'Grace Faith Hope Charity Joy Patience Prudence Constance Felicity Verity Mercy Honor|Honour Honesty Harmony Serenity Trinity Clemency Chastity Temperance Amity Unity Liberty Justice Destiny Haven Heaven Bliss Blessing Glory Merit True Truth Noble Loyal Ernest Frank Royal Earnest Modesty Comfort Purity Verena Sincere Courage Valor Victory Genesis Journey Miracle Promise Dream Precious Treasure Cherish Desire Ever Peace Sunny Merry Happy Joyous Halo Karma Integrity Tenacity Allegiance Charisma Essence Majesty Reverie Bliss Divinity Infinity Eternity Legacy Lyric Melody Wisdom'.split()
VIRT = [v for v in VIRT if v not in ('Verena', 'Frank', 'Genesis', 'Lyric', 'Melody', 'Reverie', 'Desire', 'Allegiance', 'Halo')]
add('firstname|virtue', 'Name a first name that is also a virtue, quality or uplifting idea', sorted(dict.fromkeys(VIRT), key=lambda n: -ALL[n.split('|')[0]]), 'name.theme', 4, word=False)
PLACE = 'Austin Dallas Houston Paris London Sydney Brooklyn Florence Jordan Virginia Georgia Carolina Charlotte Madison Jackson Savannah Phoenix Chelsea Kent Chester Lincoln Denver Dakota Montana Nevada Arizona Asia India China Kenya Chad Israel Cuba Ireland Holland Britain Francia Vienna Verona Siena|Sienna Milan Roma Adelaide Victoria Alexandria Alberta Regina Logan Santiago Diego Cairo Memphis Orlando Troy Athens Sparta Corinth Bethany Bristol Devon York Lancaster Carlisle Camden Trenton Cheyenne Abilene Augusta Helena Laramie Racine Lorraine Normandy Brittany Champagne Skye Isla Iona Shannon Clare|Clair Kerry Tyrone Erin Tara Kelly Africa America Persia Odessa Valencia Catalina Geneva Rio Salem Eden Zion Sharon Jericho Bethlehem Galilee Carmel Judea Samaria Lydia Delphi Olympia Aspen Boston Raleigh Macon Selma Mobile Tulsa Reno Vegas Hudson Bronx Harlem Chelsea Kensington Camden Windsor Ashton Preston Stratford Wells Bath Lourdes Avalon Melbourne Perth Hamilton Wellington Kingston Jamaica Trinidad Havana Cali Bali Java Malaysia Vietnam Tehran Medina Mecca Kashmir Ganga Berlin Bern Nancy Nice Marseille Dublin Belfast Galway Limerick'.split()
PLACE = [p for p in dict.fromkeys(PLACE) if ALL.get(p.split('|')[0], 0) >= 60 and p not in ('Francia', 'Champagne', 'Mecca', 'Nice')]
add('firstname|place', 'Name a first name that is also a city, state, country or region', sorted(PLACE, key=lambda n: -ALL[n.split('|')[0]]), 'name.theme', 5, word=False)
FN.save()

# ------------------------------------------------------------------- surnames
SN = Writer('surnames'); kept.clear()
OP = set('BRIEN BRYAN BRYANT CONNOR CONNER CONNELL NEILL NEIL NEAL DONNELL REILLY RILEY HARA KEEFE KEEFFE LEARY MALLEY ROURKE RORKE SULLIVAN SHEA TOOLE DELL GRADY HARE DWYER FARRELL FLAHERTY FLYNN GORMAN HALLORAN HEARN KANE LAUGHLIN LOUGHLIN MARA MEARA DEA DOHERTY DONOGHUE DONOHUE DONOVAN DOWD DRISCOLL CALLAGHAN BOYLE BANNON CARROLL CASEY BERRY KELLY KELLEY MALLEY GARA HAGAN HANLON HARRA HERRON KEEF LOONEY MAHONEY QUINN REGAN ROARK STEEN SHAUGHNESSY SHIELDS TIERNEY FALLON DAY DANIEL BOYLE BRIAN BANION BARR CAIN DAIR DOM DONOGHUE FERRALL'.split())
def disp(n):
    if n.startswith('MC') and len(n) > 4 and n[2] not in 'E' or n.startswith('MCE') and len(n) > 5: return 'Mc' + n[2:].capitalize()
    if n[0] == 'O' and n[1:] in OP: return "O'" + n[1:].capitalize()
    return n.capitalize()
sc = [(r['name'], int(r['count'])) for r in csv.DictReader(open(RAW + '/surnames.csv')) if r['count'].isdigit()]
SBAD = set('gay dick dicks butt butts cock cocks hoare hoar hoer fuchs dyke dykes hooker hookers gaylord gays coon coons wang dong pecker dickhaut fagan faggard fagg nigro negro weiner wiener analla sexton sex sexson titus tittle hiscock hitchcock hancock lipshitz schitt shitta bastarache bastard rapp boner boob boobe hitler himmler goering goebbels mengele eichmann shat cum cummings dickens dickerson dickey dickson dickinson dickman'.split()) - set('sexton hitchcock hancock titus tittle cummings dickens dickerson dickson dickinson fuchs rapp fagan hoare lipshitz weiner wiener wang dickey nigro dickman hiscock'.split())
SKIPS = {'ALL OTHER NAMES', 'UNKNOWN', 'NONE', 'BABY'}
SU = [(disp(n), c) for n, c in sc if n not in SKIPS and n.isalpha() and 2 <= len(n) <= 16 and c >= 700 and n.lower() not in SBAD and not re.search('fuck|shit|cunt|nigg|fagg|slut|whor', n.lower())]
cs = dict(SU); print('surnames', len(SU))
def fold(n): return re.sub('[^a-z]', '', n.lower())
kn = {n for n, c in SU if c >= 45000}
ks = lambda a: sum(n in kn for n in a)
def adds(key, p, a, fam, q, cap=1800, mn=20, thr=.62, word=True, alt=None):
    a = a[:cap]; s = set(a[:300])
    for t in kept:
        if min(len(s), len(t)) > .6 * max(len(s), len(t)) and len(s & t) / len(s | t) > thr: return False
    if SN.add(key, p, a, fam, q, c='people', word=word, minimum=mn, alt=alt): kept.append(s); return True
ix = collections.defaultdict(list)
for n, c in SU:
    l = fold(n); ix['s' + l[0]].append(n); ix['e' + l[-1]].append(n); ix[f'n{len(l)}'].append(n); ix['x' + l[0] + l[-1]].append(n); ix[f'n{len(l)}s{l[0]}'].append(n)
    if len(l) > 2: ix['s' + l[:2]].append(n); ix['e' + l[-2:]].append(n)
    if len(l) > 3: ix['s' + l[:3]].append(n); ix['e' + l[-3:]].append(n)
    if len(l) > 5: ix['e' + l[-4:]].append(n); ix['s' + l[:4]].append(n)
    for t in {l[i] for i in range(len(l) - 1) if l[i] == l[i + 1]}: ix['d' + t].append(n)
adds('surname|starts=mc', 'Name a surname that starts with MC', ix['smc'], 'surname.start', 5)
adds("surname|starts=o'", "Name an Irish-style surname that starts with O'", [n for n in cs if n.startswith("O'")], 'surname.start', 4)
adds('surname|starts=van', 'Name a surname that starts with VAN', ix['svan'], 'surname.start', 4)
for l in AZ: adds(f'surname|starts={l}', f'Name a surname that starts with {U(l)}', ix['s' + l], 'surname.start1', 5 if ks(ix['s' + l]) >= 10 else 3)
for l in AZ:
    if ks(ix['e' + l]) >= 5: adds(f'surname|ends={l}', f'Name a surname that ends with {U(l)}', ix['e' + l], 'surname.end1', 4)
for n in range(2, 11): adds(f'surname|len={n}', f'Name a surname with {({2: "two"} | num)[n]} letters', ix[f'n{n}'], 'surname.len', 4)
for key in sorted(ix, key=lambda x: (-ks(ix[x]), x)):
    a = ix[key]; f = ks(a)
    if len(a) < 22: continue
    if key[0] == 's' and len(key) == 3 and f >= 4: adds(f'surname|starts={key[1:]}', f'Name a surname that starts with {U(key[1:])}', a, 'surname.start2', 4 if f >= 12 else 3)
    elif key[0] == 's' and len(key) == 4 and f >= 4: adds(f'surname|starts={key[1:]}', f'Name a surname that starts with {U(key[1:])}', a, 'surname.start3', 3)
    elif key[0] == 'e' and len(key) in (3, 4, 5) and f >= 4 + (len(key) == 3) * 2: adds(f'surname|ends={key[1:]}', f'Name a surname that ends with {U(key[1:])}', a, 'surname.end2', 4 if f >= 14 else 3)
    elif key[0] == 'd' and f >= 5: adds(f'surname|double={key[1]}', f'Name a surname with a double {U(key[1])}', a, 'surname.double', 4)
    elif key[0] == 'x' and f >= 7: adds(f'surname|starts={key[1]}|ends={key[2]}', f'Name a surname that starts with {U(key[1])} and ends with {U(key[2])}', a, 'surname.startend', 3)
    elif re.fullmatch('n\\ds[a-z]', key) and f >= 7: adds(f'surname|len={key[1]}|starts={key[3]}', f'Name a surname with {num[int(key[1])]} letters that starts with {U(key[3])}', a, 'surname.lenstart', 3)
for e, t in (('berg', 'BERG'), ('stein', 'STEIN'), ('man', 'MAN'), ('mann', 'MANN'), ('ton', 'TON'), ('ford', 'FORD'), ('field', 'FIELD'), ('wood', 'WOOD'), ('ski', 'SKI'), ('sen', 'SEN'), ('son', 'SON'), ('ley', 'LEY'), ('ham', 'HAM'), ('worth', 'WORTH'), ('land', 'LAND'), ('well', 'WELL'), ('smith', 'SMITH'), ('hill', 'HILL'), ('ville', 'VILLE'), ('burg', 'BURG'), ('stone', 'STONE'), ('house', 'HOUSE'), ('ian', 'IAN'), ('elli', 'ELLI'), ('ini', 'INI'), ('ova', 'OVA'), ('ura', 'URA'), ('moto', 'MOTO'), ('kowski', 'KOWSKI'), ('ridge', 'RIDGE'), ('dale', 'DALE'), ('gan', 'GAN'), ('eau', 'EAU'), ('oglu', 'OGLU'), ('opoulos', 'OPOULOS'), ('ez', 'EZ')):
    adds(f'surname|ends={e}', f'Name a surname that ends with {t}', [n for n, c in SU if fold(n).endswith(e) and fold(n) != e], 'surname.end2', 4 if e in ('son', 'man', 'ez', 'ton', 'ford', 'ley', 'berg', 'stein', 'ski') else 3)
JOBS = '''Smith Taylor Miller Clark|Clarke Walker Baker Cook|Cooke Cooper Carter Parker Turner Wright Mason Hunter Fisher Marshall Butler Potter Weaver Gardner|Gardiner Shepherd|Sheppard Palmer Archer Bowman Chandler Fletcher Sawyer Thatcher Tanner Tyler Wheeler Ward Webster Brewer Carpenter Barber Bishop Pope Priest Abbott|Abbot Dean Deacon Judge Knight Page Squire|Squires Steward|Stewart|Stuart Spencer Spicer Skinner Slater Plummer Painter Porter Proctor|Procter Reeve|Reeves Sargent|Sergeant Major Farmer Forester|Forster|Foster Granger Harper Piper Hooper Horner Joiner|Joyner Mercer Merchant Chapman Naylor|Nailer Packer Sadler|Saddler Sexton Singer Shearer|Sherman Shoemaker Fowler Fuller Glover Goldsmith Cutler Currier Collier Dyer Draper Falconer|Faulkner Ferrier Bailey|Bailiff Baxter Bowyer|Boyer Brazier Burgess Cartwright Wainwright Arkwright Chamberlain|Chamberlin Crocker Drummer Thresher Tinker Tucker Walker Weber Schmidt Schneider Muller|Mueller Fischer Wagner|Waggoner Zimmerman|Zimmermann Kaufman|Kaufmann Schumacher Becker Bauer Koch Hoffman|Hoffmann Meyer|Meier Richter Schultz|Schulz Lehman Shoemaker Constable Beadle Friar Monk Nunn Parsons|Parson Vickers|Vicars Clerk Scribner Scrivener Usher Marriner|Mariner Sailor|Saylor Sellers|Seller Chaffer Tiller Tillman Ploughman|Plowman Shepard Woodman Woodward Forrester Hawker Hayward Coward Herder|Herdman Hurd Milner Millward Mowrer Mower Oliver Osler|Ostler Paver Pitman Pottinger Rider|Ryder Ropert|Roper Sawyers Schreiber Scully Skipper Spinner Stringer Stainer Stoner Sumner|Summoner Tailor Teller Tyson Trainer|Trainor Trotter Trumper Venter Wade Waterman Wayman Whittaker Workman Yeoman|Yeomans Farrier Ferrer|Ferrari|Ferraro Herrera Zapatero Guerrero Marin Pastor Sacristan Molina|Molinari Molinero Pellegrino Fabbri|Fabri Barbieri Sartori Conti Marchetti Cavaliere Leclerc Lefebvre|Lefevre Charpentier Boucher Boulanger Fournier Marchand Meunier Mercier Bouvier Berger Chevalier Tessier|Teissier Couturier Lemaire Kuznetsov Kowalski Kovac|Kovacs Novak Ferreira Machado Patel Gandhi Chaudhary|Chaudhry|Choudhury Desai Khan Contractor Singer Master Masters Captain Merriman Laborde Cantor Kantor'''
jl = []
for x in dict.fromkeys(re.findall(r'\S+', JOBS)): jl.append(x)
rm = {'Oliver', 'Tyson', 'Wade', 'Trumper', 'Stoner', 'Merriman', 'Laborde', 'Coward', 'Chaffer', 'Scully', 'Marin', 'Conti', 'Pottinger', 'Guerrero', 'Whittaker', 'Shepard', 'Forrester', 'Mowrer', 'Pellegrino', 'Molina|Molinari', 'Ropert|Roper', 'Herrera', 'Novak', 'Khan', 'Master', 'Venter', 'Ferreira', 'Machado'}
jl = [x for x in jl if x not in rm] + ['Roper', 'Molinari|Molina']
adds('surname|job', 'Name a surname that is also a job or comes from one', sorted(jl, key=lambda x: -max(cs.get(n, 0) for n in x.split('|'))), 'surname.theme', 5, word=False)
low = {w for w in lown if L.get(w, 99) <= 50 and W.get(w, 0) >= 2.9}
sw = [n for n, c in SU if fold(n) in low and c >= 1200]
adds('surname|word', 'Name a surname that is also an ordinary English word', sw, 'surname.theme', 5, word=False)
for l in AZ: adds(f'surname|word|starts={l}', f'Name a surname starting with {U(l)} that is also an ordinary word', [n for n in sw if n[0].lower() == l], 'surname.theme', 4)
sf = [n for n, c in SU if ALL.get(n, 0) >= 6000 and c >= 4000]
adds('surname|firstname', 'Name a surname that is also a common first name', sf, 'surname.theme', 5, word=False)
for l in AZ: adds(f'surname|firstname|starts={l}', f'Name a surname starting with {U(l)} that is also a first name', [n for n in sf if n[0].lower() == l], 'surname.theme', 4)
SYN = B['syn']
kids = collections.defaultdict(list)
for i, s in SYN.items():
    for r, t, _ in s[3]:
        if r in ('@', '@i'): kids[t].append(i)
def under(ids):
    seen = set(); st = list(ids); out = set()
    while st:
        i = st.pop()
        if i in seen: continue
        seen.add(i); out |= {x for x in SYN[i][2] if x.islower()}; st += kids[i]
    return out
def sense(w, k=0): return [i for i in B['lem'][w] if i[0] == 'n'][k]
ani = under([sense('animal')]) ; col = set('brown white black green gray grey blue gold golden silver rose pink tan olive amber rust ivory ruby hazel teal cherry orange lemon scarlet violet russet sandy blackwood ash copper coral plum berry raven sable ebony jade pearl indigo sage moss cream straw flint snow slate steel stone umber sienna'.split()) - {'blackwood', 'straw', 'flint', 'snow', 'stone', 'raven', 'sable', 'steel'}
anx = 'man king miller barber cook queen martin parson major dean guy young may baker soldier monarch swift sire male female human person varmint head beast worker drone game stocker prey pet mount chaser stayer stock critter thoroughbred homo world mankind humanity humankind baby child kitty tom billy jack jenny jill nanny bob sage painted emperor admiral viceroy duke earl marshall skipper ringer purple blue copper gray grey hood racer whip setter pointer spitz scotch kelly dam grade parr sweeper blood layer cob bay roan pinto black white brown painter turner diana coma monk sea virginia green carpenter soldier fuller miller buffalo morgan pacer spring rocky mark harry curry charlie dolly jimmy pug'.split()
an2 = [n for n, c in SU if fold(n) in ani and fold(n) in W and fold(n) not in set(anx) - {'martin'} and W[fold(n)] >= 2.2]
EXTRA_AN = ['Wolfe', 'Lyon', 'Lyons', 'Byrd', 'Hogg', 'Crabb', 'Crabbe', 'Foxx', 'Wolff', 'Fishe', 'Bullock', 'Buckley']
print('animal surnames', an2[:200])
adds('surname|animal', 'Name a surname that is also an animal', an2, 'surname.theme', 5, word=False)
co = [n for n, c in SU if fold(n) in col] + ['Greene', 'Browne', 'Whyte']
co = sorted(set(co), key=lambda n: -cs.get(n, 0))
co = [('Green|Greene' if n == 'Green' else 'Brown|Browne' if n == 'Brown' else 'White|Whyte' if n == 'White' else 'Gray|Grey' if n == 'Gray' else n) for n in co if n not in ('Greene', 'Browne', 'Whyte', 'Grey')]
adds('surname|colour', 'Name a surname that is also a colour', co, 'surname.theme', 5, word=False, alt=['Name a last name that is also a color'])
SN.save()
