"""Turns Wikipedia lead sentences (CC BY-SA 3.0) into structured people: name, fame, sex, birth/death, nationality, occupations, birthplace."""
import re, math, os, sys, pickle, collections
from common import *
POP = {}
pp = WIKI + '/pop.tsv'
if os.path.exists(pp):
    for l in open(pp, encoding='utf8', errors='replace'):
        t = l.rstrip('\n').split('\t')
        if len(t) >= 4:
            try: POP[t[0]] = int(t[3])
            except ValueError: pass
print('pop', len(POP), flush=True)
DEM = {}
def d(code, *names):
    for n in names: DEM[n] = code
d('US','American','African-American','African American','Cuban-American'); d('GB','British','English','Scottish','Welsh','Northern Irish','Cornish'); d('GB-ENG','English'); d('GB-SCT','Scottish'); d('GB-WLS','Welsh'); d('GB-NIR','Northern Irish')
for c, ns in {'FR':'French','DE':'German','IT':'Italian','ES':'Spanish','IN':'Indian','CN':'Chinese','JP':'Japanese','AU':'Australian','CA':'Canadian','BR':'Brazilian','MX':'Mexican','RU':'Russian','IE':'Irish','NL':'Dutch','BE':'Belgian|Flemish','CH':'Swiss','AT':'Austrian','SE':'Swedish','NO':'Norwegian','DK':'Danish','FI':'Finnish','PT':'Portuguese','GR':'Greek','TR':'Turkish|Ottoman','PL':'Polish','EG':'Egyptian','ZA':'South African','NZ':'New Zealand','AR':'Argentine|Argentinian|Argentinean','KR':'South Korean|Korean','KP':'North Korean','ID':'Indonesian','TH':'Thai','PH':'Filipino|Filipina|Philippine','PK':'Pakistani','NG':'Nigerian','IL':'Israeli','SA':'Saudi|Saudi Arabian','AE':'Emirati','UA':'Ukrainian','VN':'Vietnamese','MY':'Malaysian','SG':'Singaporean','CU':'Cuban','JM':'Jamaican','CZ':'Czech|Bohemian|Moravian','HU':'Hungarian','RO':'Romanian|Moldavian','BG':'Bulgarian','HR':'Croatian|Croat','RS':'Serbian|Serb','SK':'Slovak|Slovakian','SI':'Slovenian|Slovene','IS':'Icelandic','LU':'Luxembourgish|Luxembourgian','EE':'Estonian','LV':'Latvian','LT':'Lithuanian','BY':'Belarusian|Belarusian','AL':'Albanian','MT':'Maltese','CY':'Cypriot|Greek Cypriot|Turkish Cypriot','MA':'Moroccan','DZ':'Algerian','TN':'Tunisian','KE':'Kenyan','ET':'Ethiopian','GH':'Ghanaian','TZ':'Tanzanian','UG':'Ugandan','ZW':'Zimbabwean','IR':'Iranian|Persian','IQ':'Iraqi','SY':'Syrian','LB':'Lebanese','JO':'Jordanian','KW':'Kuwaiti','QA':'Qatari','BH':'Bahraini','OM':'Omani','AF':'Afghan','BD':'Bangladeshi','LK':'Sri Lankan','NP':'Nepalese|Nepali','MM':'Burmese','KH':'Cambodian','TW':'Taiwanese','HK':'Hong Kong','CO':'Colombian','PE':'Peruvian','CL':'Chilean','VE':'Venezuelan','EC':'Ecuadorian','BO':'Bolivian','UY':'Uruguayan','PY':'Paraguayan','PA':'Panamanian','CR':'Costa Rican','GT':'Guatemalan','DO':'Dominican Republic|Dominican','PR':'Puerto Rican','HT':'Haitian','KZ':'Kazakhstani|Kazakh','GE':'Georgian','AM':'Armenian','AZ':'Azerbaijani|Azeri','UZ':'Uzbek|Uzbekistani','MN':'Mongolian','SN':'Senegalese','CI':'Ivorian','CD':'Congolese','CM':'Cameroonian','ZM':'Zambian','MZ':'Mozambican','AO':'Angolan','MG':'Malagasy','SD':'Sudanese','LY':'Libyan','BA':'Bosnian|Bosnia and Herzegovina|Bosnian-Herzegovinian','MK':'Macedonian','ME':'Montenegrin','MD':'Moldovan','TT':'Trinidadian|Trinidad and Tobago','BB':'Barbadian','FJ':'Fijian','WS':'Samoan','TO':'Tongan','PG':'Papua New Guinean','SO':'Somali','RW':'Rwandan','NA':'Namibian','BW':'Botswana|Botswanan','ML':'Malian','GN':'Guinean','SL':'Sierra Leonean','LR':'Liberian','GM':'Gambian','TG':'Togolese','BJ':'Beninese','BF':'Burkinabé|Burkinabe','NE':'Nigerien','HN':'Honduran','SV':'Salvadoran','NI':'Nicaraguan','GY':'Guyanese','SR':'Surinamese','BS':'Bahamian','YE':'Yemeni','PS':'Palestinian','SU':'Soviet','XK':'Kosovan','CV':'Cape Verdean','WI':'West Indian','ROM':'Roman|Ancient Roman','AGR':'Ancient Greek','LA':'Laotian|Lao','MV':'Maldivian','LI':'Liechtenstein','MC':'Monegasque','AD':'Andorran','GA':'Gabonese'}.items():
    d(c, *ns.split('|'))
NATRE = re.compile(r'(?<![\w-])(' + '|'.join(sorted(map(re.escape, DEM), key=len, reverse=True)) + r')(?![\w])(-born)?')
O = collections.OrderedDict()
def o(k, rx): O[k] = rx
o('actor', r'actor|actress'); o('voice actor', r'voice actor|voice actress|seiyū'); o('singer', r'singer|vocalist|singer-songwriter|chanteuse|crooner'); o('rapper', r'rapper|hip hop artist|emcee'); o('opera singer', r'opera singer|operatic \w+|soprano|mezzo-soprano|tenor|baritone|contralto|bass-baritone|countertenor'); o('musician', r'musician|multi-instrumentalist|instrumentalist|guitarist|drummer|pianist|bassist|violinist|saxophonist|trumpeter|cellist|keyboardist|percussionist|flautist|flutist|organist|harpist|clarinetist|clarinettist|trombonist|sitarist|bandleader')
o('guitarist', r'guitarist'); o('drummer', r'drummer'); o('pianist', r'pianist'); o('violinist', r'violinist'); o('saxophonist', r'saxophonist'); o('trumpeter', r'trumpeter'); o('bassist', r'bassist|bass player'); o('composer', r'composer'); o('songwriter', r'songwriter|lyricist'); o('DJ', r'DJ|disc jockey'); o('record producer', r'record producer|music producer'); o('orchestra conductor', r'(?:music |orchestral |orchestra |choral )?conductor')
o('comedian', r'comedian|comedienne|comic|stand-up comedian|humorist|satirist'); o('film director', r'film director|filmmaker|film-maker|movie director|film and television director|director and screenwriter|documentary filmmaker'); o('screenwriter', r'screenwriter|scriptwriter|screen writer'); o('playwright', r'playwright|dramatist'); o('novelist', r'novelist'); o('poet', r'poet|poetess'); o('writer', r'writer|author|novelist|essayist|playwright|poet|short story writer'); o("children's author", r"children's author|children's writer|children's book author|author of children's books|writer of children's books|children's novelist"); o('crime writer', r'crime writer|crime novelist|mystery writer|crime fiction writer|thriller writer'); o('journalist', r'journalist|reporter|columnist|correspondent'); o('historian', r'historian'); o('philosopher', r'philosopher'); o('economist', r'economist'); o('critic', r'literary critic|film critic|art critic|music critic|critic')
o('scientist', r'scientist|physicist|chemist|biologist|astronomer|botanist|geologist|biochemist|zoologist|astrophysicist|naturalist|geneticist|ecologist|physiologist|microbiologist|neuroscientist|palaeontologist|paleontologist|entomologist|climatologist|meteorologist|immunologist'); o('physicist', r'physicist'); o('chemist', r'chemist|biochemist'); o('mathematician', r'mathematician'); o('astronomer', r'astronomer|astrophysicist'); o('biologist', r'biologist|zoologist|geneticist|naturalist|microbiologist|evolutionary biologist'); o('botanist', r'botanist'); o('geologist', r'geologist'); o('psychologist', r'psychologist|psychoanalyst|psychiatrist|psychotherapist'); o('computer scientist', r'computer scientist|computer programmer|programmer|software engineer|software developer'); o('inventor', r'inventor'); o('engineer', r'engineer'); o('anthropologist', r'anthropologist'); o('archaeologist', r'archaeologist|archeologist|Egyptologist'); o('doctor', r'physician|surgeon|medical doctor|neurologist|neurosurgeon|pathologist|cardiologist|psychiatrist|doctor'); o('sociologist', r'sociologist'); o('linguist', r'linguist|philologist|lexicographer')
o('painter', r'painter|portraitist|miniaturist|watercolourist|watercolorist'); o('sculptor', r'sculptor|sculptress'); o('architect', r'architect'); o('photographer', r'photographer|photojournalist'); o('cartoonist', r'cartoonist|comics artist|comic book artist|caricaturist|comic strip artist|manga artist|mangaka|animator'); o('illustrator', r'illustrator'); o('artist', r'artist|visual artist|conceptual artist|painter|sculptor|printmaker|engraver'); o('fashion designer', r'fashion designer|couturier'); o('designer', r'graphic designer|industrial designer|interior designer|typeface designer|product designer|designer')
o('model', r'model|supermodel|fashion model|beauty queen|beauty pageant titleholder'); o('TV presenter', r'television presenter|TV presenter|television host|TV host|talk show host|game show host|broadcaster|television personality|presenter|newsreader|news anchor|newscaster|television journalist'); o('radio presenter', r'radio presenter|radio host|radio personality|radio broadcaster'); o('chef', r'chef|restaurateur|cookery writer|celebrity chef|baker'); o('dancer', r'dancer|ballerina|ballet dancer|choreographer'); o('magician', r'magician|illusionist|escapologist|escape artist')
o('politician', r'politician|statesman|stateswoman|Member of Parliament|member of parliament|senator|congressman|congresswoman|legislator'); o('lawyer', r'lawyer|attorney|barrister|solicitor|jurist|advocate'); o('judge', r'judge|jurist'); o('diplomat', r'diplomat|ambassador'); o('activist', r'activist|suffragette|suffragist|abolitionist|campaigner|civil rights leader|human rights activist|environmentalist|feminist'); o('military leader', r'general|admiral|field marshal|military leader|military commander|army officer|naval officer|military officer|Army officer|Navy officer|warlord|samurai'); o('explorer', r'explorer|mountaineer|navigator|conquistador|adventurer'); o('mountaineer', r'mountaineer|climber|rock climber|alpinist'); o('astronaut', r'astronaut|cosmonaut'); o('pilot', r'aviator|aviatrix|test pilot|fighter pilot|flying ace|pilot|fighter ace|aviation pioneer'); o('businessperson', r'businessman|businesswoman|entrepreneur|business magnate|industrialist|businessperson|business executive|investor|philanthropist|financier|media mogul|banker'); o('spy', r'spy|double agent|intelligence officer|intelligence agent|secret agent')
o('bishop', r'bishop|archbishop|cardinal|prelate'); o('theologian', r'theologian'); o('missionary', r'missionary'); o('rabbi', r'rabbi'); o('librarian', r'librarian'); o('teacher', r'teacher|educator|schoolteacher|headmaster')
o('footballer', r'(?:professional |association |former )*(?<!American )(?<!Canadian )(?<!Australian rules )(?<!Gaelic )(?<!rugby league )(?<!rugby union )(?<!college )(?<!rules )(?:footballer|association football player|soccer player|football player|football goalkeeper|football midfielder|football striker|football defender|football forward|football winger|professional soccer player|soccer midfielder|soccer defender|soccer forward|soccer goalkeeper)'); o('football manager', r'football manager|football coach|soccer coach|football manager|association football manager|football trainer'); o('cricketer', r'cricketer|cricket player|cricket captain'); o('tennis player', r'tennis player|tennis pro|tennis champion'); o('golfer', r'golfer|golf player'); o('boxer', r'boxer|pugilist'); o('basketball player', r'basketball player|basketball forward|basketball guard|basketball center'); o('basketball coach', r'basketball coach'); o('baseball player', r'baseball player|(?:baseball )?(?:pitcher|outfielder|infielder|shortstop|second baseman|first baseman|third baseman)|baseball \w+'); o('ice hockey player', r'ice hockey (?:player|defenceman|defenseman|goaltender|forward|centre|center|winger|left winger|right winger)'); o('American football player', r'American football \w+(?: \w+)?|quarterback|linebacker|wide receiver|running back|cornerback|defensive end|defensive tackle|defensive back|offensive tackle|offensive guard|offensive lineman|defensive lineman|tight end|placekicker|punter|NFL player|safety'); o('quarterback', r'quarterback'); o('Australian rules footballer', r'Australian rules football(?:er| player)|Australian rules footballer|Australian football league player'); o('Gaelic games player', r'Gaelic footballer|hurler|camogie player|hurling manager|Gaelic football\w*'); o('rugby union player', r'rugby union (?:player|footballer|international|wing|fullback|flanker|prop|hooker|lock|centre|scrum-half|fly-half|number eight|coach)|rugby player|rugby footballer'); o('rugby league player', r'rugby league (?:player|footballer|international|coach|\w+)')
o('swimmer', r'swimmer'); o('athlete', r'sprinter|long-distance runner|middle-distance runner|middle distance runner|long distance runner|marathon runner|track and field athlete|hurdler|high jumper|long jumper|triple jumper|pole vaulter|javelin thrower|discus thrower|shot putter|hammer thrower|decathlete|heptathlete|runner|race walker|athlete|track and field sprinter'); o('cyclist', r'cyclist|cycle racer|bicycle racer|mountain biker|BMX rider'); o('racing driver', r'racing driver|race car driver|racecar driver|auto racing driver|rally driver|racing car driver|stock car racing driver|Formula One driver|NASCAR driver'); o('motorcycle racer', r'motorcycle racer|motorcycle road racer|motorcycle rider|motocross rider|speedway rider'); o('wrestler', r'professional wrestler|wrestler|sumo wrestler|luchador'); o('mixed martial artist', r'mixed martial artist|MMA fighter|martial artist|kickboxer'); o('gymnast', r'gymnast'); o('figure skater', r'figure skater|ice dancer|pair skater'); o('skier', r'alpine skier|cross-country skier|cross country skier|skier|freestyle skier|ski jumper|biathlete|ski racer|snowboarder'); o('speed skater', r'speed skater'); o('badminton player', r'badminton player'); o('table tennis player', r'table tennis player'); o('chess player', r'chess (?:player|master|grandmaster|champion)|chess International Master|Grandmaster|grandmaster'); o('snooker player', r'snooker player|pool player|billiards player'); o('darts player', r'darts player'); o('jockey', r'jockey|horse trainer|racehorse trainer|equestrian|show jumper|dressage rider'); o('volleyball player', r'volleyball player'); o('field hockey player', r'field hockey player'); o('rower', r'rower'); o('sailor', r'sailor|yachtsman|yachtswoman'); o('surfer', r'surfer'); o('skateboarder', r'skateboarder'); o('handball player', r'handball player|team handball player|handballer'); o('squash player', r'squash player'); o('judoka', r'judoka|taekwondo practitioner|karateka'); o('fencer', r'fencer'); o('weightlifter', r'weightlifter|powerlifter|strongman|bodybuilder'); o('referee', r'referee|umpire'); o('water polo player', r'water polo player'); o('sports commentator', r'sports commentator|sportscaster|sports broadcaster|commentator|sports journalist'); o('poker player', r'poker player'); o('diver', r'diver'); o('lacrosse player', r'lacrosse player'); o('netball player', r'netball player|netballer'); o('curler', r'curler'); o('sport shooter', r'sport shooter|sports shooter')
ORE = [(k, re.compile(r'(?<![\w-])(?:' + rx + r')(?![\w])')) for k, rx in O.items()]
ALLRX = re.compile(r'(?<![\w-])(?:' + '|'.join(rx for rx in O.values()) + r')(?![\w])')
MON = {m: i + 1 for i, m in enumerate('January February March April May June July August September October November December'.split())}
MRE = '|'.join(MON)
DATE1 = re.compile(r'(\d{1,2})(?:st|nd|rd|th)? (' + MRE + r'),? (\d{3,4})'); DATE2 = re.compile(r'(' + MRE + r') (\d{1,2}),? (\d{3,4})')
YR = re.compile(r'(?<!\d)(\d{3,4})(?!\d)')
VERB = re.compile(r"\b(?:is|was|were|are)\b (?:currently |now |formerly |considered |a former |the former )*(?:both |also |an? |the |one of (?:the|[A-Z]\w+'s) )?")
STOP = re.compile(r" who |, who |\bwho\b|\bbest known\b|\bbetter known\b|\bknown (?:as|for)\b|\bwhose\b|\bwhich\b|\bthat\b|\b(?:wife|son|daughter|husband|brother|sister|mother|father|widow|grandson|nephew|cousin|friend|assistant|patron|mistress|consort|student|pupil) (?:of|to)\b|;|\bnoted for\b|\bfamous for\b|\bwho\b|\bwhere\b|\bserved\b|\bwon\b|\bplayed\b|\bfrom \d")
BADP = re.compile(r'pornograph|porn star|adult film|serial killer|murderer|rapist|sex offender|child molest|terrorist|paedophil|pedophil|mass murder|spree killer|convicted|kidnap|hanged for|executed for', re.I)
def parse(line, birth):
    t = line.rstrip('\n').split('\t')
    if len(t) < 5: return None
    title, b, g, bolds, lead = t[0], int(t[1]), t[2], t[3], t[4]
    name = re.sub(r' \([^)]*\)$', '', title)
    if re.search(r'\d| and | & |murder|Murder|death of|Death of|family|Family|brothers|Brothers|sisters', name): return None
    if BADP.search(lead[:420]): return None
    m = POP.get(title, 0)
    if POP:
        if m < 2 and b < 3000: return None
    elif b < 3500: return None
    p = lead.find('(')
    par, rest = '', lead
    if 0 <= p < 200:
        dep = 0
        for i in range(p, min(len(lead), p + 330)):
            c = lead[i]
            if c == '(': dep += 1
            elif c == ')':
                dep -= 1
                if dep == 0: par = lead[p + 1:i]; rest = lead[:p] + ' ' + lead[i + 1:]; break
    v = VERB.search(rest, min(len(rest), max(0, 3)))
    if not v: return None
    pred = rest[v.end():v.end() + 330]
    e = re.search(r'(?<![A-Z])(?<!Jr)(?<!Sr)(?<!St)\.\s+[A-Z]', pred)
    if e: pred = pred[:e.start()]
    s = STOP.search(pred)
    core = pred[:s.start()] if s and s.start() > 3 else pred
    by = bm = bd = dy = None
    bc = 'BC' in par
    d1 = [(x.start(), int(x.group(3)), MON[x.group(2)], int(x.group(1))) for x in DATE1.finditer(par)] + [(x.start(), int(x.group(3)), MON[x.group(1)], int(x.group(2))) for x in DATE2.finditer(par)]
    d1.sort(); ys = [(x.start(), int(x.group(1))) for x in YR.finditer(par)]
    born = par.find('born'); dash = max(par.find('–'), par.find(' - '), par.find('—'))
    if ys:
        if born >= 0 or (dash < 0 and 'died' not in par and 'd.' not in par): by = ys[0][1]; dy = None
        if dash >= 0 and not re.search(r'born[^–]*$', par[:dash]) or dash >= 0 and re.search(r'\d', par[dash:]) and born < 0:
            left = [y for q, y in ys if q < dash]; right = [y for q, y in ys if q > dash]
            by = left[-1] if left else None; dy = right[0] if right else None
        if d1 and by and d1[0][1] == by: bm, bd = d1[0][2], d1[0][3]
        if by and by > 2016: by = None
        if by and dy and not bc and not (0 < dy - by < 112): by = dy = None; bm = bd = None
        if bc: by = -by if by else None; dy = -dy if dy else None; bm = bd = None
    nats = []
    fo = ALLRX.search(core); lim = fo.start() if fo else 60
    for x in NATRE.finditer(core[:max(lim, 1) + 1] if fo else core[:70]):
        if x.group(2): continue
        c = DEM[x.group(1)]
        if c not in nats: nats.append(c)
        if x.group(1) in ('English','Scottish','Welsh','Northern Irish') and 'GB' not in nats: nats.append('GB')
    occ = [k for k, rx in ORE if rx.search(core)]
    if 'footballer' in occ and any(k in occ for k in ('American football player', 'Australian rules footballer', 'Gaelic games player', 'rugby union player', 'rugby league player')): occ.remove('footballer')
    if 'footballer' in occ and 'US' in nats and 'soccer' not in lead[:400] and 'association' not in lead[:400]: occ.remove('footballer'); occ.append('American football player') if 'National Football League' in lead or 'NFL' in lead else None
    if 'baseball player' in occ and not re.search(r'baseball|Major League|MLB', lead[:420], re.I): occ.remove('baseball player')
    if 'American football player' in occ and not re.search(r'NFL|National Football League|American football|college football|quarterback|Canadian', lead[:420]): occ.remove('American football player')
    if 'judge' in occ and 'referee' in core: occ.remove('judge')
    if 'pilot' in occ and 'racing' in core: occ.remove('pilot')
    if 'engineer' in occ and re.search(r'(sound|recording|audio|mixing|mastering) engineer', core): occ.remove('engineer')
    if 'artist' in occ and re.search(r'(martial|recording|makeup|make-up|hip hop|country|music|R&B|solo|reggae|soul|pop|trapeze) artist', core) and not re.search(r'painter|sculptor|visual', core): occ.remove('artist')
    if 'military leader' in occ and re.search(r'(attorney|governor|solicitor|postmaster|surgeon|director|secretary|consul)[- ]general|general (manager|secretary|election|practitioner|counsel)', core, re.I): occ.remove('military leader')
    if 'designer' in occ and re.search(r'(game|video game|software) designer', core): pass
    al = []
    for x in (bolds.split('|') if bolds else []):
        x = re.sub(r'\s+', ' ', x).strip(' ,"')
        if x and is_latin(x) and 3 < len(x) < 48 and fold(x) != fold(name) and x[0].isupper(): al.append(x)
    al = [x for x in al if ' ' in x or len(x) > 4]
    if len(bolds.split('|')) > 1 and all(' ' not in x for x in bolds.split('|')[:3]): al = []   # name split into pieces
    F = 1.25 * math.log2(1 + m) + 1.0 * math.log2(max(b, 500) / 1000 + .5) if POP else 2.2 * math.log2(b / 1000)
    return (title, name, al, round(F, 3), g, by, bm, bd, dy, nats, occ, birth.get(title, ''), core[:120], par[:60], lead[:40])
if __name__ == '__main__':
    birth = {}
    for l in open(WIKI + '/born.tsv', encoding='utf8', errors='replace'):
        t = l.rstrip('\n').split('\t')
        if len(t) == 2: birth[t[0]] = t[1]
    out = []; n = 0
    for l in open(SRC + '/wiki/persons.tsv', encoding='utf8', errors='replace'):
        n += 1
        try: r = parse(l, birth)
        except Exception as ex: r = None; print('ERR', ex, l[:80]) if n < 2000 else None
        if r: out.append(r)
    out.sort(key=lambda r: -r[3])
    pickle.dump(out, open(SRC + '/people.pkl', 'wb'), protocol=4)
    with open(SRC + '/person_fame.tsv', 'w') as f:
        for r in out: f.write(f"{r[1]}\t{r[3]}\t{'|'.join(r[2])}\n")
    print(len(out), 'people of', n)
    c = collections.Counter(k for r in out for k in r[10]); print(c.most_common(140))
    c = collections.Counter(k for r in out for k in r[9]); print(c.most_common(60))
    for r in out[:60]: print(r[1], r[3], r[5:10], r[10][:4])
