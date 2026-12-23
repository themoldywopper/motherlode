"""Book and author questions from goodbooks-10k (CC BY-SA 4.0). Popularity = number of ratings."""
import sys; sys.path.insert(0,'/home/claude/motherlode/tools/library/culture')
from common import *
import csv, pickle
rows=list(csv.DictReader(open(SRC+'/books.csv',encoding='utf-8')))
tags={r['tag_id']:r['tag_name'] for r in csv.DictReader(open(SRC+'/tags.csv',encoding='utf-8'))}
bt=defaultdict(Counter)
for r in csv.DictReader(open(SRC+'/book_tags.csv')): bt[r['goodreads_book_id']][tags[r['tag_id']]]+=max(0,int(r['count']))
META=re.compile(r'read|own|book|library|kindle|audio|favo|default|buy|wish|shelf|have|series|stars?$|finish|abandon|dnf|fiction$|novels?$|adult$|english|maybe|literature')
B=[]; seen={}
for r in rows:
    t=r['title'].strip(); m=re.match(r'^(.*?)\s*\(([^()]*?)(?:,? (?:#|Book |Vol\.? ?)([\d.\-–, &]+))?\)\s*$',t)
    ser=num=None
    if m and m.group(3): t,ser,num=m.group(1).strip(),m.group(2).strip(' ,;:'),m.group(3)
    elif m and len(m.group(1))>3: t=m.group(1).strip()
    if num and re.search(r'[-–&,]',num): continue
    if re.search(r'box(ed)? ?set|collection|omnibus|bundle|trilogy|complete (series|set|works)|sampler|volumes? \d+ ?- ?\d|calendar|coloring',t,re.I) and int(r['ratings_count'])<150000: continue
    tg=bt[r['goodreads_book_id']]; top=max([c for k,c in tg.items() if not META.search(k)] or [1])
    ero=sum(c for k,c in tg.items() if re.search(r'erotic|bdsm|smut|menage|kink|adult-only|porn',k))
    if ero>0.06*top or bad(t): continue
    try: y=int(float(r['original_publication_year']))
    except: y=None
    au=[x.strip() for x in r['authors'].split(',')]
    al=[]; o=re.sub(r'\s*\((hardcover|paperback|[^)]*#[^)]*)\)\s*$','',r['original_title'],flags=re.I).strip()
    if o and nkey(o)!=nkey(t) and re.search(r'[A-Za-z]{2}',o) and len(o)<80: al.append(o)
    if ser and num and num.isdigit(): al+= [f'{ser} {num}',f'{ser} book {num}']
    for x in [t]+al[:1]: al+=title_aliases(x)
    n=int(r['ratings_count']); k=(nkey(t),au[0])
    if k in seen: continue
    seen[k]=1; B.append(dict(t=t,al=al,y=y,au=re.sub(r'\s+',' ',au[0]),n=n,tg=tg,top=top,ser=ser,lang=r['language_code'],aus=au))
B.sort(key=lambda b:-b['n']); print(len(B))
pickle.dump([dict(b,tg=dict(b['tg'])) for b in B],open(WORK+'/goodbooks.pkl','wb'))
F=Fam('books')
def ans(bs): return [(b['t'],b['al']) for b in bs]
def share(b,ks): return max(b['tg'].get(k,0) for k in ks)/b['top']
def genre(ks,th): return [b for b in B if share(b,ks)>=th]
G=[ # id, phrase, tags, threshold, q
('fantasy','fantasy novel',['fantasy'],.45,5),('scifi','science fiction novel',['science-fiction','sci-fi','scifi'],.35,5),('horror','horror novel',['horror'],.3,5),
('mystery','mystery or detective novel',['mystery','mysteries','detective'],.55,5),('thriller','thriller novel',['thriller','thrillers','suspense'],.5,4),('romance','romance novel',['romance'],.6,4),
('historical','historical novel',['historical-fiction'],.4,4),('ya','young adult novel',['young-adult','ya'],.6,5),('children','children\'s book',['children','childrens','children-s','children-s-books','childrens-books'],.35,5),
('picture','picture book for children',['picture-books','picture-book'],.3,4),('comic','graphic novel or comic book',['graphic-novels','comics','graphic-novel'],.4,4),('memoir','memoir or autobiography',['memoir','memoirs','autobiography'],.35,4),
('biography','biography',['biography','biographies'],.45,3),('selfhelp','self-help book',['self-help','self-improvement','personal-development'],.3,4),('business','business or money book',['business','finance','management','economics'],.3,3),
('popsci','popular science book',['science','popular-science'],.4,3),('historynf','non-fiction history book',['history'],.55,3),('philosophy','philosophy book',['philosophy'],.4,3),('poetry','book of poetry',['poetry','poems'],.4,3),
('play','play you can buy as a book',['plays','theatre','play'],.35,4),('classic','classic novel',['classics','classic'],.7,5),('dystopia','dystopian novel',['dystopian','dystopia'],.3,5),('vampire','book about vampires',['vampires','vampire'],.25,5),
('truecrime','true crime book',['true-crime'],.25,3),('humour','funny book',['humor','humour','funny'],.5,3),('short','short story collection',['short-stories','short-story'],.4,3),('christian','Christian book',['christian','christian-fiction','christianity'],.35,3),
('ww2','book set during World War II',['wwii','world-war-ii','ww2','world-war-2','holocaust'],.12,4),('lgbt','book with LGBT characters or themes',['lgbt','gay','lgbtq','glbt','queer','lesbian'],.15,3),('steampunk','steampunk book',['steampunk'],.15,2),
('magicreal','magical realism novel',['magical-realism','magic-realism'],.12,2),('postapoc','post-apocalyptic novel',['post-apocalyptic','apocalyptic','apocalypse'],.15,4),('timetravel','book about time travel',['time-travel'],.15,4),
('zombie','book about zombies',['zombies','zombie'],.12,3),('ghost','book about ghosts',['ghosts','ghost','ghost-stories'],.12,3),('witch','book about witches or wizards',['witches','wizards','witchcraft'],.1,4),('dragon','book with dragons in it',['dragons','dragon'],.08,4),
('werewolf','book about werewolves or shapeshifters',['werewolves','shifters','shapeshifters'],.12,3),('angels','book about angels or demons',['angels','demons'],.12,3),('faerie','book about fairies or fae',['faeries','fairies','fae','faerie'],.1,3),
('fairytale','fairy tale or fairy tale retelling',['fairy-tales','fairytales','fairy-tale','retellings','fairy-tale-retellings'],.15,3),('myth','book based on mythology',['mythology','myths','greek-mythology'],.15,4),('arthur','book about King Arthur',['arthurian','king-arthur','arthurian-legend'],.05,2),
('space','book set in space',['space','space-opera','space-travel'],.1,4),('alien','book about aliens',['aliens'],.08,3),('robot','book about robots or AI',['robots','artificial-intelligence','ai','androids'],.05,3),('spy','spy novel',['espionage','spy','spies','spy-thriller'],.12,4),
('legal','legal thriller or courtroom novel',['legal-thriller','legal','law','lawyers','legal-thrillers'],.12,3),('war','book about war',['war','military','war-fiction'],.25,4),('western','western novel',['western','westerns'],.15,3),('sport','book about sport',['sports','sport','baseball','football','basketball','running'],.15,3),
('food','book about food or cooking',['food','cooking','cookbooks','cookbook','foodie','culinary'],.15,3),('travel','travel book',['travel','travelogue'],.25,3),('music','book about music or musicians',['music','rock-n-roll','musicians'],.1,3),('art','book about art or artists',['art','artists'],.1,2),
('psychology','psychology book',['psychology'],.35,3),('politics','book about politics',['politics','political','political-science'],.2,3),('religion','book about religion or faith',['religion','theology','spirituality'],.35,3),('feminism','feminist book',['feminism','feminist','women-s-studies'],.1,3),
('dog','book about dogs',['dogs','dog'],.08,4),('cat','book about cats',['cats','cat'],.05,3),('horse','book about horses',['horses','horse'],.05,2),('animals','book with animal characters',['animals','animal'],.2,4),('pirate','book about pirates',['pirates','pirate'],.05,3),
('school','book set at a school',['boarding-school','school','high-school','school-story'],.3,4),('royal','book about kings, queens or royalty',['royalty','kings-and-queens','tudor','tudors','queens','monarchy'],.05,3),('serial','book about a serial killer',['serial-killers','serial-killer'],.08,3),
('mental','book about mental health',['mental-illness','mental-health','depression'],.08,3),('christmas','book set at Christmas',['christmas','holiday','holidays'],.1,3),('superhero','superhero comic or book',['superheroes','superhero','batman','marvel','dc-comics'],.15,4),('manga','manga series',['manga'],.4,4),
('race','book about racism or civil rights',['race','racism','civil-rights','african-american','slavery'],.1,3),('crimefamily','book about gangsters or the mafia',['mafia','organized-crime','gangsters','mob'],.05,2),('sea','book set at sea',['sea','ocean','sailing','ships','maritime','nautical'],.04,3),('technology','book about computers or technology',['technology','computers','programming','hackers','computer-science','tech'],.08,3),
('nature','nature or environment book',['nature','environment','ecology','natural-history'],.12,3),('gothic','gothic novel',['gothic','gothic-fiction'],.12,3),('satire','satirical novel',['satire','satirical'],.12,3),('regency','regency romance',['regency','regency-romance','historical-romance'],.4,2),('chicklit','chick lit novel',['chick-lit','chicklit'],.6,3),('cyberpunk','cyberpunk novel',['cyberpunk'],.06,2)]
for g,ph,ks,th,q in G:
    bs=genre(ks,th); F.add('book.theme','book|theme='+g,'Name '+an(ph),'books',q if len(bs)>=30 else min(q,3),ans(bs))
P=[('india','India'),('africa','Africa'),('japan','Japan'),('china','China'),('russia','Russia'),('france','France'),('italy','Italy'),('ireland','Ireland'),('scotland','Scotland'),('australia','Australia'),('germany','Germany'),('spain','Spain'),('london','London'),('paris','Paris'),('new-york','New York'),('england','England'),('middle-east','the Middle East'),('egypt','Egypt'),('greece','Greece'),('canada','Canada'),('chicago','Chicago'),('california','California'),('texas','Texas'),('boston','Boston'),('afghanistan','Afghanistan'),('iran','Iran'),('latin-america','Latin America'),('alaska','Alaska'),('south-africa','South Africa'),('sweden','Sweden'),('florida','Florida'),('new-orleans','New Orleans'),('maine','Maine')]
X={'new-york':['nyc','new-york-city'],'middle-east':['middle-eastern'],'latin-america':['south-america','latin-american'],'russia':['russian'],'japan':['japanese'],'england':['uk'],'sweden':['swedish'],'china':['chinese']}
for k,n in P:
    bs=genre([k]+X.get(k,[]),.06 if k!='england' else .15); F.add('book.place','book|set='+slug(n),f'Name a book set in or about {n}','books',3 if len(bs)>=40 else 2,ans(bs),[f'Name a book that takes place in {n} or is about it'])
def dec(y): return y//10*10
for d in range(1800,2020,10):
    bs=[b for b in B if b['y'] and dec(b['y'])==d]; F.add('book.decade','book|decade='+str(d),f'Name a book first published in the {d}s','books',4 if d>=1990 else 3,ans(bs))
for a,b_,n,q in((1500,1599,'16th century',2),(1600,1699,'17th century',2),(1700,1799,'18th century',3),(1800,1899,'19th century',4)):
    F.add('book.century','book|century='+n[:2],f'Name a book first published in the {n}','books',q,ans([b for b in B if b['y'] and a<=b['y']<=b_]),complete=False)
F.add('book.century','book|before1500','Name a book written before the year 1500','books',3,ans([b for b in B if b['y'] and b['y']<1500]))
for y in range(1900,2018):
    bs=[b for b in B if b['y']==y]; F.add('book.year','book|year='+str(y),f'Name a book first published in {y}','books',3 if y>=2000 else 2,ans(bs))
g2=[('fantasy','fantasy novel',4),('scifi','science fiction novel',4),('horror','horror novel',4),('mystery','mystery or detective novel',3),('thriller','thriller novel',3),('romance','romance novel',3),('historical','historical novel',3),('ya','young adult novel',4),('children','children\'s book',4),('comic','graphic novel or comic book',3),('memoir','memoir or autobiography',2),('classic','classic novel',4)]
Gd={g[0]:g for g in G}
for g,ph,q in g2:
    bs=genre(Gd[g][2],Gd[g][3])
    for d in range(1900,2020,10): F.add('book.genredecade',f'book|theme={g}|decade={d}',f'Name {an(ph)} first published in the {d}s','books',q-(d<1980),ans([b for b in bs if b['y'] and dec(b['y'])==d]))
let=defaultdict(list)
for b in B:
    k=norm(b['t'])[:1].upper()
    if k.isalpha() and k.isascii(): let[k].append(b)
for L,bs in sorted(let.items()): F.add('book.letter','book|letter='+L,f'Name a book whose title starts with the letter {L}','books',4 if len(bs)>150 else 3,ans(bs),[f'Name a book title beginning with {L}'])
for g in ('fantasy','scifi','children','ya','mystery','romance','classic','thriller','horror'):
    gs=genre(Gd[g][2],Gd[g][3]); l2=defaultdict(list)
    for b in gs: l2[norm(b['t'])[:1].upper()].append(b)
    for L,bs in sorted(l2.items()):
        if L.isalpha() and L.isascii() and len(bs)>=25: F.add('book.genreletter',f'book|theme={g}|letter={L}',f'Name {an(Gd[g][1])} whose title starts with {L}','books',2+(len(bs)>70),ans(bs))
STOP=set('the a an of and in to for on with at from by is it my i me you your be not no or as s t his her what how all this that we are was one do up out if so when who into our but their they'.split())
w=defaultdict(list)
for b in B:
    for x in set(norm(b['t']).split())-STOP: w[x].append(b)
def singular(x): return x[:-1] if x.endswith('s') and not x.endswith('ss') and x[:-1] in w else None
for x,bs in sorted(w.items(),key=lambda z:-len(z[1])):
    if len(bs)<20 or len(x)<3: continue
    F.add('book.word','book|word='+x,f'Name a book with the word "{x}" in the title','books',4 if len(bs)>45 or sum(b['n'] for b in bs[:5])>1500000 else 3,ans(bs))
one=[b for b in B if len(b['t'].split())==1 and b['t'].isascii()]
F.add('book.shape','book|oneword','Name a book with a one-word title','books',5,ans(one))
F.add('book.shape','book|name','Name a novel named after its main character','books',4,ans([b for b in B if b['t'] in set('''Jane Eyre;David Copperfield;Oliver Twist;Emma;Anna Karenina;Harry Potter and the Sorcerer's Stone;Matilda;Coraline;Eragon;Dracula;Frankenstein;Don Quixote;Robinson Crusoe;Moby-Dick or, the Whale;Peter Pan;The Great Gatsby;Carrie;Dolores Claiborne;Rebecca;Mrs. Dalloway;Madame Bovary;Ethan Frome;Forrest Gump;Percy Jackson and the Olympians;Siddhartha;Heidi;Pollyanna;Pippi Longstocking;Anne of Green Gables;Little Dorrit;Nicholas Nickleby;The Curious Case of Benjamin Button;Tess of the D'Urbervilles;Jude the Obscure;Silas Marner;Adam Bede;Daniel Deronda;Barchester Towers;Lorna Doone;Agnes Grey;Shirley;Kim;Lord Jim;Zuleika Dobson;Rob Roy;Ivanhoe;Clarissa, or, the History of a Young Lady;Pamela;Moll Flanders;Joseph Andrews;Tristram Shandy;Candide;Emil and the Detectives;Doctor Zhivago;Stuart Little;Charlie and the Chocolate Factory;James and the Giant Peach;Danny the Champion of the World;Mary Poppins;Winnie-the-Pooh;Ramona Quimby, Age 8;Harriet the Spy;Elantris;Artemis Fowl;Christine;Cujo;Coriolanus;Hamlet;Macbeth;Othello;King Lear;Romeo and Juliet;Eleanor & Park;Eleanor Oliphant Is Completely Fine;Oscar and Lucinda;Mr Norrell;Jonathan Strange & Mr Norrell;Stargirl;Uglies;Where'd You Go, Bernadette;Olive Kitteridge;Beowulf;Oedipus Rex;Antigone;Medea;Hedda Gabler;Uncle Vanya;Eugene Onegin;Rosemary's Baby;Will Grayson, Will Grayson;Simon vs. the Homo Sapiens Agenda;Miss Peregrine’s Home for Peculiar Children;Captain Corelli's Mandolin;Harold and the Purple Crayon;Clifford the Big Red Dog;Curious George;Madeline;Eloise;Corduroy;Babar;Ella Enchanted;Sarah, Plain and Tall;Mrs. Frisby and the Rats of NIMH;Bunnicula: A Rabbit-Tale of Mystery;Redwall;Mossflower;Tuck Everlasting;Ralph S. Mouse;Fantastic Mr. Fox;Esio Trot;George's Marvellous Medicine;The BFG'''.split(';'))]))
num=re.compile(r'\b(\d+|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|fourteen|sixteen|seventeen|twenty|thirty|forty|fifty|hundred|thousand|million|first|second|third|fourth|fifth|sixth|seventh|eighth|ninth|tenth|eleventh|twelfth|thirteenth|\d+(st|nd|rd|th))\b',re.I)
F.add('book.shape','book|number','Name a book with a number in its title','books',5,ans([b for b in B if num.search(b['t'])]))
def wl(ws): 
    r=re.compile(r'\b('+'|'.join(ws)+r')s?\b',re.I); return [b for b in B if r.search(b['t'])]
F.add('book.shape','book|colour','Name a book with a colour in its title','books',4,ans(wl('red blue green yellow orange purple pink black white grey gray brown gold golden silver scarlet crimson violet ivory amber emerald ruby indigo turquoise'.split())),['Name a book with a color in its title'])
F.add('book.shape','book|animal','Name a book with an animal in its title','books',5,ans(wl('cat dog bird mockingbird mouse horse wolf fox lion tiger bear rabbit pig monkey elephant dragonfly butterfly spider snake crow raven owl eagle hawk swan duck goose chicken lamb sheep cow bull deer rat frog fish whale shark dolphin turtle hornet bee ant caterpillar hippo giraffe llama penguin sparrow falcon stallion pony hound puppy kitten hare badger weasel otter hedgehog worm beetle moth crab lobster oyster seal dove cuckoo nightingale peacock flamingo zebra leopard panther jackal coyote goat donkey ox buffalo bison crocodile alligator dinosaur'.split())))
F.add('book.shape','book|family','Name a book with a family member in its title','books',4,ans(wl('mother father sister brother son daughter wife husband aunt uncle grandmother grandfather cousin mom dad mum child baby twin'.split())),['Name a book with a relative (mother, son, wife...) in its title'])
F.add('book.shape','book|time','Name a book with a time word (day, night, year...) in its title','books',4,ans(wl('day night year month week hour minute morning evening midnight noon summer winter spring autumn january february march april may june july august september october november december monday tuesday wednesday thursday friday saturday sunday century tomorrow yesterday today'.split())))
F.add('book.shape','book|question','Name a book whose title ends with a question mark','books',2,ans([b for b in B if b['t'].endswith('?')]))
F.add('book.shape','book|nature','Name a book with a weather or sky word in its title','books',4,ans(wl('sun moon star sky storm wind rain snow cloud thunder lightning ice fire frost fog mist rainbow sunset sunrise sunshine moonlight'.split())))
F.add('book.shape','book|body','Name a book with a body part in its title','books',4,ans(wl('heart hand eye blood bone head face skin hair tooth teeth nose ear arm leg foot feet finger brain mouth lip tongue neck shoulder knee skull belly'.split())))
F.add('book.shape','book|food','Name a book with a food or drink in its title','books',4,ans(wl('chocolate apple peach bread cake pie cheese egg honey sugar salt pepper wine beer coffee tea milk butter chicken pizza potato soup rice orange lemon cherry strawberry plum grape biscuit cookie muffin pancake spaghetti bean pea ham bacon meatball cinnamon ginger vanilla caramel cream'.split())))
F.add('book.shape','book|girl','Name a book with "girl", "boy", "man" or "woman" in its title','books',5,ans(wl(['girl','boy','man','woman','men','women'])))
# authors
A=defaultdict(list)
def cname(a): return re.sub(r'(?<=[A-Z]\.)(?=[A-Z])',' ',a).replace(' Jr.','').strip()
for b in B:
    if b['au'] in('Anonymous','Various','Unknown','NOT A BOOK'): continue
    A[cname(b['au'])].append(b)
fame={a:sum(b['n'] for b in bs) for a,bs in A.items()}
AL={'J. K. Rowling':['JK Rowling','Rowling','Robert Galbraith','Joanne Rowling'],'J. R. R. Tolkien':['JRR Tolkien','Tolkien'],'George R. R. Martin':['GRRM','George Martin'],'Dr. Seuss':['Doctor Seuss','Seuss','Theodor Geisel'],'Kurt Vonnegut':['Vonnegut'],'Mark Twain':['Twain','Samuel Clemens'],'William Shakespeare':['Shakespeare'],'George Orwell':['Orwell','Eric Blair'],'Charles Dickens':['Dickens'],'Ernest Hemingway':['Hemingway'],'F. Scott Fitzgerald':['Fitzgerald','Scott Fitzgerald'],'Fyodor Dostoyevsky':['Dostoevsky','Dostoyevsky','Dostoevski','Dostoyevski'],'Leo Tolstoy':['Tolstoy','Lev Tolstoy'],'Robert Galbraith':['JK Rowling'],'Richard Bachman':['Stephen King'],'C. S. Lewis':['CS Lewis'],'Arthur Conan Doyle':['Conan Doyle','Sir Arthur Conan Doyle'],'Antoine de Saint-Exupéry':['Saint Exupery'],'Gabriel García Márquez':['Garcia Marquez','Marquez'],'Lewis Carroll':['Charles Dodgson'],'J. D. Robb':['Nora Roberts'],'Lemony Snicket':['Daniel Handler'],'Hans Christian Andersen':['HC Andersen']}
sur=Counter(a.split()[-1] for a in A)
def aal(a):
    z=list(AL.get(a,[])); t=a.split()
    if len(t)>1 and (sur[t[-1]]==1 or fame[a]==max(fame[x] for x in A if x.split()[-1]==t[-1])) and len(t[-1])>3: z.append(t[-1])
    if len(t)>2: z.append(t[0]+' '+t[-1])
    if re.match(r'^([A-Z]\. )+',a): z.append(a.replace('. ','').replace('.','') if a.count('.')>1 else a.replace('.',''))
    return z
AR=sorted(A,key=lambda a:-fame[a]); aliasA={a:aal(a) for a in AR}
def aans(l): return [(a,aliasA[a]) for a in l]
F.add('author.any','author|any','Name an author','books',5,aans(AR),['Name a writer of books'])
sl=defaultdict(list); fl=defaultdict(list); fn=defaultdict(list)
for a in AR:
    s=strip_acc(a.split()[-1])[:1].upper(); f=strip_acc(a)[:1].upper(); sl[s].append(a); fl[f].append(a); fn[a.split()[0]].append(a)
for L in sorted(sl):
    if L.isalpha(): F.add('author.surname','author|surname='+L,f'Name an author whose surname starts with {L}','books',4 if len(sl[L])>90 else 3,aans(sl[L]),[f'Name a writer whose last name begins with {L}'])
for L in sorted(fl):
    if L.isalpha(): F.add('author.firstletter','author|first='+L,f'Name an author whose first name starts with {L}','books',4 if len(fl[L])>90 else 3,aans(fl[L]))
for n,l in fn.items():
    if len(l)>=20 and len(n)>2 and '.' not in n: F.add('author.firstname','author|firstname='+n,f'Name an author whose first name is {n}','books',3,aans(l))
F.add('author.initials','author|initials','Name an author who uses initials instead of a first name','books',4,aans([a for a in AR if re.match(r'^[A-Z]\. ?[A-Z]\. ',a)]))
for g,ph,q in [('fantasy','fantasy novels',5),('scifi','science fiction',4),('horror','horror novels',4),('mystery','mystery or detective novels',4),('thriller','thrillers',4),('romance','romance novels',4),('historical','historical novels',3),('ya','young adult novels',4),('children',"children's books",5),('comic','comics or graphic novels',3),('memoir','a memoir or autobiography',3),('selfhelp','self-help books',3),('popsci','popular science books',3),('historynf','non-fiction history books',3),('poetry','poetry',4),('play','plays',3),('classic','a classic novel',5),('humour','funny books',3),('short','short stories',3),('business','business books',2),('philosophy','philosophy',3),('chicklit','chick lit',2),('spy','spy novels',3),('dystopia','a dystopian novel',3),('christian','Christian books',2)]:
    bs=genre(Gd[g][2],Gd[g][3]); f=Counter()
    for b in bs:
        if b['au'] not in('Anonymous','Various','Unknown'): f[cname(b['au'])]+=b['n']
    F.add('author.genre','author|theme='+g,f'Name an author who has written {ph}','books',q,aans([a for a,_ in f.most_common()]))
for d in range(1850,2020,10):
    f=Counter()
    for b in B:
        if b['y'] and dec(b['y'])==d and b['au'] not in('Anonymous','Various','Unknown'): f[cname(b['au'])]+=b['n']
    F.add('author.decade',f'author|decade={d}',f'Name an author who published a book in the {d}s','books',4 if d>=1990 else 2,aans([a for a,_ in f.most_common()]))
# series
S=defaultdict(list)
for b in B:
    if b['ser']: S[re.sub(r'\s*(Series|Trilogy|Saga)$','',b['ser'])].append(b)
sr=sorted(S,key=lambda s:-sum(b['n'] for b in S[s]))
F.add('book.series','bookseries|any','Name a series of books','books',5,[(s,[]) for s in sr if not bad(s)],['Name a book series'])
F.write(); sample(F,14)
pickle.dump((fame,aliasA),open(WORK+'/authors.pkl','wb'))
