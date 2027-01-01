"""python kits/kothringi-stone/ko_paint.py OUT [name ...]     Every sheet of the two Kothringi kits, from the library's painters in their colours."""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ko_base  # noqa: E402,F401
from sheets import cliff, cloth, embers, fibre, field, glass, goods, hung, leaf, masonry, metal, moss, plaster, root, strand, weave, wood  # noqa: E402
from sheets.field import N, blur, develop, ease, grain, mix, noise  # noqa: E402

S = masonry.Stone
GREY = dict(base=(188, 185, 173), pale=(226, 222, 210), joint=(124, 115, 95), others=(((164, 162, 152), .24), ((200, 190, 168), .22), ((148, 148, 140), .12), ((178, 168, 154), .12)))
FIELD = S(**{**GREY, "joint": (84, 73, 56)}, grain="rock_08", lay="slabs", slabs=225, flat=1.7, even=1, gap=.009, deep=.060, proud=.045, tilt=.055, rough=.008, corner=.016, crooked=.003, chips=.9, vary=.75, belly=.065, moss=.16, stain=.45, seed=61, depth=1.)
CRAG = S(lay="slabs", slabs=44, flat=1.35, even=0, deep=.055, proud=.045, tilt=.038, rough=.007, crooked=.010, seed=67)          # where living rock breaks: shape alone, never painted (lite/relief.py, sheet=False)
PLAIN = S(base=(176, 172, 160), pale=(216, 211, 198), joint=(176, 172, 160), grain="rock_08", lay="slabs", slabs=1, tool="peck", gap=.0, deep=.0, proud=.0, tilt=.0, rough=.0050, chips=.0, pits=.45, vary=.1, belly=.0, moss=.14, stain=.55, seed=62, depth=.85)
PAVE = S(base=(164, 160, 147), pale=(206, 202, 188), joint=(62, 56, 44), others=(((144, 143, 136), .3), ((178, 168, 146), .2)), grain="rock_05", lay="slabs", slabs=46, gap=.014, deep=.016, proud=.008, rough=.0026, corner=.06, crooked=.012, chips=.45, vary=.7, moss=.42, belly=.012, seed=63, depth=.9)


def beads():
    """Glass for beads: red, blue, gold and green in the four quarters."""
    t = [((176, 34, 26), 1.), ((34, 74, 168), 1.), ((222, 158, 44), 1.), ((40, 132, 84), 1.)]
    return glass.four({'rbgn'[i]: glass.Window(pattern="square", panes=(1, 1), tints=(c,), lead=tuple(int(v*.8) for v in c[0]), bar=.002, raised=.001, clear=.9, tilt=.1, lamp=(255, 236, 205), inside=1., even=1., dirt=.05, seed=i+3) for i, c in enumerate(t)})


def gems(r, k=.34):
    """Each quarter of the beads' sheet is one ball of glass seen from the front: dark at its rim, a deep middle, lit low where the light leaves it and a glint high where it comes in.
    A bead of one colour, or one that glows all over, reads as a paper dot."""
    r = r[0] if isinstance(r[0], tuple) else r
    n = r[0].shape[0]
    y, x = (np.mgrid[0:n, 0:n].astype("f4")+.5)/n
    u, v = (x*2 % 1-.5)/.16, (y*2 % 1-.5)/.16                # the bead's edge lies at 1: ko_stone.bead lays .16 of a sheet from its middle to its rim (half a quarter is .25)
    u, v = u/2, v/2
    d = np.hypot(u, v)
    lit = (.10+.55*np.exp(-((u-.12)**2+(v-.42)**2)/.16)+.22*(1-ease(d, .55, 1.)))
    glint = np.exp(-((u+.30)**2+(v+.40)**2)/.012)
    put = lambda a, w: (a*lit[..., None]*w+glint[..., None]*.8*w).clip(0, 1).astype("f4")
    return tuple(put(a, 1.) if i == 0 else put(a, k) if i > 3 and isinstance(a, np.ndarray) and a.ndim == 3 else a for i, a in enumerate(r))


# ---- carving: one metre cells, four across and four down the sheet, cut into the plain stone. 'cell' in ko_carve picks one.
CELLS = ("tri0", "tri1", "tri2", "hand", "wave0", "wave1", "band0", "band1", "ring0", "ring1", "harp", "beads", "leaf0", "leaf1", "wind", "spiral")


def _stroke(x, y, pts, w):
    """Depth of a groove cut along a line: 1 in its middle, 0 past its edge."""
    P = np.asarray(pts, "f4")
    d = np.full(x.shape, 9., "f4")
    for a, b in zip(P, P[1:]):
        e = b-a
        t = np.clip(((x-a[0])*e[0]+(y-a[1])*e[1])/max(e @ e, 1e-9), 0, 1)
        d = np.minimum(d, np.hypot(x-a[0]-t*e[0], y-a[1]-t*e[1]))
    return np.clip(1-d/w, 0, 1)


def _spiral(c, r0, r1, a0, turns, n=60):
    t = np.linspace(0, 1, n)
    a, r = a0+turns*math.tau*t, r0+(r1-r0)*t
    return np.stack([c[0]+r*np.cos(a), c[1]+r*np.sin(a)], 1)


def _drawing(k, x, y):
    """Lines of one cell, in a square from -1 to 1."""
    L, a = [], np.linspace(0, math.tau, 61)
    circle = lambda r, c=(0, 0): np.stack([c[0]+r*np.cos(a), c[1]+r*np.sin(a)], 1)
    if k.startswith("tri"):
        v = int(k[3])
        for i in range(3):
            q = i*math.tau/3+.52+v*.7
            c = (.40*math.cos(q), .40*math.sin(q))
            s = _spiral(c, .05, .30+.02*v, q+math.pi+v, 1.6+.3*v)
            L += [(s, .055), (np.array([s[-1], np.array([.12*math.cos(q+1.9), .12*math.sin(q+1.9)]), (0, 0)]), .055)]
        L += [(circle(.86), .05)]+([(circle(.95), .03)] if v else [])
    elif k == "hand":
        L += [(circle(.88), .045), (np.array([(-.26, -.5), (-.30, .02), (-.20, .16), (.2, .16), (.30, -.05), (.26, -.5), (-.26, -.5)]), .05)]
        for i, (fx, top) in enumerate(((-.21, .52), (-.07, .66), (.08, .64), (.21, .5))):
            L.append((np.array([(fx-.055, .15), (fx-.055, top), (fx+.055, top), (fx+.055, .15)]), .035))
        L.append((np.array([(.29, -.1), (.52, .12), (.56, .24), (.46, .26), (.26, .08)]), .04))
    elif k.startswith("wave"):
        for j in range(5):
            t = np.linspace(-1.05, 1.05, 60)
            L.append((np.stack([t, -.8+.4*j+.10*np.sin(t*math.pi*(2 if k[-1] == "0" else 3)+j)], 1), .05))
    elif k.startswith("band"):
        for s in (-.42, .42):
            L.append((np.array([(-1.1, s), (1.1, s)]), .05))
        for i in range(4):
            c = -.75+.5*i
            if k[-1] == "0":
                p = _spiral((c, 0), .04, .22, i*math.pi, 1.5)
                L += [(p, .045), (np.array([p[-1], (c+.25, -.16*(-1)**i)]), .04)]
            else:
                L += [(circle(.18, (c, 0)), .04), (circle(.06, (c, 0)), .05)]
    elif k.startswith("ring"):
        L += [(circle(r), .045) for r in ((.86, .62, .38, .14) if k[-1] == "0" else (.9, .8, .3))]
        if k[-1] == "1":
            L += [(np.array([(.32*math.cos(q), .32*math.sin(q)), (.78*math.cos(q), .78*math.sin(q))]), .045) for q in np.linspace(0, math.tau, 13)[:-1]]
    elif k == "harp":
        L += [(np.array([(-.6, -.75), (-.6, .3), (.0, .75), (.65, .55), (-.6, -.75)]), .06)]
        L += [(np.array([(-.6+.2*i, -.55+.22*i), (-.6+.2*i, .32+.12*i)]), .025) for i in range(1, 6)]
    elif k == "beads":
        L += [(np.array([(x0, .9), (x0, -.9)]), .02) for x0 in (-.6, -.2, .2, .6)]
        L += [(circle(.09, (x0, y0+.1*(i % 2))), .05) for i, x0 in enumerate((-.6, -.2, .2, .6)) for y0 in (-.7, -.35, 0, .35, .7)]
    elif k.startswith("leaf"):
        for q in np.linspace(0, math.tau, 7 if k[-1] == "0" else 6)[:-1]:
            d, n = np.array([math.cos(q), math.sin(q)]), np.array([-math.sin(q), math.cos(q)])
            t = np.linspace(0, 1, 16)[:, None]
            for s in (1, -1):
                L.append((d*(.1+.75*t)+n*s*.21*np.sin(t*math.pi), .04))
            L.append((np.array([d*.14, d*.7]), .025))
    elif k == "wind":
        for i in range(4):
            y0 = -.7+.42*i
            p = _spiral((.35-.2*(i % 2), y0+.13), .04, .20, -math.pi/2-1.5*math.tau, 1.5)
            L.append((np.concatenate([p, [(-1.05, y0-.07)]]), .045))
    else:
        L += [(_spiral((0, 0), .04, .85, 0, 4.2, 160), .06)]
    return L


def carving():
    look = masonry.of(PLAIN, moss=.05, rough=.0026, pits=.3, stain=.25, depth=.8)
    c, h, s, *_ = masonry.stone(look, 2048)
    k = N//4
    y, x = (np.mgrid[0:k, 0:k].astype("f4")+.5)/k*2-1
    cut = np.zeros((N, N), "f4")
    for i, name in enumerate(CELLS):
        r, q = divmod(i, 4)
        d = np.zeros((k, k), "f4")
        for pts, w in _drawing(name, x, y):
            d = np.maximum(d, ease(_stroke(x, -y, pts, w*2.), 0., .7))
        cut[r*k:(r+1)*k, q*k:(q+1)*k] = d
    keep = 1-.35*ease(noise(7, 3, 22), .1, 1.6)           # five hundred years of rain
    cut = blur(cut*keep, 1.4)
    h = h-.036*cut
    c = c*(1-.70*cut)[..., None]*(1+.16*np.clip(blur(cut, 9)-cut, 0, 1))[..., None]
    c = mix(c, np.array([.10, .13, .055], "f4"), .35*cut*ease(noise(8, 2, 14), .0, 1.4))
    return c.clip(0, 1), h, s


def rock():
    return cliff.face(cliff.Face(scans=(("marble_cliff_03", 1.), ("rock_face_03", .30)), ramp=((.15, .13, .10), (.40, .365, .29), (.62, .58, .48)), contrast=.8, deep=.05, beds=0, runs=.25, metres=6., depth=1., fine=.35, seed=65))


def moonclay():
    return plaster.plaster(plaster.Plaster(base=(226, 218, 200), under=(196, 180, 152), beneath='mud', flaked=.03, fallen=.0, runs=0., damp=0., seed=66))


CU = metal.Metal(base=(120, 78, 54), bright=(190, 132, 88), skin=(74, 58, 44), blows=0., dents=.4, drawn=.2, chased=.4, pits=.8, skinned=.6, rub=.45, green=.95, greencolour=(84, 150, 122), gloss=.7, seed=7)
FE = metal.Metal(base=(58, 48, 42), bright=(120, 104, 90), skin=(40, 30, 24), rust=.55, seed=8)
CLOTH_LOOK = cloth.Cloth(cells=dict(red=((158, 44, 34), (214, 168, 84), "dagged:band"), blue=((44, 74, 122), (206, 178, 120), "fringe:step"), yellow=((206, 156, 58), (138, 48, 36), "scallop:stripe"), hide=((122, 96, 68), (84, 62, 44), "hide")), fade=.35, dirt=.4, folds=.6, seed=74)
MAKE = {
    "KoField": lambda: masonry.stone(FIELD), "KoStone": lambda: masonry.stone(PLAIN), "KoPave": lambda: masonry.stone(PAVE), "KoRock": rock, "KoCarve": carving,
    "KoMetal": lambda: metal.pair(CU, FE), "KoBead": lambda: gems(beads()),
    "KoFibre": lambda: straw(THATCH), "KoReed": lambda: straw(FRESH),
    "KoWood": lambda: wood.timber(wood.Wood(base=(98, 76, 56), grey=.42, wear=.5, checks=.75, tool="hewn", seed=73), n=2048),
    "KoWeave": lambda: weave.weave(weave.Weave(seed=7)), "KoRoot": lambda: root.strand(),
    "KoCloth": lambda: cloth.cloth(CLOTH_LOOK),
    "KoGoods": lambda: goods.goods(goods.Goods(wares=(goods.Ware(base=(96, 124, 118), belt=(58, 84, 92), line=(214, 200, 162), foot=(134, 108, 84)), goods.Ware(base=(168, 92, 58), belt=(196, 146, 66), line=(74, 48, 40), foot=(134, 96, 70))), heaps=("greens", "roots", "rice"), seed=75)),
    "KoClay": moonclay}
THATCH = fibre.Fibre(straw=(172, 154, 116), cane=(140, 122, 90), rope=(128, 114, 88), dark=(66, 56, 42), age=.6, wet=.25, seed=71)
FRESH = fibre.Fibre(straw=(178, 146, 88), cane=(156, 122, 72), rope=(150, 126, 88), dye=(150, 52, 38), weave="lozenge", age=.22, wet=.08, seed=72)


def straw(look):
    c, h, s, metres, al = fibre.sheet(look, 2048)
    c, h, s, al = strand.shag(c, h, s, al, look.straw, hem=strand.FINE)
    return c, h, s, metres, al


GREEN = leaf.Leaf(low=(38, 56, 24), high=(112, 134, 58), stem=(88, 74, 52), bloom=(214, 168, 78), tip=(150, 128, 70), broad=1.4, full=1.15, dry=.12, flowers=.2, plants=leaf.CLIMBER+("broad", "fern", "ivy", "curtain"), size=1.25, seed=74)


def daylight(n=512):
    """What stands behind a window or the eye of a roof, seen from a dim room: pale haze over blurred leaves. It gives light and has no edge in it."""
    y = 1-(np.mgrid[0:n, 0:n][0].astype("f4")+.5)/n
    a, b = (noise(k, 2, hi, 1.4, shape=(n, n)) for k, hi in ((5, 9), (6, 24)))
    c = mix(np.array([.40, .47, .42], "f4"), np.array([.07, .13, .045], "f4"), ease(.66-y+.34*a, .0, .5))
    c = c*(1+.16*b)[..., None]
    c = np.stack([blur(c[..., i], 5) for i in range(3)], -1).clip(0, 1)
    z = np.zeros((n, n), "f4")
    return c, z, z, 1., c*.5


def lamplight(n=256):
    """What stands behind a window at dusk, seen from outside: a lit room's warm wall, brighter low down where the lamp is, a bar of shadow across it."""
    y, x = (np.mgrid[0:n, 0:n].astype("f4")+.5)/n
    b = noise(8, 2, 7, 1.5, shape=(n, n))
    k = np.exp(-(((x-.42)/.42)**2+((y-.62)/.45)**2))*(1+.12*b)
    c = mix(np.array([.20, .075, .018], "f4"), np.array([1., .56, .18], "f4"), k.clip(0, 1))
    c = c*(1-.55*(np.abs(x-.5) < .02))[..., None]
    z = np.zeros((n, n), "f4")
    return c.clip(0, 1), z, z, 1., (c*.95).clip(0, 1)


MAKE["KoUnder"] = lambda: strand.wattle(strand.Strand(straw=(168, 138, 86), seed=4))
MAKE["KoMoss"] = lambda: moss.moss()
MAKE["KoHung"] = lambda: hung.hung(hung.Hung())
MAKE["KoEmber"] = embers.embers
MAKE["KoLamp"] = lamplight
MAKE["KoDay"] = daylight
MAKE["KoMoon"] = lambda: masonry.stone(masonry.of(PLAIN, base=(206, 212, 212), joint=(206, 212, 212), pale=(240, 244, 244), rough=.0014, pits=.2, stain=.16, moss=.03, grain="rock_05", depth=.2, seed=75))
MAKE["KoLeaf"] = lambda: leaf.leaf(GREEN, n=2048)
CARVED = ("KoCaptain", "KoFigures", "KoGuard")
MAKE.update({k: None for k in CARVED})
METRES = {"KoEmber": 1., "KoLamp": 1., "KoMoon": 4., "KoDay": 1., "KoLeaf": 2., "KoField": 4., "KoStone": 4., "KoPave": 4., "KoRock": 6., "KoCarve": 4., "KoClay": 4., "KoMetal": 2., "KoFibre": 2., "KoReed": 2., "KoWood": 2., "KoWeave": 2., "KoRoot": 2., "KoUnder": 2.}


def carved(out, k):
    """A sheet that ko_sculpt.py has cut: its two pictures laid beside the painted ones."""
    from PIL import Image
    made, p = Path(__file__).resolve().parent/"made", Path(out)
    im = Image.open(made/f"{k}_d.jpg").convert("RGB")
    for n in (f"{k}.png", f"{k}_d.png"):
        im.save(p/n)
    n_ = np.asarray(Image.open(made/f"{k}_n.jpg").convert("RGB"))
    Image.fromarray(np.dstack([n_, np.full(n_.shape[:2], 60, "u1")])).save(p/f"{k}_n.png")
    return k


def one(out, k):
    if k in CARVED:
        return carved(out, k)
    r = MAKE[k]()
    r = r[0] if isinstance(r, tuple) and isinstance(r[0], tuple) else r
    a = g = None
    if k in ("KoFibre", "KoReed", "KoCloth", "KoLeaf", "KoWeave", "KoHung", "KoUnder", "KoMoss"):
        a = next((x for x in r[3:] if isinstance(x, np.ndarray) and x.ndim == 2), None)
    if k in ("KoBead", "KoDay", "KoLamp", "KoEmber"):
        g = next(x for x in r[3:] if isinstance(x, np.ndarray) and x.ndim == 3)
    field.save(out, k, *r[:3], METRES.get(k, 1.), alpha=a, glow=g)
    p = Path(out)
    (p/f"{k}.png").write_bytes((p/f"{k}_d.png").read_bytes())
    return k


def main(argv):
    from concurrent.futures import ProcessPoolExecutor
    out, *want = argv
    Path(out).mkdir(parents=True, exist_ok=True)
    todo = [k for k in MAKE if k in want or (not want and not (Path(out)/f"{k}.png").exists())]
    with ProcessPoolExecutor(3) as ex:
        for f in [(k, ex.submit(one, out, k)) for k in todo]:
            try:
                print("painted", f[1].result(), flush=True)
            except Exception as e:
                print("FAILED", f[0], repr(e)[:300], flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
