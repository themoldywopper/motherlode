#!/usr/bin/env python3
"""Builds everyday questions from the tagged tables in this folder ("something round you'd find in a kitchen").
usage: build.py OUT.jsonl [BASE.json]   BASE = existing hand-written lists, whose answers are added to the matching tags."""
import sys, os, re, json, itertools, collections, zlib
from wordfreq import zipf_frequency
HERE = os.path.dirname(os.path.abspath(__file__)); WN = os.environ.get("WORDNET", "/home/claude/build/src/curated/wn/package/dict")
def key(s): return re.sub(r"[^a-z0-9]", "", s.lower())
def single(k): return k[:-1] if len(k) > 3 and k.endswith("s") and not k.endswith("ss") else k
def zf(s): return zipf_frequency(s, "en") - 0.12 * s.count(" ")
SIZES = {"T", "S", "M", "L", "X"}
class Item:
    def __init__(s, forms): s.forms = forms; s.tags = set(); s.kind = 0; s.src = set(); s.table = False
    name = property(lambda s: s.forms[0])
def load(files):
    items, look = [], {}
    for f in files:
        for line in open(os.path.join(HERE, f), encoding="utf-8"):
            line = line.strip()
            if not line or line.startswith("//"): continue
            left, right = line.split(" = "); tags = set(right.split())
            for spec in left.split(","):
                forms = [x.strip() for x in spec.split("|") if x.strip()]; it = look.get(single(key(forms[0])))
                if not it: it = Item(list(forms)); it.table = True; items.append(it)
                for x in forms:
                    if x not in it.forms: it.forms.append(x)
                    look.setdefault(single(key(x)), it)
                sz = tags & SIZES
                it.tags |= (tags - SIZES if it.tags & SIZES else tags)
    return items, look
# ---- WordNet: kinds of each thing ("fish knife", "poodle") carry most of its tags
def wordnet():
    data, index = {}, {}
    for line in open(os.path.join(WN, "data.noun"), encoding="latin-1"):
        if line.startswith("  "): continue
        t = line.split(" | ", 1)[0].split(); n = int(t[3], 16); lem = [t[4 + 2 * i] for i in range(n)]; p = 4 + 2 * n; hyp = []
        for i in range(int(t[p])):
            if t[p + 1 + 4 * i] == "~" and t[p + 3 + 4 * i] == "n": hyp.append(t[p + 2 + 4 * i])
        data[t[0]] = (t[1], lem, hyp)
    for line in open(os.path.join(WN, "index.noun"), encoding="latin-1"):
        if line.startswith("  "): continue
        t = line.split(); index[t[0]] = t[-int(t[2]):]
    return data, index
COL = set("red orange yellow green blue purple pink brown black white grey silver gold colourful".split())
NOEXPAND = set("nut file bolt wire cable pipe note lock hook register case chart key keys tap washer spring window door wall fan gun tank record weight chest gate horn block switch tile bow net tree grass leaf rock plank spire tower ring stick bell seed reed vine tray mat box plug sail rope branch button sink drill fountain slide cloud signal platform dust display pocket pin school bank court shop house hotel hospital station bridge drip organ mask glass lamp shelf column fence roller fern bush berries water mud oil ice trap cannon mast computer card label ticket".split())
def fix(items, look):
    for line in open(os.path.join(HERE, "fixes.txt"), encoding="utf-8"):
        m = re.match(r"([-+]!?) (\w+): (.+)", line)
        if not m: continue
        for n in m[3].split(","):
            it = look.get(single(key(n.split("|")[0])))
            if m[1] == '+' and (not it or not it.table and single(key(n)) != single(key(it.name))):
                it = Item([n]); it.table = False; items.append(it); look[single(key(n))] = it
            if not it: continue
            if m[1] == "-!": it.tags.discard(m[2])
            elif m[1] == "-":
                if m[2] not in it.src: it.tags.discard(m[2])
            else: it.tags.add(m[2])
def expand(items, look, lex, drop, cap, strict=False):
    data, index = W; roots = {}
    for it in items:
        if strict and it.name in NOEXPAND: continue
        for nm in it.forms:
            o = next((o for o in index.get(nm.lower().replace(" ", "_"), [])[:2] if data[o][0] in lex), None)
            if o: roots.setdefault(o, it); break
    new = {}
    for root, it in roots.items():
        q, seen, n = [(root, 0)], {root}, 0
        while q and n < cap:
            o, d = q.pop(0)
            for h in data[o][2]:
                if h in seen or h in roots: continue
                seen.add(h); q.append((h, d + 1)); forms = [x.replace("_", " ") for x in data[h][1]]
                if any(re.search(r"[\d']|^genus |\bfamily$", x) for x in forms): continue
                forms = sorted(forms, key=lambda x: -zf(x)); k = single(key(forms[0]))
                if k in look or k in new or any(single(key(x)) in look for x in forms): continue
                if zf(forms[0]) < 1.4 and not any(w in forms[0].split() for w in it.name.split()): continue
                if strict:
                    own = [w for w in forms[0].split() if w.lower() in it.name.split()]; rest = [w for w in forms[0].split() if w not in own]
                    if not (own and rest and min(zipf_frequency(w, 'en') for w in rest) >= 2.6 or d == 0 and not own and ' ' not in forms[0] and zf(forms[0]) >= 2.3): continue
                if any(zf(x) > 4.6 for x in forms): continue            # very common words here are almost always another sense
                e = Item([x for x in forms if len(x) < 40][:6]); 
                if not e.forms: continue
                e.tags = it.tags - drop; e.kind = 1; new[k] = e; n += 1
    items += new.values()
    for e in new.values():
        for x in e.forms: look.setdefault(single(key(x)), e)
# ---- named kinds from Wikipedia article titles: "palette knife", "lava lamp", "soda bread"
TITLES = os.environ.get("TITLES", "/home/claude/build/src/words/titles.tsv")
ODD = re.compile(r"roller coaster|palmar|ingrown|dysplastic|pavement|lobate|fiducial|toothed belt|asteroid|billed kite|tailed kite|coil gun|gondola lift|placenta|gastric|dental|aortic|bacterial|nuclear|quantum|seismic|genetic|virtual|syndrome|constellation|programming|software|magic lantern", re.I)
BAD = set("the a an of in on off to for from with by and or not no my your his her our list history great little new old first last lost dead three two four five seven under over my anti non jump foul rent like".split())
def kinds(items, look, drop, cap, skip=()):
    ends = collections.defaultdict(list)
    for line in open(TITLES, encoding="utf-8"):
        t, _, n = line.rstrip("\n").partition("\t"); w = t.split()
        if 2 <= len(w) <= 3 and re.fullmatch(r"[A-Za-z' -]+", t) and w[-1].islower() and not ODD.search(t) and not any(x.lower() in BAD or len(x) < 2 for x in w[:-1]) and (len(w) < 3 or w[1].islower()): ends[w[-1]].append((int(n or 0), t))
        if len(w) == 3 and w[-1].islower() and w[-2].islower(): ends[" ".join(w[-2:])].append((int(n or 0), t))
    out = {}
    for it in list(items):
        if it.kind or it.name in skip or it.tags & {"person", "building"} or not it.table: continue
        n = 0
        for nm in it.forms[:3]:
            if len(nm) < 3 or nm in NOEXPAND: continue
            for v, t in sorted(ends.get(nm, []), reverse=True):
                k = single(key(t))
                if n >= cap: break
                if k in look or k in out: continue
                e = Item([t]); e.tags = it.tags - drop; e.kind = 1 + 0.5 * (n / cap); out[k] = e; n += 1
    items += out.values(); return len(out)
# ---- phrases
PL = dict(kitchen="in a kitchen", bathroom="in a bathroom", bedroom="in a bedroom", lounge="in a living room", garage="in a garage", garden="in a garden", school="at school", office="in an office", hospital="in a hospital", beach="at the beach", farm="on a farm", shop="in a big supermarket", park="in a park", street="on a city street", forest="in a forest", sea="in or on the sea", sky="in the sky", airport="at an airport", party="at a party", gym="at a gym", restaurant="in a restaurant", hotel="in a hotel", car="in a car", camp="on a camping trip", bag="in a handbag or backpack", museum="in a museum", castle="in a castle", church="in a church", station="at a railway station", playground="in a playground", shed="in a shed", toolbox="in a toolbox", site="on a building site", library="in a library", cinema="at a cinema", pub="in a pub", boat="on a boat", hairdresser="at a hairdresser's", attic="in an attic", wedding="at a wedding", picnic="on a picnic", desk="on a desk")
ADJ = dict(round="round", flat="flat", soft="soft", sharp="sharp", heavy="heavy", lightw="very light in weight", tiny="small enough to fit in your pocket", big="bigger than you", hot="hot", cold="cold", wet="wet", sticky="sticky", noisy="noisy", smelly="smelly", dear="expensive", cheap="cheap", fragile="easy to break", dangerous="dangerous", long="long and thin")
CL = dict(wood="made of wood", metal="made of metal", plastic="made of plastic", glass="made of glass", paper="made of paper", fabric="made of fabric", leather="made of leather", rubber="made of rubber", stone="made of stone or pottery", wheels="with wheels", handle="with a handle", lid="with a lid", buttons="with buttons", holes="with holes in it", legs="with legs", numbers="with numbers on it", electric="that needs electricity", battery="that runs on a battery", light="that lights up", spins="that spins", opens="you can open", fold="you can fold", hang="you can hang up", sit="you can sit on", ride="you can ride", throw="you can throw", wear="you can wear", climb="you can climb", wash="you have to wash", float="that floats", burn="that burns easily", gift="you could give as a gift", kids="children love", daily="people use every day", clean="you use for cleaning or washing", cut="you can cut with", hand="you can hold in one hand", old="that people already had 200 years ago", steal="a thief would want to steal", music="that plays music", write="you can write or draw with")
CAT = dict(clothes="an item of clothing", vehicle="a vehicle", toy="a toy or game", tool="a tool", flower="a flower")
AN = dict(mammal=("a mammal", 1), bird=("a bird", 1), fish=("a fish", 1), insect=("an insect", 1), reptile=("a reptile", 1))
AT = dict(pet="that people keep as a pet", farm="that lives on a farm", zoo="you'd see at a zoo", sea="that lives in the sea", africa="that lives in Africa", jungle="that lives in the jungle", forest="that lives in a forest", garden="you'd see in a garden", arctic="that lives somewhere freezing cold", desert="that lives in the desert", water="that lives in or near water", asia="that lives in Asia", fur="with fur", feathers="with feathers", tail="with a tail", horns="with horns or antlers", beak="with a beak", wings="with wings", teeth="with sharp teeth", claws="with claws", shell="with a shell", ears="with big ears", fins="with fins", legs4="with four legs", legs2="with two legs", legs6="with six legs", nolegs="with no legs", longneck="with a long neck", tusks="with tusks", stripes="with stripes", spots="with spots", big="that is bigger than you", small="that is small enough to hold in your hand", heavy="that is very heavy", brown="that is brown", black="that is black", white="that is white", grey="that is grey", green="that is green", red="that is red", orange="that is orange", yellow="that is yellow", blue="that is blue", pink="that is pink", colourful="that is very colourful", fast="that is fast", slow="that is slow", dangerous="that is dangerous", noisy="that is noisy", quiet="that is very quiet", clever="that is clever", cute="that people find cute", strong="that is strong", smelly="that is smelly", slimy="that is slimy", swim="that can swim", flies="that can fly", climb="that can climb", jump="that can jump", hunts="that hunts other animals", grass="that eats plants", eggs="that lays eggs", night="that comes out at night", burrow="that digs a burrow", sleep="that sleeps through winter", eatmeat="that people eat", film="that often stars in films or cartoons", ride="that people ride", pest="that people see as a pest", sting="that can sting or bite you")
FC = dict(fruit="a fruit", veg="a vegetable", meat="a meat", drink="a drink", sweetthing="a sweet or candy", pudding="a dessert", snack="a snack", sauce="a sauce or dip", sandwich="a sandwich filling", meal="a meal", breakfast="a breakfast food", bakery="something from a bakery", seafood="a seafood dish", dairy="a dairy food")
FT = dict(red="that is red", green="that is green", yellow="that is yellow", orange="that is orange", brown="that is brown", white="that is white", purple="that is purple", pink="that is pink", black="that is black", round="that is round", long="that is long and thin", sweet="that tastes sweet", salty="that tastes salty", sour="that tastes sour", spicy="that is spicy", crunchy="that is crunchy", soft="that is soft", sticky="that is sticky", juicy="that is juicy", messy="that is messy to eat", smelly="with a strong smell", hot="served hot", cold="served cold", fried="that is fried", baked="that is baked", boiled="that you boil", raw="you can eat raw", tin="that comes in a tin", jar="that comes in a jar", fridge="you keep in the fridge", peel="that you peel", melts="that melts", healthy="that is healthy", unhealthy="that is unhealthy", protein="that is full of protein", garden="you can grow in a garden", tree="that grows on a tree", party="you'd have at a party", cinema="you'd have at the cinema", picnic="you'd take on a picnic", school="in a school lunch box", restaurant="you'd order in a restaurant", pub="you'd have in a pub", hotel="at a hotel breakfast", barbecue="at a barbecue", beach="you'd have at the beach", wedding="you'd have at a wedding", farm="that comes from a farm", salad="you'd put in a salad", pizza="you'd put on a pizza", sandwich="you'd put in a sandwich", breakfast="for breakfast", dip="you'd dip chips in", fizzy="that is fizzy", alcohol="with alcohol in it", caffeine="with caffeine in it")
LIGHTS = "torch lantern candle tea light lamp chandelier light bulb fairy lights matches lighter bonfire fireplace television projector phone smartwatch computer laptop tablet monitor computer screen traffic lights lamp post lighthouse sun moon star lightning fireworks sparklers headlights car motorbike bicycle ambulance police car fire engine aeroplane helicopter train bus lorry fridge oven microwave remote control digital camera christmas tree disco ball jukebox slot machine vending machine satellite lava firefly calculator alarm clock router keyboard helmet drone rocket exit sign cinema screen photocopier scanner x-ray machine".split()
# existing hand-written lists → tags
BASE_T = {"something you'd find in a kitchen": "kitchen", "something you'd find in a bathroom": "bathroom", "something you'd find in a bedroom": "bedroom", "something you'd find in a living room": "lounge", "something you'd find in a garage": "garage", "something you'd find in a garden": "garden", "something you'd find in a classroom": "school", "something you'd find in a school bag": "school", "something you'd find on an office desk": "office desk", "something you'd find in a hospital": "hospital", "something you'd find at the beach": "beach", "something you'd find on a farm": "farm", "something you'd see in a supermarket besides food": "shop", "something you'd see in a park": "park", "something you'd see on a city street": "street", "something you'd find in a forest": "forest", "something you'd find at an airport": "airport", "something you'd find at a birthday party": "party", "something you'd find in a gym": "gym", "something you'd find in a restaurant": "restaurant", "something you'd find in a hotel room": "hotel", "something you'd find in a car": "car", "something you'd take camping": "camp", "something you'd find in a handbag": "bag", "something you'd see in a museum": "museum", "something you'd find in a castle": "castle", "something you'd see in a church": "church", "something you'd find at a railway station": "station", "something you'd find in a playground": "playground", "something you'd find in a toolbox": "toolbox garage", "something you'd find on a building site": "site", "something you'd find in a library": "library", "something you'd find in a cinema": "cinema", "something you'd find at a hairdresser's": "hairdresser", "something you'd see at a wedding": "wedding", "something you'd take on a picnic": "picnic",
 "something round": "round", "something soft": "soft", "something sharp": "sharp", "something heavy": "heavy", "something very light in weight": "lightw", "something found in a pocket": "tiny", "something hot": "hot", "something cold": "cold", "something sticky": "sticky", "something noisy": "noisy", "something that smells bad": "smelly", "something that smells nice": "smelly", "something that breaks easily": "fragile", "something made of wood": "wood", "something made of metal": "metal", "something made of plastic": "plastic", "something made of glass": "glass", "something made of paper": "paper", "something made of leather": "leather", "something made of rubber": "rubber", "something made of wool": "fabric", "something with wheels": "wheels", "something with a handle": "handle", "something with a lid": "lid", "something with buttons": "buttons", "something with holes in it": "holes", "something with numbers on it": "numbers", "something that needs electricity to work": "electric", "something that needs a battery": "battery", "something that gives off light": "light", "something that spins": "spins", "something you open": "opens", "something you can fold": "fold", "something you'd hang on a wall": "hang", "something you can ride": "ride", "something you can throw": "throw", "an item of clothing": "wear clothes", "something you can climb": "climb", "something that floats on water": "float", "a toy": "toy kids", "a tool": "tool", "a vehicle": "vehicle", "a flower": "flower"}
# very general existing lists get bigger too: prompt → test on tags
SINGLE = {**{f"something you'd find {v}": k for k, v in PL.items()}}
def rank(cands, tags):
    out = []
    for it in cands:
        s = zf(it.name)
        s = max(s, *(zf(f) for f in it.forms[1:3])) if len(it.forms) > 1 else s
        spec = 2.4 / max(1, len(it.tags & set(PL))) ** 0.7 if any(t in PL for t in tags) else 0
        s = min(max(s, 1.0) if it.kind else s, 5.0) + spec + 0.9 * sum(t in it.src for t in tags) - 1.6 * it.kind - (0.8 if it.tags & {"person", "building"} else 0); out.append((-s, it.name, it))
    return [x[2] for x in sorted(out, key=lambda t: t[:2])]
def show(it):
    fs, seen = [], set()
    for f in it.forms:
        if "|" in f or f.lower() in seen: continue
        seen.add(f.lower()); fs.append(f)
    fs[0] = fs[0][0].upper() + fs[0][1:]; return "|".join(fs[:12])
W = wordnet(); Q = []; prompts = set()
def emit(p, c, fam, tags, cands, q=5, least=24):
    if p in prompts or len(cands) < least: return False
    prompts.add(p); Q.append(dict(key="gen|" + "+".join(tags) + "|" + fam, p=p, c=c, fam="gen." + tags[0], q=q, loose=1, tags=list(tags), a=[show(i) for i in rank(cands, tags)])); return True
def good(a, b, both, lo=24): return len(both) >= lo and sum(not i.kind for i in both) >= 14 and len(both) <= 0.82 * len(a) and len(both) <= 0.9 * len(b)
def LETTERS(S, names):
    for t in names:
        if t in ("steal", "twohands", "write", "hand", "old", "legs", "numbers", "desk", "shop"): continue
        by = collections.defaultdict(list)
        for i in S[t]: by[i.name[0].upper()].append(i)
        best = sorted((l for l in by if l.isalpha() and len([i for i in by[l] if not i.kind]) >= 14), key=lambda l: -len([i for i in by[l] if not i.kind]))[:7]
        for l in best: emit("Name something " + ("you'd find " + PL[t] if t in PL else {**ADJ, **CL}[t]) + f" that starts with {l}", "everyday", "letter " + l, [t, "letter"], by[l])
def main():
    base = json.load(open(sys.argv[2])) if len(sys.argv) > 2 else []
    # ------------------------------------------------ things
    things, look = load(["things1.txt", "things2.txt"])
    for it in things:
        t = it.tags
        if "home" in t: t |= {"kitchen", "lounge", "bedroom"}
        if "burnsyou" in t: t |= {"hot", "dangerous"}
        if "picnic" in t: t.add("picnic")
        if "outdoors" in t: t |= {"garden", "park"} if t & {"nature"} and not t & {"sea", "sky", "farm"} else set()
        if t & {"toolbox"} : t |= {"garage", "shed"}
        if "pub" in t and "restaurant" not in t and t & {"glass"}: t.add("restaurant")
        lit = "light" in t; t.discard("light")
        if t & {"T"} or (lit and not t & {"electric", "heavy"}): t.add("lightw")
        if "T" in t: t |= {"tiny", "hand", "lightw"}
        if "S" in t: t |= {"hand"}
        if t & {"M", "L"} and not t & {"person", "building"}: t.add("twohands")
        if t & {"X"} and not t & {"flat"}: t |= {"big"}
        if t & {"X", "L"} and "lightw" not in t and not t & {"person", "sky", "plant"}: t.add("heavy")
        if "dear" in t and t & {"T", "S", "M"}: t.add("steal")
        if "battery" in t: t.add("electric")
        if "person" in t: t -= {"heavy", "big", "twohands"}
    for nm in re.findall(r"\S+", ""): pass
    L = " " + " ".join(LIGHTS) + " "
    for it in things:
        if any(f" {f} " in L for f in it.forms if len(f) > 3): it.tags.add("light")
    for b in base:
        t = BASE_T.get(b["p"][5:])
        if not t: continue
        for a in b["a"]:
            forms = a.split("|"); it = next((look[single(key(f))] for f in forms if single(key(f)) in look), None)
            if not it:
                forms[0] = forms[0] if forms[0][1:] != forms[0][1:].lower() else forms[0].lower(); it = Item(forms); things.append(it)
                for f in forms: look.setdefault(single(key(f)), it)
            it.tags |= set(t.split()); it.src |= set(t.split())
    fix(things, look)
    n0 = len(things); expand(things, look, {"06", "17", "20"}, COL | {"daily", "cheap", "kids", "tiny", "T", "S", "numbers", "wedding", "lightw", "bag", "person", "steal"}, 40, True)
    kinds(things, look, COL | {"daily", "cheap", "kids", "tiny", "T", "S", "numbers", "wedding", "lightw", "bag", "person", "steal"} - {"tiny", "cheap", "daily", "lightw"}, 34, {"train", "bus", "car", "ship", "boat", "organ", "pearl", "baby", "island", "star", "planet", "wave", "cat", "dog", "cloud", "statue", "castle", "sun", "moon", "gold", "map", "present", "ghost", "road", "shark", "field", "bomb", "crystal", "cross", "book", "cave", "volcano", "magazine", "newspaper", "comic", "novel", "sea cave", "path", "cement", "surprise", "blood", "money", "photograph", "file", "signal", "food", "video camera", "fire", "coaster", "plate", "nail", "belt", "kite", "apron", "mouse", "chain", "stamp", "marble", "slide", "trunk", "crane", "ring", "crown", "shield", "drum", "tie", "vest", "brush", "marker pen", "screen", "monitor", "seal", "bouquet", "plaster", "tile", "calendar", "diary", "washing machine", "jigsaw", "thermometer", "plough", "stable", "rock", "stone", "lake", "river", "stream", "engine", "station", "motorbike", "drone", "helicopter", "aeroplane", "rocket", "submarine", "ferry", "yacht", "traffic", "tunnel", "bridge"})
    print("things", n0, "→", len(things))
    by = lambda t: [i for i in things if t in i.tags]; S = {t: by(t) for t in {**PL, **ADJ, **CL, **CAT}}
    for t in sorted(S, key=lambda t: len(S[t])): print(t, len(S[t]), end="  ")
    if os.environ.get("LISTS"):
        for t in S: print("\n#" + t, ",".join(i.name for i in rank([i for i in S[t] if not i.kind], [t])[:int(os.environ["LISTS"])]))
        print("\n#KINDS", ",".join(e.name for e in things if e.kind)); return
    print(); H = {t: set(map(id, v)) for t, v in S.items()}
    def both(a, b): return [i for i in S[a] if id(i) in H[b]]
    for t in {**PL, **ADJ, **CL}: emit("Name something " + ("you'd find " + PL[t] if t in PL else {**ADJ, **CL}[t]), "everyday", "one", [t], S[t])
    skip = {("old", "battery"), ("electric", "old"), ("battery", "old"), ("plastic", "old"), ("light", "old"), ("old", "light"), ("buttons", "old"), ("sea", "wear"), ("beach", "burn"), ("sky", "heavy"), ("sky", "old"), ("wet", "clean"), ("wear", "hang"), ("sit", "legs"), ("tiny", "lightw"), ("big", "heavy"), ("cheap", "lightw")}
    pr = []
    for a in PL:
        for b in {**ADJ, **CL}:
            x = both(a, b)
            if good(S[a], S[b], x) and (a, b) not in skip and (b, a) not in skip: pr.append((a, b, x, f"Name something {ADJ[b] + ' ' if b in ADJ and len(ADJ[b].split()) == 1 else ''}you'd find {PL[a]}" + ("" if b in ADJ and len(ADJ[b].split()) == 1 else (" that is " + ADJ[b]) if b in ADJ else (" that is " if CL[b].startswith("made") else " that you " if False else " ") + (CL[b] if not CL[b].startswith(("you ", "children", "people", "a thief")) else "that " + CL[b]) )))
    for a, b in itertools.combinations({**ADJ, **CL}, 2):
        x = both(a, b); 
        if not good(S[a], S[b], x) or not good(S[b], S[a], x) or (a, b) in skip or (b, a) in skip: continue
        if {a, b} <= {"wood", "metal", "plastic", "glass", "paper", "fabric", "leather", "rubber", "stone"} : continue
        if a in ADJ and b in ADJ: s = f"Name something {ADJ[a]} and {ADJ[b]}" if len((ADJ[a] + ADJ[b]).split()) == 2 or (len(ADJ[a].split()) == 1) else f"Name something {ADJ[b]} and {ADJ[a]}"
        elif a in ADJ: s = f"Name something {ADJ[a]} {CL[b]}" if not CL[b].startswith(("you", "that", "people", "children", "a thief")) and len(ADJ[a].split()) == 1 else f"Name something {ADJ[a]} {CL[b]}" if len(ADJ[a].split()) == 1 else f"Name something {CL[b]} that is {ADJ[a]}" if not CL[b].startswith(("you", "that", "people", "children", "a thief")) else None
        else:
            x1, x2 = CL[a], CL[b]; rel = ("you", "that", "people", "children", "a thief")
            s = f"Name something {x1} {x2}" if not x1.startswith(rel) else (f"Name something {x2} {x1}" if not x2.startswith(rel) else f"Name something {x1} and {x2}" if x1.split()[0] == x2.split()[0] and x1.split()[0] in ("that",) else None)
        if s: pr.append((a, b, x, s))
    for c in CAT:
        for b in {**ADJ, **CL, **PL}:
            x = both(c, b)
            if good(S[c], S[b], x, 25) and not (c == "clothes" and b in ("wear", "fabric", "clean")) and not (c == "vehicle" and b in ("ride", "metal", "heavy", "electric")): pr.append((c, b, x, f"Name {CAT[c]} " + ("that is " + ADJ[b] if b in ADJ else "you'd find " + PL[b] if b in PL else CL[b])))
    for a, b, x, s in pr: emit(s, "everyday", "two", [a, b], x)
    LETTERS(S, {**PL, **ADJ, **CL})
    nt = len(Q); print("thing questions", nt)
    # ------------------------------------------------ animals
    an, look = load(["animals.txt"]); an = [i for i in an if not i.tags & {"mythical"}]
    for b in base:
        if b["fam"] in ("cur.nature", "cur.animals") or b["p"][5:] in ("an animal",):
            pass
    n0 = len(an); expand(an, look, {"05"}, COL | {"small", "big", "spots", "stripes", "pet", "film", "cute", "clever", "farm", "ride", "zoo", "africa", "asia", "forest", "garden", "park"} - {"pet"}, 160)
    for i in an:
        if i.kind and i.tags & {"bird"} : i.tags -= {"pet"}
    print("animals", n0, "→", len(an)); S = {t: [i for i in an if t in i.tags] for t in {**AT, **AN}}; H = {t: set(map(id, v)) for t, v in S.items()}
    for t in AT: emit("Name an animal " + AT[t], "nature", "one", [t, "animal"], S[t], least=25)
    order = ["pet", "farm", "zoo", "sea", "africa", "jungle", "forest", "garden", "arctic", "desert", "water", "asia"]; where = set(order); have = {"fur", "feathers", "tail", "horns", "beak", "wings", "teeth", "claws", "shell", "ears", "fins", "legs4", "legs2", "legs6", "nolegs", "longneck", "tusks", "stripes", "spots"}
    for a, b in itertools.combinations(AT, 2):
        x = [i for i in S[a] if id(i) in H[b]]
        if len([i for i in x if not i.kind]) < 12 or not good(S[a], S[b], x, 20) or not good(S[b], S[a], x, 20) or (a in where and b in where): continue
        if a in COL and b in COL or (a in have and b in have): continue
        first, second = (b, a) if (b in have or (AT[b].startswith("that is") and a in where)) and a not in have else (a, b); A1, B1 = AT[first], AT[second]
        s = f"Name an animal {A1} {B1}" if A1.startswith("with") else f"Name an animal {A1} and {B1[8:]}" if A1.startswith("that is") and B1.startswith("that is") else f"Name an animal {A1} and {B1[5:]}" if B1.startswith("that") and A1.startswith("that") else f"Name an animal {A1} and {B1}"
        emit(s, "nature", "two", [a, b, "animal"], x, least=20)
    for c in AN:
        for t in AT:
            x = [i for i in S[c] if id(i) in H[t]]
            if len([i for i in x if not i.kind]) >= 10 and good(S[c], S[t], x, 20): emit(f"Name {AN[c][0]} {AT[t]}", "nature", "kind", [c, t, "animal"], x, least=20)
    na = len(Q) - nt; print("animal questions", na)
    # ------------------------------------------------ food
    fd, look = load(["food.txt"]); 
    for i in fd:
        if "expensive" in i.tags: i.tags.add("dear")
        if "carb" in i.tags or "fastfood" in i.tags or "seafood" in i.tags and "restaurant" in i.tags: i.tags.add("meal")
        if "drink" in i.tags: i.tags -= {"meal", "fastfood"}
        if "barbecue" in i.tags or "meat" in i.tags: i.tags.add("restaurant") if "meat" in i.tags else None
        if i.tags & {"drink", "sauce", "dairy"}: i.tags.add("fridge")
        if i.tags & {"meat", "veg", "seafood"} and "raw" not in i.tags: i.tags |= {"fridge"}
        if "sweetthing" in i.tags: i.tags |= {"snack", "sweet"}
        if "snack" in i.tags or i.tags & {"fruit", "bakery"}: i.tags |= {"picnic", "school"}
        if i.tags & {"fruit"} : i.tags |= {"garden"} if i.tags & {"purple", "red", "green"} else set()
    n0 = len(fd); expand(fd, look, {"13"}, COL | {"school", "party", "picnic", "cinema", "beach", "wedding"}, 40)
    kinds(fd, look, {"school", "party", "picnic", "cinema", "beach", "wedding"}, 60, {"fish", "duck", "jam", "rock", "water", "date", "oil", "apple", "orange", "plum", "beef", "rocket", "date", "ham", "squash", "cream", "stock", "jelly", "chips", "crisps", "nuts", "lime", "bitter", "port", "stout", "mint", "roll", "rice", "clove"})
    print("food", n0, "→", len(fd)); S = {t: [i for i in fd if t in i.tags] for t in {**FT, **FC}}; H = {t: set(map(id, v)) for t, v in S.items()}; nodrink = lambda x: [i for i in x if "drink" not in i.tags]
    for t in FT:
        if t in ("alcohol", "fizzy", "caffeine"): emit("Name a drink " + FT[t], "food", "one", [t, "food"], S[t], least=20)
        else: emit("Name a food " + FT[t], "food", "one", [t, "food"], nodrink(S[t]) if t not in ("cold", "hot") else S[t], least=25)
    place = {"party", "cinema", "picnic", "school", "restaurant", "pub", "hotel", "barbecue", "beach", "wedding", "farm", "salad", "pizza", "sandwich", "breakfast", "dip", "garden", "tree"}
    for a, b in itertools.combinations(FT, 2):
        if {a, b} & {"alcohol", "fizzy", "caffeine", "dip"} or (a in COL and b in COL) or (a in place and b in place) or {a, b} in ({"hot", "cold"}, {"healthy", "unhealthy"}, {"crunchy", "soft"}): continue
        x = nodrink([i for i in S[a] if id(i) in H[b]])
        if len([i for i in x if not i.kind]) < 14 or not good(S[a], S[b], x, 22) or not good(S[b], S[a], x, 22): continue
        A1, B1 = FT[a], FT[b]; s = f"Name a food {A1} and {B1[8:]}" if A1.startswith("that is") and B1.startswith("that is") else f"Name a {a} food {B1}" if a in COL and a != "orange" else f"Name an orange food {B1}" if a == "orange" else f"Name a food {A1} and {B1[5:]}" if A1.startswith("that") and B1.startswith("that") else f"Name a food {A1} and {B1}" if a not in place and b not in place and A1.split()[0] == B1.split()[0] else f"Name a food {B1} {A1}" if a in place and b not in place else f"Name a food {A1} {'and ' if b not in place else ''}{B1}"
        emit(s, "food", "two", [a, b, "food"], x, least=22)
    for c in FC:
        for t in FT:
            if t == c: continue
            x = [i for i in S[c] if id(i) in H[t]]
            if len([i for i in x if not i.kind]) >= 12 and good(S[c], S[t], x, 18): emit(f"Name {FC[c]} {FT[t]}", "food", "kind", [c, t, "food"], x, least=18)
    print("food questions", len(Q) - nt - na)
    with open(sys.argv[1], "w") as f:
        for q in Q: f.write(json.dumps(q, ensure_ascii=False) + "\n")
    n = sorted(len(q["a"]) for q in Q); fm = sorted(sum(len(a.split("|")) for a in q["a"]) for q in Q); print(len(Q), "questions; answers median", n[len(n) // 2], "accepted forms median", fm[len(fm) // 2])
main()
