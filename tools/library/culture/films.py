"""Film and actor questions from the merged film database (see filmdb.py)."""
import sys; sys.path.insert(0,'/home/claude/motherlode/tools/library/culture')
from common import *
import pickle, csv
DATA='/home/claude/motherlode/tools/library/culture/data'
L=pickle.load(open(WORK+'/films.pkl','rb')); L=[r for r in L if re.search(r'[A-Za-z0-9]',r['t']) and 1900<=r['y']<=2026]
def rd(f,sep): return [x.strip() for x in open(DATA+'/'+f,encoding='utf-8').read().replace('\n',sep).split(sep) if x.strip()]
KF={}; [KF.setdefault(nkey(t),i) for i,t in enumerate(rd('known_films.txt',';'))]; NK=len(KF)
KI={}; [KI.setdefault(nkey(t),i) for i,t in enumerate(rd('known_indian.txt',';'))]
KA={}; [KA.setdefault(a,i) for i,a in enumerate(rd('known_actors.txt',';'))]
IS=['Shah Rukh Khan','Amitabh Bachchan','Salman Khan','Aamir Khan','Akshay Kumar','Priyanka Chopra','Deepika Padukone','Hrithik Roshan','Aishwarya Rai','Rajinikanth','Ranbir Kapoor','Ranveer Singh','Alia Bhatt','Katrina Kaif','Kareena Kapoor','Kajol','Madhuri Dixit','Sridevi','Ajay Devgn','Prabhas','Vijay','Allu Arjun','Kamal Haasan','Mohanlal','Mammootty','Mahesh Babu','Ram Charan','N. T. Rama Rao Jr.','Anushka Sharma','Shahid Kapoor','Saif Ali Khan','Varun Dhawan','Tiger Shroff','Kartik Aaryan','Ayushmann Khurrana','Rajkummar Rao','Vicky Kaushal','Kiara Advani','Shraddha Kapoor','Kriti Sanon','Rashmika Mandanna','Nayanthara','Samantha Ruth Prabhu','Suriya','Dhanush','Vikram','Ajith Kumar','Chiranjeevi','Pawan Kalyan','Nagarjuna','Venkatesh','Dharmendra','Rajesh Khanna','Hema Malini','Rekha','Rishi Kapoor','Raj Kapoor','Dev Anand','Dilip Kumar','Guru Dutt','Madhubala','Nargis','Meena Kumari','Waheeda Rehman','Zeenat Aman','Jaya Bachchan','Shammi Kapoor','Shashi Kapoor','Vinod Khanna','Sunil Dutt','Sanjay Dutt','Anil Kapoor','Jackie Shroff','Govinda','Sunny Deol','Bobby Deol','Suniel Shetty','Mithun Chakraborty','Juhi Chawla','Karisma Kapoor','Raveena Tandon','Preity Zinta','Rani Mukerji','Sushmita Sen','Bipasha Basu','Vidya Balan','Kangana Ranaut','Sonam Kapoor','Sonakshi Sinha','Taapsee Pannu','Tabu','Manisha Koirala','Kajal Aggarwal','Tamannaah Bhatia','Shruti Haasan','Trisha Krishnan','Anushka Shetty','Irrfan Khan','Nawazuddin Siddiqui','Pankaj Tripathi','Manoj Bajpayee','Naseeruddin Shah','Om Puri','Paresh Rawal','Anupam Kher','Boman Irani','Johnny Lever','Rajpal Yadav','Farhan Akhtar','Abhishek Bachchan','John Abraham','Emraan Hashmi','Arshad Warsi','Riteish Deshmukh','Sushant Singh Rajput','Sidharth Malhotra','Arjun Kapoor','Jacqueline Fernandez','Parineeti Chopra','Fahadh Faasil','Dulquer Salmaan','Prithviraj Sukumaran','Vijay Sethupathi','Karthi','Sivakarthikeyan','Nani','Vijay Deverakonda','Yash','Sudeep','Puneeth Rajkumar','Rajkumar','Sivaji Ganesan','M. G. Ramachandran','N. T. Rama Rao','Akkineni Nageswara Rao','Prem Nazir','Uttam Kumar','Soumitra Chatterjee','Suchitra Sen','Prosenjit Chatterjee','Jeetendra','Rajendra Kumar','Biswajit','Manoj Kumar','Shatrughan Sinha','Sanjeev Kumar','Amol Palekar','Parveen Babi','Asha Parekh','Sharmila Tagore','Mumtaz','Sadhana','Vyjayanthimala','Nutan','Helen','Smita Patil','Shabana Azmi','Dimple Kapadia','Tina Munim','Poonam Dhillon','Padmini Kolhapure','Jaya Prada','Neetu Singh','Prakash Raj','Kay Kay Menon','Akshaye Khanna','R. Madhavan','Arjun Rampal','Kunal Khemu','Tusshar Kapoor','Shreyas Talpade','Sharman Joshi','Kay Kay Menon','Danny Denzongpa','Amrish Puri','Shakti Kapoor','Gulshan Grover','Kader Khan','Asrani','Silambarasan','Jyothika','Simran','Khushbu','Revathi','Meena','Ramya Krishnan','Suresh Gopi','Dileep','Jayaram','Kunchacko Boban','Nivin Pauly','Tovino Thomas','Ravi Teja','Nandamuri Balakrishna','Rana Daggubati','Prabhu Deva','Sarathkumar','Vijayakanth','Arjun Sarja','Karthik','Prabhu','Upendra','Shiva Rajkumar','Darshan','Ambareesh','Vishnuvardhan']
KIA={a:i for i,a in enumerate(dict.fromkeys(IS))}
CN={'CN':('Chinese',),'HK':('Hong Kong',)}
best=defaultdict(float)
for r in L:
    k=nkey(r['t'])
    if (k in KF and ('US' in r['nat'] or 'GB' in r['nat'] or not r['nat'] or 'IN' not in r['nat'])) : best[k]=max(best[k],r['b'] or (22000 if r['mj'] and r['y']>2017 else 1))
bi=defaultdict(float)
for r in L:
    k=nkey(r['t'])
    if k in KI and 'IN' in r['nat']: bi[k]=max(bi[k],r['b'] or 1)
def fw(a):
    i=KA.get(a); 
    if i is not None: return 3.2 if i<60 else 2.4 if i<180 else 1.6
    i=KIA.get(a); return 0 if i is None else (1.6 if i<50 else 1.0 if i<130 else .5)
def pop(r):
    b=r['b']; s=10*math.log(b) if b else (76+min(r['x'],1500)*.008 if r['mj'] else 66)
    s+=min(8,sum(fw(a) for a in r['cast'][:5]))
    if 'US' in r['nat'] or 'GB' in r['nat']: s+=4
    if 'short' in r['g']: s-=12
    s+=max(-3,min(5,(r['y']-1970)/10)); k=nkey(r['t'])
    if k in KF and best[k]>0 and not('IN' in r['nat'] and 'US' not in r['nat']):
        q=(r['b'] or (22000 if r['mj'] and r['y']>2017 else 1))/best[k]; s+=(45+45*(1-KF[k]/NK))*(1 if q>.98 else .55*q if q>.25 else 0)
    if k in KI and 'IN' in r['nat']:
        q=(r['b'] or 1)/bi[k]; s+=(38+30*(1-KI[k]/len(KI)))*(1 if q>.98 else .3*q)
    if r.get('new'): s+=26
    return s
for r in L: r['p']=pop(r)
L.sort(key=lambda r:-r['p'])
XA={"Harry Potter and the Sorcerer's Stone":["Harry Potter and the Philosopher's Stone",'Harry Potter','Harry Potter 1'],'Harry Potter and the Chamber of Secrets':['Chamber of Secrets','Harry Potter 2'],'Harry Potter and the Prisoner of Azkaban':['Prisoner of Azkaban','Harry Potter 3'],'Harry Potter and the Goblet of Fire':['Goblet of Fire','Harry Potter 4'],'Harry Potter and the Order of the Phoenix':['Order of the Phoenix','Harry Potter 5'],'Harry Potter and the Half-Blood Prince':['Half Blood Prince','Harry Potter 6'],'Harry Potter and the Deathly Hallows – Part 1':['Harry Potter 7','Deathly Hallows'],'Harry Potter and the Deathly Hallows – Part 2':['Harry Potter 8','Deathly Hallows 2'],'Star Wars':['A New Hope','Star Wars Episode IV','Star Wars 4','Star Wars A New Hope'],'The Empire Strikes Back':['Star Wars Episode V','Star Wars 5','Star Wars: The Empire Strikes Back'],'Return of the Jedi':['Star Wars Episode VI','Star Wars 6','Star Wars: Return of the Jedi'],'E.T. the Extra-Terrestrial':['ET'],'The Lord of the Rings: The Fellowship of the Ring':['LOTR','Lord of the Rings 1','LOTR 1'],'The Lord of the Rings: The Two Towers':['Lord of the Rings 2','LOTR 2'],'The Lord of the Rings: The Return of the King':['Lord of the Rings 3','LOTR 3'],'Seven':['Se7en'],'Seven Samurai':['The Seven Samurai'],'Pirates of the Caribbean: The Curse of the Black Pearl':['Pirates of the Caribbean 1','POTC'],"The Avengers":['Avengers','Avengers Assemble','Marvel Avengers'],'Terminator 2: Judgment Day':['T2'],'Raiders of the Lost Ark':['Indiana Jones','Indiana Jones and the Raiders of the Lost Ark'],'Dilwale Dulhania Le Jayenge':['DDLJ'],'Kabhi Khushi Kabhie Gham...':['K3G','Kabhi Khushi Kabhie Gham'],'Kuch Kuch Hota Hai':['KKHH'],'Zindagi Na Milegi Dobara':['ZNMD'],'Yeh Jawaani Hai Deewani':['YJHD'],'Hum Aapke Hain Koun..!':['HAHK'],'3 Idiots':['Three Idiots'],'Baahubali: The Beginning':['Bahubali','Baahubali 1'],'Baahubali 2: The Conclusion':['Bahubali 2'],'K.G.F: Chapter 1':['KGF','KGF 1','KGF Chapter 1'],'K.G.F: Chapter 2':['KGF 2','KGF Chapter 2'],'Munna Bhai M.B.B.S.':['Munnabhai','Munna Bhai MBBS'],'Fast & Furious':['Fast and Furious 4'],'The Fast and the Furious':['Fast and Furious'],'Birdman':['Birdman or The Unexpected Virtue of Ignorance'],"Dr. Strangelove":['Doctor Strangelove'],'Monty Python and the Holy Grail':['Holy Grail'],"Life of Brian":["Monty Python's Life of Brian"],'Twilight':['The Twilight Saga: Twilight'],'The Hunger Games':['Hunger Games 1'],'Léon: The Professional':['Leon'],'WALL-E':['Wall E'],'Moulin Rouge!':['Moulin Rouge'],'The Nightmare Before Christmas':["Tim Burton's The Nightmare Before Christmas"],'Zootopia':['Zootropolis'],'Moana':['Vaiana'],'Gadar: Ek Prem Katha':['Gadar'],'M.S. Dhoni: The Untold Story':['MS Dhoni','Dhoni'],'Goliyon Ki Raasleela Ram-Leela':['Ram Leela','Ramleela']}
AC={}
def fa(r):
    k=id(r); a=AC.get(k)
    if a is None:
        t=r['t']; a=list(XA.get(t,()))
        al=title_aliases(t)
        if t.startswith('Mission: Impossible'): al=[x for x in al if nkey(x) not in('mission','impossible')]
        a+=al+[x for x in r['al'] if re.search(r'[A-Za-z]',x)][:3]; AC[k]=a
    return a
def ans(l):
    for r in l:
        if 'fa' not in r: r['fa']=fa(r)
    return [(r['t'],r['fa']) for r in l]
FP={'Dwayne Johnson':['The Rock','Dwayne The Rock Johnson'],'Arnold Schwarzenegger':['Arnie'],'Shah Rukh Khan':['SRK','Shahrukh Khan'],'Amitabh Bachchan':['Big B','Amitabh'],'Jennifer Lopez':['J.Lo'],'Robert Downey Jr.':['RDJ','Robert Downey'],'Leonardo DiCaprio':['Leo DiCaprio','Leo'],'Samuel L. Jackson':['Samuel Jackson'],'Michael B. Jordan':['Michael Jordan'],'Aishwarya Rai':['Aishwarya Rai Bachchan','Aishwarya Bachchan'],'Kareena Kapoor':['Kareena Kapoor Khan','Bebo'],'Priyanka Chopra':['Priyanka Chopra Jonas'],'N. T. Rama Rao Jr.':['Jr NTR','NTR Jr'],'N. T. Rama Rao':['NTR'],'Elliot Page':['Ellen Page'],'Samantha Ruth Prabhu':['Samantha'],'Trisha Krishnan':['Trisha'],'Tamannaah Bhatia':['Tamannaah'],'Ajith Kumar':['Ajith'],'Vijay':['Thalapathy Vijay','Joseph Vijay'],'Rajinikanth':['Rajnikanth','Thalaiva'],'Kamal Haasan':['Kamal Hassan'],'M. G. Ramachandran':['MGR'],'Nandamuri Balakrishna':['Balakrishna','Balayya'],'Hrithik Roshan':['Hrithik'],'Salman Khan':['Salman','Bhaijaan'],'Aamir Khan':['Aamir'],'Akshay Kumar':['Akshay'],'Ranbir Kapoor':['Ranbir'],'Deepika Padukone':['Deepika'],'Katrina Kaif':['Katrina'],'Zendaya':['Zendaya Coleman'],'Neil Patrick Harris':['NPH'],'Sarah Michelle Gellar':['Sarah Gellar'],'Joseph Gordon-Levitt':['Joseph Gordon Levitt'],'Philip Seymour Hoffman':['Philip Hoffman'],'Jean-Claude Van Damme':['JCVD','Van Damme'],'Daniel Day-Lewis':['Daniel Day Lewis'],'Catherine Zeta-Jones':['Catherine Zeta Jones'],'Marilyn Monroe':['Norma Jeane Mortenson'],'Lin-Manuel Miranda':['Lin Manuel Miranda'],'Chadwick Boseman':['Chadwick Boseman'],'Thandiwe Newton':['Thandie Newton'],'Timothée Chalamet':['Timothy Chalamet'],'Sylvester Stallone':['Sly Stallone'],'Robert De Niro':['Bobby De Niro']}
cnt=Counter(); score=defaultdict(float); films=defaultdict(list)
for r in L:
    for a in dict.fromkeys(r['cast'][:8]+r['cast2'][:6]): films[a].append(r); cnt[a]+=1
for a,l in films.items():
    top=sorted((max(0,r['p']-82) for r in l),reverse=True)[:12]; score[a]=sum(top)+5*math.log(len(l)+1)
    if a in KA: score[a]+=5000-6*KA[a]
    if a in KIA: score[a]+=2500-8*KIA[a]
rank={a:i for i,a in enumerate(sorted(films,key=lambda a:-score[a]))}
SUR=defaultdict(list)
for a in rank:
    if rank[a]<9000 and len(a.split())>1: SUR[strip_acc(a.replace(' Jr.','').split()[-1]).lower()].append(rank[a])
def persons(l):
    """surname alone is accepted only when, inside this question, it can only mean one well-known person"""
    c=Counter(strip_acc(a.replace(' Jr.','').split()[-1]).lower() for a in l if rank.get(a,10**9)<6000 or len(l)<400); out=[]
    for a in l:
        al=list(FP.get(a,())); t=a.replace(' Jr.','').split()
        if len(t)>1 and rank.get(a,10**9)<2500 and len(t[-1])>3 and c[strip_acc(t[-1]).lower()]<=1: al.append(t[-1])
        if len(t)>2 and len(t[0].strip('.'))>1: al.append(t[0]+' '+t[-1])
        if re.match(r'^([A-Z]\. ){2,}',a): al.append(re.sub(r'(?<=[A-Z])\. (?=[A-Z]\.)','',a).replace('.',''))
        out.append((a,al))
    return out
if __name__=='__main__':
    F=Fam('films')
    def qa(a):
        k=KA.get(a); 
        if k is not None: return 5 if k<70 else 4 if k<190 else 3
        k=KIA.get(a); 
        if k is not None: return 4 if k<8 else 3 if k<45 else 2
        return 3 if rank[a]<350 else 2 if rank[a]<1500 else 1
    A=sorted(films,key=lambda a:rank[a]); A=[a for a in A if len(films[a])>=20 and not bad(a) and (len(a.split())>1 or a in KIA or a in KA or cnt[a]>45)]
    print('actors with 20+ films',len(A)); lead=Counter()
    for r in L:
        for a in r['cast'][:4]: lead[a]+=1
    n=0
    for a in A:
        if n>=1300: break
        ind=a in KIA or sum('IN' in r['nat'] for r in films[a])>len(films[a])*.6
        n+=F.add('film.star','film|star='+slug(a),f'Name a film starring {a}','film',qa(a),ans(films[a]),[f'Name a movie with {a} in it'])
    n=0
    for a in A:
        if n>=620: break
        co=defaultdict(float)
        for r in films[a]:
            for b in dict.fromkeys(r['cast'][:8]+r['cast2'][:6]):
                if b!=a: co[b]=max(co[b],score[b])
        l=sorted(co,key=lambda b:-co[b])
        if len(l)>=40 and n<620: n+=F.add('actor.costar','actor|costar='+slug(a),f'Name an actor who has been in a film with {a}','film',max(1,qa(a)-1),persons(l),[f'Name a co-star of {a}'])
    # directors
    D=defaultdict(list)
    for r in L:
        for d in r['dir'][:3]: D[d].append(r)
    ds=sorted((d for d in D if len(D[d])>=12 and (len(d.split())>1 or d in('Priyadarshan','Sukumar','Hari'))),key=lambda d:-sum(sorted((max(0,r['p']-80) for r in D[d]),reverse=True)[:10]))
    KD='Steven Spielberg;Alfred Hitchcock;Christopher Nolan;Martin Scorsese;Quentin Tarantino;Tim Burton;James Cameron;Ridley Scott;Clint Eastwood;Stanley Kubrick;Woody Allen;Peter Jackson;Francis Ford Coppola;Ron Howard;Michael Bay;Spike Lee;David Fincher;Robert Zemeckis;Ang Lee;Charlie Chaplin;Rohit Shetty;Karan Johar;Sanjay Leela Bhansali;Yash Chopra;Satyajit Ray;Akira Kurosawa;Ingmar Bergman;Federico Fellini;Joel Coen;Guy Ritchie;Sam Raimi;Roman Polanski;Billy Wilder;John Ford;Howard Hawks;Oliver Stone;Danny Boyle;Hayao Miyazaki;George Lucas;Chris Columbus;David Lynch;Steven Soderbergh;Zack Snyder;Mel Brooks;Wes Craven;John Carpenter;Brian De Palma;Sidney Lumet;Orson Welles;Fritz Lang;Mani Ratnam;Anurag Kashyap;Priyadarshan;David Dhawan;Ram Gopal Varma;Mahesh Bhatt;Hrishikesh Mukherjee;S. S. Rajamouli;S. Shankar;Subhash Ghai;Wes Anderson;Tyler Perry;M. Night Shyamalan;Denis Villeneuve;Greta Gerwig'.split(';')
    n=0
    for d in dict.fromkeys([d for d in KD if d in D]+ds):
        if n>=520: break
        i=KD.index(d) if d in KD else 99; q=5 if i<5 else 4 if i<13 else 3 if i<62 else 2 if n<200 else 1
        n+=F.add('film.director','film|director='+slug(d),f'Name a film directed by {d}','film',q,ans(D[d]),[f'Name a movie made by director {d}'],complete=True)
    F.add('director.any','director|any','Name a film director','film',5,[(d,FP.get(d,[])+([d.split()[-1]] if i<60 else [])) for i,d in enumerate(dict.fromkeys([d for d in KD if d in D]+sorted((d for d in D if len(D[d])>=2 and len(d.split())>1),key=lambda d:-sum(sorted((max(0,r['p']-80) for r in D[d]),reverse=True)[:10]))[:5500]))])
    # years, decades, genres
    Y=defaultdict(list); DC=defaultdict(list); G=defaultdict(list); GD=defaultdict(list); GY=defaultdict(list)
    for r in L:
        d=r['y']//10*10; Y[r['y']].append(r); DC[d].append(r)
        for g in r['g']: G[g].append(r); GD[g,d].append(r); GY[g,r['y']].append(r)
    F.add('film.any','film|any','Name a film','film',5,ans(L[:9000]),['Name a movie'],mx=9000)
    for y,l in Y.items(): F.add('film.year',f'film|year={y}',f'Name a film released in {y}','film',5 if y>=2008 else 4 if y>=1980 else 3 if y>=1950 else 2,ans(l),[f'Name a movie that came out in {y}'],mx=3000)
    for d,l in DC.items(): F.add('film.decade',f'film|decade={d}',f'Name a film from the {d}s','film',5 if d>=1980 else 4 if d>=1950 else 3,ans(l),[f'Name a movie made in the {d}s'],mx=5000)
    PH={'action':'action film','adventure':'adventure film','animated':'animated film','biographical':'biographical film (biopic)','comedy':'comedy film','crime':'crime film','documentary':'documentary film','drama':'drama film','fantasy':'fantasy film','film noir':'film noir','historical':'historical film','horror':'horror film','martial arts':'martial arts film','musical':'musical film','mystery':'mystery film','romance':'romantic film','science fiction':'science fiction film','silent':'silent film','spy':'spy film','superhero':'superhero film','sports':'sports film','teen':'teen film','thriller':'thriller film','war':'war film','western':'western film','disaster':'disaster film','family':'family film','dance':'dance film','supernatural':'supernatural film'}
    QG={'action':5,'animated':5,'comedy':5,'horror':5,'superhero':5,'romance':5,'science fiction':5,'adventure':5,'war':4,'thriller':5,'musical':4,'family':5,'sports':4,'fantasy':5,'western':3,'crime':4,'drama':5,'teen':4,'spy':4,'disaster':4,'historical':4,'biographical':4,'mystery':3,'documentary':3,'martial arts':4,'dance':3,'supernatural':3,'silent':2,'film noir':2}
    for g,ph in PH.items():
        F.add('film.genre','film|genre='+slug(g),'Name '+an(ph),'film',QG[g],ans(G[g]),mx=5000)
        for d in range(1910,2030,10): F.add('film.genredecade',f'film|genre={slug(g)}|decade={d}',f'Name {an(ph)} from the {d}s','film',max(1,QG[g]-(0 if d in(2000,2010) else 1 if d>=1980 else 2 if d>=1950 else 3)),ans(GD[g,d]),mx=3000)
    n=0
    for g in ('horror','animated','comedy','action','science fiction','thriller','romance','fantasy','war','western','musical','crime','drama','adventure','superhero'):
        for y in range(1935,2024):
            l=GY[g,y]
            if len(l)>=25 and (y>=1975 or (g in('western','musical','comedy','drama','war','crime') and y%5==0)): n+=F.add('film.genreyear',f'film|genre={slug(g)}|year={y}',f'Name {an(PH[g])} released in {y}','film',3 if y>=2005 and QG[g]==5 else 2,ans(l))
    gp=[('romance','comedy','romantic comedy film',5),('science fiction','horror','science fiction horror film',3),('comedy','horror','comedy horror film',4),('action','comedy','action comedy film',4),('crime','comedy','crime comedy film',3),('musical','comedy','musical comedy film',3),('science fiction','action','sci-fi action film',4),('fantasy','comedy','fantasy comedy film',3),('animated','musical','animated musical film',4),('sports','comedy','sports comedy film',3),('sports','drama','sports drama film',3),('war','drama','war drama film',3),('romance','drama','romantic drama film',4),('teen','comedy','teen comedy film',4),('crime','thriller','crime thriller film',3),('animated','comedy','animated comedy film',4),('science fiction','comedy','sci-fi comedy film',3),('action','thriller','action thriller film',4),('family','comedy','family comedy film',4),('silent','comedy','silent comedy film',2),('fantasy','adventure','fantasy adventure film',4),('historical','drama','historical drama film',3),('biographical','sports','film about a real-life sports star',3),('romance','fantasy','romantic fantasy film',3),('spy','comedy','spy comedy film',3)]
    for a,b,ph,q in gp: F.add('film.genrepair',f'film|genre={slug(a)}+{slug(b)}','Name '+an(ph),'film',q,ans([r for r in G[a] if b in r['g']]),mx=3000)
    # titles
    let=defaultdict(list); ld=defaultdict(list); lg=defaultdict(list)
    for r in L:
        k=norm(r['t'])[:1].upper()
        if k.isascii() and k.isalpha(): 
            let[k].append(r); ld[k,r['y']//10*10].append(r)
            for g in r['g']: lg[k,g].append(r)
        elif k.isdigit(): let['#'].append(r)
    for k,l in let.items():
        if k!='#': F.add('film.letter','film|letter='+k,f'Name a film whose title starts with the letter {k}','film',5 if k not in 'QXZUY' else 4 if k!='X' else 3,ans(l),[f'Name a movie beginning with {k}'],mx=5000)
    F.add('film.shape','film|digit','Name a film whose title starts with a number in digits','film',4,ans(let['#']))
    for (k,d),l in ld.items():
        if d>=1950 and len(l)>=30: F.add('film.letterdecade',f'film|letter={k}|decade={d}',f'Name a {d}s film whose title starts with {k}','film',4 if d>=2000 and k not in 'QXZUYVJKN' else 3 if d>=1980 else 2,ans(l),mx=2500)
    for (k,g),l in lg.items():
        if g in('horror','animated','comedy','action','science fiction','romance','thriller','musical','western','war','fantasy','crime') and len(l)>=30: F.add('film.genreletter',f'film|genre={slug(g)}|letter={k}',f'Name {an(PH[g])} whose title starts with {k}','film',3 if QG[g]==5 else 2,ans(l),mx=2500)
    STOP=set('the a an of and in to for on with at from by is it its my i me you your be not no or as s t his her what how all this that we are was one do up out if so when who into our but their they part vs el la le les de du des un une der die das il di da del lo los las y et ka ki ke hai ko se ne aur film movie mr mrs dr ii iii iv o m ta te ni no wa ga san do ek na mera meri tere mein pe'.split())
    w=defaultdict(list)
    for r in L:
        if 'IN' in r['nat'] and not r['nat'][0]=='US': pass
        for x in set(norm(r['t']).split())-STOP:
            if len(x)>2 or x in('ex','x'): w[x].append(r)
    def val(l): return sum(1 for r in l if r['p']>98)
    ws=sorted((x for x in w if len(w[x])>=20 and zipf(x)>=3.3 and val(w[x])>=5 and not bad(x)),key=lambda x:-val(w[x])); n=0
    for x in ws:
        v=val(w[x]); n+=F.add('film.word','film|word='+x,f'Name a film with the word "{x}" in the title','film',5 if v>=28 else 4 if v>=13 else 3 if v>=7 else 2,ans(w[x]),mx=2500)
        if n>=700: break
    def wl(ws):
        rx=re.compile(r'\b(?:'+'|'.join(ws)+r')(?:s|es)?\b',re.I); return [r for r in L if rx.search(r['t'])]
    F.add('film.shape','film|oneword','Name a film with a one-word title','film',5,ans([r for r in L if len(r['t'].split())==1 and r['t'].isascii()]),mx=5000)
    for g in ('horror','comedy','action','science fiction','animated','thriller','romance','drama'): F.add('film.shape','film|oneword|genre='+slug(g),f'Name {an(PH[g])} with a one-word title','film',4,ans([r for r in G[g] if len(r['t'].split())==1]),mx=2500)
    nm=re.compile(r'\b(\d+|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|twenty|thirty|forty|fifty|sixty|hundred|thousand|million|billion|first|second|third|fourth|fifth|sixth|seventh|eighth|ninth|tenth|thirteenth|\d+(?:st|nd|rd|th))\b',re.I)
    F.add('film.shape','film|number','Name a film with a number in its title','film',5,ans([r for r in L if nm.search(r['t'])]),mx=4000)
    for key,ph,q,ws in [('colour','a colour',5,'red blue green yellow orange purple pink black white grey gray brown gold golden silver scarlet crimson violet ivory amber emerald ruby turquoise'),('animal','an animal',5,'cat dog bird mouse horse wolf fox lion tiger bear rabbit pig monkey ape elephant dragonfly butterfly spider snake crow raven eagle hawk swan duck goose chicken lamb sheep cow bull deer rat frog fish whale shark dolphin turtle hornet bee ant hippo giraffe penguin sparrow falcon stallion pony hound puppy kitten hare badger weasel otter hedgehog worm bug crab lobster dove cuckoo nightingale peacock flamingo zebra leopard panther jackal coyote goat donkey buffalo crocodile alligator dinosaur squid octopus piranha anaconda python cobra scorpion bat squirrel beaver kangaroo koala panda gorilla chimpanzee parrot canary pigeon robin turkey mule ox moose reindeer'),('family','a family member',5,'mother father sister brother son daughter wife wives husband aunt uncle grandmother grandfather grandma grandpa cousin mom dad daddy mama papa mommy baby twin parent stepmother stepfather godfather godmother fiancée bride groom'),('time','a day, month or season',4,'monday tuesday wednesday thursday friday saturday sunday january february april june july august september october november december summer winter spring autumn weekend christmas halloween easter thanksgiving'),('weather','a weather or sky word',4,'sun moon star sky storm wind rain snow cloud thunder lightning ice frost fog mist rainbow sunset sunrise sunshine moonlight tornado hurricane twister eclipse'),('body','a body part',4,'heart hand eye blood bone head face skin hair tooth teeth nose ear arm leg foot feet finger brain mouth lip tongue neck shoulder knee skull belly fist toe chest thumb'),('food','a food or drink',4,'chocolate apple peach bread cake pie cheese egg honey sugar salt pepper wine beer coffee tea milk butter chicken pizza potato soup rice orange lemon cherry strawberry plum grape biscuit cookie muffin pancake spaghetti bean pea ham bacon meatball cinnamon ginger vanilla caramel cream banana mango popcorn sushi burger whisky whiskey champagne'),('job','a job or profession',4,'doctor teacher lawyer nurse driver soldier sailor captain king queen police cop detective spy agent hunter fisherman farmer cowboy sheriff judge president general butcher baker barber pilot priest nun nanny maid waiter waitress chef cook singer dancer painter writer thief killer boxer wrestler mechanic professor student clerk butler warrior samurai ninja gladiator witch wizard magician clown photographer mercenary sniper pirate'),('place','a famous city',4,"london paris rome york vegas angeles hollywood tokyo berlin moscow istanbul venice vienna shanghai casablanca chicago boston philadelphia washington miami orleans francisco havana bombay mumbai delhi calcutta hong manhattan brooklyn budapest madrid barcelona dublin seattle dallas philadelphia nashville baghdad cairo jerusalem munich bruges marseille lisbon rio singapore bangkok sydney fargo detroit"),('country','a country or continent',4,'africa america india china japan france england ireland scotland spain italy germany russia egypt mexico brazil cuba australia canada greece turkey israel iran iraq afghanistan vietnam korea argentina philippines hawaii texas oklahoma alaska california nevada wyoming arizona europe asia antarctica jamaica kashmir madagascar wakanda'),('title','a royal title',4,'king queen prince princess duke duchess emperor empress lord lady knight count countess baron royal sultan pharaoh raja rani maharaja'),('vehicle','a vehicle',3,'car truck bus train ship boat plane submarine taxi motorcycle bicycle bike van ambulance tractor rocket spaceship helicopter jet wagon tank airplane express cab'),('building','a building or room',4,'house home castle palace hotel motel hospital school church prison jail tower bridge station office apartment room kitchen bathroom basement attic cabin cottage mansion theatre theater museum bank barn factory temple bar cafe diner shop store market'),('monster','a monster or magical creature',5,'monster vampire zombie werewolf wolfman dragon ghost witch wizard mummy frankenstein dracula demon devil alien giant troll ogre fairy mermaid unicorn goblin gremlin genie beast kraken phantom angel cyborg robot elf elves dwarf dwarfs vampires zombies witches wolves'),('gender','"man", "woman", "boy" or "girl"',5,'man woman boy girl men women'),('love','"love", "heart" or "kiss"',5,'love lover loving heart kiss romance valentine'),('death','"dead", "death", "die" or "kill"',5,'dead death die dying dies kill killer killing killed deadly'),('night','"day" or "night"',5,'day night days nights midnight'),('sport','a sport or game word',3,'football soccer baseball basketball cricket golf tennis boxing boxer hockey rugby surf surfing ski race racing racer karate wrestling wrestler chess poker game playing bowling skate olympic'),('music','a music word',4,'music song sing singing singer dance dancing dancer rock jazz blues piano guitar drum band concert symphony opera melody rhythm ballad waltz tango violin musical disco'),('water','"sea", "ocean", "river" or "water"',4,'sea ocean river water lake island beach waves wave deep'),('fire','"fire", "burn" or "hell"',4,'fire burn burning burnt flame inferno hell heat hot'),('name','the name "John", "Jack", "Max", "Harry" or "Tom"',3,'john johnny jack jackie max harry tom tommy')]:
        F.add('film.shape','film|titlehas='+key,f'Name a film with {ph} in the title','film',q,ans(wl(ws.split())),mx=3000)
    F.add('film.shape','film|question','Name a film whose title is a question','film',3,ans([r for r in L if r['t'].endswith('?')]))
    F.add('film.shape','film|sequel','Name a sequel with a number in its title','film',5,ans([r for r in L if re.search(r'\s(2|3|4|5|6|7|8|9|10|II|III|IV|V|VI|VII|VIII|IX|X)\b(?!\w)',r['t']) and r['y']>1935 and re.sub(r'\s(Part )?(2|3|4|5|6|7|8|9|10|II|III|IV|V|VI|VII|VIII|IX|X)\b.*$','',r['t'])!=r['t'] and nkey(re.sub(r',?\s(Part |Chapter |Volume |Vol\. )?(2|3|4|5|6|7|8|9|10|II|III|IV|V|VI|VII|VIII|IX|X)\b.*$','',r['t'])) in {nkey(z['t']) for z in L[:60000]}]))
    # countries
    CO=[('FR','French',3),('IT','Italian',3),('DE','German',3),('ES','Spanish',3),('JP','Japanese',4),('KR','South Korean',4),('CN','Chinese',3),('HK','Hong Kong',3),('IN','Indian',4),('GB','British',4),('AU','Australian',3),('CA','Canadian',3),('NZ','New Zealand',2),('IE','Irish',2),('RU','Russian',2),('SU','Soviet',2),('PL','Polish',2),('SE','Swedish',2),('DK','Danish',2),('NO','Norwegian',2),('FI','Finnish',1),('NL','Dutch',2),('BE','Belgian',1),('AT','Austrian',1),('HU','Hungarian',1),('CZ','Czech',2),('GR','Greek',1),('TR','Turkish',2),('IR','Iranian',2),('IL','Israeli',1),('EG','Egyptian',2),('MX','Mexican',2),('AR','Argentine',2),('BR','Brazilian',2),('CL','Chilean',1),('PT','Portuguese',1),('PH','Philippine',2),('TH','Thai',2),('ID','Indonesian',2),('PK','Pakistani',2),('BD','Bangladeshi',1),('LK','Sri Lankan',1),('NG','Nigerian',2),('ZA','South African',2),('TW','Taiwanese',1),('VN','Vietnamese',1),('MY','Malaysian',1),('SG','Singaporean',1),('RO','Romanian',1),('YU','Yugoslav',1),('CH','Swiss',1),('IS','Icelandic',1),('UA','Ukrainian',1),('NP','Nepali',1)]
    C=defaultdict(list); CD=defaultdict(list); CG=defaultdict(list); CY=defaultdict(list)
    for r in L:
        for c in r['nat']:
            C[c].append(r); CD[c,r['y']//10*10].append(r); CY[c,r['y']].append(r)
            for g in r['g']: CG[c,g].append(r)
    for c,n_,q in CO:
        F.add('film.country','film|country='+c,f'Name {an(n_)} film','film',q,ans(C[c]),mx=4000)
        for d in range(1930,2020,10):
            if len(CD[c,d])>=30: F.add('film.countrydecade',f'film|country={c}|decade={d}',f'Name {an(n_)} film from the {d}s','film',max(1,q-(1 if d>=1990 else 2)),ans(CD[c,d]),mx=2500)
        for g in ('comedy','drama','horror','action','romance','thriller','crime','animated','war','science fiction','documentary','musical','fantasy','historical','biographical'):
            if len(CG[c,g])>=25: F.add('film.countrygenre',f'film|country={c}|genre={slug(g)}',f'Name {an(n_)} {PH[g].replace(" (biopic)","")}','film',max(1,q-1),ans(CG[c,g]),mx=2500)
    for c,n_ in (('GB','British'),('FR','French'),('JP','Japanese'),('IT','Italian'),('AU','Australian'),('KR','South Korean'),('HK','Hong Kong')):
        for y in range(1960,2018):
            if len(CY[c,y])>=30: F.add('film.countryyear',f'film|country={c}|year={y}',f'Name {an(n_)} film released in {y}','film',2 if c in('GB','JP') and y>1990 else 1,ans(CY[c,y]),mx=1500)
    F.write(); sample(F,30)
    pickle.dump((dict(score),rank),open(WORK+'/actors.pkl','wb'))
