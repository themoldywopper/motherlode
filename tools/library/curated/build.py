#!/usr/bin/env python3
"""MOTHERLODE curated library builder.

Reads the compact hand-written lists in ./src/*.txt and writes JSONL questions.

Source format (one block per prompt):
  ## key ; category ; family ; q ; Name a fruit
  ~ Alternative wording ; another wording
  % wn=edible_fruit.n.1,citrus.n.1 ; keep=15 ; verb ; min=2.0 ; only=1
  - words, to, drop, from, the, WordNet, enlargement
  apple|apples, banana, orange
Answers are separated by commas or newlines, aliases by "|".
In "verb" blocks a "~" marks an optional my/your/the slot ("brush ~teeth") and
gerund / possessive variants are generated automatically.

usage: build.py [--wn DIR] [--out DIR] [--check]
"""
import sys, os, re, json, glob, unicodedata, argparse, collections
from wordfreq import zipf_frequency

HERE = os.path.dirname(os.path.abspath(__file__))
CATS = set("places people sport film music books games food nature science body words everyday history brands culture".split())

def fold(s):
    s = unicodedata.normalize("NFKD", s)
    s = "".join(ch for ch in s if not unicodedata.combining(ch)).lower()
    s = s.replace("&", " and ").replace("ø", "o").replace("ł", "l").replace("ß", "ss").replace("æ", "ae")
    s = re.sub(r"[’'`.]", "", s)
    s = re.sub(r"[^a-z0-9+#]+", " ", s).strip()
    s = re.sub(r"^(a|an|the) ", "", s)
    out = []
    for w in s.split():
        if len(w) > 3 and w.endswith("s") and not w.endswith(("ss", "us", "is")):
            w = w[:-1]
        out.append(w)
    return "".join(out)

# ---------------------------------------------------------------- WordNet
class WN:
    def __init__(self, d):
        self.data = {}
        self.index = {}
        with open(os.path.join(d, "data.noun"), encoding="latin-1") as f:
            for line in f:
                if line.startswith("  "):
                    continue
                left = line.split(" | ", 1)[0].split()
                off = left[0]
                n = int(left[3], 16)
                lem = [left[4 + 2 * i] for i in range(n)]
                p = 4 + 2 * n
                cnt = int(left[p]); p += 1
                hypo = []
                for i in range(cnt):
                    sym, tgt, pos = left[p], left[p + 1], left[p + 2]
                    p += 4
                    if sym in ("~", "~i") and pos == "n":
                        hypo.append(tgt)
                self.data[off] = (lem, hypo)
        with open(os.path.join(d, "index.noun"), encoding="latin-1") as f:
            for line in f:
                if line.startswith("  "):
                    continue
                t = line.split()
                n = int(t[2])
                self.index[t[0]] = t[-n:]
    def find(self, name):
        m = re.match(r"(.+)\.n\.(\d+)$", name)
        return self.index[m.group(1).lower()][int(m.group(2)) - 1]
    def hyponyms(self, name, depth=99, skip=()):
        root = self.find(name)
        skipset = {self.find(s) for s in skip}
        seen, out, q = {root}, [], [(root, 0)]
        while q:
            off, d = q.pop(0)
            if d >= depth:
                continue
            for h in self.data[off][1]:
                if h in seen or h in skipset:
                    continue
                seen.add(h)
                out.append([w.replace("_", " ") for w in self.data[h][0]])
                q.append((h, d + 1))
        return out

# ---------------------------------------------------------------- dariusk/corpora (CC0)
CORP = "/home/claude/build/src/curated/corpora"
def corpora(spec):
    """foods/fruits.json:fruits -> list of names (dicts give their 'name'/'color' value)"""
    path, _, key = spec.partition(":")
    hit = glob.glob(os.path.join(CORP, "*", "data", path))
    if not hit: return []
    d = json.load(open(hit[0], encoding="utf-8"))
    for k in [k for k in key.split(".") if k]: d = d[k]
    if isinstance(d, dict): d = list(d)
    out = []
    for x in d:
        if isinstance(x, dict): x = x.get("name") or x.get("color") or ""
        x = re.sub(r"\s*\(.*?\)", "", str(x)).strip()
        if x and "," not in x and "|" not in x: out.append(x)
    return out

# ---------------------------------------------------------------- shared aliases and spelling
SPELL = """colour color|grey gray|jewellery jewelry|pyjamas pajamas|pyjama pajama|tyre tire|tyres tires|aluminium aluminum|moustache mustache|doughnut donut|doughnuts donuts|yoghurt yogurt|chilli chili|chillies chilies|plough plow|litre liter|metre meter|theatre theater|centre center|fibre fiber|catalogue catalog|programme program|kerb curb|licence license|mould mold|mouldy moldy|savoury savory|flavour flavor|neighbour neighbor|neighbours neighbors|honour honor|humour humor|harbour harbor|armour armor|favourite favorite|travelling traveling|traveller traveler|woollen woolen|artefact artifact|aeroplane airplane|organiser organizer|organise organize|steriliser sterilizer|sanitiser sanitizer|moisturiser moisturizer|moulding molding|coloured colored|colouring coloring|plaster band-aid|vapour vapor|rumour rumor|labour labor|parlour parlor|saviour savior|odour odor|vigour vigor|behaviour behavior|glamour glamor|sulphur sulfur|sceptre scepter|spectre specter|sabre saber|calibre caliber|lustre luster|manoeuvre maneuver|paediatrician pediatrician|gynaecologist gynecologist|anaesthetist anesthetist|orthopaedic orthopedic|archaeologist archeologist|palaeontologist paleontologist|encyclopaedia encyclopedia|mum mom|mummy mommy|maths math|whisky whiskey|counsellor counselor|sculptor sculpter|jeweller jeweler|marshmallow marshmellow|omelette omelet|pretence pretense|defence defense|offence offense|cosy cozy|snowplough snowplow|draught draft|draughts drafts|storey story|cheque check|cheques checks|realise realize|apologise apologize|exercise excercise|exercising excercising|practise practice|practising practicing|cancelled canceled|modelling modeling|quarrelling quarreling|pickled pickeled|caramelised caramelized|fertiliser fertilizer|tranquilliser tranquilizer|memorise memorize|recognise recognize|analyse analyze|apologising apologizing|organising organizing""".split("|")
SPELL = [p.split(" ") for p in SPELL]
SMAP = {}
for x, y in SPELL:
    if x != "plaster":
        SMAP.setdefault(x, y); SMAP.setdefault(y, x)
def spell_variants(f):
    w = f.split(" ")
    v = [SMAP.get(x.lower(), x) if x.lower() in SMAP else x for x in w]
    return [" ".join(v)] if v != w else []
ALIAS = {}
def load_aliases(path):
    if not os.path.exists(path): return
    for line in open(path, encoding="utf-8"):
        line = line.strip()
        if not line or line.startswith("//"): continue
        for g in line.split(","):
            forms = [x.strip() for x in g.split("|") if x.strip()]
            for f in forms: ALIAS.setdefault(fold(f), []).append(forms)

# ---------------------------------------------------------------- verb helper
DOUBLE = set("run swim sit get put cut shop jog chat plan hug nap knit dig win hop skip trim mop scrub rub tap clap wrap pat set let hit spit step stop drop strip whip wag pop tip zip flip chop stir beg grab bat quit vlog blog unplug shut pin tan slip spin snap ship slap jam log sip pet hum grin nod rap trap pack_ bid vet sob strum drum prep slam map tag bet fit crop plug swap unzip refer pan fry_ jot rob skim dab shrug mug peg mend_ con sin whiz babysit slim trot gossip_ hotwire_".split())
def ger(v):
    if v in ("be",): return "being"
    if v in ("tie", "lie", "die", "untie"): return v[:-2] + "ying"
    if v in ("see", "flee", "agree", "dye", "tiptoe", "canoe", "singe"): return v + "ing"
    if v in ("picnic", "panic", "mimic"): return v + "king"
    if v.endswith("e") and not v.endswith("ee"): return v[:-1] + "ing"
    if v in DOUBLE: return v + v[-1] + "ing"
    return v + "ing"
def verb_forms(s):
    """returns list, first is display"""
    head, *rest = s.split(" ")
    rest = " ".join(rest)
    out = []
    heads = [head] if head.endswith("ing") and head not in ("sing", "bring", "ring", "swing", "ping", "string", "fling", "sting", "cling", "wing") else [head, ger(head)]
    for h in heads:
        if "~" in rest:
            for poss in ("your ", "", "my ", "the ", "a "):
                out.append((h + " " + rest.replace("~", poss)).strip())
        else:
            out.append((h + " " + rest).strip())
    return out

# ---------------------------------------------------------------- parsing
def cap(s):
    if s and s[0].islower() and s == s.lower():
        return s[0].upper() + s[1:]
    return s

def parse(path):
    blocks, cur = [], None
    for ln, line in enumerate(open(path, encoding="utf-8"), 1):
        line = line.rstrip("\n").strip()
        if not line or line.startswith("//"):
            continue
        if line.startswith("## "):
            f = [x.strip() for x in line[3:].split(";")]
            if len(f) != 5:
                raise SystemExit(f"{path}:{ln}: bad header {line}")
            cur = dict(key=f[0], c=f[1], fam=f[2], q=int(f[3]), p=f[4], alt=[], opt={}, drop=[], items=[], src=os.path.basename(path), ln=ln)
            blocks.append(cur)
        elif line.startswith("~ "):
            cur["alt"] += [x.strip() for x in line[2:].split(";") if x.strip()]
        elif line.startswith("% "):
            for o in line[2:].split(";"):
                o = o.strip()
                k, _, v = o.partition("=")
                cur["opt"][k.strip()] = v.strip() or True
        elif line.startswith("- "):
            cur["drop"] += [fold(x) for x in line[2:].split(",")]
        else:
            cur["items"] += [x.strip() for x in line.split(",") if x.strip()]
    return blocks

def zf(s):
    return zipf_frequency(s, "en")

# never shipped: characters owned by brands, crude words, junk
BAN = {fold(x) for x in """minion,minions,pikachu,pokeball,pokemon,hello kitty's bow,garfield,nemo,tigger,superman,batman,darth vader,eeyore,barney,
stormtrooper pilot,rebel pilot,cat in the hat,cat in the hat's hat,wally,where's wally,tardis,quidditch snitch,golden snitch,snitch,elsa,bambi,
minnie mouse's dress,tinkerbell,mickey mouse,dumbo toy,asshole,shithead,virginity,foreskin,sperm,bondage gear,chastity belt,noose,love bite,
duck's arse,molotov cocktail,dead bather,dead sea bather,murgh,condom,sexy,horny,slutty,embarassed,strip poker,urinal cake,fart in a lift,
hard labour,dwarf,little people,voyeur,prostitute,pimp,stripper,hooker,whore,slave,slaver,executioner's block""".replace("\n", "").split(",")}

def build(b, wn, warn):
    opt = b["opt"]
    entries, owner = [], {}
    def add(forms, tail):
        forms = [f.strip() for f in forms if f.strip()]
        folds = [fold(f) for f in forms]
        if not folds or not folds[0]:
            return
        hit = next((owner[x] for x in folds[:1] if x in owner), None)
        if hit is None and tail:
            hit = next((owner[x] for x in folds if x in owner), None)
        if hit is not None:
            if tail or forms[0]:
                e = entries[hit]
                for f, x in zip(forms, folds):
                    if x and x not in owner:
                        owner[x] = hit; e["forms"].append(f)
                if not tail:
                    warn(f"{b['key']}: duplicate '{forms[0]}' merged into '{e['forms'][0]}'")
            return
        e = {"forms": [], "tail": tail, "pos": len(entries)}
        i = len(entries)
        for f, x in zip(forms, folds):
            if not x:
                continue
            if x in owner:
                if owner[x] != i and not tail:
                    warn(f"{b['key']}: alias '{f}' of '{forms[0]}' already used by '{entries[owner[x]]['forms'][0]}'")
                continue
            owner[x] = i; e["forms"].append(f)
        entries.append(e)
    for it in b["items"]:
        forms = [x.strip() for x in it.split("|") if fold(x) not in BAN]
        if not forms: continue
        if opt.get("verb"):
            fs = []
            for f in forms:
                fs += verb_forms(f)
            forms = fs
        add(forms, False)
    nhand = len(entries)
    if opt.get("corp"):
        extra = []
        for spec in str(opt["corp"]).split(","):
            for x in corpora(spec.strip()):
                if fold(x) not in b["drop"] and fold(x) not in BAN and len(x) <= 34 and zf(x) >= float(opt.get("min", 0)): extra.append(x)
        extra.sort(key=lambda x: -zf(x))
        for x in extra: add([x if opt.get("caps") else x.lower() if x.lower() == x or not opt.get("proper") else x], True)
    if opt.get("wn") and wn:
        skip = [s.strip() for s in str(opt.get("wnx", "")).split(",") if s.strip()]
        minz = float(opt.get("min", 0))
        depth = int(opt.get("depth", 99))
        extra = []
        for root in str(opt["wn"]).split(","):
            for lem in wn.hyponyms(root.strip(), depth, skip):
                lem = [re.sub(r"\((a|p|ip)\)$", "", x) for x in lem]
                if any(fold(x) in b["drop"] or fold(x) in BAN for x in lem):
                    continue
                if any(len(x) > 34 for x in lem[:1]):
                    continue
                lem.sort(key=lambda x: -zf(x))
                if zf(lem[0]) < minz:
                    continue
                if opt.get("nocaps") and lem[0] != lem[0].lower():
                    continue
                extra.append(lem)
        extra.sort(key=lambda l: -zf(l[0]))
        for lem in extra:
            add(lem, True)
    # shared alias groups and British/American spellings, never stealing another entry's name
    for i, e in enumerate(entries):
        extra = []
        for f in list(e["forms"]):
            if not opt.get("noalias"):
                for g in ALIAS.get(fold(f), []): extra += g
        for f in list(e["forms"]) + extra: extra += spell_variants(f)
        for f in extra:
            x = fold(f)
            if x and x not in owner and x not in b["drop"]:
                owner[x] = i; e["forms"].append(f)
    keep = int(opt.get("keep", 15))
    hand = entries[:nhand]
    top, tail = hand[:keep], hand[keep:]
    fr = {id(e): r for r, e in enumerate(sorted(tail, key=lambda e: -max(zf(f) for f in e["forms"][:2])))}
    w = float(opt.get("fw", 0.4))
    tail = [e for _, e in sorted(((1 - w) * i + w * fr[id(e)], e["pos"], e) for i, e in enumerate(tail)) for e in [e]] if False else [
        e for _, _, e in sorted([((1 - w) * i + w * fr[id(e)], e["pos"], e) for i, e in enumerate(tail)], key=lambda t: (t[0], t[1]))]
    order = top + tail + entries[nhand:]
    a = ["|".join([cap(e["forms"][0])] + e["forms"][1:]) for e in order]
    q = {"key": b["key"], "p": b["p"], "alt": b["alt"], "c": b["c"], "fam": b["fam"], "q": b["q"], "a": a}
    if opt.get("word"):
        q["word"] = True
    return q, nhand

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--wn", default="/home/claude/build/src/curated/wn/package/dict")
    ap.add_argument("--out", default="/home/claude/build/questions")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--only")
    A = ap.parse_args()
    wn = WN(A.wn) if os.path.isdir(A.wn) else None
    load_aliases(os.path.join(HERE, "aliases.txt"))
    warnings, keys, prompts, total = [], {}, {}, collections.Counter()
    allq = []
    # the same concept written twice (same key, same prompt or a known twin) becomes one richer question
    TWIN = {"firstaid": "place|firstaid"}
    files, bykey, byprompt = [], {}, {}
    for path in sorted(glob.glob(os.path.join(HERE, "src", "*.txt"))):
        name = os.path.splitext(os.path.basename(path))[0]
        if A.only and A.only not in name:
            continue
        keepb = []
        for b in parse(path):
            b["key"] = TWIN.get(b["key"], b["key"])
            old = bykey.get(b["key"]) or byprompt.get(b["p"].lower())
            if old:
                old["items"] += b["items"]; old["drop"] += b["drop"]
                old["alt"] += [x for x in [b["p"]] + b["alt"] if x.lower() != old["p"].lower() and x not in old["alt"]]
                print(f"  merged {name}:{b['ln']} into {old['key']}")
                continue
            bykey[b["key"]] = b; byprompt[b["p"].lower()] = b
            keepb.append(b)
        files.append((name, keepb))
    for name, blocks in files:
        rows = []
        for b in blocks:
            q, nh = build(b, wn, warnings.append)
            where = f"{name}:{b['ln']}"
            if q["key"] in keys: warnings.append(f"DUP KEY {q['key']} {where} & {keys[q['key']]}")
            if q["p"].lower() in prompts: warnings.append(f"DUP PROMPT {q['p']} {where}")
            keys[q["key"]] = where; prompts[q["p"].lower()] = where
            if q["c"] not in CATS: warnings.append(f"BAD CAT {q['c']} {where}")
            if not q["p"].startswith("Name ") or len(q["p"]) > 80 or q["p"].endswith("."): warnings.append(f"BAD PROMPT {q['p']} {where}")
            if re.search(r"\ba [aeio]", q["p"]) or re.search(r"\ban [bcdfgjklmnpqrstvwxyz]", q["p"]): warnings.append(f"A/AN? {q['p']}")
            if len(q["a"]) < 20: warnings.append(f"SHORT {q['key']} {len(q['a'])}")
            elif len(q["a"]) < 40: warnings.append(f"thin {q['key']} {len(q['a'])}")
            rows.append(q); allq.append(q)
            total["answers"] += len(q["a"]); total["aliases"] += sum(x.count("|") for x in q["a"])
        with open(os.path.join(A.out, f"curated-{name}.jsonl"), "w", encoding="utf-8") as f:
            for q in rows:
                f.write(json.dumps(q, ensure_ascii=False) + "\n")
        print(f"{name}: {len(rows)} prompts, {sum(len(q['a']) for q in rows)} answers")
    # near duplicates
    sets = [(q["key"], {fold(x.split("|")[0]) for x in q["a"]}) for q in allq]
    for i in range(len(sets)):
        for j in range(i + 1, len(sets)):
            s, t = sets[i][1], sets[j][1]
            m = len(s & t)
            if m and m / len(s | t) > 0.5:
                warnings.append(f"JACCARD {m/len(s|t):.2f} {sets[i][0]} ~ {sets[j][0]}")
    for w in warnings: print("!", w)
    print("prompts", len(allq), "answers", total["answers"], "aliases", total["aliases"], "avg", round(total["answers"] / max(1, len(allq)), 1))

if __name__ == "__main__":
    main()
