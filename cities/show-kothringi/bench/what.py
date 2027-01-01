# What a model's triangles are spent on: python cities/show-kothringi/bench/what.py SCENE MODEL...
import sys; sys.path[:0]=['cities/show-kothringi']
import scenes, site_
scenes.build([sys.argv[1]])
for k in sys.argv[2:]:
    m = site_.PIECES[k]; print(k, m.count, [round(float(v), 1) for e in m.bounds() for v in e], dict(sorted(((q, sum(len(p[0]) for p in v)) for q, v in m.parts.items()), key=lambda r: -r[1])))
