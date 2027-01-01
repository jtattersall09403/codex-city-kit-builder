"""What hangs to dry and is taken where it hangs: small models of their own, their zero at the hook. `kits/root-and-sap/items.json` says what each yields.

    herbs.models()      {name: Mesh}: HungHackle, HungFrond, HungSwampLeaf, HungMoss, HungBloom, HungGourds, HungRoots
Tried first: the game's own hung garlic, elves ear and frost mirriam, which are mountain herbs, and fowl and rabbit, which nobody here snares.
"""
import math

import numpy as np

import rootkit as rk
from lite import strand
from rootkit import FIBRE, STRAND, sheet, tube, unit

UP = np.array([0, 0, 1.])
BUNCHES = ("HungHackle", "HungFrond", "HungSwampLeaf", "HungMoss", "HungBloom", "HungHackle")
KIND = dict(          # the leaf's shape, stems, how long, a leaf's length and width, spread, colour, its flowers
    HungHackle=("leaf", 19, .50, (.050, .018), .13, (.62, .70, .36), (.96, .62, .24)), HungFrond=("frond", 22, .54, (.044, .009), .14, (.86, .70, .40)), HungSwampLeaf=("leaf", 20, .46, (.062, .022), .13, (.44, .60, .32)),
    HungMoss=("moss", 34, .54, (.11, .006), .07, (.66, .70, .48)), HungBloom=("leaf", 19, .48, (.046, .016), .14, (.44, .58, .34), (.94, .52, .72)))


def bunch(shape, n, long, leaf, spread, col, bloom=None, seed=1):
    """n stems tied near their cut ends, every leaf its own: a leaf card at arm's length is a card, and this hangs at arm's length."""
    M = rk.mesh.Mesh()
    g = rk.rng(seed)
    tie, col = -.115, np.array(col, float)
    v0, v1 = strand.rise(FIBRE, "reed")
    P, C, NN = [], [], []

    def blade(p, d, out, l, w, c):          # a leaf folded down its middle
        s = unit(np.cross(d, out))
        o = unit(np.cross(s, d))
        a, m, q = p, p+d*l-o*l*.10, p+d*l*.5-o*w*.20          # a pointed oval, cupped down its rib, its tip let fall
        b, b2, e, e2 = (p+d*l*k+s*w/2*v for k, v in ((.26, .82), (.62, .86), (.26, -.82), (.62, -.86)))
        for t in ((a, b, q), (b, b2, q), (b2, m, q), (a, q, e), (e, q, e2), (e2, q, m)):
            P.extend((t, t[::-1])), C.extend(([c*k for k in (.80, 1., .62)], [c*k for k in (.42, .7, .55)])), NN.extend(([o]*3, [-o]*3))
    rk.wand(M, [(0, 0, 0), (.004, 0, tie*.5), (0, 0, tie)], .004, row="rope", sides=3, col=.8)
    for i in range(n):
        a, q = i*2.4, math.sqrt((i+.5)/n)
        d = np.array([math.cos(a), math.sin(a), 0])
        l = long*g.uniform(.72, 1.12)
        S = [UP*(tie+g.uniform(.03, .085))+d*.040*q, UP*tie+d*.013*q, UP*(tie-l*.40)+d*spread*.55*q, UP*(tie-l*.78)+d*spread*(.95+.2*g.random())*q, UP*(tie-l)+d*spread*(1.05+.35*g.random())*q]
        c = col*g.uniform(.66, 1.2)*np.array([g.uniform(.9, 1.15), 1., g.uniform(.8, 1.1)])
        rk.wand(M, S, [.0036, .0036, .0026, .0012], row="bark", sides=3, col=np.clip(c*np.array([.52, .44, .38]), 0, 1))
        m = dict(leaf=10, frond=14, moss=7)[shape]
        for k in range(m):
            t = .30+.70*(k+g.random()*.6)/m          # bare stalk under the tie, leaf below
            p = np.array([np.interp(t, [0, .4, .78, 1.], [S[1][w], S[2][w], S[3][w], S[4][w]]) for w in range(3)])
            b = a+(k % 2*2-1)*g.uniform(.5, 1.5)
            e = np.array([math.cos(b), math.sin(b), 0])
            down = dict(leaf=.9, frond=.55, moss=2.6)[shape]
            blade(p, unit(e-UP*down*g.uniform(.6, 1.3)), unit(e+UP*.8), leaf[0]*g.uniform(.8, 1.45)*(1.2-.4*t), leaf[1]*g.uniform(1.0, 1.7), np.clip(c*g.uniform(1.15, 1.9), 0, 1.6))
        if bloom is not None:
            for k in range(10):          # a head of small flowers
                b = k*2.4
                e = np.array([math.cos(b), math.sin(b), -.5])
                blade(S[4]+UP*g.uniform(-.02, .05)+e*.012*math.sqrt(k), unit(e), UP, .034, .030, np.array(bloom)*g.uniform(.95, 1.5))
    P, C, NN = (np.array(v, float) for v in (P, C, NN))
    M.tris(FIBRE.mat, P, np.stack([P[..., 2]*.5+P[..., 0], np.clip(v0+.02+(P[..., 1]*.12) % .05, v0+.01, v1-.01)], -1), np.clip(C, 0, 1), NN)
    rk.wand(M, [UP*(tie+.020), UP*(tie-.020)], .022, row="rope", sides=8, col=.75)
    return M


def bead(M, c, r, col, squash=1., long=1.):
    import hang
    hang.bead(M, np.asarray(c, float), r, np.asarray(col, float), squash, long, 9)


def gourds(seed=1, r=.145):
    M = rk.mesh.Mesh()
    g = rk.rng(seed)
    c = np.array([0, 0, -.18-r])
    for i in range(3):
        o = np.array([math.cos(i*2.2), math.sin(i*2.2), .55*(i % 2)-.2])*r*.42
        R = r*g.uniform(.50, .62)
        bead(M, c+o, R, np.array([1.15, .78, .34])*g.uniform(.72, 1.1), 1., 1.15)
        tube(M, [c+o+UP*R*1.05, c+o+UP*R*1.35+(R*.12, 0, 0)], [.010, .006], 4, STRAND, (.5, .45, .3), tip=True)
    for i in range(8):
        a = i*math.pi/4
        for w in (-1, 1):
            q = np.linspace(0, 1, 6)
            th = a+w*q*1.2
            R = r*1.12*np.sin(q*math.pi*.93+.12)**.7
            rk.wand(M, np.vstack([np.stack([c[0]+R*np.cos(th), c[1]+R*np.sin(th), c[2]-r*1.1+q*r*2.3], 1), (0, 0, 0)]), .0035, row="rope", sides=3, col=.85)
    return M


def roots(seed=3):
    """Trama and spice roots strung by their heads."""
    M = rk.mesh.Mesh()
    g = rk.rng(seed)
    rk.wand(M, [(0, 0, 0), (.003, 0, -.25), (0, 0, -.50)], .005, row="rope", sides=3, col=.7)
    for i in range(9):
        z, a = -.09-.046*i, i*2.2
        d = np.array([math.cos(a), math.sin(a), 0])
        l = g.uniform(.10, .16)
        c = np.array([.95, .62, .40])*g.uniform(.6, 1.1)
        tube(M, [UP*z+d*.004, UP*(z-.02)+d*.032, UP*(z-l*.6)+d*(.040+.01*math.sin(i)), UP*(z-l)+d*.030], [.010, .019, .013, .003], 6, STRAND, c, tip=True)
    return M


def sapskin():
    """A skin of sap let down on a cord to thicken."""
    M = rk.mesh.Mesh()
    rk.wand(M, [(0, 0, 0), (.003, 0, -.14), (0, 0, -.27)], .009, row="rope", sides=4, col=.8)
    bead(M, (0, 0, -.52), .135, (1.05, .64, .27), .78, 1.9)
    import hang
    hang.bound(M, (0, 0, -.275), (0, 0, 1.), .028, 3, .008, .6, 8)
    return M


def fish(seed=4):
    """Two pond fish on one withy through the gills, split and drying."""
    M = rk.mesh.Mesh()
    g = rk.rng(seed)
    rk.wand(M, [(0, 0, 0), (.003, 0, -.06), (0, .004, -.13)], .005, row="rope", sides=3, col=.7)
    for i, (x, l) in enumerate(((-.035, .36), (.040, .30))):
        q = np.array([0, .05, .14, .30, .48, .66, .80, .88, .94, 1.])
        w = np.array([.012, .030, .046, .060, .056, .038, .018, .016, .040, .058])*l/.34
        t = np.array([.010, .018, .024, .026, .022, .014, .007, .004, .003, .002])
        a = np.linspace(0, 2*math.pi, 11)
        c = np.stack([x+.03*q*(1 if x > 0 else -1)+.008*np.sin(q*5), .012*np.sin(q*4+i), -.05-.03*i-q*l], 1)
        X = np.stack([c[:, None, 0]+w[:, None]*np.cos(a), c[:, None, 1]+t[:, None]*np.sin(a), np.broadcast_to(c[:, None, 2], (10, 11))+.0*a], -1)
        X[-1, :, 2] += -.030*abs(np.cos(a))**1.5
        N = rk.unit(np.stack([np.broadcast_to(np.cos(a)/w[:, None]*.02, (10, 11)), np.broadcast_to(np.sin(a)/t[:, None]*.02, (10, 11)), np.zeros((10, 11))], -1)+1e-9)
        k = np.where(np.cos(a) > .3, 1.0, np.where(np.cos(a) < -.5, .42, .68))[None, :, None]*np.array([.95, .90, .76])*(1+.12*np.sin(q*40))[:, None, None]
        rk.sheet(M, rk.FLESH, X, np.stack([np.broadcast_to(q[:, None]*l, (10, 11)), np.broadcast_to(a[None]*.03, (10, 11))], -1)*2, N, np.clip(k, 0, 1))
        bead(M, (c[1, 0]+.012, c[1, 1]+.016, c[1, 2]), .0055, (.08, .07, .05))
    return M


def models():
    return {**{k: bunch(*v, seed=i+2) for i, (k, v) in enumerate(KIND.items())}, "HungGourds": gourds(), "HungRoots": roots(), "HungSapSkin": sapskin(), "HungFish": fish()}
