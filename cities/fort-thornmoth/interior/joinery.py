"""The fort's own furniture: heavy Legion joinery, mended and slept in by the keepers. Boards have ends, joints have wedges or cord, cloth lies in folds.

Each piece stands on the middle of its foot with its front to -y. MADE are ours and go to the game; HELD are only our stand-ins for pieces of
kits/core/furnish/table.json, drawn at their measured size so that a picture shows the room as it will be."""
import json, math
from roomshell import *
import wares
from lite import cover as woven
from lite.mesh import Mesh
from mending import _q
from carpentry import _rng

GREEN, BONE, RUST, SLATE = np.array([.46, .62, .36]), np.array([1.22, 1.14, .98]), np.array([.80, .50, .38]), np.array([.55, .62, .66])


def bar(m, a, b, w, h, col=.9, row='beam0', ar=.012, up=(0, 0, 1), seed=0): craft.member(m, V3(*a), V3(*b), w, h, SPAR, row, arris=ar, col=col, seed=seed, up=up)
def iron(m, a, b, w, h, col=.9, row=0): craft.member(m, V3(*a), V3(*b), w, h, IRON, row if isinstance(row, str) else ('strap', 'bar')[row], col=col)
def nail(m, p, n, r=.012): p = V3(*p); n = V3(*n); craft.pin(m, p-n*.02, p+n*.008, r, IRON, 'worn', 5, (False, True))
def planks(m, x0, x1, y0, y1, z, n, t=.045, along='x', col=.92, seed=0, over=.012):
    """A top of n boards, each with its own width, tone and length."""
    g = np.random.default_rng(seed); W0, W1 = (y0, y1) if along == 'x' else (x0, x1); c = np.cumsum(np.r_[0, g.uniform(.8, 1.2, n)]); c = W0+(W1-W0)*c/c[-1]
    for i in range(n):
        a, b = (c[i]+.003, c[i+1]-.003); k = (a+b)/2; e = g.uniform(-over, over, 2); p, q = ((x0+e[0], k, z-t/2), (x1+e[1], k, z-t/2)) if along == 'x' else ((k, y0+e[0], z-t/2), (k, y1+e[1], z-t/2)); craft.member(m, V3(*p), V3(*q), b-a, t+g.uniform(-.003, .003), SPAR, BOARDS[int(g.integers(4))], arris=.008, col=col*g.uniform(.80, 1.10), seed=i)


def tinted(shape, k, col): return np.broadcast_to(np.asarray(k, float), shape)[..., None]*np.asarray(col, float)


def cloth(m, X, Y, Z, col, row='sack', u=1.):
    """A sheet of cloth over a grid of points, seen from above; its hem is dark."""
    G = np.stack([X, Y, Z], -1); w = np.r_[0, np.cumsum(np.linalg.norm(np.diff(G[0], axis=0), axis=1))]; l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(G[:, 0], axis=0), axis=1))]; U = wares.band(row, l[:, None]*u, .08+.84*(w/w[-1])[None]); c = np.ones(G.shape[:2]); c[[0, -1]] *= .8; c[:, [0, -1]] *= .85; m.grid('wares', G, U, c[..., None]*col, True, False)


def bedding(m, w, L, z, col=GREEN, seed=0, turned=.35, pillow=True):
    """A straw tick, a pillow at +y, a blanket that hangs unevenly, its head turned down."""
    g = np.random.default_rng(seed); x = np.linspace(-w/2, w/2, 7); y = np.linspace(-L/2, L/2, 9); X, Y = np.meshgrid(x, y); e = np.minimum(np.minimum(X+w/2, w/2-X), np.minimum(Y+L/2, L/2-Y)); Z = z+.02+.10*np.clip(e/.07, 0, 1)**.5+.010*np.sin(7*X+seed)*np.sin(5*Y); cloth(m, X, Y, Z, BONE*.86)
    x = np.r_[-w/2-.068, -w/2-.052, np.linspace(-w/2, w/2, 9), w/2+.052, w/2+.068]; y = np.linspace(-L/2-.03, L/2-.52-turned*.2, 10); X, Y = np.meshgrid(x, y); side = np.interp(np.abs(X), [w/2, w/2+.052, w/2+.068], [0, .16, 1.]); foot = np.clip((-L/2+.03-Y)/.06, 0, 1); drop = .17+.05*np.sin(3*Y+seed)+g.uniform(0, .03); Z = z+.142+.014*np.sin(9*X+3*Y+seed)*np.sin(4*Y+1)+.010*np.sin(23*Y+9*X)-side*drop-foot*.14; cloth(m, X, Y, Z, col)
    X2, Y2 = np.meshgrid(x*.99, [y[-1]-.17, y[-1]-.08, y[-1]+.015]); side = np.interp(np.abs(X2), [w/2*.99, (w/2+.052)*.99, (w/2+.068)*.99], [0, .20, 1.]); cloth(m, X2, Y2, z+np.array([[.160], [.182], [.150]])-side*.10, col*.72+BONE*.25)
    if pillow: x = np.linspace(-w*.36, w*.36, 7); y = np.linspace(L/2-.40, L/2-.05, 5); X, Y = np.meshgrid(x, y); q = np.clip(1-(X/(w*.37))**4, 0, 1)*np.clip(1-((Y-L/2+.225)/.19)**4, 0, 1); cloth(m, X, Y, z+.10+.11*q**.6-.03*np.exp(-((X/.13)**2+((Y-L/2+.23)/.09)**2)), BONE)


def cordpost(m, x, y, z, h, q=.0095, k=4):
    """Cord wound tight round a squared post, turn on turn, its end tucked down."""
    e = h+q*.75; c = h*.62; ring = [(e, -c), (e, c), (c, e), (-c, e), (-e, c), (-e, -c), (-c, -e), (c, -e)]; n = 8*k
    craft.rope(m, [V3(x+ring[i % 8][0], y+ring[i % 8][1], z+(i/8-k/2)*q*2) for i in range(n+1)]+[V3(x+e+.006, y, z-.02), V3(x+e+.004, y+.01, z-.075)], q, ROPE, sides=5, tail=True)


def bunk(col=GREEN, seed=0, w=.92, L=2.10, head=.98):
    """A Legion bunk cut down to one tier: squared posts, wedged rails, slats, and reed laced where the headboard went."""
    m = Mesh(); x, y = w/2-.045, L/2-.045
    for sx in (-1, 1):
        bar(m, (sx*x, y, 0), (sx*x, y, head+.03*sx), .085, .085, .86, seed=sx+3); bar(m, (sx*x, -y, 0), (sx*x, -y, .56), .085, .085, .84, seed=sx+5); bar(m, (sx*x, -y+.03, .33), (sx*x, y-.03, .33), .055, .15, .95, 'beam1')
        for s in (-1, 1): bar(m, (sx*(x+.02), s*(y-.10), .33), (sx*(x+.075), s*(y-.10), .33), .035, .055, 1.1)          # the wedge that holds the rail
    for s, h, t in ((1, .33, .15), (-1, .33, .15), (1, head-.12, .09)): bar(m, (-x, s*y, h), (x, s*y, h), .05, t, .9)
    for i in range(7): bar(m, (-x, -y+.2+i*(2*y-.4)/6, .40), (x, -y+.2+i*(2*y-.4)/6, .40), .09, .022, .75, 'board1', 0)
    q0, q1 = REED.v('mat', .97), REED.v('mat', .03); twoface(m, [V3(-x+.03, y-.01, .46), V3(x-.03, y-.01, .46), V3(x-.03, y-.01, head-.14), V3(-x+.03, y-.01, head-.14)], [(seed*.3, q0), (seed*.3+w/2, q0), (seed*.3+w/2, q1), (seed*.3, q1)], .95)
    for sx in (-1, 1): cordpost(m, sx*x, y, head-.12, .0425); bind(m, V3(sx*x*.4, y, head-.12), (1, 0, 0), .10, 3, .010)
    bedding(m, w-.10, L-.14, .40, col, seed); m.solid((0, 0, .28), (w, L, .56)); m.solid((0, y, .5), (w, .1, 1.)); return m


def table_(L=2.4, w=.86, h=.80, seed=0, n=5):
    """A trestle: thick boards on battens, splayed legs through the top's cleats, a stretcher wedged at both ends."""
    m = Mesh(); planks(m, -L/2, L/2, -w/2, w/2, h, n, .055, 'x', 1.0, seed, .02); X = L/2-.34
    for s in (-1, 1):
        bar(m, (s*X, -w/2+.05, h-.095), (s*X, w/2-.05, h-.095), .11, .08, .8)
        for t in (-1, 1): bar(m, (s*(X+.05), t*(w/2-.06), 0), (s*X, t*(w/2-.20), h-.12), .085, .075, .86, up=(1, 0, 0), seed=s+t)
        bar(m, (s*(X+.025), -w/2+.12, .24), (s*(X+.025), w/2-.12, .24), .06, .09, .8); bar(m, (s*(X+.09), 0, .16), (s*(X+.09), 0, .36), .035, .03, 1.1)
        for y in (-w/2+.12, 0, w/2-.12): nail(m, (s*X, y, h), (0, 0, 1), .011)
    bar(m, (-X-.12, 0, .26), (X+.12, 0, .26), .05, .12, .85); m.solid((0, 0, h-.03), (L, w, .06)); [m.solid((s*X, 0, h/2), (.2, w-.1, h)) for s in (-1, 1)]; return m


def bench_(L=1.9, seed=0):
    m = Mesh(); planks(m, -L/2, L/2, -.15, .15, .45, 2, .05, 'x', .98, seed)
    for s in (-1, 1): bar(m, (s*(L/2-.22), 0, 0), (s*(L/2-.26), 0, .405), .26, .055, .85, 'board0', up=(0, 1, 0)); bar(m, (s*(L/2-.23), 0, .22), (s*(L/2-.13), 0, .22), .05, .035, 1.05)
    bar(m, (-L/2+.12, 0, .22), (L/2-.12, 0, .22), .035, .10, .8); m.solid((0, 0, .225), (L, .30, .45)); return m


def stool_(seed=0):
    m = Mesh(); A = np.arange(9)*math.tau/9; r = .19
    planks(m, -r, r, -r, r, .455, 3, .045, 'x', 1., seed, .004)
    for a in (.8, 2.36, 3.93, 5.5): bar(m, (.20*math.cos(a), .20*math.sin(a), 0), (.13*math.cos(a), .13*math.sin(a), .42), .046, .046, .86)
    for a, b in ((.8, 2.36), (3.93, 5.5)): bar(m, (.17*math.cos(a), .17*math.sin(a), .17), (.17*math.cos(b), .17*math.sin(b), .17), .03, .03, .8)
    bind(m, V3(.17*math.cos(.8), .17*math.sin(.8), .17), (0, 0, 1), .06, 3, .009); m.solid((0, 0, .23), (.4, .4, .46)); return m


def counter_(L=2.7, w=.74, h=.96):
    """The issue counter: a slab of a top worn pale at its front edge, framed boards under it, an iron rail for shins, shelves on the keeper's side."""
    m = Mesh(); planks(m, -L/2, L/2, -w/2, w/2, h, 3, .075, 'x', 1.12, 4, .006); y = -w/2+.09
    for x in np.linspace(-L/2+.10, L/2-.10, 4): bar(m, (x, y, 0), (x, y, h-.07), .12, .10, .82, seed=int(x*9)); bar(m, (x, w/2-.08, 0), (x, w/2-.08, h-.07), .09, .09, .75)
    for z, t in ((.12, .16), (h-.16, .13)): bar(m, (-L/2+.06, y-.012, z), (L/2-.06, y-.012, z), .06, t, .9, 'beam1')
    n = 15
    for i in range(n): x = -L/2+.14+(L-.28)*(i+.5)/n; bar(m, (x, y+.02, .19), (x, y+.02, h-.22), (L-.28)/n-.006, .028, .72+.22*((i*7) % 5)/5, BOARDS[i % 4], .005, up=(0, 1, 0), seed=i)
    for s in (-1, 1): [bar(m, (s*(L/2-.08), y+.09+k*.13, .06), (s*(L/2-.08), y+.09+k*.13, h-.08), .122, .03, .8, BOARDS[k], .005, up=(1, 0, 0)) for k in range(4)]
    iron(m, (-L/2+.04, y-.052, .44), (L/2-.04, y-.052, .44), .05, .014)
    for x in np.linspace(-L/2+.10, L/2-.10, 4): nail(m, (x, y-.06, .44), (0, -1, 0), .016); iron(m, (x, y-.05, h-.12), (x, y-.05, h-.24), .05, .012, .8)
    planks(m, -L/2+.12, L/2-.12, -w/2+.16, w/2-.10, .42, 3, .03, 'x', .7, 2); planks(m, -L/2+.12, L/2-.12, -w/2+.16, w/2-.10, .10, 3, .03, 'x', .6, 3)
    for s in (-1, 1): iron(m, (s*(L/2-.03), -w/2+.02, h+.004), (s*(L/2-.03), w/2-.02, h+.004), .05, .008)
    m.solid((0, 0, h/2), (L, w, h)); return m


def chest_(L=1.0, w=.52, h=.56, seed=0, lock=1, open_=False):
    """Boards let into corner posts, a lid of three staves, iron straps carried over it, rope handles."""
    m = Mesh(); b = h*.70
    for sx in (-1, 1):
        for sy in (-1, 1): bar(m, (sx*(L/2-.035), sy*(w/2-.035), 0), (sx*(L/2-.035), sy*(w/2-.035), b), .07, .07, .78, seed=sx+sy)
    for i in range(3):
        z = .075+(b-.06)*(i+.5)/3; t = (b-.06)/3-.005
        for sy in (-1, 1): bar(m, (-L/2+.05, sy*(w/2-.025), z), (L/2-.05, sy*(w/2-.025), z), .03, t, .86+.1*(i % 2), BOARDS[(i+seed) % 4], .006)
        for sx in (-1, 1): bar(m, (sx*(L/2-.025), -w/2+.05, z), (sx*(L/2-.025), w/2-.05, z), .03, t, .8, BOARDS[(i+1) % 4], .006)
    A = np.linspace(math.pi, 0, 6); c = [(w/2*math.cos(a)*1.02, b+.012+(h-b)*math.sin(a)**.8) for a in A]
    for (y0, z0), (y1, z1) in zip(c, c[1:]): k = math.hypot(y1-y0, z1-z0); n = V3(0, z0-z1, y1-y0); n = n if n[2] > 0 else -n; craft.member(m, V3(-L/2-.008, (y0+y1)/2, (z0+z1)/2), V3(L/2+.008, (y0+y1)/2, (z0+z1)/2), k+.004, .032, SPAR, BOARDS[int(z0*31) % 4], arris=.006, col=.95, up=n)
    for sx in (-1, 1): P = [V3(sx*(L/2-.004), y, z) for y, z in c]+[]; m.poly('spar', P if sx < 0 else P[::-1], [(p[1]/2, SPAR.v('board0', .1+p[2]*.6)) for p in (P if sx < 0 else P[::-1])], .7)
    for x in (-L*.30, L*.30):
        q = [(-w/2-.012, .03), (-w/2-.012, b)]+[(y*1.05, z+.018) for y, z in c]+[(w/2+.012, b)]
        for (y0, z0), (y1, z1) in zip(q, q[1:]): n = V3(0, z0-z1, y1-y0); n = n if n@V3(0, (y0+y1)/2, (z0+z1)/2-b*.5) > 0 else -n; craft.member(m, V3(x, y0, z0), V3(x, y1, z1), .055, .010, IRON, 'strap', col=.95, up=n)
        for z in (.09, b-.06): nail(m, (x, -w/2-.012, z), (0, -1, 0), .012)
    if lock: iron(m, (0, -w/2-.018, b+.05), (0, -w/2-.018, b-.13), .11, .014, 1.05); iron(m, (0, -w/2-.034, b-.03), (0, -w/2-.034, b-.12), .07, .035, .7, 1)
    for sx in (-1, 1): craft.rope(m, [V3(sx*(L/2-.01), -.11, b-.08), V3(sx*(L/2+.03), -.06, b-.15), V3(sx*(L/2+.03), .06, b-.15), V3(sx*(L/2-.01), .11, b-.08)], .014, ROPE, sides=5, tail=False)
    m.solid((0, 0, h/2), (L, w, h)); return m


def desk_(L=1.45, w=.72, h=.80):
    """An officer's writing table: a sloped lip, two drawers with bone pulls, a rack of pigeonholes at its back."""
    m = Mesh(); planks(m, -L/2, L/2, -w/2, w/2, h, 4, .045, 'x', 1.05, 9)
    for sx in (-1, 1):
        for sy in (-1, 1): bar(m, (sx*(L/2-.07), sy*(w/2-.07), 0), (sx*(L/2-.07), sy*(w/2-.07), h-.04), .075, .075, .85, seed=sx*2+sy)
        bar(m, (sx*(L/2-.07), -w/2+.07, h-.13), (sx*(L/2-.07), w/2-.07, h-.13), .03, .16, .85, 'board1', .006); bar(m, (sx*(L/2-.07), -w/2+.07, .16), (sx*(L/2-.07), w/2-.07, .16), .045, .06, .8)
    bar(m, (-L/2+.07, w/2-.07, h-.13), (L/2-.07, w/2-.07, h-.13), .03, .16, .8, 'board2', .006); bar(m, (-L/2+.07, 0, .16), (L/2-.07, 0, .16), .06, .05, .8)
    for s in (-1, 1): bar(m, (s*.03, -w/2+.055, h-.125), (s*(L/2-.12), -w/2+.055, h-.125), .03, .135, 1.0, BOARDS[s+1], .008); trunk(m, V3(s*L*.24-.045, -w/2+.022, h-.125), V3(s*L*.24+.045, -w/2+.022, h-.125), .013, .013, 2.2, 5); 
    y0, y1, z0, z1 = w/2-.23, w/2-.02, h, h+.34
    for z in (z0+.012, (z0+z1)/2, z1): bar(m, (-L/2+.04, (y0+y1)/2, z), (L/2-.04, (y0+y1)/2, z), y1-y0, .022, .92, 'board3', .005)
    for x in np.linspace(-L/2+.05, L/2-.05, 6): bar(m, (x, (y0+y1)/2, z0), (x, (y0+y1)/2, z1), .020, y1-y0, .85, 'board0', .004, up=(0, 1, 0))
    m.quad('spar', V3(-L/2+.04, y1-.005, z0), V3(L/2-.04, y1-.005, z0), V3(L/2-.04, y1-.005, z1), V3(-L/2+.04, y1-.005, z1), [(0, .05), (.7, .05), (.7, .22), (0, .22)], .35); m.quad('spar', V3(L/2-.04, y1, z0), V3(-L/2+.04, y1, z0), V3(-L/2+.04, y1, z1), V3(L/2-.04, y1, z1), [(0, .05), (.7, .05), (.7, .22), (0, .22)], .6)
    m.solid((0, 0, h/2), (L, w, h)); m.solid((0, w/2-.12, h+.17), (L-.06, .22, .34)); return m


def shelves_(L=1.5, w=.42, h=1.86, n=4, seed=0):
    """Open store shelves: hewn uprights, boards on pegged cleats, a back of split boards with gaps, one upright splinted with cord."""
    m = Mesh(); Z_ = np.linspace(.16, h-.10, n)
    for sx in (-1, 1):
        for sy in (-1, 1): bar(m, (sx*(L/2-.04), sy*(w/2-.04), 0), (sx*(L/2-.04), sy*(w/2-.04), h+.02*sx*sy), .075, .07, .84, seed=sx+3*sy)
        for z in Z_: bar(m, (sx*(L/2-.04), -w/2+.02, z-.05), (sx*(L/2-.04), w/2-.02, z-.05), .05, .055, .8)
    for i, z in enumerate(Z_): planks(m, -L/2, L/2, -w/2+.01, w/2-.01, z, 2, .035, 'x', .98, seed+i, .008); bar(m, (-L/2+.02, -w/2+.015, z+.02), (L/2-.02, -w/2+.015, z+.02), .018, .05, 1.0, 'board2', .004)
    k = 8
    for i in range(k): x = -L/2+.06+(L-.12)*(i+.5)/k; bar(m, (x, w/2-.01, .10), (x, w/2-.01, h-.05-.03*(i % 3)), (L-.12)/k-.012, .018, .55+.2*((i*3) % 4)/4, BOARDS[i % 4], .003, up=(0, 1, 0))
    bar(m, (-L/2+.03, -w/2-.004, .72), (-L/2+.03, -w/2-.004, 1.24), .05, .03, 1.1); [bind(m, V3(-L/2+.04, -w/2+.03, z), (0, 0, 1), .10, 5, .011) for z in (.82, 1.14)]
    m.solid((0, 0, h/2), (L, w, h)); return m


def wallshelf_(L=1.3, w=.26):
    m = Mesh(); planks(m, -L/2, L/2, -w/2, w/2, .30, 2, .035, 'x', 1., 5)
    for s in (-1, 1): x = s*(L/2-.18); bar(m, (x, w/2-.02, 0), (x, w/2-.02, .27), .05, .04, .85); bar(m, (x, -w/2+.03, .262), (x, w/2-.02, .262), .05, .04, .85); bar(m, (x, w/2-.03, .05), (x, -w/2+.06, .25), .04, .035, .9)
    m.solid((0, 0, .16), (L, w, .3)); return m


def pegs_(L=1.15, things=('cloak', 'rope', 'belt', 'hood'), seed=0, col=GREEN):
    """A Legion hook rail whose hooks have gone one by one and been made good with bone. Its foot is the foot of the longest thing on it."""
    m = Mesh(); z = 1.12; n = 5; g = np.random.default_rng(seed); bar(m, (-L/2, .035, z), (L/2, .035, z), .035, .12, .95, 'beam1', .008); X = np.linspace(-L/2+.12, L/2-.12, n)
    for i, x in enumerate(X):
        if i % 2: iron(m, (x, .01, z+.01), (x, -.075, z-.005), .022, .014); iron(m, (x, -.075, z-.01), (x, -.08, z+.045), .020, .012)
        else: trunk(m, V3(x, .04, z-.01), V3(x+g.uniform(-.01, .01), -.105, z+.035), .013, .007, 2.6, 6)          # a bone pin
    for i, k in enumerate(things):
        x = X[i % n]
        if k in ('cloak', 'hood'):
            h = 1.02 if k == 'cloak' else .55; w = .36 if k == 'cloak' else .22; S = np.linspace(-1, 1, 17); T = np.r_[0, .05, .10, np.linspace(.2, 1, 6)]; s, t = np.meshgrid(S, T); w2 = w*(.30+.70*t**.6-.16*np.exp(-((t-.10)/.05)**2))/2; fold = .035*np.cos(s*11+seed+i+.8*t)*np.clip(t*1.6, .25, 1); X_ = x+s*w2+.02*t; Y_ = -.045-.05*(1-s*s)*t**.5-fold; Z_ = z+.02-h*t-.02*np.cos(3*s)*t; c = (col if k == 'cloak' else RUST)*(1+0*s)[..., None]*(1-.35*np.clip(fold/.035, -1, 1))[..., None]*.8; G = np.stack([X_, Y_, Z_], -1); m.grid('wares', G, wares.band('sack', s*w/2+i, .08+.84*(1-t)), c, True, True)
        elif k == 'rope':
            for r in (.12, .135, .15): A = np.linspace(.35, math.tau+.2, 14); craft.rope(m, [V3(x+r*.62*math.sin(a), -.035-.012*math.sin(3*a+r*50), z-.02-r*1.25+r*1.25*math.cos(a)) for a in A], .012, ROPE, sides=4, tail=False)
        elif k == 'belt': P = [V3(x, -.05, z+.02), V3(x-.035, -.045, z-.25), V3(x-.02, -.04, z-.52)]; [forged(m, a, b, .045, .008, np.array([.42, .24, .14])) for a, b in zip(P, P[1:])]; P = [V3(x, -.055, z+.02), V3(x+.04, -.045, z-.20), V3(x+.03, -.04, z-.44)]; [forged(m, a, b, .045, .008, np.array([.38, .21, .12])) for a, b in zip(P, P[1:])]; iron(m, (x-.02, -.048, z-.50), (x-.02, -.048, z-.56), .06, .01, 1.4)
    m.solid((0, 0, .6), (L, .16, 1.2)); return m


STEEL = np.array([1.25, 1.50, 1.95])          # a kept blade beside the old iron of straps and hinges


def blade(m, p, L=.62, col=1.5, tilt=0.):
    """A Legion short sword, point down, from its guard p."""
    col = STEEL*col
    x, y, z = p; t = math.tan(tilt); d = V3(t, 0, -1); d /= np.linalg.norm(d); s = V3(d[2], 0, -d[0]); f = V3(0, -1, 0); W = [(0, .030), (.30, .026), (.55, .030), (.80, .025), (1., .002)]          # waisted, a ridge down the middle
    for sg in (-1, 1):
        for fc in (-1, 1):
            for (h0, w0), (h1, w1), (k1, k0, br) in ((p_, q_, k_) for p_, q_ in zip(W, W[1:]) for k_ in ((1, .62, 2.), (.62, 0, .62))): a, b, c, e = (V3(x, y, z)+d*L*h+s*sg*w*k+f*fc*.006*(1-k) for h, w, k in ((h0, w0, k1), (h1, w1, k1), (h1, w1, k0), (h0, w0, k0))); q = [a, b, c, e]; q = q if np.cross(q[1]-q[0], q[2]-q[1])@f*fc > 0 else q[::-1]; m.quad('metal', *q, [(.05, .30), (.05, .36), (.09, .36), (.09, .30)], np.clip(col*br*(1.7 if sg*fc > 0 else 1.25), 0, 3))
    iron(m, V3(x, y, z)-s*.062, V3(x, y, z)+s*.062, .024, .022, STEEL*.62, 1); g0 = V3(x, y, z)-d*.012; tube(m, [g0-d*k for k in (0, .03, .055, .08, .105)], [.013, .016, .0125, .016, .013], 'spar', 'edge', 6, np.array([.95, .52, .30])); tube(m, [g0-d*k for k in (.103, .112, .128, .140)], [.010, .022, .021, .004], 'spar', 'edge', 7, np.array([.95, .88, .72]))          # a waisted grip and a knob of bone


def swordrack_(L=1.75, n=9, gaps=(3,), h=1.92, seed=0):
    """Issue swords in notched rails, two rows, a locked bar through the guards; the empty notches are what has been sold."""
    m = Mesh(); g = np.random.default_rng(seed)
    for sx in (-1, 0, 1): bar(m, (sx*(L/2-.05), .08, 0), (sx*(L/2-.05), .08, h), .09, .08, .85, seed=sx+2)
    for sx in (-1, 1): bar(m, (sx*(L/2-.05), -.12, .03), (sx*(L/2-.05), .14, .03), .10, .06, .8)
    k = 14
    for i in range(k): x = -L/2+.06+(L-.12)*(i+.5)/k; bar(m, (x, .115, .12), (x, .115, h-.08), (L-.12)/k-.008, .02, .40+.16*((i*5) % 4)/4, BOARDS[i % 4], .003, up=(0, 1, 0))
    for r, z in enumerate((h-.24, h-1.06)):
        bar(m, (-L/2, .01, z-.03), (L/2, .01, z-.03), .10, .05, 1., 'beam1'); bar(m, (-L/2, .03, z-.56), (L/2, .03, z-.56), .06, .045, .9)
        for i in range(n):
            if (i+4*r) % n in gaps or (r and i % 5 == 4): continue
            blade(m, (-L/2+.13+(L-.26)*i/(n-1), -.045, z+.005+g.uniform(-.006, .012)), g.uniform(.58, .66), g.uniform(.75, 1.15), g.uniform(-.045, .045))
        iron(m, (-L/2-.02, -.098, z+.05), (L/2+.02, -.098, z+.05), .028, .012, 1.0, 1); [iron(m, (s*(L/2-.05), .04, z+.05), (s*(L/2-.05), -.105, z+.05), .03, .012, .9) for s in (-1, 1)]; iron(m, (L/2-.05, -.115, z+.06), (L/2-.05, -.115, z-.02), .07, .035, .7, 1)
    m.solid((0, 0, h/2), (L, .30, h)); return m


def spearrack_(L=1.3, n=9, h=2.2, seed=0):
    """Spears and boar-spears on their butts, leaning in two notched rails, a chain across them."""
    m = Mesh(); g = np.random.default_rng(seed+3)
    for sx in (-1, 1): bar(m, (sx*(L/2-.04), .10, 0), (sx*(L/2-.04), .10, 1.66), .08, .08, .85); bar(m, (sx*(L/2-.04), -.17, .04), (sx*(L/2-.04), .14, .04), .08, .07, .8)
    bar(m, (-L/2, .06, 1.52), (L/2, .06, 1.52), .09, .06, .95, 'beam1'); bar(m, (-L/2, -.10, .10), (L/2, -.10, .10), .10, .06, .85, 'beam1'); bar(m, (-L/2, .115, .85), (L/2, .115, .85), .025, .14, .8, 'board1')
    for i in range(n):
        x = -L/2+.12+(L-.24)*i/(n-1); H = h*g.uniform(.90, 1.02); d = g.uniform(-.03, .03); a, b = V3(x, -.10, .12), V3(x+d, .02+.02*(i % 2), H-.28); trunk(m, a, b, .017, .015, 1.05, 6); f = (b-a)/np.linalg.norm(b-a); craft.member(m, b-f*.03, b+f*.08, .034, .030, IRON, 'bar', col=1.1); L_ = .24+.07*(i % 3 == 0); craft.member(m, b+f*.07, b+f*(.07+L_*.4), .03, .012, IRON, 'strap', col=STEEL*1.4, taper=2.0, up=(0, 1, 0)); craft.member(m, b+f*(.07+L_*.4), b+f*(.07+L_), .062, .012, IRON, 'strap', col=1.5, taper=.12, up=(0, 1, 0))
        if i % 4 == 1: bind(m, b-f*.05, f, .045, 6, .009)
    craft.rope(m, craft.sag(V3(-L/2+.04, -.055, 1.36), V3(L/2-.04, -.055, 1.36), .05, 7), .011, ROPE, sides=5, tail=False)
    for sx in (-1, 1): X = sx*(L/2-.04); bind(m, V3(X, .10, 1.36), (0, 0, 1), .085, 3, .011); craft.rope(m, [V3(X, -.055, 1.36), V3(X, .0, 1.362), V3(X, .055, 1.36)], .011, ROPE, sides=5, tail=False)          # tied round either post
    m.solid((0, 0, .85), (L, .36, 1.7)); return m


OUTLINE = np.array([(0, 1.), (.42, .97), (.80, .86), (.97, .62), (1., .30), (.96, -.05), (.84, -.38), (.62, -.68), (.32, -.90), (0, -1.), (-.32, -.90), (-.62, -.68), (-.84, -.38), (-.96, -.05), (-1., .30), (-.97, .62), (-.80, .86), (-.42, .97)])          # a marsh leaf, as tall as a chest


def shield(m, c, r=.36, col=GREEN, yaw=0., boss=True, tall=1.32, dent=0):
    """A leaf-shaped marsh shield, broad at the shoulder and pointed at the foot: hide over split cane bent round a rib of bone, a rim of iron strap."""
    c = V3(*c); w, h = r*.80, r*1.26; out = OUTLINE[::-1]*[w, h]; loop = np.r_[out, out[:1]]; n = len(loop); dome = lambda x, y: -.085*(1-(x/w)**2)-.02*(1-(y/h)**2)
    R = [1., .90, .5, .12]; G = np.array([[[x*k, dome(x*k, y*k), y*k] for x, y in loop] for k in R])+c; uv = np.array([[(.5+x*k*.9, .5+y*k*.9) for x, y in loop] for k in R]); tint = np.array([.55, .85, 1., 1.05])[:, None, None]*np.asarray(col)
    m.grid('wares', G, wares.band('sack', uv[..., 0], np.clip(uv[..., 1], .04, .96)), np.broadcast_to(tint, (4, n, 3)), True, False); m.poly('wares', G[-1][:-1], wares.band('sack', uv[-1][:-1, 0], uv[-1][:-1, 1]), np.asarray(col)*1.0)
    P = G[0]
    for a, b in zip(P, P[1:]): craft.member(m, a, b, .026, .030, IRON, 'bar', col=1.0, arris=0, ends=(False, False))
    if boss:
        S = [c+V3(0, dome(0, y*h)-.012, y*h) for y in (-.90, -.45, 0, .45, .88)]; tube(m, S, [.010, .020, .026, .020, .012], 'reed', 'rope', 6, 1.35)          # the bone rib
        for y in (-.42, .46): x_ = w*.93; [craft.member(m, c+V3(p*x_, dome(p*x_, y*h)-.008, y*h), c+V3(q*x_, dome(q*x_, y*h)-.008, y*h), .030, .008, IRON, 'strap', col=.8, up=(0, 1, 0)) for p, q in ((-1, -.5), (-.5, 0), (0, .5), (.5, 1))]


def shields_(L=1.7, n=3, cols=(GREEN, BONE*.8, RUST), h=1.0, chain=True):
    """Shields on bone pins along a board, a chain through their grips. Its foot is the shields' foot."""
    m = Mesh(); bar(m, (-L/2, .05, h*.82), (L/2, .05, h*.82), .035, .11, .85, 'beam1')
    for i in range(n): x = -L/2+L*(i+.5)/n; trunk(m, V3(x, .06, h*.82), V3(x, -.02, h*.86), .014, .010, 2.4, 6); shield(m, (x, -.02, .46), min(.36, L/n*.46), cols[i % len(cols)])
    m.solid((0, 0, h/2), (L, .14, h)); return m


def workbench_(L=1.7, w=.70, h=.86):
    m = table_(L, w, h, 3, 4); bar(m, (-L/2+.05, w/2-.02, h+.10), (L/2-.05, w/2-.02, h+.10), .025, .20, .8, 'board1'); bar(m, (-L/2+.12, -w/2-.03, h-.10), (-L/2+.42, -w/2-.03, h-.10), .07, .15, 1.0, 'beam1'); trunk(m, V3(-L/2+.27, -w/2-.02, h-.10), V3(-L/2+.27, -w/2-.20, h-.10), .022, .020, .9, 6); trunk(m, V3(-L/2+.17, -w/2-.17, h-.13), V3(-L/2+.37, -w/2-.17, h-.07), .011, .011, 1., 5); planks(m, -L/2+.3, L/2-.3, -w/2+.16, w/2-.16, .34, 3, .03, 'x', .75, 6)
    X, Y = np.meshgrid(np.linspace(.18, .62, 5), [-w/2+.30, -w/2+.12, -w/2-.012, -w/2-.03, -w/2-.03]); Z = np.array([.008, .010, .006, -.10, -.22])[:, None]+h+.03*np.sin(np.linspace(0, 5, 5))[None]*np.array([0, 0, 0, .4, 1.])[:, None]; cloth(m, X, Y[::1], Z, np.array([.62, .40, .26])) if False else None; return m


def locker_(L=.62, w=.46, h=.50, seed=0): return chest_(L, w, h, seed, 0)
def screen_(L=1.7, h=1.75, seed=0):
    """A standing reed screen in two leaves, bound to poles."""
    m = Mesh(); from carpentry import canes; a, b, c = V3(-L/2, .10, 0), V3(0, -.10, 0), V3(L/2, .10, 0)
    for i, (p, q) in enumerate(((a, b), (b, c))):
        d = (q-p)*.03; canes(m, (p+d)[:2], (q-d)[:2], .10, h-.16, h-.12, 1.0, seed+i, True, .05); [trunk(m, r, r+V3(0, 0, h+.04*k), .030, .026, .95, 6) for k, r in enumerate((p+d, q-d))]; [trunk(m, p+d*.2+V3(0, 0, z), q-d*.2+V3(0, 0, z), .020, .018, .95, 5) for z in (.14, h-.10)]; [bind(m, r+V3(0, 0, z), (0, 0, 1), .07, 4, .010) for r in (p+d, q-d) for z in (.14, h-.10)]
    m.solid((0, 0, h/2), (L, .26, h)); return m


def hanging_(w=1.3, h=1.7, col=GREEN, seed=0, n=2):
    """Lengths of marsh cloth on a pole, green and bone, no two hems level. Its foot is the longest hem."""
    m = Mesh(); trunk(m, V3(-w/2-.1, 0, h), V3(w/2+.1, 0, h), .024, .021, .95, 6); g = np.random.default_rng(seed)
    for i in range(n):
        a, b = -w/2+w*i/n+.01, -w/2+w*(i+1)/n+.02; H = h*(1-.10*((i+seed) % 2)); S = np.linspace(0, 1, 13); T = np.r_[0, .04, .3, .6, .9, 1.]; s, t = np.meshgrid(S, T); f = .032*np.sin(s*19+i*2+seed)*(.35+.65*t); X = a+(b-a)*(s*(1-.05*t)+.02*t); Y = -.028-f; Z_ = h+.02-H*t+.018*np.sin(4*s+i)*t; c = (col if (i+seed) % 2 == 0 else BONE*.86)*(1-.30*np.clip(f/.032, -1, 1))[..., None]*(.82+.18*(1-t))[..., None]; G = np.stack([X, Y, Z_], -1); U = wares.band('sack', s*(b-a)+i*.4, .06+.88*(1-t)); m.grid('wares', G, U, c, True, True); G2 = G+[0, .012, 0]; m.grid('wares', G2, U, c*.6, True, False)
        for x in np.linspace(a+.05, b-.05, 4): bind(m, V3(x, 0, h), (1, 0, 0), .055, 3, .008)
    m.solid((0, 0, h/2), (w, .1, h)); return m


def post_():
    """A straw man on a post: a sack of reed lashed round a pole, a crossbar, an old shield tied on, cut to pieces."""
    m = Mesh(); trunk(m, V3(0, 0, 0), V3(0, 0, 1.95), .055, .05, .9, 7); [bar(m, (s*.42, 0, .04), (0, 0, .42), .07, .06, .8) for s in (-1, 1)]; [bar(m, (0, s*.30, .04), (0, 0, .40), .06, .05, .8) for s in (-1, 1)]; bar(m, (-.38, 0, 1.40), (.38, 0, 1.40), .06, .06, .9)
    def lash(o, ax, r, k=3, q=.011):          # real turns of cord round the straw
        ax = V3(*ax); x = V3(1, 0, 0) if abs(ax[0]) < .9 else V3(0, 0, 1); y = np.cross(ax, x); T = np.linspace(0, math.tau*k, 12*k+1); craft.rope(m, [V3(*o)+ax*(i/len(T)-.5)*k*q*2.1+x*r*math.cos(t)+y*r*math.sin(t) for i, t in enumerate(T)], q, ROPE, sides=4, tail=False)
    H = [(.66, .05), (.70, .15), (.76, .195), (.84, .165), (.94, .215), (1.04, .228), (1.12, .195), (1.22, .232), (1.34, .225), (1.44, .165), (1.52, .10)]; tube(m, [V3(.012*math.sin(9*z), .010*math.cos(7*z), z) for z, _ in H], [r for _, r in H], row='thatch', n=15, col=1.0, vary=.07, gen=np.random.default_rng(4)); [lash((0, 0, z), (0, 0, 1), r) for z, r in ((.84, .172), (1.12, .202), (1.455, .155))]
    tube(m, [V3(0, 0, z) for z in (1.54, 1.58, 1.65, 1.74, 1.83, 1.90, 1.95)], [.075, .085, .125, .138, .125, .085, .02], row='thatch', n=13, col=.95, vary=.06, gen=np.random.default_rng(6)); lash((0, 0, 1.565), (0, 0, 1), .086); g = np.random.default_rng(12)
    for s in (-1, 1): tube(m, [V3(s*.12, 0, 1.40), V3(s*.22, 0, 1.40), V3(s*.31, 0, 1.40), V3(s*.35, 0, 1.40), V3(s*.45, 0, 1.38)], [.085, .080, .070, .060, .085], row='thatch', n=11, col=.95, vary=.08, gen=g); lash((s*.345, 0, 1.40), (1, 0, 0), .064, 2)
    for i in range(34): a = g.uniform(0, math.tau); z, r = ((.70, .16), (1.13, .20), (1.46, .15), (1.0, .215))[i % 4]; p = V3(r*math.cos(a), r*math.sin(a), z); tube(m, [p*V3(.9, .9, 1), p+V3(.04*math.cos(a), .04*math.sin(a), -.03), p+V3(.06*math.cos(a+.4), .06*math.sin(a+.4), -g.uniform(.07, .15))], [.006, .005, .002], row='thatch', n=3, col=1.1)          # what the blades have pulled out
    shield(m, (-.26, -.14, 1.18), .28, RUST*.7); m.solid((0, 0, 1.), (.7, .4, 2.)); return m


def grind_():
    """A treadle wheel in a frame, a trough under it."""
    m = Mesh(); r = .34; A = np.linspace(0, math.tau, 19)
    for x0, x1, w0 in ((-.055, .055, 1),):
        for a, b in zip(A, A[1:]):
            P = lambda x, t, q: V3(x, .12+q*math.cos(t), .66+q*math.sin(t)); n0, n1 = V3(0, math.cos(a), math.sin(a)), V3(0, math.cos(b), math.sin(b)); o = lambda t, e: (.8691+.11*math.sin(t), .7817+.02*e); _q(m, 'ashlar', [P(x0, a, r), P(x0, b, r), P(x1, b, r), P(x1, a, r)], [o(a, -1), o(b, -1), o(b, 1), o(a, 1)], np.array([.80, .84, .86]), [n0, n1, n1, n0])
            for x, s in ((x0, -1), (x1, 1)): _q(m, 'ashlar', [P(x, a, r), P(x, b, r), P(x, b, .03), P(x, a, .03)], [(.457+.066*math.cos(a), .4873+.052*math.sin(a)), (.457+.066*math.cos(b), .4873+.052*math.sin(b)), (.457, .4883), (.457, .4873)], np.array([1.0, 1.02, 1.02]), [V3(s, 0, 0)]*4)
    iron(m, (-.30, .12, .66), (.20, .12, .66), .035, .035, .9, 1); iron(m, (-.30, .12, .66), (-.30, .28, .60), .03, .02); trunk(m, V3(-.30, .28, .60), V3(-.42, .28, .60), .018, .018, 1., 6)
    for sx in (-1, 1):
        x = sx*.17
        for y in (-.34, .58): bar(m, (sx*.21, y, 0), (x, y*.55+.05, .60), .06, .06, .85, up=(1, 0, 0))
        bar(m, (x, -.62, .60), (x, .52, .60), .055, .08, .9, 'beam1')
    planks(m, -.18, .18, -.74, -.44, .66, 2, .04, 'x', 1.05); bar(m, (-.2, -.30, .22), (.2, -.30, .22), .05, .05, .8); bar(m, (-.10, .12, .26), (-.10, .12, .27), .1, .1, .1) if False else None
    for y0, z0, y1, z1 in ((-.12, .36, -.08, .27), (-.08, .27, .32, .27), (.32, .27, .36, .36)): bar(m, (0, y0, z0), (0, y1, z1), .20, .025, .7, 'board0', .004, up=(0, -(z1-z0), y1-y0))
    for s_ in (-1, 1): bar(m, (s_*.10, -.10, .31), (s_*.10, .34, .31), .02, .10, .75, 'board0', .003)          # the trough's sides, and the water in it
    m.quad('spar', (-.095, -.10, .325), (.095, -.10, .325), (.095, .34, .325), (-.095, .34, .325), [(.1, SPAR.v('edge', .4)), (.12, SPAR.v('edge', .4)), (.12, SPAR.v('edge', .5)), (.1, SPAR.v('edge', .5))], np.array([.10, .13, .14]))
    m.solid((0, 0, .5), (.55, 1.5, 1.)); return m


def standarmour_():
    """A cross of wood with a Legion coat on it: leather strips, shoulder plates, a helmet on the post."""
    m = Mesh(); bar(m, (0, 0, .05), (0, 0, 1.55), .06, .06, .85); [bar(m, (-.24*c, -.24*s, .04), (.24*c, .24*s, .04), .07, .06, .8) for c, s in ((.7, .7), (.7, -.7))]; bar(m, (-.24, 0, 1.36), (.24, 0, 1.36), .05, .05, .9)
    A = np.linspace(0, math.tau, 13); prof = [(.62, .22, .15), (.90, .19, .13), (.94, .175, .125), (1.15, .21, .15), (1.34, .20, .13), (1.42, .09, .08)]; G = np.array([[V3(w*math.cos(a)*(1+.02*(k == 0)*math.sin(7*a)), d*math.sin(a), z) for a in A] for k, (z, w, d) in enumerate(prof)]); m.grid('spar', G, np.stack(np.broadcast_arrays(np.array([p[0] for p in prof])[:, None]/2, SPAR.v('beam0', .1)+(A/math.tau)[None]*.12), -1), tinted((6, 13), np.array([.55, .8, .6, .95, 1., .7])[:, None], [.80, .56, .42]), True, False)
    for z, w, d in ((.98, .185, .135), (1.09, .205, .148), (1.20, .215, .150)): P = [V3(w*1.02*math.cos(a), d*1.04*math.sin(a), z) for a in A]; [craft.member(m, a, b, .012, .075, IRON, 'strap', col=1.05, arris=0, up=(0, 0, 1), ends=(False, False)) for a, b in zip(P, P[1:])]
    for s in (-1, 1): [craft.member(m, V3(s*(.17+.03*k), -.10, 1.41-.05*k), V3(s*(.17+.03*k), .10, 1.41-.05*k), .10, .012, IRON, 'strap', col=1.15, up=(s*.6, 0, 1)) for k in range(3)]
    helmet(m, V3(0, 0, 1.50)); m.solid((0, 0, .8), (.5, .4, 1.6)); return m


def helmet(m, c, col=np.array([1.05, 1.2, 1.45])):
    A = np.linspace(0, math.tau, 19); q = [(.0, .115), (.06, .121), (.11, .116), (.155, .099), (.188, .070), (.208, .036), (.215, .003)]; G = np.array([[c+V3(r*math.cos(a), r*1.12*math.sin(a), z) for a in A] for z, r in q]); m.grid('metal', G, np.stack(np.broadcast_arrays((.05+.03*np.sin(A))[None], np.linspace(.32, .36, 7)[:, None]), -1), col, True, False); [craft.member(m, c+V3(.112*math.cos(a), .125*math.sin(a), .005), c+V3(.112*math.cos(b), .125*math.sin(b), .005), .02, .03, IRON, 'bar', col=1.1, arris=0) for a, b in zip(A, A[1:])]
    for s in (-1, 1): craft.member(m, c+V3(s*.088, -.085, .02), c+V3(s*.070, -.100, -.115), .075, .008, IRON, 'strap', col=1.05, up=(s*.5, -.9, 0), taper=.7); [craft.pin(m, c+V3(s*.12*math.sin(a), -.133*math.cos(a), .012), c+V3(s*.127*math.sin(a), -.141*math.cos(a), .012), .007, IRON, 'worn', 5, (False, True)) for a in (.25, .8, 1.4)]
    craft.member(m, c+V3(0, -.115, .20), c+V3(0, .115, .20), .02, .035, IRON, 'bar', col=1.2); return m


def crate_(seed=0, lid=True):
    """A Legion crate: battens nailed over the lid and down the front, rope handles at the ends."""
    m = wares.crate(.78, .52, .46, None, seed)
    for x in (-.25, .25): bar(m, (x, -.285, .485), (x, .285, .485), .075, .022, .8, 'board1', .004); [bar(m, (x, s*.282, .03), (x, s*.282, .474), .075, .022, .75, 'board1', .004, up=(0, s, 0)) for s in (-1, 1)]; [nail(m, (x+dx, y, .496), (0, 0, 1), .008) for y in (-.22, 0, .22) for dx in (-.02, .02)]; [nail(m, (x+dx, -.293, z), (0, -1, 0), .008) for z in (.09, .24, .40) for dx in (-.02, .02)]
    for s in (-1, 1): craft.rope(m, [V3(s*.395, y, .33+z) for y, z in ((-.10, 0), (-.085, -.05), (0, -.075), (.085, -.05), (.10, 0))], .012, ROPE, sides=5, tail=False)
    return m


def coil_(r=.17, n=4, seed=0):
    """A coil of rope laid turn on turn, its end dropped over the side and lying on what it stands on."""
    m = Mesh(); q = .0155; g = np.random.default_rng(seed); P = []; k = 13; o = V3(0, 0, 0)
    for i in range(n*k*2+1): t = i/k; ring = min(int(t), 2*n-1); lay = ring//2; e = r-(2*q if ring % 2 else 0)-.004*lay; w = .004*math.sin(3*t*6.28+ring); P.append(V3((e+w)*math.cos(t*math.tau), (e+w)*math.sin(t*math.tau), q+lay*1.85*q+.002*math.sin(5*t)))
    craft.rope(m, P, q, ROPE, sides=5, tail=True); z = q+(n-1)*1.85*q
    craft.rope(m, [V3(-r*.6, -r*.72, z+1.4*q), V3(-r*.2, -r-.004, z+1.7*q), V3(r*.25, -r-q*1.6, z-.6*q), V3(r*.55, -r-q*2., q*1.4), V3(r*1.0, -r-q*1.2, q), V3(r*1.45, -r*.7, q)], q, ROPE, sides=5, tail=True); return m


def ropecrate_():
    """An open Legion crate packed with coils."""
    m = crate_(4); [m.add(coil_(.165, 4, k), (x, y, .475+z), a, 1., 1.) for k, (x, y, z, a) in enumerate(((-.2, -.08, 0, .3), (.2, .04, 0, 1.9), (.02, -.02, .125, 3.6)))]; m.boxes, m.hulls = [], []; m.solid((0, 0, .3), (.86, .62, .62)); return m


def ducks_():
    """A nest box knocked together from a bunk's end boards, straw in it and over the edge."""
    m = Mesh(); L, w, h = .95, .62, .34
    for s in (-1, 1): [bar(m, (-L/2, s*w/2, .06+k*.115), (L/2, s*w/2, .06+k*.115), .025, .105, .8+.15*k, BOARDS[k], .005) for k in range(3 if s > 0 else 1+1)]; [bar(m, (s*(L/2-.02), -w/2, .06+k*.115), (s*(L/2-.02), w/2, .06+k*.115), .025, .105, .8, BOARDS[k+1], .005) for k in range(3)]
    wares.heap(m, 'rice', (0, 0, .10), .38, .10, 10, .9, .8, 3) if False else None; X, Y = np.meshgrid(np.linspace(-L/2+.03, L/2-.03, 9), np.linspace(-w/2+.03, w/2-.03, 7)); Z = .19+.075*np.clip(np.hypot(X/.34, Y/.22), 0, 1.15)-.03+.028*np.sin(17*X+9*Y)*np.cos(13*Y-5*X); f = REED.v('thatch', .1), REED.v('thatch', .9); m.grid('reed', np.stack([X, Y, Z], -1), np.stack([X/2, f[0]+(Y+w/2)/w*(f[1]-f[0])], -1), 1.05, True, False)
    g = np.random.default_rng(1)
    for i in range(40): a = g.uniform(0, math.tau); p = V3(g.uniform(-.36, .36), g.uniform(-.2, .2), g.uniform(.19, .22)); b = g.uniform(0, math.pi); d = V3(math.cos(b), math.sin(b), 0)*g.uniform(.07, .16); tube(m, [p-d, p+V3(0, 0, .022), p+d], [.004, .006, .003], row='thatch', n=3, col=g.uniform(.7, 1.3))          # trodden every way
    for x, y in ((-.05, .02), (.03, -.03), (.05, .06), (-.03, .09)): tube(m, [V3(x-.034, y, .215), V3(x-.02, y, .215), V3(x+.004, y, .215), V3(x+.024, y, .215), V3(x+.036, y, .215)], [.003, .020, .026, .019, .003], 'wares' if False else 'spar', 'edge', 7, np.array([1.9, 2.0, 1.75]))          # four eggs
    for i in range(46): a = g.uniform(0, math.tau); p = V3(.41*math.cos(a), .27*math.sin(a), g.uniform(.24, .29)); q = p+V3(.17*math.cos(a+g.uniform(-.8, .8)), .14*math.sin(a), g.uniform(-.17, .08)); tube(m, [p, (p+q)/2+V3(0, 0, .03), q], [.007, .006, .003], row='thatch', n=3, col=1.15)
    m.solid((0, 0, .17), (L, w, .34)); return m


def straw_(seed=0, w=1.7, d=1.3):
    """Loose reed trodden flat on the flags."""
    m = Mesh(); g = np.random.default_rng(seed)
    va = REED.v('thatch', .45)
    for i in range(150):          # stalk by stalk, thick in the middle, each bent once, thin at the end
        a = g.uniform(0, math.tau); r = g.random()**.7; t = g.uniform(0, math.pi) if i % 3 else a+1.5; l = g.uniform(.12, .34); k = V3(math.cos(t), math.sin(t), 0)*l/2; n = V3(-math.sin(t), math.cos(t), 0); w_ = g.uniform(.003, .0055); z = .008+.035*g.random()*(1-r)
        p = V3(w/2*r*math.cos(a), d/2*r*math.sin(a), z); q = p+n*g.uniform(-.03, .03)+V3(0, 0, g.uniform(.002, .02)); c = np.array([1.12, 1.0, .74])*g.uniform(.62, 1.15); f = g.random()
        for A, B, wa, wb in ((p-k, q, w_*.6, w_), (q, p+k, w_, w_*.3)):
            m.quad('reed', A-n*wa, B-n*wb, B+V3(0, 0, w_*1.5), A+V3(0, 0, wa*1.5), [(f, va), (f+.1, va), (f+.1, va+.004), (f, va+.004)], c*.8); m.quad('reed', A+V3(0, 0, wa*1.5), B+V3(0, 0, w_*1.5), B+n*wb, A+n*wa, [(f, va), (f+.1, va), (f+.1, va+.004), (f, va+.004)], c)
    return m


def mat_(L=1.9, w=.95, seed=0):
    """A rush mat, sewn in widths, one corner lifted."""
    m = Mesh(); va, vb = REED.v('mat', .03), REED.v('mat', .97); X = np.linspace(-L/2, L/2, 8); k = 2
    for j in range(k): y = np.linspace(-w/2+w*j/k, -w/2+w*(j+1)/k, 3); x, Y = np.meshgrid(X, y); Z = .034+.005*np.sin(5*x+seed)*np.sin(6*Y)+.05*np.clip(x/L+Y/w-.86, 0, 1); m.grid('reed', np.stack([x, Y, Z], -1), np.stack([x/2+seed*.2+j*.3, va+(Y-y[0])/(w/k)*(vb-va)], -1), .92+.12*j, True, False)
    for s in (-1, 1): craft.rope(m, [V3(x, s*w/2, .036+.05*max(0, x/L+s*.5-.86)) for x in X], .013, ROPE, sides=4, col=.8, tail=False); [tube(m, [V3(s*L/2, y, .034), V3(s*(L/2+.05), y+.01, .024)], [.008, .003], row='thatch', n=3) for y in np.linspace(-w/2+.05, w/2-.05, 12)]; craft.rope(m, [V3(s*L/2, y, .036+(.05*max(0, .5+y/w-.86) if s > 0 else 0)) for y in np.linspace(-w/2, w/2, 5)], .012, ROPE, sides=4, col=.8, tail=False)
    return m


def candle(m, at, h=.12, r=.022):
    at = V3(*at); wares.turn(m, 'earth', at, [(.05, 0), (.065, .012), (.03, .018)], 12, .5); A = np.linspace(0, math.tau, 8); G = np.array([[at+V3(q*math.cos(a), q*math.sin(a), z) for a in A] for z, q in ((.012, r*1.2), (.03, r), (.012+h, r*.95), (.016+h, 0))]); m.grid('wares', G, wares.band('sack', (A*.02)[None], np.array([.8, .85, .9, .92])[:, None]), np.array([1.5, 1.42, 1.2]), True, False); m.tris('lampglass', np.array([[at+V3(-.011, 0, h+.018), at+V3(.011, 0, h+.018), at+V3(0, 0, h+.062)], [at+V3(.011, 0, h+.018), at+V3(-.011, 0, h+.018), at+V3(0, 0, h+.062)]]), np.array([[cell(OPEN['win_amber'], np.array(v)) for v in ((.2, .2), (.3, .2), (.25, .3))]]*2), 1.6)
def tablecandle_(): m = Mesh(); candle(m, (0, 0, 0)); return m
def candlestand_():
    m = Mesh(); iron(m, (0, 0, .05), (0, 0, 1.25), .03, .03, .9, 1); [iron(m, (0, 0, .30), (.24*math.cos(a), .24*math.sin(a), .02), .03, .018) for a in (.5, 2.6, 4.7)]; wares.turn(m, 'iron', (0, 0, 1.25), [(.02, 0), (.12, .012), (.12, .02), (.0, .021)], 10); [candle(m, (.07*math.cos(a), .07*math.sin(a), 1.27), .10+.05*i) for i, a in enumerate((.3, 2.4, 4.5))]; m.solid((0, 0, .6), (.4, .4, 1.3)); return m
def rack_store_(): return shelves_()
def basket_(seed=0): return wares.basket('greens' if seed % 2 else 'roots', .24, .30, seed=seed)
def jar_(seed=0): return wares.jar(('sea', 'earth')[seed % 2], .92, .25, seed, lid=True)
def barrel_(seed=0, h=.86, r=.29, n=18):
    """Thorn's cooper's barrel with more staves and a sunk head of four boards: a room sees it from a metre."""
    m = Mesh(); H = np.array([0, .16, .34, .5, .66, .84, 1.]); R_ = r*np.array([.82, .91, .975, .99, .975, .91, .82]); t = np.random.default_rng(seed+5)
    for i in range(n): A = np.array([i, i+1])*math.tau/n; G = np.stack([R_[:, None]*np.cos(A), R_[:, None]*np.sin(A), np.broadcast_to(H[:, None]*h, (7, 2))], -1); u = t.uniform(0, 3); v = (.345, .965) if i % 2 else (.965, .345); m.grid('wares', G, wares.band('boards', np.linspace(u, u+h*.7, 7)[:, None]*np.ones(2), np.array(v)[None]*np.ones((7, 1))), np.array([.55, .8, .95, 1., 1., .92, .82])[:, None]*np.ones(2)*t.uniform(.84, 1.12), True, False)
    for z in (.10, .27, .73, .90): q = np.interp(z, H, R_)+.006; wares.turn(m, 'iron', (0, 0, z*h), [(q, -.022), (q+.002, .022)], n, 1)
    wares.turn(m, 'boards', (0, 0, h-.035), [(r*.82, .035), (r*.755, .035), (r*.755, -.02)], n, 1, [1.05, .95, .4]); m.poly('wares', np.array([[r*.76*math.cos(a), r*.76*math.sin(a), h-.05] for a in np.arange(n)*math.tau/n]), wares.band('boards', np.full(n, .3), np.full(n, .5)), .22)
    X = np.linspace(-r*.765, r*.765, 5)
    for i, (a, b) in enumerate(zip(X+.003, X[1:]-.003)): c = lambda x: math.sqrt(max(0, (r*.775)**2-x*x)); u = t.uniform(0, 3); k = t.uniform(.8, 1.05); m.quad('wares', (a, -c(a), h-.036), (b, -c(b), h-.036), (b, c(b), h-.036), (a, c(a), h-.036), wares.band('boards', np.array([u, u, u+.4, u+.4]), np.array([.35, .95, .95, .35])), k)
    m.solid((0, 0, h/2), (r*1.7, r*1.7, h)); return m
def sack_(seed=0): return wares.sack(None, .66, .23, seed)
def pail_(): return wares.pail()


BED = lambda c, s: (lambda: bunk(c, s))
def hearth_(w=1.42, d=.66, j=.24, seed=0, mended=False):
    """A guard-room hearth of the Legion's: a raised stone, two jambs of three blocks, one long lintel that cracked and was strapped, a hood of brick
    drawn back into the wall. The bed is bare ash; the flame is a row of `fires`."""
    m = Mesh(); g = np.random.default_rng(seed); W = w/2; st = lambda c, z, col, sk='b': blockstone(m, c, z, 0, col=np.array(col), seed=int(g.integers(99)), skip=sk, e=.018)          # one stone of the sheet to a block
    s = lambda *k: np.array(k)*g.uniform(.86, 1.02); y1 = d/2; L0, L1 = .22, 1.12
    for i, (a, b) in enumerate(((-W-.02, -W*.28), (-W*.28+.006, W*.36), (W*.36+.006, W+.02))): st(((a+b)/2, -.015, 0), (b-a, d+.03-.02*(i % 2), L0-.006*(i == 1)), s(.74, .72, .68), 'b')          # the raised stone, in three
    for sx in (-1, 1):
        z = L0
        for k, h in enumerate(((.34, .25, .31), (.27, .36, .27))[sx > 0]): o = g.uniform(-.008, .008); st((sx*(W-j/2)+o, .06+o, z), (j-.01*(k == 1), d-.13, h-.007), s(.66, .64, .60)*(1-.12*k), 'b'); z += h
        st((sx*(W-j/2-.01), .045, L1-.10), (j+.05, d-.09, .10), s(.70, .68, .64), 'b')          # the corbel the lintel sits on
    B = W-j; soot = [(.16, .15, .14), (.16, .15, .14), (.09, .085, .08), (.09, .085, .08)]; yb = y1-.16; yf = .06-(d-.13)/2+.03; m.quad('bond', (-B, yb, L0), (B, yb, L0), (B, yb, L1+.2), (-B, yb, L1+.2), None, soot)          # the back, black with use, clear of a wall post behind it
    for sx in (-1, 1): q = [(sx*(B-.014), yf, L0), (sx*(B-.014), yb, L0), (sx*(B-.014), yb, L1), (sx*(B-.014), yf, L1)]; m.quad('bond', *(q if sx < 0 else q[::-1]), None, .20)
    x = np.linspace(-B*.98, B*.98, 7); y = np.linspace(-d/2+.12, y1-.11, 5); X, Y = np.meshgrid(x, y); Z = L0+.006+.032*np.clip(1-(X/B)**4, 0, 1)*np.clip(1-((Y-.04)/(d*.42))**4, 0, 1)+.006*np.sin(17*X+9*Y); m.grid('rock', np.stack([X, Y, Z], -1), np.stack([X, Y], -1)*1.4, (.30-.16*np.exp(-((X/.30)**2+((Y-.03)/.16)**2)))[..., None]*np.array([1., .98, .95]))          # ash, darkest where the fire lies
    m.quad('ashlar', (-B, d/2-.10, L1+.004), (B, d/2-.10, L1+.004), (B, -d/2+.05, L1+.004), (-B, -d/2+.05, L1+.004), None, .16)          # the lintel's underside, sooted
    k = -.12*w if mended else .16*w
    for a, b, dz in ((-W-.05, k-.004, 0.), (k+.004, W+.05, -.012)): st(((a+b)/2, .03, L1+dz), (b-a, d-.02, .27), s(.72, .70, .66), 'b')          # the lintel, broken once
    iron(m, (k-.20, -d/2+.037, L1+.13), (k+.20, -d/2+.037, L1+.12), .055, .018, .9); [nail(m, (k+u, -d/2+.022, L1+.125), (0, -1, 0), .015) for u in (-.16, .16)]
    st((0, .015, L1+.25), (w+.16, d+.01, .09), s(.80, .78, .73), 'b'); z0, z1, z2 = L1+.34, L1+.74, L1+1.12
    P = [(z0, W-.03, -d/2+.06), (z1, W*.80, -d/2+.20), (z2, W*.62, -d/2+.33)]; tint = (np.array([.80, .74, .66]), np.array([.62, .57, .52]))
    for (a, wa, ya), (b, wb, yb) in zip(P, P[1:]):
        m.quad('bond', (-wa, ya, a), (wa, ya, a), (wb, yb, b), (-wb, yb, b), [(-wa/2, a/2), (wa/2, a/2), (wb/2, b/2), (-wb/2, b/2)], [tint[0], tint[0], tint[1], tint[1]])
        for sx in (-1, 1): q = [(sx*wa, ya, a), (sx*wa, y1, a), (sx*wb, y1, b), (sx*wb, yb, b)]; u = [(ya/2, a/2), (y1/2, a/2), (y1/2, b/2), (yb/2, b/2)]; m.quad('bond', *(q if sx > 0 else q[::-1]), u if sx > 0 else u[::-1], .60)
    m.quad('bond', (-P[2][1], P[2][2], z2), (P[2][1], P[2][2], z2), (P[2][1], y1, z2), (-P[2][1], y1, z2), None, .5)
    for sx in (-1, 1): X = sx*B*.52; iron(m, (X, -d/2+.10, L0+.02), (X, y1-.16, L0+.07), .026, .030, .5, 1); iron(m, (X, -d/2+.11, L0), (X, -d/2+.11, L0+.26), .028, .028, .6, 1); craft.member(m, V3(X, -d/2+.11, L0+.24), V3(X, -d/2+.11, L0+.30), .05, .05, IRON, 'bar', col=.7)          # firedogs
    iron(m, (-B, .02, L1-.12), (B, .02, L1-.12), .026, .026, .45, 1); [iron(m, (x_, .02, L1-.12), (x_, .02, L1-.30), .014, .014, .45, 1) for x_ in (-.12, .17)]          # the bar for a pot
    m.solid((0, 0, L0/2), (w+.04, d, L0)); [m.solid((sx*(W-j/2), .05, (L0+L1)/2), (j, d-.10, L1-L0)) for sx in (-1, 1)]; m.solid((0, .02, L1+.17), (w+.12, d-.02, .34)); m.solid((0, .15, (z0+z2)/2), (w*.80, d-.30, z2-z0)); m.solid((0, y1-.05, .7), (w, .1, 1.)); return m


def caskrack_(L=1.5, w=.60, seed=0):
    """Two casks on a cradle and a deck over them for what is folded, rolled and tied: how a fort keeps its stores off a wet floor."""
    m = Mesh(); g = np.random.default_rng(seed); h = 1.42; X, Y = L/2-.04, w/2-.04
    for sx in (-1, 1):
        for sy in (-1, 1): bar(m, (sx*X, sy*Y, 0), (sx*X, sy*Y, h+.05*sy), .08, .08, .84, seed=sx+3*sy)
        for z in (.14, .84, h-.02): bar(m, (sx*X, -w/2+.01, z), (sx*X, w/2-.01, z), .06, .08, .8)
        bar(m, (sx*(X-.02), Y, .30), (sx*(X-.42), Y, .82), .05, .05, .75)
    for sy in (-1, 1): bar(m, (-L/2-.02, sy*(Y-.05), .19), (L/2+.02, sy*(Y-.05), .19), .07, .10, .9, 'beam1'); bar(m, (-L/2+.02, sy*Y, .84), (L/2-.02, sy*Y, .84), .05, .09, .95, 'beam1')
    q = wares.barrel(.58, .25, seed+1); R = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]], float)          # laid down, its head to the room
    for sx in (-1, 1):
        for mat, rows in q.parts.items(): m.parts.setdefault(mat, []).extend([(np.asarray(P)@R.T@np.array([[math.cos(.1*sx), -math.sin(.1*sx), 0], [math.sin(.1*sx), math.cos(.1*sx), 0], [0, 0, 1]]).T+V3(sx*.345, .29, .48), U, np.asarray(K)*(.95 if sx > 0 else .84), *rest) for P, U, K, *rest in rows])
        bar(m, (sx*.345-.20, -.06, .255), (sx*.345-.06, -.06, .235), .09, .05, .8); bar(m, (sx*.345+.20, -.06, .255), (sx*.345+.06, -.06, .235), .09, .05, .8); trunk(m, V3(sx*.345, -.27, .33), V3(sx*.345, -.37, .32), .016, .013, 1.3, 6)          # wedges, and a spigot
    planks(m, -L/2+.01, L/2-.01, -w/2+.02, w/2-.02, .915, 3, .035, 'x', .95, seed)
    for i, x in enumerate((-.52, -.27, -.03)):          # blankets in rolls, their ends to the room, two turns of cord on each
        r = (.115, .125, .105)[i]; col = (GREEN*.85, BONE*.7, RUST*.9)[i]; a = np.linspace(0, math.tau, 11); y = np.array([-w/2+.05, -w/2+.065, -.02, w/2-.075, w/2-.06]); k = np.array([.86, 1., .97, 1., .86]); A, Y_ = np.meshgrid(a, y); K = k[:, None]*r*(1+.03*np.sin(3*A+i)); G = np.stack([x+K*np.cos(A), Y_, .918+r+K*np.sin(A)], -1); m.grid('wares', G[:, ::-1], wares.band('sack', A[:, ::-1]*r+i, .1+.8*(Y_-y[0])/(y[-1]-y[0])), np.broadcast_to(col, G.shape), True, False)
        m.poly('wares', G[0][:-1], wares.band('sack', G[0][:-1, 0], .5+0*G[0][:-1, 0]), col*.55); m.poly('wares', G[0][:-1]*V3(1, 1, 1)*V3(.45, 1, .45)+V3(x*.55, -.004, (.918+r)*.55), wares.band('sack', G[0][:-1, 0], .5+0*G[0][:-1, 0]), col*.85)
        craft.rope(m, [V3(x+(r+.006)*math.cos(b), -.10, .918+r+(r+.006)*math.sin(b)) for b in np.linspace(0, math.tau, 11)], .008, ROPE, sides=4, tail=False)
    m.add(wares.sack(None, .40, .16, 3), (.27, .02, .915)); m.add(wares.sack(None, .36, .15, 5), (.55, -.04, .915), 1.)
    m.boxes, m.hulls = [], []; m.solid((0, 0, .46), (L, w, .92)); m.solid((-.27, 0, 1.03), (.76, w-.08, .23)); [m.solid((sx*X, 0, 1.16), (.08, w, .56)) for sx in (-1, 1)]; m.solid((.41, 0, 1.08), (.60, .36, .33)); return m


def shieldstand_(L=1.36, w=.46):
    """A low trestle with slots, where the shields for the lesson stand on their points: three weights of them."""
    m = Mesh(); X = L/2-.05
    for sx in (-1, 1): bar(m, (sx*X, -w/2+.02, .03), (sx*X, w/2-.02, .03), .09, .06, .8); bar(m, (sx*X, w/2-.09, .05), (sx*X, w/2-.09, .70), .08, .08, .86, seed=sx+1); bar(m, (sx*X, -w/2+.06, .05), (sx*X, w/2-.12, .46), .05, .05, .8)
    bar(m, (-L/2, w/2-.09, .62), (L/2, w/2-.09, .62), .06, .10, .95, 'beam1'); bar(m, (-L/2+.03, -.10, .09), (L/2-.03, -.10, .09), .16, .05, .85, 'beam1')
    for i in range(3):
        x = -L/2+.23+(L-.46)*i/2; bar(m, (x+.225, -.10, .10), (x+.225, -.10, .17), .035, .14, .8) if i < 2 else None
        q = Mesh(); shield(q, (0, 0, 0), .235+.010*(i % 2), (GREEN, RUST, BONE*.8)[i]); a = -.20; R = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])
        for mat, rows in q.parts.items(): m.parts.setdefault(mat, []).extend([(np.asarray(P)@R.T+V3(x, .035, .455), *rest[:2], *[np.asarray(n)@R.T for n in rest[2:]]) for P, *rest in rows])
    m.boxes, m.hulls = [], []; m.solid((0, .02, .40), (L, w-.06, .80)); return m


def pikestand_(L=1.0, h=2.1):
    """For the open: four spears under a hand's breadth of reed roof, butts in a stone with holes that was once a door sill."""
    m = Mesh(); X = L/2-.05; m.box('ashlar', (0, .02, 0), (L-.12, .26, .13), 0, .80, .97, 'b')
    for sx in (-1, 1): craft.member(m, V3(sx*X, .10, 0), V3(sx*X, .10, h), .08, .08, SPAR, 'beam0', arris=0, col=.84)
    for z, y in ((1.30, .04), (h-.06, .10)): craft.member(m, V3(-L/2, y, z), V3(L/2, y, z), .07, .06, SPAR, 'beam1', arris=0, col=.92)
    woven.mat_over(m, [V3(-L/2-.10, .24, h+.12), V3(L/2+.10, .24, h+.10), V3(L/2+.10, -.24, h-.10), V3(-L/2-.10, -.24, h-.12)], REED, fringe=0., hem=False, col=.85, out=(0, 0, 1.))
    for i in range(5):
        if i == 3: continue
        x = -L/2+.17+(L-.34)*i/4; H = (1.86, 1.78, 1.90, 0, 1.82)[i]; p, t = V3(x, -.02, .12), V3(x+(-.02, .015, .01, 0, -.01)[i], .0, H-.26); trunk(m, p, t, .017, .015, 1.05, 4); craft.member(m, t, t+V3(0, 0, .10), .055, .014, IRON, 'strap', arris=0, col=STEEL*1.2, up=(0, 1, 0)); craft.member(m, t+V3(0, 0, .10), t+V3(0, 0, .27), .055, .012, IRON, 'strap', arris=0, col=STEEL*1.3, taper=.12, up=(0, 1, 0))
    m.solid((0, .04, 1.05), (L, .26, 2.1)); return m


def oarblade(m, a, b):
    """An oar's blade: the library's own board, drawn in where it grows out of the shaft, thick at the root, thin and rounded at the end."""
    T, W, H = (0, .14, .34, .62, .94, 1.), (.044, .070, .138, .164, .168, .140), (.042, .034, .022, .014, .011, .009); d = b-a; L = np.linalg.norm(d); f = d/L; q = V3(0, 0, 1)-f*f[2]; q /= np.linalg.norm(q); r = np.cross(f, q); one = Mesh(); craft.member(one, a, b, .15, .04, SPAR, 'board1', arris=.0088, up=r)

    def shaped(P):
        t = (P-a) @ f/L; return a+np.outer(t*L, f)+np.outer((P-a) @ q*np.interp(t, T, W)/.15, q)+np.outer((P-a) @ r*np.interp(t, T, H)/.04, r)
    for mat, rows in one.parts.items():
        for P, uv, c, _ in rows:
            P, uv, c = P.reshape(-1, 3), uv.reshape(-1, 2), c.reshape(-1, 3); t = (P-a) @ f/L; uv = uv.mean(0)+(uv-uv.mean(0))*(.45, .30)          # planed: a few broad lines of grain, not the split board's bristle
            if len(P) != 6 or np.ptp(t) < .5: m.tris(mat, shaped(P), uv, c*(.9 if t.mean() < .5 else np.array([1.1, .5, .34]))); continue
            i = [0, 1, 2, 5]; A, B, C, D = P[i]; ua, ub, uc, ud = uv[i]          # a long face, cut at each step of the outline
            for t0, t1 in zip(T, T[1:]): m.quad(mat, *shaped(np.array([A+(B-A)*t0, A+(B-A)*t1, D+(C-D)*t1, D+(C-D)*t0])), [ua+(ub-ua)*t0, ua+(ub-ua)*t1, ud+(uc-ud)*t1, ud+(uc-ud)*t0], [c[0]*(1.05 if t0 < .3 else np.array([1.30, .60, .40]))]*4)          # the blade's end is limed red, the watch's mark


def oarrack_(L=2.1):
    """Two forked posts, three oars and a boat hook laid across them, a coil hung on the end: what the watch boat needs and nobody should have to look for."""
    m = Mesh(); X = L/2-.42
    for sx in (-1, 1):
        trunk(m, V3(sx*X, .04, 0), V3(sx*X, .06, 1.42), .055, .045, .85, 6); craft.member(m, V3(sx*X, .16, .03), V3(sx*X, -.20, .03), .10, .07, SPAR, 'beam0', arris=0, col=.8)
        for z in (.50, .86, 1.22): trunk(m, V3(sx*X, .05, z-.012), V3(sx*X, -.25, z+.085), .032, .024, 1.1, 4)
    for i, (z, y) in enumerate(((.565, -.09), (.925, -.10), (1.285, -.08))):
        s = (-1) ** i; trunk(m, V3(-s*(L/2-.02), y, z), V3(s*(L/2-.55), y, z+.01), .021, .024, 1.1, 5); oarblade(m, V3(s*(L/2-.62), y, z+.01), V3(s*L/2, y, z))
    trunk(m, V3(-L/2+.1, -.02, 1.33), V3(L/2-.2, -.02, 1.34), .016, .016, .9, 4); iron(m, (L/2-.2, -.02, 1.34), (L/2-.06, -.02, 1.30), .03, .02, .8, 1)
    m.solid((0, -.03, .72), (L, .30, 1.44)); return m


MADE = {          # word: (model, kind, whose taste, the held piece it takes the place of, what was tried first)
 'fort bunk': (BED(GREEN, 1), 'bed', 'watch', 'cot', 'held cots are Nordic planks and hide; these are Legion bunks cut down and laced with reed'),
 'fort bunk bone': (BED(BONE*.8, 2), 'bed', 'watch', 'cot', 'the same bunk under the blanket kept for a guest'),
 'fort bunk rust': (BED(RUST, 5), 'bed', 'watch', 'cot', 'the same bunk under an old Legion blanket'),
 'fort mess table': (lambda: table_(), 'table', 'watch', 'narrow table', 'held long tables are Nordic with carved ends'),
 'fort side table': (lambda: table_(1.1, .62, .78, 2, 3), 'table', 'watch', 'small table', 'the held small table is driftwood'),
 'fort bench': (lambda: bench_(), 'seat', 'watch', 'long bench', 'the held bench is 2.4 m long and Nordic'),
 'fort stool': (lambda: stool_(), 'seat', 'watch', 'stool', 'the held stool is driftwood'),
 'issue counter': (lambda: counter_(), 'table', 'watch', 'counter', 'the held counter is 1.94 m of carved Nordic board; the arms store wants a plain bar across the room'),
 'fort chest': (lambda: chest_(), 'container', 'watch', 'household chest', 'held chests are Nordic or driftwood'),
 'fort locker': (lambda: locker_(), 'container', 'watch', 'small chest', 'held small chests are Nordic'),
 'fort desk': (lambda: desk_(), 'table', 'watch', 'desk', 'the held desk is Nordic; an officer of the Legion had pigeonholes'),
 'fort shelves': (lambda: shelves_(), 'shelf', 'watch', 'open shelf', 'held shelves are driftwood or carved Nordic'),
 'fort wall shelf': (lambda: wallshelf_(), 'hung', 'watch', 'wall shelf', 'the held wall shelf is driftwood'),
 'fort hook rail': (lambda: pegs_(), 'hung', 'watch', 'cloak pegs', 'held pegs are Nordic; here the Legion hooks have been made good with bone'),
 'fort hook rail rope': (lambda: pegs_(1.15, ('rope', 'hood', 'rope', 'belt', 'cloak'), 3, RUST), 'hung', 'watch', 'cloak pegs', 'the same rail with other things on it'),
 'fort short rail': (lambda: pegs_(.72, ('rope', '', 'belt', '', 'hood'), 2, RUST), 'hung', 'watch', 'cloak pegs', 'the same rail cut to fit between two arches'),
 'issue sword rack': (lambda: swordrack_(), 'store', 'watch', 'weapon rack', 'the held rack is Nordic and holds six; its swords stay behind a locked bar'),
 'issue spear rack': (lambda: spearrack_(), 'store', 'watch', 'weapon rack', 'no held rack takes spears'),
 'shield board': (lambda: shields_(), 'hung', 'watch', 'shield stand', 'the held shield stand is Nordic; these hang chained on bone pins'),
 'fort workbench': (lambda: workbench_(), 'table', 'watch', 'work table', 'the held work table is driftwood'),
 'fort reed screen': (lambda: screen_(), 'store', 'watch', 'cloth rack', 'no screen is held'),
 'fort hanging': (lambda: hanging_(), 'hung', 'watch', 'small hanging', 'held hangings are red Nordic weave'),
 'fort rope crate': (ropecrate_, 'store', 'watch', 'crate', 'no crate of rope is held'),
 'fort nest box': (ducks_, 'store', 'watch', 'crate', 'nothing is held that ducks would nest in'),
 'fort rush mat': (lambda: mat_(), 'rug', 'watch', 'rush rug', 'the held rush rug is a plain card'),
 'fort armour cross': (standarmour_, 'store', 'watch', 'armour stand', 'the held stand is bare'),
 'fort hearth': (lambda: hearth_(), 'hearth', 'watch', 'brazier', 'no fireplace is held; the held brazier is an iron bowl for the middle of a floor'),
 'fort narrow hearth': (lambda: hearth_(1.20, .60, .16, 4, True), 'hearth', 'watch', 'brazier', 'the same hearth made to stand between two arches'),
 'fort cask rack': (lambda: caskrack_(), 'store', 'watch', 'wide barrel stand', 'the held barrel stand carries casks alone and is an inn\'s'),
 'fort shield stand': (lambda: shieldstand_(), 'store', 'watch', 'shield stand', 'the held shield stand is Nordic and too tall to stand under a window'),
 'fort pike stand': (lambda: pikestand_(), 'store', 'watch', 'weapon rack', 'no held rack takes spears, and none has a roof'),
 'fort oar rack': (lambda: oarrack_(), 'store', 'watch', 'weapon rack', 'nothing is held that oars lie on'),
}
HELD = {'straw post': post_, 'grindstone': grind_, 'crate': crate_, 'store barrel': barrel_, 'tall jar': jar_, 'lidded basket': basket_, 'wide basket': lambda: basket_(1), 'tied sack': sack_, 'sack': lambda: wares.pile(2, 1), 'table candle': tablecandle_, 'candle stand': candlestand_, 'rope coil': lambda: wares.coil(.2, 3)}
HANDS = {'fort bunk': 'lie', 'fort bench': 'sit', 'fort stool': 'sit'}


def outline_(P):
    from shapely.geometry import MultiPoint
    h = MultiPoint(P).convex_hull.buffer(.012, join_style='mitre').simplify(.015); return [[round(x, 3), round(y, 3)] for x, y in list(h.exterior.coords)[:-1]]


def measured(word):
    """A made piece as a row of the furnishing table: its outlines between a few heights, its tops, where it is used from."""
    f, kind, suits, like, made = MADE[word]; m = oursheet_(f()); T = np.concatenate([v[0].reshape(-1, 3, 3) for v in m.merged().values()]); V = T.reshape(-1, 3); lo, hi = V.min(0), V.max(0); L = []; H = np.unique(np.r_[np.arange(0, hi[2], .30), hi[2]]) if hi[2] > .1 else np.array([0, hi[2]])
    for a, b in zip(H, H[1:]):
        t = T[(T[..., 2].max(1) > a+.004) & (T[..., 2].min(1) < b-.004)]
        if len(t): L.append(dict(z=[round(float(a), 3), round(float(b), 3)], outlines=[outline_(t.reshape(-1, 3)[:, :2])]))
    row = dict(form='thornmoth:Room'+''.join(w.title() for w in word.split()), kind=kind, suits=suits, like=like, made=made, size=[round(float(v), 3) for v in (hi-lo)], middle=[round(float((hi[i]+lo[i])/2), 3) for i in (0, 1)], front='-y', layers=L, tops=[]); w, d = row['size'][:2]
    top = {'fort mess table': .80, 'fort side table': .78, 'issue counter': .96, 'fort desk': .80, 'fort workbench': .86, 'fort wall shelf': .30}.get(word); rect = lambda x, y, dy=0.: [[-x, -y+dy], [x, -y+dy], [x, y+dy], [-x, y+dy]]
    if top: row['tops'] = [dict(z=top, outline=rect(w/2-.05, d/2-.05) if word != 'fort desk' else rect(w/2-.05, .22, -.12), room=1.0)]
    if word == 'fort shelves': row['tops'] = [dict(z=round(float(z), 3), outline=rect(w/2-.08, d/2-.06), room=.45) for z in np.linspace(.16, 1.76, 4)]
    if kind == 'bed': row.update(front='+x', enter=[dict(side=s, stand=[(1 if s == '+x' else -1)*(w/2+.20), -.16]) for s in ('+x', '-x')], lie=dict(bedding='a straw tick, a pillow, a blanket', z=.52, head='+y', pillow=[0., .78], size=[.80, 1.94]))
    if kind == 'seat': row.update(enter=[dict(side=q, stand=v) for x in ((-.45, .45) if w > 1 else (0.,)) for q, v in (('-y', [x, round(-d/2-.40, 3)]), ('+y', [x, round(d/2+.40, 3)]))]+([] if w > 1 else [dict(side=q, stand=[k*round(w/2+.22, 3), 0.]) for q, k in (('+x', 1), ('-x', -1))]), sit=dict(z=.45, at=[[-.45, 0.], [.45, 0.]] if w > 1 else [[0., 0.]], faces='-y'))
    if kind in ('table', 'container', 'shelf', 'hearth') : row['use'] = [dict(side='-y', stand=[0., round(-d/2-.36, 3)])]
    if kind == 'table': row['bears'] = ['table candle', 'crate', 'lidded basket', 'wide basket', 'strongbox', 'scroll chest']
    return row


def oursheet_(m):
    from kit import oursheet; oursheet(m); return m


def table():
    import hashlib; P = {}
    for w in MADE: r = measured(w); r['digest'] = hashlib.sha1(json.dumps(r, sort_keys=True).encode()).hexdigest()[:12]; P[w] = r
    f = ROOT/'kits/core/furnish/made'; f.mkdir(exist_ok=True); (f/'fort-thornmoth.json').write_text(json.dumps(dict(about="Fort Thornmoth's own furniture, measured off its models by cities/fort-thornmoth/interior/joinery.py. `like`: the held piece whose place it takes; `made`: what was tried first.", pieces=P), separators=(',', ':'))+'\n'); return P


if __name__ == '__main__':
    P = table(); [print(f"{w:22}{MADE[w][0]().count:6} {P[w]['size']}") for w in MADE]; [print(f'{w:22}{f().count:6} {np.ptp(np.array(f().bounds()), 0).round(2)}') for w, f in HELD.items()]
