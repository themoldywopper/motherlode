"""Sport questions from open datasets: Olympics (CC0 via tidytuesday), Fjelstul World Cup DB (CC BY-SA 4.0), international results (CC0),
Lahman baseball (CC BY-SA 3.0), FiveThirtyEight RAPTOR (CC BY 4.0), f1db (CC BY 4.0), openfootball clubs (CC0)."""
import csv, collections, re, math, os, sys, glob, warnings
warnings.filterwarnings('ignore')
from common import *
from unidecode import unidecode as ud
FAMEP = {}
if os.path.exists(SRC + '/person_fame.tsv'):
    for l in open(SRC + '/person_fame.tsv', encoding='utf8'):
        t = l.rstrip('\n').split('\t')
        f = fold(t[0])
        if f not in FAMEP or float(t[1]) > FAMEP[f][0]: FAMEP[f] = (float(t[1]), t[0], t[2].split('|') if len(t) > 2 and t[2] else [])
print('person fame', len(FAMEP))
LOST = {}
for f, v in list(FAMEP.items()):
    if any(ord(ch) > 255 for ch in v[1]):
        k = fold(re.sub(r'[^\x00-\xff]', '', v[1]))
        if k != f and (k not in LOST or LOST[k][0] < v[0]): LOST[k] = v
def pf(name): return FAMEP.get(fold(name)) or LOST.get(fold(name)) or (0, name, [])
cd = lambda p: csv.DictReader(open(p, encoding='utf8', errors='replace'))
cs = countries(); what = set(sys.argv[1:]) or {'oly', 'wc', 'mlb', 'nba', 'f1', 'clubs'}
if 'oly' in what:
    F = Family('olympics')
    def clean(n):
        nick = re.findall(r'"([^"]+)"', n)
        n = re.sub(r'\([^)]*\)', ' ', n); n = re.sub(r'"[^"]*"', ' ', n)
        n = re.sub(r',? (Jr\.?|Sr\.?|II|III|IV|V)$', '', re.sub(r'\s+', ' ', n).strip()).strip(' ,-')
        return n, nick
    A = {}
    for r in cd(SRC + '/olympics.csv'):
        if r['medal'] == 'NA': continue
        a = A.setdefault(r['id'], {'n': r['name'], 'm': collections.Counter(), 's': set(), 'c': collections.Counter(), 'g': set(), 'ev': set(), 'gold': 0, 'y': [], 'sex': r['sex'], 'noc': collections.Counter()})
        a['m'][r['medal']] += 1; a['s'].add(r['sport']); a['noc'][r['noc']] += 1; a['g'].add((r['games'], r['city'])); a['gold'] += r['medal'] == 'Gold'; a['y'].append(int(r['year']))
    for a in A.values():
        full, nick = clean(a['n']); ws = full.split()
        cand = []
        if len(ws) >= 2:
            cand = [ws[0] + ' ' + ws[-1], full, ws[0] + ' ' + ' '.join(ws[-2:])]
            for k in nick: cand += [k + ' ' + ws[-1], k]
            if a['noc'].most_common(1)[0][0] in ('CHN','KOR','PRK','TPE','HUN','VIE') and len(ws) in (2, 3): cand += [ws[-1] + ' ' + ' '.join(ws[:-1])]
            if len(ws) >= 3: cand += [ws[1] + ' ' + ws[-1], ' '.join(ws[:2])]
        else: cand = [full]
        best = max(cand, key=lambda c: (pf(c)[0], -cand.index(c)))
        f = pf(best)
        a['d'] = f[1] if f[0] else cand[0]
        al = [c for c in cand[:2] if c != a['d']] + (f[2][:4] if f[0] else [])
        a['e'] = [a['d'], al]
        n = sum(a['m'].values())
        a['sc'] = (f[0] * 1.2 if f[0] else 0) + math.log2(1 + n + a['gold']) + (max(a['y']) - 1896) / 120
    # the source lost letters outside Latin-1 (Matošević -> Matoevi): repair through Wikipedia titles, drop what cannot be repaired
    RISK = {'CRO','SRB','SCG','YUG','SLO','BIH','MNE','MKD','CZE','TCH','SVK','POL','LTU','LAT','TUR','ROU','HUN','AZE','EUN','KOS'}
    A = {i: a for i, a in A.items() if not (FAMEP and a['noc'].most_common(1)[0][0] in RISK and not pf(a['d'])[0])}
    L = sorted(A.values(), key=lambda a: -a['sc'])
    ent = lambda xs: surname_aliases([[a['e'][0], list(a['e'][1])] for a in xs])
    NOC = {'USA':('the United States','American'),'GBR':('Great Britain','British'),'FRA':('France','French'),'GER':('Germany','German'),'ITA':('Italy','Italian'),'ESP':('Spain','Spanish'),'CAN':('Canada','Canadian'),'AUS':('Australia','Australian'),'CHN':('China','Chinese'),'JPN':('Japan','Japanese'),'KOR':('South Korea','South Korean'),'RUS':('Russia','Russian'),'URS':('the Soviet Union','Soviet'),'GDR':('East Germany','East German'),'HUN':('Hungary','Hungarian'),'ROU':('Romania','Romanian'),'BUL':('Bulgaria','Bulgarian'),'POL':('Poland','Polish'),'NED':('the Netherlands','Dutch'),'SWE':('Sweden','Swedish'),'NOR':('Norway','Norwegian'),'DEN':('Denmark','Danish'),'FIN':('Finland','Finnish'),'SUI':('Switzerland','Swiss'),'AUT':('Austria','Austrian'),'BEL':('Belgium','Belgian'),'CUB':('Cuba','Cuban'),'BRA':('Brazil','Brazilian'),'ARG':('Argentina','Argentine'),'MEX':('Mexico','Mexican'),'JAM':('Jamaica','Jamaican'),'KEN':('Kenya','Kenyan'),'ETH':('Ethiopia','Ethiopian'),'NGR':('Nigeria','Nigerian'),'RSA':('South Africa','South African'),'NZL':('New Zealand','New Zealand'),'IND':('India','Indian'),'PAK':('Pakistan','Pakistani'),'UKR':('Ukraine','Ukrainian'),'BLR':('Belarus','Belarusian'),'KAZ':('Kazakhstan','Kazakh'),'GRE':('Greece','Greek'),'TUR':('Turkey','Turkish'),'IRI':('Iran','Iranian'),'CZE':('the Czech Republic','Czech'),'TCH':('Czechoslovakia','Czechoslovak'),'YUG':('Yugoslavia','Yugoslav'),'CRO':('Croatia','Croatian'),'SRB':('Serbia','Serbian'),'LTU':('Lithuania','Lithuanian'),'LAT':('Latvia','Latvian'),'EST':('Estonia','Estonian'),'SVK':('Slovakia','Slovak'),'SLO':('Slovenia','Slovenian'),'IRL':('Ireland','Irish'),'TPE':('Chinese Taipei (Taiwan)','Taiwanese'),'PRK':('North Korea','North Korean'),'THA':('Thailand','Thai'),'INA':('Indonesia','Indonesian'),'AZE':('Azerbaijan','Azerbaijani'),'GEO':('Georgia','Georgian'),'UZB':('Uzbekistan','Uzbek'),'EGY':('Egypt','Egyptian'),'MAR':('Morocco','Moroccan'),'CMR':('Cameroon','Cameroonian'),'GHA':('Ghana','Ghanaian'),'TTO':('Trinidad and Tobago','Trinidad and Tobago'),'BAH':('the Bahamas','Bahamian'),'URU':('Uruguay','Uruguayan'),'CHI':('Chile','Chilean'),'COL':('Colombia','Colombian'),'POR':('Portugal','Portuguese'),'ISL':('Iceland','Icelandic'),'PAR':('Paraguay','Paraguayan'),'MGL':('Mongolia','Mongolian'),'ARM':('Armenia','Armenian'),'EUN':('the 1992 Unified Team','Unified Team'),'FRG':('West Germany','West German'),'ALG':('Algeria','Algerian'),'PHI':('the Philippines','Filipino'),'PUR':('Puerto Rico','Puerto Rican'),'VEN':('Venezuela','Venezuelan'),'FIJ':('Fiji','Fijian'),'NGA':('Nigeria','Nigerian')}
    F.add('oly|medallist', 'Name an Olympic medallist', 'sport', 'oly.any', 5, ent(L[:9000]), alt=['Name someone who has won an Olympic medal'], maxn=9000)
    F.add('oly|gold', 'Name an Olympic champion (gold medallist)', 'sport', 'oly.any', 5, ent([a for a in L if a['gold']]), maxn=6000)
    F.add('oly|gold3', 'Name someone who has won at least three Olympic gold medals', 'sport', 'oly.any', 4, ent([a for a in L if a['gold'] >= 3]))
    F.add('oly|medal5', 'Name someone who has won five or more Olympic medals', 'sport', 'oly.any', 4, ent([a for a in L if sum(a['m'].values()) >= 5]))
    F.add('oly|womengold', 'Name a female Olympic champion', 'sport', 'oly.any', 5, ent([a for a in L if a['gold'] and a['sex'] == 'F']))
    F.add('oly|summerwinter-longevity', 'Name someone who won Olympic medals at three or more different Games', 'sport', 'oly.any', 3, ent([a for a in L if len(a['g']) >= 3]))
    SP = collections.Counter(s for a in L for s in a['s'])
    SN = {'Hockey':'field hockey','Football':'football (soccer)','Equestrianism':'equestrian sport','Canoeing':'canoeing or kayaking','Synchronized Swimming':'artistic (synchronised) swimming','Art Competitions':'the old Olympic art competitions','Tug-Of-War':'tug of war','Rugby':'rugby union','Trampolining':'trampolining'}
    KQ = {'Athletics':5,'Swimming':5,'Gymnastics':4,'Tennis':4,'Boxing':4,'Basketball':4,'Football':4,'Cycling':3,'Figure Skating':3,'Ice Hockey':3,'Diving':3,'Badminton':3,'Table Tennis':3,'Rowing':2,'Golf':3,'Snowboarding':3,'Alpine Skiing':3,'Wrestling':2,'Hockey':2}
    for s, n in SP.items():
        sn = SN.get(s, s.lower())
        xs = [a for a in L if s in a['s']]
        F.add(f'oly|sport={s}', f'Name an Olympic medallist in {sn}', 'sport', 'oly.sport', KQ.get(s, 2), ent(xs))
        if n > 300: F.add(f'oly|goldsport={s}', f"Name a women's Olympic medallist in {sn}", 'sport', 'oly.sport.women', max(1, KQ.get(s, 2) - 1), ent([a for a in xs if a['sex'] == 'F']))
    fq = {'USA':5,'GBR':5,'CHN':4,'AUS':4,'CAN':4,'JAM':4,'KEN':3,'IND':3,'JPN':3,'FRA':3,'GER':3,'RUS':3,'ITA':3,'ETH':3,'KOR':3,'NED':3,'ESP':3,'BRA':3}
    for c, (cn, dem) in NOC.items():
        xs = [a for a in L if a['noc'][c]]
        F.add(f'oly|country={c}', f'Name an Olympic medallist from {cn}' if not cn.startswith('the 1992') else f'Name an Olympic medallist from {cn}', 'sport', 'oly.country', fq.get(c, 2), ent(xs), alt=[f'Name {an(dem)} athlete who won an Olympic medal'] if dem != 'Unified Team' else [])
        for s in SP:
            ys = [a for a in xs if s in a['s']]
            q = 3 if c in ('USA','GBR') and s in ('Athletics','Swimming','Gymnastics','Boxing','Tennis','Basketball') else 2 if c in ('USA','GBR','AUS','CAN','JAM','KEN','RUS','CHN','IND') and s in ('Athletics','Swimming','Gymnastics','Cycling','Rowing','Figure Skating','Ice Hockey','Hockey','Diving','Table Tennis') else 1
            if len(ys) < .7 * len(xs): F.add(f'oly|country={c}|sport={s}', f'Name an Olympic medallist in {SN.get(s, s.lower()) if s != "Football" else "football"} from {cn}', 'sport', 'oly.country.sport', q, ent(ys))
    G = collections.Counter(g for a in L for g in a['g'])
    for (g, city), n in G.items():
        y, sn = g.split()
        if (g, city) == ('1956 Summer', 'Stockholm'): continue
        F.add(f'oly|games={g}', f'Name someone who won a medal at the {y} {sn} Olympics in {city}', 'sport', 'oly.games', 4 if int(y) >= 2008 and sn == 'Summer' else 3 if int(y) >= 1984 and sn == 'Summer' else 2, ent([a for a in L if (g, city) in a['g']]))
    for d in range(1900, 2020, 10):
        F.add(f'oly|golddecade={d}', f'Name someone who won an Olympic gold medal in the {d}s', 'sport', 'oly.decade', 4 if d >= 1990 else 3 if d >= 1960 or d == 1930 else 2, ent([a for a in L if a['gold'] and any(d <= y < d + 10 for y in a['y'])]))
    ev = collections.defaultdict(collections.Counter); hosts = collections.OrderedDict()
    for r in cd(SRC + '/olympics.csv'):
        if int(r['year']) >= 1984: ev[r['sport']][re.sub('^' + re.escape(r['sport']) + ' ', '', r['event'])] += 1
        hosts[r['city']] = 1
    for s, sn, q in [('Athletics','athletics (track and field)',4),('Swimming','swimming',4),('Gymnastics','gymnastics',3),('Shooting','shooting',2),('Wrestling','wrestling',2),('Rowing','rowing',2),('Cycling','cycling',2),('Boxing','boxing',3),('Judo','judo',2),('Weightlifting','weightlifting',2),('Canoeing','canoeing',2),('Fencing','fencing',2),('Sailing','sailing',2),('Speed Skating','speed skating',2),('Cross Country Skiing','cross-country skiing',2)]:
        evs = collections.OrderedDict()
        for e, _ in ev[s].most_common():
            b = re.sub(r"^(Men's|Women's|Mixed) ", '', e); b = b.replace(' metres', ' metres').replace(' x ', ' × ')
            evs.setdefault(b, e)
        out = []
        for b in evs:
            al = [b.replace(' metres', 'm'), b.replace(' metres', ' meters')] if 'metres' in b else []
            if '×' in b: al += [b.replace('×', 'x').replace(' metres', 'm'), b.replace(' × ', 'x').replace(' metres', 'm'), b.replace(' × ', ' by ').replace(' metres', '')]
            if 'metres' in b and '×' not in b: al += [b.replace(' metres', '')]
            out.append([b, al])
        F.add(f'oly|events={s}', f'Name an Olympic event in {sn}', 'sport', 'oly.event', q, out, complete=True)
    SPN = [('Football',['Soccer']),('Athletics',['Track and field','Running']),('Swimming',[]),('Gymnastics',['Artistic gymnastics']),('Basketball',[]),('Tennis',[]),('Boxing',[]),('Cycling',['Road cycling','Track cycling','Mountain biking','BMX']),('Volleyball',[]),('Badminton',[]),('Table tennis',['Ping pong']),('Golf',[]),('Hockey',['Field hockey']),('Archery',[]),('Rowing',[]),('Diving',[]),('Wrestling',['Freestyle wrestling','Greco-Roman wrestling']),('Judo',[]),('Fencing',[]),('Weightlifting',[]),('Shooting',[]),('Rugby sevens',['Rugby','Rugby 7s']),('Surfing',[]),('Skateboarding',[]),('Sport climbing',['Climbing']),('Handball',[]),('Water polo',[]),('Sailing',[]),('Triathlon',[]),('Equestrian',['Horse riding','Dressage','Show jumping','Eventing','Equestrianism']),('Canoeing',['Kayaking','Canoe slalom','Canoe sprint','Kayak']),('Taekwondo',[]),('Karate',[]),('Artistic swimming',['Synchronised swimming','Synchronized swimming']),('Beach volleyball',[]),('Modern pentathlon',['Pentathlon']),('Trampolining',['Trampoline']),('Rhythmic gymnastics',[]),('Breaking',['Breakdancing','Breakdance','Break dancing']),('3x3 basketball',['3 on 3 basketball']),('Baseball',[]),('Softball',[]),('Cricket',[]),('Lacrosse',[]),('Tug of war',[]),('Polo',[]),('Flag football',[]),('Squash',[]),('Croquet',[]),('Marathon swimming',['Open water swimming']),('Rackets',['Racquets']),('Jeu de paume',['Real tennis']),('Roque',[]),('Basque pelota',['Pelota']),('Water motorsports',['Motorboating'])]
    F.add('oly|summer-sports', 'Name a sport that has been in the Summer Olympics', 'sport', 'oly.sportname', 5, SPN)
    W = [('Ice hockey',['Hockey']),('Figure skating',['Ice skating']),('Alpine skiing',['Skiing','Downhill skiing','Slalom','Downhill','Giant slalom','Super-G']),('Snowboarding',['Snowboard']),('Curling',[]),('Bobsleigh',['Bobsled','Bobsledding']),('Ski jumping',[]),('Luge',[]),('Skeleton',[]),('Speed skating',[]),('Biathlon',[]),('Cross-country skiing',['Cross country','Nordic skiing']),('Short track speed skating',['Short track']),('Freestyle skiing',['Moguls','Ski cross','Aerials','Halfpipe']),('Nordic combined',[]),('Ski mountaineering',['Skimo']),('Military patrol',[])]
    F.add('oly|winter-sports', 'Name a Winter Olympics sport', 'sport', 'oly.sportname', 5, W, complete=True)
    HC = 'London;Paris;Tokyo;Rio de Janeiro|Rio;Athens;Sydney;Beijing|Peking;Los Angeles|LA;Atlanta;Barcelona;Berlin;Munich|München;Rome|Roma;Moscow;Seoul;Montreal;Mexico City;Melbourne;Helsinki;Stockholm;Amsterdam;Antwerp;St. Louis|Saint Louis;Sochi;Vancouver;Turin|Torino;Salt Lake City;Nagano;Lillehammer;Albertville;Calgary;Sarajevo;Lake Placid;Innsbruck;Sapporo;Grenoble;Squaw Valley|Palisades Tahoe|Olympic Valley;Cortina d\'Ampezzo|Cortina;Oslo;St. Moritz|Saint Moritz;Garmisch-Partenkirchen|Garmisch;Chamonix;Pyeongchang;Milan|Milano|Milano Cortina'
    F.add('oly|hostcity', 'Name a city that has hosted the Summer or Winter Olympics', 'sport', 'oly.host', 5, HC.split(';'))
    nocname = {r['noc']: r['team'] for r in cd(SRC + '/olympics.csv')}
    medc = collections.Counter(); goldc = collections.Counter(); wint = collections.Counter(); bys = collections.defaultdict(collections.Counter)
    for a in L:
        for c, n in a['noc'].items():
            medc[c] += n; goldc[c] += a['gold']
            for s in a['s']: bys[s][c] += n
    names = dict((k, v[0].replace('the ', '')) for k, v in NOC.items()); names['TPE'] = 'Taiwan'; names['GBR'] = 'United Kingdom'
    more = {'DOM':'Dominican Republic','TUN':'Tunisia','ZIM':'Zimbabwe','UGA':'Uganda','VIE':'Vietnam','MAS':'Malaysia','SGP':'Singapore','ISR':'Israel','QAT':'Qatar','KUW':'Kuwait','KSA':'Saudi Arabia','UAE':'United Arab Emirates','LUX':'Luxembourg','LIE':'Liechtenstein','MDA':'Moldova','MKD':'North Macedonia','MNE':'Montenegro','KGZ':'Kyrgyzstan','TJK':'Tajikistan','CIV':'Ivory Coast','SEN':'Senegal','NAM':'Namibia','BOT':'Botswana','MOZ':'Mozambique','ZAM':'Zambia','TAN':'Tanzania','BDI':'Burundi','ERI':'Eritrea','GAB':'Gabon','NIG':'Niger','TOG':'Togo','DJI':'Djibouti','SUD':'Sudan','MRI':'Mauritius','CRC':'Costa Rica','PAN':'Panama','GUA':'Guatemala','HAI':'Haiti','GUY':'Guyana','SUR':'Suriname','ECU':'Ecuador','PER':'Peru','BAR':'Barbados','GRN':'Grenada','BER':'Bermuda','JOR':'Jordan','LIB':'Lebanon','SYR':'Syria','IRQ':'Iraq','AFG':'Afghanistan','SRI':'Sri Lanka','HKG':'Hong Kong','TGA':'Tonga','CYP':'Cyprus','BRN':'Bahrain','KOS':'Kosovo','MON':'Monaco'}
    names.update(more)
    alC = {'United States':['USA','US','America'],'United Kingdom':['Great Britain','UK','GB','Britain','England'],'Netherlands':['Holland'],'Soviet Union':['USSR'],'East Germany':['GDR'],'West Germany':['FRG'],'United Arab Emirates':['UAE'],'Czech Republic':['Czechia'],'Taiwan':['Chinese Taipei'],'1992 Unified Team':['Unified Team'],'North Macedonia':['Macedonia'],"Ivory Coast":["Côte d'Ivoire"]}
    cl = lambda cnt: [[names[c], alC.get(names[c], [])] for c, n in cnt.most_common() if c in names and n]
    F.add('oly|goldcountry', 'Name a country that has won an Olympic gold medal', 'sport', 'oly.nation', 5, cl(goldc))
    for s in SP:
        F.add(f'oly|nationin={s}', f'Name a country that has won an Olympic medal in {SN.get(s, s.lower())}', 'sport', 'oly.nation', 4 if s in KQ and KQ[s] >= 4 else 3 if s in KQ else 2, cl(bys[s]))
    F.write()

if 'wc' in what:
    F = Family('football'); W = SRC + '/x/worldcup/worldcup-master/data-csv/'
    pl = {}; fem = {}
    for r in cd(W + 'players.csv'):
        g = '' if r['given_name'] in ('not applicable', '') else r['given_name']
        fem[r['player_id']] = r['female'] == '1'
        wiki = re.sub(r'_\([^)]*\)$', '', r['player_wikipedia_link'].split('/wiki/')[-1]) if '/wiki/' in r['player_wikipedia_link'] else ''
        from urllib.parse import unquote
        w = unquote(wiki).replace('_', ' ')
        n = (g + ' ' + r['family_name']).strip()
        d = w if w else n
        f = pf(d)
        pl[r['player_id']] = [d, ([n] if fold(n) != fold(d) else []) + f[2][:3], int(r['count_tournaments']), f[0]]
    goals = collections.Counter(); apps = collections.Counter()
    for r in cd(W + 'goals.csv'):
        if r['own_goal'] == '0': goals[(r['player_id'], r['tournament_id'], r['player_team_name'])] += 1
    for r in cd(W + 'player_appearances.csv'): apps[(r['player_id'], r['tournament_id'])] += 1
    gt = collections.Counter(); at = collections.Counter()
    for (p, t, c), n in goals.items(): gt[p] += n
    for (p, t), n in apps.items(): at[p] += n
    sq = list(cd(W + 'squads.csv')); tn = {r['tournament_id']: r for r in cd(W + 'tournaments.csv')}
    sc = lambda p: pl[p][3] * 1.3 + math.log2(1 + 2 * gt[p]) + math.log2(1 + at[p]) * .8 + pl[p][2] * .3
    def P(ids): return surname_aliases([[pl[p][0], list(pl[p][1])] for p in sorted(set(ids), key=lambda p: -sc(p))])
    men = [r for r in sq if "Women's" not in r['tournament_name']]; wom = [r for r in sq if "Women's" in r['tournament_name']]
    big = 'Brazil Germany Argentina France England Italy Spain'.split(); mid = ['Netherlands','Portugal','Uruguay','Belgium','Croatia','Mexico','United States','Nigeria','Cameroon','Ghana','South Korea','Japan','Sweden','Scotland','Republic of Ireland','Australia','Colombia','Chile','Poland','Senegal','Ivory Coast','Morocco','Switzerland','Denmark']
    THEc = {'Netherlands','United States','Republic of Ireland','Soviet Union','Czech Republic','United Arab Emirates'}
    th = lambda c: ('the ' if c in THEc else '') + c
    F.add('wc|any', "Name a footballer who has been in a men's World Cup squad", 'sport', 'wc.any', 5, P([r['player_id'] for r in men]), maxn=8000)
    F.add('wc|women', "Name a footballer who has been in a Women's World Cup squad", 'sport', 'wc.any', 3, P([r['player_id'] for r in wom]))
    F.add('wc|scorer', "Name a footballer who has scored at a men's World Cup", 'sport', 'wc.any', 5, P([p for (p, t, c) in goals if "Women's" not in tn[t]['tournament_name']]))
    F.add('wc|scorer3', "Name a footballer with three or more men's World Cup goals", 'sport', 'wc.any', 4, P([p for p, n in gt.items() if n >= 3 and not fem[p]]))
    F.add('wc|womenscorer', "Name a footballer who has scored at a Women's World Cup", 'sport', 'wc.any', 3, P([p for (p, t, c) in goals if "Women's" in tn[t]['tournament_name']]))
    F.add('wc|three', "Name a footballer who went to three or more men's World Cups", 'sport', 'wc.any', 4, P([p for p in pl if pl[p][2] >= 3 and not fem[p]]))
    T = collections.defaultdict(list); TD = collections.defaultdict(list)
    for r in men: T[r['team_name']].append(r['player_id']); TD[(r['team_name'], int(r['tournament_id'][3:7]) // 10 * 10)].append(r['player_id'])
    for c, ids in T.items(): F.add(f'wc|team={c}', f"Name a footballer from a men's World Cup squad of {th(c)}", 'sport', 'wc.team', 4 if c in big else 3 if c in mid else 2, P(ids), alt=[f"Name a player who went to a World Cup with {th(c)}"])
    for (c, d), ids in TD.items():
        if c in big + mid[:8] and len(set(ids)) < .7 * len(set(T[c])): F.add(f'wc|team={c}|dec={d}', f"Name a player from {th(c)}'s {d}s men's World Cup squads", 'sport', 'wc.team.decade', 3 if c in big and d >= 1990 else 2 if d >= 1970 else 1, P(ids))
    TW = collections.defaultdict(list)
    for r in wom: TW[r['team_name']].append(r['player_id'])
    for c, ids in TW.items(): F.add(f'wwc|team={c}', f"Name a footballer from a Women's World Cup squad of {th(c)}", 'sport', 'wc.team', 2 if c in ('United States','England','Australia','Germany','Brazil','Canada','France','Sweden','Spain') else 1, P(ids))
    YR = collections.defaultdict(list)
    for r in sq: YR[r['tournament_id']].append(r['player_id'])
    for t, ids in YR.items():
        y = int(tn[t]['year']); w = "Women's" in tn[t]['tournament_name']
        F.add(f'wc|year={t}', f"Name a footballer in a squad at the {y} {'Women' + chr(39) + 's' if w else 'men' + chr(39) + 's'} World Cup", 'sport', 'wc.year', (2 if y > 2005 else 1) if w else 4 if y >= 2010 else 3 if y >= 1990 else 2 if y >= 1970 else 1, P(ids))
    GY = collections.defaultdict(list); GC = collections.defaultdict(list)
    for (p, t, c) in goals:
        GY[t].append(p)
        if "Women's" not in tn[t]['tournament_name']: GC[c].append(p)
    for t, ids in GY.items():
        y = int(tn[t]['year'])
        if "Women's" not in tn[t]['tournament_name']: F.add(f'wc|goal={t}', f"Name a footballer who scored at the {y} men's World Cup", 'sport', 'wc.goal', 4 if y >= 2010 else 3 if y >= 1990 else 2 if y >= 1970 else 1, P(ids))
    for c, ids in GC.items(): F.add(f'wc|goalfor={c}', f"Name a footballer who scored for {th(c)} at a men's World Cup", 'sport', 'wc.goal', 3 if c in big else 2, P(ids))
    for code, nm in [('GK','goalkeeper'),('DF','defender'),('MF','midfielder'),('FW','forward')]:
        F.add(f'wc|pos={code}', f"Name a {nm} from any men's World Cup squad", 'sport', 'wc.position', 4 if code in ('GK','FW') else 3, P([r['player_id'] for r in men if r['position_code'] == code]))
    q4 = collections.Counter(r['team_name'] for r in cd(W + 'qualified_teams.csv') if "Women's" not in r['tournament_name'])
    ca = {'United States':['USA','US','America'],'Netherlands':['Holland'],'Soviet Union':['USSR'],'Republic of Ireland':['Ireland'],'Ivory Coast':["Côte d'Ivoire"],'United Arab Emirates':['UAE'],'South Korea':['Korea'],'Zaire':['DR Congo'],'Dutch East Indies':['Indonesia'],'Czech Republic':['Czechia'],'Bosnia and Herzegovina':['Bosnia']}
    F.add('wc|nations', "Name a country that has played at the men's football World Cup", 'sport', 'wc.nation', 5, [[c, ca.get(c, [])] for c, n in q4.most_common()])
    q5 = collections.Counter(r['team_name'] for r in cd(W + 'qualified_teams.csv') if "Women's" in r['tournament_name'])
    F.add('wc|wnations', "Name a country that has played at the Women's World Cup", 'sport', 'wc.nation', 4, [[c, ca.get(c, [])] for c, n in q5.most_common()])
    qt = collections.defaultdict(list)
    for r in cd(W + 'qualified_teams.csv'):
        qt[r['tournament_id']].append(r['team_name'])
    for t, ts in qt.items():
        y = int(tn[t]['year'])
        if "Women's" not in tn[t]['tournament_name'] and y >= 1982: F.add(f'wc|nations={t}', f"Name a country that played at the {y} men's World Cup", 'sport', 'wc.nation.year', 4 if y >= 2006 else 3, [[c, ca.get(c, [])] for c in sorted(ts, key=lambda c: -q4[c])])
    st = [(int(r['stadium_capacity'] or 0), r) for r in cd(W + 'stadiums.csv')]
    F.add('wc|stadiums', 'Name a stadium that has hosted a World Cup match', 'sport', 'wc.stadium', 3, [[r['stadium_name'], []] for c, r in sorted(st, key=lambda t: -(t[0] + 60000 * (t[1]['stadium_name'] in ('Wembley Stadium','Maracanã Stadium','Estadio Azteca','San Siro','Rose Bowl','Stade de France','Soccer City','Lusail Stadium','Camp Nou','Santiago Bernabéu Stadium'))))])
    mg = collections.Counter(r['manager_id'] for r in cd(W + 'manager_appearances.csv'))
    F.add('wc|managers', 'Name someone who has managed a team at a World Cup', 'sport', 'wc.manager', 3, surname_aliases([[((r['given_name'] if r['given_name'] != 'not applicable' else '') + ' ' + r['family_name']).strip(), []] for r in sorted(cd(W + 'managers.csv'), key=lambda r: -(mg[r['manager_id']] + 3 * pf(r['given_name'] + ' ' + r['family_name'])[0]))]))
    # international goalscorers
    S = collections.defaultdict(collections.Counter); last = {}
    for r in cd(SRC + '/x/intl_results/international_results-master/goalscorers.csv'):
        if r['own_goal'] == 'TRUE' or r['scorer'] in ('NA', ''): continue
        S[r['team']][r['scorer']] += 1; last[r['scorer']] = int(r['date'][:4])
    q3 = {'England':4,'Brazil':4,'Argentina':4,'Germany':4,'France':4,'Spain':4,'Italy':4,'Portugal':4,'Netherlands':3,'India':3,'United States':3,'Scotland':3,'Wales':3,'Republic of Ireland':3,'Belgium':3,'Mexico':3,'Nigeria':3,'Ghana':2,'Australia':3,'Japan':2,'South Korea':2}
    allg = collections.Counter()
    for c, cnt in S.items():
        o = sorted(cnt, key=lambda p: -(pf(p)[0] * 1.2 + math.log2(1 + cnt[p]) + (last[p] - 1950) / 40))
        e = surname_aliases([[pf(p)[1] if pf(p)[0] else p, pf(p)[2][:3]] for p in o])
        for p in cnt: allg[p] += cnt[p]
        F.add(f'intl|scorer={c}', f"Name a footballer who has scored for {th(c)}'s men's team", 'sport', 'football.scorer', q3.get(c, 2 if c in SRCBIG else 1) if (SRCBIG := set(mid) | {'Turkey','Russia','Greece','Norway','Austria','Hungary','Romania','Czech Republic','Serbia','Ukraine','Egypt','Algeria','Tunisia','South Africa','Iran','Saudi Arabia','Peru','Paraguay','Ecuador','Costa Rica','Jamaica','China PR','Northern Ireland'}) else 1, e)
    F.write()

if 'mlb' in what:
    import rdata
    F = Family('baseball'); LD = SRC + '/x/lahman/Lahman-master/data/'
    rd = lambda n: list(rdata.read_rda(LD + n + '.RData').values())[0]
    pe = rd('People').set_index('playerID'); ap = rd('Appearances'); tm = rd('Teams'); bt = rd('Batting'); pt = rd('Pitching'); hof = rd('HallOfFame'); aw = rd('AwardsPlayers'); asf = rd('AllstarFull'); cp = rd('CollegePlaying'); sch = rd('Schools'); fr = rd('TeamsFranchises')
    G = ap.groupby('playerID')['G_all'].sum(); H = bt.groupby('playerID')[['H','HR','SB','RBI']].sum(); PI = pt.groupby('playerID')[['W','SV','SO','G']].sum()
    hofs = set(hof[(hof['inducted'] == 'Y')]['playerID']); hofp = set(hof[(hof['inducted'] == 'Y') & (hof['category'] == 'Player')]['playerID']); ast = asf['playerID'].value_counts()
    nm, sc = {}, {}
    for p, r in pe.iterrows():
        a, b = r['nameFirst'], r['nameLast']
        if not isinstance(b, str): continue
        a = a if isinstance(a, str) else ''
        n = re.sub(r'\b([A-Z])\. ([A-Z])\.', r'\1.\2.', (a + ' ' + b).strip()); nm[p] = n
        sc[p] = math.log2(1 + G.get(p, 0)) * .35 + 3 * (p in hofp) + 1.1 * math.log2(1 + ast.get(p, 0)) + pf(n)[0] * 1.1 + (H['HR'].get(p, 0) / 160) + (PI['W'].get(p, 0) / 90)
    ORD = sorted(nm, key=lambda p: -sc[p]); RKp = {p: i for i, p in enumerate(ORD)}
    NICK = {'Babe Ruth':['George Herman Ruth','The Bambino','The Babe'],'Jackie Robinson':[],'Lou Gehrig':['The Iron Horse'],'Ty Cobb':['The Georgia Peach'],'Alex Rodriguez':['A-Rod'],'Derek Jeter':['The Captain'],'Mookie Betts':[],'Shohei Ohtani':['Shotime'],'Ted Williams':['The Splendid Splinter'],"Reggie Jackson":['Mr. October'],'Pete Rose':['Charlie Hustle'],'Ozzie Smith':['The Wizard of Oz'],'Joe DiMaggio':['Joltin Joe'],'David Ortiz':['Big Papi'],'Ken Griffey':[],'Willie Mays':['Say Hey Kid'],'Randy Johnson':['The Big Unit'],'Roger Clemens':['The Rocket'],'Nolan Ryan':['The Ryan Express'],'Cy Young':['Denton True Young'],'Satchel Paige':[],'Hank Aaron':['Henry Aaron','Hammerin Hank']}
    def P(ids): return surname_aliases([[nm[p], list(NICK.get(nm[p], []))] for p in sorted(set(i for i in ids if i in nm), key=lambda p: RKp[p])])
    ap['dec'] = (ap['yearID'] // 10 * 10).astype(int)
    yt = tm.set_index(['yearID', 'teamID'])['franchID'].to_dict()
    ap['fr'] = [yt.get((y, t)) for y, t in zip(ap['yearID'], ap['teamID'])]
    cur = {'ARI':'Arizona Diamondbacks','ATL':'Atlanta Braves (or Boston/Milwaukee Braves)','BAL':'Baltimore Orioles (or St. Louis Browns)','BOS':'Boston Red Sox','CHC':'Chicago Cubs','CHW':'Chicago White Sox','CIN':'Cincinnati Reds','CLE':'Cleveland Guardians/Indians','COL':'Colorado Rockies','DET':'Detroit Tigers','HOU':'Houston Astros','KCR':'Kansas City Royals','ANA':'Los Angeles Angels','LAD':'Dodgers (Los Angeles or Brooklyn)','FLA':'Miami Marlins','MIL':'Milwaukee Brewers','MIN':'Minnesota Twins (or old Washington Senators)','NYM':'New York Mets','NYY':'New York Yankees','OAK':'Athletics (Oakland, Kansas City or Philadelphia)','PHI':'Philadelphia Phillies','PIT':'Pittsburgh Pirates','SDP':'San Diego Padres','SEA':'Seattle Mariners','SFG':'Giants (San Francisco or New York)','STL':'St. Louis Cardinals','TBD':'Tampa Bay Rays','TEX':'Texas Rangers','TOR':'Toronto Blue Jays','WSN':'Washington Nationals (or Montreal Expos)'}
    sh = {'ATL':'Braves','BAL':'Orioles','CLE':'Guardians/Indians','LAD':'Dodgers','MIN':'Twins','OAK':'Athletics','SFG':'Giants','WSN':'Nationals/Expos'}
    F.add('mlb|any', 'Name a Major League Baseball player, past or present', 'sport', 'mlb.any', 4, P(ORD[:9000]), alt=['Name someone who has played Major League Baseball'], maxn=9000)
    for f, n in cur.items():
        g = ap[ap['fr'] == f]
        F.add(f'mlb|team={f}', f'Name a player for the {n}', 'sport', 'mlb.team', 3 if f in ('NYY','BOS','CHC','LAD','STL','SFG','ATL','NYM') else 2, P(g['playerID']))
        for d, gg in g.groupby('dec'):
            F.add(f'mlb|team={f}|dec={d}', f"Name a player for the {sh.get(f, n)} in the {d}s", 'sport', 'mlb.team.decade', 2 if d >= 1990 and f in ('NYY','BOS','CHC','LAD','STL') else 1, P(gg['playerID']), minimum=30)
    for d in range(1880, 2030, 10): F.add(f'mlb|dec={d}', f'Name a Major League Baseball player of the {d}s', 'sport', 'mlb.decade', 3 if d >= 1990 else 2, P(ap[ap['dec'] == d]['playerID']))
    st = {r['code']: r['name'] for r in __import__('geonamescache').GeonamesCache().get_us_states().values()}
    us = pe[pe['birthCountry'] == 'USA']
    for s, g in us.groupby('birthState'):
        if s in st: F.add(f'mlb|born={s}', f"Name a Major League Baseball player born in {st[s] if s != 'WA' else 'Washington state'}", 'sport', 'mlb.birthplace', 2, P(g.index))
    cn = {'D.R.':'the Dominican Republic','CAN':'Canada','P.R.':'Puerto Rico','Venezuela':'Venezuela','Cuba':'Cuba','Mexico':'Mexico','Japan':'Japan','Panama':'Panama','Germany':'Germany','Colombia':'Colombia','South Korea':'South Korea','United Kingdom':'the United Kingdom','Ireland':'Ireland','Australia':'Australia','Nicaragua':'Nicaragua','Curacao':'Curaçao'}
    for s, g in pe.groupby('birthCountry'):
        if s in cn: F.add(f'mlb|bornc={s}', f"Name a Major League Baseball player born in {cn[s]}", 'sport', 'mlb.birthplace', 3 if s in ('D.R.','Japan','Cuba','P.R.','Venezuela') else 2, P(g.index))
    pos = {'G_p':'pitcher','G_c':'catcher','G_1b':'first baseman','G_2b':'second baseman','G_3b':'third baseman','G_ss':'shortstop','G_lf':'left fielder','G_cf':'center fielder','G_rf':'right fielder','G_dh':'designated hitter'}
    ps = ap.groupby('playerID')[list(pos)].sum()
    for k, n in pos.items():
        ids = ps.index[(ps[k] >= 100) & (ps[k] >= ps.drop(columns=[k]).max(axis=1) * .5)] if k != 'G_dh' else ps.index[ps[k] >= 150]
        F.add(f'mlb|pos={k}', f'Name a Major League Baseball {n}', 'sport', 'mlb.position', 3, P(ids))
    F.add('mlb|hof', 'Name someone in the National Baseball Hall of Fame', 'sport', 'mlb.honour', 4, P(hofs))
    F.add('mlb|allstar', 'Name a player picked for a baseball All-Star Game', 'sport', 'mlb.honour', 3, P(asf['playerID']))
    F.add('mlb|hr400', 'Name a player with 400 or more Major League home runs', 'sport', 'mlb.record', 3, P(H.index[H['HR'] >= 400]))
    F.add('mlb|hr300', 'Name a player with 300 or more Major League home runs', 'sport', 'mlb.record', 3, P(H.index[H['HR'] >= 300]))
    F.add('mlb|h3000', 'Name a player with 3,000 Major League hits', 'sport', 'mlb.record', 3, P(H.index[H['H'] >= 3000]))
    F.add('mlb|w250', 'Name a pitcher with 250 or more Major League wins', 'sport', 'mlb.record', 2, P(PI.index[PI['W'] >= 250]))
    F.add('mlb|so2500', 'Name a pitcher with 2,500 or more Major League strikeouts', 'sport', 'mlb.record', 2, P(PI.index[PI['SO'] >= 2500]))
    F.add('mlb|sv200', 'Name a pitcher with 200 or more Major League saves', 'sport', 'mlb.record', 2, P(PI.index[PI['SV'] >= 200]))
    F.add('mlb|sb400', 'Name a player with 400 or more stolen bases in the Major Leagues', 'sport', 'mlb.record', 2, P(H.index[H['SB'] >= 400]))
    for a, n in [('Most Valuable Player','a baseball MVP award'),('Cy Young Award','a Cy Young Award'),('Rookie of the Year','a baseball Rookie of the Year award'),('Gold Glove','a Gold Glove in baseball'),('Silver Slugger','a Silver Slugger award'),('World Series MVP','a World Series MVP award')]:
        F.add(f'mlb|award={a}', f'Name a winner of {n}', 'sport', 'mlb.honour', 3 if 'Valu' in a or 'Cy' in a else 2, P(aw[aw['awardID'] == a]['playerID']))
    sn = sch.set_index('schoolID')['name_full'].to_dict()
    for s, g in cp.groupby('schoolID'):
        ids = set(g['playerID'])
        if len(ids) >= 30 and s in sn: F.add(f'mlb|college={s}', f'Name an MLB player who went to {sn[s]}', 'sport', 'mlb.college', 1, P(ids))
    fn = collections.defaultdict(list)
    for p, n in nm.items():
        if ' ' in n: fn[n.split()[0]].append(p)
    for n, ids in sorted(fn.items(), key=lambda kv: -len(kv[1]))[:70]:
        if len(ids) >= 45: F.add(f'mlb|first={n}', f'Name a Major League Baseball player called {n}', 'sport', 'mlb.firstname', 2, P(ids))
    F.write()

if 'nba' in what:
    F = Family('basketball'); mp = collections.defaultdict(collections.Counter); war = collections.Counter(); tot = collections.Counter(); sea = collections.defaultdict(collections.Counter); td = collections.defaultdict(collections.Counter); name = {}
    for r in cd(SRC + '/raptor.csv'):
        m = float(r['mp'] or 0); p = r['player_id']; name[p] = r['player_name']; war[p] += float(r['war_total'] or 0); tot[p] += m
        mp[r['team']][p] += m; sea[int(r['season'])][p] += m; td[(r['team'], int(r['season']) // 10 * 10)][p] += m
    NK = {'LeBron James':['King James'],'Kobe Bryant':['Kobe','Black Mamba'],"Shaquille O'Neal":['Shaq'],'Earvin Johnson':[],'Magic Johnson':['Magic','Earvin Johnson'],'Michael Jordan':['MJ','Air Jordan'],'Giannis Antetokounmpo':['Giannis','Greek Freak'],'Kareem Abdul-Jabbar':['Kareem','Lew Alcindor'],'Stephen Curry':['Steph Curry'],'Kevin Durant':['KD'],'Dirk Nowitzki':['Dirk'],'Julius Erving':['Dr. J','Doctor J'],'Allen Iverson':['AI','The Answer'],'Chris Paul':['CP3'],'Hakeem Olajuwon':['Akeem Olajuwon','The Dream'],'Karl Malone':['The Mailman'],'Luka Doncic':['Luka'],'Nikola Jokic':['The Joker'],'Dwyane Wade':['D-Wade'],'Manu Ginobili':['Manu'],'Charles Barkley':['Sir Charles'],'Yao Ming':['Yao'],'Metta World Peace':['Ron Artest'],'Ron Artest':['Metta World Peace'],'Larry Bird':['Larry Legend'],'David Robinson':['The Admiral'],'Dominique Wilkins':[],'James Harden':['The Beard'],'Paul Pierce':['The Truth'],'Kevin Garnett':['KG'],'Tracy McGrady':['T-Mac'],'Vince Carter':['Vinsanity'],'George Gervin':['The Iceman'],'Carmelo Anthony':['Melo'],'Joel Embiid':['The Process'],'Kristaps Porzingis':[]}
    s0 = {p: pf(name[p])[0] * 1.4 + max(0, war[p]) ** .5 * .45 + math.log2(1 + tot[p]) * .25 for p in name}
    for p in name:
        if name[p] == 'Michael Jordan': s0[p] += 4
    P = lambda ids: surname_aliases([[name[p], list(NK.get(name[p], []))] for p in sorted(set(ids), key=lambda p: -s0[p])])
    TN = {'ATL':'Atlanta Hawks','BOS':'Boston Celtics','BRK':'Brooklyn Nets','NJN':'New Jersey Nets','CHI':'Chicago Bulls','CHO':'Charlotte Hornets','CHH':'Charlotte Hornets','CHA':'Charlotte Bobcats','CLE':'Cleveland Cavaliers','DAL':'Dallas Mavericks','DEN':'Denver Nuggets','DET':'Detroit Pistons','GSW':'Golden State Warriors','HOU':'Houston Rockets','IND':'Indiana Pacers','LAC':'Los Angeles Clippers','LAL':'Los Angeles Lakers','MEM':'Memphis Grizzlies','MIA':'Miami Heat','MIL':'Milwaukee Bucks','MIN':'Minnesota Timberwolves','NOP':'New Orleans Pelicans','NOH':'New Orleans Hornets','NYK':'New York Knicks','OKC':'Oklahoma City Thunder','SEA':'Seattle SuperSonics','ORL':'Orlando Magic','PHI':'Philadelphia 76ers','PHO':'Phoenix Suns','POR':'Portland Trail Blazers','SAC':'Sacramento Kings','SAS':'San Antonio Spurs','TOR':'Toronto Raptors','UTA':'Utah Jazz','WAS':'Washington Wizards','WSB':'Washington Bullets','VAN':'Vancouver Grizzlies'}
    byn = collections.defaultdict(set); bynd = collections.defaultdict(set)
    for t, c in mp.items():
        if t in TN: byn[TN[t]] |= set(c)
    for (t, d), c in td.items():
        if t in TN: bynd[(TN[t], d)] |= set(c)
    F.add('nba|any', 'Name an NBA player, past or present', 'sport', 'nba.any', 5, P(name), alt=['Name a basketball player who has played in the NBA'])
    for t, ids in byn.items(): F.add(f'nba|team={t}', f'Name a player who has played for the {t}', 'sport', 'nba.team', 4 if t in ('Los Angeles Lakers','Chicago Bulls','Boston Celtics','Golden State Warriors','New York Knicks','Miami Heat') else 3 if t in TN.values() and t not in ('Charlotte Bobcats','New Orleans Hornets','Vancouver Grizzlies','Washington Bullets') else 2, P(ids), alt=[f'Name a {t} player, past or present'])
    for (t, d), ids in bynd.items():
        if len(ids) < .68 * len(byn[t]): F.add(f'nba|team={t}|dec={d}', f'Name a player for the {t} in the {d}s', 'sport', 'nba.team.decade', 3 if d >= 1990 and t in ('Los Angeles Lakers','Chicago Bulls','Boston Celtics','Golden State Warriors') else 2 if d >= 1980 else 1, P(ids), minimum=25)
    for y, c in sea.items():
        if y % 3 == 2: F.add(f'nba|season={y}', f"Name a player from the {y-1}–{str(y)[2:]} NBA season", 'sport', 'nba.season', 3 if y > 2005 else 2, P([p for p in c if c[p] > 150]))
    fn = collections.defaultdict(list)
    for p in name:
        w = name[p].split()
        if len(w) > 1: fn[w[0]].append(p)
    for n, ids in fn.items():
        if len(ids) >= 20: F.add(f'nba|first={n}', f'Name an NBA player called {n}', 'sport', 'nba.firstname', 3, P(ids))
    F.add('nba|war60', 'Name one of the greatest NBA players of the past 50 years', 'sport', 'nba.any', 4, P([p for p in name if war[p] > 60])) if 0 else None
    F.write()

if 'f1' in what:
    import yaml
    F = Family('motorsport'); B = SRC + '/x/f1/f1db-main/src/data/'
    if not os.path.exists(B + 'seasons'):
        import zipfile
        z = zipfile.ZipFile(SRC + '/f1db.zip')
        for m in z.namelist():
            if re.search(r'src/data/seasons/\d{4}/(entrants\.yml|races/.*/(race\.yml|race-results\.yml))$', m): z.extract(m, SRC + '/x/f1')
    L = getattr(yaml, 'CSafeLoader', yaml.SafeLoader); ld = lambda p: yaml.load(open(p, encoding='utf8'), Loader=L)
    D = {os.path.basename(p)[:-4]: ld(p) for p in glob.glob(B + 'drivers/*.yml')}; C = {os.path.basename(p)[:-4]: ld(p) for p in glob.glob(B + 'constructors/*.yml')}; CI = {os.path.basename(p)[:-4]: ld(p) for p in glob.glob(B + 'circuits/*.yml')}
    st = collections.Counter(); win = collections.Counter(); pod = collections.Counter(); byc = collections.defaultdict(collections.Counter); byy = collections.defaultdict(collections.Counter); cu = collections.Counter(); cw = collections.Counter(); wy = collections.defaultdict(set); pole = collections.Counter()
    for p in glob.glob(B + 'seasons/*/races/*/race-results.yml'):
        y = int(re.search(r'seasons/(\d{4})', p).group(1)); rs = ld(p) or []
        rp = ld(os.path.join(os.path.dirname(p), 'race.yml')) if os.path.exists(os.path.join(os.path.dirname(p), 'race.yml')) else {}
        if rp: cu[rp.get('circuitId')] += 1
        for r in rs:
            d = r['driverId']; st[d] += 1; byc[r['constructorId']][d] += 1; byy[y][d] += 1
            if str(r.get('position')) == '1': win[d] += 1; cw[r['constructorId']] += 1; wy[y // 10 * 10].add(d)
            if str(r.get('position')) in '123': pod[d] += 1
    NAT = {'united-kingdom':('British',4),'italy':('Italian',3),'france':('French',3),'germany':('German',3),'united-states-of-america':('American',2),'brazil':('Brazilian',3),'argentina':('Argentine',2),'australia':('Australian',2),'belgium':('Belgian',2),'switzerland':('Swiss',2),'japan':('Japanese',2),'south-africa':('South African',1),'austria':('Austrian',2),'canada':('Canadian',2),'spain':('Spanish',2),'netherlands':('Dutch',2),'sweden':('Swedish',2),'finland':('Finnish',2)}
    nm = {d: [D[d]['name'], [D[d]['fullName']] if D[d]['fullName'] and len(D[d]['fullName']) < 45 else []] for d in D}
    ds = {d: pf(D[d]['name'])[0] * 1.2 + math.log2(1 + st[d]) * .5 + math.log2(1 + win[d]) * .8 + (max([y for y in byy if d in byy[y]] or [1950]) - 1950) / 50 for d in D}
    P = lambda ids: surname_aliases([[nm[d][0], list(nm[d][1])] for d in sorted(set(ids), key=lambda d: -ds[d])])
    F.add('f1|any', 'Name a Formula One driver, past or present', 'sport', 'f1.any', 5, P([d for d in D if st[d]]), alt=['Name an F1 driver'])
    F.add('f1|winner', 'Name a driver who has won a Formula One Grand Prix', 'sport', 'f1.any', 4, P(win))
    F.add('f1|podium', 'Name a driver who has finished on a Formula One podium', 'sport', 'f1.any', 4, P(pod))
    F.add('f1|win10', 'Name a driver with five or more Formula One wins', 'sport', 'f1.any', 4, P([d for d in win if win[d] >= 5]))
    for n, (dem, q) in NAT.items(): F.add(f'f1|nat={n}', f'Name {an(dem)} Formula One driver', 'sport', 'f1.country', q, P([d for d in D if st[d] and D[d]['nationalityCountryId'] == n]))
    cn = {c: C[c]['name'] for c in C}
    for c, cnt in byc.items():
        q = 4 if c in ('ferrari','mclaren') else 3 if c in ('williams','mercedes','red-bull','renault','lotus','team-lotus','benetton') else 2 if sum(cnt.values()) > 200 else 1
        F.add(f'f1|team={c}', f'Name a driver who has raced a {cn[c]} in Formula One', 'sport', 'f1.team', q, P(cnt))
    for d in range(1950, 2030, 10):
        F.add(f'f1|dec={d}', f'Name a Formula One driver of the {d}s', 'sport', 'f1.decade', 4 if d >= 2000 else 3 if d >= 1980 else 2, P([x for y in byy if y // 10 * 10 == d for x in byy[y]]))
    for y in byy:
        if y % 2 == 0 or y >= 2012: F.add(f'f1|season={y}', f'Name a driver who raced in the {y} Formula One season', 'sport', 'f1.season', 4 if y >= 2020 else 3 if y >= 2006 else 2 if y >= 1986 else 1, P(byy[y]))
    ck = lambda c: [CI[c]['name'], [x for x in [CI[c]['fullName'], CI[c].get('placeName')] if x and len(x) < 60]]
    F.add('f1|circuit', 'Name a circuit that has hosted a Formula One race', 'sport', 'f1.circuit', 4, [ck(c) for c, _ in cu.most_common() if c in CI], alt=['Name an F1 race track'])
    cc = collections.Counter()
    for c in byc: cc[c] = sum(byc[c].values()) + 200 * cw[c]
    boost = {'ferrari':1e5,'mercedes':9e4,'red-bull':9e4,'mclaren':9e4,'williams':8e4,'renault':7e4,'aston-martin':7e4,'alpine':6e4,'haas':6e4,'alphatauri':5e4,'alfa-romeo':5e4,'sauber':4e4,'toro-rosso':4e4,'jordan':3e4,'benetton':3e4,'lotus':5e4,'team-lotus':3e4,'racing-bulls':4e4,'rb':4e4,'force-india':3e4,'jaguar':3e4,'toyota':3e4,'honda':3e4,'bmw-sauber':2e4,'minardi':2e4,'brawn':2e4,'tyrrell':2e4,'brabham':3e4}
    F.add('f1|constructor', 'Name a Formula One team or constructor, past or present', 'sport', 'f1.constructor', 5, [[cn[c], [C[c]['fullName']] if len(C[c]['fullName']) < 50 else []] for c in sorted(byc, key=lambda c: -(cc[c] + boost.get(c, 0)))])
    F.write()
