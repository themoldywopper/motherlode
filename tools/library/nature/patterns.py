"""Pattern questions on top of any category set: first letter, last letter, length, number of words, words inside the name."""
import re, collections
from common import *

NUM = {2: 'two', 3: 'three', 4: 'four', 5: 'five', 6: 'six', 7: 'seven', 8: 'eight', 9: 'nine', 10: 'ten', 11: 'eleven', 12: 'twelve', 13: 'thirteen'}
def letters(s):
    return re.sub(r'[^a-z]', '', deacc(s).lower())

def answerable(ents, cap_):
    """honest fun rating from how many well-known answers exist"""
    k = sum(1 for e in ents if e[2] >= 3.55)
    q = 5 if k >= 14 else 4 if k >= 7 else 3 if k >= 3 else 2 if k >= 1 else 1
    return min(q, cap_)

def sub(ents, test):
    """entities with at least one name passing test; the best passing name becomes the display"""
    out = []
    for d, al, s in ents:
        ok = [x for x in [d] + list(al) if test(x)]
        if ok:
            out.append((ok[0], ok[1:], s if ok[0] == d else s - 0.8))
    return out

STOPW = set("the of and a an in de la le el du des st s with for on to la del di da en et von van common name great small large little".split())
def patterns(W, sid, np, c, qcap, ents, do='first last len words tok', minn=20, maxtok=40, plural=None, lastmax=14):
    """np: 'an animal'; sid: short id"""
    ents = [e for e in ents if not bad(e[0])]
    n0 = W.n
    total = len(ents)
    seen = set()
    if 'first' in do:
        for L in 'abcdefghijklmnopqrstuvwxyz':
            e = sub(ents, lambda x: letters(x)[:1] == L)
            if len(e) >= minn and len(e) < 0.6 * total:
                W.add(f'{sid}|first={L}', f'Name {np} beginning with {L.upper()}', c, f'first.{sid}', answerable(e, qcap), e, minn=minn)
    if 'last' in do:
        ls = []
        for L in 'abcdefghijklmnopqrstuvwxyz':
            e = sub(ents, lambda x: letters(x)[-1:] == L)
            if len(e) >= minn and len(e) < 0.6 * total: ls.append((L, e))
        for L, e in ls[:26]:
            W.add(f'{sid}|last={L}', f'Name {np} whose name ends with the letter {L.upper()}', c, f'last.{sid}', min(4, answerable(e, qcap)), e, minn=minn)
    if 'len' in do:
        for k in range(3, 13):
            e = sub(ents, lambda x: ' ' not in x and '-' not in x and len(letters(x)) == k)
            if len(e) >= minn and len(e) < 0.6 * total:
                W.add(f'{sid}|len={k}', f'Name {np} with exactly {NUM[k]} letters', c, f'len.{sid}', min(4, answerable(e, qcap)), e, minn=minn)
    if 'words' in do:
        for k in (2, 3, 4):
            e = sub(ents, lambda x: len(re.findall(r"[^\s-]+", x)) == k)
            if len(e) >= minn and len(e) < 0.65 * total:
                W.add(f'{sid}|words={k}', f'Name {np} with a {NUM[k]}-word name', c, f'words.{sid}', answerable(e, qcap), e, minn=minn)
    if 'rare' in do:
        for L in 'jkqvwxyz':
            e = sub(ents, lambda x: L in letters(x))
            if len(e) >= minn and len(e) < 0.5 * total:
                W.add(f'{sid}|has={L}', f'Name {np} with the letter {L.upper()} in its name', c, f'has.{sid}', min(4, answerable(e, qcap)), e, minn=minn)
        e = sub(ents, lambda x: bool(re.search(r'(.)\1', letters(x))))
        if len(e) >= minn and len(e) < 0.65 * total:
            W.add(f'{sid}|double', f'Name {np} with a double letter in its name', c, f'has.{sid}', min(4, answerable(e, qcap)), e, minn=minn)
        e = sub(ents, lambda x: 'e' not in letters(x))
        if len(e) >= minn and len(e) < 0.6 * total:
            W.add(f'{sid}|no=e', f'Name {np} without the letter E in its name', c, f'has.{sid}', min(4, answerable(e, qcap)), e, minn=minn)
    if 'tok' in do:
        cnt = collections.Counter()
        for d, al, s in ents:
            cnt.update(set(w for x in [d] + list(al) for w in re.findall(r"[a-z]{3,}", deacc(x).lower().replace("'s", ''))))
        npw = set(re.findall(r'[a-z]+', np.lower()))
        k = 0
        for w, n in cnt.most_common(400):
            if n < minn: break
            if w in STOPW or w in npw or n > 0.6 * total or zipf_frequency(w, 'en') < 2.6: continue
            rx = re.compile(r'\b' + w + r"(?:'s|s)?\b")
            e = sub(ents, lambda x: bool(rx.search(deacc(x).lower())))
            if len(e) < minn: continue
            W.add(f'{sid}|has-word={w}', f'Name {np} with "{w}" in its name', c, f'inword.{sid}', min(4, answerable(e, qcap)), e, minn=minn)
            k += 1
            if k >= maxtok: break
    return W.n - n0
