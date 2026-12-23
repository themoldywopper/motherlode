"""Print random questions with top / middle / last answers for a hand check."""
import json, random, sys, glob, os
from base import OUT
fs = sys.argv[1].split(','); n = int(sys.argv[2]) if len(sys.argv) > 2 else 25
random.seed(int(sys.argv[3]) if len(sys.argv) > 3 else 1)
rows = [json.loads(l) for f in fs for l in open(f'{OUT}/words-{f}.jsonl')]
for r in random.sample(rows, min(n, len(rows))):
    a = r['a']; m = len(a) // 2
    print(f"[{r['q']}] {r['p']} ({len(a)}) :: {'; '.join(a[:7])} … {'; '.join(a[m:m+3])} … {'; '.join(a[-3:])}")
