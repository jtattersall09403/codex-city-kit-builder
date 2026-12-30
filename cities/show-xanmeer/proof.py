"""python cities/show-xanmeer/proof.py     Every piece of every scene against the game writer's own rules, before any export: tops that would drop goods, cost, colour over 1. Seconds."""
from place import MADE
import scenes
from lite import nif

for n in [*scenes.OUT, *scenes.ROOM]: scenes.get(n)
for k, m in MADE.items():
    try: nif.standing(dict(path='ARGXan'+k, parts=m.merged(), boxes=m.boxes, hulls=m.hulls))
    except ValueError as e: print(k, m.said[:60], str(e)[60:260])
    if (m.count > 6000 or len(m.parts) > 9) and not m.said.startswith(('house', 'head', 'vault', 'idol', 'flight')): print('over a piece', k, m.count, len(m.parts), m.said[:50])
print(len(MADE), 'pieces', sum(m.count for m in MADE.values()), 'triangles')
