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

ITEMS = {'PotSmall': 'pot-small', 'PotTall': 'pot-tall', 'Bowl': 'bowl', 'RawPot': 'raw-pot', 'RawBowl': 'raw-bowl', 'BunchMat': 'bunch-mat', 'BunchFern': 'bunch-fern', 'BunchBush': 'bunch-bush', 'BunchBeard': 'bunch-beard', 'HungEel': 'hung-eel', 'BunchReed': 'bunch-reed', 'BunchMadder': 'bunch-madder',
         'PotPlain': 'pot-plain', 'BowlPlain': 'bowl-plain', 'Jug': 'jug', 'JarGreen': 'jar-green', 'Gourd': 'gourd', 'DyeRed': 'dye-red', 'DyeYellow': 'dye-yellow', 'DyeBlue': 'dye-blue'}
SIZE = {'PotSmall': (.115, .19), 'PotTall': (.115, .30), 'Bowl': (.135, .125), 'RawPot': (.12, .24), 'RawBowl': (.13, .12),
        'PotPlain': (.13, .21), 'BowlPlain': (.14, .09), 'Jug': (.12, .29), 'JarGreen': (.10, .24), 'Gourd': (.095, .24), 'DyeRed': (.13, .10), 'DyeYellow': (.13, .10), 'DyeBlue': (.13, .10)}          # half its width, its height


def item(key): return 'red-clay-mound:'+ITEMS[key]


def lay(m, key, at, turn=0., scale=1.): m.__dict__.setdefault('take', []).append((key, tuple(float(v) for v in at), float(turn), round(float(scale), 3)))


def pot(m, at, r, h, raw=False, seed=0):
    """A pot of about this size: the nearest of the kit's own, a little larger or smaller."""
    K = ('RawPot', 'RawBowl') if raw else ('PotSmall', 'PotTall', 'Bowl', 'PotPlain', 'BowlPlain', 'Jug', 'JarGreen'); n = sorted(K, key=lambda q: abs(math.log(h/r)-math.log(SIZE[q][1]/SIZE[q][0]))); key = n[0] if raw else n[int(seed*2.7+h*37+r*91) % 4];          # no two beside each other from one hand
    lay(m, key, at, seed*1.7 % math.tau, float(np.clip(r/SIZE[key][0], .72, 1.25)))


def stand(m, part, at=(0, 0, 0), turn=0.):
    """A part added to m where it stands, and what lies on it."""
    m.add(part, at, turn); co, si = math.cos(turn), math.sin(turn)
    for key, p, a, s in getattr(part, 'take', ()): lay(m, key, (at[0]+p[0]*co-p[1]*si, at[1]+p[0]*si+p[1]*co, at[2]+p[2]), a+turn, s)


def _plain(m, bowl):
    from living import loft, turned
    from stock import COIL
    P = [(.07, 0), (.115, .03), (.14, .075), (.138, .09), (.126, .088), (.10, .04), (.001, .022)] if bowl else [(.068, 0), (.115, .045), (.13, .095), (.112, .150), (.080, .178), (.095, .208), (.086, .210), (.068, .180), (.06, .12)]; n = len(loft(P)); turned(m, COIL, loft(P), np.interp(np.linspace(0, 1, n), (0, .2, .5, .72, .8, 1), (.6, .9, 1.12, 1., .5, .3))[:, None]*np.array([1.05, .92, .84]), 18, tile=.5)


def _jug(m, col, handle=True, k=1.):
    """Glazed to the belly, bare clay below, where the glaze ran down in tongues."""
    from living import loft, turned
    from stock import COIL, GLAZE
    P = loft([(.062*k, 0), (.105*k, .05), (.12*k, .12), (.10*k, .185), (.052*k, .225), (.048*k, .25), (.068*k, .282), (.060*k, .286), (.042*k, .25), (.03*k, .18)] if handle else [(.058, 0), (.088, .04), (.10, .11), (.092, .165), (.060, .195), (.066, .232), (.057, .236), (.045, .2), (.03, .14)]); lo = P[:5]; hi = P[4:]; turned(m, COIL, lo, np.linspace(.6, .95, 5)[:, None]*np.array([1.05, .9, .8]), 18, tile=.5); n = len(hi); turned(m, GLAZE, hi, np.interp(np.linspace(0, 1, n), (0, .1, .5, .7, .8, 1), (.7, 1, 1.05, 1., .45, .2))[:, None]*np.array(col), 18, tile=.6)
    if handle: from stock import METAL_; craft.rope(m, [(.045, 0, .262), (.095, 0, .275), (.135, 0, .235), (.135, 0, .185), (.108, 0, .145)], .013, craft.Stock(GLAZE, {'clay': (0., 1.)}, 1.), 'clay', sides=7, col=np.array(col)*.9, tail=False); del METAL_


def _gourd(m):
    from living import loft, turned
    from stock import GLAZE
    P = loft([(.001, .004), (.055, .006), (.092, .05), (.092, .095), (.056, .140), (.046, .160), (.050, .180), (.034, .212), (.012, .232), (.001, .236)]); turned(m, GLAZE, P, np.linspace(.75, 1.1, len(P))[:, None]*np.array([.86, .60, .30]), 16, tile=.7, lump=.02); craft.rope(m, [(.047*math.cos(t), .047*math.sin(t), .160) for t in np.linspace(0, math.tau, 13)], .006, FIBRE, sides=4, tail=False); craft.rope(m, [(0, 0, .23), (.012, 0, .25)], .008, FIBRE, 'bark', sides=5, tail=False)


def _dye(m, col):
    """A bowl heaped with ground colour, some of it on the rim."""
    from living import turned
    from stock import SLIP
    _plain(m, True); g = np.random.default_rng(int(col[0]*99)); turned(m, SLIP, [(.122, .078), (.10, .094), (.06, .118), (.02, .134), (.001, .136)], np.array(col), 16, tile=.35, lump=.04, seed=3)
    for i in range(9): t, q = g.uniform(0, math.tau), g.uniform(.128, .20); r = g.uniform(.006, .014); turned(m, SLIP, [(r, 0 if q > .15 else .088), (.001, .004 if q > .15 else .094)], np.array(col)*.9, 6, (q*math.cos(t), q*math.sin(t), 0), tile=.3)


OWN = {'PotPlain': lambda m: _plain(m, False), 'BowlPlain': lambda m: _plain(m, True), 'Jug': lambda m: _jug(m, (.42, .24, .10)), 'JarGreen': lambda m: _jug(m, (.22, .36, .27), False), 'Gourd': _gourd, 'DyeRed': lambda m: _dye(m, (.52, .07, .05)), 'DyeYellow': lambda m: _dye(m, (.84, .52, .09)), 'DyeBlue': lambda m: _dye(m, (.10, .20, .42))}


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
        rooms.bunch(m, (0, 0, 0), L, r, {None: (1., .86, .52), 0: (.62, .62, .38), 1: (.66, .62, .36), 2: (.58, .60, .36), 3: (.72, .60, .38)}[i] if key != 'BunchMadder' else (.95, .62, .50), {None: 7 if key == 'BunchMadder' else 6}.get(i, i), 'reed' if i is None else 'leaf'); z0, z1, q = -L*.95, -.03, r*.7
    elif key in OWN: OWN[key](m); r, h = SIZE[key]; q, z0, z1 = r*.86, 0., h
    else:
        r, h = SIZE[key]; q, z0, z1 = r*.86, 0., h
        m.add(yard.small_pot(r, h, {'PotSmall': 11, 'PotTall': 4, 'Bowl': 8, 'RawPot': 3, 'RawBowl': 21}[key], raw=key.startswith('Raw')))
    m.hull([(q*math.cos(a), q*math.sin(a), z) for a in np.linspace(0, math.tau, 9)[:-1] for z in (z0, z1)]); return m


if __name__ == '__main__': sys.exit(str(Path(__file__).name)+': see items.json')
