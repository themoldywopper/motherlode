"""Builds one film database from three open sources: wikipedia-movie-data (movies.json), the first sentences / cast sections of
Wikipedia film articles, and Wikipedia's "List of <country> films of <year>" tables. Saves films.pkl."""
import sys; sys.path.insert(0,'/home/claude/motherlode/tools/library/culture')
from common import *
import pickle, glob
DATA='/home/claude/motherlode/tools/library/culture/data'
NAT={'American':'US','British':'GB','English':'GB','Scottish':'GB','Welsh':'GB','Indian':'IN','French':'FR','German':'DE','Italian':'IT','Spanish':'ES','Japanese':'JP','South Korean':'KR','Korean':'KR','Chinese':'CN','Hong Kong':'HK','Taiwanese':'TW','Canadian':'CA','Australian':'AU','New Zealand':'NZ','Irish':'IE','Russian':'RU','Soviet':'SU','Polish':'PL','Czech':'CZ','Czechoslovak':'CZ','Swedish':'SE','Danish':'DK','Norwegian':'NO','Finnish':'FI','Dutch':'NL','Belgian':'BE','Austrian':'AT','Swiss':'CH','Hungarian':'HU','Romanian':'RO','Bulgarian':'BG','Greek':'GR','Turkish':'TR','Iranian':'IR','Israeli':'IL','Egyptian':'EG','Lebanese':'LB','Moroccan':'MA','Tunisian':'TN','Algerian':'DZ','Nigerian':'NG','South African':'ZA','Kenyan':'KE','Ghanaian':'GH','Mexican':'MX','Argentine':'AR','Argentinian':'AR','Brazilian':'BR','Chilean':'CL','Colombian':'CO','Peruvian':'PE','Venezuelan':'VE','Cuban':'CU','Uruguayan':'UY','Portuguese':'PT','Philippine':'PH','Filipino':'PH','Thai':'TH','Vietnamese':'VN','Indonesian':'ID','Malaysian':'MY','Singaporean':'SG','Pakistani':'PK','Bangladeshi':'BD','Sri Lankan':'LK','Nepali':'NP','Nepalese':'NP','Cambodian':'KH','Icelandic':'IS','Serbian':'RS','Yugoslav':'YU','Croatian':'HR','Slovenian':'SI','Slovak':'SK','Ukrainian':'UA','Georgian':'GE','Armenian':'AM','Azerbaijani':'AZ','Kazakhstani':'KZ','Estonian':'EE','Latvian':'LV','Lithuanian':'LT','Bollywood':'IN','West German':'DE','East German':'DE'}
LANG=['Hindi','Tamil','Telugu','Malayalam','Kannada','Bengali','Marathi','Punjabi','Gujarati','Odia','Oriya','Assamese','Bhojpuri','Urdu','Cantonese','Mandarin','Tulu','Sinhala']
GEN=[('action',r'\baction\b'),('adventure',r'\badventure\b'),('animated',r'\banimat|\banime\b|\bcartoon\b'),('biographical',r'\bbiograph|\bbiopic'),('comedy',r'comed|\bcomic\b|\bspoof|\bparody|\bsatir'),('crime',r'\bcrime\b|gangster|\bheist\b'),('documentary',r'\bdocumentary'),('drama',r'\bdrama'),('fantasy',r'\bfantasy'),('film noir',r'\bnoir\b'),('historical',r'\bhistoric|\bperiod\b|\bcostume\b'),('horror',r'\bhorror|\bslasher|\bzombie|\bvampire'),('martial arts',r'martial art|kung fu|\bwuxia'),('musical',r'\bmusical'),('mystery',r'\bmystery|whodunit|\bdetective'),('romance',r'\brom(?:ance|antic|-com)'),('science fiction',r'science fiction|sci-fi|science-fiction'),('silent',r'\bsilent\b'),('spy',r'\bspy\b|espionage'),('superhero',r'\bsuperhero'),('sports',r'\bsports?\b|\bbaseball|\bfootball|\bboxing|\bbasketball'),('teen',r'\bteen|coming-of-age'),('thriller',r'\bthriller|\bsuspense'),('war',r'\bwar\b'),('western',r'\bwestern\b(?! german)'),('disaster',r'\bdisaster\b'),('family',r"\bfamily\b|\bchildren's"),('dance',r'\bdance\b'),('supernatural',r'supernatural|\bghost')]
GENR=[(g,re.compile(r,re.I)) for g,r in GEN]
MJ={'Action':'action','Adventure':'adventure','Animated':'animated','Biography':'biographical','Comedy':'comedy','Crime':'crime','Documentary':'documentary','Drama':'drama','Family':'family','Fantasy':'fantasy','Noir':'film noir','Historical':'historical','Horror':'horror','Martial Arts':'martial arts','Musical':'musical','Mystery':'mystery','Romance':'romance','Science Fiction':'science fiction','Silent':'silent','Spy':'spy','Superhero':'superhero','Sports':'sports','Teen':'teen','Thriller':'thriller','War':'war','Western':'western','Disaster':'disaster','Slasher':'horror','Dance':'dance','Supernatural':'supernatural','Political':'political','Short':'short','Suspense':'thriller','Independent':'independent','Erotic':'erotic','Live Action':'live action','Found Footage':'horror','Legal':'legal','Performance':'performance','Satire':'comedy'}
CAN={'shahrukh khan':'Shah Rukh Khan','shah rukh khan':'Shah Rukh Khan','aishwarya rai bachchan':'Aishwarya Rai','aishwarya bachchan':'Aishwarya Rai','kareena kapoor khan':'Kareena Kapoor','kamal hassan':'Kamal Haasan','kamalhaasan':'Kamal Haasan','kamalahasan':'Kamal Haasan','kamal hasan':'Kamal Haasan','rajnikanth':'Rajinikanth','rajnikant':'Rajinikanth','ajay devgan':'Ajay Devgn','sunil shetty':'Suniel Shetty','sridevi kapoor':'Sridevi','kajol devgan':'Kajol','priyanka chopra jonas':'Priyanka Chopra','hritik roshan':'Hrithik Roshan','hrithik roshan':'Hrithik Roshan','amitabh bachan':'Amitabh Bachchan','jaya bhaduri':'Jaya Bachchan','jaya bhaduri bachchan':'Jaya Bachchan','sanjeev kapoor':'Sanjeev Kapoor','nasiruddin shah':'Naseeruddin Shah','mohan lal':'Mohanlal','mamootty':'Mammootty','mammooty':'Mammootty','ramarao':'N. T. Rama Rao','n t rama rao':'N. T. Rama Rao','ntr':'N. T. Rama Rao','ntr jr':'N. T. Rama Rao Jr.','jr ntr':'N. T. Rama Rao Jr.','jr n t r':'N. T. Rama Rao Jr.','n t rama rao jr':'N. T. Rama Rao Jr.','chiranjeevi':'Chiranjeevi','trisha':'Trisha Krishnan','asin thottumkal':'Asin','samantha':'Samantha Ruth Prabhu','samantha akkineni':'Samantha Ruth Prabhu','ajith':'Ajith Kumar','surya':'Suriya','nagarjuna akkineni':'Nagarjuna','akkineni nagarjuna':'Nagarjuna','venkatesh daggubati':'Venkatesh','daggubati venkatesh':'Venkatesh','sivaji ganesan':'Sivaji Ganesan','shivaji ganesan':'Sivaji Ganesan','m g ramachandran':'M. G. Ramachandran','mgr':'M. G. Ramachandran','tamanna':'Tamannaah Bhatia','tamannaah':'Tamannaah Bhatia','tamanna bhatia':'Tamannaah Bhatia','madhuri dixit nene':'Madhuri Dixit','sonam kapoor ahuja':'Sonam Kapoor','neetu kapoor':'Neetu Singh','raveena tandon thadani':'Raveena Tandon','om puri':'Om Puri','anthony quinn':'Anthony Quinn','robert downey jr':'Robert Downey Jr.','robert downey':'Robert Downey Jr.','sammy davis jr':'Sammy Davis Jr.','cuba gooding jr':'Cuba Gooding Jr.','prakashraj':'Prakash Raj','prabhu':'Prabhu','sathyaraj':'Sathyaraj','saif ali khan':'Saif Ali Khan','ellen page':'Elliot Page','jaya badhuri':'Jaya Bachchan','jaya badhuri bachchan':'Jaya Bachchan','jaya bhadhuri':'Jaya Bachchan','andy wachowski':'Lilly Wachowski','larry wachowski':'Lana Wachowski','robin wright penn':'Robin Wright','rebecca romijn stamos':'Rebecca Romijn','courteney cox arquette':'Courteney Cox','tilly':'Meg Tilly','genelia':"Genelia D'Souza",'genelia dsouza':"Genelia D'Souza",'genelia deshmukh':"Genelia D'Souza",'bipasha':'Bipasha Basu','madhavan':'R. Madhavan','r madhavan':'R. Madhavan','prithviraj':'Prithviraj Sukumaran','jayaram':'Jayaram','fahad fazil':'Fahadh Faasil','fahadh fazil':'Fahadh Faasil','fahad faasil':'Fahadh Faasil','dulquer salman':'Dulquer Salmaan','lakshmi rai':'Raai Laxmi','manorama':'Manorama','silambarasan rajendar':'Silambarasan','simbu':'Silambarasan','str':'Silambarasan','sarath kumar':'Sarathkumar','r sarathkumar':'Sarathkumar','vijayakanth':'Vijayakanth','joseph vijay':'Vijay','nithya menen':'Nithya Menen','nithya menon':'Nithya Menen','balakrishna':'Nandamuri Balakrishna','bala krishna':'Nandamuri Balakrishna','sidharth':'Siddharth','rana':'Rana Daggubati','ntr junior':'N. T. Rama Rao Jr.','allari naresh':'Allari Naresh','jackie shroff':'Jackie Shroff','sanjay dutt':'Sanjay Dutt'}
def person(x):
    x=re.sub(r'\([^)]*\)|\[[^\]]*\]',' ',x); x=re.sub(r"[\"“”]|'{2,}",'',x); x=re.sub(r'\s+',' ',x).strip(' .,;:*-–()')
    if not x or len(x)>40 or len(x)<3 or re.search(r'\d|[{}|=<>/_]|http',x): return None
    x=x+'.' if re.search(r' (Jr|Sr)$',x) else x; return CAN.get(norm(x),x)
def split_cast(s,mx=12):
    s=re.sub(r'\([^)]*\)','',s); s=re.sub(r'\b(Jr|Sr)\.?,?',r'\1.',s.replace(', Jr',' Jr').replace(', Sr',' Sr'))
    out=[]
    for x in re.split(r',|;|\band\b|&|\balongside\b|\bwith\b| - |·|/',s):
        x=person(x)
        if x and re.match(r'^[A-ZÀ-Þ]',x) and len(x.split())<=5 and not re.search(r"\b(the|in|as|of|film|role|roles|lead|his|her|who|cast|others|former|newcomer|star|stars|debut|directed|music|produced|written)\b",x): out.append(x)
    return out[:mx]
DB={}
def rec(t,y):
    k=(nkey(t),y); r=DB.get(k)
    if r is None: r=DB[k]=dict(t=t,y=y,cast=[],cast2=[],dir=set(),g=set(),nat=set(),lang=set(),b=0,s=0,full='',mj=0,al=set(),x='')
    return r
def addcast(r,l,k='cast'):
    h={nkey(a) for a in r['cast']}|{nkey(a) for a in r['cast2']}
    for a in l:
        if a and nkey(a) not in h: r[k].append(a); h.add(nkey(a))
DIRR=re.compile(r"\b(?:directed|co-directed|written|produced|edited)[^.]{0,70}?\bby ([^.;]*?)(?:,? (?:and )?(?:starring|stars|featuring|with|from|based|in|about|for|which|that|who|as|under|produced|distributed|released|written|loosely|adapted|set|on|at|after|before|during|his|her|whose|where)\b|\.|;|$)")
def directors(x):
    m=re.search(r"\bdirected\b([^.;]{0,60}?)\bby ([A-ZÀ-Þ][^.;]*?(?:\b[A-Z]\.[^.;]*?)*)(?:,? (?:and )?(?:starring|stars|star|featuring|with|from|based|in|about|for|which|that|who|as|under|produced|co-produced|distributed|released|written|co-written|loosely|adapted|set|on|at|after|before|during|his|her|whose|where|screenplay|music|edited|shot|the|it)\b|[.;]|$)",x)
    if not m: return []
    return [p for p in split_cast(m.group(2),3) if 1<len(p.split())<=4 or p in('Atlee','Siva','Sukumar','Hari','Priyadarshan','Shankar','Sachy','Blessy','Bapu')]
def stars(x):
    m=re.search(r"\b(?:starring|[Ii]t stars|[Tt]he film stars|[Ss]tars|features|featuring|and stars|which stars|play(?:ed)? by)\b ([^.;¶]*(?:\b[A-Z]\.[^.;¶]*)*)",x)
    if not m: return []
    s=re.split(r"\b(in (?:the )?(?:lead|title|main|leading|pivotal|supporting|important|prominent|principal|his|her|their)|as (?:the|a|an|two|his|her|[a-z])|playing|who|portray|appear|based|about|with music|directed|written|which)\b",m.group(1))[0]
    return split_cast(s)
# 1 movies.json
mj=json.load(open(SRC+'/movies.json')); href={}
for m in mj:
    t=re.sub(r'\s+',' ',m['title']).strip(); g={MJ.get(x,x.lower()) for x in m.get('genres') or []}
    if 'erotic' in g or bad(t): continue
    r=rec(t,int(m['year'])); r['mj']=1; r['nat'].add('US'); r['g']|=g; addcast(r,[p for p in (person(c) for c in m.get('cast') or []) if p]); x=re.sub(r"'{2,}",'',m.get('extract') or ''); r['x']=len(x)
    r['dir']|=set(directors(x)); r['g']|={g for g,rx in GENR if rx.search(re.split(r'\bfilm\b',x)[0][-90:]) } if x else set()
    h=(m.get('href') or '').replace('_',' ')
    if h and (h not in href or str(m['year']) in h or nkey(re.sub(r' \([^)]*\)$','',h))==nkey(t) and not t.endswith('3D')): href[h]=(nkey(t),int(m['year']))
del mj
# 2 wiki film articles
VOC=re.compile(r"\b(of|by|written|drawn|who|which|whose|book|studio|company|director|genre|channel|chain|theater|theatre|cinema chain|venue|based in|sound|technique|producer|organisation|organization|society|club|critics?)\b")
for fn in sorted(glob.glob(WORK+'/film.*.tsv')):
    for l in open(fn,encoding='utf-8'):
        p=l.rstrip('\n').split('\t')
        if len(p)<8: continue
        t,b,s,y,desc,subj,rest,full=p
        if not y or VOC.search(desc) or re.search(r'pornograph|erotic|adult film|sexploit',rest[:200]) or bad(t): continue
        y=int(y); 
        if y<1890 or y>2018: continue
        k=href.get(full); r=DB.get((nkey(t),y)) or (DB.get(k) if k else None)
        if r is None:
            for yy in (y,y-1,y+1):
                r=DB.get((nkey(t),yy))
                if r and (r['nat']&{'US'} or yy==y): break
                r=None
            if r is None: r=rec(t,y)
        r['b']=max(r['b'],int(b)); r['s']=max(r['s'],int(s)); r['full']=full
        d2=desc+' '+rest[:160]
        for n,c in NAT.items():
            if re.search(r'\b'+n+r'\b',desc): r['nat'].add(c)
        for n in LANG:
            if re.search(r'\b'+n+r'\b',rest[:130]): r['lang'].add(n)
        if r['lang']&set(LANG[:13]) and not r['nat']: r['nat'].add('IN')
        for g,rx in GENR:
            if rx.search(desc): r['g'].add(g)
        if re.search(r'\bshort\b',desc+rest[:60]): r['g'].add('short')
        r['dir']|=set(directors(rest)); addcast(r,stars(rest))
        for q in re.findall(r"(?:also known as|released (?:in [A-Z][\w ]+ )?as|English[: ]+|English title[: ]+|lit\.?|translation[: ]+|titled) '{2,5}([^']{2,60})'{2,5}",subj): r['al'].add(q.strip())
        q=re.findall(r"'{5}([^']+(?:'[a-z ][^']*)?)'{5}",subj)
        for z in q:
            if nkey(z)!=nkey(r['t']) and 2<len(z)<70: r['al'].add(z)
full={r['full']:r for r in DB.values() if r['full']}
# 3 cast sections
CL=re.compile(r"^[*:#\s]*'*\[*([A-ZÀ-Þ][^*:=–—(,]{2,38}?)\]*'*\s*(?:\bas\b|\.\.\.|…|–|—|:| - | in )")
for l in open(WIKI+'/cast.tsv',encoding='utf-8',errors='replace'):
    p=l.rstrip('\n').split('\t'); r=full.get(p[0])
    if not r: continue
    out=[]
    for z in p[1:16]:
        m=CL.match(z)
        if m:
            x=person(m.group(1))
            if x and 1<len(x.split())<=4: out.append(x)
    addcast(r,out,'cast2')
del full
# 4 lists of films by country/language and year
LS=re.compile(r'^List of (American|British|French|Italian|German|Spanish|Japanese|South Korean|Hong Kong|Chinese|Taiwanese|Australian|Canadian|Mexican|Argentine|Brazilian|Russian|Soviet|Israeli|Pakistani|Bangladeshi|Sri Lankan|Philippine|Turkish|Egyptian|Iranian|Indonesian|Malaysian|Thai|Nigerian|Bollywood|Tamil|Telugu|Malayalam|Kannada|Bengali|Marathi|Punjabi|Gujarati|Ollywood|Assamese|Bhojpuri|Tulu) films of ((?:19|20)\d\d)$')
for l in open(WIKI+'/lists.tsv',encoding='utf-8',errors='replace'):
    if not l.startswith('List of '): continue
    p=l.rstrip('\n').split('\t'); m=LS.match(p[0])
    if not m: continue
    who,y=m.group(1),int(m.group(2)); hdr=None; i=0; cells=[c for z in p[1:] for c in z.split('!!')]
    lang={'Bollywood':'Hindi','Ollywood':'Odia'}.get(who,who if who in LANG else None); nat='IN' if lang else NAT.get(who)
    order=None; j=0
    while j<len(cells):
        c=cells[j].strip().strip("'").strip()
        if re.fullmatch(r'(?:Movie |Film )?(?:Title|Film|Movie|Name)s?',c,re.I):
            h=[]; 
            for k in range(j,min(j+7,len(cells))):
                z=cells[k].strip().strip("'").strip().lower()
                if len(z)>22 or cells[k].strip().startswith("''") and not cells[k].strip().startswith("'''"): break
                h.append(z)
            if any('director' in z for z in h) or any('cast' in z or 'actor' in z or 'starring' in z for z in h): order=h
            j+=1; continue
        cc=cells[j].strip(); mm=re.match(r"^''(?!')\s*(.+?)\s*''",cc)
        if mm and order:
            t=re.sub(r"\s*\([^)]*\)\s*$",'',mm.group(1)).strip(" '\""); f=[]
            for k in range(j+1,min(j+len(order)+1,len(cells))):
                if re.match(r"^''(?!')",cells[k].strip()): break
                f.append(cells[k].strip())
            if 0<len(t)<70 and not bad(t) and re.search(r'[A-Za-z0-9]',t):
                r=DB.get((nkey(t),y)) or DB.get((nkey(t),y-1)) or DB.get((nkey(t),y+1)) or rec(t,y)
                if nat: r['nat'].add(nat)
                if lang: r['lang'].add(lang)
                for h,v in zip(order[1:],f):
                    if len(v)>260: continue
                    if 'director' in h: r['dir']|={x for x in split_cast(v,3)}
                    elif 'cast' in h or 'actor' in h or 'starring' in h: addcast(r,split_cast(v))
                    elif 'genre' in h:
                        for g,rx in GENR:
                            if rx.search(v): r['g'].add(g)
            j+=1; continue
        j+=1
# 5 hand-written newer Indian films
for l in open(DATA+'/indian_recent.txt',encoding='utf-8'):
    if l.startswith('#') or not l.strip(): continue
    t,y,lang,d,c=l.strip().split(';'); r=rec(t,int(y)); r['nat'].add('IN'); r['lang'].add(lang); r['dir'].add(d); r['cast']=[x.strip() for x in c.split(',')]+[a for a in r['cast'] if a not in c]; r['b']=max(r['b'],16000); r['new']=1
L=list(DB.values()); L=[r for r in L if 'erotic' not in r['g']]
print('films',len(L),'with cast',sum(1 for r in L if r['cast']),'with director',sum(1 for r in L if r['dir']),'Indian',sum(1 for r in L if 'IN' in r['nat']))
for r in L:
    for k in('dir','g','nat','lang','al'): r[k]=sorted(r[k])
pickle.dump(L,open(WORK+'/films.pkl','wb'))
for q in('Titanic','Sholay','Dangal','Inception','RRR','Spirited Away'): print([ (r['y'],r['b'],r['cast'][:4],r['cast2'][:2],r['dir'],r['g'],r['nat'],r['lang'],r['al'][:3]) for r in L if r['t']==q][:3])
