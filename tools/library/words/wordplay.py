"""Word-play questions: letters inside a word, one-letter changes, curious spellings, syllables, rhymes."""
from base import *
B = load(); W = B['W']; L = B['level']; PR = B['pron']
ORDER = sorted(W, key=lambda w: (-W[w], len(w), w))
FAMSET = {w for w in ORDER if W[w] >= 2.6 and L[w] <= 70}
AZ = 'abcdefghijklmnopqrstuvwxyz'
def nfam(ws): return sum(w in FAMSET for w in ws)
def U(s): return s.upper()
Counter = collections.Counter

# ------------------------------------------------ words made from the letters
M = Writer('letters')
FUN = '''teacher birthday christmas elephant mountain treasure diamond volcano dinosaur holiday chocolate sandwich hospital computer football keyboard airplane butterfly
 breakfast adventure penguin dolphin kangaroo crocodile champion orchestra universe astronaut telephone newspaper restaurant vegetable strawberry watermelon blueberry pineapple
 umbrella princess kingdom wizard monster dragon pirate captain explorer engineer scientist gardener carpenter musician magician detective policeman firefighter
 painting sculpture theatre concert festival carnival parade picnic vacation passport suitcase airport station railway motorway bicycle motorcycle submarine helicopter spaceship
 rainbow thunder lightning snowflake hurricane earthquake waterfall desert island peninsula continent equator atlantic pacific antarctic
 planet comet meteor galaxy saturn jupiter mercury neptune gravity satellite
 kitchen bathroom bedroom garden garage basement staircase furniture cupboard wardrobe mirror pillow blanket curtain carpet
 cinnamon spaghetti hamburger pancake omelette cheesecake lemonade milkshake marmalade
 necklace bracelet earring trousers sweater raincoat sneakers slippers
 alphabet dictionary grammar sentence paragraph language question answer history geography mathematics chemistry biology
 emerald sapphire platinum copper crystal granite marble fossil cavern tunnel mineral
 leopard panther gorilla hamster squirrel hedgehog octopus lobster ostrich flamingo peacock sparrow pelican
 doctor surgeon dentist lawyer plumber
 orange banana cherry apricot coconut mango carrot spinach broccoli cabbage lettuce tomato potato onion pumpkin
 winter summer autumn spring monday tuesday wednesday thursday friday saturday sunday january february september october november december
 friendship happiness freedom courage wonderful beautiful fantastic brilliant excellent celebrate imagine discover
 basketball volleyball cricket marathon gymnast wrestler goalkeeper referee trophy stadium
 president minister parliament government election democracy
 grandmother grandfather brother sister daughter husband
 hurricane blizzard sunshine tropical seaside harbour lighthouse
 calendar midnight afternoon yesterday tomorrow
 trumpet guitar violin saxophone clarinet
 triangle rectangle pentagon hexagon
 skeleton stomach shoulder fingernail eyelashes
 magnet battery electric machine'''.split()
def cnt(w): return Counter(w)
sig = {}
def within(base, longest):
    b = Counter(base); s = set(base); out = []
    for w, c in CNT:
        if len(w) >= longest or not s.issuperset(c): continue
        if all(b[k] >= v for k, v in c.items()): out.append(w)
    return out
CNT = [(w, Counter(w)) for w in ORDER if len(w) <= 9]
basew = list(dict.fromkeys(w for w in FUN if re.fullmatch('[a-z]{6,11}', w)))
more = [w for w in ORDER if 6 <= len(w) <= 8 and W[w] >= 3.75 and L[w] <= 35 and not w.endswith(('ing', 'ed', 'es', 'ly', 's')) and len(set(w)) >= 5 and 2 <= len(set(w) & set('aeiou'))]
kept = []
def sigw(a): return set(a[:400])
def close(a):
    s = sigw(a)
    for t in kept[-1400:]:
        n = len(s & t)
        if n > .52 * min(len(s), len(t)) and n / len(s | t) > .55: return True
    return False
for i, w in enumerate(basew + more):
    if len(M.rows) >= 1150: break
    if f'word|from={w}' in M.keys or bad(w): continue
    a = within(w, len(w))
    if nfam(a) < 35 or len(a) > 1500: continue
    if close(a): continue
    kept.append(sigw(a))
    q = 5 if w in FUN else 4
    M.add(f'word|from={w}', f'Name a shorter word you can spell with the letters in {U(w)}', a, 'word.letters', q, word=True, alt=[f'Name a smaller word made only from the letters of {U(w)}'])
M.save()

# ------------------------------------------------------- change a single letter
G = Writer('ladder')
WS = set(W)
def nb(w):
    out = set()
    for i in range(len(w)):
        for c in AZ:
            x = w[:i] + c + w[i + 1:]
            if x != w and x in WS: out.add(x)
    return sorted(out, key=lambda x: (-W[x], x))
nice = [w for w in ORDER if 3 <= len(w) <= 5 and W[w] >= 3.3 and L[w] <= 40]
kk = []
CAPS3 = Counter()
for w in nice:
    a = nb(w); f = nfam(a)
    if len(w) == 3 and f < 16 or len(w) == 4 and f < 14 or len(w) == 5 and f < 8 or len(a) < 20: continue
    s = set(a)
    if any(len(s & t) / len(s | t) > .45 for t in kk): continue
    if CAPS3[len(w)] >= {3: 170, 4: 330, 5: 60}[len(w)]: continue
    CAPS3[len(w)] += 1; kk.append(s)
    G.add(f'word|change={w}', f'Name a word you get by changing one letter of {U(w)}', a, 'word.change', 5 if f >= 22 else 4, word=True, alt=[f'Swap just one letter of {U(w)}: name the new word'.replace('Swap just one letter of', 'Name a new word made by swapping one letter of').split(':')[0]])
def adds(w):
    out = set()
    for i in range(len(w) + 1):
        for c in AZ:
            x = w[:i] + c + w[i:]
            if x in WS: out.add(x)
    return sorted(out, key=lambda x: (-W[x], x))
kk2 = []
for w in [w for w in ORDER if 2 <= len(w) <= 5 and W[w] >= 3.3 and L[w] <= 40]:
    a = adds(w); f = nfam(a)
    if len(a) < 20 or f < 13: continue
    s = set(a)
    if any(len(s & t) / len(s | t) > .45 for t in kk2): continue
    if len(kk2) >= 190: break
    kk2.append(s)
    G.add(f'word|addone={w}', f'Name a word you get by adding one letter to {U(w)}', a, 'word.addone', 4 if f >= 18 else 3, word=True, alt=[f'Name a word made by slipping one extra letter into {U(w)}'])
def scr(w):
    k = Counter(w); return [x for x in ORDER if len(x) == len(w) + 1 and not (k - Counter(x))]
kk3 = []
for w in [w for w in ORDER if 3 <= len(w) <= 5 and W[w] >= 3.8 and L[w] <= 35]:
    if len(kk3) >= 120: break
    a = scr(w); f = nfam(a)
    if len(a) < 24 or f < 15: continue
    s = set(a)
    if any(len(s & t) / len(s | t) > .4 for t in kk3): continue
    kk3.append(s)
    G.add(f'word|scramble1={w}', f'Name a word made of the letters in {U(w)} plus one more, in any order', a, 'word.scramble', 3, word=True)
G.save()

# ------------------------------------------------------------ curious spellings
Q = Writer('curious')
def add(key, p, f, q, fam='word.curious', alt=None, mn=20, src=None):
    a = [w for w in (src or ORDER) if f(w)]
    if len(a) > 4200: print('  long', p, len(a)); return
    if not Q.add('word|' + key, p, a, fam, q, word=True, alt=alt, minimum=mn): print('  few', p, len(a))
vs = lambda w: [c for c in w if c in 'aeiou']
add('palindrome', 'Name a word that reads the same backwards (a palindrome)', lambda w: len(w) > 2 and w == w[::-1], 5)
add('palindrome|long', 'Name a palindrome with five or more letters', lambda w: len(w) > 4 and w == w[::-1], 3)
add('q-no-u', 'Name a word with a Q that is not followed by a U', lambda w: re.search('q(?!u)', w), 2)
add('novowel', 'Name a word with no A, E, I, O or U in it', lambda w: not vs(w), 4)
add('reverse', 'Name a word that spells a different word backwards', lambda w: len(w) > 2 and w[::-1] != w and w[::-1] in WS and W[w[::-1]] >= 2.2, 4)
for n in (3, 4, 5): add(f'reverse|len={n}', f'Name a {["three","four","five"][n-3]}-letter word that spells a different word backwards', lambda w: len(w) == n and w[::-1] != w and w[::-1] in WS and W[w[::-1]] >= 2, 4)
add('allvowels', 'Name a word that contains all five vowels: A, E, I, O and U', lambda w: set('aeiou') <= set(w), 3)
add('allvowels|once', 'Name a word that uses A, E, I, O and U exactly once each', lambda w: sorted(vs(w)) == list('aeiou'), 2)
for v in 'aeiou':
    add(f'onlyvowel={v}|min=6', f'Name a word of 6 or more letters whose only vowel is {U(v)}', lambda w: len(w) >= 6 and set(vs(w)) == {v} and 'y' not in w, 4 if v in 'ae' else 3)
    add(f'count={v}3', f'Name a word that contains exactly three {U(v)}s', lambda w: w.count(v) == 3, 4 if v == 'e' else 3)
    add(f'count={v}4', f'Name a word that contains at least four {U(v)}s', lambda w: w.count(v) >= 4, 2)
for c in 'bcdfgklmnprst':
    add(f'count={c}3', f'Name a word that contains at least three {U(c)}s', lambda w: w.count(c) >= 3, 3 if c in 'lnrst' else 2)
for n, t in ((6, 'six'), (7, 'seven'), (8, 'eight'), (9, 'nine'), (10, 'ten'), (11, '11'), (12, '12')):
    for v in AZ:
        a = [w for w in ORDER if len(w) == n and w[0] == v and len(set(w)) == n]
        if n >= 8 and nfam(a) >= 25 and len(a) >= 40 and len(a) < 1500:
            Q.add(f'word|isogram={n}|starts={v}', f'Name {"an" if n in (8, 11) else "a"} {t}-letter word starting with {U(v)} with no letter repeated', a, 'word.isogram', 3 if n < 10 else 2, word=True)
add('isogram=12+', 'Name a word of 12 or more letters with no letter repeated', lambda w: len(w) >= 12 and len(set(w)) == len(w), 2)
for n, t in ((6, 'six'), (7, 'seven'), (8, 'eight')):
    add(f'onevowel|len={n}', f'Name {"an" if n == 8 else "a"} {t}-letter word with only one vowel (Y counts as a vowel)', lambda w: len(w) == n and sum(c in 'aeiouy' for c in w) == 1, 4 if n == 6 else 3)
alt_ = lambda w: all((w[i] in 'aeiou') != (w[i + 1] in 'aeiou') for i in range(len(w) - 1)) and 'y' not in w
for n, t in ((5, 'five'), (6, 'six'), (7, 'seven'), (8, 'eight'), (9, 'nine')):
    add(f'alternate|len={n}', f'Name {"an" if n == 8 else "a"} {t}-letter word where vowels and consonants alternate', lambda w: len(w) == n and alt_(w), 3)
add('vowelrun=3', 'Name a word with three vowels in a row', lambda w: re.search('[aeiou]{3}', w) and W[w] >= 1.2, 4)
add('vowelrun=4', 'Name a word with four or more vowels in a row', lambda w: re.search('[aeiou]{4}', w), 2)
add('consrun=5', 'Name a word with five or more consonants in a row (Y is not a consonant)', lambda w: re.search('[bcdfghjklmnpqrstvwxz]{5}', w), 3)
add('abc|len=4+', 'Name a word of 4 or more letters whose letters are in alphabetical order', lambda w: len(w) >= 4 and list(w) == sorted(w), 3, alt=['Name a word like ALMOST, with its letters in A to Z order'])
add('zyx|len=4+', 'Name a word of 4 or more letters whose letters run in reverse A to Z order', lambda w: len(w) >= 4 and list(w) == sorted(w, reverse=True), 2)
for nm, row, mn, q in (('top', 'qwertyuiop', 5, 4), ('home', 'asdfghjkl', 4, 3)):
    add(f'keyboard={nm}', f'Name a word of {mn} or more letters typed only on the {"top letter" if nm == "top" else "middle"} row of a keyboard', lambda w: len(w) >= mn and set(w) <= set(row), q)
add('keyboard=left', 'Name a word of 6 or more letters typed with only the left hand on a keyboard', lambda w: len(w) >= 6 and set(w) <= set('qwertasdfgzxcvb'), 3)
add('keyboard=right', 'Name a word of 4 or more letters typed with only the right hand on a keyboard', lambda w: len(w) >= 4 and set(w) <= set('yuiophjklnm'), 3)
add('music', 'Name a word spelled only with the music notes A, B, C, D, E, F and G', lambda w: len(w) >= 3 and set(w) <= set('abcdefg'), 4)
add('firsthalf', 'Name a word of 6 or more letters using only letters from A to M', lambda w: len(w) >= 6 and set(w) <= set('abcdefghijklm'), 3)
add('secondhalf', 'Name a word of 5 or more letters using only letters from N to Z', lambda w: len(w) >= 5 and set(w) <= set('nopqrstuvwxyz'), 3)
add('mirror', 'Name a word that looks the same in a mirror: only A H I M O T U V W X Y', lambda w: len(w) >= 4 and set(w) <= set('ahimotuvwxy'), 2)
add('startend=vowel', 'Name a six-letter word that starts and ends with a vowel', lambda w: len(w) == 6 and w[0] in 'aeiou' and w[-1] in 'aeiou', 4)
for n, t in ((4, 'four'), (5, 'five')): add(f'startend=vowel|len={n}', f'Name a {t}-letter word that starts and ends with a vowel', lambda w: len(w) == n and w[0] in 'aeiou' and w[-1] in 'aeiou', 4)
add('consonants=3start', 'Name a word that starts with three consonants (not counting Y)', lambda w: re.match('[bcdfghjklmnpqrstvwxz]{3}', w), 4)
for x, y in ('jk', 'xz', 'qz', 'jz', 'kx', 'vw', 'kz', 'vx', 'vz', 'wx', 'jv', 'kq', 'jx', 'qx', 'bz', 'fz', 'gz', 'hz', 'pz', 'wz', 'cz', 'bx', 'fx', 'cx', 'gx', 'hx', 'px', 'jw', 'jp', 'jb', 'jc', 'jf', 'jg', 'jh', 'jm', 'qk', 'qv', 'qb', 'qh', 'qm', 'qp', 'qg', 'fw', 'bw', 'fv', 'gv', 'kv', 'hv', 'kw', 'fk', 'bv', 'pv', 'mz', 'mx', 'yz', 'xy', 'jy', 'qy', 'vy'):
    a = [w for w in ORDER if x in w and y in w]
    if nfam(a) >= 10 and 25 <= len(a) <= 2800: Q.add(f'word|both={"".join(sorted(x + y))}', f'Name a word that contains both {"an" if x in "fhmx" else "a"} {U(x)} and {"an" if y in "fhmx" else "a"} {U(y)}', a, 'word.both', 3 if nfam(a) >= 40 else 2, word=True)
for l in AZ:
    a = [w for w in ORDER if len(w) > 3 and w[0] == l and w[1:] in WS and W[w[1:]] >= 2.0]
    if nfam(a) >= 18 and len(a) <= 2600: Q.add(f'word|behead={l}', f'Name a word starting with {U(l)} that is still a word without the {U(l)}', a, 'word.behead', 4 if nfam(a) >= 60 else 3, word=True)
    a = [w for w in ORDER if len(w) > 3 and w[-1] == l and w[:-1] in WS and W[w[:-1]] >= 2.0]
    if l not in 's' and nfam(a) >= 18 and len(a) <= 2600: Q.add(f'word|curtail={l}', f'Name a word ending with {U(l)} that is still a word without the {U(l)}', a, 'word.curtail', 4 if nfam(a) >= 60 else 3, word=True)
    a = [w for w in ORDER if len(w) > 2 and l + w in WS and W[l + w] >= 2.0 and W[w] >= 1]
    if nfam(a) >= 24 and len(a) <= 2600: Q.add(f'word|addfront={l}', f'Name a word that makes a new word when you put {U(l)} in front of it', a, 'word.addfront', 4 if nfam(a) >= 60 else 3, word=True)
    a = [w for w in ORDER if len(w) > 2 and w + l in WS and W[w + l] >= 2.0 and W[w] >= 1]
    if l not in 's' and nfam(a) >= 24 and len(a) <= 2600: Q.add(f'word|addend={l}', f'Name a word that makes a new word when you add {U(l)} to the end', a, 'word.addend', 4 if nfam(a) >= 60 else 3, word=True)
Q.save()

# ------------------------------------------------------------------- syllables
Y = Writer('syllables')
syl = collections.defaultdict(list)
def ns(p): return sum(x[-1].isdigit() for x in p)
for w in ORDER:
    for n in {ns(p) for p in PR.get(w, [])}: syl[n].append(w)
nm = {1: 'one', 2: 'two', 3: 'three', 4: 'four', 5: 'five', 6: 'six'}
for l in AZ:
    for n in (1, 2, 3, 4, 5):
        a = [w for w in syl[n] if w[0] == l and len(w) > 1]; f = nfam(a)
        if f >= 25 and len(a) >= 30 and len(a) <= 2600: Y.add(f'word|syll={n}|starts={l}', f'Name a {nm[n]}-syllable word that starts with {U(l)}', a, 'word.syllables', 4 if n in (1, 2, 3) and f >= 60 else 3, word=True)
Y.add('word|syll=6+', 'Name a word with six or more syllables', [w for w in ORDER if any(ns(p) >= 6 for p in PR.get(w, []))], 'word.syllables', 3, word=True)
long1 = [w for w in syl[1] if len(w) >= 7]
Y.add('word|syll=1|min=7', 'Name a one-syllable word with seven or more letters', long1, 'word.syllables', 3, word=True)
Y.add('word|syll=3|max=5', 'Name a word of five letters or fewer that has three syllables', [w for w in syl[3] if len(w) <= 5], 'word.syllables', 3, word=True)
Y.save()

# --------------------------------------------------------------------- rhymes
R = Writer('rhymes')
def tail(p):
    i = max((i for i, x in enumerate(p) if x[-1] in '12'), default=None)
    for j in range(len(p) - 1, -1, -1):
        if p[j][-1] == '1': i = j; break
    if i is None: return None, None
    return ' '.join(x.rstrip('012') for x in p[i:]), (p[i - 1] if i else '')
rh = collections.defaultdict(dict)
for w in ORDER:
    if len(w) < 2 and w not in 'ai': continue
    for k, p in enumerate(PR.get(w, [])):
        t, onset = tail(p)
        if t: rh[t].setdefault(w, onset)
print('rhyme sounds', len(rh))
cand = []
for t, d in rh.items():
    ws = list(d); f = nfam(ws)
    if len(ws) < 21 or f < 11: continue
    cand.append((f, t, ws))
cand.sort(reverse=True)
AVOID = set('''the to and of in is for that it on with this was be as are at he not by but from or an so his they me if can will just like about up out what has when do no were who had their there her which been than them then could would should into also its it's these those did does such being through where while may might must shall whom whose am us our you your my i we she him being went got gotten
 dead die died kill killed killing hell gun guns war shot fat ugly hate drug drugs death sin beer wine drunk stoned suck sucks sucking'''.split())
CONC = collections.Counter()
for (w, sid), c in B['tag'].items():
    if sid[0] == 'n': CONC[w] += c
def head(t, ws, d):
    best = None
    for w in ws[:60]:
        if w in AVOID or not 3 <= len(w) <= 9 or L[w] > 40 or W[w] < 3.0: continue
        n = len(PR[w]); two_prons = len({tail(p)[0] for p in PR[w]}) > 1
        if two_prons: continue                       # e.g. READ, LIVE, ROUTE
        s = W[w] + .22 * math.log10(1 + CONC[w]) - .28 * (len(w) > 6) - (.6 if w.endswith('s') and not w.endswith('ss') else 0) - (.25 if w.endswith('ed') else 0)
        if best is None or s > best[0]: best = (s, w)
    return best and best[1]
for f, t, ws in cand:
    d = rh[t]
    h = head(t, ws, d)
    if not h: continue
    # words that sound exactly like the headword are not rhymes
    hp = {' '.join(x.rstrip('012') for x in p) for p in PR[h]}
    ans = [w for w in ws if w != h and not all(' '.join(x.rstrip('012') for x in p) in hp for p in PR[w] if tail(p)[0] == t)]
    if len(ans) < 20 or nfam(ans) < 10 or len(ans) > 2600: continue
    n = nfam(ans)
    R.add(f'word|rhyme={t.replace(" ", "-")}', f'Name a word that rhymes with {U(h)}', ans, 'word.rhyme', 5 if n >= 45 else 4 if n >= 22 else 3, word=True, alt=[f'Name something that rhymes with {U(h)}'])
R.save()
