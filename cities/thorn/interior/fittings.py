"""Fixed fittings of Thorn's rooms, and where they go.

A fitting stands with its back on y = 0, looks along +y into the room, and is centred on x = 0.
Placing finds free wall first: a stretch no door, window, stair or other fitting has taken, floor for the thing
and for the person using it, and a walking route that still joins every door, stair and fitting.
"""
import math
import numpy as np
import shapely as sh
from shapely.geometry import Polygon, Point, LineString, box
import shells
from shells import T, outline, cell, TILE, path, bar, GLOW
from lite.mesh import Mesh, Face
from lite.parts import band
from lite.rooms import zone, reveal, ring_of, pieces_of, biggest


# ---------------------------------------------------------------------------------------------- small stock
def B(m, mat, x0, x1, y0, y1, z0, z1, col=1., skip='', strip=None, turn=False):
    """A box by its extents. strip runs a trim round its sides."""
    if mat != 'trim' and not turn: m.box(mat, ((x0+x1)/2, (y0+y1)/2, z0), (x1-x0, y1-y0, z1-z0), 0., col, skip=skip); return
    k = TILE[mat]; P = lambda x, y, z: np.array([x, y, z], float)
    faces = dict(n=(P(x1, y1, z0), P(x0, y1, z0), P(x0, y1, z1), P(x1, y1, z1), x1-x0), s=(P(x0, y0, z0), P(x1, y0, z0), P(x1, y0, z1), P(x0, y0, z1), x1-x0), e=(P(x1, y0, z0), P(x1, y1, z0), P(x1, y1, z1), P(x1, y0, z1), y1-y0), w=(P(x0, y1, z0), P(x0, y0, z0), P(x0, y0, z1), P(x0, y1, z1), y1-y0))
    v = T(strip) if strip else (0., (z1-z0)/k); o = (x0*.31+z0*.17) % 1
    for f, (a, b, c, d, L) in faces.items():
        if f in skip: continue
        uv = [(o, v[0]), (o+L/k, v[0]), (o+L/k, v[1]), (o, v[1])]
        if turn: uv = [(q[1]+o, q[0]) for q in uv]
        m.quad(mat, a, b, c, d, uv, col)
    p = T('plain') if mat == 'trim' else (0., 1.); w = min((y1-y0)/k, p[1]-p[0])
    if 't' not in skip: m.quad(mat, P(x0, y0, z1), P(x1, y0, z1), P(x1, y1, z1), P(x0, y1, z1), [(o, p[0]), (o+(x1-x0)/k, p[0]), (o+(x1-x0)/k, p[0]+w), (o, p[0]+w)], col)
    if 'b' not in skip: m.quad(mat, P(x1, y0, z0), P(x0, y0, z0), P(x0, y1, z0), P(x1, y1, z0), [(o, p[0]), (o+(x1-x0)/k, p[0]), (o+(x1-x0)/k, p[0]+w), (o, p[0]+w)], .55*col)


def front(x0, x1, y, z0, z1): return Face([x1, y, z0], [x0, y, z0], [x1, y, z1], [x0, y, z1])


def door(kind, arch, w, t):
    """A leaf standing in its opening. Origin at the middle of the sill."""
    m = Mesh(); f = Face([w/2, 0, 0], [-w/2, 0, 0], [w/2, 0, t], [-w/2, 0, t]); o = outline(arch, w/2, 0, w, t, 4); m.poly('boards', f.at(o[:, 0], o[:, 1], .045), o/2, np.interp(o[:, 1], [0, .5], [.6, 1.])); m.poly('boards', f.at(o[:, 0], o[:, 1], -.045)[::-1], o[::-1]/2)
    rise = min(t*.72, w*1.35)
    for y in (.30, t*.44, t*.74):
        hw = w/2-.03
        if arch == 'pointed': hw = w/2*(1-max(0., (y+.08-(t-rise))/rise)**1.9)-.03
        if arch == 'round': u = max(0., y+.08-(t-w/2)); hw = math.sqrt(max(.01, (w/2)**2-u*u))-.03
        x0, x1 = w/2-hw, w/2+hw; v = T('carved' if kind in ('Dres', 'Great') and y > .5 else 'strap'); m.quad('trim', f.at(x0, y-.08, .062), f.at(x1, y-.08, .062), f.at(x1, y+.08, .062), f.at(x0, y+.08, .062), [(0, v[0]), ((x1-x0)/4*1.6, v[0]), ((x1-x0)/4*1.6, v[1]), (0, v[1])])
    if w > 1.6: m.beam('beam', [0, .06, .02], [0, .06, t-(.1 if arch == 'rect' else .3)], .09, .06, .8)
    m.lathe('bronze', [-w/2+.17 if w < 1.6 else .14, .06, t*.40], [(.0, 0), (.05, .01), (.055, .05), (.03, .09), (0, .09)], 8); m.boxes.append([0, 0, t/2, w, .09, t, 0.]); return m


# ---------------------------------------------------------------------------------------------- hearths
def hearth(style, H, grand=False):
    """Fireplace against a wall, its breast running up to H."""
    m = Mesh(); k = 1.25 if grand else 1.; w, d, z1 = 1.8*k, .72, 1.22*k; ow, oh = .98*k, .98*k
    a, skin, slab, strip = dict(dres=('pointed', 'lime', 'dressed', 'fret'), civic=('pointed', 'dressed', 'dressed', 'wine'), velothi=('round', 'block', 'block', 'bluetile'), tile=('rect', 'lime', 'quarry', 'teal'), timber=('rect', 'rubble', 'rubble', None), imperial=('rect', 'dressed', 'dressed', None), reed=('round', 'clay', 'clay', None), tsonac=('trapeze', 'basalt', 'basalt', 'glyph'))[style]
    tone = np.array((.66, .68, .72)) if style == 'imperial' else 1.; f = front(-w/2, w/2, d, 0, z1); o = outline(a, w/2, .10, ow, oh, 4) if a != 'trapeze' else np.array([(w/2-ow/2, .1), (w/2+ow/2, .1), (w/2+ow/2-.14, .1+oh), (w/2-ow/2+.14, .1+oh)])
    soot = lambda s, h: np.interp(np.hypot(s-w/2, (h-.6)*.8), [ow*.45, ow*.8], [.45, 1.])[:, None]*np.ones(3)*tone
    zone(m, f, 0, z1, skin, [o], 0., None, soot, corner=0); B(m, skin, -w/2, w/2, 0, d, 0, z1, .85*tone, 'nstb')
    reveal(m, f, o, .52, 'clay', 0., .06, 'fill', 'clay', None, .35, .12, True, .10)
    fw = .17*k; v = T('voussoir'); band(m, f, o, fw, .05, 'trim', v, True, np.mean(tone) if np.ndim(tone) else 1.)
    B(m, slab, -w/2-.12, w/2+.12, d-.02, d+.42, 0, .10, .95*tone, 'sb')
    if strip: B(m, 'trim', -w/2-.07, w/2+.07, 0, d+.09, z1, z1+.27, 1., 'sb', strip); m.quad('trim', [w/2+.07, d+.09, z1], [w/2+.07, 0, z1], [-w/2-.07, 0, z1], [-w/2-.07, d+.09, z1], [(0, T('plain')[0]), (.2, T('plain')[0]), (.2, T('plain')[1]), (0, T('plain')[1])], .5)
    elif style == 'imperial': B(m, slab, -w/2-.1, w/2+.1, 0, d+.1, z1, z1+.3, tone, 's')
    else: B(m, 'beam', -w/2-.1, w/2+.1, 0, d+.08, z1, z1+.24, .9, 's')
    z2 = z1+.27; tw, td = (.40, .34) if style in ('dres', 'velothi', 'reed', 'civic') else (.62, .5); q = lambda x, y, z: np.array([x, y, z], float); s = skin                          # the breast, drawn in towards the ceiling
    A = [q(w/2*.94, d*.92, z2), q(-w/2*.94, d*.92, z2), q(-w/2*.94, 0, z2), q(w/2*.94, 0, z2)]; zm = min(H, z2+1.7); C = [q(w/2*tw*1.25, td*.8, zm), q(-w/2*tw*1.25, td*.8, zm), q(-w/2*tw*1.25, 0, zm), q(w/2*tw*1.25, 0, zm)]
    for i, j in ((0, 1), (1, 2), (3, 0)): m.quad(s, A[i], A[j], C[j], C[i], None, np.array([.9, .9, .75, .75])[:, None]*np.ones(3)*tone)
    if H > zm+.02:
        E = [p+[0, 0, H-zm] for p in C]
        for i, j in ((0, 1), (1, 2), (3, 0)): m.quad(s, C[i], C[j], E[j], E[i], None, np.array([.75, .75, .6, .6])[:, None]*np.ones(3)*tone)
    for x, y, r in ((-.16, .36, .3), (.12, .42, -.4), (0, .30, .05)): c, n = math.cos(r)*.3, math.sin(r)*.3; m.beam('beam', [x-c, y-n, .20+abs(r)*.1], [x+c, y+n, .20+abs(r)*.12], .09, .09, .35, ends=True)
    m.poly('clay', [[-.45*k, .2, .13], [.45*k, .2, .13], [.45*k, d+.02, .11], [-.45*k, d+.02, .11]], None, .16)
    m.boxes += [[0, d/2, H/2, w, d, H, 0.], [0, d+.2, .05, w+.2, .42, .1, 0.]]; return m


def firepit(style):
    """Clay hearth in the middle of the floor, open all round."""
    m = Mesh(); w, d, h, t = .82, .62, .24, .17; A = np.array([(-w, -d), (w, -d), (w, d), (-w, d)]); I = A*[(w-t)/w, (d-t)/d]
    for i in range(4):
        j = (i+1) % 4; a, b, c, e = A[i], A[j], I[i], I[j]; m.quad('clay', [*a*1.05, 0], [*b*1.05, 0], [*b, h], [*a, h], None, [.6, .6, 1, 1]); m.quad('clay', [*a, h], [*b, h], [*e, h], [*c, h], None, .95); m.quad('clay', [*e, .05], [*c, .05], [*c, h], [*e, h], None, [.2, .2, .5, .5])
    m.poly('clay', [[*p, .07] for p in I], None, .15)
    for r in (.2, 1.3, 2.5, 3.9): c, s = math.cos(r), math.sin(r); m.beam('beam', [c*.42, s*.3, .10], [c*.03, s*.03, .30], .08, .08, .4, ends=True)
    m.boxes.append([0, 0, h/2, 2*w, 2*d, h, 0.]); return m


def oven(style):
    """Domed clay oven on a masonry shelf."""
    m = Mesh(); base = 'dressed' if style in ('dres', 'civic', 'velothi', 'imperial') else 'clay'; B(m, base, -.75, .75, 0, 1.0, 0, .62, .9, 'sb'); B(m, 'trim', -.8, .8, 0, 1.05, .62, .74, 1., 's', 'nosing')
    a = np.linspace(0, math.pi/2, 6); m.lathe('clay', [0, .48, .74], [(.62*math.cos(x)**.8 if x < 1.5 else 0., .78*math.sin(x)) for x in a], 14, [.7, .9, 1, 1, 1, .9])
    m.lathe('clay', [0, .40, 1.45], [(.13, 0), (.11, 1.15)], 8, .7)
    P = outline('round', .30, 0, .46, .40, 3); f = front(-.30, .30, 1.085, .745, 1.4); m.poly('clay', f.at(P[:, 0], P[:, 1], .012), None, .08); band(m, f, P, .09, .06, 'clay', (0., .03), True, .9); m.boxes.append([0, .52, .75, 1.6, 1.05, 1.5, 0.]); return m


def forge(style):
    m = Mesh(); s = np.array((.66, .68, .72)) if style == 'imperial' else 1.; B(m, 'dressed', -1.05, 1.05, 0, 1.15, 0, .78, .9*s, 'sbt'); B(m, 'trim', -1.1, 1.1, 0, 1.2, .78, .92, s, 'sb', 'nosing')
    B(m, 'clay', -.55, .55, .3, .95, .90, 1.02, .5, 'b'); m.poly('clay', [[-.45, .38, 1.025], [.45, .38, 1.025], [.45, .87, 1.025], [-.45, .87, 1.025]], None, .12)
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
    m = Mesh(); d = 1.0; h = .44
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
    m.boxes += [[0, d/2, h/2, w, d, h, 0.]]+([[0, d/2, h+1.05-.05, w, d, .12, 0.]] if tiers > 1 else []); return m


def bins(style, w):
    """Slatted grain bin, open topped, divided."""
    m = Mesh(); d, h = 1.1, .92; n = max(1, round(w/1.1))
    for x in np.linspace(-w/2, w/2, n+1): B(m, 'boards', x-.025, x+.025, .03, d, 0, h, .85, 'b')
    for z in (.02, .32, .62): B(m, 'deck', -w/2, w/2, d-.03, d+.02, z, z+.26, .9, 's'); B(m, 'deck', -w/2, w/2, .0, .04, z, z+.26, .7, '')
    for x in np.linspace(-w/2, w/2, n+1): m.beam('beam', [x, d+.04, 0], [x, d+.04, h+.05], .1, .08, .9, ends=True); B(m, 'trim', x-.06, x+.06, d+.07, d+.09, .5, .6, 1., 's', 'strap')
    m.poly('deck', [[-w/2, .03, .10], [w/2, .03, .10], [w/2, d, .10], [-w/2, d, .10]], None, .3); m.boxes += [[0, d, h/2, w, .1, h, 0.], [0, .02, h/2, w, .05, h, 0.], [0, d/2, .05, w, d, .1, 0.], [-w/2, d/2, h/2, .06, d, h, 0.], [w/2, d/2, h/2, .06, d, h, 0.]]; return m


def worktop(style, w):
    m = Mesh(); d, h = .66, .86; B(m, 'deck', -w/2, w/2, 0, d, h-.07, h, 1., 's'); B(m, 'beam', -w/2, w/2, d-.05, d+.01, h-.17, h-.02, .9, 's')
    for x in (-w/2+.1, w/2-.1): m.beam('beam', [x, d-.08, 0], [x, d-.08, h-.07], .1, .1, .9); m.beam('beam', [x, .02, .28], [x, d-.1, h-.12], .08, .08, .8)
    B(m, 'deck', -w/2+.05, w/2-.05, .02, d-.14, .20, .24, .7, 's'); B(m, 'boards', -w/2, w/2, 0, .03, h, h+.34, .9, 'sb'); m.boxes.append([0, d/2, h/2, w, d, h, 0.]); return m


def readingrest(style, w):
    m = Mesh(); s = tone(style); B(m, body(style) if style in STONE else 'boards', -w/2, w/2, 0, .5, 0, .72, .88*s, 'sbt'); q = [[-w/2-.03, .56, .74], [-w/2-.03, 0, 1.1], [w/2+.03, 0, 1.1], [w/2+.03, .56, .74]]; m.quad('deck', *q[::-1] if False else (q[3], q[2], q[1], q[0]), None, 1.); B(m, 'beam', -w/2-.03, w/2+.03, .52, .58, .70, .80, .95, '')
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


def niche(style, w=.95, h=2.2):
    """A household shrine: a framed recess with a shelf for the ancestors' things."""
    m = Mesh(); d = .30; a = 'pointed' if style in ('dres', 'civic', 'velothi') else 'round' if style == 'imperial' else 'rect'; mat = body(style); s = tone(style); f = front(-w/2, w/2, d, 0, h); o = outline(a, w/2, .92, w-.38, h-1.1, 4)
    zone(m, f, 0, h, mat, [o], 0., None, lambda s_, y: np.interp(y, [0, .5], [.7, 1.])[:, None]*np.ones(3)*s, corner=0); B(m, mat, -w/2, w/2, 0, d, 0, h, .85*s, 'nsb'); reveal(m, f, o, d-.04, 'trim' if False else mat, 0., 0., 'fill', dict(velothi='dome', dres='ochre').get(style, mat), None, .8, .55, True, .7)
    band(m, f, o, .10, .035, 'trim', T(dict(dres='gilt', velothi='bluetile', civic='gilt', tile='teal').get(style, 'voussoir')), False); B(m, 'trim', -w/2-.05, w/2+.05, 0, d+.12, .80, .90, 1., 's', 'nosing'); B(m, 'trim', -w/2-.015, w/2+.015, 0, d+.02, .42, .66, 1., 'sbt', dict(dres='fret', velothi='mould', civic='wine', tile='teal').get(style, 'carved')); m.boxes.append([0, .15, h/2, w, .3, h, 0.]); return m


def altar(style='velothi', big=True):
    """The devotion wall of a shrine: steps, altar block, and a tall recess framed in blue glaze and gilt."""
    m = Mesh(); w, h = 2.3, 3.5; d = .42; f = front(-w/2, w/2, d, .45, h); o = outline('pointed', w/2, .75, 1.15, 2.0, 5); O = outline('pointed', w/2, .02, w-.05, h-.47, 5)
    g = sh.Polygon(O)-sh.Polygon(o)
    for p in pieces_of(g): 
        r = [np.array(p.exterior.coords)[:-1]]+[np.array(q.coords)[:-1] for q in p.interiors]; r = [ring_of(sh.Polygon(r[0]))]+[ring_of(sh.Polygon(x))[::-1] for x in r[1:]]; al = np.concatenate(r); v = T('bluetile'); uv = np.stack([al[:, 0]/4*1.0, v[0]+.012+(al[:, 1]/.32 % 1)*0+.0*al[:, 1]], -1)
        # blue glazed field laid as three strips following the arch
    for a, s0, s1 in ((o, 0., .30),):
        band(m, f, a, .12, .10, 'trim', T('gilt'), True); 
    A = outline('pointed', w/2, .75, 1.15+.24, 2.0+.14, 5); band(m, f, A, .34, .05, 'trim', T('bluetile'), True); C = outline('pointed', w/2, .75, 1.15+.92, 2.0+.54, 5); band(m, f, C, .10, .10, 'trim', T('gilt'), True)
    reveal(m, f, o, .38, 'block', .1, .08, 'fill', 'dome', lambda uv: uv*[1, .9]+[0, .03], .9, .7, True, .9); B(m, 'block', -w/2, w/2, 0, .10, 0, h-.3, .8, 'sb'); B(m, 'block', -w/2-.02, w/2+.02, 0, d+.02, 0, 1.2, .9, 'sb')
    for k, (r, z) in enumerate(((1.95, .15), (1.6, .30), (1.25, .45))):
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


def pier(style, h):
    """A free pier. Stone: square with stepped foot and cap. Timber: post on a carved stone foot, with braces."""
    m = Mesh()
    if style in STONE:
        s = tone(style); mat = 'dressed' if style != 'tsonac' else 'basalt'; mat = 'block' if style == 'velothi' else mat; band_ = dict(dres='fret', civic='wine', velothi='bluetile', tsonac='teal').get(style, 'plain')
        B(m, mat, -.36, .36, -.36, .36, 0, .34, .8*s, 'b'); B(m, mat, -.27, .27, -.27, .27, .34, h-.62, .95*s, 'bt'); B(m, 'trim', -.29, .29, -.29, .29, h-.98, h-.66, 1., '', band_)
        for k, e in enumerate((.32, .40, .48)): B(m, mat, -e, e, -e, e, h-.62+k*.207, h-.413+k*.207, .95*s, 't')
    else:
        B(m, 'basalt' if style == 'tile' else 'rubble', -.27, .27, -.27, .27, 0, .55, .95, 'b'); B(m, 'beam', -.155, .155, -.155, .155, .55, h, .95, 'b', turn=True); B(m, 'trim', -.175, .175, -.175, .175, h-1.05, h-.83, 1., '', 'teal' if style == 'tile' else 'carved'); 
        for a in range(4): c, s = math.cos(a*math.pi/2), math.sin(a*math.pi/2); t = np.linspace(0, 1, 5); path(m, 'beam', np.column_stack((c*(.15+.75*t**1.7), s*(.15+.75*t**1.7), h-.85+.83*t**.75)), .12, .10, col=.85, normal=(c*.5, s*.5, -.8))
    m.boxes.append([0, 0, h/2, .54, .54, h, 0.]); return m


def corbel(style):
    """Stepped stone under a rib's springing. Its top is at z = 0."""
    m = Mesh(); s = tone(style); mat = 'dressed' if style != 'velothi' else 'block'
    for k, (e, d) in enumerate(((.10, .10), (.15, .17), (.20, .25))): z = -.36+k*.12; B(m, mat, -e, e, -.05, d, z, z+.12, (.7+.12*k)*s, 's'+('t' if k < 2 else ''))
    return m


def lamp(style):
    """Bronze lantern on a wall arm."""
    m = Mesh(); m.beam('bronze', [0, 0, .12], [0, .22, .16], .03, .03, .8); m.beam('bronze', [0, .20, .16], [0, .20, .05], .02, .02, .8); B(m, 'bronze', -.05, .05, 0, .02, -.02, .2, .9, 's'); c = GLOW['amber'] if style != 'imperial' else GLOW['grille']
    for i in range(6): a, b = i*math.pi/3, (i+1)*math.pi/3; P = lambda t, z, r=.075: [r*math.cos(t), .2+r*math.sin(t), z]; m.quad('glow', P(a, -.16), P(b, -.16), P(b, .02), P(a, .02), cell(c, [(.1, .2), (.45, .2), (.45, .8), (.1, .8)]))
    m.lathe('bronze', [0, .2, 0], [(.02, -.21), (.085, -.18), (.085, -.155)], 6, .9); m.lathe('bronze', [0, .2, 0], [(.09, .015), (.085, .035), (.02, .09), (0, .1)], 6, .9); return m


def hanger(style, drop=.9):
    """Lantern on a chain. Its top is the ceiling."""
    m = Mesh(); m.beam('bronze', [0, 0, 0], [0, 0, -drop+.3], .018, .018, .7, up=(1, 0, 0)); c = GLOW['amber'] if style != 'imperial' else GLOW['grille']; z = -drop
    for i in range(8): a, b = i*math.pi/4, (i+1)*math.pi/4; P = lambda t, y, r=.12: [r*math.cos(t), r*math.sin(t), z+y]; m.quad('glow', P(a, -.05), P(b, -.05), P(b, .22), P(a, .22), cell(c, [(.1, .1), (.5, .1), (.5, .9), (.1, .9)]))
    m.lathe('bronze', [0, 0, z], [(0, -.12), (.06, -.10), (.135, -.06), (.135, -.045)], 8, .9); m.lathe('bronze', [0, 0, z], [(.14, .215), (.13, .24), (.03, .32), (0, .33)], 8, .9); return m


def balance(style='tsonac'):
    """The plinth of the public balance: three round steps and a drum with an incised plumb line."""
    m = Mesh(); m.lathe('basalt', [0, 0, 0], [(1.35, 0), (1.35, .16), (1.05, .16), (1.05, .32), (.75, .32), (.75, .48), (0, .48)], 16, 1., smooth=False); m.lathe('basalt', [0, 0, .48], [(.42, 0), (.36, .9)], 12); v = T('glyph'); m.lathe('basalt', [0, 0, 1.38], [(.36, 0), (.5, .08), (.5, .2), (0, .2)], 12, smooth=False); m.boxes += [[0, 0, .24, 1.9, 1.9, .48, 0.], [0, 0, 1., .8, .8, 1.1, 0.]]; return m


# piece -> (maker, width, depth, clear floor in front, tall enough to need a wall without a window)
KIT = dict(hearth=(hearth, 1.95, .8, 1.1, True), oven=(oven, 1.65, 1.05, .9, True), forge=(forge, 2.25, 1.25, 1.2, True), counter=(counter, None, .66, .7, False), press=(press, None, .42, .7, True), bench=(bench, None, .46, .5, False),
           bunk=(bunk, 2.3, 1.02, .6, False), tiers=(bunk, 2.1, 1.02, .6, True), bins=(bins, None, 1.2, .8, False), worktop=(worktop, None, .7, .8, False), rest=(readingrest, None, .58, .75, False), basin=(basin, 1.0, .6, .6, False), rails=(rails, None, .32, .7, True), niche=(niche, .98, .42, .8, True), altar=(altar, 3.9, 1.75, 1.5, True))


def piece(c, r, kind, w=None):
    """Name and mesh of a fitting in this room's manner; made once, used by every room that asks."""
    st = r.style if r.style in shells.STYLE else 'dres'; H = round((r.h+(.0 if not (r.roof and r.roof != 'flat') else 1.6))*10)/10
    if kind == 'hearth': name = f'Hearth_{st}_{round(H*10)}'; make = lambda: hearth(st, H)
    elif kind == 'tiers': name = f'Bunk2_{st}'; make = lambda: bunk(st if st not in ('dres', 'civic', 'velothi') else 'timber', 2.06, 2)
    elif KIT[kind][1] is None: name = f'{kind.title()}_{st}_{round(w*100)}'; make = lambda: KIT[kind][0](st, w)
    elif kind == 'altar': name = 'Altar_velothi'; make = altar
    else: name = f'{kind.title()}_{st}'; make = lambda: KIT[kind][0](st)
    if name not in c.pieces: c.pieces[name] = make()
    return name


# ---------------------------------------------------------------------------------------------- placing
class Floor:
    """What is taken on one room's floor, and whether a person can still get everywhere."""
    def __init__(self, r):
        self.r = r; self.block = []; self.keys = []; self.keep = list(r.solid); free = r.floor
        for i in range(r.n):
            for h in r.holes[i]:
                if h.kind in ('door', 'link'): self.keys.append(r.spot(i, h.s, .75 if h.kind == 'door' or not h.data.get('rise', 0) > .2 else .75+.28*math.ceil(h.data['rise']/.2)))
        for s in r.stairs: self.keys.append(np.asarray(s.foot)); self.block.append(s.area.difference(sh.union_all([Polygon(t[0]).buffer(.01) for t in s.treads[:s.open]])) if s.open else s.area)
        for s in r.info.get('below', []): self.keys.append(np.asarray(s.head))
        for v in r.info.get('void', []): self.block.append(v.buffer(.12))
        for p in r.info.get('piers', []): self.block.append(Point(p).buffer(.36, quad_segs=1))
    def walk(self, extra=()):
        g = self.r.floor.buffer(-.30)-sh.union_all([b.buffer(.27, quad_segs=2) for b in [*self.block, *extra]]); return g
    def joined(self, extra=(), keys=()):
        g = self.walk(extra); P = [p for p in sh.get_parts(g) if p.area > .02]; K = [*self.keys, *keys]
        if not K: return True
        near = [min(range(len(P)), key=lambda i: P[i].distance(Point(k))) if P else -1 for k in K]
        return bool(P) and len(set(near)) == 1 and all(P[near[0]].distance(Point(k)) < .45 for k in K)


def tries(r, w, tall, off):
    """Stretches of wall, widest view first, that take a width. Yields (wall, centre)."""
    for i in range(r.n):
        L = r.length(i); bad = [(a, b) for a, b, k in r.claims[i] if tall or k not in ('window',)]; x = .06; cut = sorted(bad); free = []
        for a, b in cut+[(L-.06, L)]:
            if a-x >= w: free.append((x, a))
            x = max(x, b)
        for a, b in free:
            for s in dict.fromkeys([round(v, 2) for v in ((a+b)/2, a+w/2, b-w/2)]): yield i, s, b-a


def put(c, r, F, kind, w, want, role, off=0., note='', d=None, front_=None, tall=None, tag=None, lift=0.):
    """Place a fitting (kind) or keep an empty stretch of wall and floor (kind None). True when it stands."""
    K = KIT.get(kind); W = w or (K[1] if K else 1.5); D = d or (K[2] if K else .8); G = front_ if front_ is not None else (K[3] if K else .6); T_ = tall if tall is not None else (K[4] if K else False); best = None; door = [k for i in range(r.n) for h in r.holes[i] if h.kind == 'door' for k in [r.spot(i, h.s)]]; cen = np.array(r.poly.centroid.coords[0]); size = math.sqrt(r.poly.area)
    space = r.floor.buffer(.05); taken = sh.union_all([*F.block, *F.keep]) if F.block or F.keep else Polygon()
    for i, s, room_ in tries(r, W+.04, T_, off):
        a, b = r.spot(i, s-W/2, off), r.spot(i, s+W/2, off); m = r.inward(i); foot = Polygon([a, b, b+m*D, a+m*D]); use = Polygon([r.spot(i, s-W*.4, off+D), r.spot(i, s+W*.4, off+D), r.spot(i, s+W*.4, off+D+G), r.spot(i, s-W*.4, off+D+G)])
        if off: use = use | Polygon([r.spot(i, s-W*.4, .05), r.spot(i, s+W*.4, .05), a+(b-a)*.9, a+(b-a)*.1])
        if (foot-space).area > .02*foot.area+.01 or foot.intersection(taken).area > .015 or (use-r.floor).area > .15*use.area or use.intersection(sh.union_all(F.block) if F.block else Polygon()).area > .12*use.area: continue
        mid = (a+b)/2; far = min((np.hypot(*(mid-q)) for q in door), default=size*.6)/size; sc = 0.
        wk = r.kind[i]; sc += {'back': far*1.3, 'door': -far*1.5, 'any': 0, 'street': 1.*(wk == 'street'), 'party': 1.*(wk in ('party', 'curtain', 'solid', 'open')), 'far': far*2.}.get(want, 0); sc += .5*(wk != 'street') if T_ else 0; sc -= .25*(abs(room_-W) > .3 and abs(s-W/2) > .4 and abs(r.length(i)-s-W/2) > .4 and want != 'mid'); sc += .3*(want == 'mid')*(1-abs(s-r.length(i)/2)/r.length(i)); 
        if door and want == 'face': v = door[0]-mid; v = v/np.hypot(*v); sc += 1.6*float(v @ m)
        lit = min((abs(h.s-s) for h in r.holes[i] if h.kind in ('window', 'shop')), default=9); sc += .3*(want == 'light')*(lit < 1.6)+(.8*(want == 'light')*(lit < .6 and not T_))
        if best is None or sc > best[0]:
            key = r.spot(i, s, off+D+min(G, .55))
            if F.joined([foot], [key]): best = (sc, i, s, foot, key)
    if not best: return False
    _, i, s, foot, key = best; at = np.append(r.spot(i, s, off), r.z+lift)-c.origin; yaw = r.yaw(i); F.block.append(foot); F.keys.append(key); r.claim(i, s-W/2-.04, s+W/2+.04, 'fitting' if not off else 'behind')
    if kind: c.put(piece(c, r, kind, w), at, yaw)
    rec = dict(role=role, room=r.id, position=[*at.round(3).tolist(), round(yaw, 4)], extent=[round(W, 2), round(D, 2), 2.0 if T_ else 1.0], clear=round(G, 2), fitting=piece(c, r, kind, w) if kind else None, note=note, wall=i); c.reserves.append(rec)
    if kind in ('hearth', 'forge', 'oven'): p = np.append(r.spot(i, s, off+(.55 if kind != 'oven' else 1.2)), r.z+(.5 if kind == 'hearth' else 1.2))-c.origin; c.lights.append(dict(at=p.round(3).tolist(), colour=(1., .42, .14), watts=34 if kind != 'oven' else 12, radius=.16, kind='fire', room=r.id))
    return True


def middle(c, r, F, w, d, role, kind=None, note='', gap=.75):
    """Clear floor away from the walls: a table's place, a clay hearth, a bale stack."""
    g = r.floor.buffer(-(gap+min(w, d)/2))-sh.union_all([b.buffer(gap*.8+min(w, d)/2) for b in F.block]+F.keep) if F.block or F.keep else r.floor.buffer(-(gap+min(w, d)/2)); ax = shells.long_way(r.poly); best = None
    if g.is_empty: return False
    x0, y0, x1, y1 = g.bounds; P = [(x, y) for x in np.linspace(x0, x1, 9) for y in np.linspace(y0, y1, 9)]; cen = np.array(r.poly.centroid.coords[0])
    for p in P:
        if not g.buffer(.01).contains(Point(p)): continue
        for a in (ax, np.array([-ax[1], ax[0]])):
            q = np.array([-a[1], a[0]]); foot = Polygon([np.array(p)+a*i*w/2+q*j*d/2 for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
            if (foot.buffer(gap*.6)-r.floor).area > .05 or any(foot.buffer(gap*.55).intersects(b) for b in F.block): continue
            sc = -np.hypot(*(np.array(p)-cen))
            if (best is None or sc > best[0]) and F.joined([foot]): best = (sc, p, a, foot)
    if not best: return False
    _, p, a, foot = best; at = np.append(p, r.z)-c.origin; yaw = math.atan2(a[1], a[0]); F.block.append(foot); name = None
    if kind == 'firepit':
        name = f'Firepit_{r.style}'; c.pieces.setdefault(name, firepit(r.style)); c.put(name, at, yaw); c.lights.append(dict(at=(at+[0, 0, .55]).round(3).tolist(), colour=(1., .42, .14), watts=40, radius=.2, kind='fire', room=r.id))
    elif kind == 'balance': name = 'Balance'; c.pieces.setdefault(name, balance()); c.put(name, at, yaw)
    c.reserves.append(dict(role=role, room=r.id, position=[*at.round(3).tolist(), round(yaw, 4)], extent=[w, d, 1.2], clear=gap, fitting=name, note=note, wall=None)); return True


def piers(c, r):
    """The free piers that carry a gallery or a dome."""
    P = r.info.get('piers', [])
    if not P: return
    H = round(r.info['dome']['spring']+.02 if r.info.get('dome') else r.h, 2); n = f'Pier_{r.style}_{round(H*100)}'; c.pieces.setdefault(n, pier(r.style, H)); ax = shells.long_way(r.poly); yaw = math.atan2(ax[1], ax[0])
    for p in P:
        if r.info.get('dome'): v = np.asarray(p)-r.info['dome']['at']; yaw = math.atan2(v[1], v[0])
        c.put(n, np.append(p, r.z)-c.origin, yaw)


def springs(c, r):
    """Corbels under the ribs that come down on this room's walls."""
    done = []
    for p, w in r.info.get('springs', []):
        if any(math.dist(p, q) < .5 for q in done) or r.info.get('round'): continue
        i = min(range(r.n), key=lambda k: LineString(r.ends(k)).distance(Point(p))); s = r.s_of(i, p)
        if LineString(r.ends(i)).distance(Point(p)) > .35: continue
        if any(h.s-h.w/2-.25 < s < h.s+h.w/2+.25 and h.h0+h.t > r.info['spring']-.4 for h in r.holes[i]): continue
        n = f'Corbel_{r.style}'; c.pieces.setdefault(n, corbel(r.style)); done.append(p); c.put(n, np.append(np.asarray(p)+np.asarray(w)*.0, r.z+r.info['spring'])-c.origin, math.atan2(w[1], w[0])-math.pi/2)


def lights(c, r, F, n):
    """Lanterns on free wall at head height, spaced apart, and daylight at the windows."""
    st = r.style; done = [np.array(l['at'][:2]) for l in c.lights if l['room'] == r.id]; cand = []
    for i in range(r.n):
        L = r.length(i)
        for s in np.arange(.5, L-.4, .4):
            if any(h.s-h.w/2-.3 < s < h.s+h.w/2+.3 for h in r.holes[i]): continue
            if any(a-.1 < s < b+.1 and k in ('stair', 'well') for a, b, k in r.claims[i]): continue
            if any(q['wall'] == i and q['room'] == r.id and q['extent'][2] > 1.5 and math.dist(r.spot(i, s)-c.origin[:2], q['position'][:2]) < q['extent'][0]/2+.15 for q in c.reserves): continue
            cand.append((i, s, r.spot(i, s, .2)-c.origin[:2]))
    for k in range(n):
        if not cand: break
        q = max(cand, key=lambda x: min([math.dist(x[2], d) for d in done] or [1.])); done.append(q[2]); i, s, p = q; name = f'Lamp_{"imperial" if st == "imperial" else "thorn"}'; c.pieces.setdefault(name, lamp(st)); z = r.z+min(1.95, r.h-.7)-c.origin[2]; c.put(name, [*(r.spot(i, s)-c.origin[:2]), z], r.yaw(i)); c.lights.append(dict(at=[*np.round(p, 3).tolist(), round(z-.08, 3)], colour=(1., .60, .28), watts=15, radius=.07, kind='lamp', room=r.id))
    W = sorted([(h.w*h.t, i, h) for i in range(r.n) for h in r.holes[i] if h.kind in ('window', 'shop')], key=lambda x: -x[0])
    for a, i, h in W[:2]: p = np.append(r.spot(i, h.s, .45), r.z+h.h0+h.t*.6)-c.origin; c.lights.append(dict(at=p.round(3).tolist(), colour=(1., .86, .66), watts=26*min(a, 2.), radius=.3, kind='day', room=r.id))
