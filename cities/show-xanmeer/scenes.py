"""The scenes and their rooms by name: get(name) gives (place, whether it is a room, the hour, its furnished folder)."""
import functools

import temple
from place import HERE

OUT = dict(temple=(temple.outdoors, 'morning'))
ROOM = dict(WaterHall=temple.hall)
SPACES = dict(DiversCamp=('temple', temple.camp))                                 # an open space that is furnished: its scene
PAIR = {'temple-top': 'WaterHall/hall-in', 'hall-in': 'DrownedTemple/temple-top'}


def space(name): return SPACES[name][1]()


@functools.lru_cache(None)
def get(name):
    if name in OUT: return OUT[name][0](), None, OUT[name][1], None
    d = HERE/'draft/rooms'/name; return ROOM[name](), name, 'day', d if (d/'furnish.json').exists() else None
