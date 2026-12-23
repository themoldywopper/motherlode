"""Landmarks, geography, institutions and historical events from Wikipedia lead sentences (CC BY-SA 3.0): type + location tags + fame."""
import re, math, pickle, collections, csv, json, os
from common import *
import geonamescache
cs = countries(); g = geonamescache.GeonamesCache()
T = collections.OrderedDict()
def t(k, rx): T[k] = rx
t('river', r'river|tributary'); t('lake', r'lake|loch|reservoir|lagoon|crater lake'); t('mountain', r'mountain|peak|summit|fell|munro'); t('mountain range', r'mountain range|range of mountains|range of hills|massif|mountain chain|hill range'); t('volcano', r'volcano|stratovolcano|shield volcano|caldera|volcanic cone|volcanic field'); t('island', r'island|islet|atoll|barrier island|isle'); t('archipelago', r'archipelago|island group|group of islands|chain of islands'); t('waterfall', r'waterfall|waterfalls|cascade'); t('glacier', r'glacier|ice cap|icefield'); t('valley', r'valley|glen|dale'); t('gorge', r'canyon|gorge|ravine'); t('beach', r'beach'); t('bay', r'bay|gulf|inlet|fjord|sound|cove'); t('cave', r'cave|cavern|cave system|caves'); t('desert', r'desert'); t('forest', r'forest|woodland|rainforest'); t('national park', r'national park'); t('nature reserve', r'nature reserve|wildlife sanctuary|game reserve|wildlife refuge|national wildlife refuge|biosphere reserve|bird sanctuary|tiger reserve'); t('state park', r'state park|provincial park|country park|regional park'); t('peninsula', r'peninsula|headland|cape|promontory'); t('strait', r'strait|channel'); t('mountain pass', r'mountain pass|pass'); t('dam', r'dam|hydroelectric dam'); t('bridge', r'bridge|viaduct|footbridge|suspension bridge'); t('tunnel', r'tunnel'); t('canal', r'canal'); t('sea', r'sea|marginal sea')
t('castle', r'castle|castles|tower house|chateau|château'); t('palace', r'palace'); t('fort', r'fort|fortress|fortification|citadel|hill fort'); t('country house', r'country house|manor house|stately home|mansion|historic house|villa'); t('church', r'church|basilica|chapel|parish church'); t('cathedral', r'cathedral'); t('mosque', r'mosque'); t('temple', r'temple|Hindu temple|Buddhist temple|shrine|gurdwara|gurudwara|pagoda'); t('synagogue', r'synagogue'); t('monastery', r'monastery|abbey|priory|convent|friary'); t('museum', r'museum|art gallery|art museum|science museum|gallery'); t('theatre', r'theatre|theater|opera house|concert hall|playhouse|music venue|performing arts center|performing arts centre|auditorium'); t('stadium', r'stadium|arena|sports venue|football ground|football stadium|multi-purpose stadium|ballpark|sports ground'); t('cricket ground', r'cricket ground|cricket stadium'); t('skyscraper', r'skyscraper|high-rise|high-rise building|office tower|residential tower|supertall'); t('tower', r'tower|observation tower|bell tower|clock tower|television tower'); t('hotel', r'hotel|resort|casino|inn'); t('hospital', r'hospital|medical center|medical centre'); t('prison', r'prison|jail|penitentiary|correctional facility'); t('railway station', r'railway station|train station|railroad station|metro station|subway station|Underground station|rapid transit station|underground station|tube station|commuter rail station|station'); t('school', r'school|high school|secondary school|grammar school|boarding school|independent school|public school'); t('university', r'university|research university|public university|private university|liberal arts college|college'); t('library', r'library'); t('zoo', r'zoo|zoological park|aquarium|safari park|wildlife park|zoological garden'); t('park', r'park|public park|urban park|city park|botanical garden|botanic garden|garden|gardens'); t('square', r'square|public square|town square|plaza|piazza'); t('street', r'street|road|avenue|boulevard|thoroughfare|lane'); t('shopping centre', r'shopping mall|shopping centre|shopping center|mall|department store'); t('market', r'market|bazaar|souk'); t('lighthouse', r'lighthouse'); t('monument', r'monument|memorial|war memorial|statue|mausoleum|tomb|obelisk|triumphal arch|equestrian statue|sculpture'); t('theme park', r'amusement park|theme park|water park|waterpark|leisure park'); t('racecourse', r'racecourse|race course|horse racing venue|racetrack|race track|motor racing circuit|motorsport venue|motorsport race track|racing circuit'); t('golf course', r'golf club|golf course|country club|golf resort'); t('ski resort', r'ski resort|ski area'); t('archaeological site', r'archaeological site|ancient city|ancient town|ruined city|prehistoric site|stone circle|Mayan site|Maya site|Roman site|ancient Greek city'); t('building', r'building')
t('village', r'village|hamlet'); t('district', r'neighbourhood|neighborhood|suburb|district|area|locality|borough|quarter|ward'); t('town', r'town|market town|seaside town|resort town|seaside resort|spa town'); t('port', r'port|seaport|harbour|harbor'); t('airport', r'airport|international airport|air base|airfield|aerodrome')
t('newspaper', r'newspaper|daily newspaper|tabloid|broadsheet|weekly newspaper'); t('magazine', r'magazine'); t('TV channel', r'television channel|television network|TV channel|television station|TV station|pay television channel|broadcast television network|cable channel|broadcaster'); t('radio station', r'radio station|radio network'); t('airline', r'airline|low-cost carrier|low-cost airline|flag carrier|regional airline|cargo airline'); t('bank', r'bank|commercial bank|investment bank|private bank|central bank|public sector bank'); t('car maker', r'automobile manufacturer|car manufacturer|automaker|carmaker|automotive manufacturer|motor vehicle manufacturer|sports car manufacturer|automobile company|automotive company|car marque|automobile marque|manufacturer of automobiles|manufacturer of cars|luxury car'); t('company', r'company|corporation|conglomerate|manufacturer|firm|retailer|multinational|business|holding company|brand|enterprise|startup|chain'); t('publisher', r'publisher|publishing company|publishing house|book publisher'); t('record label', r'record label'); t('brewery', r'brewery|brewing company|distillery|winery|brewer'); t('drug company', r'pharmaceutical company|biotechnology company|drug company'); t('football club', r'football club|association football club|soccer club|football team|soccer team|association football team'); t('rugby club', r'rugby union club|rugby union team|rugby league club|rugby club|rugby league team|rugby football club'); t('basketball team', r'basketball club|basketball team'); t('ice hockey team', r'ice hockey team|ice hockey club|hockey team'); t('baseball team', r'baseball team|baseball club'); t('American football team', r'American football team'); t('cricket team', r'cricket team|cricket club|cricket franchise'); t('orchestra', r'orchestra|symphony orchestra|philharmonic orchestra'); t('charity', r'charity|charitable organization|charitable organisation|non-governmental organization|nonprofit organization|non-profit organization'); t('political party', r'political party|party'); t('trade union', r'trade union|labor union|labour union'); t('festival', r'festival|music festival|film festival|carnival'); t('railway line', r'railway line|railway|metro line|rapid transit system|metro system|heritage railway|light rail|railroad')
t('war', r'war|armed conflict|military conflict|conflict|civil war'); t('rebellion', r'rebellion|revolt|uprising|revolution|insurrection|mutiny|insurgency'); t('treaty', r'treaty|peace treaty|agreement|accord'); t('dynasty', r'dynasty|royal house|imperial house|noble family'); t('empire', r'empire|kingdom|sultanate|khanate|caliphate|principality|duchy|city-state|emirate|historical state|former state|confederation|grand duchy|state'); t('ship', r'ocean liner|battleship|destroyer|frigate|submarine|aircraft carrier|cruiser|warship|sailing ship|cruise ship|passenger ship|ship of the line|galleon|steamship|ship|yacht|ferry|corvette'); t('aircraft', r'fighter aircraft|bomber|fighter|airliner|helicopter|biplane|monoplane|jet aircraft|aircraft|jet airliner|trainer aircraft|light aircraft|reconnaissance aircraft'); t('language', r'language|dialect|Bantu language|creole language|sign language|languages'); t('ethnic group', r'ethnic group|tribe|indigenous people|Native American tribe|people|ethnoreligious group|nomadic people|ethnic minority'); t('holiday', r'public holiday|holiday|national holiday|Hindu festival|religious festival|feast day'); t('locomotive', r'steam locomotive|locomotive'); t('trophy', r'trophy|award|medal|prize')
RX = re.compile(r'(?<![\w-])(' + '|'.join(sorted({x for v in T.values() for x in v.split('|')}, key=len, reverse=True)) + r')(?![\w-])')
W2T = {}
for k, v in T.items():
    for x in v.split('|'): W2T.setdefault(x, k)
VERB = re.compile(r"\b(?:is|was|are|were)\b (?:currently |now |formerly |also |both )*(?:an? |the |one of the )")
# --- gazetteer
GZ = {}
def gz(n, *tags):
    if n and n not in GZ: GZ[n] = tags
from people_parse import DEM
for k in SOV | {'HK','PR','GL','MO','GI','FO','BM','KY','GU','IM','JE','GG'}:
    if k not in cs: continue
    gz(cs[k]['name'], 'C:' + k)
for n, k in {'the United States':'US','United States':'US','USA':'US','U.S.':'US','United States of America':'US','America':None,'UK':'GB','Great Britain':'GB','United Kingdom':'GB','Burma':'MM','Republic of Ireland':'IE','County Cork':'IE','County Kerry':'IE','County Dublin':'IE','County Galway':'IE','County Mayo':'IE','County Donegal':'IE','County Clare':'IE','County Limerick':'IE','County Tipperary':'IE','County Wexford':'IE','County Kilkenny':'IE','County Waterford':'IE','County Wicklow':'IE','County Kildare':'IE','County Meath':'IE','County Louth':'IE','County Sligo':'IE','People\'s Republic of China':'CN','Republic of Korea':'KR','Democratic Republic of the Congo':'CD','Czechia':'CZ','Côte d\'Ivoire':'CI','East Timor':'TL','Bosnia':'BA','Macedonia':'MK','Swaziland':'SZ','Holland':'NL','Timor-Leste':'TL','Cape Verde':'CV'}.items():
    if k: gz(n, 'C:' + k)
UKN = {'England':'ENG','Scotland':'SCT','Wales':'WLS','Northern Ireland':'NIR'}
for n, k in UKN.items(): gz(n, 'C:GB', 'R:GB-' + k)
for n in 'Kent|Essex|Sussex|East Sussex|West Sussex|Surrey|Hampshire|Dorset|Devon|Cornwall|Somerset|Wiltshire|Gloucestershire|Oxfordshire|Buckinghamshire|Berkshire|Hertfordshire|Bedfordshire|Cambridgeshire|Norfolk|Suffolk|Lincolnshire|Nottinghamshire|Leicestershire|Rutland|Northamptonshire|Warwickshire|Worcestershire|Herefordshire|Shropshire|Staffordshire|Derbyshire|Cheshire|Lancashire|Merseyside|Greater Manchester|Yorkshire|North Yorkshire|South Yorkshire|West Yorkshire|East Riding of Yorkshire|County Durham|Northumberland|Cumbria|Tyne and Wear|West Midlands|Greater London|Isle of Wight'.split('|'): gz(n, 'C:GB', 'R:GB-ENG', 'K:' + n)
for n in 'Highland|Aberdeenshire|Fife|Argyll and Bute|Perth and Kinross|Moray|Angus|Dumfries and Galloway|Scottish Borders|East Lothian|Midlothian|West Lothian|Stirling|South Lanarkshire|North Lanarkshire|Ayrshire|Skye|Orkney|Shetland|Outer Hebrides|Caithness|Sutherland|Argyll|Perthshire|Lanarkshire'.split('|'): gz(n, 'C:GB', 'R:GB-SCT')
for n in 'Gwynedd|Powys|Pembrokeshire|Carmarthenshire|Ceredigion|Conwy|Anglesey|Glamorgan|Vale of Glamorgan|Monmouthshire|Denbighshire|Flintshire|Wrexham|Rhondda Cynon Taf|Snowdonia'.split('|'): gz(n, 'C:GB', 'R:GB-WLS')
for n in 'County Antrim|County Down|County Armagh|County Fermanagh|County Tyrone|County Londonderry'.split('|'): gz(n, 'C:GB', 'R:GB-NIR')
for r in g.get_us_states().values(): gz(r['name'] if r['name'] not in ('Georgia',) else 'Georgia, United States', 'C:US', 'R:US-' + r['code'])
gz('Washington, D.C.', 'C:US', 'T:Washington, D.C.')
sub = {}
for r in csv.DictReader(open(SRC + '/worldcities.csv', encoding='utf8')): sub.setdefault((r['country'], r['subcountry']), 1)
CN2 = {v['name']: k for k, v in cs.items()}
for (c, s) in sub:
    k = CN2.get(c)
    if k in ('IN','CA','AU') and s and s not in ('Punjab',): gz(s, 'C:' + k, f'R:{k}-{s}')
    elif k in ('DE','IT','ES','FR','JP','BR','MX','CN','ZA','NL','CH','AT','PK','ID','PH','NG','PL','TR','SE','NO','AR','NZ') and s and s not in ('Mexico','Punjab','Central','Santa Cruz','Distrito Federal','Amazonas','San Juan','Cordoba','La Rioja','Santa Fe','Limburg','Western','Northern','Eastern','Southern','Victoria','North','South','East','West','Valencia','Madrid','Hamburg','Bremen','Kyoto','Tokyo','Osaka','Beijing','Shanghai','Rio de Janeiro','Sao Paulo'): gz(s, 'C:' + k)
for n, k in {'Bavaria':'DE','Tuscany':'IT','Lombardy':'IT','Catalonia':'ES','Andalusia':'ES','Normandy':'FR','Brittany':'FR','Provence':'FR','Hokkaido':'JP','Honshu':'JP','Kyushu':'JP','Tibet':'CN','Hessen':'DE','Hesse':'DE','Saxony':'DE','Crete':'GR','Quebec':'CA','Québec':'CA','Transylvania':'RO','Siberia':'RU','Patagonia':'AR','Bali':'ID','Java':'ID','Sumatra':'ID','Luzon':'PH','Mindanao':'PH','Sabah':'MY','Sarawak':'MY','Zanzibar':'TZ','South Tyrol':'IT','Baden-Württemberg':'DE','Rhineland-Palatinate':'DE','North Rhine-Westphalia':'DE','Lower Saxony':'DE','Schleswig-Holstein':'DE','Thuringia':'DE','Brandenburg':'DE','Mecklenburg-Vorpommern':'DE','Saxony-Anhalt':'DE'}.items(): gz(n, 'C:' + k)
BIGC = {}
CS = json.load(open(SRC + '/city_score.json'))
ALLC = sorted(CS.items(), key=lambda kv: -kv[1])
WORDY = {'Nice','Bath','Reading','Male','Of','Split','Most','Hull','Mobile','Orange','Victoria','Georgetown','Santa Cruz','San Juan','Union','Central','Independence','Liberty','Columbia','Boa Vista','Imperial','Best','Bar','Lincoln','Jackson','Washington','Salem','Lancaster','Hamilton','Windsor','Richmond','Kingston','Birmingham','Cambridge','Newcastle','Durham','York','San Jose','San José','Córdoba','Valencia','Mérida','León','Santiago','Santo Domingo','Barcelona','Alexandria','Perth','Tripoli','Hyderabad'}
for key, s in ALLC:
    c, n = key.split('|', 1)
    if s < 5.35 or n in WORDY and not (c, n) in {('GB','Bath'),('GB','Birmingham'),('ES','Barcelona'),('AU','Perth'),('EG','Alexandria'),('GB','Hull'),('IN','Hyderabad'),('CL','Santiago'),('GB','York')}: continue
    gz(n, 'C:' + c, 'T:' + n) if c in cs else None
for n in ('New York City','Manhattan','Brooklyn','Queens','The Bronx','Staten Island'): GZ[n] = ('C:US','R:US-NY','T:New York City')
gz('Westminster','C:GB','R:GB-ENG','T:London'); gz('City of London','C:GB','R:GB-ENG','T:London'); gz('Camden','C:GB','R:GB-ENG','T:London'); gz('Kensington','C:GB','R:GB-ENG','T:London'); GZ['London'] = ('C:GB','R:GB-ENG','T:London'); GZ['Edinburgh'] = ('C:GB','R:GB-SCT','T:Edinburgh'); GZ['Glasgow'] = ('C:GB','R:GB-SCT','T:Glasgow'); GZ['Cardiff'] = ('C:GB','R:GB-WLS','T:Cardiff'); GZ['Belfast'] = ('C:GB','R:GB-NIR','T:Belfast')
STN = {r['name'] for r in g.get_us_states().values()}
CAP = re.compile(r"[A-ZÀ-ÖØ-ÞŁŚŠŽČĐ][\w'’.\-–]*(?:,? (?:of |and |de |the |la |do |du |upon |am |del )?[A-ZÀ-ÖØ-ÞŁŚŠŽČĐ][\w'’.\-–]*)*")
STOPL = re.compile(r"\b(?:near|border|bordering|named after|named for|tributary|between|similar to|opposite|founded by|built by|designed by|owned by|between|against|separat\w+|connect\w+|flows? (?:through|into|from)|facing|towards?|which|that|who|where|dedicated to|modelled|modeled|after|by|for|from)\b|;")
def tags(txt, dem):
    s = STOPL.search(txt)
    if s: txt = txt[:s.start()]
    out = []
    for m in CAP.finditer(txt[:190]):
        parts = [p.strip(" ,.") for p in m.group(0).split(',')]
        full = m.group(0).strip(' ,.')
        cand = [full] + parts
        if len(parts) >= 2:
            # "Portland, Oregon" -> trust the state, not the city name alone
            last = parts[-1]
            if last in GZ or last in STN or last == 'Georgia':
                tg = GZ.get(last, ())
                if last == 'Georgia' and len(parts) >= 2: tg = ('C:US', 'R:US-GA')
                out += tg
                first = parts[0]
                if first in GZ and set(x for x in GZ[first] if x[:2] == 'C:') & set(tg): out += GZ[first]
                for p in parts[1:-1]:
                    if p in GZ and set(x for x in GZ[p] if x[:2] == 'C:') & set(tg): out += GZ[p]
                continue
        for p in parts:
            if p in GZ: out += GZ[p]; continue
            w = p.split()
            hit = False
            for n in range(min(4, len(w)), 0, -1):
                for i in range(len(w) - n + 1):
                    q = ' '.join(w[i:i + n])
                    if q in GZ and n >= 1 and (n > 1 or i == len(w) - 1 or len(w) <= 2): out += GZ[q]; hit = True; break
                if hit: break
        if sum(x[:2] == 'C:' for x in out) >= 3: break
    if not any(x[:2] == 'C:' for x in out) and dem: out += dem
    return list(dict.fromkeys(out))
DR = re.compile(r'(?<![\w-])(' + '|'.join(sorted(map(re.escape, DEM), key=len, reverse=True)) + r')(?![\w])')
BAT = re.compile(r"^(?:First |Second |Third |Fourth |Fifth |Naval |The |\d{4} |Great )*(Battle|Siege|Raid|Sack|Fall|Capture|Relief|Bombardment|Action|Skirmish|Attack|Assault|Blitz|Storming) (?:of|on|for|at) ")
WAR = re.compile(r"\b((?:[A-Z][\w'’–\-]+ )*(?:Wars?|Revolution|Rebellion|Crusades?|Campaign|Uprising|Revolt|Mutiny|Rising|Troubles|Conquest)(?: (?:II|I|One|Two))?(?: of (?:the )?[A-Z][\w'’–\-]+(?: [A-Z][\w'’–\-]+)*)?)")
if __name__ == '__main__':
    out = []; bat = []; n = 0
    SKIP = re.compile(r'^(List|Lists|Outline|History|Timeline|Index|Glossary|Economy|Culture|Geography|Demographics|Politics|Transport|Tourism|Education|Religion|Template|Portal|Administrative|Districts|Architecture) (of|in) |\b(in|at) (film|music|literature)$|(season|election|elections|Championship|Championships|tournament|Olympics)\b')
    for l in open(SRC + '/wiki/things.tsv', encoding='utf8', errors='replace'):
        n += 1
        c = l.rstrip('\n').split('\t')
        if len(c) < 4: continue
        title, b, bolds, lead = c[0], int(c[1]), c[2], c[3]
        if SKIP.search(title): continue
        m = BAT.match(title)
        if m:
            bat.append((title, b, bolds, lead)); continue
        if b < 1300: continue
        v = VERB.search(lead, min(2, len(lead)), 330)
        if not v: continue
        x = RX.search(lead, v.end(), v.end() + 95)
        if not x: continue
        pre = lead[v.end():x.start()]
        if re.search(r'\b(in|of|on|at|from|by|for|to|with|near|the)\b (?!the (?:largest|oldest|tallest|most|main|first|biggest|second))', pre) and not re.match(r'(largest|oldest|tallest|highest|longest|main|first|second|third|most|former|only|biggest|smallest|name|site|home|flag|national|official|type|kind|form|group|part)', pre): continue
        # several type words in a row: keep the last of the noun phrase ("railway station building", "castle hotel")
        kinds = [W2T[x.group(1)]]; e = x.end()
        while True:
            y = RX.match(lead, e + 1)
            if y and lead[e:e + 1] == ' ': kinds = [W2T[y.group(1)]]; e = y.end()
            else: break
        k2 = re.match(r'(?:,| and| and a| or| or a| and an) (?:an? )?((?:[a-z]+ ){0,2})', lead[e:e + 40])
        y = RX.search(lead, e, e + 28)
        if y and re.match(r'^(,| and| or)( an?| the| former| historic| ruined)*\s*$', lead[e:y.start()]): kinds.append(W2T[y.group(1)])
        dem = ['C:' + DEM[z] for z in DR.findall(pre + ' ') if len(DEM[z]) == 2 and DEM[z] in cs]
        for z in DR.findall(pre): 
            if DEM[z].startswith('GB-'): dem += ['C:GB', 'R:' + DEM[z]]
        if 'English' in pre: dem += ['C:GB', 'R:GB-ENG']
        if 'Scottish' in pre: dem += ['C:GB', 'R:GB-SCT']
        if 'Welsh' in pre: dem += ['C:GB', 'R:GB-WLS']
        tg = tags(lead[e:e + 230].split('. ')[0] if '. ' in lead[e:e + 230] else lead[e:e + 230], dem)
        # "Fort Worth, Texas" style titles also give the place
        if ', ' in title:
            q = title.split(', ')[-1]
            if q in GZ: tg = list(dict.fromkeys(list(GZ[q]) + tg))
        out.append([title, b, bolds, kinds, tg, lead[v.end():v.end() + 150]])
    need = {r[0] for r in out} | {r[0] for r in bat}; pop = {}
    for l in open(WIKI + '/pop.tsv', encoding='utf8', errors='replace'):
        c = l.rstrip('\n').split('\t')
        if c[0] in need and len(c) >= 4: pop[c[0]] = int(c[3])
    F = lambda t, b: round(1.25 * math.log2(1 + pop.get(t, 0)) + math.log2(b / 1000 + .5), 3)
    R = [(r[0], F(r[0], r[1]), r[2], r[3], r[4], r[5]) for r in out]; R.sort(key=lambda r: -r[1])
    B = [(r[0], F(r[0], r[1]), r[2], r[3]) for r in bat]; B.sort(key=lambda r: -r[1])
    pickle.dump((R, B), open(SRC + '/things.pkl', 'wb'), protocol=4)
    with open(SRC + '/thing_fame.tsv', 'w') as f:
        for r in R:
            if 'university' in r[3] or 'company' in r[3] or 'bank' in r[3]: f.write(f'{r[0]}\t{r[1]}\n')
    print(n, len(R), len(B)); ck = collections.Counter(k for r in R for k in r[3]); print(ck.most_common(110))
    cc = collections.Counter(x for r in R for x in r[4]); print(cc.most_common(60))
    byk = collections.defaultdict(list)
    for r in R: 
        if len(byk[r[3][0]]) < 9: byk[r[3][0]].append((re.sub(r' \(.*', '', r[0]), [x[2:] for x in r[4]][:3]))
    for k in byk: print(k, byk[k])
