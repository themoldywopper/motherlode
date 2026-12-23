"""Music, TV, video game, car, food and brand questions from English Wikipedia lead sentences (CC BY-SA 3.0, 2017 dump).
Popularity = article length and how often the title is mentioned; hand-written lists in ./data put the best-known names first."""
from common import *
import glob
DATA=os.path.dirname(os.path.abspath(__file__))+'/data'
MENT={}
WANT=set()
def rows(kind):
    out=[]
    for f in sorted(glob.glob(f'{WORK}/{kind}.*.tsv')):
        for l in open(f,encoding='utf-8'):
            t=l.rstrip('\n').split('\t')
            if len(t)<6 or not re.search(r'[A-Za-z0-9]',t[0]) or len(t[0])>60: continue
            lead=t[5].split(' ¶ ')[0]; m=re.match(r'.{25,}?[a-z0-9)]{2}\. (?=[A-Z])',lead+' X'); first=(m.group(0) if m else lead)[:420]
            out.append(dict(t=t[0].strip(),b=int(t[1]),s=int(t[2]),d=t[3],n=re.sub(r"'{2,}|\"",'',t[4]),x=first,full=t[5][:900])); WANT.add(t[0].strip())
    return out
KN=[x.strip() for x in open(DATA+'/known_music.txt',encoding='utf-8').read().replace('\n',';').split(';') if x.strip()]
KTV=[x.strip() for x in open(DATA+'/known_tv.txt',encoding='utf-8').read().replace('\n',';').split(';') if x.strip()]
KNR={nkey(x):i for i,x in enumerate(KN)}; KTR={nkey(x):i for i,x in enumerate(KTV)}
ALL={k:rows(k) for k in('band','album','song','tv','game','bgame','tech','car','char','food','org')}
for l in open(WIKI+'/pop.tsv',encoding='utf-8'):
    a=l.rstrip('\n').split('\t')
    if a[0] in WANT: MENT[a[0]]=int(a[3])
def fame(r,known=None):
    t=r['t']; words=t.split(); common=all(zipf(w)>3.6 for w in words) or len(t)<5
    s=2.2*math.log(r['b']+1)+0.4*math.log(r['s']+1)+(0 if common else 0.9*math.log(MENT.get(t,0)+1))
    if known is not None and nkey(t) in known: s+=60-known[nkey(t)]*0.04
    return s
def best(l,known=None):
    d={}
    for r in l:
        r['f']=fame(r,known); k=nkey(r['t'])
        if k and (k not in d or d[k]['f']<r['f']): d[k]=r
    return sorted(d.values(),key=lambda r:-r['f'])
def ans(l,extra=None): return [(r['t'],title_aliases(r['t'])+(extra(r) if extra else [])) for r in l]
NAT={'American':'US','British':'GB','English':'GB','Scottish':'GB','Welsh':'GB','Irish':'IE','Canadian':'CA','Australian':'AU','German':'DE','French':'FR','Italian':'IT','Spanish':'ES','Swedish':'SE','Norwegian':'NO','Finnish':'FI','Danish':'DK','Dutch':'NL','Belgian':'BE','Japanese':'JP','South Korean':'KR','Brazilian':'BR','Mexican':'MX','Indian':'IN','Polish':'PL','Russian':'RU','Portuguese':'PT','Greek':'GR','Austrian':'AT','Swiss':'CH','New Zealand':'NZ','Argentine':'AR','Icelandic':'IS','Israeli':'IL','Turkish':'TR','Filipino':'PH','Indonesian':'ID','Chinese':'CN','Taiwanese':'TW','Pakistani':'PK','Colombian':'CO','Chilean':'CL','Czech':'CZ','Hungarian':'HU','Croatian':'HR','Serbian':'RS','Ukrainian':'UA','Romanian':'RO','South African':'ZA','Malaysian':'MY','Thai':'TH','Vietnamese':'VN','Egyptian':'EG','Lebanese':'LB','Ethiopian':'ET','Peruvian':'PE','Moroccan':'MA','Iranian':'IR','Nepalese':'NP','Sri Lankan':'LK','Bangladeshi':'BD','Singaporean':'SG','Hong Kong':'HK'}
NRX=re.compile(r'\b('+'|'.join(sorted(map(re.escape,NAT),key=len,reverse=True))+r')\b')
BIG={'US','GB','IN','CA','AU','JP','FR','DE','IT','ES','KR'}
def nats(x,n=110): return {NAT[m] for m in NRX.findall(x[:n])}
def adj(c): return {'US':'American','GB':'British','NZ':'New Zealand','KR':'South Korean','ZA':'South African','AR':'Argentinian','HK':'Hong Kong'}.get(c) or next(k for k,v in NAT.items() if v==c)
AZ='ABCDEFGHIJKLMNOPQRSTUVWXYZ'
def first(r):
    k=re.sub(r'^(the|a|an) ','',strip_acc(r['t']).lower()); k=re.sub(r'^[^a-z0-9]+','',k); return k[:1].upper()
def letters(F,l,fam,key,noun,c,q,mn=25):
    g=defaultdict(list)
    for r in l: g[first(r)].append(r)
    for a in AZ: F.add(fam,f'{key}|first={a.lower()}',f'Name {noun} starting with {a} (ignore "The")' if fam in('band.first',) else f'Name {noun} starting with {a}',c,q,ans(g[a]),mn=mn,mx=1500)
F=Fam('media')
# ---- bands
B=best([r for r in ALL['band'] if re.search(r"\b(is|are|was|were) (an? |the |one )?[^.]{0,110}\b(band|group|duo|trio|supergroup|quartet|quintet)\b",r['x']) and not re.search(r'\b(is|was) (an? |the )?[^.,]{0,60}\b(album|EP|demo|song|single|discography|label|tour|compilation|recording)\b',r['x']) and not re.search(r' (discography|EP|Demo|tour)$',r['t']) and not re.search(r'\b(company|investment|media group|newspaper|military|terror|gang|orchestra|marching|theat|comedy|dance company|hotel)\b',r['x'][:160])],KNR)
print('bands',len(B),[r['t'] for r in B[:30]])
F.add('band','band','Name a band or music group','music',5,ans(B),['Name a music band'],mx=5000)
G={'rock band':r'\brock\b','metal band':r'\bmetal\b','punk band':r'\bpunk\b','pop group':r'\bpop\b','indie band':r'\bindie\b','folk group':r'\bfolk\b','hip hop group':r'\bhip[ -]hop\b|\brap\b','electronic music act':r'\belectronic|electro\b|\bdance music|synth','girl group':r'\bgirl (group|band)|all-female','boy band':r'\bboy ?(band|group)','country music group':r'\bcountry (music|rock|band|group)','R&B or soul group':r'\bR&B\b|\bsoul\b|rhythm and blues','jazz group':r'\bjazz\b','alternative rock band':r'\balternative\b','progressive rock band':r'\bprogressive\b','heavy metal band':r'\bheavy metal\b','reggae or ska band':r'\breggae\b|\bska\b','Christian music band':r'\bChristian\b','blues band':r'\bblues\b','grunge band':r'\bgrunge\b','new wave band':r'\bnew wave\b','death metal band':r'\bdeath metal\b','black metal band':r'\bblack metal\b','hardcore punk band':r'\bhardcore\b','thrash metal band':r'\bthrash\b','emo band':r'\bemo\b','shoegaze or dream pop band':r'\bshoegaz|dream pop'}
Q={'rock band':5,'metal band':4,'pop group':4,'girl group':4,'boy band':4,'punk band':3,'hip hop group':3,'heavy metal band':3,'alternative rock band':3}
bn=defaultdict(list); bg=defaultdict(list); by=defaultdict(list)
for r in B:
    for c in nats(r['x']): bn[c].append(r)
    for g,rx in G.items():
        if re.search(rx,r['x'][:200],re.I): bg[g].append(r)
    m=re.search(r'\b(?:formed|founded|created|started|originated)\b[^.]{0,60}?\b((?:19|20)\d\d)\b',r['full'])
    if m: by[int(m.group(1))].append(r)
for g in G: F.add('band.genre','band|genre='+slug(g),'Name '+an(g),'music',Q.get(g,2),ans(bg[g]))
for c in bn: F.add('band.country','band|country='+c,f'Name {an(adj(c))} band or music group','music',4 if c in('US','GB') else 3 if c in BIG|{'SE','IE'} else 1,ans(bn[c]))
for g in ('rock band','metal band','punk band','pop group','indie band','hip hop group','alternative rock band'):
    for c in ('US','GB','CA','AU','SE','DE','JP','IE','KR','FR','IT','NO','FI'):
        F.add('band.genrecountry',f'band|genre={slug(g)}|country={c}',f'Name {an(adj(c))} {g}','music',3 if c in('US','GB') else 2 if c in('SE','KR','AU','CA') else 1,ans([r for r in bg[g] if NAT and c in nats(r['x'])]))
for d in range(1950,2020,10): F.add('band.decade',f'band|decade={d}',f'Name a band or music group formed in the {d}s','music',3 if d>1950 else 2,ans(sorted((r for y in range(d,d+10) for r in by[y]),key=lambda r:-r['f'])))
for y in range(1960,2015): F.add('band.year',f'band|year={y}',f'Name a band or music group formed in {y}','music',1,ans(by[y]),mn=30)
letters(F,B,'band.start','band','a band or music group','music',3)
F.add('band.the','band|the','Name a band whose name starts with "The"','music',5,ans([r for r in B if r['t'].startswith('The ')]))
F.add('band.oneword','band|oneword','Name a band with a one-word name','music',4,ans([r for r in B if ' ' not in r['t'] and '-' not in r['t']]))
F.add('band.two','band|twoword','Name a band with a two-word name (not starting with "The")','music',3,ans([r for r in B if len(r['t'].split())==2 and not r['t'].startswith('The ')]))
F.add('band.and','band|and','Name a band with "and" or "&" in its name','music',4,ans([r for r in B if re.search(r'( and | & )',r['t'])]))
F.add('band.number','band|number','Name a band with a number in its name','music',4,ans([r for r in B if re.search(r'\d|\b(one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|hundred|thousand|million|first|second|third)\b',r['t'],re.I)]))
F.add('band.colour','band|colour','Name a band with a colour in its name','music',4,ans([r for r in B if re.search(r'\b(black|white|red|blue|green|yellow|orange|purple|pink|brown|gr[ea]y|gold|golden|silver|violet|crimson|scarlet)\b',r['t'],re.I)]),['Name a band with a color in its name'])
F.add('band.animal','band|animal','Name a band with an animal in its name','music',4,ans([r for r in B if re.search(r'\b(dogs?|cats?|monkeys?|birds?|eagles?|wolf|wolves|bears?|tigers?|lions?|snakes?|fish|horses?|crows?|beetles?|turtles?|animals?|pigs?|cows?|bees?|spiders?|scorpions?|panthers?|foxes|fox|rabbits?|bunny|mouse|rats?|bats?|sharks?|whales?|doves?|hawks?|owls?|ravens?|goats?|buffalo|elephants?|gorillaz|byrds|penguins?|frogs?|toads?|ducks?|chickens?|deer|llamas?|zebras?|swans?|mules?|ponies|pony|bull|bulls|hounds?|wasps?|ants?|crickets?)\b',r['t'],re.I)]))
# ---- albums and songs by artist
ART=re.compile(r"\b(?:by|from) (?:the )?(?:[\w&'\-/. ]{0,70}?\b(?:band|singer|rapper|group|artist|musician|singer-songwriter|duo|songwriter|guitarist|composer|DJ|producer|trio|quartet|pianist|saxophonist|trumpeter|performer|entertainer|vocalist|project|supergroup|ensemble|star|act|actress)s? )?(?:the )?((?:[A-Z0-9][\w'’.\-/!$&]*)(?: (?:of|the|and|&|[A-Z0-9][\w'’.\-/!$]*))*)")
GENB=re.compile(r'^(American|British|English|Canadian|Australian|Swedish|Irish|South|North|New|The|A|His|Her|Japanese|German|French|Italian|Various|R&B|Columbia|Epic|Capitol|Atlantic|Warner|Island|RCA|Polydor|Interscope|EMI|Universal|Sony|Virgin|Mercury|Arista|Geffen|Decca|Motown|MCA|Def)\b')
def artist(r,word):
    m=re.match(r'^(.*?) (?:album|song|single|EP|soundtrack)$',r['d'])
    if m and len(m.group(1))>1 and not re.match(r'^\d{4}$',m.group(1)): return m.group(1)
    x=r['x']; i=x.find(word); m=ART.search(x,max(0,i))
    if not m: return None
    a=m.group(1).strip(" .'’"); a=re.sub(r' (and|of|the|&)$','',a)
    return None if GENB.match(a) and nkey(a) not in KNR and nkey(a) not in BK else a
BK={nkey(r['t']) for r in B}; BN={}
for r in B: BN.setdefault(nkey(r['t']),r['t'])
def yearof(r):
    m=re.search(r'\breleased\b[^.]{0,50}?\b((?:19|20)\d\d)\b',r['full']) or re.search(r'\b((?:19|20)\d\d)\b',r['x']); return int(m.group(1)) if m else 0
AL=[r for r in ALL['album'] if re.search(r'\b(album|EP|mixtape|soundtrack)\b',r['x'])]; SO=[r for r in ALL['song'] if re.search(r'\b(song|single|ballad|track|anthem)\b',r['x'])]
def group(L,word):
    g=defaultdict(list); nm=defaultdict(Counter)
    for r in L:
        a=artist(r,word)
        if a: k=nkey(a); g[k].append(r); nm[k][a]+=1
    return g,{k:(v.most_common(1)[0][0]) for k,v in nm.items()}
EX={}
for l in open(DATA+'/songs_extra.txt',encoding='utf-8'):
    if l[0]!='#' and ':' in l: a,s=l.split(':',1); EX[nkey(a)]=(a.strip(),[x.strip() for x in s.split(';') if x.strip()])
ga,na=group(AL,'album'); gs,ns=group(SO,'song')
artf={}
for k in set(ga)|set(gs)|set(EX): artf[k]=(2000-KNR[k]*2 if k in KNR else 0)+sum(sorted((math.log(r['b']+1) for r in ga.get(k,[])+gs.get(k,[])),reverse=True)[:25])
order=sorted(artf,key=lambda k:-artf[k]); print('artists',len(order),[ (na.get(k) or ns.get(k) or EX[k][0]) for k in order[:25]])
NOTART={nkey(x) for x in list(NAT)+['Northern Irish','Korean','African','European','Latin','Norwegian','Finnish','UK','U.S.','US','Christian','Jamaican','Puerto Rican','Cuban','Various Artists','Glee','Disney','Walt Disney','Death Cab','Hillsong','Harry','John','Paul','George','David','Michael','James']}
XN={'beatles':'The Beatles'}
def qa(i): return 4 if i<90 else 3 if i<330 else 2 if i<800 else 1
n1=n2=0
for i,k in enumerate(order):
    nm=(EX[k][0] if k in EX else None) or ns.get(k) or na.get(k)
    dis=sum(1 for r in ga.get(k,[])+gs.get(k,[]) if nkey(re.sub(r' (album|song|single|EP)$','',r['d']))==k)
    if len(nm)<2 or len(nm)>34 or bad(nm) or k in NOTART or not (k in KNR or k in EX or dis>=2 or (k in BK and dis>=1)): continue
    if not nm.startswith('The ') and BN.get(k,'').startswith('The '): nm=BN[k]
    poss=nm+("'" if nm.endswith('s') else "'s")
    if n1<900:
        l=best(gs.get(k,[])); have={nkey(r['t']) for r in l}; ex=[(t,title_aliases(t)) for t in EX.get(k,('',[]))[1]]; exk={nkey(t) for t,_ in ex}
        rows_=ex+[x for x in ans(l) if nkey(x[0]) not in exk]; n1+=F.add('song.artist','song|artist='+k,f'Name a song by {nm}','music',qa(i),rows_,[f"Name one of {poss} songs"],mn=14)
    if n2<900: n2+=F.add('album.artist','album|artist='+k,f'Name an album by {nm}','music',max(1,qa(i)-1),ans(best(ga.get(k,[]))),[f"Name one of {poss} albums"],mn=14)
print('songs by artist',n1,'albums by artist',n2)
exs=[dict(t=t,b=60000-900*j,s=10,d='',x='',full='') for a,(nm,ts) in EX.items() for j,t in enumerate(ts[:12]) if a in KNR]
S=best(SO+exs); A=best(AL)
F.add('song','song','Name a song','music',5,ans(S),mx=6000); F.add('album','album','Name a music album','music',3,ans(A),mx=6000)
sy=defaultdict(list); ay=defaultdict(list)
for r in S: sy[yearof(r)].append(r)
for r in A: ay[yearof(r)].append(r)
for d in range(1950,2020,10):
    F.add('song.decade',f'song|decade={d}',f'Name a song from the {d}s','music',4 if d>=1970 else 3,ans(sorted((r for y in range(d,d+10) for r in sy[y]),key=lambda r:-r['f'])),mx=3000)
    F.add('album.decade',f'album|decade={d}',f'Name an album released in the {d}s','music',2,ans(sorted((r for y in range(d,d+10) for r in ay[y]),key=lambda r:-r['f'])),mx=3000)
for y in range(1955,2018):
    F.add('song.year',f'song|year={y}',f'Name a song released in {y}','music',2 if y>=1975 else 1,ans(sy[y]),mn=40,mx=1500); F.add('album.year',f'album|year={y}',f'Name an album released in {y}','music',1,ans(ay[y]),mn=40,mx=1500)
letters(F,S,'song.start','song','a song','music',4); letters(F,A,'album.start','album','an album','music',2)
for w in 'love heart night day girl baby time world dance life home good bad summer fire rain sun moon dream street river sweet crazy lonely happy blue christmas rock music angel star money kiss wild young tonight forever never'.split():
    rx=re.compile(r'\b'+w+r"(s|'s|n?ing|in'|r|rs)?\b",re.I); F.add('song.word','song|word='+w,f'Name a song with "{w}" in the title','music',4,ans([r for r in S if rx.search(r['t'])]),mx=1500)
F.add('song.oneword','song|oneword','Name a song with a one-word title','music',4,ans([r for r in S if ' ' not in r['t'] and '-' not in r['t']]),mx=4000)
F.add('song.colour','song|colour','Name a song with a colour in the title','music',4,ans([r for r in S if re.search(r'\b(black|white|red|blue|green|yellow|orange|purple|pink|brown|gr[ea]y|gold|golden|silver|violet|scarlet)\b',r['t'],re.I)]),['Name a song with a color in the title'])
F.add('song.number','song|number','Name a song with a number in the title','music',4,ans([r for r in S if re.search(r'\d|\b(one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|hundred|thousand|million)\b',r['t'],re.I)]))
F.add('song.day','song|day','Name a song with a day of the week in the title','music',4,ans([r for r in S if re.search(r'\b(monday|tuesday|wednesday|thursday|friday|saturday|sunday)s?\b',r['t'],re.I)]))
F.add('song.bracket','song|brackets','Name a song with brackets in its title','music',3,[(r['t'],title_aliases(r['t'])) for r in S if '(' in r['t']]+[],['Name a song with parentheses in its title'])
# ---- TV
rec=[]
for l in open(DATA+'/recent_tv.txt',encoding='utf-8'):
    if l[0]!='#' and l.count(';')>=4: a=l.strip().split(';'); rec.append(dict(t=a[0],b=52000,s=10,d='',x='',full='',c=set(re.split(r'[,/ ]+',a[1])),y=int(a[2]) if a[2].isdigit() else 0,g=a[3],net=a[4]))
GT={'sitcom':r'\bsitcom|situation comedy','drama series':r'\bdrama\b|dramedy','reality show':r'\breality\b','animated TV series':r'\banimated|cartoon\b|animation','game show':r'\bgame show|quiz (show|programme)','soap opera':r'\bsoap opera|telenovela|teleserye','crime or police series':r'\bcrime|police|detective|procedural','science fiction series':r'\bscience[ -]fiction|sci-fi','children\'s TV show':r"\bchildren's|preschool|kids",'comedy series':r'\bcomedy','talk show':r'\btalk show|chat show','documentary series':r'\bdocumentary','medical drama':r'\bmedical','fantasy series':r'\bfantasy','horror series':r'\bhorror','cooking show':r'\bcook(ing|ery)|baking|culinary','talent show':r'\btalent|singing competition','western series':r'\bwestern\b','teen drama':r'\bteen','anime series':r'\banime\b'}
T=[]
for r in ALL['tv']:
    if re.search(r'\b(video game|arcade|episode of|is the .{0,12}(season|episode|series) of|season of|television (network|channel|station|film|movie))\b',r['x'][:200]) or not re.search(r'\b(series|show|sitcom|programme|program|drama|soap|telenovela|anime|miniseries|serial|cartoon)\b',r['x']): continue
    r['c']=nats(r['x'],140); r['g']=[g for g,rx in GT.items() if re.search(rx,r['x'][:230],re.I)]; m=re.search(r'\b(?:premiered|aired|debuted|broadcast|began|ran|shown|started|screened|released)\b[^.]{0,70}?\b((?:19|20)\d\d)\b',r['full']); r['y']=int(m.group(1)) if m else 0
    m=re.findall(r'\b(NBC|ABC|CBS|HBO|Netflix|Fox|Nickelodeon|Cartoon Network|Disney Channel|MTV|BBC|ITV|Channel 4|The CW|Showtime|AMC|FX|Comedy Central|Adult Swim|Sky|CBC|Star Plus|Zee TV|Colors|Sony TV|Hulu|Amazon|Disney XD|USA Network|Syfy|VH1|Bravo|TLC|Discovery Channel|History|PBS)\b',r['full']); r['net']=m[0] if m else ''; T.append(r)
MAP={'comedy':'comedy series','sitcom':'sitcom','drama':'drama series','reality':'reality show','animation':'animated TV series','animated':'animated TV series','crime':'crime or police series','fantasy':'fantasy series','horror':'horror series','scifi':'science fiction series','sci-fi':'science fiction series','documentary':'documentary series','anime':'anime series'}
CM={'UK':'GB'}
for r in rec: r['g']=[MAP[x] for x in re.split(r'[,/ ]+',r['g'].lower()) if x in MAP]; r['c']={CM.get(c,c) for c in r['c']}
V=best(T+rec,KTR); print('tv',len(V),[r['t'] for r in V[:30]])
F.add('tv','tv','Name a TV show','film',5,ans(V),['Name a television series'],mx=6000)
for g in GT: F.add('tv.genre','tv|genre='+slug(g),'Name '+an(g),'film',{'sitcom':5,'reality show':4,'animated TV series':5,'drama series':4,'game show':4,"children's TV show":4,'comedy series':4,'crime or police series':4,'soap opera':3,'anime series':4,'cooking show':3,'science fiction series':3}.get(g,3),ans([r for r in V if g in r['g']]),mx=3000)
tc=defaultdict(list)
for r in V:
    for c in r['c']: tc[c].append(r)
for c in tc:
    if c in NAT.values(): F.add('tv.country','tv|country='+c,f'Name {an(adj(c))} TV show','film',4 if c in('US','GB') else 3 if c in('IN','AU','CA','JP','KR') else 1,ans(tc[c]),mx=4000)
for g in ('sitcom','drama series','reality show','animated TV series','game show',"children's TV show",'crime or police series','comedy series','soap opera','talk show','documentary series'):
    for c in ('US','GB','CA','AU','IN','JP','KR','FR','DE'): F.add('tv.genrecountry',f'tv|genre={slug(g)}|country={c}',f'Name {an(adj(c))} {g}','film',3 if c in('US','GB') else 1,ans([r for r in tc[c] if g in r['g']]))
for d in range(1950,2030,10): F.add('tv.decade',f'tv|decade={d}',f'Name a TV show that started in the {d}s','film',4 if d>=1990 else 2,ans([r for r in V if d<=r['y']<d+10]))
for y in range(1965,2025): F.add('tv.year',f'tv|year={y}',f'Name a TV show that first aired in {y}','film',2 if y>1995 else 1,ans([r for r in V if r['y']==y]),mn=30)
for nw in ('NBC','ABC','CBS','HBO','Netflix','Fox','Nickelodeon','Cartoon Network','Disney Channel','MTV','BBC','ITV','Channel 4','The CW','Showtime','AMC','FX','Comedy Central','Adult Swim','Star Plus','Zee TV'):
    F.add('tv.network','tv|network='+slug(nw),f'Name a TV show made for {nw}' if nw!='BBC' else 'Name a BBC TV show','film',4 if nw in('Netflix','Disney Channel','Cartoon Network','Nickelodeon','BBC','HBO') else 2,ans([r for r in V if r['net']==nw]))
letters(F,V,'tv.start','tv','a TV show','film',4)
F.add('tv.oneword','tv|oneword','Name a TV show with a one-word title','film',4,ans([r for r in V if ' ' not in r['t'] and '-' not in r['t']]),mx=3000)
# ---- video games
VG=best([r for r in ALL['game'] if re.search(r'\b(game|games|shooter|MMORPG|platformer|pinball)\b',r['x']) and not re.search(r'\b(company|publisher and|convention|magazine|board game|gamebook|card game|console (developed|made|released)|is a developer|player|players|politician|footballer|coach|athlete|grandmaster|skier|skater|cyclist|convention|expo|person|born)\b',r['x'][:170])]); print('games',len(VG),[r['t'] for r in VG[:30]])
short=lambda r:[re.sub(r'^(Super|The) ','',r['t'])] if False else []
F.add('vgame','vgame','Name a video game','games',5,ans(VG),['Name a computer game'],mx=6000)
GG={'puzzle video game':r'\bpuzzle','racing game':r'\brac(ing|er)\b|driving','first-person shooter':r'first-person shoot','role-playing video game':r'role-playing|\bRPG','platform game':r'\bplatform(er| game| video)|side-scroll','fighting game':r'\bfighting|beat .em up','strategy video game':r'\bstrategy','sports video game':r'\bsports|football|basketball|baseball|soccer|golf|tennis|hockey|wrestling','adventure game':r'\badventure','simulation game':r'\bsimulat','arcade game':r'\barcade','horror video game':r'\bhorror','music or rhythm game':r'\brhythm|music video game|dance','mobile game':r'\bmobile|iOS|Android','online multiplayer game':r'massively multiplayer|\bMMO|\bonline'}
for g,rx in GG.items(): F.add('vgame.genre','vgame|genre='+slug(g),'Name '+an(g),'games',4 if g in('racing game','puzzle video game','arcade game','sports video game','mobile game') else 3,ans([r for r in VG if re.search(rx,r['x'],re.I)]),mx=2500)
for p,rx in {'Wii':r'\bWii\b(?! U)','Nintendo DS':r'\bNintendo DS\b','Nintendo Switch':r'\bSwitch\b','PlayStation 2':r'PlayStation 2|PS2','PlayStation 3':r'PlayStation 3|PS3','PlayStation 4':r'PlayStation 4|PS4','Xbox 360':r'Xbox 360','Xbox One':r'Xbox One','Nintendo 64':r'Nintendo 64|N64','GameCube':r'GameCube','Game Boy Advance':r'Game Boy Advance','Game Boy':r'Game Boy(?! (Advance|Color))','NES':r'\bNES\b|Nintendo Entertainment System(?<!Super Nintendo Entertainment System)','Super Nintendo (SNES)':r'\bSNES\b|Super (NES|Nintendo)|Super Famicom','Sega Mega Drive or Genesis':r'Mega Drive|Genesis','Sega Dreamcast':r'Dreamcast','PSP':r'\bPSP\b|PlayStation Portable','Commodore 64':r'Commodore 64','ZX Spectrum':r'ZX Spectrum','Atari 2600':r'Atari 2600','Amiga':r'\bAmiga\b','Nintendo 3DS':r'3DS','Wii U':r'Wii U','Sega Saturn':r'Saturn','Facebook':r'\bFacebook\b','iPhone or iPad':r'\biOS\b|iPhone|iPad'}.items():
    F.add('vgame.platform','vgame|platform='+slug(p),f'Name a game that came out on {p}' if p in('Facebook','iPhone or iPad') else f'Name a game for the {p}' ,'games',3 if p in('Wii','PlayStation 2','PlayStation 4','Xbox 360','Nintendo DS','iPhone or iPad','NES','Game Boy','Nintendo 64') else 2,ans([r for r in VG if re.search(rx,r['full'])]),mx=2500)
for p in ('Nintendo','Sega','Electronic Arts','Ubisoft','Activision','Capcom','Konami','Square Enix','Namco','Atari','Rockstar Games','Sony Computer Entertainment','Microsoft','Bandai Namco','Midway','THQ','Taito','Sierra','LucasArts','Infogrames','Acclaim','Bethesda','Blizzard','Eidos','Codemasters','Koei','SNK','Hudson Soft','Enix','Psygnosis','Ocean Software','2K'):
    F.add('vgame.company','vgame|company='+slug(p),f'Name a game made or published by {p}','games',4 if p=='Nintendo' else 2,ans([r for r in VG if re.search(r'\b(developed|published|released|produced|created|made)\b[^.]{0,120}\b'+re.escape(p)+r'\b',r['full'])]),mx=2000)
vy=defaultdict(list)
for r in VG:
    m=re.search(r'\b(19[789]\d|20[01]\d)\b',r['full']);  vy[int(m.group(1)) if m else 0].append(r)
for d in range(1980,2020,10): F.add('vgame.decade',f'vgame|decade={d}',f'Name a video game from the {d}s','games',3,ans(sorted((r for y in range(d,d+10) for r in vy[y]),key=lambda r:-r['f'])),mx=3000)
for y in range(1982,2018): F.add('vgame.year',f'vgame|year={y}',f'Name a video game released in {y}','games',2 if y>1999 else 1,ans(vy[y]),mn=40)
letters(F,VG,'vgame.start','vgame','a video game','games',4)
F.add('vgame.oneword','vgame|oneword','Name a video game with a one-word title','games',4,ans([r for r in VG if ' ' not in r['t'] and '-' not in r['t']]),mx=2500)
BG=best([r for r in ALL['bgame'] if re.search(r'\bgames?\b',r['x']) and not re.search(r'\b(company|video game|magazine|convention|publisher)\b',r['x'][:140])],{nkey(x):i for i,x in enumerate('Monopoly;Chess;Scrabble;Snakes and Ladders;Cluedo;Ludo;Risk;Draughts;Backgammon;Catan;Jenga;Trivial Pursuit;Pictionary;Poker;Uno;Rummy;Bridge;Blackjack;Solitaire;Snap;Go;Mahjong;Dominoes;Battleship;Connect Four;Operation;Yahtzee;Ticket to Ride;Carcassonne;Pandemic'.split(';'))})
F.add('bgame','bgame','Name a board, card or tabletop game','games',5,ans(BG)); F.add('bgame.card','bgame|card','Name a card game','games',4,ans([r for r in BG if re.search(r'\bcards?\b',r['x'],re.I)])); F.add('bgame.board','bgame|board','Name a board game','games',5,ans([r for r in BG if re.search(r'\bboard\b',r['x'],re.I)])); F.add('bgame.drink','bgame|drinking','Name a drinking game','games',2,ans([r for r in BG if re.search(r'drinking',r['x'])])); letters(F,BG,'bgame.start','bgame','a board or card game','games',2,mn=20)
# ---- cars
C=best([r for r in ALL['car'] if re.search(r'\b(car|cars|automobile|sedan|saloon|suv|hatchback|coup[eé]|roadster|supercar|pickup|minivan|van|crossover|vehicle|convertible|wagon|model)\b',r['x'],re.I) and not re.search(r'\b(company|manufacturer|museum|locomotive|aircraft|motorcycle|scooter|tractor|tank|bus|show)\b',r['x'][:130])])
MK='Ford;Toyota;Honda;BMW;Mercedes-Benz;Audi;Volkswagen;Porsche;Ferrari;Lamborghini;Chevrolet;Nissan;Hyundai;Kia;Mazda;Volvo;Fiat;Renault;Peugeot;Citroën;Opel;Vauxhall;Jaguar;Land Rover;Bentley;Rolls-Royce;Aston Martin;Lotus;Maserati;Alfa Romeo;Subaru;Mitsubishi;Suzuki;Dodge;Chrysler;Jeep;Cadillac;Buick;Pontiac;Oldsmobile;Lincoln;Lexus;Škoda;SEAT;Mini;Triumph;MG;Austin;Morris;Rover;Datsun;Daihatsu;Isuzu;Holden;Tata;Mahindra;Plymouth;Studebaker;Saab;Lancia;Proton;Daewoo;Infiniti;Acura;McLaren;Bugatti;Geely;Chery;Hillman;Mercury;Packard'.split(';')
mk={}
for r in C:
    for m in MK:
        if nkey(r['t']).startswith(nkey(m)) and len(r['t'])>len(m)+1: mk.setdefault(m,[]).append(r); r['m']=m; break
cal=lambda r:[r['t'][len(r['m'])+1:]] if r.get('m') and len(r['t'][len(r['m'])+1:])>2 else []
CC=[r for r in C if r.get('m')]; F.add('car','car','Name a car model, past or present','brands',5,ans(CC,cal),mx=3000)
for i,m in enumerate(MK): F.add('car.make','car|make='+slug(m),f'Name a model of car made by {m}','brands',4 if i<14 else 3 if i<32 else 2,ans(mk.get(m,[]),cal),[f'Name {an(m)} car model'],mn=14)
# ---- food by country
FO=best([r for r in ALL['food'] if re.search(r'\b(dish|soup|stew|cheese|bread|cake|dessert|sauce|drink|beverage|snack|sweet|pastry|sausage|noodles?|pasta|salad|sandwich|dumplings?|curry|pancake|pie|pudding|biscuit|cookie|confection|food|rice|condiment)\b',r['x'][:190]) and not re.search(r'\b(company|brand|unit|chemical|compound|law|chain|restaurant|enzyme|species|event|festival|book|person|board|machine|process of|industry)\b',r['x'][:190]) and MENT.get(r['t'],0)<200000])
fc=defaultdict(list); COU={'India':'IN','Italy':'IT','France':'FR','Spain':'ES','Mexico':'MX','Japan':'JP','China':'CN','Korea':'KR','Germany':'DE','Greece':'GR','Turkey':'TR','Thailand':'TH','Indonesia':'ID','Philippines':'PH','Vietnam':'VN','Portugal':'PT','Poland':'PL','Russia':'RU','Sweden':'SE','Malaysia':'MY','Iran':'IR','Pakistan':'PK','Bangladesh':'BD','Brazil':'BR','England':'GB','Scotland':'GB','Wales':'GB','Austria':'AT','Hungary':'HU','Lebanon':'LB','Morocco':'MA','Peru':'PE','Netherlands':'NL'}; CRX=re.compile(r'\b('+'|'.join(COU)+r')\b'); NM={v:k for k,v in reversed(list(COU.items()))}; NM['GB']='Britain'; NM['PH']='the Philippines'; NM['NL']='the Netherlands'
KNRX=re.compile(NRX.pattern+r'|\b(Korean|Persian|Bengali|Punjabi|South Indian|Gujarati|Maharashtrian|Kerala|Tamil|Hyderabadi)\b')
for r in FO:
    cs=nats(r['x'],200)|{COU[m] for m in CRX.findall(r['x'][:230])}
    if re.search(r'\bKorean\b',r['x']): cs.add('KR')
    if re.search(r'\b(Bengali|Punjabi|South Indian|Gujarati|Maharashtrian|Kerala|Tamil|Hyderabadi|Karnataka|Rajasthani|Odisha)\b',r['x']): cs.add('IN')
    for c in cs: fc[c].append(r)
for c in fc:
    if c in NM: F.add('food.country','food|country='+c,f'Name a food, dish or drink from {NM[c]}','food',5 if c in('IN','IT') else 4 if c in('CN','JP','MX','FR','GB','US') else 2,ans(fc[c]))
for g,rx in {'cheese':r'\bcheese\b','bread':r'\bbread','soup or stew':r'\b(soup|stew)\b','dessert or sweet':r'\b(dessert|sweet|confection|pudding|cake|pastry)','sauce or condiment':r'\b(sauce|condiment|dip)\b','noodle or pasta dish':r'\b(noodle|pasta)','drink':r'\b(drink|beverage|cocktail)\b','sausage or meat product':r'\b(sausage|ham|cured)\b','dumpling or pastry':r'\bdumpling|pastry|pastries'}.items():
    F.add('food.kind','food|kind='+slug(g),'Name a type of '+g if g in('cheese','bread') else 'Name '+an(g),'food',4,ans([r for r in FO if re.search(rx,r['x'][:170])]))
# ---- fictional characters, technology, companies
CH=best([r for r in ALL['char'] if re.search(r'\bfictional|character\b',r['x']) and len(r['t'].split())<=4])
F.add('char','char','Name a fictional character','culture',5,ans(CH),mx=5000)
for g,rx,p,q in (('marvel',r'Marvel','Name a Marvel Comics character',4),('dc',r'DC Comics|DC Universe','Name a DC Comics character',4),('disney',r'Disney','Name a Disney character',5),('startrek',r'Star Trek','Name a Star Trek character',3),('starwars',r'Star Wars','Name a Star Wars character',4),('simpsons',r'Simpsons','Name a character from The Simpsons',4),('soap',r'\bsoap opera','Name a soap opera character',2),('doctorwho',r'Doctor Who','Name a Doctor Who character',3),('middle',r'Tolkien|Middle-earth',"Name a character from Tolkien's Middle-earth",3),('shakespeare',r'Shakespeare','Name a character from a Shakespeare play',4),('dickens',r'Dickens','Name a character from a Charles Dickens book',3),('greek',r'Greek myth','Name a figure from Greek mythology',4),('game',r'video game','Name a video game character',4),('anime',r'\b(anime|manga)\b','Name an anime or manga character',4),('villain',r'\bvillain|antagonist','Name a fictional villain',4),('superhero',r'\bsuperhero','Name a superhero',5),('detective',r'\bdetective|police','Name a fictional detective or police officer',3)):
    F.add('char.world','char|world='+g,p,'culture',q,ans([r for r in CH if re.search(rx,r['full'])]),mn=18,mx=2500)
letters(F,CH,'char.start','char','a fictional character','culture',3)
TE=best(ALL['tech'])
for g,rx,p,q in (('proglang',r'\b(programming|scripting) language','Name a programming language',3),('os',r'\boperating system','Name a computer operating system',3),('browser',r'\bweb browser','Name a web browser',3),('social',r'\bsocial (network|media)|messaging|microblog','Name a social network or messaging app',4),('phone',r'\b(smartphone|phone|phablet)\b','Name a model of mobile phone',4),('console',r'\b(video game console|handheld game|game console|home console)','Name a video game console',4),('db',r'\bdatabase','Name a database system',1),('search',r'\bsearch engine','Name a search engine',2),('tablet',r'\btablet','Name a model of tablet computer',2),('camera',r'\bcamera','Name a model of camera',1),('laptop',r'\b(laptop|notebook|personal computer|home computer|microcomputer)','Name a model of computer',2),('linux',r'\bLinux distribution','Name a Linux distribution',1)):
    F.add('tech.kind','tech|kind='+g,p,'brands',q,ans([r for r in TE if re.search(rx,r['x'][:170],re.I)]),mn=14)
O=best([r for r in ALL['org'] if len(r['t'])<40])
for g,rx,p,q in (('airline',r'\bairlines?\b','Name an airline',5),('bank',r'\bbank\b','Name a bank',4),('carmaker',r'\b(automobile|car|automotive|vehicle) (manufacturer|company|maker|marque|brand)','Name a car manufacturer or brand',5),('fashion',r'\b(fashion|clothing|footwear|sportswear|apparel)','Name a clothing or fashion brand',5),('fastfood',r'\b(fast[ -]food|restaurant chain|chain of .{0,30}restaurants|coffeehouse|pizza)','Name a restaurant or fast food chain',5),('supermarket',r'\b(supermarket|grocery|hypermarket)','Name a supermarket chain',4),('retail',r'\b(retail|department store|stores?)\b','Name a shop or retail chain',5),('software',r'\bsoftware (company|developer|corporation)|technology company','Name a technology or software company',4),('beer',r'\b(brewery|brewing|beer)\b','Name a brewery or beer brand',4),('newspaper',r'\bnewspaper','Name a newspaper',4),('magazine',r'\bmagazine','Name a magazine',4),('toy',r'\btoy','Name a toy company or brand',3),('watch',r'\bwatch(es|maker)?\b','Name a watch brand',3),('chocolate',r'\b(chocolate|confectionery|candy)','Name a chocolate or sweet maker',4),('cosmetic',r'\b(cosmetics?|beauty|perfume|skin care)','Name a beauty or cosmetics brand',4),('website',r'\bwebsite|web portal','Name a website',5),('hotel',r'\bhotels?\b','Name a hotel chain or hotel company',3),('publisher',r'\bpublish(er|ing) (house|company)|book publisher','Name a book publisher',2),('studio',r'\b(film|animation|movie) (studio|production)','Name a film or animation studio',3),('gamedev',r'\bvideo game (developer|publisher|company)','Name a video game company',3),('label',r'\brecord label','Name a record label',2),('oil',r'\b(oil|petroleum|energy)\b','Name an oil or energy company',2),('pharma',r'\bpharmaceutical','Name a drug company',2),('telecom',r'\b(telecommunications?|mobile (phone|network))','Name a phone network or telecoms company',3),('insurance',r'\binsurance','Name an insurance company',2),('electronics',r'\belectronics','Name an electronics company',4),('appliance',r'\b(home appliance|furniture)','Name a furniture or home appliance company',3)):
    F.add('org.kind','org|kind='+g,p,'brands',q,ans([r for r in O if re.search(rx,r['x'][:200],re.I)]),mn=20,mx=2500)
oc=defaultdict(list)
for r in O:
    if re.search(r'\b(company|corporation|manufacturer|brand|retailer|chain|conglomerate|bank|airline|maker)\b',r['x'][:200]):
        for c in nats(r['x'],130): oc[c].append(r)
for c in oc: F.add('org.country','org|country='+c,f'Name {an(adj(c))} company or brand','brands',4 if c in('US','GB','JP','IN') else 3 if c in BIG|{'SE','CH','CN'} else 1,ans(oc[c]),mx=2500)
F.write(); sample(F,45)
