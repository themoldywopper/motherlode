import re, collections
def load(fn, prefix=None):
    T = {}; cur = None
    for l in open(fn, encoding='utf8', errors='replace'):
        l = l.rstrip('\n')
        if l.startswith('['):
            cur = None
            if l == '[Term]': cur = {'syn': [], 'isa': [], 'part': [], 'xref': [], 'subset': [], 'def': ''}
            continue
        if cur is None or ': ' not in l: continue
        k, v = l.split(': ', 1)
        if k == 'id': cur['id'] = v; T[v] = cur
        elif k == 'name': cur['name'] = v
        elif k == 'def': cur['def'] = v
        elif k == 'synonym':
            m = re.match(r'"((?:[^"\\]|\\.)*)" (\w+)', v)
            if m: cur['syn'].append((m.group(1).replace('\\', ''), m.group(2)))
        elif k == 'is_a': cur['isa'].append(v.split(' ')[0])
        elif k == 'relationship':
            a = v.split(' ')
            if a[0] in ('part_of', 'BFO:0000050'): cur['part'].append(a[1])
        elif k == 'xref': cur['xref'].append(v.split(' ')[0])
        elif k == 'subset': cur['subset'].append(v)
        elif k == 'is_obsolete' and v == 'true': cur['obs'] = 1
    T = {k: v for k, v in T.items() if not v.get('obs') and 'name' in v and (not prefix or k.startswith(prefix))}
    return T
def children(T, part=False):
    C = collections.defaultdict(list)
    for k, v in T.items():
        for p in v['isa'] + (v['part'] if part else []): C[p].append(k)
    return C
def desc(C, r):
    out = {}; st = [r]
    while st:
        for y in C.get(st.pop(), ()):
            if y not in out: out[y] = 1; st.append(y)
    return list(out)
