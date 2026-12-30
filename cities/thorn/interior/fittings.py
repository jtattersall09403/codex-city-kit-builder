"""Fixed fittings of Thorn's rooms, and where they go.

A fitting stands with its back on y = 0, looks along +y into the room, and is centred on x = 0.
Placing finds free wall first: a stretch no door, window, stair or other fitting has taken, floor for the thing
and for the person using it, and a walking route that still joins every door, stair and fitting.
"""
import math
import numpy as np
import shapely as sh
from shapely.geometry import Polygon, Point, LineString, box
import shells, form
from shells import T, outline, cell, TILE, path, bar, GLOW
from lite import fire
from lite.mesh import Mesh, Face, normal
from lite.parts import band
from lite.rooms import zone, reveal, ring_of, pieces_of, biggest


# ---------------------------------------------------------------------------------------------- small stock
B = form.cbox


def front(x0, x1, y, z0, z1): return Face([x1, y, z0], [x0, y, z0], [x1, y, z1], [x0, y, z1])


def door(kind, arch, w, t):
    """A leaf standing in its opening. Origin at the middle of the sill."""
    m = Mesh(); f = Face([w/2, 0, 0], [-w/2, 0, 0], [w/2, 0, t], [-w/2, 0, t]); o = outline(arch, w/2, 0, w, t, 4) if arch != 'trapeze' else np.array([(0, 0), (w, 0), (w-min(.18, w*.14), t), (min(.18, w*.14), t)]); m.poly('boards', f.at(o[:, 0], o[:, 1], .045), o/2, np.interp(o[:, 1], [0, .5], [.6, 1.])); m.poly('boards', f.at(o[:, 0], o[:, 1], -.045)[::-1], o[::-1]/2)
    rise = min(t*.72, w*1.35)
    for y in (.30, t*.44, t*.74):
        hw = w/2-.03
        if arch == 'pointed': hw = w/2*(1-max(0., (y+.08-(t-rise))/rise)**1.9)-.03
        if arch == 'trapeze': hw = w/2-min(.18, w*.14)*(y+.08)/t-.03
        if arch == 'round': u = max(0., y+.08-(t-w/2)); hw = math.sqrt(max(.01, (w/2)**2-u*u))-.03
        x0, x1 = w/2-hw, w/2+hw; v = T('carved' if kind in ('Dres', 'Great') and y > .5 else 'strap'); m.quad('trim', f.at(x0, y-.08, .062), f.at(x1, y-.08, .062), f.at(x1, y+.08, .062), f.at(x0, y+.08, .062), [(0, v[0]), ((x1-x0)/4*1.6, v[0]), ((x1-x0)/4*1.6, v[1]), (0, v[1])])
    if w > 1.6: m.beam('beam', [0, .06, .02], [0, .06, t-(.1 if arch == 'rect' else .3)], .09, .06, .8)
    m.lathe('bronze', [(q := -w/2+.25 if w < 1.6 else .16), .06, t*.40+.05], [(.0, 0), (.05, .01), (.055, .05), (.03, .09), (0, .09)], 8); B(m, 'bronze', q-.05, q+.05, .045, .070, t*.40-.12, t*.40+.17); [m.beam('bronze', [q+.052*math.sin(a), .085, t*.40-.045+.052*math.cos(a)], [q+.052*math.sin(b), .085, t*.40-.045+.052*math.cos(b)], .014, .014) for a, b in zip(np.linspace(0, math.tau, 9), np.linspace(0, math.tau, 9)[1:])]; [B(m, 'bronze', w/2-.045, w/2-.005, .05, .078, y-.05, y+.05) for y in (.30, t*.44)]; m.boxes.append([0, 0, t/2, w, .09, t, 0.]); return m


# ---------------------------------------------------------------------------------------------- hearths
def hearth(style, H, grand=False):
    """Fireplace against a wall, its breast running up to H."""
    m = Mesh(); k = 1.25 if grand else 1.; w, d, z1 = 1.8*k, .72, 1.22*k; ow, oh = .98*k, .98*k
    a, skin, slab, strip = dict(dres=('pointed', 'lime', 'dressed', 'fret'), civic=('pointed', 'dressed', 'dressed', 'wine'), velothi=('round', 'block', 'block', 'bluetile'), tile=('rect', 'lime', 'redtile', 'teal'), timber=('rect', 'rubble', 'rubble', None), imperial=('rect', 'dressed', 'dressed', None), reed=('round', 'clay', 'clay', None), tsonac=('trapeze', 'basalt', 'basalt', 'glyph'))[style]
    tone = np.array((.66, .68, .72)) if style == 'imperial' else 1.; f = front(-w/2, w/2, d, 0, z1); o = outline(a, w/2, .10, ow, oh, 4) if a != 'trapeze' else np.array([(w/2-ow/2, .1), (w/2+ow/2, .1), (w/2+ow/2-.14, .1+oh), (w/2-ow/2+.14, .1+oh)])
    soot = lambda s, h: np.interp(np.hypot(s-w/2, (h-.6)*.8), [ow*.45, ow*.8], [.45, 1.])[:, None]*np.ones(3)*tone
    zone(m, f, 0, z1, skin, [o], 0., None, soot, corner=0); B(m, skin, -w/2, w/2, 0, d, 0, z1, .85*tone, 'nstb')
    back = 'clay' if style == 'reed' else 'rubble' if slab in ('rubble', 'dressed') and style in ('timber',) else slab; reveal(m, f, o, .52, back, 0., .06, 'fill', back, None, .16, .05, True, .03)          # courses black with soot, and the flame shows against them
    fw = .17*k; v = T('voussoir'); band(m, f, o, fw, .05, 'trim', v, True, .70*(np.mean(tone) if np.ndim(tone) else 1.))          # smoke has darkened the arch
    B(m, slab, -w/2-.12, w/2+.12, d-.02, d+.42, 0, .10, .95*tone, 'sb')
    if strip: B(m, 'trim', -w/2-.07, w/2+.07, 0, d+.09, z1, z1+.27, 1., 'sb', strip); m.quad('trim', [w/2+.07, d+.09, z1], [w/2+.07, 0, z1], [-w/2-.07, 0, z1], [-w/2-.07, d+.09, z1], [(0, T('plain')[0]), (.2, T('plain')[0]), (.2, T('plain')[1]), (0, T('plain')[1])], .5)
    elif style == 'imperial': B(m, slab, -w/2-.1, w/2+.1, 0, d+.1, z1, z1+.3, tone, 's')
    else: B(m, 'beam', -w/2-.1, w/2+.1, 0, d+.08, z1, z1+.24, .9, 's')
    z2 = z1+.27; tw, td = (.40, .34) if style in ('dres', 'velothi', 'reed', 'civic') else (.62, .5); q = lambda x, y, z: np.array([x, y, z], float); s = skin                          # the breast, drawn in towards the ceiling
    A = [q(w/2*.94, d*.92, z2), q(-w/2*.94, d*.92, z2), q(-w/2*.94, 0, z2), q(w/2*.94, 0, z2)]; zm = min(H, z2+1.7); C = [q(w/2*tw*1.25, td*.8, zm), q(-w/2*tw*1.25, td*.8, zm), q(-w/2*tw*1.25, 0, zm), q(w/2*tw*1.25, 0, zm)]
    for i, j in ((1, 2), (3, 0)): m.quad(s, A[i], A[j], C[j], C[i], None, np.array([.9, .9, .75, .75])[:, None]*np.ones(3)*tone)
    V_ = np.linspace(0, 1, 6); U_ = np.linspace(0, 1, 7); G_ = np.array([[(A[0]*(1-a)+A[1]*a)*(1-b)+(C[0]*(1-a)+C[1]*a)*b for a in U_] for b in V_]); k_ = TILE.get(s, 1.); L_ = np.array([[.90-.15*b-.50*math.exp(-((a-.5)/(.13+.13*b))**2)*(1-b)**.8 for a in U_] for b in V_]); m.grid(s, G_, G_[..., [0, 2]]/k_, L_[..., None]*np.ones(3)*tone, True, normal([G_[0, 0], G_[0, 1], G_[1, 1]])[1] < 0)          # the smoke that gets out has blackened the breast over the fire
    for y_ in (H-.74, H-.13):          # a moulding is carried round the breast where the room's own runs, and one where it meets a flat ceiling
        t_ = (y_-z2)/(zm-z2)
        if t_ < .12: continue
        t_ = min(t_, 1.); a_, b_ = A[0]+(C[0]-A[0])*t_, A[1]+(C[1]-A[1])*t_; wd = strip is None and style in ('timber',); path(m, 'beam' if wd else 'trim', [[a_[0]+.03, 0, y_], [a_[0]+.03, a_[1]+.02, y_], [b_[0]-.03, a_[1]+.02, y_], [b_[0]-.03, 0, y_]], .14, .05, None if wd else T('mould'), .9*float(np.mean(tone)), normal=(0, 0, 1.)) if False else B(m, 'beam' if wd else 'trim', b_[0]-.045, a_[0]+.045, 0, a_[1]+.05, y_-.07, y_+.07, .9*tone, 's', '' if wd else 'mould')
    zc = .10+oh*.80; B(m, 'bronze', w/2-w/2-ow/2-.02, ow/2+.02, .34, .365, zc, zc+.025, .34); [m.beam('bronze', [.16+.012*(i % 2), .352, zc-.05*i], [.16-.012*(i % 2), .352, zc-.05*(i+1)], .016, .016, .34) for i in range(5)]; m.beam('bronze', [.16, .352, zc-.25], [.19, .352, zc-.29], .014, .014, .34); m.beam('bronze', [.19, .352, zc-.29], [.215, .352, zc-.25], .014, .014, .34)          # an iron bar across the chimney's throat and a pot chain
    if H > zm+.02:
        E = [p+[0, 0, H-zm] for p in C]
        for i, j in ((0, 1), (1, 2), (3, 0)): m.quad(s, C[i], C[j], E[j], E[i], None, np.array([.75, .75, .6, .6])[:, None]*np.ones(3)*tone)
    for a, b in (((-.31, .29, .163), (.31, .275, .163)), ((-.13, .20, .272), (-.37, .75, .160)), ((.13, .20, .272), (.37, .74, .160))):          # one log lies at the back of the bed, two rest on it and on the bed in front; the middle is the flame's
        f = np.subtract(b, a); side = np.cross(f/np.linalg.norm(f), (0, 0, 1.)); [m.beam('beam', list(a), list(b), .076, .076, c, ends=True, up=tuple(u)) for u, c in (((0, 0, 1.), .40), (side+(0, 0, 1.), .33))]
    m.poly('clay', [[-.45*k, .2, .13], [.45*k, .2, .13], [.45*k, d+.12, .11], [-.45*k, d+.12, .11]], None, .16)
    top = .10+oh; jw = (w-ow)/2          # solid where it is built: two jambs, the back, the breast over the mouth and the stone; the mouth is open, so a pot on its frame stands over the logs
    m.boxes += [[s_*(ow+jw)/2, d/2, top/2, jw, d, top, 0.] for s_ in (-1, 1)]+[[0, (d-.52)/2, top/2, ow, d-.52, top, 0.], [0, d/2, (top+H)/2, w, d, H-top, 0.], [0, d+.2, .05, w+.2, .42, .1, 0.]]; return m


def firepit(style):
    """A hearth in the middle of the floor, open all round: a kerb of laid stones, no two alike, blackened to the fire, round a bed of ash."""
    m = Mesh(); w, d, h, t = .82, .62, .22, .19; I = np.array([(-w+t, -d+t), (w-t, -d+t), (w-t, d-t), (-w+t, d-t)]); G = np.random.default_rng(5)
    for a, b, n in (((-w, -d), (w-t, -d), 4), ((w, -d), (w, d-t), 3), ((w, d), (-w+t, d), 4), ((-w, d), (-w, -d+t), 3)):          # each side runs into the next, as a mason breaks a corner
        a, b = np.array(a), np.array(b); L = math.dist(a, b); u = (b-a)/L; yaw = math.atan2(u[1], u[0]); cut = np.r_[0, np.sort(np.linspace(0, 1, n+1)[1:-1]+G.uniform(-.05, .05, n-1)), 1]*L
        for s0, s1 in zip(cut, cut[1:]):
            c = a+u*s0; hh = h*G.uniform(.88, 1.08); form.cbox(m, 'dressed', .006, s1-s0-.006, G.uniform(-.012, .008), t+G.uniform(-.015, .015), 0, hh, G.uniform(.62, .88), 'b', at=(*c, 0), yaw=yaw+G.uniform(-.02, .02), c=.024)
    for a, b in zip(I, np.roll(I, -1, 0)): m.quad('clay', [*b, .0], [*a, .0], [*a, h*.86], [*b, h*.86], None, .18)          # soot between the stones on the side of the fire
    R = [np.array([math.cos(x)*(w-t)*k*1.05, math.sin(x)*(d-t)*k*1.05]) for k in (.55,) for x in np.linspace(0, math.tau, 9)[:-1]]; z_ = .115
    m.poly('clay', [[*p, z_] for p in R], None, .34); E = [np.clip(p*2.4, I.min(0), I.max(0)) for p in R]
    for a, b, c, e in zip(R, R[1:]+R[:1], E, E[1:]+E[:1]): m.quad('clay', [*c, .06], [*e, .06], [*b, z_], [*a, z_], None, [.12, .12, .34, .34])          # ash heaped to the middle
    m.poly('clay', [[*p, .059] for p in I], None, .12)
    for r in (.2, 1.3, 2.5, 3.9): c, s = math.cos(r), math.sin(r); m.beam('beam', [c*.42, s*.3, .12], [c*.03, s*.03, .30], .08, .08, .4, ends=True)
    m.boxes.append([0, 0, h/2, 2*w, 2*d, h, 0.]); return m


def oven(style):
    """Domed clay oven on a masonry shelf."""
    m = Mesh(); base = 'dressed' if style in ('dres', 'civic', 'velothi', 'imperial') else 'clay'; B(m, base, -.75, .75, 0, 1.0, 0, .62, .9, 'sb'); B(m, 'trim', -.8, .8, 0, 1.05, .62, .74, 1., 's', 'nosing')
    a = np.linspace(0, math.pi/2, 6); m.lathe('clay', [0, .48, .74], [(.62*math.cos(x)**.8 if x < 1.5 else 0., .78*math.sin(x)) for x in a], 14, [.7, .9, 1, 1, 1, .9])
    m.lathe('clay', [0, .40, 1.45], [(.13, 0), (.11, 1.15)], 8, .7)
    P = outline('round', .30, 0, .46, .40, 3); f = front(-.30, .30, 1.085, .745, 1.4); m.poly('clay', f.at(P[:, 0], P[:, 1], .012), None, .08); band(m, f, P, .09, .06, 'clay', (0., .03), True, .9); m.boxes.append([0, .52, .75, 1.6, 1.05, 1.5, 0.]); return m


def embers(m, x0, x1, y0, y1, z, n=46):
    """A fire bed as it lies when the cook has raked it: a kerb of clay round it, grey ash heaped to the back, and black coals."""
    G = np.random.default_rng(n); k = .05
    for a, b, c, d in ((x0-k, x1+k, y1, y1+k), (x0-k, x0, y0, y1), (x1, x1+k, y0, y1)): B(m, 'clay', a, b, c, d, z, z+.075, .62, 'b')
    X, Y = np.linspace(x0, x1, 9), np.linspace(y0, y1, 6); P = np.array([[(x, y, z+.012+.045*math.exp(-((x/(x1-x0)*2.6)**2+((y-y0-.4*(y1-y0))/(y1-y0)*2.4)**2))+G.uniform(0, .010)) for x in X] for y in Y]); C = np.array([[np.array((.34, .32, .30))*G.uniform(.7, 1.1) for _ in X] for _ in Y]).reshape(-1, 3); m.grid('lime', P, np.array([[(x, y) for x in X] for y in Y]), C, True)
    for _ in range(n): x, y = G.normal((x0+x1)/2, (x1-x0)*.17), G.normal(y0+(y1-y0)*.5, (y1-y0)*.16); s = G.uniform(.012, .030); x, y = np.clip(x, x0+s, x1-s), np.clip(y, y0+s, y1-s); m.box('lime', (x, y, z+.035), (2*s, 1.5*s, 1.3*s), G.uniform(0, 3), top=G.uniform(.45, .8), col=np.array((.075, .068, .065))*G.uniform(.8, 1.6))


def stove(style, H):
    """A small raised cooking hearth for a small room: plinth, arched fire mouth, hot plate and a flue to the ceiling."""
    m = Mesh(); mat = body(style) if style in STONE else 'clay'; s = tone(style); w = .52; f = front(-w, w, .62, 0, .84); a = 'pointed' if style in ('dres', 'velothi', 'civic') else 'round'; P = outline(a, w, .14, .62, .52, 4)
    zone(m, f, 0, .84, mat, [P], 0., None, lambda x, y: np.interp(y, [0, .84], [.7, 1.])[:, None]*np.ones(3)*s, corner=0); reveal(m, f, P, .57, 'clay', 0., .04, 'fill', 'clay', None, .16, .04, True, .03); band(m, f, P, .09, .03, 'clay' if style not in STONE else 'trim', T('voussoir') if style in STONE else (0., .03), True, .95)
    B(m, mat, -w, w, 0, .62, 0, .84, .85*s, 'nstb'); B(m, 'trim', -w-.05, w+.05, 0, .67, .84, .92, 1., 'b', 'nosing'); embers(m, -.36, .36, .16, .58, .92)
    A = [np.array([x, y, .92]) for x, y in ((.40, .18), (-.40, .18), (-.40, 0), (.40, 0))]; q = [np.array([x, y, 1.75]) for x, y in ((.17, .26), (-.17, .26), (-.17, 0), (.17, 0))]
    for i, j in ((0, 1), (1, 2), (3, 0)): m.quad(mat, A[i], A[j], q[j], q[i], None, np.array([.22, .22, .80, .80])[:, None]*np.ones(3)*s)
    B(m, mat, -.17, .17, 0, .26, 1.75, H, .85*s, 'tb'); B(m, 'trim', -.20, .20, 0, .29, 1.72, 1.82, .95, '', 'nosing'); m.boxes += [[0, .33, .46, 1.1, .67, .92, 0.], [0, .13, H/2+.5, .36, .27, H-1., 0.]]; return m


def forge(style):
    m = Mesh(); s = np.array((.66, .68, .72)) if style == 'imperial' else 1.; B(m, 'dressed', -1.05, 1.05, 0, 1.15, 0, .78, .9*s, 'sbt'); B(m, 'trim', -1.1, 1.1, 0, 1.2, .78, .92, s, 'sb', 'nosing')
    B(m, 'clay', -.55, .55, .3, .95, .90, 1.02, .5, 'b'); embers(m, -.52, .52, .33, .92, 1.02, 80)
    for x in (-.98, .98): m.beam('beam', [x, 1.08, .92], [x, 1.08, 2.05], .13, .13, .9)
    m.beam('beam', [-1.12, 1.08, 2.05], [1.12, 1.08, 2.05], .17, .2, .9, ends=True); q = lambda x, y, z: np.array([x, y, z], float); A = [q(1.05, 1.15, 2.13), q(-1.05, 1.15, 2.13), q(-1.05, 0, 2.13), q(1.05, 0, 2.13)]; C = [q(.36, .5, 3.4), q(-.36, .5, 3.4), q(-.36, 0, 3.4), q(.36, 0, 3.4)]
    for i, j in ((0, 1), (1, 2), (3, 0)): m.quad('dressed', A[i], A[j], C[j], C[i], None, np.array([.8, .8, .55, .55])[:, None]*np.ones(3)*s); m.quad('clay', A[j]-[0, 0, .01], A[i]-[0, 0, .01], C[i]-[0, 0, .05], C[j]-[0, 0, .05], None, .12)
    m.boxes += [[0, .58, .46, 2.2, 1.2, .92, 0.], [0, .5, 2.9, 1.6, .9, 1.4, 0.]]; return m


# ---------------------------------------------------------------------------------------------- joinery and masonry
STONE = ('dres', 'civic', 'velothi', 'imperial', 'tsonac')
def tone(style): return np.array((.66, .68, .72)) if style == 'imperial' else 1.
def body(style): return dict(dres='lime', civic='dressed', velothi='block', imperial='dressed', tsonac='basalt').get(style, 'boards')


def counter(style, w, ends=True):
    m = Mesh(); d, h = .62, .98
    if style in STONE:
        s = tone(style); B(m, body(style), -w/2, w/2, 0, d, 0, h-.08, .88*s, 'bt'); B(m, 'trim', -w/2-.02, w/2+.02, -.02, d+.02, .42, .72, 1., 'bts', dict(dres='fret', civic='wine', velothi='bluetile', tsonac='glyph').get(style, 'plain')); B(m, 'dressed' if style != 'tsonac' else 'basalt', -w/2-.05, w/2+.05, 0, d+.05, 0, .12, .7*s, 'b')
    else:
        B(m, 'boards', -w/2, w/2, .02, d-.04, 0, h-.08, .9, 'bt'); 
        for x in np.linspace(-w/2+.06, w/2-.06, max(2, round(w/.9)+1)): m.beam('beam', [x, d-.03, 0], [x, d-.03, h-.08], .11, .07, .9)
        B(m, 'trim', -w/2-.02, w/2+.02, .0, d+.01, h-.30, h-.12, 1., 'bts', 'teal' if style == 'tile' else 'carved' if style == 'timber' else 'lash')
    B(m, 'beam', -w/2-.06, w/2+.06, -.05, d+.07, h-.08, h, 1., '', None); m.boxes.append([0, d/2, h/2, w+.1, d+.1, h, 0.]); return m


def press(style, w, h=2.05):
    """Built-in shelves: a masonry press with arched recesses, or open timber shelving."""
    m = Mesh(); n = max(1, round(w/.95))
    if style in STONE:
        d = .40; s = tone(style); f = front(-w/2, w/2, d, 0, h); a = 'pointed' if style in ('dres', 'civic', 'velothi') else 'round' if style == 'imperial' else 'rect'; hs = [outline(a, w*(i+.5)/n, .62, w/n-.24, h-.62-.2, 3) for i in range(n)]
        zone(m, f, 0, h, body(style), hs, 0., None, lambda s_, y: (np.interp(y, [0, .4, h], [.65, .95, 1.])[:, None])*np.ones(3)*s, corner=0); B(m, body(style), -w/2, w/2, 0, d, 0, h, .8*s, 'nsb')
        for i, o in enumerate(hs):
            reveal(m, f, o, d-.05, body(style), 0., 0., 'fill', body(style), None, .8, .5, True, .5); band(m, f, o, .08, .03, 'trim', T('voussoir'), False); x = w/2-w*(i+.5)/n
            for z in (1.02, 1.42): B(m, 'beam', x-(w/n-.24)/2, x+(w/n-.24)/2, .05, d-.03, z, z+.035, .8, 's')
        B(m, 'trim', -w/2-.04, w/2+.04, 0, d+.05, h, h+.12, 1., 's', 'nosing'); B(m, 'trim', -w/2-.015, w/2+.015, 0, d+.02, .28, .50, 1., 'sbt', dict(dres='fret', civic='wine', velothi='mould', tsonac='glyph').get(style, 'plain'))
    else:
        d = .38; mat = 'beam'
        for x in np.linspace(-w/2+.05, w/2-.05, n+1): m.beam(mat, [x, .05, 0], [x, .05, h], .08, .08, .8); m.beam(mat, [x, d-.05, 0], [x, d-.05, h], .08, .08, .9)
        for z in (.16, .62, 1.06, 1.5): B(m, 'deck' if style != 'reed' else 'reeds', -w/2, w/2, .02, d, z, z+.04, .9, 's', turn=False)
        if style == 'tile': B(m, 'trim', -w/2-.03, w/2+.03, 0, d+.03, h-.16, h, 1., 's', 'carved')
        else: B(m, 'beam', -w/2-.03, w/2+.03, 0, d+.03, h-.08, h, .9, 's')
    m.boxes.append([0, .2, h/2, w, .4, h, 0.]); return m


def bench(style, w):
    m = Mesh(); h, d = .45, .46
    if style in STONE: s = tone(style); B(m, 'dressed' if style not in ('velothi', 'tsonac') else body(style), -w/2, w/2, 0, d-.05, 0, h-.1, .85*s, 'sbt'); B(m, 'trim', -w/2-.03, w/2+.03, 0, d, h-.1, h, s, 's', 'nosing')
    else:
        B(m, 'deck' if style != 'reed' else 'reeds', -w/2, w/2, .02, d, h-.05, h, 1., 's')
        for x in np.linspace(-w/2+.12, w/2-.12, max(2, round(w/1.1)+1)): m.beam('beam', [x, .08, 0], [x, .08, h-.05], .08, .08, .8); m.beam('beam', [x, d-.08, 0], [x, d-.08, h-.05], .08, .08, .9)
        B(m, 'trim' if style == 'tile' else 'beam', -w/2, w/2, d-.04, d+.0, h-.16, h-.05, .95, 'sb', 'carved' if style == 'tile' else None)
    m.boxes.append([0, d/2, h/2, w, d, h, 0.]); return m


def bunk(style, w=2.06, tiers=1):
    """A built sleeping place, long side to the wall."""
    m = Mesh(); d = 1.0; h = .44 if tiers == 1 else .36
    if style in ('dres', 'civic', 'velothi') and tiers == 1:
        B(m, body(style), -w/2, w/2, 0, d-.04, 0, h-.08, .85, 'sbt'); B(m, 'trim', -w/2-.02, w/2+.02, 0, d, h-.08, h, 1., 's', 'nosing'); B(m, body(style), -w/2-.14, -w/2+.02, 0, d*.8, 0, 1.12, .92, 'sb'); B(m, 'trim', -w/2-.17, -w/2+.05, 0, d*.8+.03, 1.12, 1.2, 1., 's', 'nosing'); B(m, 'trim', -w/2, w/2, 0, .03, .62, .92, 1., 'sb', dict(dres='fret', civic='wine', velothi='bluetile')[style]); B(m, 'deck', -w/2+.05, w/2-.05, .06, d-.07, h-.01, h+.02, .8, 'sb')
    elif style == 'reed':
        for x in (-w/2, w/2): m.lathe('reeds', [x, .06, 0], [(.05, 0), (.05, 1.75)], 6); m.lathe('reeds', [x, d-.04, 0], [(.05, 0), (.05, .62)], 6)
        B(m, 'weave', -w/2, w/2, .02, d-.03, h-.09, h, 1., 's'); B(m, 'reeds', -w/2, w/2, d-.05, d, h-.13, h+.02, .9, 's', turn=True); B(m, 'weave', -w/2, w/2, 0, .035, h, 1.65, .95, 'sb'); B(m, 'trim', -w/2-.05, w/2+.05, -.01, .07, 1.62, 1.72, 1., 's', 'lash')
    else:
        H = h+.55 if tiers == 1 else 2.05
        for x in (-w/2+.05, w/2-.05):
            for y in (.05, d-.05): m.beam('beam', [x, y, 0], [x, y, H], .1, .1, .9); 
            m.beam('beam', [x, .05, H-.05], [x, d-.05, H-.05], .09, .09, .9)
        for t in range(tiers):
            z = h+t*1.05; B(m, 'boards', -w/2+.03, w/2-.03, .03, d-.03, z-.06, z, .9, ''); B(m, 'trim' if style == 'tile' else 'beam', -w/2, w/2, d-.07, d-.01, z-.14, z+.06, 1., '', 'carved' if style == 'tile' else None)
        B(m, 'boards', -w/2+.02, -w/2+.06, .05, d-.05, h, H-.05, .85, 'b')
        if tiers > 1:          # each level is made up: a straw mattress, a pillow, a blanket; the head at the boarded end
            from furniture import cushion, drape
            for t in range(tiers):
                b = Mesh(); y = w/2-.10; cushion(b, (0, 0, 0), d-.20, 2*y, .15, 'linen', 5, 5, seed=5+t); drape(b, -d/2+.12, d/2-.12, -y, y-.50, .158, .09, ('wine', 'ochre')[t % 2], 6, 7+t, .9, 1., -.2); cushion(b, (0, y-.22, .135), .52, .32, .12, 'linen', 5, 4, .05, 9+t)
                m.add(b, (0, d/2, h+t*1.05), math.pi/2)
    m.boxes += [[0, d/2, h/2, w, d, h, 0.]]+([[0, d/2, h+1.05-.05, w, d, .12, 0.]] if tiers > 1 else []); return m


def bins(style, w):
    """Slatted grain bin, open topped, divided."""
    m = Mesh(); d, h = 1.1, .92; n = max(1, round(w/1.1))
    for x in np.linspace(-w/2, w/2, n+1): B(m, 'boards', x-.025, x+.025, .03, d, 0, h, .85, 'b')
    for z in (.02, .32, .62): B(m, 'deck', -w/2, w/2, d-.03, d+.02, z, z+.26, .9, 's'); B(m, 'deck', -w/2, w/2, .0, .04, z, z+.26, .7, '')
    for x in np.linspace(-w/2, w/2, n+1): m.beam('beam', [x, d+.04, 0], [x, d+.04, h+.05], .1, .08, .9, ends=True); B(m, 'trim', x-.06, x+.06, d+.07, d+.09, .5, .6, 1., 's', 'strap')
    # the saltrice: heaped in each bin, higher at the back where the sacks were tipped
    for a, b in zip(np.linspace(-w/2, w/2, n+1)[:-1]+.02, np.linspace(-w/2, w/2, n+1)[1:]-.02):
        X, Y = np.linspace(a, b, 6), np.linspace(.03, d-.03, 6); Z = np.array([[.60+.17*max(0., math.sin(math.pi*(x-a)/(b-a)))**.8*(1-.55*(y/d))+.02*math.sin(9*x+7*y) for x in X] for y in Y])
        for r in range(5):
            for q in range(5): m.quad('lime', *[[X[c], Y[e], Z[e, c]] for c, e in ((q, r), (q+1, r), (q+1, r+1), (q, r+1))], [(X[c]*1.7, Y[e]*1.7) for c, e in ((q, r), (q+1, r), (q+1, r+1), (q, r+1))], np.array([1.02, .86, .56]))
    m.boxes += [[0, d, h/2, w, .1, h, 0.], [0, .02, h/2, w, .05, h, 0.], [0, d/2, .33, w, d, .66, 0.], [-w/2, d/2, h/2, .06, d, h, 0.], [w/2, d/2, h/2, .06, d, h, 0.]]; return m


def worktop(style, w):
    m = Mesh(); d, h = .66, .86; B(m, 'deck', -w/2, w/2, 0, d, h-.07, h, 1., 's'); B(m, 'beam', -w/2, w/2, d-.05, d+.01, h-.17, h-.02, .9, 's')
    for x in (-w/2+.1, w/2-.1): m.beam('beam', [x, d-.08, 0], [x, d-.08, h-.07], .1, .1, .9); m.beam('beam', [x, .02, .28], [x, d-.1, h-.12], .08, .08, .8)
    B(m, 'deck', -w/2+.05, w/2-.05, .02, d-.14, .20, .24, .7, 's'); B(m, 'boards', -w/2, w/2, 0, .03, h, h+.34, .9, 'sb'); m.boxes.append([0, d/2, h/2, w, d, h, 0.]); return m


def readingrest(style, w):
    m = Mesh(); s = tone(style); B(m, body(style) if style in STONE else 'boards', -w/2, w/2, 0, .5, 0, .72, .88*s, 'sbt'); q = [[-w/2-.03, .56, .74], [-w/2-.03, 0, 1.1], [w/2+.03, 0, 1.1], [w/2+.03, .56, .74]]; m.quad('deck', *q[::-1] if False else (q[3], q[2], q[1], q[0]), None, 1.); B(m, 'beam', -w/2-.03, w/2+.03, .54, .62, .68, .85, .95, '')
    on = lambda y: .74+(.56-y)/.56*.36          # a frame round the slope and a rail across it, with the lip in front that keeps a book from sliding off
    for x0, x1 in ((-w/2-.045, -w/2+.03), (w/2-.03, w/2+.045), *(((-.022, .022),) if w > 1.2 else ())): m.beam('beam', [(x0+x1)/2, .0, on(0)+.012], [(x0+x1)/2, .55, on(.55)+.012], x1-x0, .05, .8)
    m.beam('beam', [-w/2-.045, .03, on(.03)+.02], [w/2+.045, .03, on(.03)+.02], .07, .07, .85)
    for x, g in ((-w/2, 1), (w/2, -1)): p = [[x, 0, .72], [x, .5, .72], [x, .5, .775], [x, 0, 1.09]]; m.quad(body(style) if style in STONE else 'boards', *(p if g < 0 else p[::-1]), None, .8)
    B(m, 'trim', -w/2-.012, w/2+.012, .0, .515, .34, .60, 1., 'sbt', dict(dres='fret', civic='wine', velothi='mould').get(style, 'carved')); m.boxes.append([0, .27, .45, w, .55, .9, 0.]); return m


def basin(style):
    m = Mesh(); s = tone(style); mat = 'dressed' if style in STONE else 'clay'; B(m, mat, -.34, .34, .02, .46, 0, .56, .85*s, 'sbt'); A = np.array([(-.48, 0), (.48, 0), (.48, .58), (-.48, .58)]); I = np.array([(-.38, .1), (.38, .1), (.38, .48), (-.38, .48)])
    B(m, 'trim', -.48, .48, 0, .58, .56, .80, 1., 'st', 'mould')
    for i in range(4): j = (i+1) % 4; m.quad('trim', [*A[i], .8], [*A[j], .8], [*I[j], .8], [*I[i], .8], [(0, T('plain')[0]), (.2, T('plain')[0]), (.2, T('plain')[0]+.02), (0, T('plain')[0]+.02)]); m.quad(mat, [*I[j], .62], [*I[i], .62], [*I[i], .8], [*I[j], .8], None, .6)
    m.poly(mat, [[*p, .62] for p in I], None, .4); m.boxes.append([0, .29, .4, .96, .58, .8, 0.]); return m


def rails(style, w, h=2.1):
    """Two posts and three bars for hides, mats, nets or wet clothes."""
    m = Mesh()
    for x in (-w/2, w/2): m.beam('beam', [x, .22, 0], [x, .22, h], .11, .11, .9, ends=True); m.beam('beam', [x, .0, h-.5], [x, .22, h-.08], .07, .07, .8)
    for z in (h-.12, h-.72, h-1.32): m.lathe('beam', [0, 0, 0], [(0, 0)], 3) if False else m.beam('beam', [-w/2-.12, .22, z], [w/2+.12, .22, z], .06, .06, .95, ends=True)
    m.boxes.append([0, .22, h/2, w, .14, h, 0.]); return m


def sun9(m, z0, k=1., back=0.):
    """The Nine's sign: a gilt sun with nine rays, raised on a painted recess. k: how much larger than a side shrine's."""
    v0, v1 = T('gilt'); vm = (v0+v1)/2; P = lambda q, a, y: np.array([q*k*math.sin(a), back+y*k, z0+q*k*math.cos(a)]); s9 = math.tau/18
    for i in range(9):
        for j, (R, g) in enumerate(((.40, .085), (.27, .06))):          # long rays, and short ones between them
            a = math.tau*i/9+j*s9; tip, l, c, rt = P(R, a, .052), P(.13, a-g*2.6, .05), P(.13, a, .078), P(.13, a+g*2.6, .05); m.tris('trim', [l, tip, c], [(0, v0), (R/4, vm), (0, vm)], 1.2); m.tris('trim', [c, tip, rt], [(0, vm), (R/4, vm), (0, v1)], 1.0)
    for i in range(18):          # the face: a low boss with a rim
        a, b = i*s9, (i+1)*s9
        for q0, y0, q1, y1, c in ((.155, .05, .145, .085, .9), (.145, .085, .12, .085, 1.25), (.12, .085, .0, .11, 1.1)):
            A = [P(q0, a, y0), P(q1, a, y1), P(q1, b, y1), P(q0, b, y0)]; uv = [(q0*a/4, v0), (q0*a/4, vm), (q0*b/4, vm), (q0*b/4, v0)]
            m.tris('trim', [A[3], A[1], A[0]], [uv[3], uv[1], uv[0]], c); q1 and m.tris('trim', [A[3], A[2], A[1]], [uv[3], uv[2], uv[1]], c)


def niche(style, w=.95, h=2.2, sun=False):
    """A household shrine: a framed recess with a shelf for the ancestors' things."""
    m = Mesh(); d = .30; a = 'pointed' if style in ('dres', 'civic', 'velothi') else 'round' if style == 'imperial' else 'rect'; mat = 'dressed' if style == 'dres' else body(style); s = tone(style); f = front(-w/2, w/2, d, 0, h); o = outline(a, w/2, .90, w-.32, h-1.06, 4)
    zone(m, f, 0, h, mat, [o], 0., None, lambda s_, y: np.interp(y, [0, .5], [.7, 1.])[:, None]*np.ones(3)*s, corner=0); B(m, mat, -w/2, w/2, 0, d, 0, h, .85*s, 'nsb'); reveal(m, f, o, d-.04, 'trim' if False else mat, 0., 0., 'fill', 'dome' if sun else dict(velothi='dome', dres='ochre').get(style, mat), (lambda uv: uv*[1, .9]+[0, .03]) if sun else None, .8, .55, True, .7)
    if sun: sun9(m, 1.98)
    band(m, f, o, .10, .035, 'trim', T(dict(dres='gilt', velothi='bluetile', civic='gilt', tile='teal').get(style, 'voussoir')), False); B(m, 'trim', -w/2-.05, w/2+.05, 0, d+.12, .80, .90, 1., 's', 'nosing'); B(m, 'trim', -w/2-.015, w/2+.015, 0, d+.02, .42, .66, 1., 'sbt', dict(dres='fret', velothi='mould', civic='wine', tile='teal').get(style, 'carved')); m.boxes.append([0, .15, h/2, w, .3, h, 0.]); return m


def altar(style='velothi', big=True):
    """The devotion wall of a shrine: steps, altar block, and behind it a solid pier with a deep lit recess. The Dunmer's is pointed, in blue glaze and gilt; the Nine's is round, with their sun."""
    m = Mesh(); nine = style == 'imperial'; w, h = (1.96, 3.7) if nine else (2.3, 3.6); d = .42; mat = 'dressed' if nine else 'block'; tint = tone(style); kind = 'round' if nine else 'pointed'; f = front(-w/2, w/2, d, .45, h); o = outline(kind, w/2, .75, 1.35, 2.05, 6)
    zone(m, f, 0, h-.45, mat, [o], 0., None, lambda s_, y: np.interp(y, [0, 1.], [.78, 1.])[:, None]*np.ones(3)*tint, corner=0); B(m, mat, -w/2, w/2, 0, d, 0, h, .88*tint, 'nsb'); B(m, mat, -w/2, w/2, d-.01, d, 0, .46, .8*tint, 'sbtwe')
    reveal(m, f, o, .36, mat, .04, 0., 'fill', 'dome', lambda uv: uv*[1, .9]+[0, .03], .9, .7, True, .9)
    band(m, f, o, .11, .06, 'trim', T('gilt'), True); A = outline(kind, w/2, .75, 1.35+.22, 2.05+.12, 6); band(m, f, A, .26, .035, 'trim', T('voussoir' if nine else 'bluetile'), True)
    for x in (-1, 1): B(m, 'trim', x*(w/2-.11)-.11, x*(w/2-.11)+.11, 0, d+.07, 1.0, h-.22, tint, 'sb', 'plain'); B(m, 'trim', x*(w/2-.11)-.14, x*(w/2-.11)+.14, 0, d+.10, h-.50, h-.24, 1., 'sb', 'gilt')          # a slim pier each side to carry the head
    B(m, 'trim', -w/2-.09, w/2+.09, 0, d+.15, h-.22, h, tint, 's', 'mould'); B(m, 'trim', -w/2-.03, w/2+.03, 0, d+.08, .98, 1.10, tint, 'sb', 'nosing')
    if nine: sun9(m, 2.18, 1.35, .04)
    for k, (r, z) in enumerate(((1.95, .15), (1.6, .30), (1.25, .45))):
        r *= .82 if nine else 1.
        A_ = np.linspace(0, math.pi, 13); P = np.column_stack((r*np.cos(A_), .1+r*.82*np.sin(A_)))
        m.poly('dressed', np.column_stack((P, np.full(13, z))), None, .95)
        for i in range(12): L = math.dist(P[i], P[i+1]); v = T('nosing'); m.quad('trim', [*P[i], z-.15], [*P[i+1], z-.15], [*P[i+1], z], [*P[i], z], [(i*L/4, v[0]), ((i+1)*L/4, v[0]), ((i+1)*L/4, v[1]), (i*L/4, v[1])], .95)
        m.boxes.append([0, .1+r*.35, z-.075, r*1.7, r*.75, .15, 0.])
    B(m, 'dressed', -.62, .62, .42, .92, .45, 1.25, .95, 'sb'); B(m, 'trim', -.72, .72, .38, 1.0, 1.25, 1.37, 1., '', 'nosing'); B(m, 'trim', -.64, .64, .42, .94, .72, 1.0, 1., 'sbt', 'gilt'); m.boxes += [[0, .7, .9, 1.4, .6, 1., 0.], [0, .2, h/2, w, .4, h, 0.]]; return m


def grille(w, h=2.4):
    """Iron bars between two posts: a cell front, a strongroom, a cashier's screen."""
    m = Mesh(); 
    for z in (.08, h*.5, h-.06): m.beam('bronze', [-w/2, 0, z], [w/2, 0, z], .05, .07, .35)
    for x in np.linspace(-w/2+.08, w/2-.08, max(2, round(w/.14))): m.beam('bronze', [x, 0, 0], [x, 0, h], .028, .028, .35, up=(1, 0, 0))
    for x in (-w/2, w/2): m.beam('beam', [x, 0, 0], [x, 0, h+.05], .13, .13, .9, ends=True)
    m.boxes.append([0, 0, h/2, w, .12, h, 0.]); return m


def screen(style, w=1.7, h=1.95):
    """A standing screen that keeps a sleeping place from the door."""
    m = Mesh(); mat = 'weave' if style in ('reed', 'timber', 'dres', 'velothi') else 'boards'
    for x in (-w/2, 0, w/2): m.beam('beam', [x, 0, 0], [x, 0, h], .08, .08, .9, ends=True)
    for z in (.12, h-.1): m.beam('beam', [-w/2, 0, z], [w/2, 0, z], .07, .06, .9)
    B(m, mat, -w/2+.03, w/2-.03, -.012, .012, .14, h-.1, .95, 'tbew'); B(m, 'trim', -w/2+.03, w/2-.03, -.02, .02, h-.42, h-.22, 1., 'tbew', 'teal' if style in ('tile', 'dres') else 'bluetile' if style == 'velothi' else 'lash'); m.boxes.append([0, 0, h/2, w, .1, h, 0.]); return m


def dais(style, w, d, h=.32):
    m = Mesh(); s = tone(style); mat = 'flag' if style == 'dres' else 'dressed' if style in STONE else 'deck'
    for k in (0, 1): e = .32*(1-k); z = h*(k+1)/2; B(m, 'trim' if style in STONE else 'beam', -w/2-e, w/2+e, 0, d+e, z-h/2, z, 1.*np.mean(s), 'sbt', 'nosing' if style in STONE else None); (m.poly(mat, [[-w/2-e, 0, z], [w/2+e, 0, z], [w/2+e, d+e, z], [-w/2-e, d+e, z]], None, .95*s))
    m.boxes += [[0, d/2, h/2, w, d, h, 0.], [0, d/2+.16, h/4, w+.64, d+.32, h/2, 0.]]; return m


ARCH = 1.0                   # how far an arcade's arches rise from their springing


def pier(style, h, slim=False, arcade=False):
    """A free pier. Stone: square with stepped foot and cap, or a round column. Timber: a post on a carved stone foot, with braces."""
    m = Mesh()
    if slim:
        mat = 'block' if style == 'velothi' else 'dressed'; r = .19; B(m, mat, -.27, .27, -.27, .27, 0, .30, .8, 'b'); m.lathe('trim', [0, 0, 0], [(.26, .30), (.27, .36), (.22, .42), (r, .44)], 12, .95, wraps=.4); m.lathe(mat, [0, 0, 0], [(r, .44), (r*.96, h-.95)], 12, [.85, 1.], wraps=1)
        for z, k, t in ((h-.95, 'gilt', .08), (h-.87, dict(velothi='bluetile').get(style, 'fret'), .24), (h-.63, 'gilt', .08)): e = .205; v = T(k); a = np.linspace(0, math.tau, 13); [m.quad('trim', [e*math.cos(p), e*math.sin(p), z], [e*math.cos(q), e*math.sin(q), z], [e*math.cos(q), e*math.sin(q), z+t], [e*math.cos(p), e*math.sin(p), z+t], [(p*e/4*2, v[0]), (q*e/4*2, v[0]), (q*e/4*2, v[1]), (p*e/4*2, v[1])], 1.) for p, q in zip(a, a[1:])]
        m.lathe(mat, [0, 0, 0], [(.205, h-.55), (.24, h-.47), (.30, h-.36)], 12, [.8, .9, 1.], wraps=1); B(m, mat, -.33, .33, -.33, .33, h-.36, h-.18, .95, 't'); B(m, mat, -.28, .28, -.28, .28, h-.18, h, .9, 't'); m.boxes.append([0, 0, h/2, .42, .42, h, 0.]); return m
    if style in STONE:
        s = tone(style); mat = 'dressed' if style != 'tsonac' else 'basalt'; mat = 'block' if style == 'velothi' else mat; band_ = dict(dres='fret', civic='wine', velothi='bluetile', tsonac='teal').get(style, 'plain')
        if arcade:             # the cap sits where the arches spring, a plain block carries on up between them
            t = h-ARCH; B(m, mat, -.36, .36, -.36, .36, 0, .22, .8*s, 'b'); B(m, 'trim', -.33, .33, -.33, .33, .22, .34, .95, '', 'nosing'); B(m, mat, -.27, .27, -.27, .27, .34, t-.26, .95*s, 'bt'); B(m, 'trim', -.29, .29, -.29, .29, t-.62, t-.30, 1., '', band_); B(m, 'trim', -.305, .305, -.305, .305, t-.30, t-.25, 1., '', 'gilt')
            for k, e in enumerate((.31, .37)): B(m, mat, -e, e, -e, e, t-.25+k*.125, t-.125+k*.125, .95*s, '')
            B(m, mat, -.19, .19, -.19, .19, t, h, .9*s, 'bt'); m.boxes.append([0, 0, h/2, .54, .54, h, 0.]); return m
        B(m, mat, -.36, .36, -.36, .36, 0, .34, .8*s, 'b'); B(m, mat, -.27, .27, -.27, .27, .34, h-.62, .95*s, 'bt'); B(m, 'trim', -.29, .29, -.29, .29, h-.98, h-.66, 1., '', band_)
        for k, e in enumerate((.32, .40, .48)): B(m, mat, -e, e, -e, e, h-.62+k*.207, h-.413+k*.207, .95*s, 't')
    else:
        B(m, 'basalt' if style == 'tile' else 'rubble', -.27, .27, -.27, .27, 0, .55, .95, 'b'); B(m, 'beam', -.155, .155, -.155, .155, .55, h, .95, 'b', turn=True); B(m, 'trim', -.175, .175, -.175, .175, h-1.05, h-.83, 1., '', 'teal' if style == 'tile' else 'carved'); 
        for a in range(4): c, s = math.cos(a*math.pi/2), math.sin(a*math.pi/2); t = np.linspace(0, 1, 5); path(m, 'beam', np.column_stack((c*(.15+.75*t**1.7), s*(.15+.75*t**1.7), h-.85+.83*t**.75)), .12, .10, col=.85, normal=(c*.5, s*.5, -.8))
    m.boxes.append([0, 0, h/2, .54, .54, h, 0.]); return m


def pilaster(style, h):
    """A flat pier against a wall, from its foot to the springing or the ceiling, its cap stepping out."""
    m = Mesh(); s = tone(style); mat = dict(velothi='block', tsonac='basalt').get(style, 'dressed'); band_ = dict(dres='fret', civic='wine', velothi='bluetile', tsonac='teal', imperial='mould').get(style, 'mould'); w, d = .25, .16
    B(m, mat, -w-.07, w+.07, 0, d+.07, 0, .42, .8*s, 'sb'); B(m, 'trim', -w-.09, w+.09, 0, d+.09, .42, .52, 1., 's', 'nosing'); B(m, mat, -w, w, 0, d, .52, h-.5, .97*s, 'sbt')
    for z in ((h-.86,) if h < 4 else (h-.86, h*.48)): B(m, 'trim', -w-.02, w+.02, 0, d+.02, z, z+.30, 1., 's', band_)
    for k, e in enumerate((.05, .12, .19)): B(m, mat, -w-e, w+e, 0, d+e, h-.5+k*.167, h-.333+k*.167, (.82+.08*k)*s, 's'+('t' if k < 2 else ''))
    m.boxes.append([0, d/2, h/2, 2*w, d, h, 0.]); return m


def corbel(style, low=False):
    """Stepped stone under a rib's springing. Its top is at z = 0."""
    m = Mesh(); s = tone(style); mat = 'dressed' if style != 'velothi' else 'block'
    for k, (e, d) in enumerate(((.10, .09), (.15, .15), (.20, .21), (.25, .28))):
        if low and k < 3: continue          # over the point of an arch there is room for one stone
        z = -.56+k*.14; B(m, mat, -e, e, -.05, d, z, z+.14, (.66+.1*k)*s, 's'+('t' if k < 3 else ''))
    m.boxes += [[0, .07, -.07 if low else -.42, .36, .16, .14 if low else .28, 0.], [0, .13, -.07, .50, .30, .14, 0.]]; return m


# Where each fixture burns, for docs/fire-kit.md: kind, metres out from the wall to the middle of its bed, the bed's height, its width, where a
# pot stands (out, height), the light's own place (out, height) where a recess would hide it, and the light's strength in our pictures.
BED = dict(hearth=('hearth', .50, .125, .58, (.92, .10), (.86, .62), 34), stove=('cook', .335, .15, .55, (.38, .35), (.72, .5), 18), forge=('forge', .62, 1.025, .60, None, None, 34), oven=('shut', .40, .76, None, None, None, 0),
           firepit=('hearth', 0., .07, .86, (0., .07), None, 40), lamp=('lantern', .2, 0., None, None, None, 24))


def burn(c, r, what, at, yaw, holder, big=1., watts=None):
    """The one row of a fire, its light in our count and pictures, and the spot by it that furnishing uses."""
    kind, y, z, wide, pot, lit, power = BED[what]; f = dict(id=f'{kind}-{1+sum(q["kind"] == kind for q in c.fires)}', kind=kind, at=at(y, z).round(3).tolist(), fixture=holder, room=r.id); c.fires.append(f)
    if wide: f['width'] = round(wide*big, 2)
    if what in ('hearth', 'firepit'): f.update(own_logs=True, shadow=not any(q.get('shadow') and q['room'] == r.id for q in c.fires))
    if kind == 'shut': return
    f['light'] = True
    if lit: f['light_at'] = at(*lit).round(3).tolist()
    l = fire.lights([f])[0]; c.lights.append(dict(at=l['at'], colour=l['colour'], watts=watts or power, radius=.07 if kind == 'lantern' else .16, kind='lamp' if kind == 'lantern' else 'fire', room=r.id, reach=l['radius'], fire=f['id']))
    if pot: c.reserves.append(dict(role='light', use=None, room=r.id, position=[*at(*pot).round(3).tolist(), round(yaw, 4)], extent=[.5, .5, .3], fitting=holder, note='the fire: a pot stands here', wall=None, area=None))


def lamp(style):
    """Bronze lantern on a wall arm."""
    m = Mesh(); m.beam('bronze', [0, 0, .12], [0, .22, .16], .03, .03, .8); m.beam('bronze', [0, .20, .16], [0, .20, .05], .02, .02, .8); B(m, 'bronze', -.05, .05, 0, .02, -.02, .2, .9, 's'); c = GLOW['amber'] if style != 'imperial' else GLOW['grille']
    for i in range(6): a, b = i*math.pi/3, (i+1)*math.pi/3; P = lambda t, z, r=.075: [r*math.cos(t), .2+r*math.sin(t), z]; m.quad('lampglass', P(a, -.16), P(b, -.16), P(b, .02), P(a, .02), cell(c, [(.1, .2), (.45, .2), (.45, .8), (.1, .8)]))
    m.lathe('bronze', [0, .2, 0], [(.02, -.21), (.085, -.18), (.085, -.155)], 6, .9); m.lathe('bronze', [0, .2, 0], [(.09, .015), (.085, .035), (.02, .09), (0, .1)], 6, .9); return m


def balance(style='tsonac'):
    """The plinth of the public balance: three round steps and a drum with an incised plumb line."""
    m = Mesh(); m.lathe('basalt', [0, 0, 0], [(1.35, 0), (1.35, .16), (1.05, .16), (1.05, .32), (.75, .32), (.75, .48), (0, .48)], 16, 1., smooth=False); m.lathe('basalt', [0, 0, .48], [(.42, 0), (.36, .9)], 12); v = T('glyph'); m.lathe('basalt', [0, 0, 1.38], [(.36, 0), (.5, .08), (.5, .2), (0, .2)], 12, smooth=False); m.boxes += [[0, 0, .24, 1.9, 1.9, .48, 0.], [0, 0, 1., .8, .8, 1.1, 0.]]; return m


# piece -> (maker, width, depth, clear floor in front, tall enough to need a wall without a window)
KIT = dict(stove=(stove, 1.14, .7, .95, True), hearth=(hearth, 1.95, .8, 1.1, True), oven=(oven, 1.65, 1.05, .9, True), forge=(forge, 2.25, 1.25, 1.2, True), counter=(counter, None, .66, .7, False), press=(press, None, .42, .7, True), bench=(bench, None, .46, .5, False),
           bunk=(bunk, 2.3, 1.02, .6, False), tiers=(bunk, 2.1, 1.02, .6, True), bins=(bins, None, 1.2, .8, False), worktop=(worktop, None, .7, .8, False), rest=(readingrest, None, .58, .75, False), basin=(basin, 1.0, .6, .6, False), rails=(rails, None, .32, .7, True), niche=(niche, .98, .42, .8, True), altar=(altar, 3.9, 1.75, 1.5, True), altar9=(altar, 2.04, 1.75, 1.5, True), niche9=(niche, 1.5, .42, .9, True), dais=(dais, 3.2, 2.5, 1.5, False))


def piece(c, r, kind, w=None):
    """Name and mesh of a fitting in this room's manner; made once, used by every room that asks."""
    import signs
    st = r.style if r.style in shells.STYLE else 'dres'; H = round((r.h+(.0 if not (r.roof and r.roof != 'flat') else 1.6))*10)/10
    if kind == 'hearth': H = r.info['dome']['spring'] if r.info.get('dome') else H; name = f'Hearth_{st}_{round(H*10)}'; make = lambda: hearth(st, H)
    elif kind == 'stove': name = f'Stove_{st}_{round(H*10)}'; make = lambda: stove(st, H)
    elif kind == 'niche9': name = 'Shrine_nine'; make = lambda: niche('imperial', 1.5, 3.0, True)
    elif kind == 'tiers': name = 'Bunk2'; make = lambda: bunk('timber', 2.06, 2)
    elif kind == 'dais': name = f'Dais_{st}_{round(w*100)}'; make = lambda: dais(st, w, 2.2)
    elif kind in signs.SIGNS: w = w or signs.SIGNS[kind][1]; name = f'Own_{kind}_{st if kind in ("ledge", "backrest") else "any"}_{round(w*100)}'; make = lambda: signs.solid(kind, st, w)
    elif KIT[kind][1] is None: name = f'{kind.title()}_{st}_{round(w*100)}'; make = lambda: KIT[kind][0](st, w)
    elif kind == 'altar': name = 'Altar_velothi'; make = altar
    elif kind == 'altar9': name = 'Altar_nine'; make = lambda: altar('imperial')
    else: name = f'{kind.title()}_{st}'; make = lambda: KIT[kind][0](st)
    if name not in c.pieces: c.pieces[name] = make()
    return name


# ---------------------------------------------------------------------------------------------- placing
class Floor:
    """What is taken on one room's floor, and whether a person can still get everywhere."""
    def __init__(self, r):
        self.r = r; self.wide = .27; self.block = []; self.keys = []; self.keep = list(r.solid); free = r.floor
        for i in range(r.n):
            for h in r.holes[i]:
                if h.kind in ('door', 'link'): self.keys.append(r.spot(i, h.s, .75 if h.kind == 'door' or not h.data.get('rise', 0) > .2 else .75+.28*math.ceil(h.data['rise']/.2)))
        for s in r.stairs: self.keys.append(np.asarray(s.foot)); self.block.append(s.area.difference(sh.union_all([Polygon(t[0]).buffer(.01) for t in s.treads[:s.open]])) if s.open else s.area)
        for s in r.info.get('below', []): self.keys.append(np.asarray(s.head))
        for v in r.info.get('void', []): self.block.append(v.buffer(.12))
        for p in r.info.get('piers', []): self.block.append(Point(p).buffer(.36, quad_segs=1))
    def walk(self, extra=()):
        w = self.wide; g = self.r.floor.buffer(-w-.03)-sh.union_all([b.buffer(w, quad_segs=2) for b in [*self.block, *extra]]); return g
    def joined(self, extra=(), keys=()):
        g = self.walk(extra); P = [p for p in sh.get_parts(g) if p.area > .02]; K = [*self.keys, *keys]
        if not K: return True
        near = [min(range(len(P)), key=lambda i: P[i].distance(Point(k))) if P else -1 for k in K]
        return bool(P) and len(set(near)) == 1 and all(P[near[0]].distance(Point(k)) < self.wide+.18 for k in K)


def tries(r, w, tall, off):
    """Stretches of wall, widest view first, that take a width. Yields (wall, centre)."""
    for i in range(r.n):
        L = r.length(i); bad = [(a, b) for a, b, k in r.claims[i] if tall or k not in ('window',)]; x = .06; cut = sorted(bad); free = []
        for a, b in cut+[(L-.06, L)]:
            if a-x >= w: free.append((x, a))
            x = max(x, b)
        for a, b in free:
            for s in dict.fromkeys([round(v, 2) for v in ((a+b)/2, a+w/2, b-w/2)]): yield i, s, b-a


SLIDE = {('Canal04.0.0', 'stove'): .10}          # a fitting that leaves too narrow a way past it goes this far along its wall


def put(c, r, F, q, within=None):
    """Stand a fitting against a free wall, or keep that wall and floor for the furnishing. True when it fits."""
    kind = q['fit']; K = KIT.get(kind); W0 = q['w'] or (K[1] if K else 1.5); D = q['d'] or (K[2] if K else .8); G = q['clear'] if q['clear'] is not None else (K[3] if K else .6); T_ = q['tall'] if q['tall'] is not None else (K[4] if K else (q['h'] or 1.) > 1.45); off = q.get('off', 0.)
    can = [W0]+([round(W0*f, 1) for f in (.8, .62)] if kind and K[1] is None and W0 > 1.3 else [])
    for W in can:
        best = _seek(r, F, q, W, D, G, T_, off, within)
        if best: break
    else: return kind == 'hearth' and q['use'] == 'cook' and put(c, r, F, dict(q, fit='stove', role='hearth'), within)      # a small room cooks on a small hearth
    _, i, s, foot, key, use = best; s += SLIDE.get((r.id, kind), 0.); at = np.append(r.spot(i, s, off), r.z)-c.origin; yaw = r.yaw(i); F.block.append(foot) if D > .2 else F.keep.append(foot); F.keys.append(key); r.claim(i, s-W/2-.04, s+W/2+.04, 'fitting' if not off else 'behind'); name = None
    if kind: name = piece(c, r, kind, W); c.put(name, at, yaw)
    if kind == 'discs':          # the row leaves out what would hang before a window
        gaps = [(s-h.s-h.w/2-.26, s-h.s+h.w/2+.26) for h in r.holes[i] if h.kind == 'window' and h.h0 < 2.07 and h.h0+h.t > 1.73 and abs(h.s-s) < (h.w+W)/2+.1]
        if gaps:
            import signs
            own = f'{name}_{c.id}'; c.refs[-1]['piece'] = own; c.pieces[own] = signs.solid(kind, r.style, W, gaps=gaps)
            if not any(q_['piece'] == name for q_ in c.refs): c.pieces.pop(name)
            name = own
    mark(c, r, q, r.spot(i, s, off+D/2), yaw, (W, D), name, i, foot, use)
    if q['role'] == 'berth': m = r.spot(i, s, D+.47); c.reserves.append(dict(role='wake', use=None, room=r.id, position=[*(np.append(m, r.z)-c.origin).round(3).tolist(), round(yaw, 4)], extent=[.95, .95, 1.86], fitting=None, note='', wall=i, area=None))
    if q['role'] == 'counter' and off: m = r.spot(i, s, off*.5); c.reserves.append(dict(role='idle', use=None, room=r.id, position=[*(np.append(m, r.z)-c.origin).round(3).tolist(), round(yaw, 4)], extent=[.91, .91, 1.93], fitting=None, note='who serves here', wall=i, area=None))
    if kind in ('altar', 'altar9'):          # a lantern on either pier of the altar: the brightest place in the room
        n = f'Lamp_{"imperial" if r.style == "imperial" else "thorn"}'; c.pieces.setdefault(n, lamp(r.style))
        for e in (-1, 1):
            g = s+e*(.87 if kind == 'altar9' else 1.04); z = r.z+2.0; c.put(n, np.append(r.spot(i, g, .49), z)-c.origin, yaw); burn(c, r, 'lamp', lambda y, h, g=g: np.append(r.spot(i, g, .69), z-.08)-c.origin, yaw, n, watts=30.)
    if kind in BED: burn(c, r, kind, lambda y, z: np.append(r.spot(i, s, off+y), r.z+z)-c.origin, yaw, name, 1.25 if name.endswith('_grand') else 1.)
    return True


def mark(c, r, q, mid, yaw, size, name, wall, foot, use):
    A = np.array((foot | use).bounds if use is not None else foot.bounds); o = c.origin
    c.reserves.append(dict(role=q['role'], use=q['use'], room=r.id, position=[*(np.append(mid, r.z)-o).round(3).tolist(), round(yaw, 4)], extent=[round(size[0], 2), round(size[1], 2), q['h'] or (2.0 if name else 1.)], fitting=name, note=q['note'], wall=wall, area=[round(float(v), 2) for v in ((A[0]+A[2])/2-o[0], (A[1]+A[3])/2-o[1], A[2]-A[0], A[3]-A[1])]))


def _seek(r, F, q, W, D, G, T_, off, within):
    best = None; want = q['where']; door = [r.spot(i, h.s) for i in range(r.n) for h in r.holes[i] if h.kind == 'door'] or [k for k in F.keys[:1]]; size = math.sqrt(r.poly.area)
    space = (within if within is not None else r.floor).buffer(.05); taken = sh.union_all([*F.block, *F.keep]) if F.block or F.keep else Polygon(); solid = sh.union_all(F.block) if F.block else Polygon(); pick = []
    for i, s, run in tries(r, W+.04, T_, off):
        a, b = r.spot(i, s-W/2, off), r.spot(i, s+W/2, off); m = r.inward(i); foot = Polygon([a, b, b+m*D, a+m*D]); use = Polygon([r.spot(i, s-W*.4, off+D), r.spot(i, s+W*.4, off+D), r.spot(i, s+W*.4, off+D+G), r.spot(i, s-W*.4, off+D+G)])
        full = use | Polygon([r.spot(i, s-W*.4, .02), r.spot(i, s+W*.4, .02), a+(b-a)*.9, a+(b-a)*.1]) if off else use
        if (foot-space).area > .02*foot.area+.01 or foot.intersection(taken).area > .012 or (full-r.floor).area > .12*full.area or full.intersection(solid).area > .10*full.area: continue
        mid = (a+b)/2; far = min((np.hypot(*(mid-p)) for p in door), default=size*.6)/size; end = min(s-W/2, r.length(i)-s-W/2); wk = r.kind[i]; lit = min((abs(h.s-s) for h in r.holes[i] if h.kind in ('window', 'shop')), default=9); v = door[0]-mid if len(door) else np.zeros(2); v = v/max(np.hypot(*v), 1e-6); face_ = float(v @ m)
        sc = {'back': far*1.2, 'far': far*2., 'near': -far*1.6, 'corner': 1.4*(end < .3)+far*.8, 'party': 1.*(wk in ('party', 'curtain', 'solid', 'open', 'inner')), 'light': 1.6*(lit < .8 and not T_)+.5*(lit < 1.8), 'face': 1.8*face_+.6*far, 'showy': 1.6*face_+.5*far+.4*(run > W+.6), 'any': 0.}[want]
        if T_: sc += .3*(wk != 'street')
        sc -= .5*(.15 < end < .8)+.5*(want not in ('face', 'showy') and end > 1.2 and abs(s-r.length(i)/2) > .5)      # tight to a corner, or in the middle: never an odd gap
        if want in ('face', 'showy'): sc -= .5*abs(s-r.length(i)/2)/r.length(i)
        pick.append((sc, i, s, foot, r.spot(i, s, off+D+min(G, .5)) if within is None else None, use))
    for sc, i, s, foot, key, use in sorted(pick, key=lambda x: -x[0])[:14]:
        if within is not None or F.joined([foot] if D > .2 else [], [key]+([r.spot(i, s, off*.5)] if off else [])): return sc, i, s, foot, key if key is not None else F.keys[0], use
    return None


def middle(c, r, F, q):
    """Free floor away from the walls: a table, a clay hearth, a stack to walk round."""
    w, d = q['mid']; gap = q['gap']; ax = shells.long_way(r.poly); best = []; cen = np.array((r.info['well'] if q['role'].startswith('open floor') and r.info.get('well') is not None and len(r.info.get('piers', [])) > 3 else r.poly).centroid.coords[0]); g = r.floor.buffer(-(gap*.75+min(w, d)/2))
    if g.is_empty: return False
    x0, y0, x1, y1 = g.bounds; solid = sh.union_all([*F.block, *F.keep]) if F.block or F.keep else Polygon(); n = 9 if r.poly.area < 90 else 16
    for x in np.linspace(x0, x1, n):
        for y in np.linspace(y0, y1, n):
            p = np.array([x, y])
            if not g.buffer(.01).contains(Point(p)): continue
            for a in (ax, np.array([-ax[1], ax[0]])):
                t = np.array([-a[1], a[0]]); foot = Polygon([p+a*i*w/2+t*j*d/2 for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]); room_ = foot.buffer(gap, join_style='mitre')
                if (room_-r.floor).area > .04*room_.area or room_.intersection(solid).area > .03*room_.area or foot.intersects(solid): continue
                same = [np.array(z['position'][:2])+c.origin[:2] for z in c.reserves if z['role'] == q['role'] and z['room'] == r.id]; sc = -np.hypot(*(p-cen)) if not same else -min(np.hypot(*(p-z)) for z in same)
                best.append((sc, tuple(p), a, foot, room_))
    for sc, p, a, foot, room_ in sorted(best, key=lambda x: -x[0])[:10]:
        if not F.joined([foot]): continue
        yaw = math.atan2(a[1], a[0]); at = np.append(p, r.z)-c.origin; F.block.append(foot); name = None
        if q['kind'] == 'firepit': name = f'Firepit_{r.style}'; c.pieces.setdefault(name, firepit(r.style)); burn(c, r, 'firepit', lambda y, z: at+[0, 0, z], 0., name)
        elif q['kind'] == 'balance': name = 'Balance'; c.pieces.setdefault(name, balance())
        if name: c.put(name, at, yaw)
        mark(c, r, q, np.array(p), yaw, (w, d), name, None, foot, room_); return True
    return False


def rows(c, r, F, q):
    """Benches in pairs with an aisle between, one behind another, all looking at the first shrine of the room, or at whatever `to` names."""
    w, d = q['rows']; S = next((z for z in c.reserves if z['role'] == q['to'] and z['room'] == r.id), None)
    if S is None: return False
    t = S['position'][3]; o = np.array([-math.sin(t), math.cos(t)]); a = np.array([o[1], -o[0]]); p0 = np.array(S['position'][:2])+c.origin[:2]; solid = sh.union_all([*F.block, *[k.buffer(-.5) for k in F.keep]]); n = 0
    if q.get('along'):          # the wall behind the altar stands askew: the benches follow the length of the room, either side of its middle line
        ax = np.asarray(shells.long_way(r.poly)); o = ax if ax @ o > 0 else -ax; a = np.array([o[1], -o[0]]); t = math.atan2(-o[0], o[1]); mid = np.array(r.poly.centroid.coords[0]); p0 = mid+o*((p0-mid) @ o)
    # a kneeler's elbow room may be shared
    if q.get('ring'):          # a council: benches on all four sides of the open floor, everyone facing everyone
        W, D = S['extent'][0]/2+q['first'], S['extent'][1]/2+q['first']; u = np.array([math.cos(t), math.sin(t)]); v = np.array([-u[1], u[0]])
        for x, y, turn in [(k*(w/2+.12), -D, math.pi) for k in (-1, 1)]+[(k*(w/2+.12), D, 0.) for k in (-1, 1)]+[(-W, 0, math.pi/2), (W, 0, -math.pi/2)]:
            p = p0+u*x+v*y; e = u if abs(y) > 0 else v; n_ = v if abs(y) > 0 else u; foot = Polygon([p+e*i*w/2+n_*j*d/2 for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
            if not r.floor.buffer(-.15).contains(foot) or foot.intersects(sh.union_all(F.block).buffer(-.02)) and any(foot.intersection(b).area > .02 for b in F.block) or not F.joined([foot]): continue
            F.block.append(foot); mark(c, r, q, p, t+turn, (w, d), None, None, foot, foot.buffer(.3, join_style='mitre')); n += 1
        return n > 0
    for k in range(q['most']):
        for s in (-1, 1):
            p = p0+o*(q['first']+k*q['step'])+a*(q['shift']+s*(w/2+q['aisle']/2)); foot = Polygon([p+a*i*w/2+o*j*d/2 for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
            if not r.floor.buffer(-.15).contains(foot) or foot.intersects(solid) or not F.joined([foot]): continue
            F.block.append(foot); mark(c, r, q, p, t+math.pi if t <= 0 else t-math.pi, (w, d), None, None, foot, foot.buffer(.3, join_style='mitre')); n += 1
    return n > 0


def cage(c, r, F, q):
    """A corner of the room shut off by iron bars, with a gateway; what it holds is placed inside it."""
    w0, d0 = q['cage']; best = None; gate = 1.15; door = [r.spot(i, h.s) for i in range(r.n) for h in r.holes[i] if h.kind == 'door']; solid = sh.union_all([*F.block, *F.keep]) if F.block or F.keep else Polygon()
    for f in (1., .88, .78, .7):
        w, d = w0*f, d0*f
        for i in range(r.n):                         # wall i ends where wall i+1 begins: the corner is i's right-hand end seen from the room, s = 0
            j = (i+1) % r.n; Li, Lj = r.length(i), r.length(j); u = r.inward(i); v = r.inward(j)
            if abs(u @ v) > .45 or Li < w+.1 or Lj < d+.1: continue
            for flip in (0, 1):
                k, s0, t0 = (i, 0., Lj) if True else None
                a, bw = (w, d) if not flip else (d, w)
                if Li < a+.1 or Lj < bw+.1: continue
                P0 = r.ring[j]; P1 = r.spot(i, a); P3 = r.spot(j, Lj-bw); P2 = P1+(P3-P0); poly = Polygon([P0, P1, P2, P3])
                if (poly-r.floor).area > .02 or poly.intersection(solid).area > .02: continue
                if any(x < a and what in ('door', 'link', 'stair', 'fitting', 'well', 'behind') for x, y, what in r.claims[i]) or any(y > Lj-bw and what in ('door', 'link', 'stair', 'fitting', 'well', 'behind') for x, y, what in r.claims[j]): continue
                mid = (P1+P2)/2; o = (P1-P0)/np.hypot(*(P1-P0)); key = mid+o*.6
                sc = min((np.hypot(*(mid-z)) for z in door), default=1.)
                if (best is None or sc > best[0]) and F.joined([poly], [key]): best = (sc, i, j, a, bw, [P0, P1, P2, P3], poly, key)
        if best: break
    if not best: return False
    _, i, j, a, bw, (P0, P1, P2, P3), poly, key = best; o = c.origin; H = round(min(2.4, r.h-.25), 1)
    def bars(p, z):
        L = round(float(np.hypot(*(z-p)))*20)/20
        if L < .25: return
        n = f'Grille_{round(L*100)}_{round(H*10)}'; c.pieces.setdefault(n, grille(L, H)); t = (z-p)/np.hypot(*(z-p)); c.put(n, np.append((p+z)/2, r.z)-o, math.atan2(t[1], t[0])); F.block.append(LineString([p, z]).buffer(.08))
    t = (P2-P1)/np.hypot(*(P2-P1)); L = np.hypot(*(P2-P1)); bars(P2, P3); bars(P1, P1+t*(L-gate-.1)); g0, g1 = P1+t*(L-gate-.1), P1+t*(L-.1); F.keys.append(key)
    c.notes.append(f'{r.id}: gateway of {q["role"]} at {np.round((g0+g1)/2-o[:2], 2).tolist()}, {gate} wide, for a barred gate')
    mark(c, r, q, np.array(poly.centroid.coords[0]), r.yaw(i), (a, bw), None, i, poly, None); c.reserves.append(dict(role='gate', use=None, room=r.id, position=[*(np.append((g0+g1)/2, r.z)-o).round(3).tolist(), round(math.atan2(t[1], t[0]), 4)], extent=[gate, .15, 2.1], fitting=None, note=f'a barred gate shuts the {q["role"]}', wall=None, area=None))
    for x in q.get('inside', ()): put(c, r, F, x, poly)
    F.block.append(poly.buffer(-.1)); r.claim(i, 0, a, 'behind'); r.claim(j, r.length(j)-bw, r.length(j), 'behind'); return True


def piers(c, r):
    """The free piers that carry a gallery or a dome."""
    P = r.info.get('piers', [])
    if not P: return
    H = round(r.info['dome']['cap'] if r.info.get('dome') else r.h, 2); slim = bool(r.info.get('dome')); arc = not slim and r.style in STONE and r.style != 'tsonac'; n = f"{'Column' if slim else 'Arcade' if arc else 'Pier'}_{r.style}_{round(H*100)}"; c.pieces.setdefault(n, pier(r.style, H, slim, arc)); ax = shells.long_way(r.poly); yaw = math.atan2(ax[1], ax[0])
    for p in P:
        if r.info.get('dome'): v = np.asarray(p)-r.info['dome']['at']; yaw = math.atan2(v[1], v[0])
        c.put(n, np.append(p, r.z)-c.origin, yaw)
    if arc and r.info.get('well') is not None and len(P) > 3 and r.h > 2.9:          # woven cloths on the piers, on the side that looks into the court
        import furniture
        m0 = np.array(r.info['well'].centroid.coords[0]); top = H-ARCH-.70; c.pieces.setdefault('PierCloth', furniture.pier_cloth()); u = np.array([math.cos(yaw), math.sin(yaw)]); v = np.array([-u[1], u[0]])
        for p in P:
            k = np.asarray(p)-m0; out = -v*np.sign(k @ v); at = np.asarray(p)+out*.275; c.put('PierCloth', np.append(at, r.z+top-1.32)-c.origin, math.atan2(out[1], out[0])+math.pi/2)
    if arc:
        for p, q in zip(P, [*P[1:], P[0]]):
            d = np.asarray(q)-p; L = np.hypot(*d); w = round(L-.38, 2)
            if L > 1.4: k = f'ArcadeArch_{r.style}_{round(w*100)}_{round(H*100)}'; c.pieces.setdefault(k, shells.rib_arch(r.style, w, H, ARCH, .36)); c.put(k, np.append((np.asarray(p)+q)/2, r.z)-c.origin, math.atan2(d[1], d[0]))


PUBLIC = {'ThornPalace', 'Vicecanons', 'StoneMarket', 'Nine', 'OldKeep', 'SaintRorisReturn1', 'Cardruhn', 'Riana', 'GuildGranary'}


def springs(c, r):
    """What carries the ribs: pilasters to the floor in public rooms, corbels in homes. Tall halls get pilasters between their windows."""
    done = []
    def stand(i, s, h, w):
        h = round(h*20)/20; n = f'Pilaster_{r.style}_{round(h*20)*5}'; c.pieces.setdefault(n, pilaster(r.style, h)); c.put(n, np.append(r.spot(i, s), r.z)-c.origin, r.yaw(i)); r.claim(i, s-.3, s+.3, 'fitting')
    clear = lambda i, s, h: .33 < s < r.length(i)-.33 and not any(a < s+.36 and b > s-.36 for a, b, k in r.claims[i])
    if r.info.get('dome'):                           # a low hall runs out from the dome: arches step along it
        o, R, h = r.info['dome']['at'], r.info['dome']['R'], r.info['dome']['spring']; i = max(range(r.n), key=lambda k: r.length(k)); L = r.length(i); u = (r.spot(i, 1)-r.spot(i, 0)); v = r.inward(i); S = np.arange(.5, L-.4, .1); far = [s for s in S if np.hypot(*(r.spot(i, s)+v*1.5-o)) > R+1.2]
        want = np.linspace(far[0], far[-1]-.9, max(2, round((far[-1]-far[0])/2.9)+1)) if len(far) > 12 else []
        for t in want:
            for e in (0, .2, -.2, .4, -.4, .6, -.6, .8, -.8, 1., -1.):
                s = t+e; p = r.spot(i, s) if .4 < s < L-.4 else None
                if p is None: continue
                hit = LineString([p+v*.05, p+v*9]).intersection(r.poly.exterior)
                if hit.is_empty: continue
                q = np.array(min(sh.get_coordinates(hit), key=lambda x: math.dist(x, p))); w = math.dist(p, q); j = min(range(r.n), key=lambda k: LineString(r.ends(k)).distance(Point(q))); sj = r.s_of(j, q)
                if not 1.8 < w < 5.2 or not clear(i, s, 9) or not clear(j, sj, 9) or any(math.dist(p, z) < 1.4 for z in done) or any(b.buffer(.1).intersects(Point(z).buffer(.3)) for b in r.F.block for z in (p+v*.2, q-v*.2)): continue
                done.append(p); stand(i, s, h-.84, None); stand(j, sj, h-.84, None); n = f'RibArch_{r.style}_{round(w*20)*5}'; c.pieces.setdefault(n, shells.rib_arch(r.style, round(w*20)/20, h)); c.put(n, np.append((p+q)/2, r.z)-c.origin, math.atan2(v[1], v[0])); break
        return
    if r.style == 'tsonac' or r.h > 5:
        for i in range(r.n):
            L = r.length(i); n = max(1, round(L/3.2))
            for t in np.linspace(.36, L-.36, n+1):
                for o in (0, .3, -.3, .6, -.6, .9, -.9):
                    if clear(i, t+o, r.h) and all(math.dist(r.spot(i, t+o), q) > 1.3 for q in done): done.append(r.spot(i, t+o)); stand(i, t+o, r.info.get('spring', r.h) if r.style != 'tsonac' else r.info.get('low', r.h*.62), None); break
        return
    for p, w in r.info.get('springs', []):
        if any(math.dist(p, q) < .5 for q in done) or r.info.get('round'): continue
        i = min(range(r.n), key=lambda k: LineString(r.ends(k)).distance(Point(p))); s = r.s_of(i, p)
        if LineString(r.ends(i)).distance(Point(p)) > .35: continue
        if any(h.s-h.w/2-.25 < s < h.s+h.w/2+.25 and h.h0+h.t > r.info['spring']-.2 for h in r.holes[i]): continue
        done.append(p)
        if r.building in PUBLIC and clear(i, s, 9): stand(i, s, round(r.info['spring'], 2), w); continue
        r.info.setdefault('corbels', []).append(np.asarray(p, float)); low = any(h.s-h.w/2-.25 < s < h.s+h.w/2+.25 and h.h0+h.t+.27 > r.info['spring']-.56 for h in r.holes[i]); n = f'Corbel{"Low" if low else ""}_{r.style}'; c.pieces.setdefault(n, corbel(r.style, low)); c.put(n, np.append(np.asarray(p), r.z+r.info['spring'])-c.origin, math.atan2(w[1], w[0])-math.pi/2)


DARK = dict(SaltriceQueen=1.8, MothArms=2.6, ResinShop=1.4, MothBond=2.2, HideStore=1.9, MothBarracks=1.5, TwoLanterns=1.9, Canal03=1.4, MerchantHall=2.6, Ulvarys=1.8, NineReturn1=1.7)          # houses of dark board or stone drink the light: their lanterns burn stronger


def lights(c, r, F, n):
    """Lanterns on free wall at head height, spaced apart, and daylight at the windows."""
    st = r.style; done = [np.array(l['at'][:2]) for l in c.lights if l['room'] == r.id]; cand = []
    for i in range(r.n):
        L = r.length(i)
        for s in np.arange(.5, L-.4, .4):
            if any(h.s-h.w/2-.3 < s < h.s+h.w/2+.3 for h in r.holes[i]): continue
            if any(math.dist(r.spot(i, s), q) < .5 for q in r.info.get('corbels', [])): continue
            if any(a-.1 < s < b+.1 and k in ('stair', 'well') for a, b, k in r.claims[i]): continue
            if any(q['wall'] == i and q['room'] == r.id and (q['extent'][2] > 1.5 or q['role'] == 'own wall') and math.dist(r.spot(i, s)-c.origin[:2], q['position'][:2]) < q['extent'][0]/2+.15 for q in c.reserves): continue
            cand.append((i, s, r.spot(i, s, .2)-c.origin[:2]))
    shut = not any(h.kind in ('window', 'shop') for w in r.holes for h in w); glow = min(3.2 if shut else 2.4, max(1., r.poly.area/n/11)*(1.8 if shut else 1.))*DARK.get(r.building, 1.)      # a lantern for a wide room burns brighter
    for k in range(n+(2 if r.building == 'Nine' else 0)):          # six shrines, and none left dark
        if not cand: break
        q = max(cand, key=lambda x: min([math.dist(x[2], d) for d in done] or [1.])); done.append(q[2]); i, s, p = q; name = f'Lamp_{"imperial" if st == "imperial" else "thorn"}'; c.pieces.setdefault(name, lamp(st)); z = r.z+min(1.95, r.h-.7)-c.origin[2]; c.put(name, [*(r.spot(i, s)-c.origin[:2]), z], r.yaw(i)); burn(c, r, 'lamp', lambda y, h: np.append(p, z-.08), r.yaw(i), name, watts=round(24*glow, 1)); c.reserves.append(dict(role='light', use=None, room=r.id, position=[*np.round(p, 3).tolist(), round(z-.08, 3), round(r.yaw(i), 4)], extent=[.2, .3, .4], fitting=name, note='', wall=i, area=None))
    W = sorted([(h.w*h.t, i, h) for i in range(r.n) for h in r.holes[i] if h.kind in ('window', 'shop')], key=lambda x: -x[0])
    much = sum(x.poly.area for x in c.rooms) > 420; day = []
    for a, i, h in W:
        if len(day) >= (1 if much else 2) or any(math.dist(r.spot(i, h.s), z) < 3.2 for z in day): continue
        day.append(r.spot(i, h.s)); p = np.append(r.spot(i, h.s, .95), r.z+h.h0+h.t*.6)-c.origin; c.lights.append(dict(at=p.round(3).tolist(), colour=(1., .93, .84), watts=round(20*min(a, 2.)*min(1.4, max(.4, r.poly.area/34)), 1), radius=.45, kind='day', room=r.id))
