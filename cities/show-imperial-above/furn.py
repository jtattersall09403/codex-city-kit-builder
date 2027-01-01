""".venv-bpy/bin/python cities/show-imperial-above/furn.py MODULE [space]     Only the furnishing of a scene's spaces, worked out and checked: seconds a space. It writes the draft: never while a round builds or draws."""
import importlib, sys
import scenekit                                                                       # noqa: F401
S = importlib.import_module(sys.argv[1]).SCENE
D_ = []
for f in (S['outside'], *S['rooms']):
    if len(sys.argv) < 3 or f.__name__ == sys.argv[2]: D_.append(f()); D_[-1].write()
# what would stop the pack much later: a top with goods on it and nothing solid under it
import dig
from lite import nif
done = set()
for d in D_:
    for r in d.refs:
        k = r['key']; m = dig.KEEP[k]; lo, hi = m.bounds()
        if k in done or float((hi-lo).max()) > 4.6: continue
        done.add(k)
        try: nif.standing(dict(path=k, parts=m.merged(), boxes=m.boxes, hulls=m.hulls))
        except ValueError as e: print('   WRONG', str(e)[:260])
