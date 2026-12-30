"""The sheets of Velothi stone. python kits/velothi-stone/vs_sheets.py OUT [name ...]     Four at once.

Black basalt laid in long low courses; a smooth carved trim whose bands carry the household's marks (scallop, web, ship, names); cast bronze gone green;
grey plank; red silk; funeral ash; old spider silk; strider shell; netch hide with its own light; red lamp glass.
"""
import math
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import distance_transform_edt

CORE = Path(__file__).resolve().parents[1]/"core"
if str(CORE) not in sys.path:
    sys.path.insert(0, str(CORE))
from sheets import cloth, fibre, field, glass, masonry, metal, wood  # noqa: E402

n_ = field.noise
f4 = lambda *c: np.array(c, "f4")
WALL = masonry.Stone(base=(50, 47, 51), pale=(104, 98, 96), joint=(17, 16, 16), others=(((43, 43, 50), .28), ((58, 51, 49), .16)), grain="dark_rock", high=(.20, .42), long=(.55, 1.45), gap=.011, deep=.017,
                     tool="comb", tooled=.35, chips=.75, split=.2, belly=.006, stain=.5, runs=.35, moss=.10, mosscolour=(84, 82, 46), vary=.45, shine=.22, seed=11)
FLOOR = masonry.Stone(base=(60, 56, 58), pale=(112, 104, 98), joint=(28, 25, 24), others=(((50, 49, 55), .25),), grain="dark_rock", high=(.55, .85), long=(.60, 1.35), split=.25, gap=.012, deep=.012, chips=.6, worn=.45, tool="none", vary=.6, stain=.5, shine=.22, seed=12)
CLOTHS = cloth.Cloth(cells=dict(red=((122, 26, 24), (176, 132, 70), "tongue:rich"), dark=((58, 30, 34), (134, 92, 54), "dagged:band"), ash=((132, 122, 112), (92, 36, 32), "fringe:step"), hide=((150, 104, 62), (96, 60, 36), "hide")), fade=.4, dirt=.5, folds=.7, seed=5)
FIBRE = fibre.Fibre(straw=(150, 130, 98), cane=(128, 104, 74), rope=(140, 120, 90), dark=(48, 38, 30), dye=(112, 34, 30), age=.4, weave="lozenge", seed=6)
PLANK = wood.Wood(base=(98, 84, 72), grey=.65, wear=.5, checks=.8, tool="adze", seed=7)
PANEL = wood.Wood(base=(70, 40, 30), grey=.05, smoke=.35, wear=.4, checks=.5, tool="planed", seed=8)
BRONZE = metal.of(metal.BRONZE, base=(74, 58, 40), bright=(170, 138, 90), skin=(40, 33, 26), green=.62, greencolour=(74, 116, 100), pits=.35, seed=4)
IRON = metal.of(metal.IRON, rust=.4, seed=4)
LAMP = glass.Window(pattern="scale", panes=(6, 6), tints=(((150, 28, 20), .7), ((190, 60, 26), .3)), lead=(52, 40, 28), bar=.012, raised=.008, clear=.8, lamp=(255, 92, 48), inside=.75, even=.5, dirt=.25, seed=3)

# the carved sheet: 2 m square, rows from its top. metres each
TRIM = dict(scallop=.36, web=.40, names=.28, ship=.40, rib=.24, plain=.32)      # what stands over them is a border
TRIM_M = 2.


def trim_rows():
    out, y = {}, 0.
    for k, h in TRIM.items():
        out[k] = (y/TRIM_M+.002, (y+h)/TRIM_M-.002)
        y += h
    return out


def carved(N=2048):
    """Raised and sunk work drawn as lines and carved by distance, on rubbed basalt."""
    S = N/TRIM_M
    up = Image.new("L", (N, N), 0)
    dn = Image.new("L", (N, N), 0)
    U, D = ImageDraw.Draw(up), ImageDraw.Draw(dn)
    R = {k: (a*N, b*N) for k, (a, b) in trim_rows().items()}
    r = np.random.default_rng(3)
    def rim(y0, y1, w=.022):
        for y in (y0+w*S*.6, y1-w*S*.6):
            U.line([(0, y), (N, y)], fill=255, width=int(w*S))
    def lines(d, pts, w):
        for o in (-N, 0, N):
            d.line([(x+o, y) for x, y in pts], fill=255, width=max(1, int(w*S)), joint="curve")
    # shells side by side, each with five ribs
    y0, y1 = R["scallop"]
    k = 8
    for i in range(k):
        cx, w = (i+.5)*N/k, N/k
        for o in (-N, 0, N):
            U.pieslice((cx+o-w*.47, y0+.03*S, cx+o+w*.47, y0+.03*S+2*(y1-y0-.05*S)), 180, 360, fill=255)
        for a in np.linspace(math.pi*.14, math.pi*.86, 6):
            lines(D, [(cx+w*.05*math.cos(a), y1-.03*S), (cx+w*.47*math.cos(a), y1-.02*S-(y1-y0-.05*S)*math.sin(a)*.98)], .012)
    U.rectangle((0, y1-.045*S, N, y1-.005*S), fill=255)
    # the web of Mephala: threads from a hub, hung one to the next
    y0, y1 = R["web"]
    rim(y0, y1)
    for i in range(5):
        cx, cy, h = (i+.5)*N/5, (y0+y1)/2, (y1-y0)/2-.03*S
        w = N/10
        A = np.arange(8)*math.tau/8+math.pi/8
        P = lambda a, q: (cx+w*.97*q*math.cos(a)/max(abs(math.cos(a)), abs(math.sin(a)))*.98, cy+h*.95*q*math.sin(a)/max(abs(math.cos(a)), abs(math.sin(a))))
        for a in A:
            lines(U, [(cx, cy), P(a, 1.)], .010)
        for q in (.28, .52, .78, 1.):
            for a, b in zip(A, np.roll(A, -1)):
                p0, p1 = P(a, q), P(b, q)
                m = ((p0[0]+p1[0])/2*.86+cx*.14, (p0[1]+p1[1])/2*.86+cy*.14)
                lines(U, [p0, ((p0[0]+2*m[0])/3, (p0[1]+2*m[1])/3), ((p1[0]+2*m[0])/3, (p1[1]+2*m[1])/3), p1], .008)
        U.ellipse((cx-.028*S, cy-.036*S, cx+.028*S, cy+.036*S), fill=255)
        for s in (-1, 1):                                   # the spider's eight legs, four a side
            for j in range(4):
                lines(U, [(cx, cy), (cx+s*.05*S, cy+(-.05+.03*j)*S), (cx+s*.085*S, cy+(-.03+.034*j)*S)], .007)
    # names cut one under another in the household's own strokes
    y0, y1 = R["names"]
    x = .02*S
    rim(y0, y1, .014)
    while x < N-.04*S:
        w = r.uniform(.030, .060)*S
        for row in (0, 1):
            c, h = y0+(.075+.115*row)*S, .085*S
            kind = r.integers(0, 5)
            W = int(.009*S)
            if kind == 0:                                   # a hook over a dot
                D.arc((x, c, x+w*.85, c+h*.9), 170, 400, fill=255, width=W)
                D.ellipse((x+w*.3, c+h*.62, x+w*.55, c+h*.62+w*.25), fill=255)
            elif kind == 1:                                 # an open eye
                D.arc((x, c, x+w*.85, c+h), 40, 330, fill=255, width=W)
                D.ellipse((x+w*.28, c+h*.38, x+w*.55, c+h*.38+w*.27), fill=255)
            elif kind == 2:                                 # two horns
                D.arc((x-w*.1, c-h*.3, x+w*.45, c+h*.9), 0, 95, fill=255, width=W)
                D.arc((x+w*.35, c-h*.3, x+w*.9, c+h*.9), 85, 180, fill=255, width=W)
            elif kind == 3:                                 # a tail that turns back under itself
                D.arc((x, c, x+w*.8, c+h*.6), 180, 450, fill=255, width=W)
                D.arc((x, c+h*.5, x+w*.8, c+h), 0, 200, fill=255, width=W)
            else:                                           # a bow with its drop
                D.arc((x, c+h*.1, x+w*.8, c+h*1.1), 190, 350, fill=255, width=W)
                D.ellipse((x+w*.28, c+h*.55, x+w*.55, c+h*.95), fill=255)
        x += w+.012*S
    # the laden ships that brought the ash
    y0, y1 = R["ship"]
    rim(y0, y1)
    for i in range(3):
        cx, b, w = (i+.5)*N/3, y1-.10*S, .22*S
        hull = [(cx-w, b-.10*S), (cx-w*.72, b-.03*S), (cx+w*.70, b-.03*S), (cx+w*1.02, b-.14*S), (cx+w*.55, b+.05*S), (cx-w*.5, b+.05*S)]
        for o in (-N, 0, N):
            U.polygon([(p+o, q) for p, q in hull], fill=255)
            U.pieslice((cx+o-.15*S, y0+.035*S, cx+o+.13*S, y0+.40*S), 200, 340, fill=255)
        lines(U, [(cx-.01*S, y0+.05*S), (cx-.01*S, b)], .014)
        for j in range(5):
            U.ellipse((cx+(-.13+.06*j)*S, b-.075*S, cx+(-.085+.06*j)*S, b-.022*S), fill=255)
        for q in range(3):
            X = np.linspace(cx-N/6, cx+N/6, 40)
            lines(D, [(a, b+(.055+.0)*S+q*.014*S+.006*S*math.sin((a-cx)/N*math.tau*9+q)) for a in X], .005)
    # long hollows, for the claws and the ribs
    y0, y1 = R["rib"]
    for t in (.2, .5, .8):
        lines(D, [(0, y0+(y1-y0)*t), (N, y0+(y1-y0)*t)], .040)
    up, dn = (np.asarray(v, "f4")/255 for v in (up, dn))
    px = 1/S
    lift = np.clip(distance_transform_edt(up > .5)*px/.014, 0, 1)**.6
    cut = np.clip(distance_transform_edt(dn > .5)*px/.010, 0, 1)**.7
    L, G = field.grain("dark_rock")
    L, G = (np.asarray(Image.fromarray(np.asarray(v, "f4")).resize((N, N), 3), "f4") for v in (L, G))
    big = n_(31, 2, 12, 1.4, shape=(N, N))
    h = .012*lift-.010*cut+.0016*G+.0012*big
    base = f4(.050, .047, .052)
    C = base*np.clip(L, .5, 1.7)[..., None]**.8*(1+.14*big)[..., None]
    edge = np.clip(field.cavity(h, 9), -1, 1)
    C = field.mix(C, f4(.155, .140, .130), np.clip(edge, 0, 1)*.55)
    C = field.mix(C, f4(.014, .013, .013), np.clip(-edge, 0, 1)*.75)
    green = field.ease(n_(37, 3, 30, 1.2, shape=(N, N))-.8*edge, 1.4, 2.4)
    C = field.mix(C, f4(.075, .070, .030), green*.45)
    for y in np.cumsum([0., *TRIM.values()]):               # a joint every metre or so: it is cut from blocks
        pass
    x = np.arange(N)/N*2
    J = np.minimum(np.abs((x*1.0) % 1.-.5), 1)*1.
    j = np.exp(-(J/.0045)**2)[None]
    h, C = h-.008*j, C*(1-.7*j)[..., None]
    return (*field.develop(C.clip(0, 1).astype("f4"), h.astype("f4"), np.full((N, N), .20, "f4")+.10*np.clip(edge, 0, 1), TRIM_M, "stone", .9), TRIM_M, None, None)


def ash(n=1024):
    """Funeral ash: finer than sand, blown in small ripples, with flakes of bone and char. White here; the model's own colour says ash, sand or silt."""
    k = lambda s, *a, **q: n_(s, *a, shape=(n, n), **q)
    warp = k(41, 2, 8, 1.4)
    y = np.arange(n)[:, None]/n
    rip = np.sin((y*19+.38*warp+.10*k(42, 8, 30, 1.))*math.tau)
    amp = field.ease(k(43, 2, 7, 1.3), -.9, 1.0)
    fine = k(44, 90, 480, .3)
    h = .0032*rip*amp+.0022*k(45, 8, 60, 1.)+.0005*fine
    C = f4(.33, .32, .31)*(1+.09*rip*amp+.10*warp+.07*fine)[..., None]
    fl = k(46, 120, 400, .2)
    C = field.mix(C, f4(.60, .57, .52), field.ease(fl, 2.5, 2.9))
    C = field.mix(C, f4(.05, .045, .04), field.ease(-fl, 2.4, 2.8))
    return (*field.develop(C.clip(0, 1).astype("f4"), h.astype("f4"), np.full((n, n), .06, "f4"), 2.5, "plaster", .8), 2.5, None, None)


def silk(n=1024):
    """Old silk of the great spiders: sheets of crossed threads with torn holes, dust in them. Two rows: a thick sheet that hides, and a thin torn one."""
    g = np.random.default_rng(9)
    S = 2
    im = Image.new("L", (n*S, n*S), 0)
    d = ImageDraw.Draw(im)
    def thread(x0, y0, x1, y1, w, v):
        q = np.linspace(0, 1, 14)
        s = g.uniform(-.03, .06)*n*S
        P = [((x0+(x1-x0)*t), (y0+(y1-y0)*t)+s*math.sin(math.pi*t)) for t in q]
        for o in (-n*S, 0, n*S):
            d.line([(a+o, b) for a, b in P], fill=v, width=w)
    for i in range(900):
        x, y = g.uniform(0, n*S), g.uniform(0, n*S)
        a, L = g.normal(math.pi/2, .55), g.uniform(.10, .55)*n*S
        thread(x, y, x+L*math.cos(a), y+L*math.sin(a), int(g.choice([1, 1, 2, 3])), int(g.uniform(110, 250)))
    for i in range(260):
        x, y = g.uniform(0, n*S), g.uniform(0, n*S)
        L = g.uniform(.15, .5)*n*S
        thread(x, y, x+L, y+g.uniform(-.12, .12)*n*S, 1, int(g.uniform(90, 200)))
    T = np.asarray(im.resize((n, n), Image.BOX), "f4")/255
    k = lambda s, *a, **q: n_(s, *a, shape=(n, n), **q)
    felt = field.ease(k(51, 2, 14, 1.2, stretch=.5)+.4*k(52, 14, 80, .8), -1.0, .6)
    y = np.arange(n)[:, None]/n
    thick = y < .5
    a = np.where(thick, np.clip(.9*felt+T*.9, 0, 1), np.clip(.75*field.ease(k(53, 2, 12, 1.2, stretch=.5), .1, 1.5)+T, 0, 1))
    foot = np.where(thick, y/.5, (y-.5)/.5)
    rag = foot+.10*k(54, 3, 40, .9, stretch=9.)[n//2:n//2+1]
    a = np.where(rag > .90, a*np.clip((1.02-rag)/.12, 0, 1), a)
    dust = field.ease(k(55, 2, 20, 1.1), -.6, 1.4)
    C = field.mix(f4(.40, .39, .37)*np.ones((n, n, 3), "f4"), f4(.17, .155, .135), .65*dust)*(.72+.45*T)[..., None]
    h = .004*T+.003*felt
    A = np.where(a > .34, np.clip(a*1.6, .55, 1.), a*.6).astype("f4")
    return C.clip(0, 1).astype("f4"), h.astype("f4"), np.full((n, n), .16, "f4"), 3., A, None


def shell(n=1024):
    """The plate of a silt strider: brown horn in growth lines, scarred, pale at the rims, dull inside."""
    k = lambda s, *a, **q: n_(s, *a, shape=(n, n), **q)
    y = np.arange(n)[:, None]/n
    w = k(61, 2, 7, 1.5)
    ring = np.sin((y*13+.16*w)*math.tau)
    sharp = np.exp(-((ring-1)/.18)**2)
    fine = k(62, 30, 300, .6, stretch=.35)
    pock = field.ease(k(63, 25, 90, .4), 1.7, 2.2)
    h = .006*ring+.0014*fine-.004*pock+.003*w
    C = f4(.150, .092, .055)*(1+.22*w+.16*fine)[..., None]
    C = field.mix(C, f4(.33, .24, .15), .55*sharp)
    C = field.mix(C, f4(.035, .025, .022), .55*np.clip(-ring, 0, 1)+.4*pock)
    return (*field.develop(C.clip(0, 1).astype("f4"), h.astype("f4"), np.clip(.28+.10*ring, .05, .6).astype("f4"), 2., "wood", .9), 2., None, None)


def hide(n=1024):
    """Netch hide, scraped thin and sewn: amber where the light comes through, dark at the seams and in the veins. It carries its own light, as a lantern's paper does."""
    k = lambda s, *a, **q: n_(s, *a, shape=(n, n), **q)
    x, y = np.arange(n)[None]/n, np.arange(n)[:, None]/n
    w = k(71, 2, 9, 1.4)
    v = np.abs(k(72, 3, 26, 1.1))                           # veins lie where a slow noise crosses zero
    v2 = np.abs(k(73, 8, 60, 1.0))
    vein = np.exp(-(v/.055)**2)*.8+np.exp(-(v2/.05)**2)*.35
    patch = np.floor(y*3+.12*np.sin(x*math.tau))
    off = (patch*.37) % 1
    sx = np.abs(((x*2+off+.03*w) % 1)-.5)/2
    sy = np.abs(((y*3+.12*np.sin(x*math.tau)+.02*w) % 1)-.5)/3
    seam = np.maximum(np.exp(-(sx/.006)**2), np.exp(-(sy/.006)**2))
    st = np.maximum(np.exp(-(sx/.016)**2)*(np.sin(y*math.tau*70) > .3), np.exp(-(sy/.016)**2)*(np.sin(x*math.tau*70) > .3))
    tone = (np.sin(patch*7+np.floor(x*2+off)*3)*.5)
    thin = np.clip(.62+.16*w+.10*tone-.42*vein-.75*seam-.25*st, .03, 1)
    C = field.mix(f4(.115, .052, .022)*np.ones((n, n, 3), "f4"), f4(.46, .26, .115), thin)
    h = .004*seam+.0025*st+.002*vein+.0012*k(74, 40, 300, .5)+.004*w
    g = f4(1., .52, .17)*(thin**1.5)[..., None]*.9
    return (*field.develop(C.clip(0, 1).astype("f4"), h.astype("f4"), np.full((n, n), .22, "f4"), 3., "plaster", .8), 3., None, g.astype("f4"))


def whole(q):
    q = tuple(q)
    return (*q, None, None) if len(q) == 4 else (*q, None)


ALL = dict(
    VsWall=lambda: whole(masonry.stone(WALL)), VsFloor=lambda: whole(masonry.stone(FLOOR)), VsTrim=carved,
    VsMetal=lambda: whole(metal.pair(BRONZE, IRON)), VsPlank=lambda: whole(wood.timber(PLANK)), VsPanel=lambda: whole(wood.timber(PANEL)),
    VsCloth=lambda: whole(cloth.cloth(CLOTHS)), VsFibre=lambda: whole(fibre.sheet(FIBRE)), VsAsh=ash, VsSilk=silk, VsShell=shell, VsHide=hide,
    VsLamp=lambda: (lambda c, h, s, m, g: (c, h, s, m, None, g))(*glass.window(LAMP)))


def one(a):
    k, out = a
    c, h, s, m, al, g = ALL[k]()
    field.save(out, k, c, h, s, m, alpha=al, glow=g)
    (Path(out)/f"{k}.png").write_bytes((Path(out)/f"{k}_d.png").read_bytes())
    return k, m, c.shape[0], float(np.mean(c)**(1/2.2)*255)


def main(out, want=()):
    Path(out).mkdir(parents=True, exist_ok=True)
    todo = [k for k in ALL if k in want or not want and not (Path(out)/f"{k}_d.png").exists()]
    with ProcessPoolExecutor(3) as ex:
        for q in ex.map(one, [(k, str(out)) for k in todo]):
            print("painted", *q, flush=True)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:])
