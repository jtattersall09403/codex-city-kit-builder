"""Silver mounts, pierced ceiling and catch drain for the square courts."""
import math

import numpy as np

import bays
import works_ay as W
from lite import craft
from lite.mesh import Mesh
from stock import WELK, DARK, PAVE, SILVER, TRIM, WHITE, slab, sweep


def mount(height=.72, reach=1.72, state="standing"):
    """Paired sockets, a neck band and two ankle rings. Body supplied at intake.

    +y faces the viewer. One removed set leaves its silver shoes behind. The
    fallen variant lies on its front with both pins pulled over towards the floor.
    """
    m = W.plinth(.74, height, row="wells")
    fallen = state == "fallen"
    if fallen:
        m = Mesh().add(W.tilt(m, "x", -math.pi/2), (0, -.32, .45))
    def at(x, y, z):
        if fallen:
            return x, z-.32, .45-y-max(0., z-height)*.178
        return x, y, z

    for q in (-1, 1):
        for base, end, w in [(height-.01, height+.065, .106), (height+.065, height+.092, .072)]:
            craft.member(m, at(q*.135, -.06, base), at(q*.135, -.06, end), w, w,
                         SILVER, "bar", arris=.008, up=(1, 0, 0))
        if state != "empty":
            craft.member(m, at(q*.135, -.06, height+.07), at(q*.135, -.06, height+reach),
                         .038, .038, SILVER, "worn", up=(1, 0, 0), arris=.005)
    if state != "empty":
        # The collar passes between the pins. A riveted tongue holds each cuff.
        for x, radius, z in ((0, .137, height+reach-.24), (-.135, .07, height+.14), (.135, .07, height+.14)):
            y = -.06 if not x else .025
            path = [at(x+radius*math.sin(a), y+radius*math.cos(a), z) for a in np.linspace(0, math.tau, 13)]
            sweep(m, SILVER.mat, path, [(-.012,-.031),(.012,-.031),(.012,.031),(-.012,.031)],
                  up=(0, 1, 0) if fallen else (0, 0, 1), row=(SILVER.v("bar",.1), SILVER.v("bar",.9)))
        if fallen:
            m.solid((0, height-.32+reach/2, .32), (.34, reach, .20))
        else:
            m.solid((0, -.06, height+reach/2), (.31, .08, reach))
    return m


def oculus(radius=4., side=9., throat=1.7):
    """Round opening in a square of nine ceiling bays. Tongues overhang the lip."""
    m = Mesh()
    angles = np.linspace(0, math.tau, 49)
    xy = np.column_stack((np.cos(angles), np.sin(angles)))
    for i in range(len(angles)-1):
        d = xy[i:i+2]
        edge = d*(side/2/np.max(abs(d), axis=1))[:, None]
        p = np.r_[d*radius, edge[::-1]]
        m.quad(WHITE, *[(*q, 0.) for q in p], p/4, .80)
    for r0, z0, r1, z1, band in [(radius,0.,radius-.13,-.12,"mould"),(radius-.13,-.12,radius-.13,.24,"script"),
                                (radius-.13,.24,radius,.33,"mould"),(radius,.33,radius,throat,"flutes")]:
        for i in range(12):
            a = math.tau*i/12
            W.ringband(m, TRIM, r0, z0, r1, z1, a, a+math.tau/12, 4, bays.band(band))
    # In a separate interior the hole otherwise opens on a black void.
    # The translucent day stone sits above the daylight source.
    m.poly(WELK, [(*q,throat) for q in xy[-2::-1]*radius], None, .88)
    # The carved tongues terminate below the light so the lip reads in shadow.
    for i in range(24):
        a = i*math.tau/24
        r = radius-.165
        W.ringband(m, TRIM, r, -.17, r, .07, a-.072, a+.072, 3, bays.band("wells"),.82)
        W.ringband(m, TRIM, r, .07, radius-.13, .11, a-.072, a+.072, 3, bays.band("mould"))
    for i in (0, 3, 6, 7, 10, 13, 14):
        a = i*math.tau/16
        m.add(W.drape(3, i, (1.1,2.5), .55), ((radius-.10)*math.cos(a), (radius-.10)*math.sin(a), .28),
              a-math.pi/2)
    return m


def throat(radius=.46, span=3.):
    """A sunken grille with a continuous walkable lip. Height zero is the flags."""
    m = Mesh()
    edge = span/2
    hole = [(radius*math.cos(a), radius*math.sin(a), 0) for a in np.linspace(0, -math.tau, 33)[:-1]]
    corners = [(-edge,-edge,0), (edge,-edge,0), (edge,edge,0), (-edge,edge,0)]
    m.poly(PAVE, corners, [(x/4,y/4) for x,y,_ in corners+hole], .86, [hole])
    W.ringband(m, TRIM, radius, -.15, radius, .01, 0, math.tau, 32, bays.band("flutes"))
    W.ringband(m, TRIM, radius, .015, radius+.14, .005, 0, math.tau, 32, bays.band("mould"))
    m.poly(DARK, [(x,y,-.15) for x,y,_ in reversed(hole)], None, .15)
    for x in np.linspace(-.87*radius,.87*radius,9):
        d = math.sqrt(radius**2-x**2)
        craft.member(m, (x,-d,-.05), (x,d,-.05), .044, .065, W.BRONZE, "bar", arris=.004)
    m.solid((0,0,-.26),(span,span,.5))
    return m


def inlay(outer=3.55, inner=.59, petals=8):
    """Dark flush petal outlines taper to the gutter, on the flag joints."""
    m = Mesh()
    for a in np.arange(petals)*math.tau/petals:
        for sign in (-1, 1):
            t = np.linspace(0., 1., 13)
            r = inner+(outer-inner)*t
            u = a+sign*.92*math.pi/petals*np.sin(t*math.pi)
            p = np.stack([r*np.cos(u), r*np.sin(u), .008+0*t], 1)
            sweep(m, DARK, p, [(-.052,-.008),(.052,-.008),(.052,.002),(-.052,.002)],
                  scale=.35+.65*np.sin(t*math.pi), col=.65)
    W.ringband(m, DARK, outer-.02, .005, outer+.055, .005, 0, math.tau, 64, col=.7)
    return m
