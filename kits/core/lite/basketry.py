"""Baskets woven as they are made: stakes, withies that pass before one and behind the next, a plaited rim, a foot, ears or a hoop.

    basketry.basket(m, at, S, r=.24, h=.30)                                # S: a fibre stock; open, and you may see into it
    basketry.basket(m, at, S, r=.20, h=.55, form='creel', lid=True)        # FORMS: bowl, tub, creel, pannier, trug, or an outline of your own: (height, radius) shares
    basketry.figured(m, at, S, r=.28, h=.38, lid=True)                     # the fine one, in the pattern of your people's mat
    m.add(wares.heap(GOODS, 'roots', r*.9, .08), (x, y, h*.8))             # what is in it

The weave stands out of the side by a finger's half, so that its outline is not a cone's. An empty basket that a player may take is the game's own; these are the big ones that stay."""
import math

import numpy as np

from . import craft

Z, TAU = np.array([0, 0, 1.]), math.tau
FORMS = dict(belly=((0, .64), (.22, .83), (.52, 1.), (.86, .86), (1., .81)), bowl=((0, .55), (.10, .72), (.40, .93), (.75, 1.), (1., .99)), tub=((0, .80), (.08, .88), (.5, 1.), (1., .97)), creel=((0, .78), (.10, .94), (.35, 1.), (.65, .88), (.86, .66), (1., .62)),
             pannier=((0, .62), (.3, .76), (.7, .92), (1., 1.)), trug=((0, .66), (.35, .88), (1., 1.)))


def figured(m, at, S, r=.24, h=.30, form='belly', col=1., lid=False, ears=True, yaw=.5, bands=(.50,), row='mat', seed=0):
    """A fine basket in the pattern of your people's mat (`fibre.Fibre(weave='lozenge', dye=...)`): four woven panels, a cord sewn over each seam and round its belly, and a plaited rim. Red clay's
    (kits/red-clay-mound/living.py), the best of every kit's side by side. 1,400 triangles, 2,000 with its lid. Returns the height of its rim."""
    from . import cover
    from .hand import smooth
    O = np.array(FORMS[form] if isinstance(form, str) else form, float); at = np.asarray(at, float); prof = smooth(np.column_stack((O*[h, r], 0*O[:, 0])), 2)[:, :2]; A = np.linspace(0, TAU, 17); tone = np.broadcast_to(np.asarray(col, float), 3)
    def panels(P):
        for q in range(4): T = np.linspace(q, q+1, 6)*math.pi/2+yaw; cover.mat_over(m, [[at+[x*math.cos(t), x*math.sin(t), z] for t in T] for z, x in P[::-1]], S, fringe=0, hem=False, col=tone)
    ring = lambda R_, z, q, w='rope': craft.rope(m, [at+[R_*math.cos(t), R_*math.sin(t), z] for t in A], q, S, w, sides=5, tail=False, col=tone*.97); panels(prof)
    seams = lambda P, q: [craft.rope(m, [at+[(x+.002)*math.cos(t), (x+.002)*math.sin(t), z] for z, x in P[::2]], q, S, 'rope', sides=3, tail=False, col=tone*.85) for t in np.arange(4)*math.pi/2+yaw]; seams(prof, .0060); ring(prof[0, 1]*1.02, .012, .013); ring(prof[-1, 1]*1.01, h, .016, 'braid')
    for b in bands: ring(np.interp(b*h, *prof.T)*1.015, b*h, .008)
    k = np.linspace(0, TAU, 13)[:-1]; m.poly(S.mat, [at+[prof[0, 1]*math.cos(t)*.97, prof[0, 1]*math.sin(t)*.97, .010] for t in k], [(.3+.1*math.cos(t), float(S.v('cane', .5+.25*math.sin(t)))) for t in k], .3)
    if lid:
        R_ = prof[-1, 1]; top = smooth([(h+.008, R_*1.04, 0), (h+.035*r/.2, R_, 0), (h+.095*r/.2, R_*.62, 0), (h+.130*r/.2, R_*.16, 0), (h+.134*r/.2, .006, 0)], 2)[:, :2]; panels(top); seams(top, .0055); ring(R_*1.05, h+.012, .012, 'braid'); craft.turned(m, at+Z*(h+.125*r/.2), Z, [(0, .018), (.012, .026), (.030, .024), (.040, .008)], S, 'bark', 7, .8)
    elif ears:
        for s in (0, math.pi): e = np.array([math.cos(yaw+s), math.sin(yaw+s), 0]); d = np.array([-e[1], e[0], 0]); craft.rope(m, [at+e*(prof[-1, 1]*.97+.028*math.sin(t))+d*.07*math.cos(t)+Z*(h-.02+.085*math.sin(t)) for t in np.linspace(-.25, math.pi+.25, 9)], .011, S, 'rope', sides=5, tail=False, col=tone)
    return float(at[2]+h)


def basket(m, at, S, r=.24, h=.30, form='bowl', col=1., band=None, lid=False, ears=True, hoop=False, squash=1., yaw=0., seed=0, worn=.15, row='cane', rows=None, stakes=None):
    """A basket of outer radius r, h high, its foot at `at`. band: (from, to, colour) in shares of its height, or several: dyed withies. worn: how many withies have sprung. squash: an oval one.
    1,100 to 1,500 triangles. Returns the height of its rim."""
    g = np.random.default_rng([abs(int(seed)), 103]); O = np.array(FORMS[form] if isinstance(form, str) else form, float); at = np.asarray(at, float); k = stakes or max(9, 2*round(TAU*r/.16/2)+1); n = 2*k; rows = rows or max(5, round(h/.034)); A = np.linspace(0, TAU, n+1)+yaw; bump = min(.0085, .030*r+.002); P, C, V = [], [], []; bands = [] if band is None else [band] if np.ndim(band[0]) == 0 else band
    tone = np.broadcast_to(np.asarray(col, float), 3); dir_ = np.stack([np.cos(A), np.sin(A)*squash, 0*A], -1); va, vb = float(S.v(row, .05)), float(S.v(row, .05+min(.9, .034*rows/S.tall(row)*.5)))
    for j in range(rows):
        own = g.uniform(.80, 1.12)*(1.14 if g.random() < .12 else 1)
        for e in (0, 1):          # each withy has a lower and an upper edge drawn in, and its belly between them, before this stake and behind the next
            t = (j+(.06 if e == 0 else .5))/rows; R = r*np.interp(t, O[:, 0], O[:, 1]); wave = bump*np.where((np.arange(n+1)//1+j) % 2, 1., -.55)*(e == 1); wave[-1] = wave[0]; P.append(at+dir_*(R+wave)[:, None]+Z*(h*t+.003*np.sin(A*3+j)*(0 < j))[:, None]); c = tone*own
            for a, b, q in bands: c = np.asarray(q, float)*own*1.5 if a <= t <= b else c
            C.append(c*(.50 if e == 0 else 1.22)*np.where(wave >= 0, 1., .74)[:, None]); V.append(va+(vb-va)*(t if e else t+.004))
    R = r*O[-1, 1]; P.append(at+dir_*R+Z*h); C.append(tone*.5*np.ones((n+1, 1))); V.append(vb); P, C = np.array(P), np.array([np.broadcast_to(c, (n+1, 3)) for c in C]); u = np.linspace(0, max(1, round(TAU*r/S.metres*2))/2, n+1)+g.random(); m.grid(S.mat, P, np.stack(np.broadcast_arrays(u[None], np.array(V)[:, None]), -1), C, True, flip=bool(np.cross(P[2, 1]-P[2, 0], P[3, 0]-P[2, 0]) @ dir_[0] < 0))
    B = np.linspace(0, TAU, 15)+yaw; T = np.array([1., .5, .06]); inn = np.array([at+np.stack([np.cos(B), np.sin(B)*squash, 0*B], -1)*(r*np.interp(t, O[:, 0], O[:, 1])*.955)+Z*(h*t) for t in T]); m.grid(S.mat, inn, np.stack(np.broadcast_arrays((B*r/S.metres)[None], np.asarray(S.v(row, .1+.8*T*min(1, h/S.tall(row))))[:, None]), -1), np.array([.55, .34, .20])[:, None, None]*tone*np.ones((3, 15, 1)), True, flip=bool(np.cross(inn[0, 1]-inn[0, 0], inn[1, 0]-inn[0, 0]) @ dir_[0] > 0))
    ring = lambda R_, z, q, s=5, c=1., w='rope': craft.rope(m, [at+[R_*math.cos(a), R_*math.sin(a)*squash, z] for a in np.linspace(0, TAU, 15)+yaw], q, S, w, sides=s, tail=False, col=tone*c)
    m.poly(S.mat, [p for p in inn[2, :-1]], [(.2+(p[0]-at[0])/S.metres, float(S.v(row, np.clip(.5+(p[1]-at[1])/S.tall(row), .03, .97)))) for p in inn[2, :-1]], .2); ring(R, h+.002, .0135, 6, 1.05, 'braid'); ring(r*O[0, 1]*1.01, .012, .011, 5, .8)
    if ears and not hoop and r > .15:
        for s in (0, math.pi):
            d = np.array([math.cos(yaw+s), math.sin(yaw+s)*squash, 0]); e = np.array([-d[1], d[0], 0]); craft.rope(m, [at+d*(R+.004)+e*w*.085+Z*(h-.035+q) for w, q in ((1.05, -.02), (1., .03), (.72, .085), (0, .11), (-.72, .085), (-1., .03), (-1.05, -.02))], .0095, S, 'rope', sides=5, tail=False, col=tone*.95); [craft.rope(m, [at+d*(R+.016)+e*w*.085+Z*(h-.012)+e*q for q in (-.016, .016)], .010, S, 'rope', sides=4, col=tone*.9) for w in (-1, 1)]
    if hoop: d = np.array([math.cos(yaw), math.sin(yaw)*squash, 0]); craft.rope(m, [at+d*R*math.cos(a)*1.01+Z*(h*.9+h*.95*math.sin(a)) for a in np.linspace(0, math.pi, 11)], .013, S, 'rope', sides=6, tail=False, col=tone*.95)
    if lid:
        T = np.array([1.05, .95, .6, .22, .02]); H = np.array([.010, .032, .060, .074, .078])*r/.2; G = np.array([at+dir_*R*t*(1+(.012 if i % 2 else -.006)*np.where(np.arange(n+1) % 2, 1, -1)*(t > .3))[:, None]+Z*(h+q) for i, (t, q) in enumerate(zip(T, H))]); G[:, -1] = G[:, 0]; m.grid(S.mat, G, np.stack(np.broadcast_arrays(u[None], np.asarray(S.v(row, np.linspace(.1, .8, 5)))[:, None]), -1), np.array([.6, 1., .9, 1., 1.])[:, None, None]*tone*np.ones((5, n+1, 1)), True, flip=True); ring(R*1.06, h+.010, .009, 5, .9); craft.rope(m, [at+Z*(h+H[-1]-.01)+[.035*math.cos(a)*r/.2, 0, .035*math.sin(a)*r/.2] for a in np.linspace(0, math.pi, 7)], .008, S, 'rope', sides=5, tail=False)
    for _ in range(int(worn*12)):          # withies that have sprung
        a = g.uniform(0, TAU); t = g.uniform(.15, .95); q = r*np.interp(t, O[:, 0], O[:, 1]); b = a+g.choice([-1, 1])*g.uniform(.25, .5); o = lambda w, e: np.array([math.cos(w)*(q+e), math.sin(w)*(q+e)*squash, h*t]); craft.rope(m, [at+o(a, .004), at+o((a+b)/2, .016)+Z*.008, at+o(b, g.uniform(.03, .05))+Z*g.uniform(-.02, .03)], .0035, S, 'bark' if 'bark' in S.rows else row, sides=3, tail=False, col=tone*.95)
    return float(at[2]+h)
