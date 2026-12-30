"""What a player takes from this kit: small models of their own, each on its own zero, with a row in items.json. A room or a scene says where one stands and never casts it into another model.

    lay(m, 'PotTall', (x, y, z), turn, scale)      # m (a Mesh) remembers it; stand(m, part, at, turn) brings a part's things along with the part
    for key, at, turn, scale in m.take: ...        # whoever writes the rows places `made(key)` there, with `item(key)`

Pots lie; bunches hang, their zero at the hook, and are harvested there."""
import math
import sys
from pathlib import Path

import numpy as np

from lite import craft
from lite.mesh import Mesh
from stock import FIBRE

ITEMS = {'PotSmall': 'pot-small', 'PotTall': 'pot-tall', 'Bowl': 'bowl', 'RawPot': 'raw-pot', 'RawBowl': 'raw-bowl', 'BunchMat': 'bunch-mat', 'BunchFern': 'bunch-fern', 'BunchBush': 'bunch-bush', 'BunchBeard': 'bunch-beard', 'HungEel': 'hung-eel', 'BunchReed': 'bunch-reed', 'BunchMadder': 'bunch-madder'}
SIZE = {'PotSmall': (.115, .19), 'PotTall': (.115, .30), 'Bowl': (.135, .125), 'RawPot': (.12, .24), 'RawBowl': (.13, .12)}          # half its width, its height


def item(key): return 'red-clay-mound:'+ITEMS[key]


def lay(m, key, at, turn=0., scale=1.): m.__dict__.setdefault('take', []).append((key, tuple(float(v) for v in at), float(turn), round(float(scale), 3)))


def pot(m, at, r, h, raw=False, seed=0):
    """A pot of about this size: the nearest of the kit's own, a little larger or smaller."""
    K = ('RawPot', 'RawBowl') if raw else ('PotSmall', 'PotTall', 'Bowl'); key = min(K, key=lambda q: abs(math.log(h/r)-math.log(SIZE[q][1]/SIZE[q][0]))); lay(m, key, at, seed*1.7 % math.tau, float(np.clip(r/SIZE[key][0], .72, 1.25)))


def stand(m, part, at=(0, 0, 0), turn=0.):
    """A part added to m where it stands, and what lies on it."""
    m.add(part, at, turn); co, si = math.cos(turn), math.sin(turn)
    for key, p, a, s in getattr(part, 'take', ()): lay(m, key, (at[0]+p[0]*co-p[1]*si, at[1]+p[0]*si+p[1]*co, at[2]+p[2]), a+turn, s)


def made(key):
    """The thing itself, with one simple solid."""
    import rooms
    import yard
    m = Mesh()
    if key == 'HungEel':
        from stock import SHELF
        L = [(0, 0, .02), (.01, 0, -.06), (-.012, .008, -.25), (.014, -.006, -.45), (.004, .01, -.62), (.02, 0, -.74)]; craft.rope(m, [(0, 0, .06), (0, 0, -.03)], .006, FIBRE, sides=3, tail=False); P = craft.smooth_path(np.array(L), .07); n = len(P); A = np.linspace(0, math.tau, 8); w = np.interp(np.linspace(0, 1, n), (0, .06, .16, .7, 1), (.018, .034, .036, .028, .006)); G = np.array([[p+np.array([r*.72*math.cos(a), r*math.sin(a), 0]) for a in A] for p, r in zip(P, w)]); m.grid('RcGlaze', G[::-1], np.stack(np.broadcast_arrays((A/math.tau*.1)[None], (np.linspace(0, .5, n))[:, None]), -1), np.array([.26, .17, .10]), True); z0, z1, q = -.74, 0., .035
    elif key.startswith('Bunch'):
        i = {'BunchMat': 0, 'BunchFern': 1, 'BunchBush': 2, 'BunchBeard': 3}.get(key); L, r = (.56, .12) if i is None else (.52, .13)
        rooms.bunch(m, (0, 0, 0), L, r, {None: (1., .86, .52), 0: (.62, .62, .38), 1: (.66, .62, .36), 2: (.58, .60, .36), 3: (.72, .60, .38)}[i] if key != 'BunchMadder' else (.95, .50, .36), {None: 7}.get(i, i), 'reed' if i is None else 'leaf'); z0, z1, q = -L*.95, -.03, r*.7
    else:
        r, h = SIZE[key]; q, z0, z1 = r*.86, 0., h
        m.add(yard.small_pot(r, h, {'PotSmall': 11, 'PotTall': 4, 'Bowl': 8, 'RawPot': 3, 'RawBowl': 21}[key], raw=key.startswith('Raw')))
    m.hull([(q*math.cos(a), q*math.sin(a), z) for a in np.linspace(0, math.tau, 9)[:-1] for z in (z0, z1)]); return m


if __name__ == '__main__': sys.exit(str(Path(__file__).name)+': see items.json')
