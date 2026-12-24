"""Spots with a name that quests, guards and services stand on. The ids are those Thorn's own records gave them; two are new."""
import math
import numpy as np
from kit import *
import court, crown, gates, hill


def rows(p, world):
    out = []; h = lambda x, y: float(hill.height(x, y))+.05
    def add(need, name, kind, at, look, why): out.append(dict(id=f'{need}.{name}', need=need, kind=kind, at=world(at), turn=round(float(math.atan2(look[0], look[1]) % math.tau), 5), **{'for': why}, metres=[round(float(v), 2) for v in at]))
    add('fort-road', 'fort-end', 'road', (-266.5, -35., h(-266.5, -35)), (-1, 0), 'our paving ends at the fort west gate: the road from the world joins here')
    for n, a, b, l, w in (('guard', -217.2, -32.6, (.7, -.7), 'the toll guard, by day and, another one, by night'), ('cart', -215.4, -39.6, (-.7, .7), 'a cart stops here'), ('gate', -222.8, -38.9, (1, 0), 'the second guard, by the gate'), ('night-cart', -219.4, -37.4, (-1, .1), 'new: one covered cart is let through from here at night, and nobody looks in it')): add('fort-toll', n, 'stand', (a, b, h(a, b)), l, w)
    add('fort-jetty', 'watchman', 'stand', (-180.4, -22., QUAY+.05), (1, 0), 'the watch boat hand'); add('fort-jetty', 'mooring', 'mooring', (-181.5, -19.6, 0), (1, 0), 'the watch boat'); add('fort-jetty', 'door', 'stand', (-223.4, -22., h(-223.4, -22.)), (1, 0), 'outside the river gate')
    for k, l, w in (('workbench', (0, -1), 'armour workbench'), ('shrine', (0, -1), 'small Imperial shrine'), ('grindstone', (0, -1), 'grindstone')): add('fort-services', k, 'thing', (*court.SPOTS[k], Z+(.03 if k != 'shrine' else .18)), l, w)
    for n, a, l, w in (('captain', (-245., -33.2), (0, -1), 'teaches shield on the drill square by day'), ('pupil', (-246.4, -35.6), (0, 1), 'learns'), ('west-night', (-268.6, -37.6), (-1, 0), 'the night guard at the older gate')): add('fort-garrison', n, 'stand', (*a, h(*a) if a[0] < X0 else Z+.03), l, w)
    add('fort-garrison', 'lookout', 'stand', (crown.AT[2][0]+.6, crown.AT[2][1]-1.3, Z+7.52), (1, -.5), 'the lookout at the door of the reed hive on the broken tower'); add('fort-garrison', 'shelf', 'thing', crown.NICHE, (1, 0), 'new: behind the stone that stands proud, room for one small thing'); add('fort-garrison', 'walk', 'stand', (-240.6, -54.4, WALK+.02), (0, -1), 'a soldier leans on the parapet'); add('fort-garrison', 'bell', 'stand', (crown.AT[2][0]+1.1, crown.AT[2][1]+1.1, Z+13.72), (1, 1), 'the watch, by its bell'); return out
