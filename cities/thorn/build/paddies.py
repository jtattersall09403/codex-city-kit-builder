"""The rice land: flooded fields fitted to the real ground, each level, with earth banks between them.

Banks and beds are in the LAND grid itself, so they cost nothing; water and rice are one mesh a block.
"""
import json, math
from functools import lru_cache
import numpy as np
import shapely as sh
from shapely.geometry import LineString, MultiPoint, Polygon
from scipy.ndimage import gaussian_filter
import skins, harbour
from skins import LEAF, cell
from lite.mesh import Mesh
from ground import district, SITE

BLOCK = 58.514          # one game cell: a bed of rice is seen across a field, never by itself


def curtain():
    from ground import field
    return field()[3]


@lru_cache(1)
def roads():
    d = district()['composition']['fort']['tollRoad']; s = json.loads((SITE/'fields/network.json').read_text())['paths'][0]['xy']
    return sh.union_all([LineString(d[1:]).buffer(4.4), LineString([(-74.4, -156.5), (-75, -160), *s[2:]]).buffer(3.9)])


def cells(X, Y, z):
    """[(water polygon, level, crop)] and the land with beds and banks worked in."""
    r = np.random.default_rng(5); g = gaussian_filter(z, 2.); gy, gx = np.gradient(g, X[0, 1]-X[0, 0]); slope = np.hypot(gx, gy)
    dry = sh.union_all([curtain().buffer(7.), roads(), sh.Point(-181, -92).buffer(19), sh.box(-272, -62, -218, -8).buffer(4), Polygon(harbour.QUAY).buffer(8)]); zone = sh.union_all([curtain().buffer(120) & sh.box(-330, -300, 20, -30), sh.box(-215, 25, -40, 110)]) - dry
    a = .32; R = np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]]); p = np.array([(i*22.+(j % 2)*9, j*15.) for i in range(-20, 20) for j in range(-26, 26)])+r.uniform(-4.2, 4.2, (2080, 2)); p = p @ R.T+[-130, -130]
    out = []; z = z.copy(); bank = np.full(z.shape, -99.); bed = np.full(z.shape, np.nan)
    for c in sh.get_parts(sh.voronoi_polygons(MultiPoint(p))):
        for q in sh.get_parts(c & zone):
            q = q.buffer(-3.1).buffer(1.4)          # 3.4 m from field to field: the land's grid, 1.83 m a step and 2.59 across, always has a post for the bank between them
            q = max(sh.get_parts(q), key=lambda k: k.area) if not q.is_empty else q
            if q.is_empty or q.area < 45: continue
            x0, y0, x1, y1 = q.bounds; i0, i1 = np.searchsorted(X[0], [x0-6, x1+6]); s = Y[:, 0]; j = np.flatnonzero((s > y0-6) & (s < y1+6)); w = np.ix_(j, np.arange(i0, min(i1, z.shape[1]))); d = sh.distance(q, sh.points(X[w], Y[w])); at = d <= 0
            if at.sum() < 12 or np.percentile(g[w][at], 8) < .28 or g[w][at].max() > 6.5 or slope[w][at].mean() > .16: continue
            lv = round(float(np.percentile(g[w][at], 42))*4)/4+.02
            if np.ptp(g[w][at]) > 3.4: continue
            bed[w] = np.where(d < .35, lv-.32, bed[w]); bank[w] = np.where((d >= .35) & (d < 3.05), np.maximum(bank[w], lv+.34), bank[w]); out.append((q.buffer(1.1).simplify(.25), lv, ['young', 'full', 'full', 'ripe', 'bare'][int(r.integers(5))]))
    z = np.where(bank > -50, bank, z); z = np.where(np.isfinite(bed), bed, z); return out, z


def build(rows):
    """{name: Mesh} of water and rice by half-cell blocks, and trees for the banks."""
    import mapbox_earcut as e
    M = {}; r = np.random.default_rng(9); trees = []; G = LEAF['grass']; half = ((.205, .04), (.275, .41), (.725, .52), (.765, .92)); blades = lambda k: cell(G, np.array([(half[k][0], 0), (half[k][0], 1), (half[k][1], 1), (half[k][1], 0)]))          # the sprig lies on its side: its stem runs under the water, and one side's leaves stand up as blades
    tuft = lambda k: np.array([(.262+.108*(k % 2), .995), (.37+.112*(k % 2), .995), (.37+.112*(k % 2), .56), (.262+.108*(k % 2), .56)])          # half the hanging grass, root in the water and tips up
    for q, z, crop in rows:
        c = q.centroid; k = (int(c.x//BLOCK), int(c.y//BLOCK)); m = M.setdefault(k, Mesh()); q = sh.orient_polygons(q); P = np.array(q.exterior.coords)[:-1]; t = e.triangulate_float64(P, np.array([len(P)], 'uint32')).reshape(-1, 3).astype(int); Q = np.column_stack((P, np.full(len(P), z)))[t]
        n = np.cross(Q[:, 1]-Q[:, 0], Q[:, 2]-Q[:, 0])[:, 2] < 0; Q[n] = Q[n][:, ::-1]; m.tris('mud', Q, Q[..., :2]/5., np.ones((*Q.shape[:2], 3)))
        if True:          # a field between crops is not a sheet of empty water: last year's stubble stands in it
            col, h, gap = dict(bare=(np.array([1.45, 1.15, .75]), .30, 1.9), young=(np.array([.95, 1.25, .75]), .45, 2.05), full=(np.array([.9, 1.1, .7]), .8, 1.5), ripe=(np.array([1.35, 1.2, .7]), .9, 1.5))[crop]; b = np.array(q.minimum_rotated_rectangle.exterior.coords); u = max((b[1]-b[0], b[2]-b[1]), key=np.linalg.norm); u = u/np.linalg.norm(u); v = np.array([-u[1], u[0]]); o = np.array(c.coords[0]); inner = q.buffer(-1.3)
            for s in np.arange(-20, 20, gap):
                l = inner & LineString([o+v*s-u*40, o+v*s+u*40])
                for part in sh.get_parts(l):
                    if part.geom_type != 'LineString' or part.length < 1.2: continue
                    w = np.array(part.coords); a, L = w[0], part.length; f = (w[-1]-w[0])/L; n = max(1, round(L/2.1))
                    n = max(1, round(L/1.15))
                    for i in range(n):          # each a clump of two sheets set across one another, so it has a round foot from every side: single sheets stood in the water as rows of ladders
                        o_ = a+f*L*(i+.5)/n+v*r.uniform(-.28, .28)+f*r.uniform(-.2, .2); t_ = r.uniform(0, math.pi); hh = h*r.uniform(.8, 1.3); w_ = r.uniform(.30, .46)*(.32 if crop == 'bare' else 1)
                        for g_ in (t_, t_+r.uniform(1.2, 1.9)): k_ = np.array([math.cos(g_), math.sin(g_)])*w_; s_ = r.uniform(-.16, .16, 2); m.quad('leaf', [*(o_-k_*.8), z-.05], [*(o_+k_*.8), z-.05], [*(o_+k_*1.15+s_), z+hh], [*(o_-k_*1.15+s_), z+hh], tuft(int(r.integers(2))), np.array([.6, .6, 1., 1.])[:, None]*col*r.uniform(.88, 1.08), np.broadcast_to([0, 0, 1.], (4, 3)))
        w = q.exterior; g = np.random.default_rng(int(abs(c.x*7+c.y*3)))          # grass and weed grown out over the water's edge, in clumps: a field's shore is never a ruled line
        for s in np.cumsum(g.choice([.45, .7, 1.1, 2.4], int(w.length/1.1))):
            if s >= w.length: break
            a_, b_ = np.array(w.interpolate(s).coords[0]), np.array(w.interpolate(s+.1).coords[0]); f = (b_-a_)/max(np.hypot(*(b_-a_)), 1e-6); o_ = np.array([f[1], -f[0]]); a_ = a_-o_*g.uniform(-.05, .3); f = f*math.cos(.6)+o_*g.uniform(-.6, .6); L_, hh = g.uniform(.5, .95), g.uniform(.28, .6); m.quad('leaf', [*(a_-f*L_/2), z-.05], [*(a_+f*L_/2), z-.05], [*(a_+f*L_/2-o_*.12), z+hh], [*(a_-f*L_/2-o_*.12), z+hh], blades(int(g.integers(4))), np.array([.5, .5, .95, .95])[:, None]*np.array([.85, 1.0, .6])*g.uniform(.8, 1.1), np.broadcast_to([0, 0, 1.], (4, 3)))
        if r.random() < .55: w = q.buffer(1.5).exterior; p = w.interpolate(r.uniform(0, w.length)); trees.append((['PalmTall', 'PalmMid', 'PalmMid', 'TreeWide', 'Shrub'][int(r.integers(5))], (p.x, p.y, z+.2), float(r.uniform(0, 6)), float(r.uniform(.8, 1.15))))
    return {f'Paddy_{a+20}_{b+20}': m for (a, b), m in M.items()}, trees


def beside(z, inside, step=.3):
    """Ground posts just inside a wall stand no more than `step` over the lowest post next to them outside: one triangle spans the wall, and a high post behind it draws a spike up its face."""
    from scipy.ndimage import minimum_filter
    low = minimum_filter(np.where(inside, 999., z), 3, mode='nearest'); return np.where(inside & (low < 900), np.minimum(z, low+step), z)


def shored(rows, height, most=2.6):
    """Each field's water runs to where its own bank rises through it, found on the land as it is, and ends a hand under the earth: it never stops short of the bank or hangs over the lower field."""
    out = []
    for q, lv, crop in rows:
        q = max(sh.get_parts(q.buffer(-1.1)), key=lambda k: k.area); q = sh.orient_polygons(Polygon(q.exterior)); P = np.array(sh.segmentize(q, .7).exterior.coords)[:-1]; e = np.roll(P, -1, 0)-np.roll(P, 1, 0); n = np.stack([e[:, 1], -e[:, 0]], 1)/np.maximum(np.hypot(*e.T), 1e-9)[:, None]; t = np.arange(-1.6, most+.01, .1); W = P[:, None]+n[:, None]*t[None, :, None]; up = height(W[..., 0], W[..., 1]) >= lv+.06; i = np.where(up.any(1), up.argmax(1), np.abs(t).argmin()); k_ = np.arange(len(i)); ok = up.any(1); i = np.where(ok, i, np.round(np.interp(k_, k_[ok], i[ok], period=len(i)))).astype(int) if ok.any() else i;          # no step in the shore where the bank dips for a pace
        s = Polygon(W[np.arange(len(P)), i]).buffer(0); s = max(sh.get_parts(s), key=lambda k: k.area)
        out.append((s.buffer(.12).simplify(.08), lv, crop))
    return out


def hanging(rows, height):
    """Metres of water's edge that stand over lower land: 0, or a gap shows under it."""
    n = 0.
    for q, lv, _ in rows: e = q.exterior; P = sh.get_coordinates(sh.line_interpolate_point(e, np.arange(0, e.length, .25))); n += .25*(lv-height(*P.T) > .04).sum()
    return n
