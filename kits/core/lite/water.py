"""Water that moves: which held piece falls here, the hole it needs in your stone, and its row for the export. docs/water.md is the recipe.

    from lite import water
    f = water.fall(drop=3.5, deep=.9, wide=1.2)     # lip to water, water to floor, and how wide you would like it: metres
    f.hole                                          # what to cut: the notch, how far the wall stands back, the basin
    m.add(f.lip('stone')); m.add(f.basin('stone'))  # the plain faces the water touches, to stand your own stone round
    f.through(m)                                    # the places where your stone would stand in the water: must be empty
    rows += f.put((x, y, z), turn)                  # its rows, placed: z is the lip, turn counter-clockwise in degrees, water falls to -y
    water.write(draft, rows, anchor)                # outside. In a room: room['moving_water'] = rows; room['still_water'] = still

    python kits/core/lite/water.py for docs/identities/<lane>/water.json     what each row of your list gets, and its hole
    python kits/core/lite/water.py check cities/<city>/draft                 every row of an export

Every size and speed is from held_water.json, which tools/water/table.py writes from the measured page. The frame of a piece: its lip at
(0, 0, 0), the wall behind it to +y, the water going out to -y and down. Metres; the game's units only in held_water.json and draft/moving_water.json."""
import json
import math
import sys
from pathlib import Path
import numpy as np
from scipy.interpolate import PchipInterpolator
if __package__: from .mesh import Mesh
else: sys.path.insert(0, str(Path(__file__).resolve().parents[1])); from lite.mesh import Mesh

U = 70.
HELD = json.loads((Path(__file__).resolve().parent/'held_water.json').read_text())
USUAL = (.7, 1.6)           # the scale of 78 in 100 of the 902 falls the game places
WET = 1024/U                # metres a Water1024 is wet below its surface at scale 1
WADE, STEP = 64/U, 32/U     # the deepest a walker wades, and how far under the water the last step of a way out may lie
TOPS = (.05, .06)           # the notch is cut this share narrower than the sheet each side, so its edge ends in stone; and air behind it, metres
# the colour of a sheet: a held one is .678 grey; any other is a copy of the held model with its sheets' colour changed, which the intake makes from the row's `tint`
COLOUR = {'clear': (.678, .678, .678), 'peat': (.46, .29, .13), 'green': (.44, .56, .36), 'silt': (.60, .52, .40), 'sap': (.95, .50, .10)}
TINT = {'peat': (.16, .085, .03), 'green': (.10, .15, .07), 'silt': (.22, .18, .11)}
KINDS = ('fall', 'chute', 'trickle', 'drip', 'spout', 'pool', 'channel', 'flooded', 'rising', 'sap')
_arr = lambda v: np.asarray(v, float)


# ---- what a held piece is like at a height ------------------------------------------------------------------------------------
def slices(piece, scale=1.):
    """[z, left, right, front, back] of all its sheets together at each height, metres, from the lip down."""
    S = [s for s in HELD[piece]['sheets'] if s.get('outline') and s['look'] != 'warp' and s['outline'][-1][1:3] != s['outline'][-1][2:0:-1] and s['outline'][0][1] != s['outline'][0][2]]
    if not S: raise ValueError(f'{piece} has no falling sheet')
    Z = sorted({q[0] for s in S for q in s['outline']}, reverse=True); out = []
    for z in Z:
        at = [[np.interp(z, [q[0] for q in s['outline']], [q[k] for q in s['outline']]) for k in range(1, 5)] for s in S if s['outline'][0][0]-40 <= z <= s['outline'][-1][0]+40]
        a = np.array(at); out.append([z, a[:, 0].min(), a[:, 1].max(), a[:, 2].min(), a[:, 3].max()])
    return np.array(out)*scale/U


def main_sheet(piece): return max((s for s in HELD[piece]['sheets'] if s.get('outline') and s['look'] != 'warp'), key=lambda s: s['outline'][len(s['outline'])//2][2]-s['outline'][len(s['outline'])//2][1])


def at(S, z): return np.array([np.interp(z, S[::-1, 0], S[::-1, k]) for k in range(1, 5)])


def long(piece): return -HELD[piece]['lo'][2]/U


def choices(drop, deep=None, wide=None, kinds=('fall',), shut=False):
    """Every held piece that can fall `drop` metres into `deep` metres of water (None: onto a floor), best first: (piece, scale, how far from what was asked)."""
    out = []          # a piece scaled down runs slower by as much, so under .7 it counts against it more than over 1.6
    for n, q in HELD.items():
        if q['kind'] not in kinds or (q.get('shut') and not shut) or n == 'fxwaterjet_large01': continue
        # a thin sheet fades out over its last tenth: that tenth lies under the water
        L = long(n); body = any(s['look'] == 'solid' for s in q['sheets']); least = 0. if deep is None else min(.4 if body else max(.08, .10*drop), .6*deep); most = .0 if deep is None else deep-.02
        lo, hi = (drop+least)/L, (drop+most)/L; a, b = q['scaled'][0], q['scaled'][-1]; lo, hi = max(lo, a), min(hi, b)
        if lo > hi+1e-9: continue
        w = (main_sheet(n)['outline'][-1][2]-main_sheet(n)['outline'][-1][1])/U; want = np.clip(wide/w if wide else 1., lo, hi)
        s = float(want if wide else np.clip(1., lo, hi)); far = abs(math.log((wide or w*s)/(w*s)))+max(0, 1.5*math.log(USUAL[0]/s), .6*math.log(s/USUAL[1])); out.append((n, round(s, 3), round(far, 3)))
    return sorted(out, key=lambda r: r[2])


# ---- one spot of water ----------------------------------------------------------------------------------------------------------
def turned(p, t): a = math.radians(t); return _arr([p[0]*math.cos(a)-p[1]*math.sin(a), p[0]*math.sin(a)+p[1]*math.cos(a), p[2]])


def row(piece, at=(0, 0, 0), turn=0., scale=1., lean=0., why='', **more):
    q = HELD[piece]; return dict(piece=piece, base=q['base'], id=q['id'], at=[float(v) for v in at], turn=float(turn), lean=float(lean), scale=float(round(scale, 3)), why=why, **more)


class Spot:
    """The rows of one place where water moves, and the hole its stone must leave."""
    def __init__(self, kind, piece=None, scale=1., drop=0., deep=None): self.kind, self.piece, self.scale, self.drop, self.deep = kind, piece, scale, drop, deep; self.rows, self.still, self.hole, self.say = [], [], {}, []

    def put(self, p=(0, 0, 0), turn=0., id=None):
        """The rows standing at p. `id` ties the rows of one spot together."""
        return [dict(r, spot=id or f'{self.kind}@{p[0]:.1f},{p[1]:.1f},{p[2]:.1f}', at=[round(float(v), 4) for v in _arr(p)+turned(r['at'], turn)], turn=round((r['turn']+turn) % 360, 2), **({'level': round(float(p[2])-self.drop, 4)} if self.drop else {})) for r in self.rows]

    def tinted(self, colour):
        """The same water brown, green, silted or of sap: the falling pieces are copies in that colour, foam stays white."""
        for r in self.rows:
            if HELD.get(r['piece'], {}).get('kind') in ('fall', 'leak', 'spout', 'spray', 'drip'): r['tint'] = colour
        for s in self.still: s.update(colour=colour, tint=list(TINT.get(colour, (.12, .16, .12))))
        return self

    def pools(self, p=(0, 0, 0), turn=0.): return [dict(s, outline=[[round(float(v), 3) for v in (_arr(p)+turned([*q, 0], turn))[:2]] for q in s['outline']], level=round(p[2]+s['level'], 4)) for s in self.still]

    @property
    def draws(self): return sum(HELD[r['piece']]['draws'] for r in self.rows if r.get('piece') in HELD)

    def sheets(self):
        """The falling sheets as triangles in this spot's frame, from just over the lip to the water: what stone may not stand in."""
        T = []
        for r in self.rows:
            if HELD.get(r['piece'], {}).get('kind') not in ('fall', 'leak', 'spout', 'spray'): continue
            c, s = math.cos(math.radians(r['lean'])), math.sin(math.radians(r['lean']))
            for sh in lattices(r):
                if sh['look'] in ('warp', 'turns'): continue
                P = sh['P'].copy(); keep = P[..., 2]+r['at'][2] > -self.drop+.03; x0, x1 = P[:, :1, 0], P[:, -1:, 0]; m = (x0+x1)/2; low = np.clip((-.02-P[..., 2])/(.10+.03*self.hole.get('sheet', 0)), 0, 1)
                P[..., 0] = m+(P[..., 0]-m)*(1-(.14+2*TOPS[0])*(1-low))*.97; P = P+_arr(r['at'])          # the edge at the lip is meant to end in the cheeks
                a, b, d, e = P[:-1, :-1], P[:-1, 1:], P[1:, :-1], P[1:, 1:]; k = keep[:-1, :-1] & keep[1:, 1:]; T += [np.stack([a, b, e], -2)[k], np.stack([a, e, d], -2)[k]]
        return np.concatenate(T) if T else np.zeros((0, 3, 3))

    def through(self, mesh, p=(0, 0, 0), turn=0.):
        """Where a mesh stands in the falling water: middles of the sheet's triangles that its faces cut, in the mesh's own metres."""
        W = self.sheets(); a = math.radians(turn); R = _arr([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]]); W = W @ R.T+_arr(p)
        M = mesh if isinstance(mesh, np.ndarray) else np.concatenate([r[0] for rows in mesh.parts.values() for r in rows]); lo, hi = W.reshape(-1, 3).min(0), W.reshape(-1, 3).max(0); M = M[(M.min(1) < hi).all(1) & (M.max(1) > lo).all(1)]; bad = []
        for A, B, own in ((W, M, True), (M, W, False)):          # each side's edges against the other's faces
            if not len(A) or not len(B): continue
            e0, e1 = B[:, 1]-B[:, 0], B[:, 2]-B[:, 0]
            for i in range(3):
                O, D = A[:, i], A[:, (i+1) % 3]-A[:, i]
                for k in range(0, len(O), 256):
                    o, d = O[k:k+256, None], D[k:k+256, None]; h = np.cross(d, e1[None]); det = (e0[None]*h).sum(-1); ok = np.abs(det) > 1e-12; f = np.where(ok, 1/np.where(ok, det, 1), 0); s = o-B[None, :, 0]; u = f*(s*h).sum(-1); q = np.cross(s, e0[None]); v = f*(d*q).sum(-1); t = f*(e1[None]*q).sum(-1)
                    hit = ok & (u >= 0) & (v >= 0) & (u+v <= 1) & (t > 0) & (t < 1); r, c = np.nonzero(hit); bad += (o[r, 0]+d[r, 0]*t[r, c][:, None]).tolist()
        return np.unique(np.round(bad, 2), axis=0).tolist() if bad else []

    # -- the plain faces the water touches --
    def lip(self, mat, out=.45, high=None, below=.6, col=1.):
        """The notch: a sill for the water to leave by, two cheeks that hold the ends of the sheet, and the wall under it. out: how far each cheek is wide."""
        h, m = self.hole, Mesh(); w, y, t = h['notch']/2, h['wall'], h['cheek']; up = high or h['over']; back = max(y+.5, h['reach'])
        m.quad(mat, (-w, y, h['sill']), (w, y, h['sill']), (w, back, h['sill']), (-w, back, h['sill']), None, col); m.quad(mat, (-w-out, y, -below), (w+out, y, -below), (w+out, y, h['sill']), (-w-out, y, h['sill']), None, col*.9); m.solid((0, (y+back)/2, h['sill']-.15), (2*w+2*out, back-y, .3))
        for s in (-1, 1):
            m.box(mat, (s*(w+out/2), (y-t+back)/2, h['sill']-.02), (out, back-y+t, up-h['sill']+.02), col=col); m.solid((s*(w+out/2), (y-t+back)/2, (up+h['sill'])/2), (out, back-y+t, up-h['sill']))
            a, b = sorted((s*(w+min(.2, out*.45)), s*(w+out))); f, z = y-t, h['sill']-.02; m.tris(mat, [(a, y, -below), (a, f, z), (a, y, z), (b, y, -below), (b, y, z), (b, f, z)], [(0, 0), (t, below), (0, below)]*2, col*.85); m.quad(mat, (a, y, -below), (b, y, -below), (b, f, z), (a, f, z), None, col*.7)          # the corbel under each cheek
        return m

    def basin(self, mat, rim=.3, over=.12, wide=None, long=None, out='steps', outlet=None, col=1.):
        """A stone trough under the fall, open to the wall behind it: floor, sides, rim. out: 'steps' in its front where it is too deep to wade out of. outlet: (middle, wide, deep) of a notch in
        its front where the water leaves for a channel."""
        h = self.hole; w, l, d = (wide or h['basin'][0])/2, long or h['basin'][1], self.deep; z, y1 = -self.drop, h['wall']; y0 = y1-l; f = z-d; top = z+over; m = Mesh()
        m.quad(mat, (-w, y0, f), (w, y0, f), (w, y1, f), (-w, y1, f), None, col*.55); m.solid((0, (y0+y1)/2, f-.15), (2*w+2*rim, l+rim, .3))
        for a, b in (((-w, y1), (-w, y0)), ((-w, y0), (w, y0)), ((w, y0), (w, y1)), ((w, y1), (-w, y1))):
            hi = z+.02 if a[1] == b[1] == y1 else z-outlet[2] if outlet and a[1] == b[1] == y0 else top; m.quad(mat, (*b, f), (*a, f), (*a, hi), (*b, hi), None, col*.7)
        front = [(0, y0-rim/2, 2*w, rim, f, top)] if not outlet else [(0, y0-rim/2, 2*w, rim, f, z-outlet[2])]+[((e+g)/2, y0-rim/2, abs(e-g), rim, z-outlet[2], top) for e, g in ((-w, outlet[0]-outlet[1]/2), (outlet[0]+outlet[1]/2, w))]
        for x, y, sx, sy, z0, z1 in ((-w-rim/2, (y0-rim+y1)/2, rim, l+rim, f, top), (w+rim/2, (y0-rim+y1)/2, rim, l+rim, f, top), *front): m.box(mat, (x, y, z0), (sx, sy, z1-z0), col=col, skip='b'); m.solid((x, y, (z0+z1)/2), (sx, sy, z1-z0))
        if out == 'steps' and d > WADE: m.add(way_out(mat, 1.0, d, over, col), (-w+.5 if outlet else 0, y0, z), 0.)
        return m


def stone_in(rows, T):
    """Where the triangles T stand in the falling and running sheets of placed rows: the same test as Spot.through, on rows. A sheet's hidden edge may end in stone."""
    bad = []
    for r in rows:
        k = HELD.get(r.get('piece'), {}).get('kind')
        if k not in ('fall', 'leak', 'spout', None) or not k and not r.get('sheets'): continue
        f = Spot('row', drop=(r['at'][2]-r['level']) if r.get('level') is not None else 1e3); q = dict(r, at=[0, 0, 0], turn=0.); f.rows = [q]
        if k: f.hole = dict(sheet=max(.3, main_width(r)))
        else: from lite.water_own import Own; f = Own('own', r['model'], r['sheets']); f.drop = 1e3
        bad += f.through(T, r['at'], r['turn'])
    return bad


def main_width(r): W = main_sheet(r['piece'])['outline'][-1]; return (W[2]-W[1])*r['scale']/U


def way_out(mat, wide, deep, over=.12, col=1.):
    """Steps up out of a pool along its wall at y = 0 (the pool to +y), its water at z = 0: the last lies within 0.457 m of the surface."""
    m = Mesh(); top = -min(STEP*.55, .25); n = max(1, math.ceil((deep+top-.3)/.38)); rise = (deep+top)/(n+1)
    for i in range(n+1): z = top-i*rise; m.box(mat, (0, .19+.36*i, -deep), (wide, .38, z+deep), col=col*.8, skip='b'); m.solid((0, .19+.36*i, (z-deep)/2), (wide, .38, z+deep))
    return m


def fall(drop, deep=None, wide=None, piece=None, scale=None, feed=None, river=False, group=True, room=None, shut=False):
    """A fall of `drop` metres from its lip to the water it lands in, `deep` metres deep there. wide: how wide it should be at the lip.

    piece, scale: choose it yourself. feed: metres the feeding water stands over the lip (None: a wide fall starts 35 units under
    its river; a thin one's head stands 8 to 13 units over its lip, and the channel's water meets it there). river: white lines on the river above. group False: the falling piece alone. room: how wide the ring may be, where the basin is not the one `hole` gives."""
    if piece is None:
        C = choices(drop, deep, wide, shut=shut)
        if not C: raise ValueError(f'nothing held falls {drop} m into {deep} m of water: deepen the basin, or make the drop in two runs (water.tiers)')
        piece, s, _ = C[0]; scale = scale or s
    scale = scale or 1.; q = HELD[piece]; f = Spot('fall', piece, scale, drop, deep); S = slices(piece, scale); body = any(s['look'] == 'solid' for s in q['sheets']); W = main_sheet(piece)['outline']; one = scale/U
    w0, w1 = ((b-a)*one for a, b in ((np.interp(0, [r[0] for r in W], [r[1] for r in W]), np.interp(0, [r[0] for r in W], [r[2] for r in W])), (np.interp(-drop/one, [r[0] for r in W], [r[1] for r in W]), np.interp(-drop/one, [r[0] for r in W], [r[2] for r in W]))))
    foot = at(S, -drop); down = [at(S, z)[3] for z in np.linspace(-.03, -drop, 60)]; wall = max([0., *(b+TOPS[1] for b in down)]) if not body else max(b+TOPS[1] for b in down); front = at(S, 0)[2]
    w0, w1 = float(w0), float(w1); f.hole = dict(notch=round(w0*(1-2*TOPS[0]), 2), sheet=round(w0, 2), sill=-.03, wall=round(float(wall), 2), cheek=round(float(max(.12, min(.45, wall-front))), 2), over=round(float(max(q['hi'][2]*one, .15)+.12), 2), reach=round(float(max(q['hi'][1]*one, .3)+.1), 2),
                  foot=round(w1, 2), lands=[round(float(foot[2]), 2), round(float(foot[3]), 2)], under=round(long(piece)*scale-drop, 2), basin=[round(float(foot[1]-foot[0])+.5, 2), round(float(wall-foot[2]+.35*w1+.2), 2)], speed=round(float(np.median([x['v']['speed'] for x in q['sheets'] if x['look'] != 'warp' and 'speed' in (x.get('v') or {})]))*scale), feed=feed if feed is not None else round(35/U if body else .7*q['hi'][2]*one, 2),
                  keep=[[round(float(v), 2) for v in r] for r in S if r[0] > -drop-.3])
    mid = -float(np.interp(0, [r[0] for r in W], [(r[1]+r[2])/2 for r in W]))*one; f.rows.append(row(piece, (round(mid, 3), 0, 0), scale=scale, why='the fall'))          # its sheet is not in the middle of the piece
    f.hole['keep'] = [[z, round(a+mid, 2), round(b+mid, 2), c, d] for z, a, b, c, d in f.hole['keep']]
    if deep is not None and f.hole['under'] > deep: f.say.append(f"its foot goes {f.hole['under']} m under the water, below a floor at {deep} m")
    if deep is not None and long(piece)*scale < drop: f.say.append(f'it ends {drop-long(piece)*scale:.2f} m over the water')
    if deep is not None: f.still.append(dict(outline=[[-f.hole['basin'][0]/2, wall-f.hole['basin'][1]], [f.hole['basin'][0]/2, wall-f.hole['basin'][1]], [f.hole['basin'][0]/2, wall], [-f.hole['basin'][0]/2, wall]], level=-drop, deep=deep, kind='basin' if deep < 1.2 and f.hole['basin'][0] < 4 else 'pool', type='still'))
    if group and deep is not None: dress(f, w1, float(np.dot((.75, .25), [np.interp(-drop/one, [r[0] for r in W], [r[k] for r in W]) for k in (3, 4)]))*one, river, body, room)
    return f


def dress(f, w, y, river, body, room=None):
    """The foam, ring and spray that hide a fall's top and foot. Ring 2.2 times as wide as the foot (1.1 to 6.2 in the game), white lines 0.6 of a foot's width behind the lip."""
    z = -f.drop; size = lambda n, k: (HELD[n]['hi'][k]-HELD[n]['lo'][k])/U; b = f.hole['basin'][0]; ring = 'fxrapidsringheavy'
    s = float(np.clip(min(2.2*w, room or max(b*.98, 1.1*w))/size(ring, 0), .1, 2.85)); f.rows.append(row(ring, (0, y, z), 0, s, why='rings run out from where it lands'))
    n = 'fxsplashsmallparticleslong' if w > 1.6 else 'fxsplashsmallparticles'; m = int(np.clip(round(w/2.6), 1, 4)); s = float(np.clip(.9*w/m/size(n, 0), HELD[n]['scaled'][0], HELD[n]['scaled'][-1])); f.rows += [row(n, ((i-(m-1)/2)*w/m*.92, y-(.05 if m == 1 else (.30, .05, -.22, .15)[i]), z+.09*min(1, s)), (0, 140, 60, 250)[i], s, why='spray along its foot') for i in range(m)]
    if f.drop > 600/U and w > 2.2: k = 'fxwaterfallskirttallfront'; f.rows.append(row(k, (0, y-.15*w, z-.12), 0, float(np.clip(.9*w/size(k, 0), .21, 2.64)), why='a skirt of spray'))
    if river:
        k = 'fxrapidsfallsline01'; n = max(1, round(f.hole['sheet']/(size(k, 0)*1.1))); s = float(np.clip(f.hole['sheet']/n/size(k, 0)*1.15, .35, 2.28)); up = f.hole['feed']+8/U
        for i in range(n): f.rows.append(row(k, ((i-(n-1)/2)*f.hole['sheet']/n, max(.6*w, HELD[k]['hi'][1]/U*s*.9), up), 180+(-4, 3, 0)[i % 3], s, why='the calm river turns white'))
    return f


def curtain(drop, deep, wide, **k):
    """A wall of water: falls of one kind side by side, their middles about half a width apart, as the game sets them."""
    k.setdefault('wide', min(wide*.5, 8.)); one = fall(drop, deep, group=False, **k); w = one.hole['sheet']; n = max(2, math.ceil((wide-w)/(.52*w))+1); step = (wide-w)/(n-1); f = Spot('fall', one.piece, one.scale, drop, deep); f.hole = dict(one.hole, notch=round(wide-2*TOPS[0]*w, 2), sheet=wide, foot=round(one.hole['foot']+wide-w, 2), basin=[round(one.hole['basin'][0]+wide-w, 2), one.hole['basin'][1]])
    for i in range(n): f.rows.append(row(one.piece, (one.rows[0]['at'][0]+(i-(n-1)/2)*step, 0, -.04*(i % 2)), (0, 3, -2)[i % 3], one.scale, why='one of a curtain'))
    f.still = [dict(one.still[0], outline=[[x+math.copysign((wide-w)/2, x), y] for x, y in one.still[0]['outline']])]; return dress(f, f.hole['foot'], sum(one.hole['lands'])/2, False, False)


def tiers(drops, deep, wide=None, lap=235):
    """One run in several falls: each lands on a ledge its own drop below the last and the next starts there, above the last one's foot. lap: units they overlap (thin falls: a middle 235)."""
    out = []; z = y = 0.
    for i, d in enumerate(drops):
        last = i == len(drops)-1; f = fall(d, deep if last else lap/U, wide, group=last); out.append((f, (0., round(y, 3), round(z, 3)))); z -= d; y += f.hole['lands'][0]-.3
    return out


def leak(drop, floor='bowl'):
    """A trickle from a crack, a pipe or a broken gutter. floor: 'bowl' where it lands in a basin or a drain you build under it, True for bare ground with a puddle, False where it ends out of sight
    or in deep water. It fades over its last tenth, so that tenth goes under the water (`under`) and may end in the stone of a floor with no room below."""
    q = HELD['fxwaterfallthinleak']; L = long('fxwaterfallthinleak'); s = float(np.clip(drop/(.90*L), .85, 2.08)); s = round(s, 3); f = Spot('trickle', 'fxwaterfallthinleak', s, drop, None); S = slices(f.piece, s); f.rows.append(row(f.piece, scale=s, why='a leak')); e = at(S, max(-drop, S[-1, 0]))
    f.hole = dict(notch=round(.42*s, 2), sheet=round(.47*s, 2), sill=-.02, wall=round(float(max(0, *(at(S, z)[3]+.03 for z in np.linspace(-.15, S[-1, 0], 12)))), 2), cheek=.1, over=.2, reach=.4, foot=round(float(e[1]-e[0]), 2), lands=[round(float(e[2]), 2), round(float(e[3]), 2)], under=round(L*s-drop, 2), basin=[.9, round(.7-float(e[2]), 2)], feed=0)
    if floor == 'bowl':
        y = float(e[2]+e[3])/2; f.still.append(dict(outline=[[x*.42, y+z*.30] for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))], level=-drop, deep=.25, kind='basin', type='still')); f.rows += [row('fxdripssplash01', (0, y, -drop+3/U), 0, .55, why='rings where it lands'), row('fxsplashheavyfountain', (0, y, -drop), 0, .34, why='foam where it lands')]
    elif floor: f.rows += [row('fxfloorsplash_small', (0, (e[2]+e[3])/2, -drop+.01), 0, 1.23, why='it breaks on the floor'), row('fxdripssplash01', (0, (e[2]+e[3])/2, -drop+3/U), 0, .5, why='rings in the puddle it has made')]; y = float(e[2]+e[3])/2; f.still.append(dict(outline=[[.55*math.cos(t)*(1+.12*math.sin(3*t)), y+.42*math.sin(t)*(1+.1*math.cos(2*t))] for t in np.linspace(0, math.tau, 33)[:-1]], level=-drop+.02, deep=.02, kind='puddle', type='still', how='sheet', marked=True))
    return f


def drip(drop, wet=True, wide=.9, slow=False):
    """Drops from a ceiling, a root or a beam. wet: they land in water or a puddle and draw rings there. Hole: none, but clear air under it."""
    k = ('fxslowdrip01' if slow else 'fxdrips01') if wide < 2.5 else ('fxslowdrip01_largearea' if slow else 'fxdrips01_more_wider'); q = HELD[k]['drops'][0]; r = q['from'].get('radius', 60)/U; s = float(np.clip(wide/2/r, *HELD[k]['scaled'][::4])) if not slow else 1.
    f = Spot('drip', k, s, drop, None); f.rows.append(row(k, scale=s, why='drops')); reach = (q['speed'][0]*q['life'][0]+.5*q['pull'][0]*q['life'][0]**2)/U*s; f.hole = dict(clear=round(2*r*s, 2), falls=round(reach, 2))
    if wet: f.rows.append(row('fxdripssplash01', (0, 0, -drop+3/U), 0, float(np.clip(r*s/(64.7/U), .3, 2)), why='rings where they land'))
    if reach < drop: f.say.append(f'the drops live {reach:.1f} m of the {drop} m: hang it lower or take fxdrips01tall')
    return f


def spout(drop, deep=None, strong=False, solid=False):
    """Water from a mouth or a pipe: put the origin inside the mouth, 0.1 m behind its lips.

    A held spout made small runs slowly, by the same factor. solid: there is stone or earth under the basin, no room, so a larger one may be used and its lower end runs on out of sight in it (True: scale 0.6, or give the least scale)."""
    k = 'fxwaterjet00' if strong or drop > 3.6 else 'fxwaterjetlight'; L = long(k); s = float(np.clip((drop+(.1 if deep is None else min(.3, deep*.6)))/L, .45 if strong else .3, 1.)); s = max(s, .6 if solid is True else float(solid)) if not strong else s; f = Spot('spout', k, s, drop, deep); S = slices(k, s); e = at(S, -drop); a = at(S, 0)
    f.rows.append(row(k, scale=s, why='the spout')); f.hole = dict(mouth=[round(float(a[1]-a[0])+.06, 2), .12], middle=round(float(a[0]+a[1])/2, 2), lands=[round(float(e[2]), 2), round(float(e[3]), 2)], under=round(L*s-drop, 2), foot=round(float(e[1]-e[0]), 2), basin=[round(max(.9, 3*float(e[1]-e[0])), 2), round(.5-float(e[2]), 2)])
    if deep is not None: b = f.hole['basin']; f.rows.append(row('fxsplashheavyfountain', (f.hole['middle'], sum(f.hole['lands'])/2, -drop), 0, float(np.clip(b[0]*.9/4., .34, 1.73)), why='rings')); f.still.append(dict(outline=[[-b[0]/2, .1-b[1]], [b[0]/2, .1-b[1]], [b[0]/2, .1], [-b[0]/2, .1]], level=-drop, deep=deep, kind='pool', type='still'))
    else: f.rows.append(row('fxfloorsplash_large', (f.hole['middle'], sum(f.hole['lands'])/2, -drop+.02), 0, 1.3, why='it breaks on the stone'))
    return f


# ---- still and slow water: the sheet, and what makes it wet ---------------------------------------------------------------------
def pool(outline, level, deep, kind='pool', type='still', fills=False, colour=None, heading=None):
    """One level of water. outline: its edge drawn 0.05 m or more inside your stone. fills: it covers the whole room, so the room's own water does it.

    how: 'cell' (the room's own level), 'plane' (one square Water1024 whose edges lie in the stone), 'round' (our round sheet), or 'sheet' (cut to the outline).
    wet: the scale that makes a plane wet down to the floor. In every case the room is marked as having water."""
    P = _arr(outline); lo, hi = P.min(0), P.max(0); c = P.mean(0); r = np.linalg.norm(P-c, axis=1); how = 'cell' if fills else 'round' if len(P) >= 8 and r.max()-r.min() < .06*r.max() else 'sheet'; wet = deep/WET
    over = 0.; big = float(max(hi-lo))/(1024/U)
    if how == 'sheet' and len(P) == 4 and np.ptp(hi-lo)/max(hi-lo) < .06: how, over = 'plane', round(float(max(hi-lo)-min(hi-lo))/2, 2)
    s = dict(outline=P.round(3).tolist(), level=float(level), deep=float(deep), kind=kind, type=type, how=how, marked=True); 
    if how in ('plane', 'round'): s['scale'] = round(max(big, .09), 3); s['wet'] = round(s['scale']*WET, 2); s['deep_enough'] = bool(s['wet'] >= deep)
    if over: s['over'] = over
    if colour: s['colour'] = colour
    if heading is not None: s['heading'] = float(heading)
    if deep > WADE: s['way_out'] = 'a slope or steps, the last within 0.45 m under the water, on each side a wall divides'
    return s


def cistern(wide, long, deep, below, mat, wall=.35, steps=True, ways=(), col=1.):
    """A shaft or tank: its floor and four inner faces, water `below` metres under its top at z = 0, and steps out. ways: (side, middle, wide, foot, head) of openings under water: side 0 front (-y), 1 right,
    2 back, 3 left; middle in x or y; foot and head over its floor. Returns (mesh, still water)."""
    m = Mesh(); w, l = wide/2, long/2; f = -below-deep; C = [(-w, -l), (w, -l), (w, l), (-w, l)]; m.quad(mat, *[(*c, f) for c in C], None, col*.5); m.solid((0, 0, f-.15), (wide+2*wall, long+2*wall, .3))
    for i in range(4):
        a, b = C[i], C[(i+1) % 4]; k = 0 if i % 2 == 0 else 1; lo, hi = sorted((a[k], b[k])); X = {lo, hi}; Z = {f, -below+.02, 0.}; W = [(q[1]-q[2]/2, q[1]+q[2]/2, f+q[3], f+q[4]) for q in ways if q[0] == i]; [X.update(q[:2]) for q in W]; [Z.update(q[2:]) for q in W]; X, Z = sorted(X), sorted(Z); other = a[1-k]; up = 1 if a[k] < b[k] else -1; o = other+math.copysign(wall/2, other)
        for x0, x1 in zip(X, X[1:]):
            for z0, z1 in zip(Z, Z[1:]):
                if any(q[0] <= (x0+x1)/2 <= q[1] and q[2] <= (z0+z1)/2 <= q[3] for q in W): continue
                e, g = (x1, x0) if up > 0 else (x0, x1); P = lambda t, z: (t, other, z) if k == 0 else (other, t, z); m.quad(mat, P(e, z0), P(g, z0), P(g, z1), P(e, z1), None, col*(.55 if z1 < -below+.03 else .85)); c = ((x0+x1)/2, o) if k == 0 else (o, (x0+x1)/2); m.solid((*c, (z0+z1)/2), (x1-x0, wall, z1-z0) if k == 0 else (wall, x1-x0, z1-z0))
    if steps and deep > WADE: m.add(way_out(mat, min(1., wide*.5), deep, col=col), (0, -l, -below), 0.)
    if steps:
        n = max(0, math.ceil((below+.2)/.36)-1)          # iron or stone rungs are the builder's; these are treads out of the wall
        for i in range(n): z = -below+.12+(i+.0)*(below-.12)/max(n, 1); m.box(mat, (-w+.30, -l+.45+.34*i, z), (.6, .32, .12), col=col*.9); m.solid((-w+.30, -l+.45+.34*i, z+.06), (.6, .32, .12))
    e = .06; return m, pool([(-w-e, -l-e), (w+e, -l-e), (w+e, l+e), (-w-e, l+e)], -below, deep, kind='cistern')


def flooded(outline, floor, level, ceiling=None, whole=True, colour=None):
    """A flooded room: its water, and what a swimmer needs. whole: one level fills it from wall to wall, so it is the room's own water."""
    s = pool(outline, level, level-floor, 'flooded', fills=whole, colour=colour); s['air'] = None if ceiling is None else round(ceiling-level, 2); return s


def rising(outline, floor, low, high, seconds):
    """Water that rises or drains: a plane a script moves between two heights. Its wet box must reach the floor at the high level."""
    P = _arr(outline); s = pool(P, high, high-floor, 'rising'); lo, hi = P.min(0), P.max(0); k = max(float(max(hi-lo))/(1024/U), (high-floor)/WET); s.update(how='plane', scale=round(k, 3), wet=round(k*WET, 2), deep_enough=True, over=round(k*1024/U/2-float(min(hi-lo))/2, 2), low=float(low), high=float(high), seconds=float(seconds), speed=round(abs(high-low)*U/seconds, 1)); return s


# ---- every sheet of a row as a lattice: what the explorer draws and the movement check reads --------------------------------------
def lattices(r):
    """The moving sheets of a row in its own frame (metres; scale and lean put in, not its place): dict(P [r, c, 3], UV in tiles, A strength, v, u, look, name).

    UV grows down the fall, one unit a tile. v and u are [whole tiles, seconds] of a loop: the pattern at time t stands where UV was less by tiles*t/seconds. A held piece is drawn
    from its measured outline, so it is our own shape at its size and speed; one of ours is drawn from its own sheet."""
    if r.get('sheets'): return [dict(s, P=_arr(s['P']), UV=_arr(s['UV']), A=_arr(s['A'])) for s in r['sheets']]
    q = HELD[r['piece']]; k = r['scale']/U; out = []; lean = math.radians(r.get('lean', 0)); L = _arr([[1, 0, 0], [0, math.cos(lean), -math.sin(lean)], [0, math.sin(lean), math.cos(lean)]])
    for n, s in enumerate(q['sheets']):
        v = s.get('v')
        if not v or 'tile' not in v or s['look'] == 'warp': continue
        tile = v['tile']*k; u = s.get('u'); a = [x or 0. for x in s.get('strong', [.3, .4, 0])]; base = dict(name=f"{r['piece']}:{s['name']}", v=[-v['tiles'] if v['tiles'] < 0 else v['tiles'], v['loop']], u=[u['tiles'], u['loop']] if u else [0, 1], look='whitefall' if s['look'] == 'white' and q['kind'] == 'fall' else s['look'], order=n, speed=v['speed']*r['scale'], tile=tile)
        if q['kind'] in ('skirt', 'splash', 'mist'): continue          # clouds and spray: their drops are drawn, never their sheets, whose outlines are not their shape
        lo, hi = _arr(s['lo'])*k, _arr(s['hi'])*k; flat = q['kind'] in ('ring', 'line', 'foam', 'boil', 'drop ring', 'mist'); cu = 7 if q['kind'] in ('line', 'foam') else 13
        if flat:
            mid, half = (lo+hi)/2, (hi-lo)/2; z = max(hi[2]*.3, .012+.006*n)
            if q['kind'] in ('ring', 'boil', 'drop ring'):          # rings that run outwards: V is the way from the middle
                m = 25; A = np.linspace(0, math.tau, m); T = np.linspace(.02, 1, 7); P = np.stack([mid[0]+half[0]*T[:, None]*np.cos(A), mid[1]+half[1]*T[:, None]*np.sin(A), np.full((7, m), z)], -1); run = T*float(half[:2].mean())/tile; around = max(1, round(math.tau*float(half[:2].mean())*.6/tile)); UV = np.stack(np.broadcast_arrays(np.linspace(0, around, m)[None], run[:, None]), -1); F = np.broadcast_to(np.interp(T, [0, .3, .65, 1], [1, .85, .45, 0])[:, None], (7, m))
            else:                                   # a strip that runs along its +y
                way = math.copysign(1, v['way'][1]) if v['way'][1] else 1; Y = np.linspace(lo[1], hi[1], 9)[::int(way)]; X = np.linspace(lo[0], hi[0], cu); P = np.stack(np.broadcast_arrays(X[None], Y[:, None], z), -1); UV = np.stack(np.broadcast_arrays((X-X[0])[None]/tile*1.6, np.abs(Y-Y[0])[:, None]/tile), -1); e = np.sin(np.linspace(0, math.pi, cu))**.7; F = np.interp(np.linspace(0, 1, 9), [0, .25, .8, 1], [0, .7, .6, 0])[:, None]*e
        elif s.get('outline'):
            O = _arr(s['outline'])[::-1]*k; turns = abs(O[1][1]-O[1][2]) < .1*k*70/7; top = np.array([hi[2], O[0, 1], O[0, 2], max(O[0, 4], hi[1]*.98), max(O[0, 4], hi[1]*.98)])
            if q['kind'] in ('fall', 'leak', 'spout') and not turns and hi[2] > O[0, 0]: O = np.vstack([top, O])
            m = max(9, min(33, int(abs(O[-1, 0]-O[0, 0])/.5)+2)); t = np.linspace(0, 1, m)**1.25; Z = O[0, 0]+(O[-1, 0]-O[0, 0])*t; Z = np.unique(np.r_[Z, O[:, 0], [z for z in O[0, 0]-_arr([.03, .08, .15, .25, .38]) if z > O[-1, 0]]])[::-1]; G = np.array([PchipInterpolator(O[::-1, 0], O[::-1, j])(Z) for j in range(1, 5)]).T; X = np.linspace(-1, 1, cu)
            if turns: wide = (G[:, 3]-G[:, 2])/2; P = np.stack([np.outer(wide, X)*.5+G[:, :1], np.broadcast_to(((G[:, 2]+G[:, 3])/2)[:, None], (len(Z), cu)), np.broadcast_to(Z[:, None], (len(Z), cu))], -1); base['look'] = 'turns'
            else: G[:, 2] = (G[:, 2]+G[:, 3])/2+(G[:, 2]-G[:, 3])/2*np.clip((O[0, 0]-Z)/.5, 0, 1); w = np.clip((O[0, 0]-Z)/.6, 0, 1)[:, None]; bulge = 1-w*X**2*(1 if n else .55); x = G[:, :1]+(G[:, 1]-G[:, 0])[:, None]*(X+1)/2; y = G[:, 3:4]+(G[:, 2]-G[:, 3])[:, None]*bulge; P = np.stack([x, y, np.broadcast_to(Z[:, None], x.shape)], -1)
            run = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P[:, cu//2], axis=0), axis=1))]; UV = np.stack([np.broadcast_to((X+1)/2*max(1, round(np.median(P[:, -1, 0]-P[:, 0, 0])/tile*1.7)), (len(Z), cu)), np.broadcast_to((run/tile)[:, None], (len(Z), cu))], -1); e = np.cos(X*math.pi/2)**.8; d = run/run[-1]; low = 0. if q['kind'] != 'fall' or s['look'] == 'fluid' else a[2]; F = np.interp(d, [0, .04, .5, .86, 1], [0, a[0]+.05, max(a[1], .8*a[0] if q['kind'] == 'spout' else 0), .75*a[1]+.25*low, low])[:, None]*np.where((O[0, 0]-Z)[:, None] < .35, np.minimum(1, e*1.7), e)/max(max(a), .3)*.9*(1.25 if q['kind'] == 'spout' else 1)
        else: continue
        F = F*min(1., max(a)/.5) if flat else F
        if q['kind'] == 'fall' and n and hi[0]-lo[0] > 5 and s['look'] == 'fluid' and not flat: F = F*np.clip((d-.16)/.22, 0, 1)[:, None]          # a stream that crosses a body of water shows once the water is broken, never as a crease at its lip
        if flat and q['kind'] in ('ring', 'boil') and s['look'] == 'white': base['look'] = 'ripple'; base['size'] = float(half[:2].mean())
        UV = UV+[.37*n, .61*n]; out.append(dict(base, P=P @ L.T, UV=UV, A=np.broadcast_to(F, P.shape[:2])))
    return out


def drops(r):
    """The particle clouds of a row in its own frame: where they start (middle, half width, half depth), how many a second, how long each lives, its speed and pull, metres."""
    if r.get('drops') is not None and r.get('sheets'): return r['drops']
    out = []; k = r['scale']/U
    for p in HELD.get(r['piece'], {}).get('drops', []):
        f = p.get('from') or {}; rad = f.get('radius'); up = p.get('way') or [0, 0, 1]; kind = HELD[r['piece']]['kind']; out.append(dict(at=[v*k for v in p.get('at', [0, 0, 0])], half=[(rad or f.get('width', 60)/2)*k, (rad or f.get('depth', f.get('height', 20))/2)*k], round=bool(rad), rate=p['rate'], life=p['life'][0], speed=p.get('speed', [0])[0]*k, up=up, spread=(p.get('declination') or [0])[0], pull=(p.get('pull') or [0])[0]*k, size=p['size'][0]*k, most=p.get('max', 100), kind='sap' if r.get('tint') == 'sap' else kind))
    return out


def slow(s, k):
    """A level sheet that is not plain water: sap, which creeps, or water that rises and drains."""
    P = _arr(s['outline']); c = P.mean(0); T = np.r_[0, .35, .7, .86, .93, 1.]; Q = c+(P-c)*T[:, None, None]; Q = np.concatenate([Q, Q[:, :1]], 1); n = Q.shape[:2]; sap = s['type'] == 'sap'; wet = s['kind'] == 'puddle'; tile = .55 if sap else 2. if s['kind'] == 'basin' else 5.; v = (12 if sap else 40 if s['kind'] == 'basin' else 8)/U; z = s['low'] if 'low' in s else s['level']; A = np.interp(T, [0, .7, .93, 1], [1, .85, .3, 0])[:, None]*np.ones(n) if wet else np.ones(n) if not sap else np.interp(T, [0, .7, .93, 1], [1, 1, .55, .0])[:, None]*np.ones(n)
    q = dict(n=list(n), p=np.concatenate([Q, np.full((*n, 1), z)], -1).reshape(-1, 3).round(3).ravel().tolist(), uv=(Q/tile).reshape(-1, 2).round(4).ravel().tolist(), a=A.ravel().round(3).tolist(), v=[1, round(tile/v, 2)], u=[0, 1], look='puddle' if wet else 'sappool' if sap else 'water', order=0, name=f"still {s['kind']} {k}", tile=tile, speed=8., colour=list(COLOUR[s['colour']]) if s.get('colour') in COLOUR else [.40, .52, .44], mid=[round(float(v), 3) for v in s.get('enters', c)], size=float(np.abs(P-c).max()))
    if 'low' in s: q['rise'] = [round(s['high']-s['low'], 3), s['seconds']]
    return q


def drawn(rows, still=()):
    """What the explorer draws of these rows (metres, turns counter-clockwise): dict(sheets=[...], drops=[...]) in the metres of their space."""
    S, D = [slow(s, k) for k, s in enumerate(still) if s.get('type') == 'sap' or 'low' in s or s.get('kind') in ('puddle', 'basin')], []
    for r in rows:
        c, s = math.cos(math.radians(r['turn'])), math.sin(math.radians(r['turn'])); R = _arr([[c, -s, 0], [s, c, 0], [0, 0, 1]]); at = _arr(r['at']); kind = HELD.get(r.get('piece'), {}).get('kind'); falls = kind in ('fall', 'leak', 'spout', 'spray') or not kind
        for q in lattices(r):
            P = q['P']; side = None
            if q['look'] == 'turns': mid = P.mean(1, keepdims=True); side = (P[..., 0]-mid[..., 0]).ravel().round(3).tolist(); P = np.broadcast_to(mid, P.shape)
            P = P @ R.T+at; w = dict(n=list(P.shape[:2]), p=P.reshape(-1, 3).round(3).ravel().tolist(), uv=q['UV'].reshape(-1, 2).round(4).ravel().tolist(), a=q['A'].ravel().round(3).tolist(), v=q['v'], u=q['u'], look=q['look'], order=q['order'], name=q['name'], tile=q['tile'], speed=q['speed'])
            if side: w['side'] = side
            if q.get('size'): w['size'] = round(q['size'], 3); w['mid'] = P.reshape(-1, 3).mean(0)[:2].round(3).tolist()
            if q.get('colour') or r.get('tint'): w['colour'] = q.get('colour') or list(COLOUR[r['tint']])
            if falls and r.get('level') is not None: w['level'] = r['level']
            if r.get('rides'): w['rise'] = r['rides']
            k = next((x.get('stretch') for x in HELD.get(r.get('piece'), {}).get('sheets', []) if q['name'].endswith(':'+x['name'])), None)
            if k: w['stretch'] = [round(max(x[1] for x in k)-1, 4), k[-1][0]]
            S.append(w)
        for d in [dict(d, **({'colour': list(COLOUR[r['tint']])} if r.get('tint') not in (None, 'sap') else {})) for d in drops(r)]: D.append(dict(d, at=(R @ _arr(d['at'])+at).round(3).tolist(), cs=[round(c, 4), round(s, 4)], level=r.get('level')) if r.get('level') is not None else dict(d, at=(R @ _arr(d['at'])+at).round(3).tolist(), cs=[round(c, 4), round(s, 4)]))
        if kind == 'drop ring' and not r.get('rides'): D.append(dict(at=(at+[0, 0, .015]).round(3).tolist(), half=[round(79*r['scale']/U, 3)]*2, pulse=1.667, kind='ring'))
    for e in [e for e in D if e.get('pulse')]:                 # each drop of a drip draws its own ring, where and when it lands
        d = next((d for d in D if d['kind'] == 'drip' and math.dist(d['at'][:2], e['at'][:2]) < .3 and 0 < d['at'][2]-e['at'][2] < d['speed']*d['life']+.5*d['pull']*d['life']**2), None)
        if d: e['drip'] = {k: d[k] for k in ('at', 'half', 'round', 'rate', 'life', 'pull', 'most', 'cs', 'speed', 'kind')}
    for q in [q for q in still if 'low' in q]:                 # what falls into water that rises ends at its level of the moment
        P = _arr(q['outline']); lo, hi = P.min(0), P.max(0)
        for w in S+D: c = _arr(w['p']).reshape(-1, 3)[-1] if 'p' in w else _arr(w['at']); w.update({'over': [q['low'], round(q['high']-q['low'], 3), q['seconds']]} if 'rise' not in w and not w.get('rides') and (c[:2] > lo-.05).all() and (c[:2] < hi+.05).all() and w.get('kind') != 'ring' else {})
    return dict(sheets=S, drops=D)


# ---- the export -----------------------------------------------------------------------------------------------------------------
def write(draft, rows, anchor, still=()):
    """draft/moving_water.json: rows of the city's metres as the game's units, turns clockwise as the game keeps them. still goes to draft/water.json by your own export."""
    out = [dict(r, at=[round(anchor[i]+r['at'][i]*U, 2) if i < 2 else round((anchor[2] if len(anchor) > 2 else 0)+r['at'][2]*U, 2) for i in range(3)], turn=round(-r['turn'] % 360, 2), **({'level': round((anchor[2] if len(anchor) > 2 else 0)+r['level']*U, 2)} if r.get('level') is not None else {})) for r in rows]; (Path(draft)/'moving_water.json').write_text(json.dumps(dict(units='game', turns='clockwise', rows=out), indent=0)+'\n'); return out


def faults(rows, still=(), where=''):
    """What is wrong with the rows of one space."""
    bad = []; from collections import defaultdict; by = defaultdict(list); [by[r.get('spot')].append(r) for r in rows]
    for r in rows:
        q = HELD.get(r.get('piece')); say = lambda t: bad.append(f"{where}{r.get('spot') or r.get('piece')}: {t}")
        if q is None:
            if not r.get('sheets') and not r.get('model'): say(f"no held piece {r.get('piece')!r}, and no model of its own")
            continue
        if q.get('shut'): say(f"{r['piece']} may not be placed: {q['shut']}")
        a, b = q['scaled'][::4] if q.get('scaled') else (.1, 10)
        if not a*.95 <= r['scale'] <= b*1.05: say(f"{r['piece']} at scale {r['scale']}: the game places it from {a} to {b}")
        if q['kind'] in ('ring', 'foam', 'line', 'boil') and abs(r.get('lean', 0)) > 2: say(f"{r['piece']} leans: foam lies level")
    for n, R in by.items():
        d = sum(HELD[r['piece']]['draws'] for r in R if r.get('piece') in HELD)
        if d > 60: bad.append(f'{where}{n}: {d} draws, over the 60 of one fall and its surroundings')
    for s in still:
        if s.get('deep_enough') is False: bad.append(f"{where}{s['kind']}: its plane is wet {s['wet']} m down, its floor lies at {s['deep']}")
    return bad


def answer(q):
    """What one row of docs/identities/<lane>/water.json gets: a Spot, or a dict of still water."""
    k, t, b = q['kind'], _arr(q['top']), _arr(q['foot']); drop = float(t[2]-b[2]); deep = q.get('deep') or None; w = q.get('wide')
    if k == 'fall': return fall(drop, max(deep or .3, q.get('basin') or 0), w)
    if k == 'trickle': return leak(min(max(drop, .4), 7.)) if drop > .4 else drip(drop)
    if k == 'drip': return drip(drop, bool(deep), max(.3, w or .3), slow=(w or 1) < .1)
    if k == 'spout': return spout(max(drop, .3), deep)
    if k == 'pool': r = (w or 1)/2; return pool([(b[0]+x*r, b[1]+y*r) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], float(t[2]), deep or drop)
    if k == 'flooded': r = (w or 1)/2; return flooded([(b[0]-r, b[1]-r), (b[0]+r, b[1]-r), (b[0]+r, b[1]+r), (b[0]-r, b[1]+r)], float(t[2])-(deep or 1.), float(t[2]))
    from lite import water_own; return water_own.answer(q)


def main():
    if len(sys.argv) < 3: raise SystemExit(__doc__)
    if sys.argv[1] == 'for':
        for q in json.loads(Path(sys.argv[2]).read_text()):
            try: a = answer(q)
            except ValueError as e: print(f"{q['scene']} {q.get('room') or ''} {q['kind']}: {e}"); continue
            if isinstance(a, dict): print(f"{q['scene']} {q.get('room') or ''} {q['kind']}: "+', '.join(f'{k} {v}' for k, v in a.items() if k not in ('outline', 'kind', 'marked'))); continue
            h = {k: v for k, v in a.hole.items() if k != 'keep'}; print(f"{q['scene']} {q.get('room') or ''} {q['kind']}: {a.piece or 'our own, '+a.rows[0]['model']} at {a.scale:.2f}, {a.draws} draws; hole {h}"+''.join('; '+s for s in a.say))
    elif sys.argv[1] == 'check':
        d = Path(sys.argv[2]); bad = []; n = 0; f = d/'moving_water.json'
        if f.is_file(): R = json.loads(f.read_text())['rows']; n += len(R); bad += faults(R, where='outside ')
        for f in sorted(d.glob('rooms/*/room.json')):
            q = json.loads(f.read_text()); R = q.get('moving_water') or []; n += len(R); bad += faults(R, q.get('still_water') or [], f.parent.name+' ')
            if (R or q.get('still_water')) and q.get('water') is None and not any(s.get('marked') for s in q.get('still_water') or []) and any(HELD.get(r.get('piece'), {}).get('kind') == 'fall' for r in R): bad.append(f'{f.parent.name}: a fall and no water marked in the room')
        print('\n'.join(bad)); print(f'{n} rows, {len(bad)} faults'); raise SystemExit(bool(bad))
    else: raise SystemExit(__doc__)


if __name__ == '__main__': main()
