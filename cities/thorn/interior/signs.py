"""The wall each building of Thorn is remembered by. Every maker stands with its back on y = 0, centred on x = 0.
The ideas are from research/Physical/wall-use-20261221; what is built is only what belongs to the wall."""
import math
import numpy as np
from shells import T, outline, path, TILE
from lite.mesh import Mesh, Face, normal
from lite.parts import band
from fittings import B, front, body, tone, STONE

W_ = lambda q: 'beam' if q not in STONE else 'dressed'


BOSS = ((1., 0., .62), (1., .040, .80), (.93, .050, 1.), (.80, .050, 1.), (.74, .024, .66), (.60, .022, .80), (.52, .036, .95), (.30, .058, 1.), (0., .066, 1.04))          # how far out, how proud, how light: a rim, a sunk ring, a boss
PAINT = (((1, 1, 1), (.42, .80, .72), (1., .74, .42)), ((1, 1, 1), (1., .55, .36), (.95, .92, .84)))          # rim, sunk ring and boss, washed with colour that has worn thin
def carved(m, x, z, r, col=1., n=16, paint=None):
    """One round stone cut in the wall: a flat rim with a rounded arris, a sunk ring and a boss that swells to its middle. Its stone is the plain strip bent round."""
    a = np.linspace(0, math.tau, n+1); v0, v1 = T('plain'); s = np.r_[0, np.cumsum([math.hypot((p[0]-q[0])*r, p[1]-q[1]) for p, q in zip(BOSS, BOSS[1:])])]; s = v0+(v1-v0)*(.08+.84*s/s[-1]); P = np.array([[(x-r*k*math.cos(t), d, z+r*k*math.sin(t)) for t in a] for k, d, _ in BOSS]); U = np.array([[(x*.37+z*.21+t*r/4*.8, v) for t in a] for v in s])
    m.grid('trim', P, U, np.repeat([col*c*np.array(PAINT[paint % 2][0 if j < 4 else 1 if j < 6 else 2] if paint is not None else (1, 1, 1.)) for j, (*_, c) in enumerate(BOSS)], n+1, 0), True, normal([P[2, 0], P[2, 1], P[3, 1]])[1] < 0)


def discs(st, w, z=1.9, r=.17, two=False, gaps=()):
    """A row of flush stone discs; none stands within a gap (from, to)."""
    m = Mesh(); n = max(3, round(w/.46))
    for row in range(2 if two else 1):
        for x in (np.arange(n-row)-(n-1-row)/2)*w/n:
            if any(a-r < x < b+r for a, b in gaps): continue
            carved(m, x, z+row*.42, r, .93 if row else 1., paint=round(x*9)+row)
    return m


def wave(st, w, z=1.45, rows=2):
    """A shallow carved wave."""
    m = Mesh(); s = np.linspace(-w/2, w/2, max(13, round(w/.10)))
    y0, y1 = z-.15, z+(rows-1)*.2+.15; m.poly('lime', [[w/2, .003, y0], [-w/2, .003, y0], [-w/2, .003, y1], [w/2, .003, y1]], None, np.array((.20, .36, .34)))          # its sunk ground is painted
    for x in (-w/2, w/2): path(m, 'trim', [[x, .004, y0-.025], [x, .004, y1+.025]], .06, .034, T('plain'), .96, normal=(0, 1, 0))
    for k in range(rows):          # each wave is cut in two steps, a broad low one with a narrow ridge on it, between two plain fillets
        P = np.column_stack((s, np.full(len(s), .004), z+k*.2+.065*np.sin(s*math.tau/.95+k*1.3))); path(m, 'trim', P, .085, .022, T('plain'), .86-.05*k, normal=(0, 1, 0)); path(m, 'trim', P+[0, .018, 0], .036, .022, T('plain'), 1., normal=(0, 1, 0))
    for y in (z-.15, z+(rows-1)*.2+.15): path(m, 'trim', [[-w/2, .004, y], [w/2, .004, y]], .05, .030, T('plain'), .96, normal=(0, 1, 0))
    return m


def chevron(st, w=.6, z=.95, h=1.35):
    m = Mesh(); n = max(3, round(h/.2))
    for k in range(n): y = z+k*h/n; path(m, 'trim', [[-w/2, .012, y], [0, .012, y+.16], [w/2, .012, y]], .05, .03, T('gilt') if k % 3 == 1 else T('plain'), .9, normal=(0, 1, 0))
    return m


def slips(st, w=1.3, z=.8, h=1.1):
    """A recess lined with overlapping painted clay slips, and a lip that keeps the splash in."""
    m = Mesh(); rows = max(4, round(h/.16)); n = max(4, round(w/.2)); R = np.random.default_rng(4)
    for r in range(rows):
        for c in range(n):
            x = -w/2+(c+.5)*w/n; y = z+(rows-1-r)*h/rows; k = R.uniform(.7, 1.); o = (c*7+r*13) % 40*.1; a = w/n/2*.96; v = T('bluetile') if (r+c) % 3 else T('teal'); v0, v1 = v[0]+(v[1]-v[0])*.12, v[1]-(v[1]-v[0])*.12
            m.quad('trim', [x+a, .055, y], [x-a, .055, y], [x-a, .012, y+h/rows*1.15], [x+a, .012, y+h/rows*1.15], [(o/4, v0), (o/4+.05, v0), (o/4+.05, v1), (o/4, v1)], k)
    B(m, 'trim', -w/2-.06, w/2+.06, 0, .16, z-.14, z-.02, 1., 's', 'mould')
    for s in (-1, 1): B(m, 'trim', s*(w/2+.03)-.04, s*(w/2+.03)+.04, 0, .09, z-.02, z+h+.04, 1., 'sb', 'plain')
    B(m, 'trim', -w/2-.07, w/2+.07, 0, .1, z+h+.04, z+h+.14, 1., 's', 'nosing'); return m


def slats(st, w, h=.90, pale=.95):
    """A low splash board: close upright boards with a shadow between, under one capping rail. It stands clear of the wall's own foot and frieze and ends below a window's sill."""
    m = Mesh(); n = max(4, round(w/.19)); d = .17
    B(m, 'beam', -w/2, w/2, 0, d, .03, h-.05, .45, 's')
    for i in range(n): x = -w/2+(i+.5)*w/n; a = w/n/2-.006; B(m, 'boards', x-a, x+a, d, d+.028, .04+(i % 3)*.006, h-.05, pale*(.82+.06*(i*7 % 4)), 's')
    for z in (.02, h-.17): B(m, 'beam', -w/2-.01, w/2+.01, d, d+.05, z, z+.10, .8, 's')
    B(m, 'beam', -w/2-.04, w/2+.04, 0, d+.075, h-.05, h, .95, 's'); return m


def battens(st, w, h=2.1):
    """Level battens that hold goods off the wall, on posts that pass in front of its frieze."""
    m = Mesh()
    for x in np.linspace(-w/2+.1, w/2-.1, max(2, round(w/1.1)+1)): B(m, 'beam', x-.045, x+.045, 0, .165, .05, h, .8, 's')
    for z in np.linspace(.25, h-.1, 6): B(m, 'deck', -w/2, w/2, .165, .20, z, z+.09, .95, 's')
    return m


def vents(st, w=1.6, z=1.4, rows=3):
    """Clay blocks set at a slant: air comes through, sight does not."""
    m = Mesh(); n = round(w/.27); h = .2
    B(m, 'clay', -w/2-.05, w/2+.05, 0, .012, z-.03, z+rows*h+.03, .2, 's')
    for r in range(rows):
        for i in range(n): x = -w/2+(i+.5+(r % 2)*.5)*w/n; m.box('clay', (min(x, w/2-.08), .05, z+r*h+.01), (.17, .06, h-.05), .5 if r % 2 else -.5, .95, skip='b')
        B(m, 'trim', -w/2-.05, w/2+.05, 0, .09, z+r*h-.025, z+r*h+.012, .9, 's', 'plain')
    B(m, 'trim', -w/2-.08, w/2+.08, 0, .11, z+rows*h, z+rows*h+.08, 1., 's', 'nosing'); return m


def lining(st, w, z=.92, h=1.0):
    """A fixed lining of split reed in panels, lashed to two rails: part of the wall, so undyed."""
    m = Mesh(); n = max(2, round(w/.85)); C = [(1, .97, .9), (.86, .8, .7)]
    for i in range(n): x0, x1 = -w/2+i*w/n+.03, -w/2+(i+1)*w/n-.03; B(m, 'reeds', x0, x1, 0, .03+.008*(i % 2), z, z+h, np.array(C[i % 2]), 's')
    for q in (z+h-.02, z+.06): B(m, 'trim', -w/2-.04, w/2+.04, 0, .06, q, q+.09, 1., 's', 'lash')
    return m


def ledge(st, w, z=1.95, knees=True):
    """One high ledge on wood or stone knees."""
    m = Mesh(); mat = W_(st); d = .34; B(m, 'deck' if mat == 'beam' else mat, -w/2, w/2, 0, d, z, z+.06, 1., 's')
    if mat != 'beam': B(m, 'trim', -w/2-.02, w/2+.02, 0, d+.02, z-.02, z+.09, 1., 'sbt', 'nosing')
    for x in np.linspace(-w/2+.18, w/2-.18, max(2, round(w/.9)+1)): m.beam('beam', [x, .04, z-.36], [x, d-.05, z-.02], .07, .07, .9); m.beam('beam', [x, .035, z-.42], [x, .035, z], .07, .07, .85)
    return m


def pegs(st, w, z=1.62, rail='carved'):
    m = Mesh(); B(m, 'trim', -w/2, w/2, 0, .04, z-.08, z+.08, 1., 's', rail)
    for x in np.linspace(-w/2+.12, w/2-.12, max(3, round(w/.24))): m.beam('beam', [x, .03, z-.01], [x, .15, z+.05], .032, .032, 1., ends=True)
    return m


def cups(st, w, z=.95):
    """A stone drip ledge with sunk ceramic cups."""
    m = Mesh(); B(m, 'trim', -w/2, w/2, 0, .24, z-.1, z, 1., 's', 'mould')
    for x in np.linspace(-w/2+.18, w/2-.18, max(3, round(w/.36))): m.lathe('clay', [x, .12, z-.02], [(.085, .02), (.095, .07), (.08, .07), (.05, .025), (0, .025)], 8, [1, 1, .8, .4, .3]); m.quad('trim', [x+.03, .008, z], [x-.03, .008, z], [x-.03, .008, z+.9], [x+.03, .008, z+.9], [(.1, T('teal')[0]), (.115, T('teal')[0]), (.115, T('teal')[1]), (.1, T('teal')[1])], .8)
    return m


def frame(st, w, z=.5, h=1.6):
    """A board panel between timbers, two bands cut into it."""
    m = Mesh()
    for x in (-w/2, w/2): m.beam('beam', [x, .06, z-.3], [x, .06, z+h+.2], .09, .09, .95, ends=True)
    for q in (z, z+h): m.beam('beam', [-w/2-.1, .06, q], [w/2+.1, .06, q], .07, .07, .95, ends=True)
    m.quad('boards', [w/2-.07, .05, z+.04], [-w/2+.07, .05, z+.04], [-w/2+.07, .05, z+h-.04], [w/2-.07, .05, z+h-.04], None, (.95, .85, .72))
    for q, k in ((z+.16, 'carved'), (z+h-.38, 'carved')): B(m, 'trim', -w/2+.07, w/2-.07, .05, .056, q, q+.2, 1., 'sewtb', k)
    return m


def radial(st='velothi', w=2.3):
    """Pigeonholes fanned round a pale half-disc: the teaching wall."""
    m = Mesh(); c = np.array([0, .85]); f = front(-w/2, w/2, .30, 0, 2.35); s = lambda P: np.column_stack((w/2-np.asarray(P)[:, 0], np.asarray(P)[:, 1])); R = [.42, .72, 1.02, 1.3]; B(m, 'block', -w/2, w/2, 0, .28, 0, .82, .9, 'sb'); B(m, 'trim', -w/2-.03, w/2+.03, 0, .33, .80, .9, 1., 's', 'nosing')
    a = np.linspace(0, math.pi, 13); P = np.column_stack((R[0]*np.cos(a), .9+R[0]*np.sin(a))); m.poly('lime', [[x, .10, z] for x, z in P][::-1], None, 1.)
    for k in range(3):
        n = 5+2*k; q = np.linspace(0, math.pi, n+1)
        for i in range(n):
            t = np.linspace(q[i]+.03, q[i+1]-.03, 3); r0, r1 = R[k]+.03, R[k+1]-.02; I = np.column_stack((np.r_[r0*np.cos(t), r1*np.cos(t[::-1])], .9+np.r_[r0*np.sin(t), r1*np.sin(t[::-1])])); m.poly('beam', [[x, .03, z] for x, z in I], None, .22)
        for x in q: m.beam('deck', [R[k]*math.cos(x), .15, .9+R[k]*math.sin(x)], [R[k+1]*math.cos(x), .15, .9+R[k+1]*math.sin(x)], .035, .28, .95, up=(0, 1, 0))
    for r in R: t = np.linspace(0, math.pi, 13); path(m, 'trim', np.column_stack((r*np.cos(t), np.full(13, .15), .9+r*np.sin(t))), .04, .30, T('gilt') if r == R[-1] else T('carved'), .95, normal=(0, 1, 0))
    return m


def channels(st, w=5., z=1.15, h=1.7):
    """The palace's field of irrigation channels: one main line, branches, and small sluices, in muted colour."""
    m = Mesh(); B(m, 'dressed', -w/2, w/2, 0, .05, z-.1, z+h+.1, (.95, .9, .8), 's'); y = .056
    def run(P, wd, k): path(m, 'trim', np.column_stack((np.array(P)[:, 0], np.full(len(P), y), np.array(P)[:, 1])), wd, .02, T(k), .95, normal=(0, 1, 0))
    run([(-w/2+.1, z+.15), (-w*.2, z+.28), (w*.1, z+.62), (w/2-.1, z+h*.62)], .09, 'teal'); R = np.random.default_rng(3)
    for i, x in enumerate(np.linspace(-w*.4, w*.4, 9)):
        b = np.interp(x, [-w/2, -w*.2, w*.1, w/2], [.15, .28, .62, h*.62]); up = i % 2 == 0; e = (h-.08) if up else .02; run([(x, z+b), (x+.10*(1 if up else -1), z+(b+e)/2), (x+.10*(1 if up else -1), z+e)], .04, 'teal')
        for q in (.35, .7): zz = z+b+(e-b)*q; run([(x-.02, zz), (x+.30, zz)], .025, 'gilt' if (i+int(q*10)) % 3 == 0 else 'plain')
    for q in (z-.16, z+h+.08): B(m, 'trim', -w/2-.05, w/2+.05, 0, .09, q, q+.14, 1., 's', 'wine')
    return m


def pins(st, w=1.2, z=1.0, h=.9):
    """A recessed lacquered case with its sample pins empty."""
    m = Mesh(); B(m, 'trim', -w/2, w/2, 0, .03, z, z+h, (.55, .4, .4), 'sbt', 'wine')
    for x in np.linspace(-w/2+.15, w/2-.15, 6):
        for q in (.25, .5, .75): m.beam('bronze', [x, .03, z+h*q], [x, .10, z+h*q+.02], .015, .015, 1.)
    for x in (-w/2, w/2): B(m, 'beam', x-.05, x+.05, 0, .13, z-.05, z+h+.05, .9, 's')
    for q in (z-.05, z+h): B(m, 'beam', -w/2-.09, w/2+.09, 0, .16, q, q+.07, 1., 's')
    return m


def screenvent(st, w=1.5, z=1.1, h=1.2):
    """A pierced clay screen in a stone frame."""
    m = Mesh(); f = front(-w/2, w/2, .05, z, z+h); m.poly('lime', [[w/2, .024, z], [-w/2, .024, z], [-w/2, .024, z+h], [w/2, .024, z+h]], None, .045); n = round(w/.25); k = round(h/.25)
    for i in range(n+1): x = -w/2+i*w/n; m.beam('clay', [x, .035, z], [x, .035, z+h], .05, .05, 1.)
    for j in range(k):
        for i in range(n): x = -w/2+(i+.5)*w/n; q = z+(j+.5)*h/k; m.beam('clay', [x-.11, .035, q-.11], [x+.11, .035, q+.11], .035, .04, .9); m.beam('clay', [x-.11, .035, q+.11], [x+.11, .035, q-.11], .035, .04, .9)
    for q in (z-.08, z+h): B(m, 'trim', -w/2-.1, w/2+.1, 0, .11, q, q+.1, 1., 's', 'plain')
    for s in (-1, 1): B(m, 'trim', s*(w/2+.045)-.05, s*(w/2+.045)+.05, 0, .10, z, z+h, .95, '', 'plain')
    return m


def backrest(st, w=1.7):
    """A slatted seat back lashed to posts over a fixed bench."""
    import fittings; m = fittings.bench(st, w)
    for x in np.linspace(-w/2+.05, w/2-.05, 3): m.beam('beam', [x, .04, .45], [x, .04, 1.25], .07, .07, .9, ends=True)
    for z in (.62, .82, 1.02): B(m, 'deck' if st != 'reed' else 'reeds', -w/2, w/2, .07, .10, z, z+.13, 1., '')
    B(m, 'trim', -w/2-.04, w/2+.04, .03, .12, 1.16, 1.28, 1., '', 'lash'); return m


def cradle(st, w=1.5, z=1.4):
    """A stick cradle for rolled mats."""
    m = Mesh()
    for x in (-w/2, w/2):
        m.beam('beam', [x, .03, z-.45], [x, .03, z+.35], .07, .07, .9, ends=True); m.beam('beam', [x, .03, z-.3], [x, .42, z], .05, .05, .9); m.beam('beam', [x, .42, z-.02], [x, .46, z+.2], .045, .045, .9, ends=True)
    for y, q in ((.1, z-.22), (.2, z-.14), (.3, z-.06), (.4, z+.02)): m.beam('reeds', [-w/2-.1, y, q], [w/2+.1, y, q], .04, .04, 1.)
    import furniture as W
    for k, (x0, x1, y, r) in enumerate(((-w/2+.06, w/2-.18, .15, .062), (-w/2+.14, w/2-.05, .29, .070))):          # two rolled mats lie in it, tied near their ends
        q = z-.22+(y-.1)*.8+.02+r; W.round_(m, (x0, y, q), (x1, y, q), r, 12, 'weave', .9-.12*k); [W.round_(m, (x, y, q), (x+.03, y, q), r+.006, 12, 'cloth', ends=False) for x in (x0+.2, x1-.23)]
    return m


def oilpans(st='velothi', w=1.6):
    """Low fireproof pans stepped into the wall for filling lamps."""
    m = Mesh()
    for k in range(3): x = (k-1)*w/3; h = .45+.2*k; B(m, 'block', x-w/6, x+w/6, 0, .46, 0, h, .9, 'sb'); B(m, 'trim', x-w/6-.01, x+w/6+.01, 0, .49, h, h+.08, 1., 's', 'nosing'); m.lathe('bronze', [x, .25, h+.08], [(.10, 0), (.17, .07), (.16, .07), (.08, .015), (0, .015)], 10, [1, 1, .8, .5, .4])
    m.quad('lime', [w/2, .012, 1.15], [-w/2, .012, .75], [-w/2, .012, 1.9], [w/2, .012, 1.9], None, 1.); m.boxes.append([0, .23, .4, w, .46, .8, 0.]); return m


def board(st, w=1.5, z=.95, h=.9):
    """A plain boarded back for a clerk or a repair bench, with grooved strips."""
    m = Mesh(); B(m, 'boards', -w/2, w/2, 0, .035, z, z+h, 1., 's')
    for q in np.linspace(z+.12, z+h-.12, 4): B(m, 'beam', -w/2+.04, w/2-.04, .035, .055, q, q+.03, .9, '')
    B(m, 'beam', -w/2-.04, w/2+.04, 0, .12, z-.07, z, .95, 's'); B(m, 'beam', -w/2-.04, w/2+.04, 0, .07, z+h, z+h+.07, .95, 's'); return m


# name: (maker, usual width, depth, clear floor, needs plain wall high up)
SIGNS = dict(discs=(discs, 2.2, .06, .4, 0), wave=(wave, 2.6, .06, .4, 1), chevron=(chevron, .6, .06, .4, 1), slips=(slips, 1.4, .18, .7, 1), slats=(slats, 2.2, .25, .4, 0), battens=(battens, 2.4, .2, .5, 1), vents=(vents, 1.6, .12, .3, 1), lining=(lining, 2.5, .07, .4, 1), ledge=(ledge, 1.9, .36, .4, 1),
             pegs=(pegs, 1.5, .16, .5, 1), cups=(cups, 1.7, .26, .6, 0), frame=(frame, 1.7, .14, .5, 1), radial=(radial, 2.7, .34, 1., 1), channels=(channels, 5., .1, 1., 1), pins=(pins, 1.3, .17, .6, 1), screenvent=(screenvent, 1.6, .12, .4, 1), backrest=(backrest, 1.7, .47, .6, 0), cradle=(cradle, 1.6, .47, .5, 1),
             oilpans=(oilpans, 1.6, .5, .8, 1), board=(board, 1.5, .13, .9, 1))


def solid(kind, st, w, **more):
    """The sign with the room it takes on the wall, so nothing is hung or stood through it. What holds things on its top is left open."""
    m = SIGNS[kind][0](st, w, **more)
    if kind not in ('ledge', 'backrest', 'oilpans', 'board', 'frame'): (x0, y0, z0), (x1, y1, z1) = m.bounds(); m.boxes.append([(x0+x1)/2, max(y1, .02)/2, (z0+z1)/2, x1-x0, max(y1, .02), z1-z0, 0.])
    return m
