import json, sys, random
"""print questions compactly: show.py file [n random|all] [top] [mid] [last]"""
f = sys.argv[1]; n = sys.argv[2] if len(sys.argv) > 2 else '25'
T, M, L = (int(x) for x in (sys.argv[3:6] + ['5', '3', '3'][len(sys.argv[3:6]):]))
R = [json.loads(l) for l in open(f, encoding='utf8')]
if n != 'all': R = random.Random(7).sample(R, min(int(n), len(R)))
s = lambda x: x.split('|')[0]
for r in R:
    a = r['a']; m = len(a) // 2
    print(f"{r['p'][5:]} [{r['c'][:4]} {r['q']} n{len(a)}] " + ', '.join(map(s, a[:T])) + (' … ' + ', '.join(map(s, a[m:m + M])) if M else '') + (' … ' + ', '.join(map(s, a[-L:])) if L else ''))
