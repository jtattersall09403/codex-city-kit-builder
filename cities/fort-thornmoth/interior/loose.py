"""Stand-ins for the game's own small things, for our pictures only: never exported. Each lies on z = 0."""
from joinery import *


def book(col=RUST, open_=False):
    m = Mesh()
    if open_:
        for s in (-1, 1): x = np.linspace(0, .15, 5)*s; Y = np.array([-.11, .11]); X, Yy = np.meshgrid(x, Y); m.grid('wares', np.stack([X, Yy, .030-.10*(np.abs(X)-.04)**2*4+.004*np.sin(9*X)], -1), wares.band('sack', X+.4, .7+Yy*.4), BONE*1.25, True, s < 0)
        m.box('wares', (0, 0, 0), (.32, .235, .012), 0, RUST*.5, uv=None); return m
    slabbed(m, [V3(-.09, -.12, 0), V3(.09, -.12, 0), V3(.09, .12, 0), V3(-.09, .12, 0)], .040, 'reed' if False else 'wares', 1.) if False else None
    from lite.mesh import Mesh as M; blockstone(m, (0, 0, .006), (.165, .225, .032), 0, 'ashlar', BONE*1.5, 1, .003); craft.member(m, V3(0, -.12, .003), V3(0, .12, .003), .18, .006, SPAR, 'edge', col=col*1.1, arris=0); craft.member(m, V3(0, -.12, .041), V3(0, .12, .041), .18, .006, SPAR, 'edge', col=col*1.5, arris=0); craft.member(m, V3(-.088, -.12, .022), V3(-.088, .12, .022), .008, .042, SPAR, 'edge', col=col*1.4, arris=0); return m
def books(n=3): m = Mesh(); z = 0; [m.add(book((RUST, GREEN, SLATE)[i % 3]), (.01*i, 0, i*.046), .2*i-.2) for i in range(n)]; return m
def bowl(k='earth'): m = Mesh(); wares.turn(m, k, (0, 0, 0), [(.05, 0), (.10, .035), (.115, .07), (.10, .062), (.05, .02), (0, .018)], 12, .5, [.6, .9, 1.05, .7, .5, .5]); return m
def cup(): m = Mesh(); wares.turn(m, 'boards', (0, 0, 0), [(.042, 0), (.046, .06), (.044, .12), (.036, .118), (.034, .03), (0, .028)], 12, .5, [.6, .85, 1., .6, .4, .4]); wares.turn(m, 'iron', (0, 0, .085), [(.0475, -.008), (.0475, .008)], 12); return m
def jug(k='sea'): m = Mesh(); wares.turn(m, k, (0, 0, 0), [(.06, 0), (.10, .07), (.095, .15), (.05, .22), (.055, .27), (.045, .268), (.035, .2), (0, .19)], 12, .5, [.6, .95, 1., .9, 1.05, .5, .3, .2]); [wares.pole(m, a, b, .010, k, 4) for a, b in (((.05, 0, .25), (.115, 0, .20)), ((.115, 0, .20), (.09, 0, .11)))]; return m
def bread(): m = Mesh(); A = np.linspace(0, math.tau, 10); G = np.array([[V3(.13*q*math.cos(a), .085*q*math.sin(a), z) for a in A] for q, z in ((.85, 0), (1, .03), (.8, .07), (.35, .09), (0, .092))]); m.grid('wares', G, wares.band('sack', (A*.05)[None], np.linspace(.3, .6, 5)[:, None]), np.array([.85, .55, .3])*1.1, True, False); return m
def sword(): m = Mesh(); s = Mesh(); blade(s, (0, 0, .62), .62, 1.5); T = s.merged(); [m.tris(k, np.stack([v[0][..., 2]-.35, v[0][..., 0], v[0][..., 1]+.012], -1).reshape(-1, 3, 3), v[1].reshape(-1, 3, 2), v[2].reshape(-1, 3, 3)) for k, v in T.items()]; return m
def knife(): m = Mesh(); craft.member(m, V3(-.02, 0, .008), V3(.13, 0, .008), .025, .006, IRON, 'strap', col=1.5, taper=.3); trunk(m, V3(-.12, 0, .010), V3(-.02, 0, .010), .011, .011, .8, 5); return m
def helm():          # on a turned block, as a helmet is kept
    m = Mesh(); wares.turn(m, 'boards', (0, 0, 0), [(.085, 0), (.085, .022), (.040, .034), (.034, .10), (.055, .16), (.095, .20), (.092, .27), (0, .30)], 10, .5, [.6, .8, .7, .6, .6, .6, .6, .6]); helmet(m, V3(0, 0, .15)); return m
def scales(): m = Mesh(); iron(m, (0, 0, 0), (0, 0, .34), .014, .014, 1.3, 1); iron(m, (-.18, 0, .33), (.18, 0, .33), .014, .012, 1.4, 1); wares.turn(m, 'iron', (0, 0, 0), [(.07, 0), (.05, .02), (0, .03)], 10); [(wares.turn(m, 'iron', (s*.18, 0, .12), [(0, 0), (.06, .015), (.062, .02)], 10, 1, 1.6), [wares.pole(m, (s*.18, 0, .33), (s*.18+.055*math.cos(a), .055*math.sin(a), .138), .002, 'rope', 3) for a in (0, 2.1, 4.2)]) for s in (-1, 1)]; return m
def paper(n=3): m = Mesh(); g = np.random.default_rng(n); [m.quad('wares', *[V3(*(turn2_(q, a)), .003+i*.002) for q in ((-.10, -.14), (.10, -.14), (.10, .14), (-.10, .14))], wares.band('sack', np.array([0, .2, .2, 0]), np.array([.5, .5, .8, .8])), BONE*1.2) for i in range(n) for a in [g.uniform(-.5, .5)]]; return m
def turn2_(q, a): return q[0]*math.cos(a)-q[1]*math.sin(a), q[0]*math.sin(a)+q[1]*math.cos(a)
def scrolls(): m = Mesh(); [tube(m, [V3(-.15, y, z), V3(.15, y, z)], .024, row='mat', n=7, col=1.2) for y, z in ((-.05, .024), (0, .024), (-.025, .066))]; return m
def pouch(k='salt'): m = Mesh(); wares.turn(m, 'sack', (0, 0, 0), [(.07, 0), (.10, .05), (.08, .11), (.03, .15), (.05, .18), (0, .17)], 12, .5, [.6, .9, 1., .6, 1., .3]); return m
def openpouch(): m = Mesh(); wares.turn(m, 'sack', (0, 0, 0), [(.10, 0), (.14, .07), (.12, .13), (.135, .15), (.10, .13)], 10, .6, [.6, .9, 1., 1.05, .6]); wares.heap(m, 'salt', (0, 0, .11), .11, .05, 9); return m
def boots(): 
    m = Mesh()
    for s in (-1, 1): tube(m, [V3(s*.075, 0, z) for z in (.03, .12, .26)], [.045, .045, .055], 'spar', 'edge', 7, .5, vary=.05, gen=np.random.default_rng(2)); tube(m, [V3(s*.075, .02, .045), V3(s*.08, -.10, .040), V3(s*.085, -.17, .028)], [.047, .043, .02], 'spar', 'edge', 7, .5)
    return m
def shieldup(): m = Mesh(); shield(m, (0, 0, .47), .34, GREEN); return m
def carving(): m = Mesh(); tube(m, [V3(0, 0, 0), V3(.01, 0, .06), V3(-.01, 0, .11), V3(.03, 0, .15), V3(.07, 0, .14)], [.035, .04, .022, .022, .006], 'spar', 'edge', 7, 1.3); return m
def shells(): m = Mesh(); [wares.turn(m, 'sack', (.06*math.cos(a), .05*math.sin(a), 0), [(.03, 0), (.02, .014), (0, .018)], 7, .3, 1.4) for a in (0, 1.4, 2.9, 4.2, 5.3)]; return m
def fishes(): m = Mesh(); [tube(m, [V3(-.14, y, .02), V3(-.05, y, .025), V3(.06, y, .022), V3(.12, y, .02), V3(.17, y, .02)], [.008, .032, .026, .008, .03], 'metal' if False else 'reed', 'bark', 6, [.8, .95, 1.05]) for y in (-.07, 0, .07)]; return m
def duck():
    m = Mesh(); A = np.linspace(math.tau, 0, 9); body = [(-.17, .010, .13), (-.13, .05, .10), (-.05, .085, .085), (.05, .085, .085), (.11, .05, .10), (.14, .012, .115)]; G = np.array([[V3(x, r*math.cos(a), z+r*.85*math.sin(a)) for a in A] for x, r, z in body]); m.grid('reed', G, np.stack(np.broadcast_arrays(np.linspace(0, .2, 6)[:, None], REED.v('bark', .1)+(A/math.tau)[None]*.03), -1), np.array([.95, .85, .7]), True, True); tube(m, [V3(.09, 0, .13), V3(.13, 0, .20), V3(.135, 0, .26), V3(.18, 0, .265), V3(.23, 0, .255)], [.035, .026, .034, .024, .010], 'reed', 'bark', 7, [.45, .75, .5]); return m
def bookrow(n=13, seed=0):
    """Books on end, no two of a height, the last ones fallen against the rest."""
    m = Mesh(); g = np.random.default_rng(seed); x = -.33
    for i in range(n):
        t, h, d = g.uniform(.026, .058), g.uniform(.17, .25), g.uniform(.13, .17); c = (RUST*.8, GREEN*.7, SLATE, np.array([.42, .30, .20]), BONE*.6)[int(g.integers(5))]*g.uniform(.7, 1.1); lean = .16 if i > n-3 else g.uniform(-.015, .015); up = V3(lean, 0, 1); a = V3(x+t/2, 0, 0); craft.member(m, a+V3(0, .008, .004), a+V3(0, .008, 0)+up*(h-.006), t*.8, d*.94, IRON if False else SPAR, 'edge', col=np.array([1.5, 1.4, 1.15]), arris=0, up=(0, 1, 0)); [craft.member(m, a+V3(s*(t/2-.002), 0, 0), a+V3(s*(t/2-.002), 0, 0)+up*h, .005, d, SPAR, 'edge', col=c, arris=0, up=(0, 1, 0)) for s in (-1, 1)]; craft.member(m, a+V3(0, -d/2, 0), a+V3(0, -d/2, 0)+up*h, t, .007, SPAR, 'edge', col=c*1.15, arris=.002, up=(0, 1, 0)); [craft.member(m, a+V3(-t/2, -d/2-.004, 0)+up*h*k, a+V3(t/2, -d/2-.004, 0)+up*h*k, .008, .005, SPAR, 'edge', col=c*.55, arris=0) for k in (.25, .75)]; x += t+.003+(.03 if i == n-3 else 0)
    return m


SHOW = dict(book=book, bookrow=bookrow, bookrow2=lambda: bookrow(9, 5), openbook=lambda: book(open_=True), books=books, bowl=bowl, seabowl=lambda: bowl('sea'), cup=cup, jug=jug, bread=bread, sword=sword, knife=knife, helm=helm, scales=scales, paper=paper, scrolls=scrolls, pouch=pouch, openpouch=openpouch, boots=boots, shieldup=shieldup, carving=carving, shells=shells, fish=fishes, duck=duck, candle=tablecandle_, coil=lambda: coil_(.15, 3), arrows=lambda: arrows())
def arrows():
    m = Mesh(); g = np.random.default_rng(3); [trunk(m, V3(-.36, y, z), V3(.36, y+g.uniform(-.01, .01), z), .005, .005, 1.2, 4) for y, z in [(g.uniform(-.045, .045), .012+g.uniform(0, .05)) for _ in range(11)]]; bind(m, V3(0, 0, .035), (1, 0, 0), .09, 4, .009); return m
def fish1(): m = Mesh(); tube(m, [V3(0, 0, 0), V3(0, 0, -.05), V3(.006, 0, -.16), V3(0, 0, -.26), V3(0, 0, -.33)], [.03, .010, .036, .026, .006], 'reed', 'bark', 6, .9); return m
