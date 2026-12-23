"""Questions about notable people, built from people.pkl (Wikipedia-derived, CC BY-SA 3.0)."""
import pickle, collections, re, math, sys, calendar
from common import *
from unidecode import unidecode as ud
P = pickle.load(open(SRC + '/people.pkl', 'rb'))
# fields: 0 title 1 name 2 aliases 3 fame 4 sex 5 by 6 bm 7 bd 8 dy 9 nats 10 occ 11 birthplace 12 core 13 par
import os
if os.path.exists(WIKI + '/pop.tsv'):
    POP = {}
    for l in open(WIKI + '/pop.tsv', encoding='utf8', errors='replace'):
        t = l.rstrip('\n').split('\t')
        if len(t) >= 4 and t[3].isdigit(): POP[t[0]] = int(t[3])
    Z = []
    for r in P:
        b = 1000 * 2 ** (r[3] / 2.2); m = POP.get(r[0], 0)
        Z.append(r[:3] + (round(1.25 * math.log2(1 + m) + math.log2(b / 1000 + .5), 3),) + r[4:])
    P = [r for r in Z if r[3] >= 2.2]
    print('fame from mentions', len(POP), len(P))
NONP = re.compile(r'^(Battle|Siege|History|Timeline|War|Blockade|Treaty|Operation|Campaign|Bibliography|Death|Murder|Trial|Early life|Cultural|Religious|Political|Presidency|Reign|Early|First|Second|Third|Great|A|An|The|Order|House|Kingdom|Empire|Republic|Imperial|Economy|Culture|Foreign|Military|Art|Music|Literature|Anglo|Franco|Russo|Premiership|Demographics|Views|Personal|Relationship|Lives|Career|Works|Portrait|Statue) (?!Rock$)|bibliography|discography|filmography|\\b(war|army|campaign|period|dynasty|controversy|conspiracy|movement|theory|party|company|album|series|crisis|revolt|rebellion|Rebellion|Revolution|Campaign|Dynasty|Affair|affair|War|Period|election|Party|Act|Sultanate|Empire|Kingdom|Republic|Company|Band|Orchestra|Quartet|Trio|Cup|Championship|class|line|Railway|railway|Cathedral|Church|University|College|School|Castle|River|Island|language|people|of the Year)$|\\bof (Human|the World|Independence)\\b')
TNP = {'The Rock','The Undertaker','The Miz','The Edge','The Weeknd','The Notorious B.I.G.','The Big Show','The Great Khali','Great Khali'}
MONA = re.compile(r'\\b(King|king|Queen|queen|Emperor|emperor|Empress|empress|Sultan|sultan|Tsar|tsar|Pharaoh|pharaoh|monarch|Maharaja|Shah|ruler) (of|and)|\\b(pharaoh|Pharaoh|Roman emperor|Roman Emperor|emperor|Mughal emperor)\\b')
POLA = re.compile(r'\\b(President|Prime Minister|Chancellor|Vice President|Premier|Governor|Senator|Minister|Mayor|First Minister|Taoiseach|Congressman|Congresswoman|Speaker|Secretary of State|Attorney General|Foreign Secretary|statesman|politician)\\b')
Z = []
for r in P:
    if NONP.search(r[1]) and r[1] not in TNP: continue
    occ = list(r[10]); c = r[12]
    if 'scientist' in occ and 'biologist' in occ and re.search('naturalist', c) and not re.search(r'biolog|zoolog|genetic|scient|botan', c): occ.remove('scientist')
    if 'politician' not in occ and POLA.search(c) and not re.search(r'footballer|player|coach|(wife|daughter|son|brother) of|Vice President of (Marketing|Sales)|company|University|College|club|Club|Corporation|Association', c): occ.append('politician')
    if MONA.search(c) and not re.search(r'(wife|daughter|son|consort|mistress|servant|general|minister|physician|poet) (of|to)|Miss|pageant|drag|musician|singer|wrestl|actor|actress', c) and r[8]: occ.append('monarch')
    if not occ and not (r[4] in 'MF' and (r[5] or r[8])): continue
    Z.append(r[:10] + (occ,) + r[11:])
P = Z; print('persons', len(P))
P.sort(key=lambda r: -r[3])
with open(SRC + '/person_fame.tsv', 'w') as f:
    for r in P: f.write(f"{r[1]}\t{r[3]}\t{'|'.join(r[2])}\n")
seenn = set(); Q = []
for r in P:
    f = fold(r[1])
    if f in seenn or len(r[1]) < 3 or not is_latin(r[1]): continue
    seenn.add(f); Q.append(r)
P = Q; print('people', len(P), flush=True)
N = len(P)
cs = countries()
HAND = {'Muhammad Ali':['Cassius Clay'],'Mahatma Gandhi':['Gandhi','Mohandas Gandhi','Mohandas Karamchand Gandhi','Bapu','Gandhiji'],'Pelé':['Edson Arantes do Nascimento'],'Lady Gaga':['Stefani Germanotta'],'Eminem':['Marshall Mathers','Slim Shady'],'Elvis Presley':['Elvis','The King'],'Madonna (entertainer)':['Madonna'],'Shah Rukh Khan':['SRK','Shahrukh Khan','King Khan'],'Amitabh Bachchan':['Big B'],'Sachin Tendulkar':['Sachin','Master Blaster'],'MS Dhoni':['Mahendra Singh Dhoni','Dhoni','MSD','Captain Cool'],'Mahendra Singh Dhoni':['MS Dhoni','Dhoni','MSD'],'Virat Kohli':['King Kohli'],'A. P. J. Abdul Kalam':['Abdul Kalam','APJ Abdul Kalam','Kalam'],'Franklin D. Roosevelt':['FDR','Franklin Roosevelt'],'John F. Kennedy':['JFK','Jack Kennedy'],'Martin Luther King Jr.':['MLK','Martin Luther King'],'Theodore Roosevelt':['Teddy Roosevelt'],'Lyndon B. Johnson':['LBJ','Lyndon Johnson'],'George W. Bush':['Dubya'],'William Shakespeare':['The Bard'],'Leonardo da Vinci':['da Vinci','Leonardo'],'Michelangelo':['Michelangelo Buonarroti'],'Raphael':['Raffaello'],'Vincent van Gogh':['van Gogh'],'Ludwig van Beethoven':['Beethoven'],'Wolfgang Amadeus Mozart':['Mozart'],'Johann Sebastian Bach':['Bach'],'Napoleon':['Napoleon Bonaparte','Bonaparte'],'Mark Twain':['Samuel Clemens'],'J. K. Rowling':['JK Rowling','Joanne Rowling'],'J. R. R. Tolkien':['JRR Tolkien'],'George Orwell':['Eric Blair'],'Bono':['Paul Hewson'],'Prince (musician)':['Prince'],'Che Guevara':['Che','Ernesto Guevara'],'Joan of Arc':["Jeanne d'Arc"],'Nelson Mandela':['Madiba'],'Mother Teresa':['Saint Teresa of Calcutta'],'Jawaharlal Nehru':['Nehru','Pandit Nehru'],'Subhas Chandra Bose':['Netaji'],'Queen Victoria':['Victoria'],'Elizabeth II':['Queen Elizabeth II','Queen Elizabeth'],'Diana, Princess of Wales':['Princess Diana','Lady Diana','Diana Spencer'],'Charles, Prince of Wales':['Prince Charles','King Charles III','Charles III'],'Dwayne Johnson':['The Rock'],'Usain Bolt':['Lightning Bolt'],'Ronaldinho':['Ronaldinho Gaúcho'],'Ronaldo (Brazilian footballer)':['Ronaldo Nazário','R9'],'Cristiano Ronaldo':['CR7'],'Lionel Messi':['Leo Messi'],'David Beckham':['Becks'],'Marilyn Monroe':['Norma Jeane Mortenson','Norma Jean'],'Charlie Chaplin':['Charles Chaplin'],'Walt Disney':[],'Jay-Z':['Jay Z','Shawn Carter'],'Beyoncé':['Beyoncé Knowles','Queen Bey'],'50 Cent':['Curtis Jackson'],'Snoop Dogg':['Calvin Broadus'],'Kanye West':['Ye'],'Jennifer Lopez':['J.Lo','JLo'],'Arnold Schwarzenegger':['Arnie'],'Sylvester Stallone':['Sly Stallone'],'Rajinikanth':['Thalaiva'],'Kylie Jenner':[],'Oprah Winfrey':['Oprah'],'Ellen DeGeneres':['Ellen'],'Galileo Galilei':['Galileo'],'Nicolaus Copernicus':['Copernicus'],'Socrates':[],'Genghis Khan':['Chinggis Khan','Temujin'],'Augustus':['Octavian','Caesar Augustus'],'Mao Zedong':['Mao Tse-tung','Chairman Mao','Mao'],'Sun Yat-sen':[],'Confucius':['Kongzi'],'Barack Obama':['Obama','Barack Hussein Obama'],'Donald Trump':['Trump','The Donald'],'Hillary Clinton':['Hillary Rodham Clinton'],'Bill Clinton':['William Jefferson Clinton'],'Winston Churchill':['Churchill'],'Margaret Thatcher':['Thatcher','The Iron Lady'],'Vladimir Putin':['Putin'],'Adolf Hitler':['Hitler'],'Joseph Stalin':['Stalin'],'Vladimir Lenin':['Lenin'],'Karl Marx':['Marx'],'Sigmund Freud':['Freud'],'Charles Darwin':['Darwin'],'Isaac Newton':['Newton','Sir Isaac Newton'],'Albert Einstein':['Einstein'],'Stephen Hawking':['Hawking'],'Pablo Picasso':['Picasso'],'Salvador Dalí':['Dalí','Dali'],'Claude Monet':['Monet'],'Rembrandt':['Rembrandt van Rijn'],'Frida Kahlo':['Frida'],'Charles Dickens':['Dickens'],'Jane Austen':['Austen'],'Ernest Hemingway':['Hemingway'],'Leo Tolstoy':['Tolstoy'],'Agatha Christie':['Christie'],'Sting (musician)':['Gordon Sumner'],'Freddie Mercury':['Farrokh Bulsara'],'David Bowie':['Bowie','Ziggy Stardust'],'Bob Marley':['Marley'],'Tupac Shakur':['Tupac','2Pac'],'The Notorious B.I.G.':['Biggie','Biggie Smalls','Christopher Wallace'],'Sean Combs':['Puff Daddy','P. Diddy','Diddy']}
SUF = re.compile(r',? (Jr\.?|Sr\.?|II|III|IV)$')
def fl(n):
    """'David Ben Lloyd' -> 'David Lloyd' style short form."""
    w = SUF.sub('', n).split()
    return None
def ent(rs, first=False, k=3000):
    e = [[r[1], HAND.get(r[0], HAND.get(r[1], [])) + [x for x in r[2] if x != r[1]][:4]] for r in rs[:k]]
    for x in e:
        w = x[0].split()
        if len(w) == 3 and re.match(r'^[A-Z]\.$', w[1]): x[1].append(w[0] + ' ' + w[2])
        if SUF.search(x[0]): x[1].append(SUF.sub('', x[0]))
    return surname_aliases(e)
OCC = collections.defaultdict(list); NAT = collections.defaultdict(list); ON = collections.defaultdict(list)
for i, r in enumerate(P):
    for o in r[10]:
        OCC[o].append(i)
        for n in r[9]: ON[(o, n)].append(i)
    for n in r[9]: NAT[n].append(i)
PR = lambda ids: [P[i] for i in ids]
OQ = {'actor':5,'singer':5,'footballer':5,'politician':5,'writer':5,'musician':5,'cricketer':5,'comedian':5,'film director':5,'tennis player':5,'rapper':5,'scientist':5,'painter':5,'boxer':5,'basketball player':5,'model':4,'chef':4,'explorer':4,'composer':5,'philosopher':4,'poet':5,'novelist':5,'TV presenter':4,'golfer':4,'racing driver':4,'wrestler':4,'swimmer':4,'athlete':4,'astronaut':4,'inventor':5,'mathematician':4,'artist':5,'activist':4,'businessperson':4,'journalist':4,'military leader':4,'baseball player':4,'American football player':4,'ice hockey player':3,'dancer':4,'guitarist':5,'fashion designer':4,'physicist':4,'astronomer':4,'architect':4,'photographer':4,'playwright':4,'historian':3,'economist':3,'psychologist':3,'drummer':4,'pianist':4,'football manager':4,'opera singer':3,'DJ':4,'songwriter':4,'record producer':3,'screenwriter':3,"children's author":4,'crime writer':4,'gymnast':4,'cyclist':4,'figure skater':3,'mixed martial artist':3,'chemist':4,'biologist':3,'engineer':3,'doctor':3,'sculptor':3,'cartoonist':3,'lawyer':3,'rugby union player':3,'chess player':3,'snooker player':3,'magician':4,'mountaineer':3,'pilot':3,'spy':3,'monarch':4,'badminton player':3,'violinist':3,'sports commentator':3,'quarterback':4,'saxophonist':3,'bishop':2,'theologian':2,'judge':2,'diplomat':2,'skier':3,'surfer':3,'skateboarder':3,'darts player':3,'motorcycle racer':3,'jockey':3,'computer scientist':3,'bassist':4,'trumpeter':3,'critic':2,'orchestra conductor':3,'voice actor':3}
LAB = {'monarch':'king, queen, emperor or other monarch','politician':'politician','writer':'writer','athlete':'track and field athlete','military leader':'general, admiral or other military leader','TV presenter':'TV presenter','doctor':'doctor or medical researcher','businessperson':'businessperson','dancer':'dancer or choreographer','skier':'skier or snowboarder','rugby union player':'rugby union player','bishop':'bishop, archbishop or cardinal','judge':'judge or legal scholar','chess player':'chess player','jockey':'jockey or horse rider','judoka':'judo, karate or taekwondo fighter','weightlifter':'weightlifter or bodybuilder','designer':'designer','explorer':'explorer or adventurer','teacher':'teacher or educator','cartoonist':'cartoonist or animator','linguist':'linguist','referee':'referee or umpire','Gaelic games player':'Gaelic footballer or hurler'}
CAT = {}
for k in 'actor|voice actor|comedian|film director|screenwriter'.split('|'): CAT[k] = 'film'
for k in 'singer|rapper|opera singer|musician|guitarist|drummer|pianist|violinist|saxophonist|trumpeter|bassist|composer|songwriter|DJ|record producer|orchestra conductor'.split('|'): CAT[k] = 'music'
for k in "playwright|novelist|poet|writer|children's author|crime writer|critic".split('|'): CAT[k] = 'books'
for k in 'scientist|physicist|chemist|mathematician|astronomer|biologist|botanist|geologist|psychologist|computer scientist|inventor|engineer|anthropologist|archaeologist|doctor|sociologist|linguist|astronaut'.split('|'): CAT[k] = 'science'
for k in 'footballer|football manager|cricketer|tennis player|golfer|boxer|basketball player|basketball coach|baseball player|ice hockey player|American football player|quarterback|Australian rules footballer|Gaelic games player|rugby union player|rugby league player|swimmer|athlete|cyclist|racing driver|motorcycle racer|wrestler|mixed martial artist|gymnast|figure skater|skier|speed skater|badminton player|table tennis player|chess player|snooker player|darts player|jockey|volleyball player|field hockey player|rower|sailor|surfer|skateboarder|handball player|squash player|judoka|fencer|weightlifter|referee|water polo player|sports commentator|poker player|diver|lacrosse player|netball player|curler|sport shooter|mountaineer'.split('|'): CAT[k] = 'sport'
for k in 'historian|philosopher|explorer|military leader|spy|monarch'.split('|'): CAT[k] = 'history'
cat = lambda o: CAT.get(o, 'people')
lab = lambda o: LAB.get(o, o)
ADJ = {'US':'American','GB':'British','GB-ENG':'English','GB-SCT':'Scottish','GB-WLS':'Welsh','GB-NIR':'Northern Irish','FR':'French','DE':'German','IT':'Italian','ES':'Spanish','IN':'Indian','CN':'Chinese','JP':'Japanese','AU':'Australian','CA':'Canadian','BR':'Brazilian','MX':'Mexican','RU':'Russian','IE':'Irish','NL':'Dutch','BE':'Belgian','CH':'Swiss','AT':'Austrian','SE':'Swedish','NO':'Norwegian','DK':'Danish','FI':'Finnish','PT':'Portuguese','GR':'Greek','TR':'Turkish','PL':'Polish','EG':'Egyptian','ZA':'South African','NZ':'New Zealand','AR':'Argentine','KR':'South Korean','ID':'Indonesian','TH':'Thai','PH':'Filipino','PK':'Pakistani','NG':'Nigerian','IL':'Israeli','UA':'Ukrainian','VN':'Vietnamese','MY':'Malaysian','CU':'Cuban','JM':'Jamaican','CZ':'Czech','HU':'Hungarian','RO':'Romanian','BG':'Bulgarian','HR':'Croatian','RS':'Serbian','SK':'Slovak','SI':'Slovenian','IS':'Icelandic','EE':'Estonian','LV':'Latvian','LT':'Lithuanian','AL':'Albanian','MA':'Moroccan','DZ':'Algerian','TN':'Tunisian','KE':'Kenyan','ET':'Ethiopian','GH':'Ghanaian','ZW':'Zimbabwean','IR':'Iranian','IQ':'Iraqi','SY':'Syrian','LB':'Lebanese','AF':'Afghan','BD':'Bangladeshi','LK':'Sri Lankan','NP':'Nepalese','TW':'Taiwanese','HK':'Hong Kong','CO':'Colombian','PE':'Peruvian','CL':'Chilean','VE':'Venezuelan','UY':'Uruguayan','PR':'Puerto Rican','KZ':'Kazakh','GE':'Georgian','AM':'Armenian','AZ':'Azerbaijani','SU':'Soviet','WI':'West Indian','AGR':'ancient Greek','ROM':'Roman','DO':'Dominican','TT':'Trinidadian','CY':'Cypriot','BA':'Bosnian','BY':'Belarusian','SN':'Senegalese','CM':'Cameroonian','CI':'Ivorian','EC':'Ecuadorian','MK':'Macedonian','UG':'Ugandan','TZ':'Tanzanian','ZM':'Zambian','LU':'Luxembourgish','MT':'Maltese','PY':'Paraguayan','CR':'Costa Rican','PS':'Palestinian','SG':'Singaporean','MM':'Burmese','ME':'Montenegrin','MN':'Mongolian','UZ':'Uzbek','SA':'Saudi','PA':'Panamanian','BO':'Bolivian','CD':'Congolese','AO':'Angolan','ML':'Malian','QA':'Qatari','KW':'Kuwaiti','AE':'Emirati'}
NF = {'US':5,'GB':5,'IN':5,'GB-ENG':4,'GB-SCT':4,'GB-WLS':3,'GB-NIR':2,'FR':4,'DE':4,'IT':4,'ES':4,'AU':4,'CA':4,'IE':4,'BR':3,'RU':3,'JP':3,'CN':3,'MX':3,'NL':3,'AGR':3,'ROM':3,'JM':3,'PK':3,'ZA':3,'SE':3,'NZ':3,'KR':3,'AR':3,'WI':3,'BE':2,'NG':3,'AT':3,'CH':2,'PL':2,'GR':2,'TR':2,'NO':2,'DK':2,'FI':2,'PT':2,'SU':2,'EG':2,'IL':2,'LK':3,'BD':2,'PH':2,'HU':2,'CZ':2,'IR':2,'CU':2}
top = lambda ids, k=20: sum(P[i][3] for i in ids[:k]) / min(k, max(1, len(ids[:k])))
# ---------- occupation ----------
F = Family('people-occupation')
ORD = sorted(OCC, key=lambda o: (-OQ.get(o, 1), -len(OCC[o])))
for o in ORD:
    ids = OCC[o]; q = OQ.get(o, 2)
    F.add(f'person|occ={o}', f'Name {an(("famous " if q >= 4 else "") + lab(o))}', cat(o), 'person.occupation', q, ent(PR(ids), k=5000), alt=[f'Name {an(lab(o))}, living or dead'], maxn=5000)
    fe = [i for i in ids if P[i][4] == 'F']
    if o not in ('netball player',) and len(fe) >= 25: F.add(f'person|occ={o}|sex=F', f"Name a woman who is or was {an(lab(o))}" if o not in ('actor','model') else f"Name {'an actress' if o == 'actor' else 'a female model'}", cat(o), 'person.woman', max(1, q - (0 if q >= 5 else 1)), ent(PR(fe)))
F.write()
# ---------- occupation x nationality ----------
F = Family('people-country'); rows = []
for (o, n), ids in ON.items():
    if n not in ADJ or len(ids) < 20 or o in ('artist',) and 0: continue
    q = min(OQ.get(o, 2), NF.get(n, 1) + (1 if OQ.get(o, 2) >= 5 and NF.get(n, 1) >= 3 else 0))
    if NF.get(n, 1) <= 2: q = min(q, NF.get(n, 1) if OQ.get(o, 2) >= 4 else 1)
    rows.append((q, top(ids), o, n, ids))
rows.sort(key=lambda r: (-r[0], -r[1]))
for q, s, o, n, ids in rows[:1290]:
    F.add(f'person|occ={o}|nat={n}', f'Name {an(ADJ[n] + " " + lab(o))}', cat(o), 'person.occ.nat', q, ent(PR(ids)), alt=[f'Name {an(lab(o))} from {cname(cs, n)}'] if n in cs else [])
F.write()
# ---------- nationality ----------
F = Family('people-nation')
for n, ids in sorted(NAT.items(), key=lambda kv: -NF.get(kv[0], 1)):
    if n not in ADJ: continue
    q = NF.get(n, 1)
    where = cname(cs, n) if n in cs else {'GB-ENG':'England','GB-SCT':'Scotland','GB-WLS':'Wales','GB-NIR':'Northern Ireland','SU':'the Soviet Union','AGR':'ancient Greece','ROM':'ancient Rome','WI':None}.get(n)
    if where is None: continue
    F.add(f'person|nat={n}', f'Name a famous person from {where}', 'people', 'person.nation', q, ent(PR(ids), k=4000), alt=[f'Name {an("famous " + ADJ[n])} person'])
    fe = [i for i in ids if P[i][4] == 'F']
    F.add(f'person|nat={n}|sex=F', f'Name a famous woman from {where}', 'people', 'person.nation.woman', max(1, q - 1), ent(PR(fe)))
    for a, b, t in [(1500,1599,'1500s'),(1600,1699,'1600s'),(1700,1799,'1700s'),(1800,1899,'1800s'),(1900,1949,'first half of the 1900s'),(1950,1979,'1950s, 60s or 70s'),(1980,2010,'1980s or later')]:
        xs = [i for i in ids if P[i][5] and a <= P[i][5] <= b]
        if q >= 2 and len(xs) >= 25 and len(xs) < .68 * len(ids): F.add(f'person|nat={n}|born={a}-{b}', f'Name a famous person from {where} born in the {t}', 'people', 'person.nation.era', max(1, q - 1 if a >= 1800 else q - 2), ent(PR(xs)))
F.write()
# ---------- names ----------
F = Family('people-names'); FN = collections.defaultdict(list); SN = collections.defaultdict(list); INI = collections.defaultdict(list); FNO = collections.defaultdict(list)
TITLES = {'Pope','Saint','King','Queen','Prince','Princess','Sir','Lord','Lady','Emperor','Dr.','Dr','Baron','Count','Duke','Abu','Ibn','Al','El','De','Van','Le','La','Mohammad'} - {'Prince','Mohammad'}
ROY = re.compile(r' (I|II|III|IV|V|VI|VII|VIII|IX|X|XI|XII|XIII|XIV|XV|XVI) ?|, |\bof\b')
for i, r in enumerate(P):
    n = SUF.sub('', r[1]); w = n.split()
    if len(w) < 2: continue
    if ROY.search(r[1] + ' ') and not SUF.search(r[1]):
        if w[0] not in TITLES and w[0].isalpha(): FN[ud(w[0])].append(i)
        continue
    if w[0] in TITLES: continue
    if len(w[0]) >= 2 and re.match(r'^[^\W\d]+$', w[0]) and w[0] not in EA_SUR:
        FN[ud(w[0])].append(i)
        for o in r[10]: FNO[(ud(w[0]), o)].append(i)
    if w[0] in EA_SUR and len(w) <= 3 and any(x in ('CN','KR','TW','HK','VN','KP','SG') for x in r[9]): SN[ud(w[0])].append(i)
    else: SN[ud(w[-1])].append(i)
    a, b = ud(w[0])[:1].upper(), ud(w[-1])[:1].upper()
    if a.isalpha() and b.isalpha() and not (w[0] in EA_SUR and any(x in ('CN','KR','TW','HK','VN','KP') for x in r[9])): INI[a + b].append(i)
fk = sorted(FN, key=lambda n: -(top(FN[n], 30) + 1.4 * math.log2(len(FN[n])) if len(FN[n]) >= 25 else 0))
for rk, n in enumerate(fk[:640]):
    if len(FN[n]) < 25: break
    F.add(f'person|first={n}', f'Name a famous person called {n}', 'people', 'person.firstname', 5 if rk < 130 else 4 if rk < 330 else 3 if rk < 520 else 2, ent(PR(FN[n])), alt=[f'Name someone famous whose first name is {n}'])
sk = sorted(SN, key=lambda n: -(top(SN[n], 25) + 1.2 * math.log2(len(SN[n])) if len(SN[n]) >= 20 and len(n) > 1 else 0))
for rk, n in enumerate(sk[:560]):
    if len(SN[n]) < 20 or n in ('II','Jr'): continue
    e = ent(PR(SN[n])); 
    for x in e: x[1] = [a for a in x[1] if fold(a) != fold(n)]
    F.add(f'person|last={n}', f'Name a famous person with the surname {n}', 'people', 'person.surname', 5 if rk < 60 else 4 if rk < 200 else 3 if rk < 400 else 2, e, alt=[f'Name a famous {n} (surname)'])
F.write()
F = Family('people-initials')
for n, ids in sorted(INI.items(), key=lambda kv: -top(kv[1], 30)):
    if len(ids) < 30: continue
    s = top(ids, 30); F.add(f'person|initials={n}', f'Name a famous person with the initials {n[0]}.{n[1]}.', 'people', 'person.initials', 5 if len(ids) > 900 else 4 if len(ids) > 250 else 3 if len(ids) > 80 else 2, ent(PR(ids)), alt=[f'Name someone famous whose initials are {n}'])
rows = []
for (n, o), ids in FNO.items():
    if len(ids) >= 20 and OQ.get(o, 2) >= 3 and len(ids) < .68 * len(FN[n]): rows.append((OQ.get(o, 2), top(ids), n, o, ids))
rows.sort(key=lambda r: -(r[0] * 1.2 + r[1]))
for q, s, n, o, ids in rows[:700]:
    F.add(f'person|first={n}|occ={o}', f'Name {an(lab(o))} called {n}', cat(o), 'person.firstname.occ', min(q, 4), ent(PR(ids)), alt=[f'Name {an(lab(o))} whose first name is {n}'])
F.write()
# ---------- dates ----------
F = Family('people-dates'); BY = collections.defaultdict(list); DY = collections.defaultdict(list); BD = collections.defaultdict(list); BDEC = collections.defaultdict(list); BMON = collections.defaultdict(list)
for i, r in enumerate(P):
    if r[5]: BY[r[5]].append(i)
    if r[8]: DY[r[8]].append(i)
    if r[6]: BD[(r[6], r[7])].append(i); BMON[r[6]].append(i)
    if r[5] and r[5] >= 1500:
        for o in r[10]: BDEC[(o, r[5] // 10 * 10)].append(i)
for y in range(2005, 1849, -1):
    if len(BY[y]) >= 25: F.add(f'person|born={y}', f'Name a famous person born in {y}', 'people', 'person.birthyear', 4 if 1940 <= y <= 1999 else 3 if y >= 1900 else 2, ent(PR(BY[y])))
for y in range(2017, 1849, -1):
    if len(DY[y]) >= 25: F.add(f'person|died={y}', f'Name a famous person who died in {y}', 'people', 'person.deathyear', 3 if y >= 1977 or y in (1945, 1963, 1968) else 2 if y >= 1900 else 1, ent(PR(DY[y])))
MN = list(calendar.month_name)
for (m, dd), ids in sorted(BD.items()):
    if 1 <= dd <= 31 and len(ids) >= 25: F.add(f'person|birthday={m:02d}-{dd:02d}', f'Name a famous person born on {dd} {MN[m]}' + (' (Christmas Day)' if (m, dd) == (12, 25) else ''), 'people', 'person.birthday', 3 if (m, dd) in ((12,25),(1,1),(2,14),(10,31),(2,29),(7,4),(8,15),(1,26),(4,1)) else 2, ent(PR(ids)), alt=[f'Name a famous person whose birthday is {MN[m]} {dd}'])
for m, ids in BMON.items(): F.add(f'person|birthmonth={m}', f'Name a famous person born in the month of {MN[m]}', 'people', 'person.birthmonth', 4, ent(PR(ids), k=4000))
F.write()
F = Family('people-era')
rows = []
for (o, d), ids in BDEC.items():
    if d >= 1850 and len(ids) >= 25 and OQ.get(o, 2) >= 3 and len(ids) < .68 * len(OCC[o]):
        q = OQ[o] - (1 if d < 1990 else 0) - (1 if d < 1940 else 0) - (1 if d < 1900 else 0)
        rows.append((max(1, min(4, q)), top(ids), o, d, ids))
rows.sort(key=lambda r: (-r[0], -r[1]))
for q, s, o, d, ids in rows[:620]: F.add(f'person|occ={o}|bdec={d}', f'Name {an(lab(o))} born in the {d}s', cat(o), 'person.occ.decade', q, ent(PR(ids)))
CENT = collections.defaultdict(list)
for i, r in enumerate(P):
    if r[5]:
        c = (r[5] // 100) * 100
        for o in r[10]: CENT[(o, c)].append(i)
        CENT[('*', c)].append(i)
for (o, c), ids in sorted(CENT.items(), key=lambda kv: -top(kv[1])):
    if o == '*':
        if c < 1900 and len(ids) >= 20: F.add(f'person|born={c}c', f'Name a famous person born in the {c}s' if c >= 1000 else f'Name a famous person born in the {c//100+1}{ {1:"st",2:"nd",3:"rd"}.get(c//100+1 if c//100+1 < 4 else 0,"th")} century AD' if c >= 0 else f'Name a famous person born in the {-(c//100)}{ {1:"st",2:"nd",3:"rd"}.get(-(c//100) if -(c//100) < 4 else 0,"th")} century BC', 'history', 'person.century', 4 if c >= 1500 else 3 if c >= 1000 or c < 0 else 2, ent(PR(ids)))
    elif 1000 <= c <= 1800 and len(ids) >= 20 and OQ.get(o, 2) >= 3 and len(ids) < .68 * len(OCC[o]):
        F.add(f'person|occ={o}|bcent={c}', f'Name {an(lab(o))} born in the {c}s (any year from {c} to {c+99})', cat(o), 'person.occ.century', max(1, OQ[o] - (1 if c >= 1600 else 2) - 1), ent(PR(ids)))
F.write()
# ---------- surname letter x occupation ----------
F = Family('people-letter')
for o in ['actor','singer','footballer','politician','writer','scientist','painter','cricketer','musician','comedian','film director','tennis player','rapper','composer','boxer','basketball player','athlete','philosopher','businessperson','TV presenter']:
    L = collections.defaultdict(list)
    for i in OCC[o]:
        w = SUF.sub('', P[i][1]).split()
        s = w[-1] if not (w[0] in EA_SUR and len(w) <= 3) else w[0]
        L[ud(s)[:1].upper()].append(i)
    for l in LETTERS:
        if len(L[l]) >= 30: F.add(f'person|occ={o}|sur={l}', f'Name {an(lab(o))} whose surname begins with {l}', cat(o), 'person.occ.letter', min(4, OQ[o]) - (l in 'QXUYZIOEVJN'), ent(PR(L[l])))
one = [i for i, r in enumerate(P) if ' ' not in r[1] and len(r[1]) > 2]
F.add('person|mononym', 'Name someone famous who is known by just one name', 'people', 'person.special', 5, ent(PR(one)))
dd = collections.defaultdict(list)
for i, r in enumerate(P):
    w = r[1].split()
    if len(w) >= 2 and ud(w[0])[:1].upper() == ud(w[-1])[:1].upper() and not ROY.search(r[1]): dd['same'].append(i)
    if re.match(r'(Sir) ', r[14]) : dd['sir'].append(i)
    if re.match(r'(Dame) ', r[14]): dd['dame'].append(i)
    if r[1].startswith('Pope '): dd['pope'].append(i)
    if r[1].startswith('Saint '): dd['saint'].append(i)
    if len(w) == 2 and len(w[0]) == len(w[1]) and w[0].isalpha() and w[1].isalpha(): dd['eqlen'].append(i)
    if len(w) >= 3 and re.match(r'^[A-Z]\.$', w[1]): dd['midinit'].append(i)
    if re.match(r'^[A-Z]\. ?[A-Z]\.', r[1]): dd['twoinit'].append(i)
    if re.search(r'"', r[14]): dd['nick'].append(i)
    if r[5] and r[8] and r[5] > 0 and r[8] - r[5] >= 101: dd['cent'].append(i)
    if r[5] and r[8] and r[8] - r[5] <= 27 and r[5] > 1500: dd['young'].append(i)
for k, p, q, c in [('same','Name a famous person whose first name and surname start with the same letter',5,'people'),('sir','Name a man who has been knighted (a "Sir")',4,'people'),('dame','Name a woman who is or was a Dame',3,'people'),('pope','Name a pope',4,'history'),('saint','Name a saint',4,'history'),('eqlen','Name a famous person whose first name and surname are equally long',3,'people'),('midinit','Name a famous person usually written with a middle initial, like John F. Kennedy',4,'people'),('twoinit','Name a famous person known by two initials and a surname, like C. S. Lewis',4,'people'),('cent','Name a famous person who lived past the age of 100',3,'people'),('young','Name a famous person who died aged 27 or younger',4,'people')]:
    F.add(f'person|special={k}', p, c, 'person.special', q, ent(PR(dd[k])))
F.write()
