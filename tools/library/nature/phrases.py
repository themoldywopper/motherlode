"""collect every multi-word or rare name used so far, for phrase counting"""
import pickle, sys, os
from common import *
S = set()
for fn in ('kindsets', 'bigsets', 'medsets', 'wikisets'):
    p = f'{WORK}/{fn}.pickle'
    if not os.path.exists(p): continue
    o = pickle.load(open(p, 'rb'))
    for v in o.values():
        L = v[3] if isinstance(v, tuple) and len(v) == 5 else v
        for d, al, s in L:
            for x in [d] + list(al):
                k = phr_key(x)
                if k and len(k.split()) <= 6: S.add(k)
from wn import syn
for s in syn.values():
    if s.pos in 'nv':
        for l in s.lem:
            k = phr_key(l.replace('_', ' '))
            if k: S.add(k)
open(WORK + '/phrases.txt', 'w').write('\n'.join(sorted(S)) + '\n')
print(len(S))
