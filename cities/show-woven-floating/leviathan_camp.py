"""A hunters' camp in a dead leviathan, behind a river bank that is not one. The Tumnatu."""
import math

import numpy as np

import afloat as A
import bones as O
import fields as D
import fittings as F
import lived as L_
import things as TH
import woven as W
from items import ITEMS
from place import Room, Scene, islets, r3, spin
from stock import BASE, TUM as P, mesh
from lite import beasts, cover, craft, wares, works

TAU = math.tau
Z = np.array([0, 0, 1.])
# the part of the beast they live in, on the ground: a line with its width and height at each point, neck first
LINE = [(-8.4, -2.6), (-6.2, -1.3), (-3.6, -.3), (-.8, .2), (2.0, .1), (4.8, -.5)]
WIDE, HIGH = (3.4, 4.6, 5.4, 5.6, 5.2, 4.4), (2.9, 3.6, 4.1, 4.2, 3.9, 3.3)
AGE = .45


def unit(v):
    return v/np.linalg.norm(v)


def shore(x, y):
    """A low mud spit in the lake reed, wet all round."""
    r = np.hypot((np.asarray(x)+1)/21, (np.asarray(y)+.5)/15.5)
    return np.clip(.62-1.9*np.maximum(0, r-.62)**1.25*2.4, -2.6, .62)+.07*np.sin(np.asarray(x)*.9)*np.sin(np.asarray(y)*.8+1)*(r < 1.1)


def g_(sc, x, y): return float(sc.ground(x, y))


def build():
    sc = Scene("leviathan-camp", (0, 200), shore=shore)
    leaf = W.leaf(P, seed=3)
    # Replace the bottom strip when it rots. The hem is doubled and whipstitched.
    for side in (-1,1):
        hem = [np.array([x,.052*side,.24+.035*math.sin(8*x)+.02*x])
               for x in np.linspace(-.53,.53,25)]
        craft.rope(leaf,hem,.019,P.fibre,sides=6,col=.40,tail=False)
        for v in hem[1:-1:2]:
            craft.rope(leaf,[v+[-.013,-.042*side,-.048],v+[0,.019*side,0],
                             v+[.013,-.042*side,.052]],.007,P.fibre,sides=4,col=.84,tail=False)
    sc.put("LeafSkin", leaf, (0, 0, -99), 0., "a door of hide in a pole frame", sig="DOOR")
    sc.refs.clear()
    z0 = .60
    b = np.array([0, 2.2, z0])
    # ---- the beast
    path = W.Path([(*p, 0) for p in LINE], WIDE, HIGH)
    house = W.run(P, LINE, WIDE, HIGH, skin="hide", sec="loaf", ends=("door", "wall"), age=AGE, seed=3, bays=6, windows=((.42, -1), (.75, -1)), hole=.55)
    top = [path.skin("loaf", .34)[0](u, .5)+[0, 0, .10] for u in np.linspace(0, 1, 13)]
    back = mesh.Mesh()
    O.spine(back, P, top, .30, 1, .62)
    # A bound ridge under the vertebrae. Short collars gather the hide at each rib.
    cover.bundle(back,[p-Z*.26 for p in top],.24,P.fibre,tie=.54,sides=9,
                 col=P.age(.76),rope=.024)
    seam = path.skin("loaf",.095)[0]
    for i in range(1,6):
        craft.rope(back,[seam(i/6,t) for t in np.linspace(.02,.98,21)],
                   .026,P.fibre,sides=5,col=.62,tail=False)
    sc.put("BeastBack", back, b, 0., "the bones of its back, along the ridge", big=True)
    sc.put("BeastHouse", house, b, 0., "the beast's own ribs, with hides stretched over them", big=True)
    # the skull lies before the door, a little aside, as if it looked at whoever comes
    d0 = np.array([LINE[1][0]-LINE[0][0], LINE[1][1]-LINE[0][1]])/math.dist(LINE[0], LINE[1])
    look = math.atan2(-d0[1], -d0[0])
    # its neck comes down off the ridge beside the door and the head lies on the mud, jaw open: whoever comes in walks past its teeth
    sk, sa = b+[LINE[0][0], LINE[0][1], 0]+spin(look) @ np.array([-1.0, -3.0, 0]), look-TAU/4-.16
    sk = sk*[1, 1, 0]+[0, 0, g_(sc, *sk[:2])-.10]
    sc.put("Skull", TH.grime(O.skull(P, 3.3, 2, .47), lambda x, y: .0, .55), sk, sa, "the leviathan's skull", big=True)
    neck = mesh.Mesh()
    nape = sk+spin(sa) @ np.array([0, .10, .98])
    a0 = top[0]+b
    # The neck curves in front of the gable, then back to the skull.
    # Leave clearance for the wings of each vertebra beside the hide.
    bend = lambda x,y,z: a0*[1,1,0]+spin(look) @ np.array([x,y,z])
    line_ = A._smooth([a0,bend(.66,-.28,a0[2]+.07),bend(.95,-1.65,3.65),
                       bend(.68,-2.85,2.83),bend(-.17,-3.42,1.85),nape],4)
    O.spine(neck, P, line_, .21, 6, .43)
    for p_, q_ in zip(line_[::3], line_[3::3]):
        neck.hull(np.array([v+e for v in (p_, q_) for e in np.vstack((np.eye(3), -np.eye(3)))*.22]))
    sc.put("Neck", neck, (0, 0, 0), 0., "the bones of its neck", big=True)
    # the great ribs that nobody could use stand outside the hides, their feet in the mud, some snapped
    cage = mesh.Mesh()
    for i in range(7):
        u = (i+.02)/6.04
        pt, f_, l_, w_, h_ = path.at(u)
        for s in (-1, 1):
            if s > 0 and i < 2:                             # the neck comes down here
                continue
            foot = pt+l_*s*(w_+.85+.12*math.sin(i*2.1+s))
            foot = foot*[1, 1, 0]+b*[1, 1, 0]+[0, 0, g_(sc, *(foot+b)[:2])-.35]
            whole = {(0, 1): .36, (2, -1): .46, (3, 1): .72, (5, -1): .40, (6, 1): .55}.get((i, s), 1.)
            R = O.rib(cage, P, foot, pt+b+[0, 0, h_+.30], .80, .17, 30+i+7*(s > 0), broken=whole)
            for p_, q_ in zip(R[:9:4], R[4:9:4]):
                cage.hull(np.array([v+e for v in (p_, q_) for e in np.vstack((np.eye(3), -np.eye(3)))*.13]))
    TH.grime(cage, lambda x, y: g_(sc, x, y)+.1, 1.1)
    sc.put("RibCage", cage, (0, 0, 0), 0., "the beast's ribs, standing outside its house", big=True)
    # the camp's own ground: mud worked to a paste by feet, darker than the spit and never level
    nx, ny, mud = 104, 60, mesh.Mesh()
    door = b+[LINE[0][0], LINE[0][1], 0]
    ways = [(door, door+spin(look) @ np.array([6.5, -.6, 0])), (door, np.array([.6, -2., 0])), (np.array([.6, -2., 0]), np.array([9.4, 1.9, 0])), (door+spin(look) @ np.array([1.4, 0, 0]), np.array([-9.0, 6.0, 0]))]

    def worn(x, y):
        """How much a place is walked: 1 in the middle of a way."""
        q = 0
        for a, c in ways:
            d = (c-a)[:2]
            t = np.clip(((x-a[0])*d[0]+(y-a[1])*d[1])/(d @ d), 0, 1)
            q = np.maximum(q, np.exp(-(np.hypot(x-a[0]-d[0]*t, y-a[1]-d[1]*t+.25*np.sin(3*t))/.62)**2))
        return q

    def lie(x, y):
        x, y = np.asarray(x, float), np.asarray(y, float)
        e = np.clip(np.minimum(np.minimum(x+17.5, 12.5-x), np.minimum(y+12.6, 10.6-y))/2.2, 0, 1)*np.clip(1.35-np.hypot((x+2.5)/15, (y+.8)/13.), 0, .35)/.35
        rough = .022*np.sin(x*5.1+y*1.3)*np.sin(y*4.3-x*.7)+.014*np.sin(x*11+2*y)*np.sin(9*y)
        w = worn(x, y)
        rut = w*(.5+.5*np.sin(x*9.5+3*np.sin(y*4.1)))*(.5+.5*np.sin(y*8.7+2*np.sin(x*3.7)))          # feet, one over another
        return sc.ground(x, y)+.150*e-.16*(1-e)**2+(rough-.050*w-.050*rut)*e, e, rough, w, rut
    X, Y = np.meshgrid(np.linspace(-17.5, 12.5, nx+1), np.linspace(-12.6, 10.6, ny+1))
    H_, e, rough, w_, rut = lie(X, Y)
    tone = (.52+7.*rough-.20*w_-.16*rut)*np.clip(e, .25, 1)
    mud.grid(P.mud, np.stack([X, Y, H_], -1), np.stack([X/4, Y/4], -1), np.clip(tone, .14, 1.)[..., None]*np.array([1.04, 1., .94]), True)
    sc.put("CampMud", mud, (0, 0, 0), 0., "trodden mud", big=True)
    # what a camp of butchers leaves about: straw let down over the wet, bones, a snapped stake, stones that were kicked from a fire
    waste, g = mesh.Mesh(), np.random.default_rng(12)
    from sheets import strewn
    spot = lambda x, y: np.array([x, y, float(lie(x, y)[0])])
    flat = lambda x, y, s: max(abs(float(lie(x+a*s, y+c*s)[0])-float(lie(x, y)[0])) for a in (-1, 1) for c in (-1, 1))
    q = [(door+spin(look) @ np.array([g.uniform(.4, 5.5), g.normal(0, 1.5), 0]))[:2] for _ in range(70)]+[np.array([.6, -2.])+2.4*np.array([math.cos(a), math.sin(a)])*g.uniform(.45, 1.1) for a in g.uniform(0, math.tau, 26)]
    high = lambda x, y: float(lie(x, y)[0])
    L_.litter(waste, P, 90, lambda g: tuple((door+spin(look) @ np.array([g.uniform(.3, 6.), g.normal(0, 1.7), 0]))[:2]), 3, .62, z=high)
    L_.litter(waste, P, 60, lambda g: (lambda a, d: (.6+d*math.cos(a), -2.+d*math.sin(a)))(g.uniform(0, math.tau), g.uniform(1.0, 3.2)), 4, .60, z=high)
    L_.litter(waste, P, 60, lambda g: tuple((b+path.at(float(g.uniform(.05, .9)))[0]*[1, 1, 0]+np.array([0, -4.2+float(g.normal(0, .9)), 0]))[:2]), 5, .55, z=high)
    for i in range(7):                                      # mud banked at the foot of every rib and along the hides, as a tent is banked against the wind
        pt, f_, l_, w_, h_ = path.at((i+.02)/6.04)
        for s in (-1, 1):
            if s > 0 and i < 2: continue
            p = pt+l_*s*(w_+.85+.12*math.sin(i*2.1+s))+b
            TH.bank(waste, P, spot(*p[:2])-[0, 0, .03], .21, .24, i*2+(s > 0))
    for i, u in enumerate(np.linspace(.04, .96, 13)):
        pt, f_, l_, w_, h_ = path.at(u)
        for s in (-1, 1):
            p = pt+l_*s*(w_+.05)+b
            TH.bank(waste, P, spot(*p[:2])-[0, 0, .04], .17, .26, 40+i*2+(s > 0), long=path.L/12*.8, yaw=math.atan2(f_[1], f_[0]))
    for e_ in (-1.52, 1.52, -.66, .66):
        p = door+spin(look) @ np.array([.02, e_, 0])
        TH.bank(waste, P, spot(*p[:2])-[0, 0, .02], .15 if abs(e_) > 1 else .09, .20 if abs(e_) > 1 else .12, int(e_*9)+70)
    for i in range(64):
        p = door+spin(look) @ np.array([g.uniform(.6, 6.), g.normal(0, 2.0), 0])
        if abs((spin(-look) @ (p-door))[1]) < .55 and i % 4:
            continue
        p, a, l = spot(*p[:2]), g.uniform(0, math.tau), g.uniform(.10, .42)*(1.5 if i % 9 == 0 else 1)
        d = spin(a) @ np.array([l/2, 0, 0])
        r = l*g.uniform(.045, .075)+.004
        c = np.array((.74, .66, .54))*g.uniform(.45, 1.)
        p = p-[0, 0, r*1.15]                                # trodden half into the mud: nobody lifts it, so nobody looks to
        if i % 5 < 3:                                       # a limb bone, knuckled at both ends
            craft_ = [p-d+[0, 0, r*.9], p-d*.82+[0, 0, r*1.1], p-d*.55+[0, 0, r], p+d*.55+[0, 0, r*.9], p+d*.82+[0, 0, r*1.1], p+d+[0, 0, r*.9]]
            O.beasts.bone(waste, craft_, np.array([1.15,1.3,.75,.72,1.22,1.1])*r, P.bone, knob=(1.5,1.32), sides=8, flat=.86, col=c, seed=i, step=.08)
        elif i % 5 == 3:                                    # a rib
            n = np.array([-d[1], d[0], 0])/l*2
            cover.bundle(waste, [p+d*k*2*.5+n*l*.22*(1-k*k)+[0, 0, .012] for k in np.linspace(-1, 1, 6)], np.linspace(r*1.1, r*.5, 6), P.skin, tie=9, sides=5, row="bone", col=c, rope=0, pinch=1., seed=i)
        else:
            works.pole(waste, p-d*1.6+[0, 0, .018], p+d*1.6+[0, 0, .030], .016, P.wood, seed=i, sides=5, col=.6)
    for i in range(34):                                      # stones
        a = g.uniform(0, math.tau)
        p = np.array([.6, -2.])+np.array([math.cos(a), math.sin(a)])*g.uniform(.95, 2.6) if i < 14 else (door+spin(look) @ np.array([g.uniform(.5, 7), g.normal(0, 2.6), 0]))[:2]
        e_, p = g.uniform(.035, .11), spot(*p)
        F.fire.lump(waste, p+Z*e_*.12, (e_*1.1, e_*.9, e_*.62), P.river, None, g, np.array((.80, .76, .70))*g.uniform(.45, .95), n=8)
    sc.put("CampWaste", waste, (0, 0, 0), 0., "straw on the wet, bones, stones and stakes", big=True)
    # trodden in about the door: small bones, a stretched hide, spears of cane, pots
    near = b+[LINE[0][0], LINE[0][1], 0]
    p = near+spin(look) @ np.array([-.4, 3.1, 0])
    sc.dress("Baskets", p*[1, 1, 0]+[*(spin(look) @ np.array([.0, 1.3, 0]))[:2], g_(sc, *p[:2])+.10], look+TAU/4), sc.dress("Jars", p*[1, 1, 0]+[*(spin(look) @ np.array([.1, 2.5, 0]))[:2], g_(sc, *p[:2])+.10], look+TAU/4+.2)
    sc.put("SmallHide", L_.scraped(P, 1.15, 1.6, 2, (.62, .44, .30)), p*[1, 1, 0]+[0, 0, g_(sc, *p[:2])-.03], look+TAU/4+.3, "a hide laced in a frame to dry")
    p = near+spin(look) @ np.array([.9, 2.6, 0])
    sc.put("CreelCamp", F.creel(P, 1.0, .34, 4), p*[1, 1, 0]+[0, 0, g_(sc, *p[:2])-.02], 0., "an eel trap")
    # behind the house the bare ribs run on into the water, lower and lower, some broken
    tail = bare(P)
    sc.put("BeastTail", tail, b, 0., "the ribs and the back that nobody has roofed", big=True)
    a, k = np.array([LINE[0][0], LINE[0][1], 0.])+b, W.SET-.06
    sc.door("rib-hall", type("q", (), dict(id="RibHall")), a-np.array([*d0, 0])*(.06-k), look, "LeafSkin", "BeastHouse", "the door in the beast's neck")
    # ---- the false bank
    B = [(-15.0, -7.2), (-10.6, -9.6), (-5.4, -10.8), (0., -10.7), (5.4, -9.4), (9.8, -7.0)]
    bank = false_bank(P, B[::-1])
    foot_, g = mesh.Mesh(), np.random.default_rng(77)          # what a bank has at the waterline, or nobody is deceived: stones it has let go
    line_ = A._smooth(np.array([[*p, 0] for p in B], float), 5)
    for i in range(110):
        k = int(g.integers(1, len(line_)-1))
        f_ = unit(line_[k+1]-line_[k-1])
        o_ = np.array([f_[1], -f_[0], 0])*(1 if (line_[k] @ np.array([f_[1], -f_[0], 0])) > 0 else -1)
        p = line_[k]+f_*g.uniform(-.5, .5)+o_*g.uniform(2.75, 3.9)+[0, -.4, 0]
        e_ = g.uniform(.08, .40)
        p[2] = max(-.25, float(shore(p[0], p[1])))+e_*.15
        K = [[p+[e_*math.cos(b_)*math.cos(h_)*(1+.22*math.sin(2*b_+i)+.12*math.sin(3*b_)), e_*math.sin(b_)*math.cos(h_)*.8, e_*.62*math.sin(h_)] for b_ in np.linspace(0, TAU, 9)] for h_ in (-.5, .15, .75, 1.3, 1.55)]
        foot_.grid(P.earth, np.array(K), np.array([[(b_/8*e_*3+i*.3, h_*e_*.7) for b_ in range(9)] for h_ in range(5)]), np.array([[np.array((.50, .54, .56))*g.uniform(.55, .95)*(.55+.12*h_)*(np.array((.7, 1., .55)) if h_ > 2 and i % 3 else 1) for _ in range(9)] for h_ in range(5)]), True)
    sc.put("BankFoot", foot_, (0, 0, 0), 0., "stones at the bank's foot", big=True)
    sc.put("FalseBank", bank, (0, -.4, .34), 0., "a river bank of turf over wattle, with a gallery behind it and slits to shoot by", big=True)
    path_b = W.Path([(*p, 0) for p in np.array(B[::-1], float)], 4.6, 2.35, bays=8)
    Sb, ob = path_b.skin("slope")
    blades = mesh.Mesh()
    TH.grass(blades, P, lambda u, t: Sb(u, .06+.90*t)+np.asarray(ob(u, .06+.90*t))*.10, lambda u, t: ob(u, .06+.90*t), 330, 3, keep=lambda u, t: all(abs(u-q) > .03 or abs(t-.62) > .12 for q in (.20, .44, .68, .86)))
    sc.put("BankGrass", blades, (0, -.4, .34), 0., "the grass that has grown on it", big=True)
    # ---- the hunters' huts
    h = np.array([10.6, 2.9, .48])
    ha = 3.5
    sc.put("HuntersHut", W.round_(P, 2.3, 2.9, "hump", doors=(0.,), age=.62, seed=5, hoops=2, windows=((2.5, 1.35),)), h, ha, "a hut of tied cattail", big=True)
    sc.door("hunters-hut", type("q", (), dict(id="HuntersHutRoom")), h+spin(ha) @ W.door_at(2.3, 2.9, "hump", 0., skin="thatch")[0], ha, "LeafSkin", "HuntersHut", "the hunters' door")
    lean = np.array([8.6, 7.6, .42])
    sc.put("LeanTo", W.run(P, [(0, -2.4), (0, 2.4)], 4.2, 2.5, sec="slope", ends=(None, None), age=.6, seed=9, slope=True, bands=True, ridge=False), lean, 1.25, "a slope of thatch, open to the camp", big=True)
    sc.put("LeanPoles", poles(P), lean, 1.25, "the poles that hold it up")
    sc.put("BedRush", F.berth(P, 1.9, .9, .24, 4)[0], lean+spin(1.25) @ np.array([-.45, -1.1, 0]), 1.25+TAU/4, "a low bed of cut rushes")
    # ---- meat, hides, smoke
    for i, (x, y, a) in enumerate(((3.6, -4.6, .25), (-3.6, 8.6, -.35))):
        sc.put("TrunkRack", F.rack(P, 4.8, 4.4, 3, "trunk", 2, depth=2.6) if i == 0 else None, (x, y, g_(sc, x, y)), a, "whole trunks leant together and hung with meat", big=True)
    sc.put("FishRack", F.rack(P, 2.4, 1.8, 3, seed=6), (-9.0, 6.4, g_(sc, -9.0, 6.4)), .8, "a rack of split fish")
    for i, (x, y, a) in enumerate(((6.2, 3.8, 2.2), (-13.45, 3.15, .25))):
        sc.put(f"HideFrame{i}", hide_frame(P, i), (x, y, g_(sc, x, y)), a, "a hide laced in a frame to dry", big=True)
    for i, (x, y) in enumerate(((-6.2, -4.2), (-1.0, -5.6), (6.6, -2.4))):
        sc.put("SmokePot", smoke_pot(P) if i == 0 else None, (x, y, g_(sc, x, y)+.12), i*2., "a pot of marshweed that smoulders against the flies")
        sc.fires.append(dict(id=f"smoke-pot{i}", kind="smoke", at=[x, y, g_(sc, x, y)+.64], fixture="ARGWfSmokePot", what="grey and low, day and night"))

    f = np.array([.6, -2.0, 0])
    f[2] = g_(sc, *f[:2])-.03
    sc.put("CampHearth", F.hearth(P, .66, 4), f, .3, "the camp's hearth")
    sc.fires.append(dict(id="camp-fire", kind="cook", at=r3(f+[0, 0, .24]), width=.80, light=True, fixture="ARGWfCampHearth"))
    for i, a in enumerate((-2.5, -.7, .9)):
        p = f+spin(a) @ np.array([1.75, 0, 0])
        sc.put("BenchCamp", F.bench(P, 1.6, .44, .38, 3, .45)[0] if i == 0 else None, (*p[:2], g_(sc, *p[:2])-.02), a+TAU/4, "a seat of bundled reed")
    sc.put("MeatPit", pit(P), (-6.6, 4.9, g_(sc, -6.6, 4.9)-.02), .4, "a wooden lid over the meat pit")
    sc.put("BoneHeap", heap(P), (4.4, 7.8, g_(sc, 4.4, 7.8)-.05), .0, "clean bones, thrown in one place")
    sill = mesh.Mesh()                                      # a roll of reed along the foot of its end wall, two snapped ribs that lean by it, and teeth on a cord over the door
    for s_ in (-1, 1):
        q0, q1 = (b+[LINE[0][0], LINE[0][1], 0]+spin(look) @ np.array([x_, s_*y_, 0]) for x_, y_ in ((.34, .95), (-.35, WIDE[0]+.55 if np.ndim(WIDE) else 2.9)))
        q0, q1 = (q*[1, 1, 0]+[0, 0, g_(sc, *q[:2])+.24] for q in (q0, q1))
        cover.bundle(sill, [q0, (q0+q1)/2+[0, 0, .02], q1], .13, P.fibre, tie=.5, sides=10, seed=5+s_, row="reed", col=P.age(.5)*.8, rope=.016, turns=3)
        for j, (e_, l_) in enumerate(((.62, 1.5), (.95, 1.1))):
            f_ = q0+(q1-q0)*e_+spin(look) @ np.array([.30+.1*j, 0, 0])
            O.rib(sill, P, f_-[0, 0, .3], f_+spin(look) @ np.array([-.55, 0, 0])+[0, 0, l_], .16, .085, 90+j+s_, broken=.8)
    tooth = craft.sag(np.array([0, -.52, 0]), np.array([0, .52, 0]), .22, 9)
    craft.rope(sill, [b+[LINE[0][0], LINE[0][1], 2.05]+spin(look) @ (np.asarray(q_)+[.30, 0, 0]) for q_ in tooth], .010, P.fibre, sides=5)
    for j, q_ in enumerate(tooth[1:-1]):
        p_ = b+[LINE[0][0], LINE[0][1], 2.05]+spin(look) @ (np.asarray(q_)+[.31, 0, -.01])
        beasts.bone(sill, [p_, p_-[0, 0, .07], p_-[0, 0, .15]+spin(look) @ np.array([.02, 0, 0])], np.array([.018, .014, .002]), P.bone, sides=6, col=np.array((.95, .9, .78)), seed=j)
    sc.put("SillRoll", sill, (0, 0, 0), 0., "a roll of reed along the foot of the wall, ribs leant by it, teeth over the door", big=True)
    sc.put("BoneStrings", F.strings(P, 7, 1.3, 1.9, 4, "bone"), b+[LINE[0][0], LINE[0][1], 0]+spin(look) @ np.array([.35, 0, 2.72]), look+TAU/4, "bones on cords over the door")
    for i, (x, y, a) in enumerate(((-16.4, .8, 1.1), (17.0, -1.2, 2.4))):
        sc.put("BoatOld", A.boat(P, 4.8, 1.1, 6, age=.75) if i == 0 else None, (x, y, 0), a, "an old boat of bundled reed")
        sc.put(f"Moor{i}", A.moor(P, 2.2, 1.0, i, to=((1.6, -.8), (-1.5, .6))[i]+(.4,)), (x+(-1.6, 1.8)[i], y+1.2, 0), 0., "a mooring stake")
    sc.put("Weir", D.weir(P, [(13.2, 4.2), (15.4, 5.6), (17.8, 6.2), (20.2, 5.8)], -1.8, .75, 3, broken=.2), (0, 0, 0), 0., "stakes and withies that turn the fish", big=True)
    sc.put("Stairs", works_plank(P), (-17.9, -3.4, 0), .35, "a trunk laid to land by")
    sc.lamp("LampPost", F.lamp(P, "post", seed=2), (-12.6, 4.4, g_(sc, -12.6, 4.4)), .8, "lamp-post", what="a gourd lamp on a post")
    for i, (x, y, r, n) in enumerate(((-11.6, 6.8, 1.0, 12), (-14.6, 6.0, 1.2, 14), (-7.6, 8.6, 1.0, 10), (6.4, 6.6, .9, 10), (-10.0, 8.8, 1.2, 12))):
        sc.stand([(x, y, r, n)], 30+i, f"camp{i}", (1.3, 2.2))
    sc.drift([(-19.0, -14.6, .3), (-15.4, -17.0, 1.7), (17.6, 12.8, .9), (14.0, 14.6, 2.4)], P, 3)
    sc.frame(((-20, -20), (-1, -3)), ((21, 16), (2, 1)), n=14)
    sc.far(islets(14, 42, 62, 5), 5, trees=3.8)
    # ---- the reed they hide in
    g = np.random.default_rng(14)
    n = 0
    while n < 130:
        x, y = g.uniform(-34, 34), g.uniform(-28, 28)
        z = float(shore(x, y))
        if -1.3 < z < .22 and not (-19 < x < -14 and -6 < y < 4) and not (12 < x < 21 and -5 < y < 7) and not (-13 < x < 8 and -16 < y < -8):
            sc.plants.append(dict(id=f"reed{n}", kind="reed", at=[x, y, z], tall=round(float(g.uniform(2.3, 3.1)), 2), turn=0.))
            n += 1
    for i in range(60):                                     # the river's own growth along the false bank's foot
        x = -14+22.5*i/59+float(g.uniform(-.4, .4))
        y = float(np.interp(x, [-15., -10.6, -5.4, 0., 5.4, 9.8], [-10.9, -13.3, -14.5, -14.4, -13.1, -10.7]))+float(g.uniform(-.5, .3))
        z = float(shore(x, y))
        if z < .2:
            sc.plants.append(dict(id=f"foot{i}", kind="reed", at=[x, y, z], tall=round(float(g.uniform(1.2, 2.4)), 2), turn=0.))
    from embreex.mesh_construction import TriangleMesh
    from embreex.rtcore_scene import EmbreeScene
    E = EmbreeScene()
    TriangleMesh(E, np.concatenate([q[0] for rows in bank.parts.values() for q in rows]).astype("f4"))
    top = lambda x, y: 9-float(E.run(np.array([[x, y+.4, 9]], "f4"), np.array([[0, 0, -1]], "f4"), query="DISTANCE")[0])+.34
    for i, (x, y) in enumerate(((-12.6, -8.3), (-8.0, -10.6), (-2.4, -11.4), (3.0, -10.8), (5.4, -9.9))):
        for y_ in np.arange(y-1.6, y+1.2, .1):              # each rooted where the turf bears it on every side, the lowest such place
            z = [top(x+a, y_+b) for a, b in ((0, 0), (.5, 0), (-.5, 0), (0, .5), (0, -.5))]
            if min(z) > 1.6 and max(z)-min(z) < .5:
                sc.plants.append(dict(id=f"willow{i}", kind=("shrub", "fern", "leafy")[i % 3], at=[x, float(y_), min(z)-.03], tall=(1.7, .9, 1.3)[i % 3], turn=0.))
                break
        else:
            print("no ground for a plant at", x, y)
    sc.rooms = [rib_hall(), hut_room()]
    return sc


def bare(P):
    from dataclasses import replace
    P = replace(P, fibre=replace(P.fibre, coat=False))          # nobody comes close to these lashings
    m = mesh.Mesh()
    t = np.linspace(0, 1, 13)
    line = np.array([(4.8+9.6*q, -.5-7.4*q**1.35, 3.62-3.5*q**1.25) for q in t])
    O.spine(m, P, line, .30, 4, .60)
    for i in range(1, 11):
        q = i/11.5
        p = np.array([4.8+9.6*q, -.5-7.4*q**1.35, 3.55-3.5*q**1.25])
        d = np.array([9.6, -10.*q**.35, 0])
        o = np.array([-d[1], d[0], 0])/np.hypot(*d[:2])
        w = 2.3*(1-q)**.55+.25
        for s in (-1, 1):
            if (i, s) in ((3, 1), (6, -1), (9, 1)):
                O.rib(m, P, p*[1, 1, 0]+o*s*w-[0, 0, .75], p, .5*(1-q), .15*(1-.4*q), i, broken=.45)
            elif p[2] > .3:
                L = O.rib(m, P, p*[1, 1, 0]+o*s*w-[0, 0, .75], p, .5*(1-q), .15*(1-.4*q), i)
                for a, b in zip(L[::4], L[4::4]):
                    m.hull(np.array([v+e for v in (a, b) for e in np.vstack((np.eye(3), -np.eye(3)))*.12]))
    return m


def shore_at(x, y): return float(shore(x, y))


def false_bank(P, line):
    """Turf over wattle on its river side; behind it a gallery with a mat roof, benches, and slits with flaps."""
    m = W.run(P, line, 4.6, 2.35, skin="turf", sec="slope", ends=(None, None), slope=True, bands=False, bays=8, seed=2)
    L = np.array(line, float)
    path = W.Path([(*p, 0) for p in L], 4.6, 2.35, bays=8)
    S, out = path.skin("slope")
    # the turf runs on down under the water
    from fields import turf
    away = lambda u: np.asarray(out(u, .1))*[1, 1, 0]
    turf(m, lambda u, t: S(u, .07)+away(u)*(.55*(1-t)**.7+.13)-Z*1.15*(1-t), lambda u, t: unit(away(u)+Z*.5), P, seed=9)
    # Support the apron down to the submerged toe, beyond the heaped earth.
    for i in range(24):
        edge = [S(u,.07)+away(u)*(.55*(1-t)**.7+.13)-Z*1.15*(1-t)
                for u in (i/24,(i+1)/24) for t in (0,.7,1)]
        m.hull(np.array([p+Z*d for p in edge for d in (-.18,.04)]))
        # The grass lip projects past the thin wattle and the bent apron.
        # Give the first handspan of turf its own sloping support.
        # At the eastern end the bare slope runs into the approach path.
        # Stop the turf support before the path, leaving a full bay open.
        if i < 3:
            continue
        lip = [S(u,s)+out(u,s)*.16 for u in (i/24,(i+1)/24) for s in (0,.075)]
        m.hull(np.array([p-Z*d for p in lip for d in (0,.26)]))
    # the wattle that holds it up, seen from the gallery
    for i in range(16):
        u0, u1 = i/16, (i+1)/16
        cover.skin(m, lambda u, t: S(u0+(u1-u0)*u, .02+.98*t)-np.asarray(out(u0, .02+.98*t))*.16*(1-t**6), P.fibre, "mat", lambda u, t: -np.asarray(out(u0+(u1-u0)*u, .02+.98*t)), wide=1., col=P.age(.5)*(.80 if i % 2 else .68), seed=i)
        foot = lambda u, t: S(u0+(u1-u0)*u, .02)-np.asarray(out(u0, .02))*.16-Z*1.3*(1-t)          # and on down into the bank it stands on
        cover.skin(m, foot, P.fibre, "mat", lambda u, t: -np.asarray(out(u0, .02))*[1, 1, 0], wide=1., col=P.age(.5)*.6, seed=i, both=True)
    U_, Q_ = np.linspace(.004, .996, 33), np.linspace(0, 1, 7)          # earth thrown up inside against the wattle, so that whoever waits there stands dry
    def heaped(u, q):
        p, f, l, w, h = path.at(u)
        a = S(u, .02)-np.asarray(out(u, .02))*.10
        b = p-l*(w-1.9)
        x, y = (a*(1-q)+b*q)[:2]
        g_ = shore_at(x, y-.4)-.34
        return np.array([x, y, max(g_-.10*q**3, .22*(1-q)**1.5+max(g_, -.16)*q+.05*math.sin(u*41)*math.sin(q*7)*(1-q))+(.02 if q < .9 else -.06)])
    E_ = np.array([[heaped(u, q) for u in U_] for q in Q_])
    k_ = np.cross(E_[1, 1]-E_[1, 0], E_[2, 0]-E_[1, 0])[2] < 0
    m.grid(P.earth, E_, E_[..., :2]/2.2, np.array([[np.array((.20, .19, .17))*(1+.9*q)*(.85+.2*math.sin(u*57+q*5)) for u in U_] for q in Q_]), True, flip=bool(k_))
    for i in range(16):
        c_ = [heaped(u, q) for u in (i/16+.004, (i+1)/16-.004) for q in (0, .5, 1)]
        m.hull(np.array([*c_, *[v-[0, 0, .5] for v in c_]]))
    for i in range(9):
        u = min(max(i/8, .01), .99)
        W.rib(m, P, [S(u, t)-np.asarray(out(u, t))*.24 for t in np.linspace(.02, 1, 9)], .075, "pole", i, .5)
        p, f, l, w, h = path.at(u)
        e = p-l*(w+2.0)                                       # the landward posts and the roof they carry
        works.pole(m, e-Z*.4, e+Z*2.30, .075, P.wood, seed=i, sides=7)
        m.solid(e+Z*1.1, (.16, .16, 2.3))
        r_ = S(u, 1.)-np.asarray(out(u, 1.))*.24
        works.pole(m, r_+l*.45-Z*.03, e-l*.45+Z*2.16, .062, P.wood, seed=i+20, sides=6)
        craft.bind(m, r_, l, .085, 4, P.fibre, .016)
        if i < 8:
            v = path.at(min((i+1)/8, .99))
            works.pole(m, e+Z*2.24-f*.12, v[0]-v[2]*(v[3]+2.0)+Z*2.24+f*.12, .05, P.wood, seed=i+40, sides=6)
        craft.bind(m, e+Z*2.16, Z, .078, 4, P.fibre, .014)
    for i in range(8):
        a, b = path.at(i/8), path.at((i+1)/8)
        k0, k1 = max(0, i/8-.012), min(1, (i+1)/8+.012)
        a, b = path.at(k0), path.at(k1)
        q = [S(k0, 1.)+a[2]*.30+Z*(.05+.03*(i % 2)), S(k1, 1.)+b[2]*.30+Z*(.05+.03*(i % 2)), b[0]-b[2]*(b[3]+2.4)+Z*2.24, a[0]-a[2]*(a[3]+2.4)+Z*2.24]
        sag = .06+.05*(i % 3)
        cover.mat_over(m, q, P.fibre, sag=sag, fringe=.30, seed=i, col=P.age((.35, .7, .5)[i % 3])*(.95, .8, .9)[i % 3])
        m.hull(np.array([p-Z*h for p in q for h in (.01,.085)]))
        # A split cane supports each meeting of the mats under their sag.
        for first,last in ([(q[0],q[3])] + ([(q[1],q[2])] if i == 7 else [])):
            works.pole(m,first-Z*.115,last-Z*.115,.047,P.wood,seed=i,sides=5)
        craft.rope(m,craft.sag(q[0]-Z*.14,q[1]-Z*.14,.08,8),.032,P.fibre,sides=5,tail=False)
    for i, u in enumerate((.14, .32, .55, .76)):            # what is kept behind it for a long wait: a seat, arrows by the sheaf, spears, water
        p, f, l, w, h = path.at(u)
        q, a = p-l*(w-.75), math.atan2(f[1], f[0])
        z_ = shore_at(q[0], q[1]-.4)-.34
        m.add(F.bench(P, 1.7, .42, .38, 3+i, .5, near=False)[0], (*q[:2], z_), a)
        q = p-l*(w-(.75, 2.6, .9, 2.4)[i])+f*(1.5, -1.2, 1.9, .6)[i]
        m.add(L_.cluster(P, 30+i*7, (5, 3, 4, 6)[i]), (*q[:2], max(.16, shore_at(q[0], q[1]-.4)-.30)), a+(0, 1.9, .5, 2.6)[i])
        if i % 2:
            m.add(F.creel(P, 1.0, .32, i, lie=i > 1), (*(p-l*(w-1.6)+f*.4)[:2], shore_at(*(p-l*(w-1.6)+f*.4)[:2])-.34), a+.7)
            rail = p-l*(w+2.0)+f*1.4+Z*1.62
            m.add(L_.pegs(P, 1.5, ("coil", "net", "bag"), i), rail, a+TAU/2)
            # Suspend both ends from the actual eave beam, even at a bend.
            for side in (-1,1):
                toe = rail+f*(.60*side)-l*.02
                seats = []
                for k in range(9):
                    pt,_,normal,radius,_ = path.at(min(max(k/8,.01),.99))
                    seats.append(pt-normal*(radius+2.)+Z*2.24)
                def anchor(x,y):
                    return x+(y-x)*np.clip((toe-x)@(y-x)/((y-x)@(y-x)),0.,1.)
                head = min((anchor(x,y) for x,y in zip(seats,seats[1:])),
                           key=lambda v: np.linalg.norm(v-toe))
                craft.rope(m,[toe,head],.022,P.fibre,"bark",sides=6,tail=False)
        q = p-l*(w+1.85)+f*.30
        for j in range(4):
            works.pole(m, (*(q+f*.10*j)[:2], shore_at(q[0], q[1]-.4)-.36), q*[1, 1, 0]-l*.12+f*(.10*j-.08)+Z*(2.12+.2*(j % 2)), .017, P.wood, seed=j, sides=5)
    for u, z in ((.20, .62), (.44, .60), (.68, .62), (.86, .6)):       # a slit, dark, under a lifted flap of turf
        t = z
        n = np.asarray(out(u, t))
        p, f = S(u, t)+n*.22, path.at(u)[1]
        v = np.cross(f, n)
        v = v if v[2] > 0 else -v
        c = [p-f*.42-v*.07, p+f*.42-v*.07, p+f*.42+v*.07, p-f*.42+v*.07]
        m.poly(P.earth, c if np.cross(c[1]-c[0], c[2]-c[1]) @ n > 0 else c[::-1], None, .06)
        works.pole(m, p-f*.55+v*.12+n*.05, p+f*.55+v*.12+n*.05, .05, P.wood, seed=int(u*9), sides=6)
        cover.skin(m, lambda a_, b_: p+f*(a_-.5)*1.1+v*(.12+.02*b_)+n*(.06+.34*b_), BASE["skin"], "hide", v, wide=.5, col=(.30, .30, .16), both=True)
        works.pole(m, p+v*.13+n*.38, p-v*.05+n*.05, .018, P.wood, sides=4)
    return m


def poles(P):
    m = mesh.Mesh()
    for y in (-2.3, 0, 2.3):
        works.pole(m, (2.0, y, -.3), (2.02, y, 2.42), .07, P.wood, seed=int(y*3), sides=7)
        craft.bind(m, (2.02, y, 2.3), Z, .07, 4, P.fibre, .014)
        m.solid((2., y, 1.2), (.15, .15, 2.4))
    works.pole(m, (2.02, -2.7, 2.44), (2.02, 2.7, 2.44), .06, P.wood, seed=4)
    return m


def hide_frame(P, seed):
    m = mesh.Mesh()
    w, h = 1.9, 2.1
    for x in (-w/2, w/2):
        works.pole(m, (x, .30, -.25), (x*.94, -.12, h+.15), .045, P.wood, seed=seed+int(x*3))
    for z in (.32, h):
        works.pole(m, (-w/2-.15, .26-.18*z, z), (w/2+.15, .26-.18*z, z), .040, P.wood, seed=seed+int(z*4))
        for x in (-w/2, w/2):
            craft.wrap(m, (x*.97, .26-.18*z, z), Z, .11, .11, 4, P.fibre, .012)
    edge = lambda u, t: (.10+.10*math.sin(u*9+seed)*math.sin(t*7))*(1 if t in (0, 1) else .4)
    S = lambda u, t: np.array([(u-.5)*(w-.42)*(1-.22*math.sin(math.pi*t)**2*(1 if 0 < u < 1 else .75)), .16-.18*(.5+1.45*t)+.04*math.sin(3*u), .5+edge(u, t)+(h-.75)*t])
    import lived as L
    points = []
    def pin(x,y):
        p = S(np.clip(x/1.62+.5,0,1),np.clip(y/1.52+.5,0,1))
        points.append(p)
        return p
    for q in (1, -1):                                       # the skin's own outline, pegged by its legs and its neck, hair to the one side and scraped on the other
        L.pelt(m, P, lambda px, py, q=q: pin(px,py)+np.array([0, .010*q, 0]), 1.62, 1.52, ((.62, .44, .30), (.50, .34, .22), (.70, .52, .36))[(seed+(q > 0)) % 3], seed, lambda px, py, q=q: np.array([0, q, .1]))
    for u, t in [(q, e) for q in np.linspace(.04, .96, 7) for e in (0, 1)]+[(e, q) for q in np.linspace(.1, .9, 6) for e in (0, 1)]:
        p = S(u, t)
        e = np.array([(-1 if u == 0 else 1)*w/2*.97, .26-.18*p[2], p[2]]) if u in (0, 1) else np.array([p[0]*1.1, .26-.18*(.32 if t == 0 else h), .32 if t == 0 else h])
        # Seat the lace on the shaped hide, just inside its ragged edge.
        target = p*.92+S(.5,.5)*.08
        p = points[np.argmin(np.linalg.norm(np.asarray(points)-target,axis=1))]
        craft.rope(m, [p,e], .012, P.fibre, sides=5, tail=False)
    m.solid((0, .05, h/2), (w, .35, h))
    return m


def smoke_pot(P):
    m = wares.jar(P.goods, "ware1", .52, .26, seed=3)
    for i in range(7):
        a = i*.9
        cover.bundle(m, [(.05*math.cos(a), .05*math.sin(a), .36), (.17*math.cos(a), .17*math.sin(a), .56+.03*(i % 3))], .035, P.fibre, tie=.3, sides=5, col=(.20, .24, .14), rope=0, brush=(False, True), seed=i)
    return m


def pit(P):
    m = mesh.Mesh()
    from shapely.geometry import Point
    cover.boards_over(m, Point(0, 0).buffer(.95, quad_segs=5), (1, 0), .16, P.wood, w=.26, thick=.07, seed=3)
    for y in (-.45, .45):
        works.pole(m, (-.8, y, .21), (.8, y, .21), .05, P.wood, seed=int(y*5))
    cover.bundle(m, [W.spin(a)*1.02+Z*.06 for a in np.linspace(0, TAU, 17)], .13, P.fibre, tie=.5, sides=7, col=P.age(.55))
    craft.rope(m, [(-.25, 0, .18), (-.12, 0, .32), (.12, 0, .32), (.25, 0, .18)], .022, P.fibre)
    m.solid((0, 0, .1), (1.7, 1.7, .2))
    return m


def heap(P):
    m, g = mesh.Mesh(), np.random.default_rng(6)
    for i in range(18):
        a, r = g.uniform(0, TAU), 1.1*math.sqrt(g.random())
        p = np.array([r*math.cos(a), r*math.sin(a), .10+.34*(1-r/1.1)*g.uniform(.5, 1.2)])
        d = W.spin(g.uniform(0, TAU))*g.uniform(.32, .60)+Z*g.uniform(-.06, .12)
        k = g.uniform(.040, .068)
        O.beasts.bone(m, [p-d,p-d*.8,p+Z*.025,p+d*.8,p+d], np.array([1.35,1,.86,1,1.24])*k, P.bone, sides=8, knob=(1.24,1.45), col=O.BONE*g.uniform(.7,1.05), seed=i)
    m.add(O.skull(P, .9, 5, .2, teeth=False), (.35, -.2, .28), 2.2)
    return m


def works_plank(P):
    m = mesh.Mesh()
    works.pole(m, (-2.2, 0, -.16), (2.6, 0, .42), .20, P.wood, seed=3, sides=8)
    works.pole(m, (-2.0, .38, -.18), (2.5, .42, .40), .18, P.wood, seed=5, sides=8)
    m.hull(np.array([(x, y, z+d) for x, z in ((-2.2, .02), (2.6, .58)) for y in (-.2, .6) for d in (0, -.3)]))
    return m


# ---------------------------------------------------------------------------------------------- the rooms
def rib_hall():
    line = np.array(LINE)
    m = W.run_inside(P, LINE, WIDE, HIGH, sec="loaf", skin="hide", ends=("door", "wall"), age=AGE, seed=3, bays=6, windows=((.42, -1), (.75, -1)), hole=.55, floor="mat", purlins=True)
    path = W.Path([(*p, 0) for p in LINE], np.array(WIDE)-.48, np.array(HIGH)-.24, bays=6)
    top = [path.at(u)[0]+Z*(path.at(u)[4]-.20) for u in np.linspace(.01, .99, 13)]
    O.spine(m, P, top, .22, 1, .62)
    r = Room("RibHall", "The long house in the ribs", m, (6.4, 2.0), 3.6, "the herb-wife's band", "hall", "eight hunters sleep between the ribs of what their grandparents killed", "leviathan-camp")
    d0 = (line[1]-line[0])/np.linalg.norm(line[1]-line[0])
    r.door("rib-hall", (*(line[0]+d0*.10), 0), math.atan2(-d0[1], -d0[0]), "LeafSkin", "out to the skull")

    def at(u, side, d):                                     # d metres in from the wall on one side; yaw to stand with its back to it
        p, f, l, w, h = path.at(u)
        a = math.atan2(f[1], f[0])
        return p+l*side*(w-d), a+(0 if side > 0 else math.pi)
    p, f, l, w, h = path.at(.55)
    r.add(F.hearth(P, .60, 4), p, .4)
    r.fires.append(dict(id="hearth", kind="cook", at=r3(p+[0, 0, .22]), width=.74, light=True, fixture="built in"))
    for i, (u, s) in enumerate(((.27, 1), (.43, 1), (.70, 1), (.70, -1), (.875, 1), (.875, -1))):
        q, a = at(u, s, .62)
        r.add(F.berth(P, 1.85, .84, .34, i), q, a, id=f"bed{i+1}")
    for i, k in enumerate(("bark", None, "red", None, "bark", "teal")):
        if k:
            r.bed(f"bed{i+1}", P, k, 1.85, .84, .34, i, long=.55, tone=np.array(L_.CLOTHS[k])*.7)
        else:
            r.fur(f"bed{i+1}", P, (.46, .30, .19), i+11, 1.05, 1.5, h=.30, along=.05, over=.50)
    on = lambda u, s, z: (lambda k: path.skin("loaf")[0](u, k if s > 0 else 1-k)-path.skin("loaf")[1](u, k if s > 0 else 1-k)*.13)(W._height_s(path, "loaf", u, z))
    for i, (u, s, what) in enumerate(((.18, 1, ("coil", "bag", "teeth")), (.27, 1, ("net", "coil")), (.60, 1, ("bag", "coil", "teeth")), (.84, 1, ("coil", "bark", "bag")), (.66, -1, ("teeth", "bag", "coil")), (.92, -1, ("net", "coil")))):
        p, f, l, w, h = path.at(u)
        m.add(L_.pegs(P, 1.25 if len(what) == 3 else .85, what, i), on(u, s, 1.72), math.atan2(l[1]*s, l[0]*s)-TAU/4)
    for i, (u, s) in enumerate(((.585, 1), (.75, -1))):      # what they are proudest of, pegged to the wall
        p, f, l, w, h = path.at(u)
        L_.pelt(m, P, lambda px, py, u=u, s=s, f=f: on(u+px/path.L, s, 1.62+py), 1.05, 1.35, ((.52, .30, .16), (.34, .28, .24))[i], 4+i, lambda px, py, l=l, s=s: -l*s+Z*-.1)
    for i, (u0, u1, s) in enumerate(((.08, .20, 1), (.22, .34, -1), (.44, .54, 1), (.56, .68, -1), (.80, .92, 1), (.38, .50, -1))):
        q0, q1 = (path.at(u)[0]+path.at(u)[2]*s*path.at(u)[3]*.62+Z*path.at(u)[4]*.80 for u in (u0, u1))
        L_.line(m, P, q0, q1, ("fish", "herb", "both", "fish", "herb", "fish")[i], 20+i)
    m.add(L_.scraped(P, .85, 1.2, 5), *(lambda q: (q[0], q[1]))(at(.555, 1, .30)))
    m.add(L_.rolls(P, 4, 1.2, .10, 8), *at(.955, -1, .52))
    r.smoke("hearth-smoke", path.at(.55)[0]+Z*.9)
    r.fill(4, 4, *at(.115, 1, .42)), r.fill(3, 4, *at(.955, 1, .46))
    for k, u, s in (("Baskets", .36, 1), ("Sacks", .62, 1), ("Baskets", .80, -1)):          # what the band owns stands wherever a rib leaves a corner
        q_, a_ = at(u, s, .06)
        r.dress(k, q_, a_)
    for k, u, s, z in (("Mats", .36, 1, 1.75), ("Netting", .12, -1, 2.0), ("Coils", .355, -1, 1.80), ("Mats", .80, -1, 1.70)):
        r.dress(k, on(u, s, z), math.atan2(*(path.at(u)[2]*s)[1::-1])-TAU/4)
    for u, a_ in ((.47, .2), (.64, -.15), (.20, .1)):          # mats one over another down the middle, their ends worn loose
        p, f, l, w, h = path.at(u)
        r.dress("Rugs", p*[1, 1, 0]+l*(.2 if u > .5 else -.2), math.atan2(f[1], f[0])+a_)
    r.litter(P, 330, lambda g: (lambda u, k: tuple((path.at(u)[0]+path.at(u)[2]*path.at(u)[3]*k)[:2]))(g.uniform(.03, .97), g.uniform(-.9, .9)), 6, .38)
    for u, o in ((.355, .55), (.795, .62)):
        p, f, l, w, h = path.at(u)
        r.add(F.curtain(P, 2*w-.35, 2.05, int(u*9), "bark", open_=o), p, math.atan2(l[1], l[0]))
    q, a = at(.245, -1, .50)
    r.add(F.counter(P, 1.7, .56, .86, 3), q+(path.at(.245)[2])*.55, a+math.pi, id="counter")
    q, a = at(.44, -1, .46)
    r.add(F.low_table(P, 1.5, .62, .40, 5), q, a, id="skinning")
    q, a = at(.555, -1, .55)
    r.add(F.hung_shelf(P, 1.2, .32, 1.0, 2, .42, 3), q+Z*2.35, a, id="shelf")
    m.add(F.strings(P, 6, .8, 1.5, 5, "bone"), path.at(.12)[0]+Z*2.62, .5)
    r.hold(*[path.at(.12)[0]+Z*2.64+spin(.5) @ np.array([x, 0, 0]) for x in (-.7, .7)])
    m.add(O.skull(P, 1.0, 7, .3), path.at(.985)[0]-path.at(.985)[1]*.72+Z*1.30, math.atan2(path.at(.985)[1][1], path.at(.985)[1][0])+TAU/4)
    e_ = (path.at(.985)[0]-path.at(.985)[1]*.72)*[1, 1, 0]          # it stands on a post, lashed
    works.pole(m, e_, e_+Z*1.52, .065, P.wood, seed=3)
    craft.bind(m, e_+Z*1.34, Z, .066, 5, P.fibre, .014)
    for i, u in enumerate((.21, .40, .82)):
        r.lamp(F.lamp(P, "rope", .55, i), path.at(u)[0]+Z*(path.at(u)[4]-.25), i*1., f"lamp{i+1}")
    g = np.random.default_rng(8)
    for i, u in enumerate((.19, .31, .47, .63, .69, .77, .90)):         # herbs and joints hung to dry from the purlins
        p, f, l, w, h = path.at(u)
        q = p+l*(1 if i % 2 else -1)*w*.50+Z*(h*.86)
        for j in range(3):
            a = q+f*(j-1)*.26
            craft.rope(m, [a, a-Z*.2], .009, P.fibre, sides=3, tail=False)
            r.hold(a)
            TH.hang(m, f"HungHerb{(i+j) % 5}" if (i+j) % 3 else "HungMeat0", a-Z*.2, float(g.uniform(0, 6)))
    r.day("smoke-hole", path.at(.55)[0]+Z*3.3, 5., .8, what="the day in the smoke hole")
    for i, b_ in enumerate(("bed1", "bed3", "bed6")):
        r.fur(b_, P, ((.40, .29, .20), (.52, .36, .22), (.34, .24, .18))[i], 4+i, h=.34)
    r.goods("wares", dict(on="counter"), "for sale", ITEMS["salve"], "black grease that hides a hunter's smell, poisons, and the herbs for both", "full", owner="the herb-wife")
    r.goods("wares2", dict(on="counter.under"), "stores", ITEMS["hides"][:2]+ITEMS["hunt"][:2], "pelts she has taken in trade", "full", owner="the herb-wife")
    r.goods("skins", dict(on="skinning"), "tools", ITEMS["hunt"], "a knife, claws and tusks sorted by size", "full")
    r.goods("shelf0", dict(on="shelf.tier0"), "household", ITEMS["bowls"], "bowls and a drum of oil", "full")
    r.goods("shelf1", dict(on="shelf.tier1"), "household", ITEMS["curios"], "a skull that nobody will explain", "full")
    for i, (n, u, s, why) in enumerate((("murk jar", .065, 1, "water, kept by the door"), ("wicker basket", .07, -1, "marshweed for the pots"), ("tied sack", .385, -1, "salt for the meat"), ("wide jar", .345, 1, "fat, rendered"), ("tied sack", .97, 1, "dried roots"), ("rope coil", .625, -1, "snares and their cord"), ("small lidded basket", .20, 1, "feathers for the arrows"), ("murk jar", .515, 1, "water"), ("wicker basket", .785, -1, "clothes"))):
        p, f, l, w, h = path.at(u)
        r.by_wall(f"store{i+1}", n, math.atan2(l[1]*s, l[0]*s), why, start=p[:2], skip=.8)
    r.left = [dict(id="way", at="zone:A", why="the way down the middle stays open: they go out at night without a lamp")]
    r.gives = [dict(kind="service", what="fly-grease, a black salve that makes its wearer far harder to notice", new=True), dict(kind="service", what="they buy pelts and raw meat", new=True)]
    r.people = [dict(who="the herb-wife", at="counter", side="back", does="sells")]
    return r


def hut_room():
    m, ends = W.round_inside(P, 2.3, 2.9, "hump", doors=(-TAU/4,), age=.62, seed=5, windows=((2.5-TAU/4, 1.35),), ribs="pole", floor="earth", bays=8, hoops=2)
    for i, (x, y, a, w_, d_) in enumerate(((-.05, .10, .12, 1.4, .9), (.30, -.85, 1.35, 1.0, .75), (-.70, -.45, -.5, .9, .7))):
        W.torn_mat(m, P, (x, y), a, w_, d_, .012+.006*i, 3+i, (.8, .62, .72)[i])
    r_rags = []
    for i, (x, y, a, w_, d_) in enumerate(((-.35, -.30, .5, 1.1, .8), (.55, .05, 1.9, .9, .7), (.15, .85, .2, 1.2, .6))):
        r_rags.append(lambda q, x=x, y=y, a=a, w_=w_, d_=d_, i=i: L_.floor_rag(q, P, (x, y), a, w_, d_, .026+.003*i, 31+i, (.50, .62, .42)[i]))
    W.rafters(m, P, W.Turn(2.06, 2.66, "hump"), 1.72, 2.50, 9, 4)

    r = Room("HuntersHutRoom", "Two hunters' hut", m, (1.6, 1.6), 2.6, "two hunters", "home", "two brothers sleep here with their bows and what they killed this week", "leviathan-camp")
    r.apart("Battens", lambda: W.battens(mesh.Mesh(), P, W.Turn(2.06, 2.66, "hump"), 1.75, 2.48, 7, .06, 4), (0, 0, 0))
    r.door("hunters-hut", *ends[0], "LeafSkin", "out to the camp")
    for i, q in enumerate((.42, 2.72)):
        r.add(F.berth(P, 1.75, .74, .28, 5+i), spin(q) @ np.array([1.50, 0, 0]), q-TAU/4, id=f"bed{i+1}")
    r.add(F.low_table(P, w=.66, h=.32, seed=4, round=True), (0, .25, 0), 0., id="table")
    r.lamp(F.lamp(P, "rope", .5, 3, .7), (0, .2, 2.5), 0., "lamp1")
    T = W.Turn(2.06, 2.66, "hump")
    for i, (a, what) in enumerate(((TAU/4+.38, ("coil", "net", "teeth")), (TAU/4-.45, ("bag", "coil", "gourd")))):
        m.add(L_.pegs(P, 1.0, what, i), *L_.wall(T, a, 1.60, .20))
    for i in range(2):
        r.bed(f"bed{i+1}", P, ("bark", "red")[i], 1.75, .74, .28, 3+i, long=.74, tone=np.array(L_.CLOTHS[("bark", "red")[i]])*.8)
        r.fur(f"bed{i+1}", P, ((.50, .34, .22), (.33, .17, .08))[i], i, .74, .92, h=.335, along=.46, over=.40)          # wool first, and a pelt across the feet
    for i, (a0, a1, k) in enumerate(((2.35, 1.75, "fish"), (1.55, .75, "herb"), (3.4, 2.6, "herb"))):
        L_.across(m, P, T, a0, a1, 2.12, k, 4+i, .34)
    def rags():                                             # sacking over the mats, and the chaff that gathers in its folds
        q = mesh.Mesh()
        for f in r_rags: f(q)
        return q
    r.apart("Rags", rags, (0, 0, 0))
    r.apart("Chaff", lambda: L_.litter(mesh.Mesh(), P, 420, lambda g: (lambda a, d: (d*math.cos(a), d*math.sin(a)))(g.uniform(0, TAU), 1.7*math.sqrt(g.uniform(.05, 1))), 16, .55, z=lambda x, y: .030), (0, 0, 0))
    r.apart("Frame", lambda: L_.scraped(P, .62, .86, 3), *L_.wall(T, 1.10, .1, .28))
    L_.on_wall(m, P, T, 2.42, 1.35, .55, .70, (.44, .30, .20), 3)
    r.smoke("pot-smoke", (0, .25, .42))
    r.stores(P, 1.98, 1.66, 2, 4)
    m.add(L_.rolls(P, 3, .8, .065, 7), spin(2.72) @ np.array([1.50, 0, 0])*[1, 1, 0]+[0, 0, .02], 2.72-TAU/4)          # rolled hides kept under a bed
    r.dress("Mats", *L_.wall(T, 2.80, 1.02, .16)), r.dress("Coils", *L_.wall(T, 3.35, 1.62, .16))
    r.dress("Rugs", (.05, -.55, 0), .25)
    r.litter(P, 170, lambda g: (lambda a, d: (d*math.cos(a), d*math.sin(a)))(g.uniform(0, TAU), 1.95*math.sqrt(g.uniform(.05, 1))), 6, .42)
    r.goods("supper", dict(on="table"), "kitchen", ITEMS["meat"], "a joint, a knife and a claw they are carving", "few")
    r.by_wall("sack", "tied sack", TAU/4, "salt for the hides", skip=.7)
    r.by_wall("jar", "murk jar", -.50, "water", skip=.7)
    r.by_wall("basket", "small lidded basket", -2.65, "feathers and gut", skip=.7)
    r.day("window", (-1.2, .9, 1.4), 3.5, .5)
    r.left = [dict(id="floor", at="zone:A", why="there is room for two men and no more")]
    r.gives = [dict(kind="treasure", what="a dead hunter's quiver under the left bed", new=True, at=["bed1"])]
    return r
