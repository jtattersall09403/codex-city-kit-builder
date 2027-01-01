# spent.py SCENE: what the outside of a scene is made of: each model by its copies, and the sheets
import sys; sys.path[:0]=['cities/show-kothringi']
from collections import Counter
import scenes, site_
s, = scenes.build([sys.argv[1]]); n = Counter(r['key'] for r in s.refs); M = Counter(); R = []
for k, c in n.items():
    m = site_.PIECES[k]; q = {a: sum(len(p[0]) for p in v) for a, v in m.parts.items()}; R.append((m.count*c, k, c, m.count, sorted(q.items(), key=lambda r: -r[1])[:3]))
    for a, b in q.items(): M[a] += b*c
print(sys.argv[1], sum(M.values()), M.most_common(8))
for r in sorted(R, reverse=True)[:16]: print('  ', *r)
