"""Universities (Hipo, MIT), airports (OurAirports, public domain), US counties (GeoNames/geonamescache), US Congress (CC0), brands (name-suggestion-index, BSD-3), S&P 500 (CC BY-SA)."""
import csv, json, collections, re, math, os, sys
from common import *
from unidecode import unidecode as ud
import geonamescache
g = geonamescache.GeonamesCache(); cs = countries()
ST = {r['code']: r['name'] for r in g.get_us_states().values()}
THINGS = {}
if os.path.exists(SRC + '/thing_fame.tsv'):
    for l in open(SRC + '/thing_fame.tsv', encoding='utf8'):
        t = l.rstrip('\n').split('\t'); THINGS.setdefault(fold(t[0]), float(t[1]))
tf = lambda n: THINGS.get(fold(n), 0)
city = json.load(open(SRC + '/city_score.json')) if os.path.exists(SRC + '/city_score.json') else {}
what = set(sys.argv[1:]) or {'uni', 'air', 'county', 'congress', 'brand', 'sp'}
if 'uni' in what:
    F = Family('university'); U = json.load(open(SRC + '/universities.json'))
    HOT = {n: 9 - i * .04 for i, n in enumerate('Harvard University|Stanford University|Massachusetts Institute of Technology|University of Oxford|University of Cambridge|Yale University|Princeton University|Columbia University|University of California, Berkeley|University of California, Los Angeles|University of Chicago|Cornell University|Brown University|Dartmouth College|Duke University|University of Pennsylvania|New York University|Johns Hopkins University|Northwestern University|California Institute of Technology|University of Michigan|University of Texas at Austin|University of Southern California|Georgetown University|University of Notre Dame|Carnegie Mellon University|University of Toronto|McGill University|University of British Columbia|Imperial College London|University College London|London School of Economics and Political Science|King\'s College London|University of Edinburgh|University of Manchester|University of Bristol|University of Glasgow|University of St. Andrews|Durham University|University of Melbourne|University of Sydney|Australian National University|Monash University|University of Queensland|University of Tokyo|Kyoto University|Tsinghua University|Peking University|National University of Singapore|University of Hong Kong|Seoul National University|University of Delhi|Jawaharlal Nehru University|Banaras Hindu University|University of Mumbai|Anna University|University of Madras|University of Calcutta|Trinity College Dublin|University College Dublin|ETH Zurich|Sorbonne Université|Heidelberg University|Humboldt University Berlin|University of Bologna|University of Cape Town|Cairo University|University of Florida|University of Washington|Ohio State University|Pennsylvania State University|Boston University|University of Virginia|Rice University|Vanderbilt University|Emory University|University of Leeds|University of Liverpool|University of Birmingham|University of Nottingham|University of Sheffield|University of Warwick|University of York|University of Exeter|Cardiff University|Queen\'s University Belfast|University of Bath|University of Southampton|Newcastle University|Loughborough University|University of Sussex|University of Kent|University of Leicester'.split('|'))}
    AB = {'Massachusetts Institute of Technology':['MIT'],'University of California, Los Angeles':['UCLA'],'University of California, Berkeley':['UC Berkeley','Berkeley','Cal'],'California Institute of Technology':['Caltech'],'New York University':['NYU'],'University College London':['UCL'],'London School of Economics and Political Science':['LSE','London School of Economics'],'University of Southern California':['USC'],'University of Pennsylvania':['UPenn','Penn'],'University of Texas at Austin':['UT Austin'],'University of British Columbia':['UBC'],'Jawaharlal Nehru University':['JNU'],'Banaras Hindu University':['BHU'],'National University of Singapore':['NUS'],'University of Hong Kong':['HKU'],'University of Toronto':['U of T'],'Australian National University':['ANU'],'Imperial College London':['Imperial'],'Johns Hopkins University':['John Hopkins'],'Louisiana State University':['LSU'],'Texas Christian University':['TCU'],'Southern Methodist University':['SMU'],'Brigham Young University':['BYU'],'University of Michigan':['U-M','Michigan'],'Ohio State University':['OSU'],'University of North Carolina at Chapel Hill':['UNC'],'Virginia Polytechnic Institute and State University (Virginia Tech)':['Virginia Tech'],'Georgia Institute of Technology':['Georgia Tech']}
    def u(n):
        n = re.sub(r'\s+', ' ', n).strip(); al = list(AB.get(n, []))
        m = re.match(r"^(.*?)\s*\(([^)]+)\)$", n)
        base = n
        if m: al += [m.group(2)]; base = m.group(1)
        k = re.match(r'^(?:The )?University of (?:the )?([\w .\'-]+)$', base)
        if k: al.append(k.group(1) + ' University'); al.append(k.group(1))
        k = re.match(r'^([\w .\'-]+) (?:University|College)$', base)
        if k: al.append(k.group(1))
        k = re.match(r'^Indian Institute of (Technology|Management|Science|Information Technology),? ?(.*)$', base)
        if k: al.append({'Technology':'IIT','Management':'IIM','Science':'IISc','Information Technology':'IIIT'}[k.group(1)] + (' ' + k.group(2) if k.group(2) else ''))
        k = re.match(r'^National Institute of Technology,? ?(.*)$', base)
        if k: al.append('NIT ' + k.group(1))
        return [base, al]
    def score(x):
        n = re.sub(r'\s*\(.*\)$', '', x['name']); s = HOT.get(x['name'], 0) or tf(n) * .5
        w = [zipf(t) for t in re.findall(r"[A-Za-z']+", n.lower()) if t not in ('university','of','the','college','and','institute','school','for','state','technology')]
        s += (min(w) * .3 if w else 0) + (.6 if re.search(r'^University of|University$', n) else 0) - (.8 if re.search(r'Community|Business|Bible|Seminary|Theological|Academy|Nursing|Medical|Chiropractic', n) else 0) - .02 * len(n)
        return -s
    U = sorted({x['name']: x for x in U}.values(), key=score)
    byc = collections.defaultdict(list)
    for x in U: byc[x['alpha_two_code']].append(x)
    F.add('uni|world', 'Name a university', 'places', 'university.any', 5, [u(x['name']) for x in U if 'niversit' in x['name']][:5000], maxn=5000)
    for c, xs in byc.items():
        if c in cs: F.add(f'uni|country={c}', f'Name a university or college in {cname(cs, c)}', 'places', 'university.country', 4 if c in ('US','GB','IN') else 3 if c in ('CA','AU','IE','FR','DE') else 2 if fame(c) >= 3 else 1, [u(x['name']) for x in xs])
    for L in LETTERS:
        F.add(f'uni|us|letter={L}', f'Name a US university or college beginning with {L}', 'places', 'university.letter', 3, [u(x['name']) for x in byc['US'] if ud(x['name'])[:1] == L])
        F.add(f'uni|world|contains-of={L}', f'Name a "University of ..." place beginning with {L}', 'places', 'university.of', 3, [[re.sub(r'^(The )?University of (the )?', '', x['name']), [x['name']]] for x in U if re.match(rf'^(The )?University of (the )?{L}', x['name'])])
    F.write()
if 'air' in what:
    F = Family('airport'); A = [r for r in csv.DictReader(open(SRC + '/airports.csv', encoding='utf8'))]
    big = {k: 12 - i * .05 for i, k in enumerate('LHR JFK LAX DXB CDG ORD ATL HND NRT SIN HKG FRA AMS IST DEL BOM MAD BCN LGW MAN DUB SFO MIA EWR LGA DFW DEN SEA LAS MCO BOS IAD DCA PHX IAH YYZ YVR YUL SYD MEL BNE PER AKL BKK KUL CGK MNL ICN PEK PVG CAN TPE DOH AUH JED RUH CAI JNB CPT NBO LOS ADD CMN GRU GIG EZE BOG LIM SCL MEX CUN FCO MXP VCE NAP ATH LIS OPO ZRH GVA VIE BRU CPH ARN OSL HEL KEF WAW PRG BUD OTP SVO DME LED MUC BER TXL DUS HAM STN LTN LCY EDI GLA BHX BRS NCL LPL BFS BLR MAA HYD CCU COK GOI TRV AMD PNQ KTM CMB DAC KHI LHE ISB HNL ANC TLV BAH KWI MCT SGN HAN DPS PNH REP'.split())}
    def aname(r):
        n = re.sub(r'\s+', ' ', r['name']).strip(); al = []
        if r['iata_code']: al.append(r['iata_code'])
        s = re.sub(r'\b(International|Intl\.?|Regional|Municipal|Metropolitan|National|Domestic|County)\b', '', n); s = re.sub(r'\s+', ' ', s).strip()
        if s != n: al.append(s)
        b = re.sub(r'\s*Airport$', '', s).strip()
        if b and b != n: al.append(b)
        for p in re.split(r'\s*[/–-]\s*', b):
            if len(p) > 3: al.append(p)
        if r['municipality'] and len(r['municipality']) < 30: al.append(r['municipality'] + ' Airport')
        return [n, al]
    def asc(r): return -(big.get(r['iata_code'], 0) + {'large_airport': 5, 'medium_airport': 2.2}.get(r['type'], 0) + (1.5 if r['scheduled_service'] == 'yes' else 0) + city.get(f"{r['iso_country']}|{r['municipality']}", 3) * .55)
    A = sorted([r for r in A if r['type'] in ('large_airport', 'medium_airport', 'small_airport') and r['iata_code']], key=asc)
    pub = [r for r in A if r['scheduled_service'] == 'yes']
    F.add('airport|world', 'Name an airport', 'places', 'airport.any', 5, [aname(r) for r in pub[:3500]])
    F.add('airport|large', 'Name a major international airport', 'places', 'airport.any', 4, [aname(r) for r in pub if r['type'] == 'large_airport' and 'nternational' in r['name']])
    bc = collections.defaultdict(list); br = collections.defaultdict(list)
    for r in pub: bc[r['iso_country']].append(r)
    for r in A: br[r['iso_region']].append(r)
    for c, xs in bc.items():
        if c in cs: F.add(f'airport|country={c}', f'Name an airport in {cname(cs, c)}', 'places', 'airport.country', 5 if c in ('US','GB') else 3 if fame(c) >= 4 else 2 if fame(c) >= 3 else 1, [aname(r) for r in xs])
    CN = {'EU':'Europe','AS':'Asia','AF':'Africa','NA':'North America','SA':'South America','OC':'Oceania'}
    for k, n in CN.items(): F.add(f'airport|continent={k}', f'Name an airport in {n}', 'places', 'airport.continent', 4 if k in ('EU','AS','NA') else 2, [aname(r) for r in pub if r['continent'] == k])
    for s, n in ST.items(): F.add(f'airport|state={s}', f'Name an airport in {n if s != "WA" else "Washington state"}', 'places', 'airport.state', 2 if s in ('CA','TX','FL','NY','AK','HI') else 1, [aname(r) for r in br['US-' + s]])
    code = lambda r: [r['iata_code'], [aname(r)[0]]]
    F.add('airport|codes', 'Name a three-letter airport code, like LHR', 'places', 'airport.code', 4, [code(r) for r in pub])
    for L in LETTERS: F.add(f'airport|code={L}', f'Name a three-letter airport code beginning with {L}', 'places', 'airport.code.letter', 3, [code(r) for r in pub if r['iata_code'][0] == L])
    per = [r for r in pub if re.search(r"\b(John|George|Charles|Indira|Louis|Simón|Benito|Leonardo|Ronald|Pierre|Lester|Václav|Nelson|Jomo|Ben|King|Queen|Prince|Ataturk|Atatürk|Kennedy|Gandhi|Bose|Shivaji|Jinnah|Allama|Rajiv|Lal|Franz|Frédéric|Chopin|Marco|Galileo|Cristoforo|Antoine|Adolfo|Jorge|José|Juan|Francisco|General|Norman|Bob|Will|Louis|Bill|Gerald|O\.?R|Tambo|O'Hare|Logan|Hopkins|McCarran|Reid|Mitchell|Lech|Nikola|Mother|Saint-Exup|Ferenc|Liszt|Henri|Konrad|Willy|Helmut|Franjo|Tudjman|Mohammed|Hassan|Houari|Blaise|Léopold|Murtala|Nnamdi|Kotoka|Moi|Julius|Kenneth|Robert|Ninoy|Aquino|Sultan|Imam|Mehrabad|Khomeini|Hussein|Taoyuan|Chiang|Sunan|Ngurah|Rai|Soekarno|Hatta|Veer|Savarkar|Devi|Birsa|Kempegowda|Chhatrapati|Netaji|Babasaheb|Sardar|Vallabhbhai|Biju|Patnaik|Jay Prakash|Raja|Maharana|Alejandro|Arturo|Miguel|Licenciado|Rafael|Silvio|Augusto|Gregorio|Ernesto|Che|Martí|Marti|Norman|Kingsford|Tenzing|Hillary|Freddie|Yellowhead)\b", r['name'])]
    F.add('airport|person', 'Name an airport named after a person', 'places', 'airport.any', 4, [aname(r) for r in per])
    F.write()
if 'county' in what:
    F = Family('uscounty'); C = g.get_us_counties(); by = collections.defaultdict(list); allc = collections.Counter()
    HOTC = 'Los Angeles,Cook,Harris,Maricopa,San Diego,Orange,Miami-Dade,Kings,Dallas,Riverside,Queens,Clark,King,San Bernardino,Tarrant,Bexar,Santa Clara,Broward,Wayne,Alameda,New York,Middlesex,Philadelphia,Suffolk,Nassau,Bronx,Palm Beach,Sacramento,Hillsborough,Oakland,Franklin,Hennepin,Allegheny,Fairfax,Montgomery,Travis,Fulton,Salt Lake,Mecklenburg,Wake,Pima,Westchester,Milwaukee,Marin,Napa,Sonoma,Humboldt,Monterey,Santa Barbara,Ventura,Essex,Bergen,Hudson,Denver,Boulder,Jefferson,Washington,Jackson,Lincoln,Madison,Monroe,Lee,Fargo,Cass'.split(',')
    hr = {n: i for i, n in enumerate(HOTC)}
    short = lambda n: re.sub(r' (County|Parish|Borough|Census Area|Municipality|City and Borough|city)$', '', n)
    k = lambda x: (hr.get(short(x['name']), 200), -zipf(short(x['name'])), len(x['name']))
    for x in C: by[x['state']].append(x); allc[short(x['name'])] += 1
    e = lambda x: [x['name'], [short(x['name'])]]
    F.add('county|us', 'Name a county in the United States', 'places', 'uscounty', 4, [[n + ' County', [n]] for n in sorted(allc, key=lambda n: (hr.get(n, 200), -allc[n], -zipf(n)))])
    for s, xs in by.items():
        if s in ST: F.add(f'county|state={s}', f"Name a {'parish' if s == 'LA' else 'county'} in {ST[s] if s != 'WA' else 'Washington state'}" if s != 'AK' else 'Name a borough or census area in Alaska', 'places', 'uscounty.state', 3 if s in ('CA','NY','TX','FL','NJ') else 2, [e(x) for x in sorted(xs, key=k)], complete=True)
    for L in LETTERS: F.add(f'county|letter={L}', f'Name a US county beginning with {L}', 'places', 'uscounty.letter', 2, [[n + ' County', [n]] for n in sorted([n for n in allc if n[:1] == L], key=lambda n: (hr.get(n, 200), -allc[n], -zipf(n)))])
    F.write()
if 'congress' in what:
    F = Family('congress'); L = json.load(open(MISC + '/legis_hist.json')) + json.load(open(MISC + '/legis_cur.json'))
    fam = {}
    if os.path.exists(SRC + '/person_fame.tsv'):
        for l in open(SRC + '/person_fame.tsv', encoding='utf8'):
            t = l.split('\t'); fam.setdefault(fold(t[0]), float(t[1]))
    R = []
    for x in L:
        n = x['name']; w = re.sub(r' \([^)]*\)$', '', x['id'].get('wikipedia') or '')
        full = n.get('official_full') or ((n.get('nickname') or n['first']) + ' ' + n['last'])
        d = w or full
        al = [a for a in (full, n['first'] + ' ' + n['last'], (n.get('nickname') or n['first']) + ' ' + n['last']) if fold(a) != fold(d)]
        end = max(int(t['end'][:4]) for t in x['terms']); yrs = sum(1 for t in x['terms'])
        s = fam.get(fold(d), 0) * 1.3 + (end - 1790) / 60 + min(yrs, 12) * .12 + (1 if any(t['type'] == 'sen' for t in x['terms']) else 0)
        R.append((s, [d, al], x))
    R.sort(key=lambda r: -r[0])
    F.add('congress|senate', 'Name someone who has served as a US senator', 'people', 'congress.any', 4, surname_aliases([[e[0], list(e[1])] for s, e, x in R if any(t['type'] == 'sen' for t in x['terms'])]))
    F.add('congress|house', 'Name someone who has served in the US House of Representatives', 'people', 'congress.any', 3, surname_aliases([[e[0], list(e[1])] for s, e, x in R if any(t['type'] == 'rep' for t in x['terms'])][:5000]), maxn=5000)
    F.add('congress|women', 'Name a woman who has served in the US Congress', 'people', 'congress.any', 3, surname_aliases([[e[0], list(e[1])] for s, e, x in R if x['bio'].get('gender') == 'F']))
    for s0, sn in ST.items():
        sn2 = sn if s0 != 'WA' else 'Washington state'
        sen = [e for s, e, x in R if any(t['type'] == 'sen' and t['state'] == s0 for t in x['terms'])]; rep = [e for s, e, x in R if any(t['type'] == 'rep' and t['state'] == s0 for t in x['terms'])]
        F.add(f'congress|senate|state={s0}', f'Name a US senator, past or present, from {sn2}', 'people', 'congress.state', 2, surname_aliases([[a, list(b)] for a, b in sen]))
        F.add(f'congress|house|state={s0}', f'Name a US representative, past or present, from {sn2}', 'people', 'congress.state.house', 1, surname_aliases([[a, list(b)] for a, b in rep]))
    F.write()
if 'brand' in what:
    F = Family('company'); D = json.load(open(SRC + '/x/nsi/package/dist/json/nsi.min.json'))['nsi']
    K = {'shop/supermarket':('a supermarket or grocery chain','a supermarket chain',5),'shop/clothes':('a clothes shop or fashion chain','a clothes shop chain',5),'amenity/fast_food':('a fast food chain','a fast food chain',5),'amenity/restaurant':('a restaurant chain','a restaurant chain',5),'amenity/cafe':('a café or coffee shop chain','a café or coffee chain',5),'amenity/bank':('a bank','a bank',5),'amenity/fuel':('a petrol (gas) station brand','a petrol (gas) station brand',4),'tourism/hotel':('a hotel chain','a hotel chain',5),'shop/convenience':('a convenience store chain','a convenience store chain',3),'amenity/pharmacy':('a pharmacy chain','a pharmacy chain',3),'shop/shoes':('a shoe shop chain','a shoe shop chain',4),'shop/furniture':('a furniture shop chain','a furniture shop chain',4),'shop/electronics':('an electronics shop chain','an electronics shop chain',4),'office/insurance':('an insurance company','an insurance company',4),'shop/bakery':('a bakery chain','a bakery chain',3),'shop/jewelry':('a jewellery shop chain','a jewellery shop chain',3),'shop/books':('a bookshop chain','a bookshop chain',3),'shop/doityourself':('a DIY or hardware store chain','a DIY or hardware store chain',4),'shop/department_store':('a department store','a department store',4),'leisure/fitness_centre':('a gym or fitness chain','a gym or fitness chain',4),'shop/optician':('an optician chain','an optician chain',3),'shop/mobile_phone':('a mobile phone shop or network brand','a mobile phone shop brand',3),'shop/car':('a car brand sold by dealers','a car dealer brand',5),'shop/cosmetics':('a cosmetics or beauty shop chain','a cosmetics shop chain',3),'shop/sports':('a sports shop chain','a sports shop chain',4),'shop/toys':('a toy shop chain','a toy shop chain',3),'amenity/ice_cream':('an ice cream chain','an ice cream chain',4),'shop/confectionery':('a sweet or chocolate shop chain','a sweet or chocolate shop chain',4),'amenity/car_rental':('a car rental company','a car rental company',4),'office/estate_agent':('an estate agent','an estate agent',2),'shop/variety_store':('a discount or variety store chain','a discount or variety store chain',4),'shop/car_repair':('a car repair or tyre fitting chain','a car repair or tyre chain',2),'amenity/cinema':('a cinema chain','a cinema chain',3),'shop/hairdresser':('a hairdressing chain','a hairdressing chain',2),'shop/pet':('a pet shop chain','a pet shop chain',3),'shop/beauty':('a beauty salon chain','a beauty salon chain',2),'shop/chemist':('a drugstore or chemist chain','a drugstore or chemist chain',3),'shop/telecommunication':('a telecoms company','a telecoms company',3),'shop/perfumery':('a perfume shop chain','a perfume shop chain',2),'shop/stationery':('a stationery shop chain','a stationery shop chain',2),'shop/computer':('a computer shop chain','a computer shop chain',2),'shop/garden_centre':('a garden centre chain','a garden centre chain',2),'shop/watches':('a watch brand or shop','a watch brand or shop',3),'shop/bags':('a bag or luggage brand','a bag or luggage brand',3),'shop/interior_decoration':('a homeware shop chain','a homeware shop chain',3),'shop/houseware':('a kitchenware shop chain','a kitchenware shop chain',2),'shop/motorcycle':('a motorcycle brand','a motorcycle brand',4),'tourism/motel':('a motel chain','a motel chain',3),'shop/tyres':('a tyre brand or shop','a tyre brand or shop',3),'amenity/car_sharing':('a car sharing company','a car sharing company',2),'shop/travel_agency':('a travel agency','a travel agency',3),'shop/baby_goods':('a baby goods shop chain','a baby shop chain',2),'shop/coffee':('a coffee seller or brand','a coffee brand or shop',3),'shop/alcohol':('an off-licence or liquor store chain','a liquor store chain',2),'amenity/payment_centre':('a money transfer or payment company','a payment company',2),'amenity/money_transfer':('a money transfer company','a money transfer company',3)}
    WW = 'McDonald\'s,KFC,Burger King,Subway,Starbucks,Pizza Hut,Domino\'s,Walmart,Tesco,Aldi,Lidl,Carrefour,IKEA,H&M,Zara,Nike,Adidas,Gap,Uniqlo,Primark,Shell,BP,Esso,Exxon,Mobil,Texaco,Total,Hilton,Marriott,Holiday Inn,Hyatt,Sheraton,Ibis,Radisson,Best Western,HSBC,Barclays,Lloyds Bank,NatWest,Santander,Citibank,Chase,Bank of America,Wells Fargo,Deutsche Bank,State Bank of India,ICICI Bank,HDFC Bank,Axis Bank,Taco Bell,Wendy\'s,Dunkin\',Chipotle,Five Guys,Papa John\'s,Costa,Tim Hortons,Nando\'s,Greggs,Toyota,Honda,Ford,BMW,Mercedes-Benz,Audi,Volkswagen,Tesla,Nissan,Hyundai,Kia,Ferrari,Porsche,Best Buy,Apple,Samsung,Target,Costco,Kroger,Whole Foods Market,Trader Joe\'s,Sainsbury\'s,Asda,Morrisons,Waitrose,Marks & Spencer,Co-op,Spar,7-Eleven,Circle K,Boots,CVS Pharmacy,Walgreens,Superdrug,Home Depot,The Home Depot,Lowe\'s,B&Q,Macy\'s,Harrods,Selfridges,John Lewis,Foot Locker,Clarks,Skechers,Crocs,Waterstones,Barnes & Noble,WHSmith,Tiffany & Co.,Cartier,Pandora,Swarovski,Rolex,Gucci,Prada,Louis Vuitton,Chanel,Dior,Hermès,Burberry,Ralph Lauren,Levi\'s,Calvin Klein,Tommy Hilfiger,Lacoste,Hugo Boss,Sephora,The Body Shop,Lush,L\'Occitane,Decathlon,Sports Direct,JD Sports,LEGO,Toys "R" Us,Baskin-Robbins,Ben & Jerry\'s,Häagen-Dazs,Dairy Queen,Hertz,Avis,Enterprise,Europcar,Sixt,Budget,Allianz,AXA,State Farm,GEICO,Vodafone,Orange,T-Mobile,Verizon,AT&T,O2,EE,Airtel,Jio,Indian Oil,Bharat Petroleum,Hindustan Petroleum,Reliance,Café Coffee Day,Haldiram\'s,Bata,Titan,Tanishq,Odeon,Vue,Cineworld,AMC,Planet Fitness,PureGym,Gold\'s Gym,Anytime Fitness,Harley-Davidson,Yamaha,Suzuki,Kawasaki,Ducati'.split(',')
    wr = {fold(n): i for i, n in enumerate(WW)}
    def items(v, ccs=None):
        out = {}
        for x in v.get('items', []):
            inc = x.get('locationSet', {}).get('include', []); exc = x.get('locationSet', {}).get('exclude', [])
            flat = [str(i).lower() for i in inc if isinstance(i, (str, int))]
            if ccs is not None:
                ok = any(i in ccs or i[:2] in ccs and i[2:3] in ('-', '') and False for i in flat) or any(i.startswith(tuple(c + '-' for c in ccs)) for i in flat)
                if not ok: continue
            t = x['tags']; n = t.get('brand:en') or t.get('name:en') or t.get('brand') or t.get('name') or x['displayName']
            if not is_latin(n) or not n.strip(): continue
            al = [a for a in [t.get('name'), t.get('brand'), t.get('name:en'), t.get('official_name'), t.get('short_name'), t.get('alt_name')] + [m.title() for m in x.get('matchNames', [])[:3]] if a and is_latin(a) and ';' not in a]
            f = fold(n)
            glob = '001' in flat
            sc = (1000 - wr[f] if f in wr else 0) + (60 if glob else 0) + 8 * len(flat) + 14 * zipf(re.sub(r"[^\w ]", '', n.lower())) - 1.2 * len(n)
            if f in out: out[f][0] = max(out[f][0], sc); out[f][2].extend(al)
            else: out[f] = [sc, n, al]
        return [[n, al] for sc, n, al in sorted(out.values(), key=lambda t: -t[0])]
    CC = {'us':'US','gb':'GB','in':'IN','ca':'CA','au':'AU','de':'DE','fr':'FR','it':'IT','es':'ES','jp':'JP','nl':'NL','be':'BE','ie':'IE','za':'ZA','nz':'NZ','br':'BR','mx':'MX','ru':'RU','pl':'PL','se':'SE','no':'NO','dk':'DK','fi':'FI','ch':'CH','at':'AT','pt':'PT','cn':'CN','ph':'PH','id':'ID','tr':'TR','ar':'AR','cz':'CZ','ro':'RO','ua':'UA','hu':'HU','my':'MY','sg':'SG','hk':'HK','tw':'TW','kr':'KR','th':'TH','ng':'NG','pk':'PK','gr':'GR','co':'CO','cl':'CL','vn':'VN','ae':'AE','sa':'SA','il':'IL','eg':'EG','bg':'BG','hr':'HR','rs':'RS','sk':'SK','pe':'PE'}
    for k, (p1, p2, q) in K.items():
        v = D.get('brands/' + k)
        if not v: continue
        F.add(f'brand|{k}', f'Name {p1}', 'brands', 'brand.category', q, items(v))
        for c, C2 in CC.items():
            ccs = {c, 'fx'} if c == 'fr' else {c}
            fq = {'US':0,'GB':0,'IN':1,'CA':1,'AU':1,'IE':1}.get(C2, 2 if fame(C2) >= 5 else 3)
            F.add(f'brand|{k}|country={C2}', f'Name {p2} found in {cname(cs, C2)}', 'brands', 'brand.country', max(1, q - fq), items(v, ccs))
    F.write()
if 'sp' in what:
    F = Family('listed'); S = list(csv.DictReader(open(SRC + '/sp500.csv', encoding='utf8')))
    HOTB = 'Apple Inc.,Microsoft,Amazon,Alphabet Inc. (Class A),Meta Platforms,Tesla, Inc.,Nvidia,Coca-Cola Company (The),McDonald\'s,Walmart,Disney,Nike, Inc.,Visa Inc.,Mastercard,Netflix,Starbucks,PepsiCo,Pfizer,Johnson & Johnson,Procter & Gamble,JPMorgan Chase,Bank of America,Goldman Sachs,ExxonMobil,Chevron Corporation,Boeing,Ford Motor Company,General Motors,Intel,IBM,Oracle Corporation,Adobe Inc.,Uber,Airbnb,PayPal,eBay,Costco,Target Corporation,Home Depot,FedEx,United Parcel Service,Marriott International,Verizon,AT&T,T-Mobile US'
    hot = {fold(re.sub(r'\W*(Inc\.?|Corporation|Company|\(.*\)|Platforms)\W*$', '', n)): i for i, n in enumerate(HOTB.split(','))}
    def e(r):
        n = r['Security']; b = re.sub(r'\s*\((The|Class [A-C])\)', '', n); s = re.sub(r',? (Inc\.?|Corporation|Corp\.?|Company|Co\.?|Group|Holdings|plc|Ltd\.?|Platforms|International|Companies)$', '', b)
        x = {'Alphabet Inc.':['Google'],'Meta Platforms':['Facebook','Meta'],'Procter & Gamble':['P&G'],'Johnson & Johnson':['J&J'],'United Parcel Service':['UPS'],'Walt Disney':['Disney'],'JPMorgan Chase':['JP Morgan'],'ExxonMobil':['Exxon'],'General Motors':['GM'],'General Electric':['GE'],'GE Aerospace':['General Electric','GE']}.get(b, [])
        return [b, [s] + x + [r['Symbol']]]
    def sc(r):
        s = e(r); f = min([hot.get(fold(a), 999) for a in [s[0]] + s[1][:2]]); return (f, -zipf(s[1][0].lower()) - (3 if int(re.findall(r'\d{4}', r['Founded'] or '2000')[0]) < 1960 else 0))
    S.sort(key=sc)
    F.add('sp500|any', 'Name a company in the S&P 500', 'brands', 'company.list', 4, [e(r) for r in S], alt=['Name one of the 500 big US companies in the S&P 500 index'])
    sec = collections.defaultdict(list); hq = collections.defaultdict(list); sub = collections.defaultdict(list)
    for r in S:
        sec[r['GICS Sector']].append(r); hq[r['Headquarters Location'].split(',')[-1].strip()].append(r); sub[r['GICS Sub-Industry']].append(r)
    SL = {'Information Technology':'technology','Health Care':'health care','Financials':'financial','Consumer Discretionary':'consumer goods or services','Industrials':'industrial','Communication Services':'media or communications','Consumer Staples':'food, drink or household goods','Energy':'energy','Utilities':'utility','Real Estate':'property','Materials':'materials or chemicals'}
    for k, xs in sec.items(): F.add(f'sp500|sector={k}', f'Name a big US {SL.get(k, k)} company (S&P 500)', 'brands', 'company.sector', 3 if k in ('Information Technology','Consumer Discretionary','Consumer Staples','Financials') else 2, [e(r) for r in xs])
    for k, xs in hq.items(): F.add(f'sp500|hq={k}', f'Name an S&P 500 company with its headquarters in {k}', 'brands', 'company.hq', 3 if k in ('California','New York','Texas','Washington') else 2, [e(r) for r in xs])
    F.write()
