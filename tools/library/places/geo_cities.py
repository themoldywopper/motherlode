"""City questions from GeoNames (CC BY 4.0) via geonamescache; fame signal from Wikipedia mention counts when available."""
import json, os, math, csv, collections, sys, re
import geonamescache
from common import *
D = os.path.dirname(geonamescache.__file__) + '/data'
cs = countries()
POP = {}
if os.path.exists(WIKI + '/pop.tsv'):
    for l in open(WIKI + '/pop.tsv', encoding='utf8', errors='replace'):
        t = l.rstrip('\n').split('\t')
        if len(t) >= 4:
            try: POP[t[0]] = (int(t[3]), int(t[1]))
            except ValueError: pass
print('pop table', len(POP))
fc = {}
for l in open(SRC + '/atc.tsv', encoding='utf8'):
    t = l.split('\t'); fc[t[0]] = t[4]
sub = {r['geonameid']: r['subcountry'] for r in csv.DictReader(open(SRC + '/worldcities.csv', encoding='utf8'))}
raw = json.load(open(D + '/cities1000.json'))
cities = []; a1 = collections.defaultdict(collections.Counter)
for v in raw.values():
    gid = str(v['geonameid'])
    if gid in sub: a1[(v['countrycode'], v['admin1code'])][sub[gid]] += 1
    f = fc.get(gid, 'PPL')
    if f in ('PPLX', 'PPLH', 'PPLQ', 'PPLW', 'PPLCH'): continue
    cities.append(v)
a1 = {k: v.most_common(1)[0][0] for k, v in a1.items()}
del raw
# English display names for places GeoNames stores under the local name
EN = {'Köln':'Cologne','Gent':'Ghent','Brugge':'Bruges','Sevilla':'Seville','Zürich':'Zurich','Zaragoza':'Zaragoza','Göteborg':'Gothenburg','Hannover':'Hanover','Braunschweig':'Brunswick','Bengaluru':'Bangalore','Luzern':'Lucerne','Den Haag':'The Hague','Lyon':'Lyon','Marseille':'Marseille','Firenze':'Florence','Napoli':'Naples','Torino':'Turin','Milano':'Milan','Venezia':'Venice','Padova':'Padua','Mantova':'Mantua','Siracusa':'Syracuse','Livorno':'Livorno','Genève':'Geneva','Basel':'Basel','Bern':'Bern','Leuven':'Leuven','Ypres':'Ypres','Ieper':'Ypres','Kraków':'Krakow','Warszawa':'Warsaw','Praha':'Prague','Plzeň':'Pilsen','Pilsen':'Pilsen','Wien':'Vienna','København':'Copenhagen','Lisboa':'Lisbon','Porto':'Porto','Athína':'Athens','Thessaloníki':'Thessaloniki','Corfu':'Corfu','Moskva':'Moscow','Saint Petersburg':'Saint Petersburg','Córdoba':'Córdoba','A Coruña':'A Coruña','Donostia / San Sebastián':'San Sebastián','San Sebastián':'San Sebastián','Vitoria-Gasteiz':'Vitoria-Gasteiz','Pamplona':'Pamplona','Iruña':'Pamplona','Alicante':'Alicante','Palma':'Palma','New York City':'New York City','Yangon':'Yangon','Ho Chi Minh City':'Ho Chi Minh City','Hanoi':'Hanoi','Da Nang':'Da Nang',"Xi’an":"Xi'an",'Ürümqi':'Ürümqi','Nürnberg':'Nuremberg','Münster':'Münster','Osnabrück':'Osnabrück','Trier':'Trier','Aachen':'Aachen','Regensburg':'Regensburg','Bruxelles':'Brussels','Antwerpen':'Antwerp','Liège':'Liège','Namur':'Namur','Turku':'Turku','Tampere':'Tampere','Reykjavík':'Reykjavik','Trondheim':'Trondheim','Tromsø':'Tromsø','Bratislava':'Bratislava','Kosice':'Košice','Beograd':'Belgrade','Bucureşti':'Bucharest','Sofia':'Sofia','Varna':'Varna'}
MAN = {  # hand-checked aliases for the most famous cities (geonameid-free: name, country)
 ('New York City','US'):['New York','NYC','NY','Big Apple'],('Los Angeles','US'):['LA','City of Angels'],('San Francisco','US'):['SF','San Fran','Frisco'],('Washington','US'):['Washington DC','DC','Washington D.C.'],('Washington, D.C.','US'):['Washington','DC'],('Las Vegas','US'):['Vegas','Sin City'],('New Orleans','US'):['NOLA','The Big Easy'],('Philadelphia','US'):['Philly'],('Chicago','US'):['The Windy City','Chi-town'],('Saint Louis','US'):['St Louis'],('St. Louis','US'):['Saint Louis'],('Salt Lake City','US'):['SLC'],('Saint Paul','US'):['St Paul'],('Saint Petersburg','US'):['St Petersburg','St Pete'],('Indianapolis','US'):['Indy'],('Oklahoma City','US'):['OKC'],('Kansas City','US'):['KC'],
 ('Mumbai','IN'):['Bombay'],('Kolkata','IN'):['Calcutta'],('Chennai','IN'):['Madras'],('Bangalore','IN'):['Bengaluru','Blr'],('Hyderabad','IN'):['Hyd'],('Delhi','IN'):['Dilli'],('Pune','IN'):['Poona'],('Varanasi','IN'):['Banaras','Benares','Kashi'],('Prayagraj','IN'):['Allahabad'],('Thiruvananthapuram','IN'):['Trivandrum'],('Kochi','IN'):['Cochin','Ernakulam'],('Mysore','IN'):['Mysuru'],('Mangalore','IN'):['Mangaluru'],('Kozhikode','IN'):['Calicut'],('Vadodara','IN'):['Baroda'],('Visakhapatnam','IN'):['Vizag','Vishakhapatnam'],('Gurgaon','IN'):['Gurugram'],('Tiruchirappalli','IN'):['Trichy','Tiruchi'],('Thrissur','IN'):['Trichur'],('Kanpur','IN'):['Cawnpore'],('Shimla','IN'):['Simla'],('Puducherry','IN'):['Pondicherry','Pondy'],('Vijayawada','IN'):['Bezawada'],('Thoothukudi','IN'):['Tuticorin'],('Alappuzha','IN'):['Alleppey'],('Kollam','IN'):['Quilon'],('Belgaum','IN'):['Belagavi'],('Hubli','IN'):['Hubballi'],('Shimoga','IN'):['Shivamogga'],('Udhagamandalam','IN'):['Ooty'],('Ooty','IN'):['Udhagamandalam','Ootacamund'],('Guwahati','IN'):['Gauhati'],('Coimbatore','IN'):['Kovai'],('Bhubaneswar','IN'):['Bhubaneshwar'],('Panaji','IN'):['Panjim'],('Palakkad','IN'):['Palghat'],('Kannur','IN'):['Cannanore'],('Aurangabad','IN'):['Sambhajinagar'],
 ('Beijing','CN'):['Peking'],('Guangzhou','CN'):['Canton'],('Nanjing','CN'):['Nanking'],('Tianjin','CN'):['Tientsin'],('Chongqing','CN'):['Chungking'],('Qingdao','CN'):['Tsingtao'],('Xiamen','CN'):['Amoy'],
 ('Ho Chi Minh City','VN'):['Saigon','HCMC'],('Yangon','MM'):['Rangoon'],('Dhaka','BD'):['Dacca'],('Chattogram','BD'):['Chittagong'],('Kathmandu','NP'):['Katmandu'],('Jakarta','ID'):['Batavia'],('Bandung','ID'):[],('Surabaya','ID'):[],
 ('Istanbul','TR'):['Constantinople','Byzantium'],('Izmir','TR'):['Smyrna'],('İzmir','TR'):['Smyrna'],('Ankara','TR'):['Angora'],('Kyiv','UA'):['Kiev'],('Lviv','UA'):['Lvov','Lwow'],('Odesa','UA'):['Odessa'],('Kharkiv','UA'):['Kharkov'],('Dnipro','UA'):['Dnipropetrovsk'],('Saint Petersburg','RU'):['St Petersburg','Leningrad','Petrograd'],('Volgograd','RU'):['Stalingrad'],('Kaliningrad','RU'):['Königsberg'],('Nizhny Novgorod','RU'):['Gorky'],('Yekaterinburg','RU'):['Ekaterinburg','Sverdlovsk'],('Gdańsk','PL'):['Danzig'],('Wrocław','PL'):['Breslau'],('Krakow','PL'):['Cracow','Kraków'],('Kraków','PL'):['Cracow'],
 ('Cologne','DE'):['Köln','Koeln'],('Munich','DE'):['München','Muenchen'],('Nuremberg','DE'):['Nürnberg'],('Hanover','DE'):['Hannover'],('Frankfurt am Main','DE'):['Frankfurt'],('Brunswick','DE'):['Braunschweig'],('Düsseldorf','DE'):['Dusseldorf','Duesseldorf'],('Rome','IT'):['Roma','Eternal City'],('Milan','IT'):['Milano'],('Naples','IT'):['Napoli'],('Turin','IT'):['Torino'],('Florence','IT'):['Firenze'],('Venice','IT'):['Venezia'],('Genoa','IT'):['Genova'],('Padua','IT'):['Padova'],('Syracuse','IT'):['Siracusa'],('Livorno','IT'):['Leghorn'],
 ('Seville','ES'):['Sevilla'],('Córdoba','ES'):['Cordova'],('San Sebastián','ES'):['Donostia'],('A Coruña','ES'):['La Coruña','Corunna'],('Palma','ES'):['Palma de Mallorca'],('Paris','FR'):['City of Light'],('Marseille','FR'):['Marseilles'],('Lyon','FR'):['Lyons'],('Brussels','BE'):['Bruxelles','Brussel'],('Antwerp','BE'):['Antwerpen','Anvers'],('Ghent','BE'):['Gent'],('Bruges','BE'):['Brugge'],('The Hague','NL'):['Den Haag'],('Vienna','AT'):['Wien'],('Prague','CZ'):['Praha'],('Pilsen','CZ'):['Plzeň'],('Brno','CZ'):['Brünn'],('Copenhagen','DK'):['København','Kobenhavn'],('Gothenburg','SE'):['Göteborg'],('Oslo','NO'):['Christiania','Kristiania'],('Helsinki','FI'):['Helsingfors'],('Warsaw','PL'):['Warszawa'],('Bucharest','RO'):['București'],('Belgrade','RS'):['Beograd'],('Zurich','CH'):['Zürich','Zuerich'],('Geneva','CH'):['Genève','Genf'],('Lucerne','CH'):['Luzern'],('Basel','CH'):['Basle'],('Bern','CH'):['Berne'],('Lisbon','PT'):['Lisboa'],('Porto','PT'):['Oporto'],('Athens','GR'):['Athina'],('Thessaloniki','GR'):['Salonica','Salonika'],
 ('Tokyo','JP'):['Edo'],('Mexico City','MX'):['Ciudad de México','CDMX'],('Rio de Janeiro','BR'):['Rio'],('São Paulo','BR'):['Sampa'],('Buenos Aires','AR'):['BA'],('Bogotá','CO'):['Santafé de Bogotá'],('Toronto','CA'):['The Six'],('Quebec','CA'):['Quebec City','Québec'],('Québec','CA'):['Quebec City'],('Vancouver','CA'):['Van'],('Melbourne','AU'):['Melb'],('Brisbane','AU'):['Brissie'],('Alice Springs','AU'):['The Alice'],('Johannesburg','ZA'):["Jo'burg",'Jozi','Joburg'],('Pretoria','ZA'):['Tshwane'],('Port Elizabeth','ZA'):['Gqeberha'],('Gqeberha','ZA'):['Port Elizabeth'],('Durban','ZA'):['eThekwini'],('Maputo','MZ'):['Lourenço Marques'],('Harare','ZW'):['Salisbury'],('Kinshasa','CD'):['Leopoldville'],('Mecca','SA'):['Makkah'],('Medina','SA'):['Madinah'],('Jeddah','SA'):['Jiddah'],('Kuwait City','KW'):['Kuwait'],('Baku','AZ'):[],('Astana','KZ'):['Nur-Sultan'],('Almaty','KZ'):['Alma-Ata'],('Tbilisi','GE'):['Tiflis'],('Yerevan','AM'):['Erevan'],('Kabul','AF'):[],('Newcastle upon Tyne','GB'):['Newcastle'],('Kingston upon Hull','GB'):['Hull'],('Hull','GB'):['Kingston upon Hull'],('London','GB'):['Londinium'],('Birmingham','GB'):['Brum'],('Londonderry','GB'):['Derry'],('Derry','GB'):['Londonderry'],('Stoke-on-Trent','GB'):['Stoke'],('Dublin','IE'):['Baile Átha Cliath'],('Dún Laoghaire','IE'):['Dun Laoghaire'],('Tel Aviv','IL'):['Tel Aviv-Yafo'],('Karachi','PK'):[],('Faisalabad','PK'):['Lyallpur'],('Colombo','LK'):[],('Seoul','KR'):[],('Busan','KR'):['Pusan'],('Incheon','KR'):['Inchon'],('Daegu','KR'):['Taegu'],('Phnom Penh','KH'):[],('Siem Reap','KH'):['Siemreap'],('Bangkok','TH'):['Krung Thep'],('Kota Kinabalu','MY'):['KK','Jesselton'],('Kuala Lumpur','MY'):['KL'],('George Town','MY'):['Penang'],('Johor Bahru','MY'):['JB'],('Macau','MO'):['Macao']}
LANGS = ['en','fr','de','es','it','pt','nl','pl','tr','sv']
from rapidfuzz.fuzz import ratio
def good_alias(a, name):
    if ':' in a or ratio(norm(a).replace(' ', ''), norm(name).replace(' ', '')) < 58: return False
    if fold(a) in BIGN and BIGN[fold(a)] != fold(name): return False
    if not is_latin(a) or len(a) < 3 or len(a) > 30 or not a[0].isupper() or a.isupper(): return False
    if re.search(r"[=’'`,(]|\b(City|city|Gorod|Shi|shi|Municipality|Commune|Stad|Stadt|Cite|Ville|Ciudad|Cidade)\b", a) and not re.match(r"^(L'|D')", a): return False
    ws = re.findall(r'[^\W\d_]+', a.lower())
    if not ws: return False
    return max(min(zipf(w, L) for w in ws) for L in LANGS) >= 1.9
BIGN = {}
for v in cities:
    if v['population'] >= 60000: BIGN.setdefault(fold(v['name']), fold(v['name']))
JUNK = re.compile(r'Campus|Hospital|Healthcare|University|Airport|Colonia |Ejido|historical|District$|Township of|[0-9]|, ')
def tidy(v):
    n = v['name']
    if v['countrycode'] == 'JP': n = re.sub(r'-(shi|chō|cho|machi|mura|ku)$', '', n)
    v['name'] = n; return v
cities = [tidy(v) for v in cities if not JUNK.search(v['name']) or v['name'] == 'Washington, D.C.']
DROP = {('Ciudad Lineal','ES'),('Chamartín','ES'),('Casa de Campo','ES'),('Salamanca','ES')} - {('Salamanca','ES')}
MADRID = set('Ciudad Lineal|Chamartín|Casa de Campo|Tetuán de las Victorias|Puente de Vallecas|Carabanchel|Usera|Latina|Hortaleza|Fuencarral-El Pardo|San Blas-Canillejas|Arganzuela|Chamberí|Retiro|Moratalaz|Villaverde|Vicálvaro|Barajas de Madrid|Moncloa-Aravaca|Villa de Vallecas|City Center|Eixample|Gràcia|Sant Martí|Sants-Montjuïc|Sant Andreu|Nou Barris|Horta-Guinardó|Sarrià-Sant Gervasi|Ciutat Vella|Les Corts|Poblenou|Pinar de Chamartín|Delicias'.split('|'))
cities = [v for v in cities if not (v['countrycode'] == 'ES' and v['name'] in MADRID)]
biggest = {}
for v in cities:
    n = v['name']
    if v['population'] > biggest.get(n, (0,))[0]: biggest[n] = (v['population'], v['geonameid'])
US_ST = {r['code']: r['name'] for r in geonamescache.GeonamesCache().get_us_states().values()}
US_ST['DC'] = 'District of Columbia'
for v in cities:
    n = v['name'] = v['name'].replace('’', "'"); c = v['countrycode']; r = a1.get((c, v['admin1code']), '')
    d = EN.get(n, n)
    if c == 'US' and n == 'Washington' and v['population'] > 300000: d = 'Washington, D.C.'
    if n == 'Québec' and c == 'CA': d = 'Quebec City'
    v['d'] = d
    pop = max(v['population'], 300)
    m = b = 0
    if POP:
        cand = [f'{d}, {US_ST.get(v["admin1code"], r)}'] if c == 'US' else [f'{d}, {r}', f"{d}, {cs[c]['name'] if c in cs else ''}"]
        if c == 'GB': cand += [f'{d}, {x}' for x in ('England', 'Scotland', 'Wales')]
        if biggest.get(n, (0, 0))[1] == v['geonameid']: cand += [d, n]
        for t in cand:
            if t in POP and POP[t][0] > m: m, b = POP[t]
    if m > 300 and pop < 30000 and zipf(d) > 4.2: m = 40   # name is an ordinary word (Nice, Bath are bigger)
    v['s'] = math.log10(pop) + (1.05 * math.log10(1 + m) if POP else 0)
    if c == 'US' and n == 'New York City': v['s'] += 3
cities.sort(key=lambda v: -v['s'])
_al = {}
def entry(v):
    g = v['geonameid']
    if g not in _al:
        c = v['countrycode']; al = list(MAN.get((v['d'], c), []))
        if v['name'] != v['d']: al.append(v['name'])
        if v['population'] >= 20000 or v['s'] > 5.5:
            al += [a for a in v['alternatenames'] if a != v['d'] and good_alias(a, v['d'])][:7]
        if v['d'].startswith('Saint '): al.append('St ' + v['d'][6:])
        if v['d'].startswith('St. '): al.append('Saint ' + v['d'][4:])
        if v['d'].startswith('Mount '): al.append('Mt ' + v['d'][6:])
        if v['d'].startswith('Fort '): al.append('Ft ' + v['d'][5:])
        _al[g] = [v['d'], al]
    return _al[g]
def names(vs): return [entry(v) for v in vs]
by_c = collections.defaultdict(list)
for v in cities: by_c[v['countrycode']].append(v)

F = Family('city')
CITYSTATE = {'SG','MC','VA','HK','MO','GI'}
demo = lambda c: f"in {cname(cs, c)}"
for c, vs in sorted(by_c.items(), key=lambda kv: (-fame(kv[0]), -len(kv[1]))):
    if c in CITYSTATE or c not in SOV: continue
    use = [v for v in vs if v['population'] >= 5000 or v['s'] > 5.2]
    if len(use) < 60: use = vs
    F.add(f'city|country={c}', f"Name a city or town {demo(c)}", 'places', 'city.country', fame(c), names(use[:3500]),
          alt=[f"Name a town or city found {demo(c)}", f"Name somewhere people live {demo(c)}: any city or town"])
# --- regions
FULLREG = {'US':4,'GB':4,'IN':3,'CA':3,'AU':3,'DE':2,'IT':3,'ES':2,'FR':2,'BR':2,'MX':2,'JP':2,'CN':2,'IE':2,'NL':2,'PH':2,'PK':2,'ID':2,'ZA':3,'NG':2,'TR':1,'RU':1,'PL':1,'AR':2,'NZ':2,'CH':2,'AT':2,'BE':2,'BD':2,'LK':2,'NP':1,'MY':2,'TH':1,'VN':1,'KR':1,'EG':1,'SE':1,'NO':1,'DK':1,'FI':1,'PT':1,'GR':2,'UA':1,'CO':1,'PE':1,'CL':1,'VE':1,'IR':1,'SA':1,'KE':1,'GH':1}
RFIX = {'Rheinland-Pfalz':'Rhineland-Palatinate','State of Berlin':None,'Berlin':None,'Hamburg':None,'Bremen':None,'Baden-Wurttemberg':'Baden-Württemberg','Ile-de-France':'Île-de-France','Auvergne-Rhone-Alpes':'Auvergne-Rhône-Alpes',"Provence-Alpes-Cote d'Azur":"Provence-Alpes-Côte d'Azur",'New Aquitaine':'Nouvelle-Aquitaine','Bourgogne-Franche-Comte':'Bourgogne-Franche-Comté','The Marches':'Marche','Basilicate':'Basilicata','Castille-La Mancha':'Castilla-La Mancha','Castille and Leon':'Castile and León','District of Columbia':None,'Beijing':None,'Shanghai':None,'Chandigarh':None,'Delhi':None,'National Capital Region':'Metro Manila','Maranhao':'Maranhão','Para':'Pará','Paraiba':'Paraíba','Ceara':'Ceará','Piaui':'Piauí','Amapa':'Amapá','Sao Paulo':'São Paulo state','Rio de Janeiro':'Rio de Janeiro state','Espirito Santo':'Espírito Santo','Parana':'Paraná','Goias':'Goiás','Rondonia':'Rondônia','Mexico':'the State of Mexico','Mexico City':None,'Puebla':'the state of Puebla','Veracruz':'the state of Veracruz','Yucatan':'Yucatán','Queretaro':'Querétaro','Nuevo Leon':'Nuevo León','Michoacan':'Michoacán','San Luis Potosi':'San Luis Potosí','Andaman and Nicobar':'the Andaman and Nicobar Islands','Balearic Islands':'the Balearic Islands','Canary Islands':'the Canary Islands','Basque Country':'the Basque Country','Northern Territory':'the Northern Territory','Northwest Territories':'the Northwest Territories','Madrid':'the Madrid region','Valencia':'the Valencia region','Murcia':'the Murcia region','Federal District':None,'Washington':'Washington state','New York':'New York state','Georgia':'the US state of Georgia','Victoria':'the state of Victoria','Punjab':'Punjab'}
rows = []
for (c, code), rn in a1.items():
    if c not in FULLREG: continue
    if c == 'US' and code not in US_ST: continue
    rr = RFIX.get(rn, rn)
    if c == 'US' and code == 'DC' or rr is None: continue
    if re.search(r'\d', rr): continue
    vs = [v for v in by_c[c] if v['admin1code'] == code]
    if len(vs) < 20: continue
    cn = cname(cs, c)
    if c == 'US': p, q = f"Name a city or town in {rr}", 4 if rn in ('California','Texas','Florida','New York','Illinois','Massachusetts','Hawaii','Washington','Pennsylvania','New Jersey','Ohio','Michigan','Georgia','Arizona','Nevada','Colorado','Tennessee','Virginia','North Carolina') else 3
    elif c == 'GB': p, q = f"Name a city or town in {rr}", {'England':4,'Scotland':4,'Wales':3,'Northern Ireland':3}.get(rn, 2)
    else:
        p = f"Name a city or town in {rr}, {cn[4:] if cn.startswith('the ') else cn}"
        q = FULLREG[c]
        if rn in ('Tamil Nadu','Kerala','Maharashtra','Gujarat','Punjab','Karnataka','Rajasthan','West Bengal','Uttar Pradesh','Telangana','Andhra Pradesh','Goa','Queensland','New South Wales','Ontario','Quebec','British Columbia','Bavaria','Tuscany','Sicily','Lombardy','Andalusia','Catalonia'): q = max(q, 3)
        if len(p) > 80: p = f"Name a city or town in {rr}"
    big = sum(10 ** min(v['s'], 9) for v in vs[:30])
    rows.append((q, big, c, code, p, vs, rn))
rows.sort(key=lambda r: (-r[0], -r[1]))
for q, big, c, code, p, vs, rn in rows[:760]:
    F.add(f'city|region={c}-{code}', p, 'places', 'city.region', q, names(vs[:1500]))
# --- letters
CONT = {'EU':'Europe','AS':'Asia','AF':'Africa','NA':'North America','SA':'South America','OC':'Oceania'}
contof = {k: v['continentcode'] for k, v in cs.items()}
from unidecode import unidecode as ud
big15 = [v for v in cities if v['population'] >= 15000 or v['s'] > 6]
for v in cities: v['L'] = ud(re.sub(r"^(The|Al|Ash|As|El|An|Ar|At|Az) (?=[A-Z])", '', v['d']) if v['d'].startswith('The ') else v['d'])[:1].upper()
for L in LETTERS:
    F.add(f'city|letter={L}', f"Name a city anywhere in the world beginning with {L}", 'places', 'city.letter', 5 if L not in 'QXUYZIJE' else 4, names([v for v in big15 if v['L'] == L][:3000]),
          alt=[f"Name any city whose name starts with {L}", f"Name a world city starting with the letter {L}"])
for cc, cn in CONT.items():
    pool = [v for v in cities if contof.get(v['countrycode']) == cc and (v['population'] >= 15000 or v['s'] > 5.8)]
    F.add(f'city|continent={cc}', f"Name a city in {cn}", 'places', 'city.continent', 5 if cc in ('EU','AS','NA') else 4, names(pool[:4000]))
    for L in LETTERS:
        F.add(f'city|continent={cc}|letter={L}', f"Name a city in {cn} beginning with {L}", 'places', 'city.letter.continent', {'EU':4,'AS':4,'NA':4,'AF':3,'SA':3,'OC':2}[cc] - (L in 'QXUYZIJE'), names([v for v in pool if v['L'] == L][:2500]))
LC = ['US','IN','GB','FR','DE','IT','ES','CA','AU','CN','JP','BR','MX','RU','TR','PH','ID','PK','NG','ZA','PL','NL','AR','VN','TH','KR','EG','IR','UA','CO']
for c in LC:
    for L in LETTERS:
        vs = [v for v in by_c[c] if v['L'] == L and (v['population'] >= 5000 or v['s'] > 5)]
        q = 4 if c in ('US',) else 3 if c in ('IN','GB','CA','AU','FR','IT','DE') else 2
        if L in 'QXUYZ': q -= 1
        F.add(f'city|country={c}|letter={L}', f"Name a city or town {demo(c)} beginning with {L}", 'places', 'city.letter.country', q, names(vs[:2000]), minimum=25)
# --- size and position
NUM = [(10000000,'10 million'),(5000000,'5 million'),(3000000,'3 million'),(1000000,'a million'),(500000,'half a million'),(100000,'100,000')]
real = [v for v in cities if v['countrycode'] in cs]
for t, tn in NUM[:4]: F.add(f'city|pop>{t}', f"Name a city with more than {tn} people", 'places', 'city.size', 4, names([v for v in real if v['population'] > t]), complete=True)
for cc, cn in CONT.items():
    for t, tn in NUM[2:]:
        vs = [v for v in real if contof.get(v['countrycode']) == cc and v['population'] > t]
        if 20 <= len(vs) <= 2200: F.add(f'city|continent={cc}|pop>{t}', f"Name a city in {cn} with more than {tn} people", 'places', 'city.size', 4 if cc in ('EU','AS','NA') else 3, names(vs))
for c in ['US','IN','CN','BR','RU','JP','MX','ID','PK','NG','DE','GB','FR','IT','TR','IR','KR','ZA','EG','PH','VN','CA','ES','PL','UA','CO','AU']:
    for t, tn in NUM[3:]:
        vs = [v for v in by_c[c] if v['population'] > t]
        if 20 <= len(vs) <= 700: F.add(f'city|country={c}|pop>{t}', f"Name a city {demo(c)} with more than {tn} people", 'places', 'city.size', max(2, min(4, fame(c) - (c in 'RU BR MX CN JP ID PK NG'.split()))), names(vs))
F.add('city|hemisphere=S', 'Name a city in the southern hemisphere', 'places', 'city.position', 4, names([v for v in big15 if v['latitude'] < 0][:4000]), alt=['Name a city south of the equator'])
F.add('city|arctic', 'Name a town or city north of the Arctic Circle', 'places', 'city.position', 2, names([v for v in cities if v['latitude'] > 66.56]))
F.add('city|equator5', 'Name a city within 5 degrees of the equator', 'places', 'city.position', 3, names([v for v in big15 if abs(v['latitude']) < 5][:3000]))
F.add('city|lat>60', 'Name a city or town further north than 60° latitude', 'places', 'city.position', 3, names([v for v in cities if v['latitude'] > 60 and v['population'] > 3000][:3000]))
F.add('city|lat<-40', 'Name a town or city further south than 40° south', 'places', 'city.position', 2, names([v for v in cities if v['latitude'] < -40]))
for tz, tn, q in [('America/New_York','Eastern',4),('America/Chicago','Central',4),('America/Denver','Mountain',3),('America/Los_Angeles','Pacific',4)]:
    vs = [v for v in by_c['US'] if v['timezone'] == tz and v['population'] > 8000]
    F.add(f'city|us-tz={tn}', f"Name a US city in the {tn} time zone", 'places', 'city.position', q, names(vs[:2500]))
# --- capitals
caps = {}
for k, v in cs.items():
    if k not in SOV or not v['capital']: continue
    m = [x for x in by_c.get(k, []) if fold(x['d']) == fold(v['capital']) or fold(x['name']) == fold(v['capital'])]
    if m: caps[k] = m[0]
CAPFIX = {'US':'Washington, D.C.','BO':'Sucre','ZA':'Pretoria','LK':'Colombo','BJ':'Porto-Novo','TZ':'Dodoma','BI':'Gitega','CI':'Yamoussoukro','NL':'Amsterdam','MY':'Kuala Lumpur','IL':'Jerusalem','MM':'Naypyidaw','PS':'Ramallah','KZ':'Astana','ID':'Jakarta'}
capl = []
for k, v in cs.items():
    if k not in SOV: continue
    n = CAPFIX.get(k, v['capital'])
    if k in ('TW',): n = 'Taipei'
    if not n: continue
    m = [x for x in by_c.get(k, []) if fold(x['d']) == fold(n) or fold(x['name']) == fold(n)]
    e = list(entry(m[0])) if m else [n, []]
    s = (m[0]['s'] if m else 3) + fame(k) * .8
    extra = {'US':['Washington DC','DC','Washington'],'MX':['Mexico'],'GT':['Guatemala'],'PA':['Panama'],'KW':['Kuwait'],'AD':['Andorra'],'MM':['Nay Pyi Taw','Naypyitaw'],'NL':[],'VA':['Vatican'],'TM':['Ashkhabad'],'CO':['Bogota'],'MN':['Ulan Bator'],'LK':['Sri Jayawardenepura Kotte'],'LU':['Luxembourg City'],'SM':['San Marino City'],'DJ':[],'BR':[]}.get(k, [])
    capl.append((s, k, [e[0], extra + e[1]], (m[0]['latitude'] if m else cs[k].get('latitude', 1))))
extra_caps = [('ZA','Cape Town',['Kaapstad']),('ZA','Bloemfontein',[]),('BO','La Paz',[]),('CI','Abidjan',[])]
for k, n, al in extra_caps[:3]:
    m = [x for x in by_c[k] if x['d'] == n]
    capl.append(((m[0]['s'] if m else 4) - .5 + fame(k) * .5, k, [n, al], m[0]['latitude'] if m else -20))
capl.sort(key=lambda t: -t[0])
F.add('capital|world', 'Name a capital city', 'places', 'capital', 5, [e for s, k, e, la in capl], alt=['Name the capital of any country', "Name a country's capital"])
for cc, cn in CONT.items():
    F.add(f'capital|continent={cc}', f"Name a capital city in {cn}" + (' or the Caribbean' if cc == 'NA' else ''), 'places', 'capital', {'EU':5,'AS':4,'AF':3,'NA':3,'SA':3,'OC':2}[cc], [e for s, k, e, la in capl if contof[k] == cc], complete=True)
for L in LETTERS:
    F.add(f'capital|letter={L}', f"Name a capital city beginning with {L}", 'places', 'capital.letter', 4, [e for s, k, e, la in capl if ud(e[0]).replace('The ', '')[:1].upper() == L], complete=True)
F.add('capital|hemisphere=S', 'Name a capital city in the southern hemisphere', 'places', 'capital', 3, [e for s, k, e, la in capl if la < 0])
F.add('capital|not-biggest', "Name a capital that is not its country's largest city", 'places', 'capital', 3, [e for s, k, e, la in capl if by_c.get(k) and fold(max(by_c[k], key=lambda x: x['population'])['d']) != fold(e[0]) and k not in ('LU','LI','SM','VA','PS','MC','MT','AD')], complete=True)
adm = {'US':('US state capital',4),'IN':('capital of an Indian state or union territory',3),'BR':('capital of a Brazilian state',2),'DE':('capital of a German state',2),'CA':('capital of a Canadian province or territory',3),'MX':('capital of a Mexican state',2),'NG':('capital of a Nigerian state',1),'AR':('capital of an Argentine province',1),'JP':('capital of a Japanese prefecture',2),'CN':('capital of a Chinese province or region',2),'IT':('capital of an Italian region',2),'ES':('capital of a Spanish autonomous community',1),'PL':('capital of a Polish voivodeship',1),'TR':('capital of a Turkish province',1),'FR':('capital of a French region',2)}
for c, (lab, q) in adm.items():
    if c in ('ES','FR','AR','PL','TR','CN'): lab2 = lab
    vs = [v for v in by_c[c] if fc.get(str(v['geonameid'])) == 'PPLA' or (fc.get(str(v['geonameid'])) == 'PPLC' and c not in ('US','IN','NG','AU'))]
    if c == 'IN': vs += [v for v in by_c[c] if v['d'] in ('Shimla','Chandigarh','Gandhinagar','Dehradun','Raipur','Ranchi','Itanagar','Dispur','Port Blair','Kavaratti','Leh','Srinagar','Jammu','New Delhi','Amaravati','Panaji') and v not in vs]
    vs = sorted({v['geonameid']: v for v in vs}.values(), key=lambda v: -v['s'])
    F.add(f'capital|sub={c}', f"Name {an(lab) if not lab.startswith('capital') else 'the ' + lab}", 'places', 'capital.region', q, names(vs), complete=True)
F.write()
json.dump({f"{v['countrycode']}|{v['d']}": round(v['s'], 3) for v in cities if v['population'] > 15000}, open(SRC + '/city_score.json', 'w'))
