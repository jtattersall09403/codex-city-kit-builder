"""Scene 4, three caps: a fungus as tall as a watch-tower with rooms sawn in its stem, a stair of shelf fungus round it, two lesser ones beside it."""
import math

import numpy as np

from place import Place, rk
import decks
import fungus
import hang
import roots
import sap
import trade
from lite import mesh, works
from village import far, lamp_arm, mid, recentre

S = math.pi/2
WIN = {0: (1, 4), 1: (0, 3, 5)}
UP = 3.6


def ground(x, y):
    z = -1.6
    for cx, cy, r, h in ((0, 0, 8., .8), (10.5, 5.5, 6., .7), (-9.5, 6.5, 5.6, .7), (2, -8, 6, .55), (-22, 14, 5, .4), (24, -6, 5, .4), (8, 24, 6, .4), (-14, -9, 4, .3)):
        d = np.hypot(x-cx, y-cy)/r
        z = np.maximum(z, -1.6+(h+1.6)*np.clip(1.32-d**2.4*.75, 0, 1))
    return z+.05*np.sin(x*.9+np.sin(y*.7))*np.sin(y*.8)


def outside():
    P = Place("three-caps", (220, 220), ground)
    g = P.g
    t = fungus.stem(3.9, 14.5, 6, taper=.36, curve=0., clear=(-2.75,), flare=1.2, foot=2.0, around=104)
    d0 = t.gap(-2.75, .72, w=1.4, h=2.25)
    d1 = t.door(-.35, UP, w=1.32, h=2.26)
    for l, W in WIN.items():
        for k in W:
            t.window(k*rk.EIGHTH-.35+S if k*rk.EIGHTH-.35+S < math.pi-.2 else k*rk.EIGHTH-.35+S-2*math.pi, UP+l*3.2+1.12, .74, .90)
    t.deep = 1.9          # its bark is split as deep as a hand, where a boat's crew walks up to it
    t.build()
    M = t.M
    fungus.cap(M, t.axis(13.6), 9.6, 3.4, 3, 56, 2.6, sag=1.5, folds=56)
    hang.stained(M, (rk.FLESH,), .85, 3, low=.3)
    hang.mossy(M, .7, (rk.FLESH,), low=.3, seed=4, foot=1.1)
    cp = t.axis(13.6)
    for i in range(7):          # copper that the boatmen hang from its rim, for the wind
        a_ = i*.9+.2
        hang.chimes(M, cp+(8.9*math.cos(a_), 8.9*math.sin(a_), -1.5-.2*(i % 2)), 7, 1.7, .40, 70+i)
    g_ = rk.rng(71)
    V_ = [np.asarray(p[0]).reshape(-1, 3) for p in M.parts[rk.CAP]]
    N_ = [np.asarray(p[3]).reshape(-1, 3) for p in M.parts[rk.CAP]]
    V_, N_ = np.concatenate(V_), np.concatenate(N_)
    up_ = np.flatnonzero((N_[:, 2] > .55) & (V_[:, 2] > 12.))
    TF = mesh.Mesh()
    for i in g_.choice(up_, 1100):          # grass that has seeded on its back, thickest on its crown and along its shoulder
        p_ = V_[i]+rk.unit(np.cross(N_[i], (.3, 1., 0)))*g_.uniform(-.25, .25)
        if math.sin(p_[0]*.9)*math.sin(p_[1]*.7+1)+.25*(p_[2]-14.) > g_.uniform(-.5, .5):
            hang.tuft(TF, p_, g_.uniform(.14, .42), 4, g_, (.48, .72, .28), up=rk.unit(N_[i]+(0, 0, .6)), spread=.7, w=.03)
    P.put("CapTurf", 0, 0, 0, 0, "grass on the great cap", TF, True)
    for i in g_.choice(up_, 60):          # turf, fern and moss that have seeded on its back
        a_, S_ = g_.uniform(0, 6.28), g_.uniform(.5, 1.25)
        d_ = np.array([math.cos(a_), math.sin(a_), 0])
        if i % 3:
            rk.card(M, V_[i]+N_[i]*.03-d_*S_*.4, np.cross(N_[i], d_)*S_*.9, d_*S_*.85, "mat", np.array((.62, .72, .36))*g_.uniform(.6, 1.1), bend=.06, out=N_[i])
        else:
            for q_ in range(3):
                e_ = np.array([math.cos(a_+q_*2.1), math.sin(a_+q_*2.1), 0])
                rk.card(M, V_[i]-(0, 0, .05), np.cross(e_, (0, 0, 1.))*S_*.5, e_*S_*.45+(0, 0, S_*.6), "fern", np.array((.72, .84, .46))*g_.uniform(.6, 1.05), out=rk.unit(e_*.4+(0, 0, 1.)), both=True)
    for k_, m_ in zip(("Reeds", "Sward"), hang.margin(g, (-14, -15, 15, 8), 3400, 91, keep=lambda x, y: math.hypot(x, y) > 3.6 and abs(x) > 1.3)):
        P.put(k_, 0, 0, 0, 0, "what grows at the water's edge", m_, True)
    P.put("GreatCap", 0, 0, 0, 0, "the greatest of the three, its stem sawn into rooms", M, True)
    P.door("GillHall", d0, what="a doorway sawn open again in a bulge of new flesh", leaf=None)
    P.door("StemLodging", d1, what="the boatmen's door, half way up the stem")
    w, a = decks.winder(t, .75, UP, -1.92, 1, 1.35, "shelf", seed=3, rails=True, shelf=lambda *a, **k: fungus.shelf(*a, **{**k, "top_": rk.FLESH, "plain": True, "thick": .30}))
    P.put("ShelfStair", 0, 0, 0, 0, "shelf fungus grown into a stair", w, True)
    M = mesh.Mesh()
    fungus.shelf(M, t.point(-.35, UP, -.15), -.35, 2.3, 3.6, 5, thick=.42)
    c_ = t.point(-.35, UP, -.15)          # a rope along the landing's edge, on pegs driven through its lip
    f_, s_ = np.array([math.cos(-.35), math.sin(-.35), 0]), np.array([-math.sin(-.35), math.cos(-.35), 0])
    Q = [c_+f_*2.05*max(0, math.cos(a))**.72+s_*1.62*math.copysign(abs(math.sin(a))**.72, a) for a in np.linspace(-.75, 1.35, 6)]
    for q_ in Q:
        decks.pole(M, q_-(0, 0, .2), q_+(0, 0, 1.0), .04, .75, 6)
    for z_ in (.55, .95):
        rk.wand(M, rk.spline([q_+(0, 0, z_-.05*(i % 2)) for i, q_ in enumerate(Q)], 21), .018, row="rope", sides=5, col=.85)
    for i, (q, z, w_, dd) in enumerate(((1.1, 5.2, 1.6, 2.6), (2.0, 6.4, 1.2, 2.0), (-1.2, 7.6, 1.5, 2.2), (2.9, 4.4, 1.7, 2.4), (.4, 9.2, 1.2, 1.9), (-2.4, 9.6, 1.4, 2.2))):
        fungus.shelf(M, t.point(q, z, -.15), q, w_, dd, 20+i, lit=False, thick=.62, plain=i % 3 != 1, top_=rk.CAP)
    P.put("Shelves", 0, 0, 0, 0, "the landing before the door, and shelves that give light", M, True)
    for key, x, y, r, h, R, hh, seed, gap in (("EastCap", 10.5, 5.5, 1.7, 9.2, 6.2, 2.4, 11, None), ("WestCap", -9.5, 6.5, 1.5, 7.0, 5.0, 2.1, 17, None)):
        q = fungus.stem(r, h, seed, curve=1.2, flare=.8)
        q.build()
        hang.mossy(q.M, .7, (rk.FLESH,), low=0., seed=seed, foot=.9)
        fungus.cap(q.M, q.axis(h*.95), R, hh, seed, 44, r*.8, sag=1., folds=44)
        for i in range(5):
            b, z = i*1.9+seed, 1.6+i*.95
            fungus.shelf(q.M, q.point(b, z, -.12), b, 1.0, 1.5, seed+i, lit=False, thick=.46, plain=i % 3 != 1, top_=rk.CAP)
        hang.stained(q.M, (rk.FLESH,), .85, seed, low=0., foot=1.8)
        P.put(key, x, y, None, 0, "a lesser cap", q.M, True)
    M = mesh.Mesh()
    spots = [(4.6, -4.0, .6), (-5.9, .2, .5), (6.6, 1.0, .9), (-6.0, 2.4, .8), (8.6, 2.6, .7), (-7.4, 9.6, .8), (12.8, 3.4, .6), (1.2, -9.2, .5), (-.6, -10.2, .35)]
    fungus.bed(M, [(x, y, float(g(x, y))-.01, w_) for x, y, w_ in spots[::2]], 4, 1.4, 4)
    N = mesh.Mesh()
    fungus.bed(N, [(x, y, float(g(x, y))-.01, w_) for x, y, w_ in spots[1::2]], 7, 1.4, 4)
    U_ = mesh.Mesh()
    hang.undergrowth(U_, g, ((-4.4, -4.4, 2.8, 36), (4.4, -4.6, 2.6, 34), (-7.6, 3.4, 3., 34), (9.5, 1.6, 3., 34), (-10.6, 5.2, 3., 26), (5.8, 2.4, 2.2, 22)), 44, (.72, .85, .62))
    P.put("Undergrowth", 0, 0, 0, 0, "moss, fern and creeper on the islets", U_)
    P.put("GlowbedsTwo", 0, 0, 0, 0, "more of them", N)
    N = mesh.Mesh()
    fungus.threads(N, [(x, y, float(g(x, y))+.01) for x, y, w_ in spots], 5, 3, 1.1)
    P.put("Threads", 0, 0, 0, 0, "white threads of the fungus in the mud", N)
    hang.charms(M, t.point(-1.05, UP+1.9, .06), t.point(-.62, UP+2.0, .06), 6, .6, 4)
    P.put("Glowbeds", 0, 0, 0, 0, "caps planted for lamps, that have spread", M, True)
    for i, (x, y, w_) in enumerate(spots[:7]):
        P.lights.append(dict(id=f"bed{i}", at=(x, y, float(g(x, y))+.5), radius=3.4, colour=[.62, .90, .82], strength=.20, why="the caps give a light of their own"))
    F, G = mesh.Mesh(), lambda x, y: float(g(x, y))
    A_, r_ = roots.great(F, [(-1.9, -8.3, .62), (-.2, -9.4, .78), (1.9, -10.7, .66), (3.5, -11.7, .30)], [.74, .84, .80, .92], rk.DEAD, sides=60, n=50, plies=3, strands=3, ends=(True, False), seed=61)          # a mossy trunk that fell along the shore, its roots in the water
    gr = rk.rng(65)
    d_ = np.array([.84, -.54, 0])
    for k_ in range(17):          # the spread of its roots, forked and gnarled, some up in the air and some down in the mud
        b_ = k_*2.4
        e_ = rk.unit(np.array([-d_[1], d_[0], 0])*math.cos(b_)+np.array([0, 0, 1.])*math.sin(b_)+d_*gr.uniform(.25, .9))
        l_, w_ = gr.uniform(.9, 2.1), gr.uniform(.08, .19)
        t_ = np.linspace(0, 1, 9)
        L_ = np.array([3.3, -11.58, .42])+e_*(.35+l_*t_)[:, None]+np.stack([.16*np.sin(t_*6+k_), .16*np.cos(t_*7+k_), .12*np.sin(t_*8+2*k_)-.35*t_**2], 1)*t_[:, None]
        rk.tube(F, rk.spline(L_, 15), [w_*1.5, w_, w_*.72, w_*.4, w_*.10], 9, rk.BARK, rk.DEAD*gr.uniform(.6, .95), tip=True)
        for q_ in (3, 5, 6):
            f_ = rk.unit(e_+gr.normal(0, .6, 3))*l_*gr.uniform(.25, .5)
            rk.tube(F, rk.spline([L_[q_], L_[q_]+f_*.5+gr.normal(0, .05, 3), L_[q_]+f_-(0, 0, .1)], 7), [w_*.5, w_*.3, w_*.05], 6, rk.BARK, rk.DEAD*gr.uniform(.6, .95), tip=True)
    hang.green(F, A_[::3], r_[::3], 26, 62, .7, ("mat", "trails", "mat"), 1.0, (.66, .76, .40))
    gl = rk.rng(64)
    for k_, (i_, a_, l_, w_) in enumerate(((.18, .5, 2.6, .20), (.34, -.9, 2.0, .15), (.50, 1.4, 3.0, .22), (.62, -.3, 2.4, .16), (.80, .7, 3.4, .20))):          # limbs it broke off as it fell, grey and forked
        p_, d_ = A_[int(len(A_)*i_)], np.array([math.cos(a_), math.sin(a_), .75])
        t_ = np.linspace(0, 1, 9)
        L_ = p_+d_*l_*t_[:, None]+np.stack([.14*np.sin(t_*7+k_), .14*np.cos(t_*6+k_), .30*np.sin(t_*5+k_)*t_], 1)*l_*.5
        rk.tube(F, rk.spline(L_, 13), [w_*1.4, w_, w_*.7, w_*.4, w_*.12], 8, rk.STRAND, rk.DEAD*.85)
        for q_ in (3, 4, 5, 6, 7):
            e_ = rk.unit(d_*.5+gl.normal(0, .6, 3)+(0, 0, .15))*l_*gl.uniform(.2, .5)
            rk.tube(F, rk.spline([L_[q_], L_[q_]+e_*.5+(0, 0, .06), L_[q_]+e_+gl.normal(0, .08, 3)], 6), [w_*.45, w_*.28, w_*.05], 6, rk.STRAND, rk.DEAD*gl.uniform(.65, .95))
    for k_ in range(9):
        i_ = int(gl.integers(5, len(A_)-12))
        a_ = gl.choice([-1.9, -1.4, 1.5])+gl.normal(0, .25)
        fungus.shelf(F, A_[i_]+np.array([math.cos(a_), math.sin(a_), 0])*r_[i_]*.9+(0, 0, gl.uniform(-.1, .3)), a_, gl.uniform(.18, .4), gl.uniform(.3, .6), 640+k_, thick=.07, top_=rk.FLESH)
    for x, y, r_h, h_, f_ in ((-3.4, -4.6, .24, .5, "none"), (-2.6, -4.3, .22, .55, "withies"), (-4.6, -5.6, .26, .6, "mats")):
        trade.creel(F, (x, y, G(x, y)-.02), r_h, h_, f_, int(-x*9)+50)
    hang.billets(F, (.9, -4.9, G(.9, -4.9)), (1, .3, 0), (4, 3, 2), .75, .075, 58)
    fungus.twigs(F, [(x, y, G(x, y)+.02) for x, y in ((4.8, -5.2), (-5.4, -3.2), (2.2, -9.0), (-7.0, 4.2), (7.4, .2))], 63, 9, 1.1, (.62, .54, .44))
    hang.mossy(F, 1., seed=8)
    PD = mesh.Mesh()
    hang.cushions(F, 120, (.10, .34), (rk.BARK,), up=.15, seed=7, drift_=.3, into=PD)
    P.put("ShoreMoss", 0, 0, 0, 0, "moss on the trunk across the shore", PD, True)
    P.put("ShoreWood", 0, 0, 0, 0, "a mossy trunk across the shore, creels and split wood by the landing", F, True)
    P.put("Jetty", -5.2, -8.4, 0, -2.2, "the boatmen's landing", works.jetty([(0, 0), (6.6, 0)], 2.0, rk.WOOD, rk.FIBRE, z=.7, start=True, seed=9))
    P.put("Boat", -10.2, -10.6, -.04, -1.2, "a river boat", works.boat(5.2, 1.35, .52, rk.WOOD, "smooth", rk.FIBRE, seed=3))
    for i, (x, y, z, q) in enumerate(((-3.6, -6.6, 2.9, 1.2), (4.9, -3.2, UP+2.2, 2.6))):
        P.put("LampArm", x, y, z if i == 0 else z, q, "a bent withy for a lamp", lamp_arm() if i == 0 else None) if i == 0 else None
        if i == 0:
            P.lantern(f"lamp{i}", (x+.72*math.cos(q), y+.72*math.sin(q), z), q)
    p = t.point(-.72, UP+2.45, .30)
    P.lantern("lamp1", p, 0)
    for k_ in (-.34, .34):          # two lamps by the white hall's doorway, for whoever goes in to gather
        q_ = t.point(-2.75+k_, .72+2.15, .34)
        b_ = t.point(-2.75+k_, .72+2.45, -.2)
        rk.tube(M_ := mesh.Mesh(), [b_-q_, (b_-q_)*.45+(0, 0, .22), (0, 0, .02)], [.045, .034, .018], 7, rk.STRAND, rk.LIVE*.8, tip=True)
        P.put("DoorWithyR" if k_ > 0 else "DoorWithyL", *map(float, q_), 0, "a withy for a lamp", M_)
        P.lantern(f"door{int(k_ > 0)}", tuple(map(float, q_)), 0, light=k_ > 0)
    RC = mesh.Mesh()          # red caps in tufts about the stems' feet
    gr = rk.rng(83)
    for x_, y_, n_ in ((-3.3, -4.6, 9), (-8.0, 5.0, 8), (-7.6, 7.4, 7), (3.2, -5.0, 8), (8.9, 4.0, 7), (-4.9, -2.6, 6)):
        for i_ in range(n_):
            a_, d_ = i_*2.4, .17*math.sqrt(i_)
            fungus.toad(RC, (x_+d_*math.cos(a_), y_+d_*math.sin(a_), float(g(x_, y_))-.01), gr.uniform(.06, .17)*(1.5 if i_ == 0 else 1.), gr.uniform(.12, .32), False, (.03*math.cos(a_), .03*math.sin(a_)), 10, i_)
    P.put("RedCaps", 0, 0, 0, 0, "red caps about the feet of the stems", RC)
    M = mesh.Mesh()
    decks.pole(M, t.point(-.72, UP+2.45, -.25), t.point(-.72, UP+2.52, .38), .04, .7, 5)
    P.put("LampPeg", 0, 0, 0, 0, "a peg for the lamp by the door", M)
    far(P, ((-24, 15, .2), (25, -7, 1.3), (9, 26, 2.8), (-16, 27, 4), (30, 18, .8), (-30, -4, 2.0)))
    P.start = (-7.5, -12.4, .75, 25)
    return P
