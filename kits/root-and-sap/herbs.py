"""What hangs to dry and is taken where it hangs: small models of their own, their zero at the hook. `kits/root-and-sap/items.json` says what each yields.

    herbs.models()      {name: Mesh}: HungHackle, HungFrond, HungSwampLeaf, HungMoss, HungBloom, HungGourds, HungRoots
Tried first: the game's own hung garlic, elves ear and frost mirriam, which are mountain herbs, and fowl and rabbit, which nobody here snares.
"""
import math

import numpy as np

import rootkit as rk
from rootkit import STRAND, sheet, tube, unit

UP = np.array([0, 0, 1.])
BUNCHES = ("HungHackle", "HungFrond", "HungSwampLeaf", "HungMoss", "HungBloom", "HungHackle")
KIND = dict(          # cell of the leaf sheet, sprays, how long, how wide a spray, spread, colour, stalks that show over the tie
    HungHackle=("bush", 13, .40, .17, .115, (1., .74, .42), 9), HungFrond=("fern", 9, .46, .20, .10, (1., .72, .40), 6), HungSwampLeaf=("trails", 13, .42, .15, .10, (.74, .68, .42), 8),
    HungMoss=("beard", 9, .50, .13, .06, (.95, .84, .62), 4), HungBloom=("bush", 10, .34, .15, .11, (.80, .52, .46), 8))


def bunch(cell, n, long, wide, spread, col, stalks, seed=1):
    M = rk.mesh.Mesh()
    g = rk.rng(seed)
    tie = -.115
    rk.wand(M, [(0, 0, 0), (.004, 0, tie*.5), (0, 0, tie)], .004, row="rope", sides=3, col=.8)
    for i in range(stalks):          # cut ends over the tie, and the stalks under it opening out
        a, q = i*2.4, math.sqrt((i+.5)/stalks)
        d = np.array([math.cos(a), math.sin(a), 0])
        rk.wand(M, [UP*(tie+g.uniform(.03, .065))+d*.026*q, UP*tie+d*.012*q, UP*(tie-long*.34)+d*spread*.55*q], [.0035, .004, .0028], row="cane", sides=3, col=np.array(col)*g.uniform(.8, 1.2))
    n, wide = round(n*1.9), wide*.62          # many thin sprays, not a few broad leaves
    for i in range(n):
        a, q = i*2.4+.4, .25+.75*math.sqrt((i+.5)/n)
        d = np.array([math.cos(a), math.sin(a), 0])
        z = tie-long*(.02+.30*g.random()*(1-q*.4))
        p = UP*z+d*.012
        v = -UP*long*g.uniform(.42, .84)+d*spread*q*1.35
        u = unit(np.cross(d, UP)*math.cos(i)+d*.6*math.sin(i))*wide*g.uniform(.8, 1.15)
        c = np.array(col)*g.uniform(.62, 1.12)*np.array([g.uniform(.92, 1.12), 1., g.uniform(.85, 1.05)])
        rk.card(M, p, u, v, cell, np.clip(c, 0, 1), bend=.30, out=unit(d+UP*.25), both=True)
    rk.wand(M, [UP*(tie+.018), UP*(tie-.018)], .021, row="rope", sides=7, col=.65)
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


def models():
    return {**{k: bunch(*v, seed=i+2) for i, (k, v) in enumerate(KIND.items())}, "HungGourds": gourds(), "HungRoots": roots(), "HungSapSkin": sapskin()}
