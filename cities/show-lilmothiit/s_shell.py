"""Scene four: the fox-folk's store pits in a bank of shell behind a beach. Crabs have them now, and smugglers have cut a door of their own."""
import math

import numpy as np

import den_fit as K
import den_form as F
import den_green as E_
import den_rich as R_
import den_room as M_
import den_lake as Q
import den_turf as T
import den_wild as N
import land
from den_stock import SHELL, W, craft
from lite import wares
from lite.mesh import Mesh
from rec import H, Room, Space, box, goods, it, moved

CX, CY = land.AT["shell"]
WHO, FREE = "the smugglers", "free"
gz = lambda x, y: float(land.ground(CX+x, CY+y))


def SCENE(v):
    k = "shell"
    return dict(id="shell-pits", key=k, title="The store pits in the shell bank", peoples=["lilmothiit"], review=False, line="The fox-folk kept their stores in pits dug in a bank of old shells. The sea has broken one open, smugglers use another, and a great crab sits in front of the last.", radius=34, rooms=["ShellPits"], start=(-20., -9., 60.), hour="day",
                views=[v(k, "from the beach", (20.6, -7.6), (5., -.6, 1.9), 26), v(k, "the broken pit", (11.2, -8.2), (15., -.3, 1.7), 24), v(k, "the sunken domes", (-22., -5.), (-14.5, 1.5, 1.9), 26), v(k, "the smugglers' door", (4.6, 13.), (2.6, 5., 2.2), 26), v(k, "from the tide", (4., -15.5), (9., 0., 2.2), 24)],
                inside=("ShellPits", "s_shell", "pits"), stands_for=["lilmothiit-ruin-12-m110", "lilmothiit-ruin-14-m113", "shalaia", "lilmothiit-ruin-23-m103"],
                covers=["dome", "mouth", "den-door", "pit", "shell-bank", "shell-wall", "neck-jars", "smugglers", "chamber", "run", "hearth", "murals", "fox-bed", "clay-shelf", "store-jars", "kit-cache"])


def outside(s):
    s.section = "shell"
    o = np.array([CX, CY, 0.])
    lift = lambda x, y: land.ground(CX+np.asarray(x), CY+np.asarray(y))
    m, top = Mesh(), Mesh()
    _, crest = N.shell_cliff(m, top, [(-13., 1.6), (-6.5, .6), (.5, .9), (6.5, .3), (12.6, 1.2)], 3.3, 51, lift, notch=[(2.6, 2.6, 2.3)])
    P = crest[1:5].reshape(-1, 3)[np.random.default_rng(2).permutation(crest.shape[1]*4)[:130]]
    E_.sward(top, P, 3, "dune")
    P = crest[4:].reshape(-1, 3)[np.random.default_rng(3).permutation(crest.shape[1]*4)[:150]]
    P = P[np.abs(P[:, 0]-2.6) > 2.7]
    E_.sward(top, P, 4, "mixed")
    s.put("ShellCliff", m, o, 0., "building")
    s.put("ShellTurf", top, o, 0., "building")
    for i, (x, y) in enumerate(((-7.8, .7), (-2.9, .75), (2.7, .6), (7.6, .15))):
        m = Mesh()
        N.lip(m, (0, 0, 0), .74+.06*(i % 2), .5, i)
        E_.sward(m, [K.out(t)*(1.75+.2*math.sin(t*3))+[0, 0, -.12] for t in np.arange(14)*math.tau/14+i], i, "dune", (.3, .7))
        s.put(f"PitLip{i}", m, o+[x, y, gz(x, y)+3.12])
    # the end that the sea broke open: a pit in section
    z = gz(15.5, 0.)+.10
    c = F.Chamber((0, 0, 0), 3.0, 3.5, "shell", 57, open_=.8, up=.35)
    K.neck_jars(Mesh(), c, ())
    li = c.slice(-H+.25, .92)
    m = Mesh()
    c.build(m)
    ou = F.Chamber((0, 0, -.2), 4.3, 4.0, "shell", 58, outer=True, floor=False, open_=.85, up=.1)
    lo = ou.slice(-H+.25, 1.34)
    a = -H+.25
    n = 40
    re = lambda L_: np.stack([np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(L_)), L_[:, k]) for k in (0, 1)], -1)
    pt = lambda L_, d, z0: np.array([K.out(a)*d-K.side(a)*x+[0, 0, zz+z0] for x, zz in L_])
    ou.build(m, solid=False)
    O_, I_ = pt(re(lo), 1.34, -.2), pt(re(li), .92, 0.)
    O_ += np.stack([.05*np.sin(np.arange(n)*1.7), .05*np.sin(np.arange(n)*2.3), .06*np.sin(np.arange(n)*1.3)], -1)
    F.loft(m, SHELL, O_, I_, 3., (.95, .92, .86), 1, away=K.out(a)*30+[0, 0, 2.])
    for z_, r_ in ((3.42, .86), (3.72, .92)):               # the throat of its mouth, a thick wreath of shell and root
        K.cover_ring(m, (0, 0, z_), r_, .17, M_.CLAY[SHELL], (.85, .80, .70), "all")
    for L_, r_ in ((O_, .13), (I_, .10)):                    # both edges crumbled round, no seam between face and skin
        F.limb(m, L_-K.out(a)*.05, r_*(1+.35*np.sin(np.arange(n)*2.1)), M_.CLAY[SHELL], "all", 6, (.92, .88, .80), tip=False)
    jars = Mesh()
    M_.jar_mouths(jars, c, [t for t in np.arange(.22, 2.95, .20)], 1.72, .19, 3, .42)
    M_.bench(m, c, .16, 2.98, .62, .62, 1., 1.1, 6)         # a ledge left in the shell, and the tall jars that stand on it to their waists
    for i, t in enumerate(np.arange(.30, 2.90, .21)):
        K.jar(jars, c.at+c.dir(t)*(c.rz(.7)-.36)+[0, 0, .50], (.86, .78, .92, .70)[i % 4], (.20, .22, .19, .21)[i % 4], (i*2) % 3 % 2, i+3, i % 5 == 2, state="smashed" if i % 5 == 4 else "whole")
    c_ = Mesh()
    M_.throat(c_, c, .84, c.z_[-1], 7, .8)
    s.put("BrokenJars", jars, o+[15.5, 0., z])
    s.put("BrokenThroat", c_, o+[15.5, 0., z])
    K.jar(m, K.out(1.4)*2.1, .8, .26, 0, 4, state="smashed")
    K.jar(m, K.out(.7)*2.0, .7, .24, 1, 6, state="smashed")
    K.jar(m, K.out(2.2)*2.2, .85, .28, 1, 7)
    M_.sherds(m, K.out(1.3)*1.5+[0, 0, .06], .9, 26, 4)
    M_.drift(m, K.out(-H+.25)*2.6+[-1.3, 0, .05], 2.1, .75, seed=4)
    M_.drift(m, K.out(-H+.25)*3.2+[1.7, .3, .0], 1.9, .55, seed=6)
    M_.drift(m, (0., .6, .05), 1.5, .28, seed=7)
    for i in range(30):                                     # the turf that the pit was dug under, torn at its edge
        t = i*math.tau/30
        q = ou.at+ou.dir(t)*2.35+[0, 0, float(np.interp(-2.35, -ou.r_[:-3], ou.z_[:-3]))]
        if (q @ K.out(a)) < .9:
            E_.sward(m, [q+[.2*math.sin(i), .2*math.cos(i*2), -.05], q*[1.25, 1.25, .90]], i, "dune", (.35, .8))
    T_ = [(q, i) for i, q in enumerate(O_) if q[2] > 1.7]      # the soil it was dug through, as thick as a man's thigh, that hangs over the broken edge with its roots
    lip_ = Mesh()
    L_ = np.array([q for q, _ in T_])
    up_ = F.unit(L_-(K.out(a)*1.34+[0, 0, 1.6]))
    S_ = []
    for d, o_ in ((.34, -.60), (.36, -.10), (.28, .16), (.10, .24), (-.10, .14), (-.20, -.06), (-.16, -.40)):
        S_.append(L_+up_*(d+.05*np.sin(np.arange(len(L_))*1.9)[:, None])+K.out(a)*(o_+.06*np.sin(np.arange(len(L_))*1.3+d*9))[:, None])
    S_ = np.array(S_)
    S_ += F.noise3(S_, 5, .4, 2)[..., None]*.05
    f_ = np.cross(S_[3, 6]-S_[3, 5], S_[4, 5]-S_[3, 5]) @ K.out(a) < 0
    lip_.grid("LmEarth", S_, np.stack(np.broadcast_arrays((np.arange(len(L_))*.11)[None], np.array([0, .2, .3, .38, .48, .56, .7])[:, None]), -1), np.array([.9, .95, .85, .66, .5, .36, .3])[:, None, None]*np.array([.40, .46, .50])*np.ones(S_.shape), True, back=bool(f_))
    for i in range(1, len(L_), 2):
        R_.root_mass(lip_, S_[4, i]+K.out(a)*.02, K.out(a)*.8-[0, 0, .6], .42+.25*(i*7 % 4)/3, i+40, 3, 8)
        E_.sward(lip_, [S_[1, i], S_[2, i], S_[1, i]*.5+S_[0, i]*.5], i+90, "dune", (.25, .6))
    s.put("BrokenLip", lip_, o+[15.5, 0., z])
    for i in range(12):
        x = -2.6+5.2*(i+.5)/12
        j = int(np.argmin(abs((O_ @ K.side(a))+x)+(O_[:, 2] < 1.2)*9))
        q, t = O_[j]+K.out(a)*.09+[0, 0, .05], F.unit(O_[min(j+1, n-1)]-O_[max(j-1, 0)])
        K.cliff.card(m, q-t*.27, q+t*.27, np.array([0, 0, -.42-.26*math.sin(i*2)])+K.out(a)*.10, row="fringe", slide=i*.6, bow=.08, col=(1.3, 1.15, .8), N=K.out(a)+[0, 0, .7])
        E_.sward(m, [q-K.out(a)*(.10+.1*k)+t*g_ for k, g_ in ((0, -.2), (1, .05), (0, .22))], i+70, "dune", (.25, .5))
    s.put("BrokenPit", m, o+[15.5, 0., z], 0., "building")
    m = Mesh()                                              # what lies between the bank and the tide: slides of shell, driftwood, blocks that fell
    for i, (x, y, r, h_) in enumerate(((-9.5, -4.6, 2.6, .5), (-3.6, -4.9, 2.2, .42), (1.4, -4.4, 2.9, .55), (8.2, -4.8, 2.4, .5), (12.2, -4.2, 2.6, .62), (15.6, -5.4, 2.6, .35))):
        M_.drift(m, (x, y, 0.), r, h_, seed=i, squash=.7, bed=lift)
    for i, (x, y, a_, l) in enumerate(((-6.4, -7.6, .3, 3.6), (4.6, -7.9, -.25, 4.2), (10.6, -8.6, .5, 2.8), (-12.6, -6.6, -.4, 2.6))):
        E_.bough(m, (x, y, float(lift(x, y))+.02), a_, l, .12-.01*i, i+3)
    g = np.random.default_rng(5)
    for i in range(12):
        x, y = g.uniform(-13, 18), g.uniform(-9.5, -5.)
        E_.boulder(m, (x, y, float(lift(x, y))+.03), g.uniform(.12, .34), i, .6, (.8, .8, .76), .15)
    s.put("ShellFall", moved(m, (0, -5, 0)), (CX, CY-5, 0.))
    for i, x0 in enumerate((-20., 0.)):                     # sand, as far as the tide goes
        m = Mesh()
        E_.sod(m, lift, (x0-.5, -20., x0+20.5, 2.2), lambda x, y: x0-.2 <= x <= x0+20.2 and y < -.6+.8*math.sin(x*.5), 1.0, .03, i, "LmSand", (1.1, 1.08, 1.04))
        s.put(f"ShellSand{i}", m, o, 0., "building")
    m = Mesh()                                              # what the tide has sown: shells by themselves about the foot of every heap, and the sand's edges grown over
    g = np.random.default_rng(21)
    heaps = [(-9.5, -4.6, 2.6), (-3.6, -4.9, 2.2), (1.4, -4.4, 2.9), (8.2, -4.8, 2.4), (12.2, -4.2, 2.6), (15.6, -5.4, 2.6)]
    for i in range(420):
        a_, b_, r_ = heaps[i % 6]
        t, q = g.uniform(-math.pi, .3), r_*g.uniform(.72, 1.35)
        x, y, k = a_+q*math.cos(t), b_+q*.75*math.sin(t)-.3, g.uniform(.035, .10)
        m.lathe(SHELL, (x, y, float(lift(x, y))+.030), [(k, 0.), (k*.85, k*.28), (k*.45, k*.48), (.004, k*.52)], 6, g.uniform(.95, 1.3))
    edge = [(20.4+g.normal(0, .5), y) for y in g.uniform(-19, 3, 150)]+[(-20.2+g.normal(0, .5), y) for y in g.uniform(-19, 3, 150)]
    E_.sward(m, [(x, y, float(lift(x, y))) for x, y in edge], 23, "dune", (.3, .8))
    for i in range(60):
        x, y = (20.4 if i % 2 else -20.2)+g.normal(0, .35), g.uniform(-19, 2.5)
        E_.boulder(m, (x, y, float(lift(x, y))+.02), g.uniform(.08, .30), i+300, .6, (.8, .8, .76), .25)
    s.put("TideLine", m, o, 0., "building")
    grow = lambda x, y: y > 5.6 and math.hypot(x-2.6, y-8) > 4.4 and math.hypot(x+14.6, y-2) > 4.4 and math.hypot(x+17.2, y-7.8) > 4.2
    for i, (x0, x1) in enumerate(((-22, 0), (0, 22))):
        m = Mesh()
        E_.sod(m, lift, (x0-.5, 5., x1+.5, 22.), lambda x, y: x0-.1 <= x <= x1+.1 and y > 5.5 and math.hypot(x-2.6, y-8) > 3.6, 1., .03, i)
        P = E_.strew(lift, (x0, 5.5, x1, 22.), 800, i+3, grow, 2.6, .35)
        E_.sward(m, P[::4], i, "fern")
        E_.sward(m, np.delete(P, slice(0, None, 4), 0), i+9, "grass", (.2, .56))
        s.put(f"ShellSward{i}", m, o, 0., "building")
    # two old domes sunk in at the low end; one is the way in
    for i, (x, y, size, mouths, sink) in enumerate(((-14.6, 2.0, "home", [(-2.1, "two")], .0), (-17.2, 7.8, "home", (), 1.0))):
        h = T.Hump((0, 0, 0), size=size, seed=52+i, mouths=mouths, sink=sink, dry=.8)
        m = Mesh()
        h.build(m)
        T.leaves(m, h, 52+i, low=.5, gone=.35 if i else .12, tail=not i)
        q = o+[x, y, gz(x, y)-.04]
        s.put(f"DomeShell{i}", m, q, 0., "building")
        if mouths:
            p, a_, w, hh, _ = h.face(0)
            m = Mesh()
            K.mouth(m, (0, 0, 0), a_, w, hh, 9, cloth=False)
            s.put("MouthTwoC", m, q+p+K.out(a_)*1.22)
            s.put("DenDoor", K.door(w, hh, 1), q+p, a_)
            s.slot("shell/pits", "DomeShell0", "DenDoor", q+p, a_, hh, "the way down to the pits")
    # the smugglers' own door, on the side away from the sea
    x, y = 2.6, 5.0
    q = np.array([CX+x, CY+y, gz(x, y+1.2)])
    m = Mesh()
    N.shored(m, (0, 0, 0), H, 1.12, 2.14, 3)
    K.awning(m, (-1.6, .1, 2.75), (1.6, .1, 2.75), (1.70, 2.1, 2.28), (-1.70, 2.1, 2.28), "brown", 4)
    F.limb(m, [(-1.85, 2.07, 2.27), (1.85, 2.07, 2.27)], .036, W, "beam1", 6, .95)
    for k in (-1, 1):
        F.limb(m, [(k*1.62, 2.05, -.3), (k*1.60, 2.05, 2.36)], .05, W, "beam1", 6, 1.)
    s.put("ShoredDoor", m, q)
    s.put("LakeDoor", Q.door(seed=1), q, H)
    s.slot("shell/cut", "ShoredDoor", "LakeDoor", q, H, 2.14, "a square door that somebody cut and shored in a hurry")
    m = Mesh()
    T.Bank([(x-4.2, y-2.35, gz(x, y)-.2), (x, y-2.15, gz(x, y)-.2), (x+4.2, y-2.35, gz(x, y)-.2)], 3.6, 2.9, 55, ends=(2., 2.)).build(m, sheet=SHELL, plants=0)
    s.put("ShellShoulder", moved(m, (CX*0, 0, 0)), o, 0., "building")
    g = np.random.default_rng(3)
    for i in range(40):
        x, y = g.uniform(-30, 30), g.uniform(8, 30)
        if math.hypot(x-2.6, y-7) > 5 and math.hypot(x+17, y-8) > 5:
            s.plant("leafy" if i % 3 else "fern", CX+x, CY+y, g.uniform(.6, 1.2), i)
    for x, y, k, t in [(-24, 17, "tallpalm", 12.), (12, 22, "tallpalm", 14.), (25, 14, "palm", 2.4), (-6, 27, "tree", 9.)]+[(-26+i*3.4+math.sin(i*3), 18+6*abs(math.sin(i*1.7)), ("tallpalm", "tree", "tallpalm", "banana", "tree")[i % 5], (13., 11.5, 15., 6., 12.5)[i % 5]) for i in range(17)]:
        s.plant(k, CX+x, CY+y, t, x)
    s.water.append(dict(id="show-lilmothiit/sea", what="the sea, coming in", level=0., at=land.world(CX, CY-30, 0), outline=[land.world(CX+a, CY+b)[:2] for a, b in ((-60, -60), (60, -60), (60, -16), (-60, -16))], flow=0))


def beach(s):
    S_ = Space(s, "SmugglersYard", "Behind the shell bank", "sailcloth over a square door, crates that came in by night", CX+2.8, CY+8.6, (4.0, 1.9), whose=WHO)
    S_.reserve("crates", "store", 2.7, -1.2, math.pi, (.95, .42, .72))
    S_.reserve("cart", "store", -2.5, .4, .4, (1.42, .42, .72))
    S_.reserve("cask", "store", 3.3, .4, math.pi/2, (.7, .7, 1.))
    S_.reserve("rope", "store", -1.9, -1.1, 0., (.5, .5, .2))
    S_.things += [it("crates", "stack of crates", "store", "moon sugar under straw", WHO, fills="crates"), it("cart", "handcart on its legs", "store", "for the road to Lilmoth", WHO, fills="cart"), it("cask", "store barrel", "store", "water for the boat", WHO, fills="cask"), it("sack", "tied sack", "store", "sugar", WHO, at="cask", side="left", gap=.1), it("rope", "rope coil", "store", "from a wreck", WHO, fills="rope"),
                  goods("on-cask", "cask", "household", "a bottle and a lantern", WHO, "bottle|lantern")]
    S_.write((0., 1.5, math.pi), "the way from the door to the track")


def pits():
    R = Room("ShellPits", "The store pits", "a chain of round pits in layered shell, each lit from its mouth, and an old house of the fox-folk below them", "store", WHO, ((.105, .108, .115), (.060, .058, .055), (.085, .085, .088)), "the middle of the pit, where the day falls")
    P = [F.Chamber((0, 0, 0), 3.0, 3.5, "shell", 61, open_=.72, up=.9), F.Chamber((8.2, 1.4, -.2), 3.2, 3.6, "shell", 62, open_=.75, up=.8), F.Chamber((16.6, -.6, -.4), 3.3, 3.6, "shell", 63, open_=.72, up=.8), F.Chamber((26.2, 1.6, -.8), 4.4, 4.5, "shell", 64, open_=.95, up=.6), F.Chamber((35.2, .6, -.6), 2.9, 3.3, "shell", 65, open_=.6, up=.9)]
    fox = F.Chamber((9.4, 10.2, -1.5), 3.2, 3.1, "lime", 66)
    ang = lambda a, b: math.atan2(b.at[1]-a.at[1], b.at[0]-a.at[0])
    runs = []
    for i, (a, b, w) in enumerate(zip(P, P[1:], ("two", "two", "way", "one"))):
        runs.append((f"Cut{i}", F.Run([a.gate(ang(a, b), w), b.gate(ang(b, a), w)], w, skin="shell", seed=70+i)))
    runs.append(("Ramp", F.Run([P[1].gate(H+.1, "two"), (8.9, 6.6, -1.1), fox.gate(-H-.15, "two")], "two", skin="shell", seed=75)))
    da, db = np.array([-7.2, -2.2, .5]), np.array([15.2, 6.6, .1])
    runs.append(("In", F.Run([P[0].gate(math.pi+.3, "two"), (*da, .25)], "two", skin="shell", seed=76)))
    runs.append(("Cut", F.Run([P[2].gate(H+.25, "two"), (*db, -H)], "two", (1.3, 2.2), skin="shell", seed=77)))
    P[0].niche(1.9, .5, 1., .66, 1.2)
    A = [K.shelf(P[0], -1.2, .9, 1.5), K.shelf(P[1], -.75, .95, 1.5), K.shelf(P[4], 1.5, .8, 1.5), K.shelf(fox, .4, .95, 1.5), K.shelf(fox, 2.7, .95, .9)]
    for i, c in enumerate(P):
        m = Mesh()
        c.build(m)
        if i == 0:
            B0 = None
        if i in ():
            J = {0: ((.9, 1.2, 2.6), (2.8,)), 1: ((-2.1, -1.8, 2.4, -1.45), (-1.95,)), 3: ((.7, .92, 1.15, 1.38, 1.62, -.9, -1.12, -1.35), (.82, 1.05, 1.28)), 4: ((.3, .62, -.6), (2.3,))}[i]
            K.neck_jars(m, c, J[0], .55, i*3)
            K.neck_jars(m, c, J[1], 1.2, i*5+1)
        soft = Mesh()
        two = i in (0, 1, 3, 4)
        if two:                                             # two rings of jars, but for where a shelf is
            free = [t for t in M_.ring_of(c, .50, .26, .1*i) if all(abs(math.remainder(t-q[0], math.tau))*c.R > np.ptp(q[2][:, 0])/2+.18 for q in c.niches)]
            jars = R_.more(m, "Jars")
            M_.jar_mouths(jars, c, free, 1.45, .19, i*3, .42)
            M_.jar_mouths(R_.more(m, "JarsLow"), c, [t+.06 for t in free], .62, .19, i*5+1, .40)
        M_.lips(m, c, .05, SHELL, 1.05)
        M_.seams(m, c)
        r_ = c.open
        crown = R_.more(m, "Throat")
        M_.throat(crown, c, r_*1.02, c.z_[-1], i, .95)
        M_.collar(crown, c, r_*1.02, c.z_[-1]-.62, i, .55)
        for j in range(len(c.gates)):
            M_.bent_door(crown, c, j, i*4)
        M_.crown_day(m, c, r_*1.05)
        if i != 2:
            t = (-2.6, 2.3, 0, -1.9, .4)[i]
            foot = c.at+K.out(t)*(.55 if i != 3 else .9)
            M_.notched_log(m, foot-[0, 0, .06], c.at+K.out(t+math.pi)*r_*.62+[0, 0, c.z_[-1]-.1], .115, i)
            m.solid(foot+[0, 0, .9], (.24, .24, 1.8))
            for j in range(5):                              # wedged at its foot, lashed to the collar at its head
                K.cliff_stone(m, foot+K.out(j*1.26+i)*.24-[0, 0, .02], .15+.03*(j % 3), i*7+j)
            craft.turns(m, c.at+K.out(t+math.pi)*r_*.60+[0, 0, c.z_[-1]-.42], K.side(t), .30, .30, 4, .014, K.S, up=(0, 0, 1), col=(1., .75, .5))
        M_.drift(soft, c.at+[.25, .15, .01] if i != 2 else c.at+c.dir(4.4)*2., (1.25, 1.3, 1.1, 1.9, 1.15)[i], (.20, .22, .10, .30, .16)[i], seed=i+2, col=(1.1, 1.08, 1.02))
        for j, t in enumerate(M_.ring_of(c, 2.2, .5, .7+i)):
            M_.drift(soft, c.at+c.dir(t)*(c.R-.35), .75+.2*(j % 2), .20, seed=i*7+j)
        for j in range(3 if i != 2 else 1):
            t = 1.1+2.1*j+i
            q_ = c.at+c.dir(t)*(c.R-.85)
            for l in range(3):                              # a heap of them, swept together
                M_.sherds(soft, q_+[0, 0, .045*l], .46-.12*l, 12-3*l, i*9+j+l*50)
            if j != 1:
                K.jar(soft, q_+K.side(t)*.55, .52, .19, j % 2, i*3+j, state="smashed", lean=.35)
            R_.scatter(soft, q_, 1., 10, i+j, "twig")
        g_ = np.random.default_rng(i+90)
        M_.mats(soft, [(c.at[0]+1.2*math.cos(i+2.), c.at[1]+1.5*math.sin(i+2.), i*.9, 1.5, .9)], i+3, c.at[2]+.03) if i != 2 else None
        for _ in range(150):                                 # shells by themselves, where the wall sheds them and a foot kicks them
            t, r_g = g_.uniform(0, math.tau), c.R*g_.uniform(.35, .97)**.6
            if M_.clear(c, t, .2):
                k = g_.uniform(.03, .085)
                soft.lathe(SHELL, c.at+c.dir(t)*r_g+[0, 0, .03+.10*(r_g > c.R*.85)], [(k, 0.), (k*.85, k*.28), (k*.45, k*.48), (.004, k*.52)], 6, g_.uniform(.95, 1.35))
        if i == 2:
            M_.mats(soft, [(c.at[0]-1.1, c.at[1]+.9, .5+i, 1.6, 1.0)], i, c.at[2]+.03)
        R.here(f"Pit{i}", m, c.at, "room")
        R.here(f"SoftPit{i}", soft, c.at)
    m = Mesh()                                              # the last pit: small beds in a row
    e = P[4]
    for i, t in enumerate((-1.3, -1.95, -2.6+.02)):
        K.nest(m, e.at+e.dir(t)*1.95, t+H, 1.0, .72, i)
        M_.wheel(m, e.at+e.dir(t)*(e.rz(1.9)-.05)+[0, 0, 2.02], t+math.pi, .30, i)
    R.here("PitBeds", m, e.at)
    m = Mesh()
    fox.build(m)
    M_.lips(m, fox, .055)
    M_.ribs(m, fox, 6, .10, .12, .5, (.70,), seed=6)
    K.hearth(m, fox.at, .68, None, 3)
    M_.ash(m, fox.at, .40, 5)
    M_.withy_hood(m, fox.at, .74, 1.95, fox.H-.1, 3)
    K.painting(m, fox, 1.55, .8, 2.0, 1.9, "hearth")
    M_.runners(m, fox, -.95, .95, 1.62, .42)
    M_.runners(m, fox, 2.25, 4.0, 1.62, .42, .4)
    B1 = M_.bench(m, fox, 3.25, 4.05, .36, .55)
    M_.pegs(m, fox, 3.55, 1.40, 1.6, "bhn-c", 4)
    M_.wall_herbs(m, fox, .2, 1.0, 2.18, 4, 4, .32)
    K.roots(m, fox, 12, 6, (.4, 1.1))
    K.low_table(m, fox.at+[-1.3, .9, 0], .5, .36, 2)
    for i, (x, y) in enumerate(((-1.9, .2), (-.75, 1.6))):
        K.seat(m, fox.at+[x, y, 0], .23, .2, i)
    soft = Mesh()
    q = fox.at
    M_.mats(soft, [(q[0]+1.5, q[1]+.9, 1.2, 1.9, 1.1), (q[0]-1.4, q[1]+.9, .3, 1.9, 1.2), (q[0]+.2, q[1]-1.7, .1, 1.9, 1.0)], 4, q[2]+.018)
    for i, (p, a) in enumerate(B1[::2]):
        M_.cushion(soft, p, a+math.pi, .42, .34, .12, ("orange", "brown")[i % 2], i)
    M_.litter(soft, q, 2.7, 22, 9, (.06, .13))
    R.here("SoftFox", soft, q)
    R.here("FoxHouse", m, fox.at, "room")
    for k, r in runs:
        m = Mesh()
        r.build(m)
        if k in ("In", "Cut"):
            for i, t in enumerate((.5, .98)):
                p, a, w, h = r.at(t)
                if k == "In":
                    K.rib(m, p, a, 2*w, h, i, .12)
        if k != "Cut":
            for i, t in enumerate((.06, .94)):
                M_.boughs(m, r, t, i+len(k)*3)
        R.here("Shell"+k, m, r.P[r.n//2])
    m = Mesh()                                              # a crab's scrape through a wall, the smugglers' shoring and awning
    N.shored(m, db-[0, .12, 0], -H, 1.12, 2.14, 4, deep=1.0)
    q = [P[2].at+np.array(v) for v in ([-1.8, 2.0, 2.45], [.45, 2.3, 2.45], [.5, .4, 2.10], [-1.7, .1, 2.10])]
    K.awning(m, *q, "brown", 2)
    F.limb(m, [q[3]-[.2, 0, .02], q[2]+[.2, 0, -.02]], .032, W, "beam1", 6, .95)
    for p in q:
        K.prop(m, [p[0], p[1], P[2].at[2]], p-[0, 0, .03], 3, .05)
        K.cliff_stone(m, [p[0]+.10, p[1]+.06, P[2].at[2]+.02], .16, int(p[0]*50) % 90)
    R.here("Shoring", m, P[2].at)
    R.put("DenDoor", K.door(*F.WIDTHS["two"], 1), da, .25)
    R.door("shell/pits", "DenDoor", "", da, .25, *F.WIDTHS["two"], "out to the low end of the bank")
    R.put("LakeDoor", Q.door(seed=1), db, -H)
    R.door("shell/cut", "LakeDoor", "", db, -H, 1.12, 2.14, "out behind the bank")
    for i, (p, a, size) in enumerate(A):
        R.top(f"shelf-{i}", p, a, size)
    for i, c in enumerate(P):                               # each lit from its own mouth
        z = c.at[2]+c.z_[-1]
        R.day(f"mouth-{i}", c.at+[.1, .1, z-c.at[2]+.6], c.at+[.7-.3*i % 1, .5, 0], (1500, 1500, 800, 2800, 1500)[i], (.90, .94, 1.), 7., .85, .3, "the day in the pit's mouth")
        R.glow(f"bounce-{i}", c.at+[.3, .2, .7], (150, 150, 70, 230, 150)[i], (.95, .93, .88), 4.5, .6, "the day off white shell")
    m, L = Mesh(), []
    L.append(K.lantern(m, P[2].at+[1.4, .6, 2.55], .4, .15))
    craft.rope(m, [P[2].at+[1.4, .6, 3.2], P[2].at+[1.4, .6, 2.5]], .009, K.S, sides=4, tail=False)
    L.append(K.lantern(m, fox.at+[1.0, -.6, 2.7], .4, .15))
    R.here("PitLamps", m, P[2].at)
    for i, p in enumerate(L):
        R.lamp(f"lamp-{i+1}", p)
    for n, c in zip("ABCDE", P):
        R.zone(n, c)
    R.zone("F", fox)
    X = R.things
    st = lambda c, *q, who=WHO: [R.stand(c, t, p, w, who, i[0] if i else None) for t, p, w, *i in q]
    p2 = P[2]
    R.reserve("table", "table", p2.at[0]-.75, p2.at[1]+1.25, 0., (1.5, .92, .9), p2.at[2])
    X += [it("table", "work table", "table", "the count is made here, under sailcloth", WHO, fills="table"), it("stool", "stool", "seat", "the headman's", WHO, at="table", side="front", gap=.12), goods("on-table", "table", "papers", "moon sugar, coins, a pen and a candle", WHO, "moon sugar|coin|pen|candle", "full")]
    st(p2, (-.55, "strongbox", "the headman's; he has the key", "box"), (-.95, "stack of crates", "contraband"), (-1.45, "store barrel", "ale"), (-1.85, "crate", "straw"), (-2.25, "tied sack", "sugar"), (.55, "stack of small casks", "spirits"), (.12, "tied sack", "sugar"), (2.65, "wide basket", "shells"))
    k = next(i for i, q in enumerate(X) if q["id"] == "box")
    X[k] = box("box", "strongbox", "treasure", 3, "skooma, coin and stolen blades that wait for a buyer", WHO, fills="box")
    st(P[0], (-.5, "wide basket", "shell"), (2.15, "deep basket", "rope ends"), (-1.75, "tall jar", "dust"), who=FREE)
    st(P[1], (.75, "wide jar", "dust"), (1.05-.0, "lidded basket", "it falls apart when it is touched"), (-.75, "crate", "a robber's: he did not come back for it"), (2.85-.0, "tall jar", "dust"), who=FREE)
    st(P[3], (2.35, "wide basket", "crab claws"), (-1.75, "tall jar", "silver, and coloured glass", "silver"), (-2.1, "wide jar", "the clan's bells and rings"), (1.95, "deep basket", "bones"), (-.5, "wide jar", "dust"), who=FREE)
    st(P[4], (2.75, "small lidded basket", "carved foxes"), (.95, "murk jar", "a sealed jar of healing paste, still good", "mix"), (0.05, "wide jar", "dust"), who=FREE)
    st(fox, (1.05, "wide basket", "driftwood"), (-.35, "firewood", "driftwood"), (3.0, "small wide basket", "beads"), (-.9, "tall jar", "dry"), (2.35, "deep basket", "cockles"), who=FREE)
    X += [goods("s0", "shelf-0", "stores", "a robber's bottle and two lockpicks", FREE, "bottle|lockpick|book: Confessions of a Dunmer Skooma Eater", "some"), goods("s1", "shelf-1", "stores", "beakers of the fox-folk's", FREE, "beaker|dish|pot", "full"), goods("s2", "shelf-2", "offerings", "an amethyst and a doll, for whoever got well", FREE, "gem amethyst|doll", "few"),
          goods("s3", "shelf-3", "household", "bowls and a ladle", FREE, "bowl|dish|ladle", "full"), goods("s4", "shelf-4", "offerings", "a shell with a pearl's place in it", FREE, "shell|candle", "few")]
    R.people = [dict(who=WHO, at="table", side="back", does="counts")]
    R.gives = dict(who=WHO, before="a square door in white shell", use="dungeon", open="by day", lock="none", gives=[dict(kind="goods", what="the sealed jar in the last pit", new=False, at=["mix"]), dict(kind="treasure", what="the smugglers' strongbox", new=False, at=["box"])], why="daylight falls through each pit's mouth on what is left in it")
    R.view("the first pit", (-2.2, .9, 1.62), (1.9, -.5, 1.0), 17)
    R.view("the smugglers' pit", tuple(p2.at+[1.9, -1.4, 1.62]), tuple(p2.at+[-1.1, 1.0, 1.]), 17)
    R.view("the great pit", tuple(P[3].at+[-3.35, -1.3, 1.62]), tuple(P[3].at+[2.0, 1.1, 2.05]), 13)
    R.view("the last pit", tuple(e.at+[-1.3, 1.6, 1.62]), tuple(e.at+[.5, -1.6, .6]), 16)
    R.view("the fox's house", tuple(fox.at+[.6, -2.3, 1.62]), tuple(fox.at+[-.3, 1.9, 1.1]), 17)
    return R
