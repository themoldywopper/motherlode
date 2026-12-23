"""Country-attribute questions. Facts: GeoNames countryInfo (CC BY 4.0) + hand-checked lists written for this project (facts only)."""
import collections, re, json, math
from common import *
from unidecode import unidecode as ud
cs = countries()
AL = {'US':['USA','US','America','United States of America','The States'],'GB':['UK','Great Britain','Britain','U.K.'],'NL':['Holland'],'AE':['UAE','Emirates'],'CZ':['Czechia'],'MM':['Burma'],'CI':["Côte d'Ivoire",'Cote d Ivoire'],'SZ':['Swaziland'],'MK':['Macedonia','FYROM'],'CD':['Democratic Republic of the Congo','DRC','Zaire','Congo-Kinshasa','Congo DR'],'CG':['Congo','Congo-Brazzaville'],'TL':['Timor-Leste'],'CV':['Cabo Verde'],'KR':['Korea','Republic of Korea','ROK'],'KP':['DPRK',"Democratic People's Republic of Korea"],'RU':['Russian Federation'],'CN':["People's Republic of China",'PRC'],'TR':['Türkiye','Turkiye'],'IR':['Persia'],'TH':['Siam'],'LK':['Ceylon'],'BA':['Bosnia','Bosnia-Herzegovina','BiH'],'PG':['PNG'],'NZ':['Aotearoa'],'CF':['CAR'],'ZA':['RSA'],'SA':['KSA'],'VA':['Vatican','Holy See'],'KN':['St Kitts and Nevis','Saint Kitts','St Kitts'],'LC':['St Lucia'],'VC':['St Vincent and the Grenadines','Saint Vincent','St Vincent'],'AG':['Antigua'],'TT':['Trinidad'],'ST':['Sao Tome'],'FM':['Federated States of Micronesia','FSM'],'DO':['Dominican Rep'],'IE':['Republic of Ireland','Eire'],'DE':['Deutschland'],'ES':['España'],'BF':['Upper Volta'],'BJ':['Dahomey'],'BZ':['British Honduras'],'KH':['Kampuchea'],'WS':['Western Samoa'],'VU':['New Hebrides'],'TW':['Republic of China','Formosa','Chinese Taipei'],'PS':['State of Palestine'],'IN':['Bharat','Hindustan'],'BY':['Belorussia'],'MD':['Moldavia'],'BW':['Bechuanaland'],'ZW':['Rhodesia'],'ZM':['Northern Rhodesia'],'MW':['Nyasaland'],'GH':['Gold Coast'],'LS':['Basutoland'],'SR':['Dutch Guiana'],'GY':['British Guiana'],'GQ':['Equatorial Guinea'],'LA':['Lao']}
def E(k): return [cs[k]['name'], AL.get(k, [])]
# order: how readily people think of a country
TOP = 'US GB FR DE IT ES IN CN JP AU CA BR MX RU IE NL CH SE GR EG ZA NZ PT BE NO TR AR PL KR DK TH FI AT PK SA IL UA ID CU JM VN AE PH NG KE IR IQ SG IS HU MY CZ RO HR CO CL PE MA LK BD NP AF VE KP SY BG RS QA GH ET LB LU MT CY SK SI EC BO UY DZ TN LY JO KW TZ UG ZW EE LV LT AL BY GE AM AZ KZ MN MM KH LA PY PA CR GT HT DO SN CM CI CD MZ MG RW SD SO ZM AO NA BW BA ME MK MD OM YE BH BT MV BN FJ PG HN SV NI TT BB BS GY SR BZ MU SC GA GM ML NE TD BF BJ TG SL LR GN CG MW BI LS SZ ER DJ SS MR CF GQ GW CV ST KM UZ TM KG TJ TL WS TO VU SB KI TV NR PW MH FM AD MC LI SM VA GD LC VC AG DM KN PS XK TW'.split()
RK = {k: i for i, k in enumerate(TOP)}
W = [k for k in cs if k in UN193] ; W.sort(key=lambda k: RK.get(k, 999))
WV = W + ['VA']
F = Family('country')
def add(key, p, q, ks, fam='country.attr', alt=(), complete=True):
    ks = sorted(set(ks), key=lambda k: RK.get(k, 999))
    return F.add(key, p, 'places', fam, q, [E(k) for k in ks if k in cs], alt=alt, complete=complete)
CONT = {'EU':'Europe','AS':'Asia','AF':'Africa','NA':'North or Central America or the Caribbean','SA':'South America','OC':'Oceania'}
add('country|world', 'Name a country', 5, W + ['VA','TW','PS','XK'], 'country.any', ['Name any country in the world'])
contset = collections.defaultdict(list)
for k in W: contset[cs[k]['continentcode']].append(k)
contset['EU'] += ['CY','TR','GE','AM','AZ','KZ','VA','XK']; contset['AS'] += ['EG','RU','PS','TW']
for c, n in CONT.items():
    add(f'country|continent={c}', f'Name a country in {n}', 5 if c != 'OC' else 4, contset[c], 'country.continent')
add('country|asia+1', 'Name a country in the Middle East', 5, 'BH CY EG IR IQ IL JO KW LB OM PS QA SA SY TR AE YE'.split(), 'country.continent')
add('country|eu', 'Name a member of the European Union', 5, 'AT BE BG HR CY CZ DK EE FI FR DE GR HU IE IT LV LT LU MT NL PL PT RO SK SI ES SE'.split(), 'country.club', ['Name a country in the EU'])
add('country|nato', 'Name a NATO member country', 4, 'AL BE BG CA HR CZ DK EE FI FR DE GR HU IS IT LV LT LU ME NL MK NO PL PT RO SK SI ES SE TR GB US'.split(), 'country.club')
add('country|g20', 'Name a country in the G20', 4, 'AR AU BR CA CN FR DE IN ID IT JP MX RU SA ZA KR TR GB US'.split(), 'country.club')
add('country|commonwealth', 'Name a member of the Commonwealth of Nations', 4, 'AG AU BS BD BB BZ BW BN CM CA CY DM SZ FJ GA GM GH GD GY IN JM KE KI LS MW MY MV MT MU MZ NA NR NZ NG PK PG RW KN LC VC WS SC SL SG SB ZA LK TZ TG TO TT TV UG GB VU ZM'.split(), 'country.club')
add('country|arableague', 'Name a member of the Arab League', 3, 'DZ BH KM DJ EG IQ JO KW LB LY MR MA OM PS QA SA SO SD SY TN AE YE'.split(), 'country.club')
add('country|schengen', "Name a country in Europe's Schengen Area", 3, 'AT BE BG HR CZ DK EE FI FR DE GR HU IS IT LV LI LT LU MT NL NO PL PT RO SK SI ES SE CH'.split(), 'country.club')
add('country|euro', 'Name a country that uses the euro', 5, 'AT BE BG HR CY EE FI FR DE GR IE IT LV LT LU MT NL PT SK SI ES AD MC SM VA ME XK'.split(), 'country.currency')
add('country|dollar', 'Name a country whose currency is called the dollar', 4, 'US CA AU NZ SG JM BS BB BZ FJ GY LR NA SB SR TT TW KI NR TV AG DM GD KN LC VC EC SV MH FM PW TL ZW BN'.split(), 'country.currency')
add('country|cfa', 'Name a country that uses the CFA franc', 2, 'BJ BF CM CF TD CG CI GQ GA GW ML NE SN TG'.split(), 'country.currency')
add('country|landlocked', 'Name a landlocked country', 5, 'AF AD AM AT AZ BY BT BO BW BF BI CF TD CZ SZ ET HU KZ XK KG LA LS LI LU MW ML MD MN NP NE MK PY RW SM RS SK SS CH TJ TM UG UZ VA ZM ZW'.split(), 'country.geo', ['Name a country with no coastline'])
ISL = 'AG BS BH BB CV KM CU CY DM DO TL FJ GD HT IS ID IE JM JP KI MG MV MT MH MU FM NR NZ PW PG PH KN LC VC WS ST SC SG SB LK TO TT TV GB VU TW BN AU'.split()
add('country|island', 'Name an island country', 5, [k for k in ISL if k not in ('AU',)], 'country.geo', ['Name a country made up of an island or islands'])
add('country|caribbean', 'Name an independent Caribbean island country', 4, 'AG BS BB CU DM DO GD HT JM KN LC VC TT'.split(), 'country.geo')
add('country|mediterranean', 'Name a country with a Mediterranean coast', 5, 'ES FR MC IT SI HR BA ME AL GR TR SY LB IL PS EG LY TN DZ MA MT CY GB'.split(), 'country.geo')
add('country|atlantic-africa', 'Name an African country on the Atlantic coast', 3, 'MA MR SN GM GW GN SL LR CI GH TG BJ NG CM GQ GA CG CD AO NA ZA CV ST'.split(), 'country.geo')
add('country|pacific', 'Name a country with a Pacific Ocean coast', 4, 'US CA MX GT SV HN NI CR PA CO EC PE CL RU JP KR KP CN TW PH VN ID PG AU NZ FJ SB VU WS TO KI TV NR PW MH FM MY TH KH TL'.split(), 'country.geo')
add('country|indian-ocean', 'Name a country with an Indian Ocean coast', 4, 'ZA MZ TZ KE SO DJ YE OM AE IR PK IN BD LK MM TH MY ID AU MG KM MU SC MV TL SG EG SD ER SA'.split(), 'country.geo')
add('country|blacksea', 'Name a country with a Baltic Sea or Black Sea coast', 3, 'SE FI RU EE LV LT PL DE DK TR BG RO UA GE'.split(), 'country.geo')
add('country|equator', 'Name a country that the Equator passes through', 4, 'EC CO BR ST GA CG CD UG KE SO MV ID KI'.split(), 'country.geo')
add('country|southern', 'Name a country entirely south of the Equator', 4, 'AU NZ AR CL UY PY BO PE ZA NA BW ZW ZM MW MZ MG LS SZ TZ RW BI AO KM SC MU PG TL FJ SB VU TO WS TV NR'.split(), 'country.geo')
add('country|nile-basin', 'Name a country that borders exactly one other country', 3, 'PT IE GB DK MC SM VA GM LS DO HT CA KR QA BN PG TL'.split(), 'country.border')
# neighbours
NB = {k: set((cs[k]['neighbours'] or '').split(',')) - {''} for k in cs}
NB['BA'] = {'HR','ME','RS'}
def borders(k): return [x for x in cs if k in NB[x] or x in NB[k] if x in SOV]
for k in SOV:
    if k in cs: add(f'country|borders={k}', f'Name a country that borders {cname(cs,k)}', min(5, fame(k) + 1), borders(k), 'country.border')
pairs = [('DE','FR'),('CN','RU'),('IN','CN'),('AT','HU'),('SD','CD'),('BR','CO'),('NE','ML'),('TR','IR'),('SA','IQ'),('ZA','ZM'),('RS','HU'),('FR','IT'),('TZ','KE'),('PL','UA'),('CM','CF')]
for a, b in pairs: add(f'country|borders={a}or{b}', f'Name a country that borders {cname(cs,a)} or {cname(cs,b)}', 4, borders(a) + borders(b), 'country.border')
add('country|manyborders', 'Name a country that borders at least six other countries', 3, [k for k in SOV if k in cs and len(borders(k)) >= 6], 'country.border')
add('country|noborders', 'Name a country with no land borders', 4, [k for k in W if not NB[k] and k not in ('CU','LK','SG')] + ['LK','SG','CU','JP','AU','NZ','IS'], 'country.border')
# letters / spelling
nm = {k: ud(cs[k]['name']) for k in WV}
for L in LETTERS:
    add(f'country|letter={L}', f'Name a country beginning with {L}', 5 if L in 'ABCEFGILMNPST' else 4, [k for k in WV + ['TW','PS'] if ud(cs[k]['name'])[:1] == L], 'country.letter')
    add(f'country|contains={L}', f'Name a country with the letter {L} in its name', 4, [k for k in WV if L.lower() in nm[k].lower()], 'country.contains') if L in 'BCDGHKLMOPSTUVYZWFJ' else None
    add(f'country|without={L}', f'Name a country without the letter {L} in its name', 4, [k for k in WV if L.lower() not in nm[k].lower()], 'country.without') if L in 'A' else None
    add(f'country|ends={L}', f'Name a country whose name ends with {L}', 4, [k for k in WV if nm[k].upper().endswith(L)], 'country.end')
add('country|ends=IA', 'Name a country ending in -IA', 5, [k for k in WV if nm[k].lower().endswith('ia')], 'country.end')
add('country|ends=LAND', 'Name a country or territory ending in -LAND or -LANDS', 5, [k for k in cs if re.search(r'lands?$', cs[k]['name'].lower())], 'country.end')
add('country|ends=consonant', 'Name a country ending in a consonant', 4, [k for k in WV if nm[k][-1].lower() not in 'aeiouy'], 'country.end')
for n, w in [(4,'four'),(5,'five'),(6,'six'),(7,'seven'),(8,'eight'),(9,'nine'),(10,'ten')]:
    add(f'country|len={n}', f'Name a country with exactly {w} letters', 4, [k for k in WV if len(re.sub('[^a-z]', '', nm[k].lower())) == n and ' ' not in nm[k]], 'country.length')
add('country|twowords', 'Name a country whose usual name has two or more words', 4, [k for k in W if ' ' in nm[k]], 'country.length')
add('country|doubleletter', 'Name a country with a double letter in its name', 4, [k for k in WV if re.search(r'([a-z])\1', nm[k].lower())], 'country.contains')
add('country|one-vowel-type', 'Name a country whose only vowel is A', 4, [k for k in WV if set(re.findall('[eiouy]', nm[k].lower())) == set() and 'a' in nm[k].lower()], 'country.contains')
# numbers
P = {k: int(cs[k]['population'] or 0) for k in cs}; A = {k: float(cs[k]['areakm2'] or 0) for k in cs}
S2 = [k for k in WV + ['TW','PS','XK']]
add('country|pop>100m', 'Name a country with more than 100 million people', 5, [k for k in S2 if P[k] > 1e8] + ['CD','ET','EG','PH','VN'], 'country.size')
add('country|pop>50m', 'Name a country with more than 50 million people', 5, [k for k in S2 if P[k] > 5.05e7], 'country.size')
add('country|pop<1m', 'Name a country with fewer than a million people', 4, [k for k in S2 if P[k] < 9.6e5], 'country.size')
add('country|pop<100k', 'Name a country with fewer than 120,000 people', 3, [k for k in S2 if P[k] < 1.2e5], 'country.size')
add('country|area>1m', 'Name a country bigger than a million square kilometres', 4, [k for k in S2 if A[k] > 1.0005e6], 'country.size')
add('country|area<1000', 'Name a country smaller than 1,000 square kilometres', 3, [k for k in S2 if A[k] < 1000], 'country.size')
add('country|smaller-than-wales', 'Name a country smaller than Belgium (30,528 sq km)', 4, [k for k in S2 if A[k] < 30000], 'country.size')
for lo, hi, t in [(1e7,2e7,'10 and 20 million'),(2e7,5e7,'20 and 50 million'),(4e6,1e7,'4 and 10 million')]:
    add(f'country|pop={int(lo)}-{int(hi)}', f'Name a country with between {t} people', 3, [k for k in S2 if lo * 1.04 < P[k] < hi * .96], 'country.size')
# languages
OFF = {'English':'AG AU BS BB BZ BW CM CA DM SZ FJ GM GH GD GY IN IE JM KE KI LS LR MW MT MH MU FM NA NR NZ NG PK PW PG PH RW KN LC VC WS SC SL SG SB SS SD TZ TO TT TV UG GB US VU ZM ZW ZA','French':'FR BE BJ BF BI CM CA CF TD KM CG CI CD DJ GQ GA GN HT LU MG MC RW SN SC CH TG VU','Spanish':'AR BO CL CO CR CU DO EC SV GQ GT HN MX NI PA PY PE ES UY VE','Arabic':'DZ BH TD KM DJ EG IQ JO KW LB LY MR MA OM PS QA SA SO SD SY TN AE YE'}
for l, ks in OFF.items(): add(f'country|official={l}', f'Name a country where {l} is an official language', 5 if l != 'Arabic' else 4, ks.split(), 'country.language')
# politics, history
add('country|monarchy', 'Name a country that has a king, queen or other monarch', 5, 'AG AU BS BH BB BZ BE BT BN KH CA DK SZ GD JM JP JO KW LS LI LU MY MC MA NL NZ NO OM PG QA KN LC VC SA SB ES SE TH TO TV AE GB AD VA'.replace(' BB ', ' ').split(), 'country.politics')
add('country|exbritish', 'Name a country that was once ruled by Britain', 5, 'AU NZ CA US IN PK BD LK MM MY SG BN KE UG TZ ZM ZW MW BW LS SZ NG GH SL GM CM SO SD SS EG IQ JO IL KW BH QA AE YE CY MT IE JM TT BB BS GY BZ AG DM GD KN LC VC FJ SB KI TV NR TO VU PG MU SC MV ZA NA AF'.replace(' AF', '').split(), 'country.history', ['Name a former British colony or territory'])
add('country|exfrench', 'Name a country that was once a French colony or protectorate', 4, 'DZ TN MA MR ML SN GN CI BF NE TD BJ TG CM GA CG CF DJ MG KM VN LA KH LB SY HT VU'.split(), 'country.history')
add('country|exspanish', 'Name a country that was once part of the Spanish Empire', 4, 'MX GT SV HN NI CR PA CU DO CO VE EC PE BO CL AR UY PY PH GQ US BE NL IT PT'.split(), 'country.history')
add('country|ussr', 'Name a country that was once part of the Soviet Union', 5, 'RU UA BY MD EE LV LT GE AM AZ KZ UZ TM KG TJ'.split(), 'country.history')
add('country|ottoman', 'Name a country with land once in the Ottoman Empire', 3, 'TR GR BG RO RS BA ME MK AL XK HU MD UA GE AM SY LB IL PS JO IQ KW SA YE EG LY TN DZ CY QA BH HR SK SD ER RU AZ IR'.split(), 'country.history')
add('country|roman', 'Name a country with land once in the Roman Empire', 4, 'IT FR ES PT GB BE NL LU DE CH AT HU SI HR BA ME AL MK GR BG RO RS TR SY LB IL PS JO EG LY TN DZ MA CY MT MC SM VA AD LI XK AM IQ SK UA SA'.split(), 'country.history')
add('country|new-since-1990', 'Name a country that became independent since 1990', 4, 'NA AM AZ BY EE GE KZ KG LV LT MD RU TJ TM UA UZ HR SI BA MK CZ SK ER PW TL ME RS SS XK YE MH FM'.split(), 'country.history')
add('country|drives-left', 'Name a country where people drive on the left', 4, 'GB IE AU NZ IN PK BD LK NP BT JP TH MY SG ID BN TL MV CY MT ZA NA BW ZW ZM MW MZ TZ KE UG LS SZ MU SC JM TT BB BS AG DM GD KN LC VC GY SR FJ PG SB KI TV NR TO WS'.split(), 'country.life')
# host & sport facts
add('country|olympic-host', 'Name a country that has hosted the Olympic Games', 4, 'GR FR US GB SE BE NL DE FI AU IT JP MX CA RU KR ES CN BR CH NO AT BA'.split(), 'country.sport', complete=True)
add('country|wc-host', 'Name a country that has hosted men’s football World Cup matches'.replace('’', "'"), 4, 'UY IT FR BR CH SE CL GB MX DE AR ES US KR JP ZA RU QA CA'.split(), 'country.sport', complete=True)
# flags
FL = {'red':'AO AF AL DZ AD AM AT AZ AG BH BD BB BY BE BJ BO BA BG BF BI KH CM CA CF TD CL CN CO KM CG CD CR HR CU CZ DK DJ DM DO EC EG SV GQ ER ET FR GA GM GE DE GH GD GN GW GY HT HU IS IN ID IR IQ IT JP JO KE KP KR KW KG LA LV LB LR LY LI LT LU MG MW MY MV ML MT MU MX MD MC MN ME MA MZ MM NA NP NL NI NO OM PK PA PG PY PE PH PL PT QA RO RU KN VC WS SM ST RS SC SG SK SI ZA SS ES LK SD SR SE CH SY TJ TZ TH TL TO TT TN TR TM UG AE GB US UY VU VE VN YE ZM ZW NZ AU FJ TV',
 'green':'AF DZ AD AZ BD BJ BO BR BG BF BI BY CM CF TD KM CG CI CY DM EG ER ET GA GM GH GN GW GY HU IN IR IQ IE IT JM JO KZ KE KW LB LY LT MG MW MV ML MR MU MX MD MA MZ MM NA NE NG OM PK PY PT KN VC ST SA SN SC SL SB SO ZA SS LK SD SR SY TJ TZ TG TM AE UZ VU ZM ZW LS DO BZ',
 'star':'DZ AO AU AZ BI BR CV CM CF TD CL CN KM CD CU DJ DM ET GH GD GW HN IQ IL JO KP KG LR LY MY MH MR FM MD MA MZ MM NR NZ PK PA PG PH KN ST SN SG SI SB SO SS SR SY TJ TL TG TN TR TM TV US UZ VE VN ZW BA BF CR',
 'cross':'DK NO SE FI IS CH GB GR GE TO DO AU NZ FJ TV MT SK RS MC PT ES ME SM DM JM BI VA MD AD LI'.replace(' MC', '').replace(' JM', '').replace(' BI', ''),
 'animal':'AL AD BT BO DM EC EG FJ GT KI MX MD ME PG LK UG VU ZM ZW KZ RS ES SM'.replace(' SM', ''),
 'stars and no red':'AU',
 'moon':'DZ AZ KM LY MY MV MR PK SG TN TR TM UZ MN NP PW LA HR BN'.replace(' HR', ''),
 'sun':'AG AR BD JP KZ KI KG MW MK MN NA NE NP PH RW TW UY EC BO',
 'black':'AF AL AO AG BS BB BE BW EG EE GM GH GN GW GY IQ JM JO KE KW LY LS MW MZ PG KN ST SS SD SY TZ TT UG AE VU YE ZM ZW TL BN',
 'orange':'IN IE CI NE ZM LK BT AM CY AL'.replace(' AL', ''),
 }
add('flag|red', 'Name a country with red on its flag', 5, FL['red'].split(), 'country.flag')
add('flag|green', 'Name a country with green on its flag', 5, FL['green'].split(), 'country.flag')
add('flag|star', 'Name a country with at least one star on its flag', 5, FL['star'].split(), 'country.flag')
add('flag|cross', 'Name a country with a cross on its flag', 4, FL['cross'].split(), 'country.flag')
add('flag|animal', 'Name a country with an animal or bird on its flag', 4, FL['animal'].split(), 'country.flag')
add('flag|moon', 'Name a country with a moon or crescent on its flag', 4, FL['moon'].split(), 'country.flag')
add('flag|sun', 'Name a country with a sun on its flag', 4, FL['sun'].split(), 'country.flag')
add('flag|black', 'Name a country with black on its flag', 4, FL['black'].split(), 'country.flag')
add('flag|nored', 'Name a country with no red on its flag', 4, [k for k in W if k not in FL['red'].split() and k not in 'TG SL BZ BT RW BN GT HN'.split()], 'country.flag')
add('flag|unionjack', 'Name a place whose flag includes the Union Jack', 3, [k for k in 'AU NZ FJ TV GB KY FK BM VG TC MS AI GI SH CK PN IO GS'.split() if k in cs], 'country.flag')
# phone codes / internet
add('tld|any', 'Name a country code at the end of web addresses, such as .uk', 4, [], 'x') if 0 else None
tl = sorted([k for k in cs if cs[k]['tld']], key=lambda k: RK.get(k, 999))
F.add('tld|world', 'Name a country web address ending, such as .fr', 'places', 'country.code', 4, [[cs[k]['tld'].strip('.'), [cs[k]['tld'], cs[k]['name']]] for k in tl])
F.add('iso3|world', 'Name a three-letter country code, such as GBR', 'places', 'country.code', 3, [[cs[k]['iso3'], []] for k in tl if cs[k]['iso3']])
F.add('demonym|world', 'Name a nationality', 'places', 'country.demonym', 5, '''American|British|French|German|Italian|Spanish|Indian|Chinese|Japanese|Australian|Canadian|Brazilian|Mexican|Russian|Irish|Dutch|Swiss|Swedish|Greek|Egyptian|South African|New Zealander|Portuguese|Belgian|Norwegian|Turkish|Argentine:Argentinian:Argentinean|Polish|Korean:South Korean|Danish|Thai|Finnish|Austrian|Pakistani|Saudi:Saudi Arabian|Israeli|Ukrainian|Indonesian|Cuban|Jamaican|Vietnamese|Emirati|Filipino:Philippine|Nigerian|Kenyan|Iranian:Persian|Iraqi|Singaporean|Icelandic|Hungarian|Malaysian|Czech|Romanian|Croatian|Colombian|Chilean|Peruvian|Moroccan|Sri Lankan|Bangladeshi|Nepalese:Nepali|Afghan|Venezuelan|North Korean|Syrian|Bulgarian|Serbian|Qatari|Ghanaian|Ethiopian|Lebanese|Luxembourger|Maltese|Cypriot|Slovak|Slovenian:Slovene|Ecuadorian|Bolivian|Uruguayan|Algerian|Tunisian|Libyan|Jordanian|Kuwaiti|Tanzanian|Ugandan|Zimbabwean|Estonian|Latvian|Lithuanian|Albanian|Belarusian|Georgian|Armenian|Azerbaijani:Azeri|Kazakh:Kazakhstani|Mongolian|Burmese|Cambodian|Laotian:Lao|Paraguayan|Panamanian|Costa Rican|Guatemalan|Haitian|Dominican|Senegalese|Cameroonian|Ivorian|Congolese|Mozambican|Malagasy|Rwandan|Sudanese|Somali|Zambian|Angolan|Namibian|Botswanan:Motswana|Bosnian|Montenegrin|Macedonian|Moldovan|Omani|Yemeni|Bahraini|Bhutanese|Maldivian|Bruneian|Fijian|Papua New Guinean|Honduran|Salvadoran|Nicaraguan|Trinidadian|Barbadian:Bajan|Bahamian|Guyanese|Surinamese|Belizean|Mauritian|Seychellois|Gabonese|Gambian|Malian|Nigerien|Chadian|Burkinabé|Beninese|Togolese|Sierra Leonean|Liberian|Guinean|Malawian|Burundian|Basotho|Swazi|Eritrean|Djiboutian|South Sudanese|Mauritanian|Cape Verdean|Comorian|Uzbek|Turkmen|Kyrgyz|Tajik|Timorese|Samoan|Tongan|Palauan|Andorran|Monegasque|Liechtensteiner|Sammarinese|Grenadian|Saint Lucian|Vincentian|Antiguan|Kittitian|Palestinian|Kosovan|Taiwanese|English|Scottish|Welsh|Northern Irish'''.replace('|', '\n').replace(':', '|').split('\n'))
cur = collections.OrderedDict()
CURN = 'US dollar:dollar:USD:American dollar;Euro:EUR;Pound sterling:pound:GBP:British pound:quid;Japanese yen:yen:JPY;Indian rupee:rupee:INR;Chinese yuan:yuan:renminbi:RMB:CNY;Swiss franc:franc:CHF;Mexican peso:peso:MXN;Australian dollar:AUD;Canadian dollar:CAD:loonie;Russian ruble:ruble:rouble:RUB;South Korean won:won:KRW;Swedish krona:krona:SEK;Norwegian krone:krone:NOK;Danish krone:DKK;Brazilian real:real:BRL;South African rand:rand:ZAR;Turkish lira:lira:TRY;Thai baht:baht:THB;Polish zloty:zloty:PLN;UAE dirham:dirham:AED;Saudi riyal:riyal:SAR;Hong Kong dollar:HKD;New Zealand dollar:NZD:kiwi dollar;Singapore dollar:SGD;Israeli shekel:shekel:ILS:new shekel;Vietnamese dong:dong:VND;Hungarian forint:forint:HUF;Czech koruna:koruna:CZK;Indonesian rupiah:rupiah:IDR;Malaysian ringgit:ringgit:MYR;Philippine peso:PHP;Kuwaiti dinar:dinar:KWD;Egyptian pound:EGP;Pakistani rupee:PKR;Iranian rial:rial:IRR;Nigerian naira:naira:NGN;Kenyan shilling:shilling:KES;Ukrainian hryvnia:hryvnia:UAH;Bulgarian lev:lev:BGN;Romanian leu:leu:RON;Argentine peso:ARS;Icelandic krona:ISK;Bangladeshi taka:taka:BDT;Sri Lankan rupee:LKR;Nepalese rupee:NPR;Ghanaian cedi:cedi:GHS;Ethiopian birr:birr:ETB;Zambian kwacha:kwacha:ZMW;Malawian kwacha:MWK;Peruvian sol:sol:PEN;Colombian peso:COP;Chilean peso:CLP;Venezuelan bolívar:bolivar:VES;Bolivian boliviano:boliviano:BOB;Paraguayan guaraní:guarani:PYG;Costa Rican colón:colon:CRC;Guatemalan quetzal:quetzal:GTQ;Honduran lempira:lempira:HNL;Nicaraguan córdoba:cordoba:NIO;Panamanian balboa:balboa:PAB;Haitian gourde:gourde:HTG;Jamaican dollar:JMD;Cuban peso:CUP;Dominican peso:DOP;Uruguayan peso:UYU;Trinidad and Tobago dollar:TTD;Barbadian dollar:BBD;Bahamian dollar:BSD;East Caribbean dollar:XCD;Fijian dollar:FJD;Kazakhstani tenge:tenge:KZT;Mongolian tögrög:tugrik:togrog:MNT;Georgian lari:lari:GEL;Armenian dram:dram:AMD;Azerbaijani manat:manat:AZN;Turkmenistan manat:TMT;Uzbekistani som:som:UZS;Kyrgyzstani som:KGS;Tajikistani somoni:somoni:TJS;Afghan afghani:afghani:AFN;Burmese kyat:kyat:MMK;Cambodian riel:riel:KHR;Lao kip:kip:LAK;Bhutanese ngultrum:ngultrum:BTN;Maldivian rufiyaa:rufiyaa:MVR;Brunei dollar:BND;Macanese pataca:pataca:MOP;New Taiwan dollar:Taiwan dollar:TWD;North Korean won:KPW;Moroccan dirham:MAD;Algerian dinar:DZD;Tunisian dinar:TND;Libyan dinar:LYD;Jordanian dinar:JOD;Iraqi dinar:IQD;Bahraini dinar:BHD;Serbian dinar:RSD;Macedonian denar:denar:MKD;Albanian lek:lek:ALL;Bosnia and Herzegovina convertible mark:convertible mark:BAM;Moldovan leu:MDL;Belarusian ruble:BYN;Qatari riyal:QAR;Omani rial:OMR;Yemeni rial:YER;Lebanese pound:LBP;Syrian pound:SYP;Sudanese pound:SDG;South Sudanese pound:SSP;Tanzanian shilling:TZS;Ugandan shilling:UGX;Somali shilling:SOS;Rwandan franc:RWF;Burundian franc:BIF;Congolese franc:CDF;Djiboutian franc:DJF;Guinean franc:GNF;Comorian franc:KMF;West African CFA franc:CFA franc:XOF;Central African CFA franc:XAF;CFP franc:XPF;Malagasy ariary:ariary:MGA;Mauritian rupee:MUR;Seychellois rupee:SCR;Botswana pula:pula:BWP;Namibian dollar:NAD;Lesotho loti:loti:LSL;Swazi lilangeni:lilangeni:SZL;Mozambican metical:metical:MZN;Angolan kwanza:kwanza:AOA;Zimbabwean dollar:ZWL;Gambian dalasi:dalasi:GMD;Sierra Leonean leone:leone:SLE;Liberian dollar:LRD;Cape Verdean escudo:escudo:CVE;São Tomé and Príncipe dobra:dobra:STN;Mauritanian ouguiya:ouguiya:MRU;Eritrean nakfa:nakfa:ERN;Papua New Guinean kina:kina:PGK;Samoan tala:tala:WST;Tongan paʻanga:paanga:TOP;Vanuatu vatu:vatu:VUV;Solomon Islands dollar:SBD;Belize dollar:BZD;Guyanese dollar:GYD;Surinamese dollar:SRD;Aruban florin:florin:AWG;Cayman Islands dollar:KYD;Bermudian dollar:BMD;Gibraltar pound:GIP;Falkland Islands pound:FKP;Saint Helena pound:SHP'
F.add('currency|world', 'Name a currency', 'places', 'currency', 5, [x.replace(':', '|') for x in CURN.split(';')], alt=['Name a type of money used in the world today'])
F.add('currency|former', 'Name a currency that is no longer used', 'history', 'currency', 4, 'French franc:franc;Deutsche Mark:mark:German mark:Deutschmark:DM;Italian lira:lira;Spanish peseta:peseta;Greek drachma:drachma;Dutch guilder:guilder:gulden;Portuguese escudo:escudo;Irish pound:punt;Belgian franc;Austrian schilling:schilling;Finnish markka:markka;Reichsmark;Roman denarius:denarius;Shilling;Florin;Ducat;Groat;Farthing;Soviet ruble:rouble;Estonian kroon:kroon;Latvian lats:lats;Lithuanian litas:litas;Slovenian tolar:tolar;Slovak koruna:koruna;Croatian kuna:kuna;Bulgarian lev:lev;Maltese lira;Cypriot pound;Luxembourg franc;East German mark:Ostmark;Thaler:taler;Doubloon;Sovereign;Aureus;Solidus;Sestertius;Papiermark;Rentenmark;Livre;Louis d\'or;Zimbabwean dollar;Ecuadorian sucre:sucre;Peruvian inti:inti;Brazilian cruzeiro:cruzeiro;Mexican real;Yugoslav dinar;Czechoslovak koruna;Confederate dollar;Continental currency;Pieces of eight:Spanish dollar;Obol;Talent;Shekel of Tyre;Mohur;Cowrie shells:cowries;Penny'.replace(':', '|').split(';'))
F.write()
