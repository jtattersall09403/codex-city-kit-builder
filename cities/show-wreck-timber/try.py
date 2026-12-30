"""python cities/show-wreck-timber/try.py SCENE [ROOM ...]     Build one scene in memory, say what each model costs, and check its rooms' furnishing."""
import sys
from look import MODS
from place import *
from importlib import import_module
name, want = sys.argv[1], sys.argv[2:]; M = import_module(MODS[name]); S = M.scene(); M.rooms()
if not want: print(' '.join(f'{k}:{m.count}' for k, (m, o) in sorted(MODELS.items(), key=lambda q: -q[1][0].count)[:14]), '| outside', sum(MODELS[r['key']][0].count for r in S.rows), '| draws', sum(len(MODELS[r['key']][0].parts) for r in S.rows))
[R.write() for R in [*ROOMS.values(), *S.spaces] if not want or R.name in want]
