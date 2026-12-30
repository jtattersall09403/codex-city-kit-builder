"""The hall of raised swords: pairs of curved stone blades that meet overhead the whole length of a paved way, and at its end the knights' long barracks,
barred from outside in the year of the Flu. Behind the barracks' end wall is their captain's tomb. Kothringi."""
import math

import numpy as np

import ko_deep as Q
import ko_gear as G
import ko_metal as T
import ko_stone as K
from ko_base import COPPER, FIELD, IRON, PAVE, ROCK, STONE, TIMBER, Mesh, arch, box, craft, cuboid, heap, skin, stones, tone, wave
from site_ import D, Scene, Space, piece

STEP, HALF, H = 5.2, 5.4, 10.5
N = 5
BY = 13.5                                                # the barracks' front
L, W, WALL = 15.6, 5.6, 1.9


def ground(x, y):
    n = .16*wave(np.stack([x, y, 0*x], -1), 6., 9)
    on = np.clip((np.abs(x)-HALF-1.2)/3, 0, 1)
    end = np.clip((np.abs(y-3)-22)/6, 0, 1)
    k = np.maximum(on, end)
    return .9+(n-.75*np.clip((np.hypot(x*.9, (y-2)*.7)-15)/14, 0, 1))*k


def paving():
    m = Mesh()
    f = lambda x, y: np.stack([x, y, .03*wave(np.stack([x, y, 0*x], -1), 1.6, 4)*0+.02+0*x], -1)
    skin(m, PAVE, box(-2.7, -2.6, 2.7, 2.6), f, 1.3, tint=lambda P, s, z: .86+.12*wave(P, 1.9, 2))
    g = np.random.default_rng(2)
    C = [cuboid((s*2.86, -2.6+5.2*(i+.5)/6, -.2), (.34, .84, .30), 0) for s in (-1, 1) for i in range(6)]
    stones(m, C, STONE, tone(g, len(C), .7, .95), .04, .015, g, skip=(0,))
    m.solid((0, 0, -.18), (5.9, 5.2, .4))
    return m


def ridge():
    """One length of the stone ridge along the tips, with strips of old copper hung under it."""
    m, g = Mesh(), np.random.default_rng(6)
    C = [cuboid((0, -STEP/2+STEP*(i+.5)/4, -.26), (.62, STEP/4-.02, .52), 0, top=.7) for i in range(4)]
    stones(m, C, STONE, tone(g, 4, .8, 1.), .05, .012, g)
    for i in range(6):
        y = -STEP/2+STEP*(i+.5)/6
        craft.member(m, (0, y, -.24), (g.uniform(-.05, .05), y, -1.2-g.uniform(0, .9)), .13, .012, COPPER, "strap", up=(1, 0, 0), arris=0)
    m.add(T.cluster(6, 1.7, .2, 4), (0, 0, -.24))
    m.solid((0, 0, 0), (.6, STEP, .5))
    return m


def shell(inside):
    """The barracks: a long low hall under one round vault, its outer roof of lapped slabs."""
    m = Mesh()
    if inside:
        path = Q.line((0, 0, 0), (0, L, 0))
        holes = [dict(side=s, s=y, w=.6, h=.75, z=1.0, kind="window", depth=.7) for s in "lr" for y in (3.2, 8.0, 12.8)]
        m.add(Q.gallery(path, W, WALL, holes, rib=5.2, seed=8, moss=.03, rough=.04)[0])
        return m
    R = W/2+.8
    for s in (-1, 1):
        w = K.wall(L, WALL+.5, .8, [dict(x=x, w=.6, h=.75, z=1.0) for x in (-4.6, .2, 5.0)], seed=5+s, side="out", moss=.4, cap=False, ends=False)
        m.add(w, (s*(R-.4), L/2, 0), s*math.pi/2)
    A = np.linspace(0, math.pi, 13)
    g = np.random.default_rng(3)
    C = []
    for i, (a, b) in enumerate(zip(A, A[1:])):
        am = (a+b)/2
        n = 11
        for j in range(n):
            y = L*(j+.5+(.5 if i % 2 else 0)*0)/n
            q = R*1.02+.05*(j % 2)
            c = np.array([-q*math.cos(am), y, WALL+.35+q*.86*math.sin(am)])
            tx, nx = np.array([math.sin(am), 0, .86*math.cos(am)]), np.array([-.86*math.cos(am), 0, math.sin(am)])
            M = np.stack([tx/np.linalg.norm(tx), [0, 1, 0], nx/np.linalg.norm(nx)], 1)
            k = cuboid((0, 0, -.06), (2*R*math.sin((b-a)/2)*1.22, L/n*1.04, .16), 0)
            C.append(k @ M.T+c)
        m.hull([(-R*math.cos(v)*o, y, WALL+.35+R*.86*math.sin(v)*o) for v in (a, b) for y in (0, L) for o in (1., .85)])
    vault = lambda y, v: np.stack([-R*np.cos(v), y, WALL+.35+R*.86*np.sin(v)], -1)          # the vault the slabs lie on, and the gable at its far end
    skin(m, STONE, box(0, 0, L, math.pi), vault, xs=np.linspace(0, L, 5), zs=A, col=.45)
    m.add(K.wall(2*R, WALL+.35+R*.86, .5, top=lambda x: WALL+.30+.86*np.sqrt(np.maximum(R*R-np.asarray(x)**2, 0)), seed=9, side="out", moss=.45, cap=False, ends=False), (0, L-.2, 0), math.pi)
    col = tone(g, len(C), .62, .92)*(1-.25*np.clip(wave(np.array([c.mean(0) for c in C]), 2.2, 4), 0, 1)[:, None]*np.array([.7, .3, 1.]))
    stones(m, C, STONE, col, .04, .03, g, skip=(0,))
    return m


def front():
    m = K.wall(W+3.4, 6.2, 1., [dict(x=0, w=1.5, h=2.5)], top=lambda x: np.maximum(2.6, 6.2-np.floor((np.abs(np.asarray(x))/.6)**1.25)*.42), seed=15, moss=.4)
    for x, z, c, s in ((-1.55, 3.6, "wind", 1.1), (0, 4.5, "wave1", 1.3), (1.55, 3.6, "wind", 1.1), (-2.6, 1.6, "tri0", .9), (2.6, 1.6, "tri2", .9)):
        K.disc_cut(m, (x, -.60, z), (0, -1, 0), s, c)
    for s in (-1, 1):                                     # the brackets for a bar, on the outside
        for p, q in (((s*1.0, -.55, 1.18), (s*1.0, -.86, 1.18)), ((s*1.0, -.86, 1.14), (s*1.0, -.86, 1.42))):
            craft.member(m, p, q, .09, .07, IRON, "bar", arris=.006)
    return m


def models():
    piece("Paving", paving)
    piece("Blade", lambda: K.blade(H, HALF-.12, 1.75, .8, 1))
    piece("Blade2", lambda: K.blade(H, HALF-.12, 1.75, .8, 5))
    piece("BladeBroken", lambda: K.blade(H, HALF-.12, 1.75, .8, 3, upto=.46))
    piece("Ridge", ridge)
    piece("BladeTip", fallen)
    piece("KnightsFront", front, big=True)
    piece("KnightsRoof", lambda: shell(False), big=True)
    piece("KnightsIn", lambda: shell(True), big=True)
    piece("KnightsEnds", ends)
    piece("DoorOld", lambda: K.leaf(1.5, 2.48, seed=4))
    piece("Bar", bar)
    piece("Bunk0", lambda: G.bunk(seed=0)); piece("Bunk1", lambda: G.bunk(seed=1)); piece("Bunk2", lambda: G.bunk(seed=2, head=-1))
    piece("Rack", lambda: G.rack(1.7))
    piece("HearthPot", lambda: G.hearth(.7, 3, True))
    piece("TombDome", lambda: K.drum(2.9, 1.7, .5, holes=[dict(a=-90, w=1.2, h=2.05), dict(a=90, w=2.6, h=1.6, square=True, frame=False)][:1], top=lambda a: np.where(np.abs((np.asarray(a)+90+180) % 360-180) < 16, 2.1, 1.7), side="in", seed=9, moss=.03).add(K.corbel(2.9, 1.7, 2.5, 7, side="in", seed=3)).add(K.disc(Mesh(), 3.1, 0, seed=4)), big=True)
    piece("TombDoor", lambda: tombdoor())
    piece("BierShut", lambda: G.bier(seed=2, lid="shut"))
    piece("Cairn4", lambda: K.cairn(1.7, "hive", 4, 26, True, .46))
    piece("ShelfC2", lambda: G.curved_shelf(2.9, -32, 32, (.8, 1.3)))
    piece("Rubble", lambda: (lambda m: (heap(m, (0, 0, 0), 1.7, .5, 26, np.random.default_rng(3), (.2, .6)), m)[1])(Mesh()))
    piece("Lamp2", lambda: T.lamp(2, .8)[0])


def fallen():
    m = Mesh()
    b = K.blade(H*.56, 1.4, 1.2, .55, 7)
    for mat, rows in b.parts.items():
        for P, UV, C, Nn in rows:
            R = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0.]])
            m._put(mat, P @ R.T+[0, 0, .3], UV, C, Nn @ R.T)
    m.hull([(x, y, z) for x in (-.6, 1.6) for y in (0, H*.5) for z in (0, .6)])
    return m


def ends():
    """The two end walls of the hall's inside: the door scored with marks, and the captain's door of stone."""
    m = Mesh()
    top = lambda x: WALL+np.sqrt(np.maximum((W/2+.1)**2-np.asarray(x)**2, .01))
    m.add(K.wall(W+.1, 4.8, .5, [dict(x=0, w=1.5, h=2.5)], top=top, seed=5, side="out", moss=.02, cap=False, ends=False), (0, -.0, 0), math.pi)
    m.add(K.wall(W+.1, 4.8, .5, [dict(x=0, w=1.2, h=2.05)], top=top, seed=6, side="out", moss=.02, cap=False, ends=False), (0, L, 0), 0)
    K.disc_cut(m, (0, L-.36, 3.1), (0, -1, 0), 1.2, "wind")
    return m


def bar():
    m = Mesh()
    craft.member(m, (-1.35, 0, 0), (1.45, 0, .06), .17, .19, TIMBER, "beam0", arris=.02)
    m.solid((0, 0, .0), (2.8, .2, .2))
    return m


def tombdoor():
    """A slab of stone on a pivot, a keystone's socket in it."""
    m = Mesh()
    stones(m, [cuboid((.585, 0, 0), (1.15, .16, 2.0), 0, top=.94)], STONE, .95, .02, .004)
    K.disc_cut(m, (.585, -.095, 1.35), (0, -1, 0), .62, "tri1")
    m.solid((.585, 0, 1.), (1.15, .18, 2.))
    return m


def build():
    models()
    S = Scene("knights", (400, 0), ground, title="The hall of raised swords", hour="morning")
    y0 = -STEP*(N-1)+BY-4.6
    for i in range(N):
        y = y0+i*STEP
        S.put("Paving", 0, y, None, 0, "the hall's floor")
        for s in (-1, 1):
            k = "BladeBroken" if (i, s) in ((1, 1), (3, -1)) else "Blade" if i % 2 else "Blade2"
            S.put(k, s*HALF, y, .8, 0 if s < 0 else math.pi, "a knight's sword in stone")
        if i in (0, 2) or i == 3:
            pass
    for y in (y0-0*STEP, y0+2*STEP, y0+4*STEP):
        S.put("Ridge", 0, y, .8+H+.05, 0, "the ridge along the points")
    S.put("BladeTip", 3.6, y0+STEP*1.15, None, 1.0, "the broken half of a sword"); S.put("BladeTip", -8.6, y0+STEP*2.7, None, .5, "the broken half of a sword")
    S.put("Rubble", 5.2, y0+STEP*.9, None, 1, "broken stone"); S.put("Rubble", -5.6, y0+STEP*3.1, None, 2, "broken stone")
    S.put("KnightsFront", 0, BY, .85, 0, "the barracks' front"); S.put("KnightsRoof", 0, BY+.4, .85, 0, "the barracks")
    S.put("DoorOld", -.75, BY+.1, .88, 0, "the barracks' door", door="knights/barracks/out")
    S.put("Bar", 2.6, BY-1.0, 1.02, .35, "the bar that shut them in")
    S.doors.append(dict(id="barracks", slot="knights/barracks/out", building="KnightsFront", key="DoorOld", to="Barracks", at=[0, BY+.1, .88], turn=0., arrival=[0, BY-1.7, .92], w=1.5, h=2.5))
    S.put("Rubble", -4.3, BY-.2, None, .3, "stones that Gideon's builders left")
    S.views = {"from the road": ((-10.5, -27, 2.5), (.5, 0, 5.4), 26), "under the swords": ((.9, -14.6, 2.6), (-.2, 12, 4.6), 22), "from the side": ((23, -8, 3.2), (0, 2, 5), 26), "the barracks' front": ((-3.3, 4.2, 2.6), (.5, 13.5, 3.7), 22), "from the air": ((-26, -24, 22), (0, 2, 4), 28), "from behind": ((13, 36, 4), (0, 12, 5), 26)}
    for i, (k, x, y, h) in enumerate((("fern", 4.4, -11, .8), ("fern", -4.3, -4.8, .7), ("shrub", 8, 6, 1.4), ("leafy", -7.8, 8.6, 1.5), ("fern", 5.6, 11.6, .9), ("tree", -20, 4, 11), ("tree", 19, 16, 12), ("tallpalm", 16, -22, 13), ("shrub", -9.5, -16, 1.2))):
        S.plants.append(dict(id=f"knights/p{i}", kind=k, at=[x, y, S.g(x, y)], tall=h))
    camp(S, y0)
    barracks(S)
    tomb(S)
    return S


def camp(S, y0):
    Y = Space(S, "GuardCamp", "The guards' camp", "the first pair of swords, where a patrol eats its supper and tells recruits about the hall", "works", "Gideon's guards", by="Kothringi", outdoors=(0, y0, S.g(0, y0)+.02), zone=(-2.6, -2.5, 2.6, 2.5), tall=5.)
    Y.arrival = [0, -2.2, 0, 0]
    S.put("HearthPot", 1.0, y0+.7, S.g(0, y0)+.02, .4, "the patrol's fire")
    S.fire("camp", "cook", (1.0, y0+.7, S.g(0, y0)+.15), .6, "HearthPot", what="the patrol's fire")
    for i, (p, r, x, y, a, why, k) in enumerate((("sleeping pallet", "bed", -2.0, .9, 0, "a guard's", {}), ("stool", "seat", 1.5, -.5, 100, "by the fire", {}), ("stool", "seat", .3, 1.7, -60, "by the fire", {}), ("crate", "store", -1.6, -1.2, 0, "rations", {}), ("household chest", "container", 2.0, 1.95, -90, "the patrol's gear", dict(owner="Gideon's guards", contents="household", lock=2)), ("short firewood", "store", 2.2, -.9, 180, "cut this morning", {}), ("tied sack", "store", -2.1, -1.7, 0, "meal", {}))):
        Y.stand(f"k{i}", p, r, x, y, a, why, user="a guard" if r in ("bed", "seat") else None, **k)
    Y.goods("supper", "k4", "kitchen", "bread, ale and a bowl on the lid", "food bread a|ale|bowl", "few")
    Y.left += [dict(id="way", at="zone:A", why="the hall's own way runs through")]


def barracks(S):
    R = Space(S, "Barracks", "The knights' barracks", "a long low hall of stone bunks with sick-beds down the middle, where the knights were shut in with the Flu", "guard", "the dead knights", ambient=.09, tone=(.80, .90, 1.), tall=3.4, exposure=.8, zone=(-2.75, .3, 2.75, L-.3))
    R.put("KnightsIn"); R.put("KnightsEnds")
    R.door("barracks/in", 0, -.12, 0, 90, 1.5, 2.5, "knights", "out to the hall of swords", leaf="DoorOld", partner="knights/barracks/out")
    R.door("tomb/door", 0, L+.12, 0, -90, 1.2, 2.05, "CaptainsTomb", "the captain's tomb", leaf="TombDoor", partner="knights/tomb/in")
    i = 0
    for s in (-1, 1):
        for j, y in enumerate((1.75, 4.95, 6.95 if s < 0 else 7.15, 10.0, 13.5)):
            if (s, j) in ((-1, 2), (1, 3)):
                R.put("Rack", s*(W/2-.05), y+.4, 0, s*math.pi/2+math.pi*0+(0 if s < 0 else 0)+0, "a rack on the wall") if False else R.put("Rack", s*(W/2-.03), y+.4, 0, -math.pi/2 if s > 0 else math.pi/2, "a rack on the wall")
                R.spot(f"rack{i}", "top", s*(W/2-.20), y+.4, .10, math.pi/2 if s > 0 else -math.pi/2, (1.5, .26, 1.2), True)
                R.goods(f"arms{i}", f"rack{i}", "tools", "their shields and their masks, stood where they left them", "kothringi wheel shield|kothringi heavy shield|kothringi headdress" if s > 0 else "kothringi heavy shield|corroded sword blade|kothringi wheel shield", "few")
            else:
                R.put(f"Bunk{(i+j) % 3}", s*(W/2-.03), y, 0, -math.pi/2 if s > 0 else math.pi/2, "a knight's bunk")
                R.spot(f"bunk{i}", "top", s*(W/2-.51), y, .50, math.pi/2 if s > 0 else -math.pi/2, (1.9, .8, 1.), True)
                if j % 2 == 0:
                    R.goods(f"b{i}", f"bunk{i}", "household", ("a skull and a cloak drawn up", "a burial mask laid on a folded cloak", "a skull and a silver necklace")[i % 3], ("skull|cloak", "kothringi burial mask|cloak", "skull|silver jeweled necklace")[i % 3], "few")
            i += 1
    for k, (y, why, p) in enumerate(((4.1, "a sick-bed carried in when the bunks were full", "sleeping pallet"), (7.2, "a sick-bed", "sleeping pallet"), (11.2, "a sick-bed", "sleeping pallet"))):
        R.stand(f"sick{k}", p, "bed", (-.35, .35, -.3)[k], y, 90 if k % 2 else -90, why, user="a sick knight")
        R.stand(f"by{k}", "stool", "seat", (.75, -.75, .8)[k], y+1.1, (180, 0, 180)[k], "whoever watched", user="a well knight")
    R.stand("water", "store barrel", "container", -2.3, 12.0, 0, "the last of the water", owner="the dead knights", contents="food", lock=0)
    R.stand("chest", "household chest", "container", 2.35, 11.75, 180, "the company's pay and a letter to their captain", owner="the dead knights", contents="household", lock=3, must=True)
    R.stand("sack", "tied sack", "store", -2.3, .7, 0, "clean linen, never used"); R.stand("jar2", "wide jar", "store", 1.6, L-.7, -90, "lamp oil"); R.stand("urn", "painted urn", "store", -1.6, L-.65, -90, "the captain's horn stood in it once"); R.stand("jar", "tall jar", "store", 2.35, .55, 180, "medicine, dried"); R.stand("table", "small table", "table", 1.9, 3.3, 180, "where the sick were bled")
    R.goods("physic", "table", "kitchen", "bottles, a bowl and a mortar", "bottle|bowl|mortar|candle", "some")
    R.lights += [dict(id=f"w{s}{j}", kind="daylight", at=[s*2.75, y, 1.6], radius=4.2, strength=.75 if s > 0 else .4, colour=[.86, .92, 1.] if s < 0 else [1., .86, .66], shadow=s > 0, fixture="a window slit") for s in (-1, 1) for j, y in enumerate((3.2, 8.0, 12.8))]
    R.fires += [dict(id="c", kind="candle", fixture="held", at=[1.9, 3.3, .95], light=True, why="the diggers left it")]
    R.gives = [dict(kind="treasure", what="Kothringi shields and masks on the racks, and the pay chest")]
    R.left += [dict(id="mid", at="zone:A", why="the way between the bunks")]+[dict(id=f"w{q}", at="zone:A", wall=q, why="bunks, racks and windows") for q in "nesw"]
    R.view("from the door", (.8, .6, 1.8), (-.3, 11, 1.0), 16); R.view("from the captain's door", (-.9, 14.6, 1.8), (.6, 3, .9), 17); R.view("a bunk and a rack", (-1.4, 6.0, 1.6), (2.4, 10.6, .7), 20)


def tomb(S):
    R = Space(S, "CaptainsTomb", "The captain's tomb", "a dry-stone dome built across an older road, with the captain in the middle of it", "temple", "the dead knights", ambient=.13, tone=(.8, .9, 1.), tall=3.4, exposure=1., zone=(-2.6, -2.6, 2.6, 2.6))
    R.put("TombDome"); R.put("BierShut", 0, .55, 0, 0, "the captain's coffin"); R.put("ShelfC2", 0, 0, 0, math.pi/2, "shelves for what he owned")
    R.put("Lamp2", 0, .1, 3.55)
    R.fires.append(dict(id="lamp", kind="candle", fixture="ARGKoLamp2", at=[0, .1, 2.80], light=True, why="lit again by those who opened the door"))
    R.fires += [dict(id=f"c{i}", kind="candle", fixture="held", at=[x, y, .06], light=True, why="set down by the coffin's corner") for i, (x, y) in enumerate(((1.35, -.5), (-1.35, -.4)))]
    R.door("tomb/in", 0, -3.15, 0, 90, 1.2, 2.05, "Barracks", "back to the barracks", leaf="TombDoor", partner="knights/tomb/door")
    R.spot("lid", "top", 0, .55, .88, 0, (1.7, .7, .6), True); R.spot("shelf", "top", 0, 2.70, .80, math.pi, (2.2, .28, .44), True); R.spot("shelf2", "top", 0, 2.70, 1.30, math.pi, (2.2, .28, .44), True)
    R.goods("arms", "lid", "offerings", "his shield, his mask and a silver necklace", "kothringi bone shield|kothringi burial mask|silver jeweled necklace", "few")
    R.goods("low", "shelf", "offerings", "urns of coin, a flute and candles", "saxhleel bone flute|glazed pot|candle|coin", "some"); R.goods("high", "shelf2", "offerings", "glazed bowls and a skull", "glazed bowl|skull|glazed pot", "some")
    R.by_wall("chest", "household chest", "container", 2.85, 12, "the captain's own armour, folded in cloth", owner="the dead knights", contents="treasure", lock=4, must=True)
    R.by_wall("urn", "painted urn", "store", 2.85, 168, "the ashes of his house"); R.by_wall("urn2", "painted urn", "store", 2.85, -148, "the ashes of his house"); R.by_wall("jar", "wide jar", "store", 2.85, -34, "oil")
    R.gives = [dict(kind="treasure", what="the captain's chest, and the shield on his coffin")]
    R.left += [dict(id=f"w{q}", at="zone:A", wall=q, why="a tomb's bare stone, by custom") for q in "nesw"]
    R.view("from the door", (.55, -2.3, 1.75), (-.1, 1.4, .95), 16); R.view("from the shelf", (-1.5, 1.7, 1.75), (1.2, -1.6, .9), 16)
