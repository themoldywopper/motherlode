"""Category questions from WordNet trees with hand-written wording (kinds.txt)."""
import sys, re, collections, pickle
from common import *
from wn import *

HERE = os.path.dirname(os.path.abspath(__file__))
warn = []
def resolve(t):
    l, _, n = t.rpartition('.')
    for pos in 'nva':
        for i, num, c in sense.get(l.lower(), ()):
            if i[0] == pos and num == int(n): return i
    warn.append(t); return None

def parts(root, seen=None):
    out = {}; st = [root]
    while st:
        x = st.pop()
        for p, t in mero.get(x, ()):
            if p in ('%p',) and t not in out:
                out[t] = 1; st.append(t)
    return list(out)

GENERIC = set('thing object part item entity unit piece artifact artefact whole matter substance group'.split())
def members(spec):
    pos = []; stop = set(); drop = set(); extra = []
    for t in spec.split():
        if t.startswith('re:'): continue
        if t[0] == '-':
            r = resolve(t[1:]);  stop.add(r) if r else 0
        elif t[0] == '!':
            r = resolve(t[1:]);  drop.add(r) if r else 0
        elif t.startswith('+inst:'):
            r = resolve(t[6:])
            if r:
                for x in [r] + closure(r): extra += inst.get(x, []) 
        elif t.startswith('+self:'):
            r = resolve(t[6:]); extra.append(r) if r else 0
        elif t[0] == '+':
            r = resolve(t[1:]); extra += ([r] + closure(r)) if r else []
        elif t[0] == '~':
            r = resolve(t[1:]); extra += parts(r) if r else []
        elif t[0] == '>':
            r = None
            l, _, n = t[1:].rpartition('.')
            for i, num, c in sense.get(l.lower(), ()):
                if i[0] == 'v' and num == int(n): r = i
            if r: extra += closure(r)
            else: warn.append(t)
        else:
            r = resolve(t)
            if r: pos.append(r)
    ids = dict.fromkeys(x for r in pos for x in closure(r, stop))
    # secondary roots are themselves members (first root is the category itself)
    for r in pos[1:]:
        if r not in stop: ids[r] = 1
    for x in extra: ids[x] = 1
    for r in stop | drop: ids.pop(r, None)
    if pos: ids.pop(pos[0], None)
    return list(ids)

def entries(ids, person=None):
    out = []
    for i in ids:
        s = syn[i]
        d, al = display(i)
        key = d.replace(' ', '_')
        sh = max(share(l, i) for l in s.lem)
        if s.lex == 'noun.person' and sh < 0.12: continue
        if sh < 0.015: continue
        if d.lower() in GENERIC: continue
        if any(bad(l) for l in s.lem[:3]) or re.search(r'\b(offensive|slur|obscene|vulgar|sexual|disparag\w+|derogatory|ethnic)\b', s.gloss): continue
        out.append((d, al, score(i)))
    return out

def load_kinds():
    sec = ''; out = []
    for l in open(HERE + '/kinds.txt', encoding='utf8'):
        l = l.strip()
        if l.startswith('## '): sec = re.sub(r'[^a-z]+', '-', l[3:].lower()).strip('-')
        if not l or l[0] == '#': continue
        p, c, q, spec = l.split('|')
        out.append((sec, p, c, int(q), spec))
    return out

if __name__ == '__main__':
    W_ = Writer('wn-kinds')
    small = []; sets = {}
    for sec, p, c, q, spec in load_kinds():
        ids = members(spec)
        e = entries(ids)
        rx = re.match(r're:(\S+)', spec)
        if rx: e = [(d, [x for x in a if re.search(rx.group(1), x)], s) for d, a, s in e if re.search(rx.group(1), d)]
        key = 'kind|' + re.sub(r'^(a|an|the|something|someone) ', '', p)
        ok = W_.add(key, 'Name ' + p, c, 'kind.' + sec, q, e)
        if ok: sets[p] = [(d, a, s) for d, a, s in e]
        else: small.append((p, len(e)))
    W_.close()
    pickle.dump(sets, open(WORK + '/kindsets.pickle', 'wb'))
    print('unknown synsets:', ' '.join(dict.fromkeys(warn)))
    print('too small:', small)
