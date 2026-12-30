"""Round towers, inside and out. Inside, a storey is a ring room round a well shaft: the room is 2.9 to 6.3 m from the middle and 4.2 m high, the stair winds round the
shaft's wall and comes to an arch in each storey at the same side (south). Outside, a drum of the same height stacks on another, whole or broken, and may lean. The fort wall
goes by bays of 4.2 m like all the rest."""
import math
import numpy as np
from looks import BAY, B, F, I, W                                                  # noqa: F401
from lite import craft, hollow, weather
from lite.mesh import Mesh, TILE
from vault import block, rnd, STONE_BAR
from drift import stone, heap, TONE, pole
H = BAY; R0, R1, RO = 2.55, 6.3, 7.5                             # the shaft's inner face, the room's outer wall, the tower's outside at its foot
TAU = math.tau
CLIMATE = weather.Climate(damp=1.5, foot=1.5, green=.55, runs=.65, moss=.35, dust=0., bleach=.10, depth=1.5); KINDS = dict(iwstone='stone', iwbrick='stone', iwwood='wood', iwmetal='metal')


def weathered(m, foot=-9., sills=()):
    """Rain down the wall, green in the wet of it, and the dark line of the damp above `foot`."""
    return weather.apply(m, CLIMATE, KINDS, foot=foot, sills=sills)


def drum_uv(r, a, z, mat='iwstone', whole=None): n = whole or max(1, round(TAU*r/BAY)); return np.stack(np.broadcast_arrays(a/TAU*n, z/BAY), -1)


def ringwall(m, r, z0, z1, mat, inward, a0=0., a1=TAU, holes=(), n=48, col=1., top=None, r1=None, rows=1, jag=None):
    """A round wall seen from inside or out. holes: (middle angle, half width in metres, foot, head) left open, squared. top(a): its uneven crown."""
    r1 = r if r1 is None else r1; cuts = sorted({a0, a1, *np.linspace(a0, a1, max(2, int(n*(a1-a0)/TAU))+1), *[q for a, w, *_ in holes for q in (a-w/r, a+w/r) if a0 < q < a1]}); per = max(1, round(TAU*r/BAY))
    def strip(p, q, lo, hi):
        if max(np.max(hi)-np.min(lo), 0) < .01: return
        for k in range(rows):
            f = lambda e: np.asarray(lo)+(np.asarray(hi)-np.asarray(lo))*e/rows; z = [f(k)[0], f(k)[1], f(k+1)[1], f(k+1)[0]]; P = []
            for a, zz in zip((p, q, q, p), z): rr = r+(r1-r)*(zz-z0)/max(z1-z0, 1e-6); P.append((rr*math.cos(a), rr*math.sin(a), zz))
            U = [(a/TAU*per, zz/BAY) for a, zz in zip((p, q, q, p), z)]; N = [(math.cos(a), math.sin(a), 0) for a in (p, q, q, p)]
            if inward: P, U, N = P[::-1], U[::-1], [(-x, -y, 0) for x, y, _ in N][::-1]
            m.quad(mat, *P, U, col, N)
    for p, q in zip(cuts, cuts[1:]):
        if q-p < 1e-5: continue
        mid = (p+q)/2; t = (z1, z1) if top is None else (top(p), top(q)); h = next((o for o in holes if abs((mid-o[0]+math.pi) % TAU-math.pi) < o[1]/r), None)
        if h: strip(p, q, (z0, z0), (h[2], h[2])); strip(p, q, (h[3], h[3]), t)
        else: strip(p, q, (z0, z0), t)
    return cuts


def polar(a, r, z): return np.array([r*math.cos(a), r*math.sin(a), z])


def reveal(m, a, w, foot, head, ra, rb, mat='iwstone', splay=0., col=.8, back=None):
    """The sides of an opening through a round wall from radius ra to rb. back: a sheet at the far end (glass or night)."""
    d = polar(a, 1, 0); t = np.array([-d[1], d[0], 0]); P = lambda s, r, z, sp=0.: d*r+t*s*(w-sp)+[0, 0, z]; s = 1 if rb > ra else -1
    for q in (-1, 1): Q = [P(q, ra, foot), P(q, rb, foot, splay), P(q, rb, head, splay), P(q, ra, head)]; Q = Q if q*s > 0 else Q[::-1]; m.quad(mat, *Q, None, col)
    for z, up in ((foot, 1), (head, -1)): Q = [P(-1, ra, z), P(1, ra, z), P(1, rb, z, splay), P(-1, rb, z, splay)]; n = np.cross(Q[1]-Q[0], Q[3]-Q[0]); Q = Q if n[2]*up > 0 else Q[::-1]; m.quad(mat, *Q, None, col*(1.1 if up > 0 else .7))
    if back: Q = [P(-1, rb, foot, splay), P(1, rb, foot, splay), P(1, rb, head, splay), P(-1, rb, head, splay)]; n = np.cross(Q[1]-Q[0], Q[3]-Q[0]); Q = Q if (n @ d)*s < 0 else Q[::-1]; m.quad(back, *Q, [(0, 0), (1, 0), (1, 1), (0, 1)], 1.)


SOUTH = -math.pi/2


def storey(seed=0, slits=(0.35, 1.55, 2.75), hearth=None, broken=None, timber=True, door=None, mat='iwbrick'):
    """A ring room: outer wall with slits, the shaft's wall with its arch to the south, flags or boards under foot, beams that run out from the shaft like spokes. broken: the angle where the outer wall has burst and the mud stands in."""
    m = Mesh(); g = rnd(seed, 21); z1 = H-.34; ho = [(a, .20, 1.25, 2.35) for a in slits]
    if door is not None: ho.append((door, .62, 0., 2.12))
    if hearth is not None: ho.append((hearth, .85, 0., 1.45))
    if broken is not None: ho.append((broken, 1.25, .0, 2.5))
    ringwall(m, R1, .50, z1, mat, True, holes=ho, n=40); ringwall(m, R1-.07, 0, .50, 'iwstone', True, holes=[h for h in ho if h[2] < .5], n=40, col=.85)
    n = 44
    for i in range(n):                                                 # the top of the stone foot
        a, b = TAU*i/n, TAU*(i+1)/n
        if any(abs(((a+b)/2-h[0]+math.pi) % TAU-math.pi) < h[1]/R1 for h in ho if h[2] < .5): continue
        m.quad('iwstone', polar(a, R1-.07, .50), polar(a, R1+.01, .50), polar(b, R1+.01, .50), polar(b, R1-.07, .50), None, 1.05)
    for a in slits: reveal(m, a, .20, 1.25, 2.35, R1, R1+.95, 'iwstone', .11, .9, 'iwglass')
    if door is not None: reveal(m, door, .62, 0, 2.12, R1-.07, R1+.30)
    if hearth is not None:
        reveal(m, hearth, .85, 0, 1.45, R1-.07, R1+.62, 'iwbrick', .12, .42, 'iwbrick'); d = polar(hearth, 1, 0); y = math.atan2(d[1], d[0])-math.pi/2
        for s in (-1, 1): t = np.array([-d[1], d[0], 0]); block(m, d*(R1-.22)+t*s*1.02, (.34, .46, 1.30), yaw=y, seed=seed+s, arris=.03)
        block(m, d*(R1-.26)+[0, 0, 1.30], (2.62, .60, .30), yaw=y, seed=seed+3, arris=.04, skip=''); block(m, d*(R1-.30), (2.3, .85, .10), yaw=y, seed=seed+4)
        t = np.array([-d[1], d[0], 0]); H_ = np.linspace(0, 1, 6); wd = 1.12-.62*H_**.7; fr = .56-.46*H_**.8; Z_ = 1.60+(z1-1.60)*H_                      # the hood: brick, drawn in as it climbs to the beams
        fr_ = np.array([[d*(R1-f)+t*w*q+[0, 0, z] for q in (-1, -.33, .33, 1)] for w, f, z in zip(wd, fr, Z_)]); uv = np.array([[(w*q/BAY, z/BAY) for q in (-1, -.33, .33, 1)] for w, f, z in zip(wd, fr, Z_)]); soot = np.clip(.50+.10*np.abs(np.linspace(-1, 1, 4))[None]+.07*H_[:, None], 0, 1)
        face_ = fr_ if np.cross(fr_[0, 1]-fr_[0, 0], fr_[1, 0]-fr_[0, 0]) @ d < 0 else fr_[:, ::-1]; uv_ = uv if face_ is fr_ else uv[:, ::-1]; n_ = -d+np.array([0, 0, .18]); n_ /= np.linalg.norm(n_)
        for i in range(5):
            for j in range(3):
                A_, B_, C_, D_ = face_[i, j], face_[i, j+1], face_[i+1, j+1], face_[i+1, j]
                for T3, U3 in (((A_, B_, C_), (uv_[i, j], uv_[i, j+1], uv_[i+1, j+1])), ((A_, C_, D_), (uv_[i, j], uv_[i+1, j+1], uv_[i+1, j]))): m._put('iwbrick', np.array([T3]), np.array([U3]), np.full((1, 3, 3), float(soot[i, j])), np.array([[n_]*3]))
            for q, j in ((-1, 0), (1, 3)): facing(m, 'iwbrick', [fr_[i, j], fr_[i+1, j], d*(R1+.05)+t*wd[i+1]*q+[0, 0, Z_[i+1]], d*(R1+.05)+t*wd[i]*q+[0, 0, Z_[i]]], t*q, [(0, Z_[i]/BAY), (0, Z_[i+1]/BAY), (.1, Z_[i+1]/BAY), (.1, Z_[i]/BAY)], .55)
        craft.bent(m, [d*(R1-.05)+t*.72+[0, 0, .2], d*(R1-.05)+t*.72+[0, 0, 1.12], d*(R1-.30)+t*.05+[0, 0, 1.16]], .035, .035, I, 'bar'); craft.chain(m, craft.sag(d*(R1-.30)+t*.05+[0, 0, 1.13], d*(R1-.30)+t*.05+[0, 0, .82], 0, 3), I, 'bar', .05, .007); craft.turned(m, d*(R1-.30)+t*.05+[0, 0, .50], (0, 0, 1), [(0, .05), (.03, .15), (.14, .20), (.24, .185), (.28, .16), (.30, .185)], I, 'plate', 12, .8)
        for x in (-1.02, 1.02): p = d*(R1-.22)+np.array([-d[1], d[0], 0])*x; m.solid(p+[0, 0, .8], (.4, .5, 1.6), y)
    if broken is not None:
        d = polar(broken, 1, 0); c = d*(R1+.2); hollow.skin(m, 'iwearth', lambda P: hollow.ball(P, c+[0, 0, 1.0], (1.75, 1.75, 1.75)), c-[2.2, 2.2, .0], c+[2.2, 2.2, 3.2], .27, .2, .9, seed, tris=700, open_='', tint=None, col=(.75, .70, .62)) if False else None
        k = [polar(broken+q*1.25/R1, R1-.02, z) for q in (-1, 1) for z in (0, 2.5)]; heap(m, d*(R1-.55), (1.5, 1.3, 1.9), 30, seed, mats=('iwstone', 'iwbrick', 'iwstone'), big=.5); face = np.array([[polar(broken+q*1.3/R1, R1+.12+.12*math.sin(9*q+z), z) for q in np.linspace(-1, 1, 7)] for z in np.linspace(0, 2.55, 6)]); m.grid('iwearth', face, np.stack((np.broadcast_to(np.linspace(0, .6, 7), (6, 7)), np.broadcast_to(np.linspace(0, .6, 6)[:, None], (6, 7))), -1), .8)
    ringwall(m, R0+.45, 0, z1, 'iwstone', False, holes=[(SOUTH, .80, 0, 2.15)], n=26); arch(m, SOUTH, .80, 2.15, R0+.45, R0)
    A = np.linspace(0, TAU, 45); Rr = np.array([R0-.02, 3.9, 5.1, R1+.12]); P = np.array([[polar(a, r, 0) for a in A] for r in Rr]); m.grid('iwflag', P[:, ::-1], P[:, ::-1][..., :2]/BAY, .92, False)
    if timber:
        n = 14; P = np.array([[polar(a, r, z1) for a in A] for r in Rr]); m.grid('iwwood', P, np.stack((P[..., 0]/2, P[..., 1]/2), -1), .5, False)
        for i in range(n): a = TAU*(i+.5)/n; craft.member(m, polar(a, R0+.35, z1-.12), polar(a, R1+.1, z1-.12), .20, .24, W, f'beam{i % 2}', seed=i, col=.72)
        for i in range(n): a = TAU*(i+.5)/n; block(m, polar(a, R1-.10, z1-.46), (.26, .30, .20), yaw=a, seed=i, skip='', arris=.03)
    for i in range(24):
        a = TAU*(i+.5)/24
        if any(abs((a-h[0]+math.pi) % TAU-math.pi) < (h[1]+.1)/R1 for h in ho if h[2] < .5 and h[0] == door): continue
        m.solid(polar(a, R1+.15, H/2), (.44, TAU*R1/24+.1, H), a)
    for i in range(12):
        a = TAU*(i+.5)/12
        if abs((a-SOUTH+math.pi) % TAU-math.pi) > .30: m.solid(polar(a, R0+.22, H/2), (.45, TAU*R0/12+.12, H), a)
    for i in range(16): a0, a1 = TAU*i/16, TAU*(i+1)/16; m.hull([polar(a, r, z) for a in (a0, a1) for r in (R0, R1+.1) for z in (-.3, 0)])
    return m


def facing(m, mat, Q, way, uv=None, col=1.):
    """A flat face turned to look along `way`, however its corners were given."""
    Q = np.asarray(Q, float); n = np.cross(Q[1]-Q[0], Q[2]-Q[0]); f = n @ np.asarray(way, float) < 0; m.poly(mat, Q[::-1] if f else Q, None if uv is None else (uv[::-1] if f else uv), col)


def arch(m, a, w, h, ra, rb, col=.95):
    """A round-headed opening through a round wall with a frame of worked stones on both faces. The wall leaves it square; its head is filled here."""
    reveal(m, a, w, 0, h, ra, rb, 'iwdress', 0, .75); d = polar(a, 1, 0); t = np.array([-d[1], d[0], 0]); g = np.random.default_rng(int(abs(a)*50)); s = h-w; T = np.linspace(0, math.pi, 10); P = lambda x, r, z: d*math.sqrt(max(r*r-x*x, .01))+t*x+[0, 0, z]                # it follows the round of the wall
    for x0, x1, z0, z1 in ((-w, -w-.24, .0, s*.34), (-w, -w-.17, s*.34, s*.70), (-w, -w-.24, s*.70, s)): pass
    for r, f in ((ra, 1), (rb, -1)):
        for q in (-1, 1): C = [(q*w, h+.01)]+[(q*w*math.cos(v), s+w*math.sin(v)) for v in np.linspace(0, math.pi/2, 6)]; facing(m, 'iwdress', [P(x, r+.012*f, z) for x, z in C], d*f, None, .72)
        for q in (-1, 1):
            z = 0.
            for j in range(4): hh = s/4; b = .25 if j % 2 == 0 else .17; block(m, P(q*(w+b/2), r-.02*f, z), (b, .22+.02*(j % 2), hh-.006), yaw=a-math.pi/2+math.asin(q*(w+b/2)/r), seed=int(9*q+j+r), arris=.022, skip='b', col=col*g.uniform(.86, 1.08)); z += hh
        for v0, v1 in zip(T, T[1:]):
            k = g.uniform(.72, 1.12)*col; o = .24+g.uniform(-.02, .03); y = r+f*(.09+g.uniform(0, .015)); e = .005; R = lambda v, c, yy: P(c*math.cos(v), yy, s+c*math.sin(v)); A, B_, C, D = R(v0+e, w, y), R(v0+e, w+o, y), R(v1-e, w+o, y), R(v1-e, w, y); facing(m, 'iwdress', [A, B_, C, D], d*f, None, k); mid = (v0+v1)/2; up = t*math.cos(mid)+np.array([0, 0, math.sin(mid)])
            facing(m, 'iwdress', [R(v0, w, r+.05*f), R(v0, w+o-.02, r+.05*f), R(v1, w+o-.02, r+.05*f), R(v1, w, r+.05*f)], d*f, None, .26)          # mortar
            facing(m, 'iwdress', [B_, C, R(v1-e, w+o, r-.05*f), R(v0+e, w+o, r-.05*f)], up, None, k*.9); facing(m, 'iwdress', [A, D, R(v1-e, w, r-.12*f), R(v0+e, w, r-.12*f)], -up, None, k*.75)
    for v0, v1 in zip(T, T[1:]): mid = (v0+v1)/2; facing(m, 'iwdress', [P(w*math.cos(v0), ra, s+w*math.sin(v0)), P(w*math.cos(v1), ra, s+w*math.sin(v1)), P(w*math.cos(v1), rb, s+w*math.sin(v1)), P(w*math.cos(v0), rb, s+w*math.sin(v0))], -(t*math.cos(mid)+np.array([0, 0, math.sin(mid)])), None, .62)


def _square(m, a, w, h, ra, rb, col=.95):
    reveal(m, a, w, 0, h, ra, rb, 'iwstone', 0, .75); d = polar(a, 1, 0); t = np.array([-d[1], d[0], 0]); y = a-math.pi/2
    for r, f in ((ra+.02, 1), (rb-.02, -1)):
        for s in (-1, 1): block(m, d*(r-.03*f)+t*s*(w+.12), (.26, .16, h), yaw=y, seed=int(9*s+r), arris=.02, skip='b'); block(m, d*(r-.03*f)+t*s*(w+.12)+[0, 0, 0], (.32, .20, .22), yaw=y, seed=3, arris=.02)
        for i in range(5): x = (i-2)*.46*(w/.8); block(m, d*(r-.03*f)+t*x+[0, 0, h+.0+.0*abs(i-2)], (.45*(w/.8), .17, .34 if i != 2 else .42), yaw=y, seed=i, arris=.02, skip='')


def shaft(seed=0, stair=True, slip=None):
    """One storey of the well shaft: its round wall, open to the south where the storey's arch is, and a full turn of stair that starts at that arch at z = 0 and comes to it again 4.2 m up. slip: the numbers of treads that have fallen."""
    m = Mesh(); g = rnd(seed, 22); ringwall(m, R0, 0, H, 'iwstone', True, holes=[(SOUTH, .80, 0, 2.15)], n=30, col=.86, rows=1); n = 20; wide = 1.05; land = .30
    for i in range(10):
        a = TAU*(i+.5)/10
        if abs((a-SOUTH+math.pi) % TAU-math.pi) > .33: m.solid(polar(a, R0+.2, H/2), (.42, TAU*R0/10+.1, H), a)
    if not stair: return m
    ts = np.linspace(SOUTH+land, SOUTH+TAU-land, n+1)
    def slab(a0, a1, z, th, seed, col=1.):
        k = max(2, int((a1-a0)/.16)+1); A = np.linspace(a0, a1, k); ri, ro = R0-wide, R0+.02; T = np.array([[polar(a, r, z-(.015*math.sin((r-ri)/(ro-ri)*math.pi))) for a in A] for r in (ri, (ri+ro)/2, ro)]); m.grid('iwdress', T[:, ::-1], T[:, ::-1][..., :2]/BAY+g.uniform(0, 1, 2), col, False)
        for a, b in zip(A, A[1:]): m.quad('iwdress', polar(b, ri, z-th), polar(a, ri, z-th), polar(a, ri, z), polar(b, ri, z), None, col*.85) if 0 else m.quad('iwdress', polar(a, ri, z-th), polar(a, ri, z), polar(b, ri, z), polar(b, ri, z-th), None, col*.85); m.quad('iwdress', polar(a, ri, z-th), polar(b, ri, z-th), polar(b, ro, z-th), polar(a, ro, z-th), None, col*.55)
        for a, f in ((a0, 1), (a1, -1)): Q = [polar(a, ri, z-th), polar(a, ro, z-th), polar(a, ro, z), polar(a, ri, z)]; m.quad('iwdress', *(Q if f > 0 else Q[::-1]), None, col*.8)
        m.hull([polar(a, r, zz) for a in (a0, (a0+a1)/2, a1) for r in (ri, ro) for zz in (z-th, z)])
    slab(SOUTH-land, SOUTH+land, 0, .26, 0)
    for i in range(n):
        if slip and i in slip: continue
        slab(ts[i]-.02, ts[i+1]+.05, H*(i+1)/(n+1), .24, i, g.uniform(.82, 1.05))
    q = lambda a, z: polar(a, R0-wide+.07, z); bar = lambda a, b, w=.03: m.beam('iwmetal', a, b, w, w, uvrow=(I.v('bar', 0), I.v('bar', 1)), ends=True)
    whole = [i for i in range(n) if not (slip and i in slip)]; runs = []
    for i in whole: runs[-1].append(i) if runs and runs[-1][-1] == i-1 else runs.append([i])
    for run_ in runs:                                                  # a rail from post to post, bent to the round, with a post at each end of it
        T_ = [(ts[i]+.10, H*(i+1)/(n+1)) for i in run_]; [bar(q(a, z-.02), q(a, z+.98), .034) for k_, (a, z) in enumerate(T_) if k_ % 2 == 0 or k_ == len(T_)-1]
        for (a, z), (b, y) in zip(T_, T_[1:]): c_ = (a+b)/2; [bar(q(a, z+h_), q(c_, (z+y)/2+h_), w_) or bar(q(c_, (z+y)/2+h_), q(b, y+h_), w_) for h_, w_ in ((.97, .038), (.50, .022))]
    for i in whole: a_ = (ts[i]+ts[i+1])/2; craft.member(m, polar(a_, R0+.05, H*(i+1)/(n+1)-.62), polar(a_, R0-wide+.16, H*(i+1)/(n+1)-.27), .15, .16, STONE_BAR, 'one', 'one', arris=.03)          # a corbel under each
    return m


def wellhead(seed=0):
    """The old well's kerb: a ring of worn stones with a frame over it."""
    m = Mesh(); n = 11
    for i in range(n): a = TAU*i/n; block(m, polar(a, 1.02, 0), (.42, .56, .62+.03*(i % 3)), yaw=a, seed=i, arris=.05, jag=.015); m.solid(polar(a, 1.02, .31), (.42, .6, .62), a)
    for s in (-1, 1): craft.member(m, (s*1.12, 0, .4), (s*1.05, 0, 2.3), .15, .15, W, 'beam0', col=.7)
    craft.member(m, (-1.3, 0, 2.36), (1.3, 0, 2.36), .17, .17, W, 'beam1', col=.7); craft.rope(m, [(.1, 0, 2.3), (.1, .02, .9)], .016, F); return m


def drum(seed=0, slits=3, crown=None, low=None, band=True, taper=.985, door=None, r=RO, foot=-9., split=None, string=True, high=H, sill=0., cornice=None, proud=40, cracks=3):
    """One storey of a tower from outside, 4.2 m high, laid in grey stone with a band of brick. crown: 'battled' ends it with a walk and merlons, 'broken' with a torn edge; None takes another drum. split: (angle, half its width in metres at the foot, the same at the head), a rent from top to bottom. foot: the height of the ground or the water on it. cornice: two courses of single stones stand out at its head. proud: how many stones of its face have crept out of line."""
    m = Mesh(); g = rnd(seed, 23); r1 = r*taper; z1 = high; ph = g.uniform(0, 6.3, 3)
    tear = (lambda a: 3.3+1.0*math.sin(a+ph[0])+.55*math.sin(3*a+ph[1])+.28*math.sin(7*a+ph[2])) if crown == 'broken' else None; k = 60 if tear else 44
    if low is not None and tear:                                        # torn down on the side `low`: a horn of wall stands on either hand of the gap, and the back is lower again
        k = 84; away = lambda a: abs((a-low+math.pi) % TAU-math.pi); tear = lambda a: high*float(np.interp(away(a), (0, .30, .62, .95, 1.7, 2.3, math.pi), (.30, .38, .82, 1.02, .98, .74, .62)))+.32*math.sin(5*a+ph[1])+.24*math.sin(11*a+ph[2])
    if split:                                                           # the rent runs to a point: under it the wall stands, beside it the stones end in steps
        whole, (sa, w0, w1) = tear or (lambda a: 9.), split; off = lambda a: abs((a-sa+math.pi) % TAU-math.pi)*r; k = 84; tear = lambda a: min(whole(a), (off(a)-w0+.30*math.sin(9*a+ph[1])+.16*math.sin(23*a))/max(w1-w0, .05)*z1 if w1 > w0 else (9. if off(a) > w0+.35*math.sin(9*a+ph[1]) else -.2))
    ho = [(TAU*i/max(1, slits)+ph[0], .13, 1.5, 2.75) for i in range(slits)]+([(door, .62, sill, sill+2.15)] if door is not None else [])
    ho = [h for h in ho if not tear or tear(h[0]) > 3.0]
    top = (lambda a: max(0., round(min(z1, tear(a))/.35)*.35+(.05*math.sin(23*a) if tear(a) < z1 else 0))) if tear else None; lo, hi = (2.95, 3.32) if band else (z1, z1)
    f = lambda z: r+(r1-r)*z/z1
    ringwall(m, r, 0, z1, 'iwstone', False, holes=ho, n=k, top=top, r1=r1)
    if band: b = [(a, w, q, h) for a, w, q, h in ho if h > lo]; ringwall(m, f(lo)+.035, lo, hi, 'iwbrick', False, n=k, holes=b, top=(lambda a: min(hi, max(lo, top(a)-.05))) if tear else None); A = np.linspace(0, TAU, k+1); [m.grid('iwbrick', np.array([[polar(a, rr, z) for a in A] for rr in q]), np.zeros((2, k+1, 2))+[0, .1], .7, False) for z, q in ((hi, (f(hi)+.035, f(hi)-.02)), (lo, (f(lo)-.02, f(lo)+.035)))] if not tear else None
    if string and not tear:                                             # a course that stands out at the foot: the shadow under it tells one drum from the next
        A = np.linspace(0, TAU, k+1); ringwall(m, r+.13, .02, .26, 'iwstone', False, n=k, col=1.04); [m.grid('iwstone', np.array([[polar(a, q, z) for a in A] for q, z in e]), np.stack((np.broadcast_to(A*r/BAY, (2, k+1)), np.broadcast_to([[0], [.06]], (2, k+1))), -1), c, False) for e, c in ((((r+.13, .26), (r-.03, .38)), 1.08), (((r-.03, -.06), (r+.13, .02)), .55))]
    for a, w, q, h in ho: reveal(m, a, w, q, h, f(q)+.02, f(q)-.75, 'iwstone', 0, .55); m.quad('iwearth', *[polar(a, f(q)-.7, q)+np.array([-math.sin(a), math.cos(a), 0])*s*(w+.02)+[0, 0, z] for s, z in ((-1, 0), (1, 0), (1, h-q), (-1, h-q))], None, .05)
    for a, w, q, h in ho:                                              # a frame of larger stones to each slit
        t = np.array([-math.sin(a), math.cos(a), 0]); block(m, polar(a, f(q)-.06, h), (w*2+.44, .26, .24), yaw=a-math.pi/2, seed=1, skip='', arris=.02); block(m, polar(a, f(q)-.04, q-.16), (w*2+.40, .30, .16), yaw=a-math.pi/2, seed=2, skip='', arris=.02)
        for s in (-1, 1):
            for j in range(3): d = (h-q)/3; block(m, polar(a, f(q)-.08, q+j*d)+t*s*(w+.12+.04*(j % 2)), (.24+.08*(j % 2), .24, d-.01), yaw=a-math.pi/2, seed=j, arris=.02, skip='b')
    if tear:                                                            # the wall's own thickness, broken in steps, and what still lies on it
        A = np.linspace(0, TAU, k+1); th = 1.15; T = np.array([[polar(a, f(3)-q*th, min(top(a), z1)-.02-.25*abs(q-.4)*(1+math.sin(13*a+9*q))) for a in A] for q in (0, .3, .65, 1.)]); m.grid('iwstone', T, T[..., :2]/BAY*1.3, .75, False); ringwall(m, f(3)-th, 0, z1, 'iwbrick', True, n=k, top=lambda a: min(top(a), z1)-.18, col=.7)
        for i in range(34):
            a = g.uniform(0, TAU)
            if tear(a) > .3: stone(m, polar(a, f(3)-g.uniform(.15, th-.1), min(top(a), z1)+.05), (g.uniform(.3, .62), .34, .26), seed*50+i, flat=True, jag=.07)
    clear = lambda a, z, w=.5: all(abs((a-q[0]+math.pi) % TAU-math.pi)*r > q[1]+w or not q[2]-.4 < z < q[3]+.5 for q in ho) and (not tear or z+.35 < top(a))
    for i in range(proud):                                              # stones that have crept out of the face, on the beds of the painted courses
        a, z, w, h = g.uniform(0, TAU), g.uniform(.45, z1-.75), g.uniform(.40, .85), g.uniform(.22, .38)
        if clear(a, z, w/2+.3): block(m, polar(a, f(z)-.10+g.uniform(0, .05), z), (w, .30, h), yaw=a-math.pi/2, seed=int(g.integers(999)), skip='', jag=.02, arris=.045, col=g.uniform(.72, 1.08)*np.array([1., .985, .95]))
    for i in range(cracks):                                             # a settling wall opens along its joints: down a stone, along a stone, down again
        a, z = g.uniform(0, TAU), z1*g.uniform(.72, .98); w = g.uniform(.05, .10); e = lambda q, h: polar(q, f(h)+.012, h)
        while z > z1*.12 and clear(a, z, .3):
            h = g.uniform(.25, .42); b = a+g.uniform(-.42, .42)/r; q = w*g.uniform(.6, 1.3)/r; m.quad('iwearth', e(a-q/2, z-h), e(a+q/2, z-h), e(a+q*.6, z), e(a-q*.6, z), None, .06); lo_, hi_ = sorted((a, b)); m.quad('iwearth', e(lo_-q/2, z-h-w*.6), e(hi_+q/2, z-h-w*.6), e(hi_+q/2, z-h+w*.3), e(lo_-q/2, z-h+w*.3), None, .06); a, z, w = b, z-h, w*.90
        for _ in range(3): aa = a+g.uniform(-.6, .6)/r; zz = z+g.uniform(.3, 1.6); ww = g.uniform(.3, .55); clear(aa, zz, .5) and m.quad('iwearth', *[polar(aa+s_*ww/2/r, f(zz)+.010, zz+t_) for s_, t_ in ((-1, 0), (1, 0), (1, .28), (-1, .28))], None, .10)
    if (cornice or cornice is None and crown is None and not split) and not tear:
        for z, out, hh, n in ((z1-.62, .10, .26, 34), (z1-.36, .24, .34, 30)):
            for i in range(n):
                a = TAU*(i+.5*(n == 30))/n+g.uniform(-.01, .01)
                if g.random() < .07: continue                           # one has dropped into the water
                block(m, polar(a, r1-.16+out/2+g.uniform(-.02, .03), z+g.uniform(-.012, .012)), (TAU*(r1+out)/n*g.uniform(.90, .985), .40+out, hh), yaw=a-math.pi/2, seed=int(g.integers(999)), skip='', arris=.05, jag=.012, col=g.uniform(.78, 1.10)*np.array([1., .985, .95]))
    if crown == 'battled':
        for i in range(22):                                             # corbels, a walk on them, merlons with gaps where some have gone
            a = TAU*i/22; block(m, polar(a, r1+.14, z1-.46), (.24, .62, .44), yaw=a-math.pi/2, seed=i % 5, skip='', arris=.06)
        ringwall(m, r1+.42, z1, z1+.62, 'iwstone', False, n=k); A = np.linspace(0, TAU, k+1); gone = set(g.choice(11, 3, replace=False))
        for z, q, up in ((z1, (r1-.02, r1+.42), 0), (z1+.62, (r1-.02, r1+.42), 1), (z1+.0, (r1-1.8, r1-.02), 1)): P = np.array([[polar(a, rr, z) for a in A] for rr in q]); m.grid('iwstone' if z > z1 or not up else 'iwflag', P[:, ::-1] if up else P, (P[:, ::-1] if up else P)[..., :2]/BAY, .95, False)
        ringwall(m, r1-.02, z1, z1+.62, 'iwstone', True, n=k)
        for i in range(11):
            a = TAU*(i+.5)/11
            if i in gone: block(m, polar(a, r1+.20, z1+.62), (.9, .44, .24), yaw=a-math.pi/2, seed=i, skip='', jag=.09, arris=.05); continue
            block(m, polar(a, r1+.20, z1+.62), (1.5, .46, .78), yaw=a-math.pi/2, seed=i, skip='b', jag=.02, arris=.04); block(m, polar(a, r1+.20, z1+1.40), (1.62, .56, .12), yaw=a-math.pi/2, seed=i+1, skip='', arris=.04)
    for i in range(16):
        a = TAU*(i+.5)/16; hh = 2.2 if tear else z1
        if door is None or abs((a-door+math.pi) % TAU-math.pi) > .2: m.solid(polar(a, r-.5, hh/2), (1.1, TAU*r/16+.1, hh), a)
        elif sill: m.solid(polar(a, r-.5, sill/2), (1.1, TAU*r/16+.1, sill), a)
    return weathered(m, foot)


def gallery(r, a0, a1, wide=1.25, seed=0, hoist_=None, rail=True, rope=6.):
    """A plank walk hung on a round wall of radius r from angle a0 to a1, on struts let into the stone. hoist_: the angle of an arm with a wheel, a rope and a basket."""
    from lite import cover, hoist
    m = Mesh(); g = rnd(seed, 26); n = max(2, round((a1-a0)*r/1.5)); A = np.linspace(a0, a1, n+1)
    for i, a in enumerate(A):
        craft.member(m, polar(a, r-.3, -.16), polar(a, r+wide+.12, -.16), .15, .18, W, 'beam0', seed=i, col=.7); craft.member(m, polar(a, r-.05, -1.25), polar(a, r+wide-.12, -.22), .13, .13, W, 'beam1', seed=i, col=.66)
        if rail: pole(m, polar(a, r+wide+.02, -.3), polar(a+g.uniform(-.01, .01), r+wide+.04, 1.02), .055, W, col=.75, seed=i)
    for a, b in zip(A, A[1:]):
        for k in range(4): q = r+.12+(k+.5)*wide/4; craft.member(m, polar(a-.03, q, -.03+g.uniform(0, .02)), polar(b+.03, q, -.03+g.uniform(0, .02)), wide/4-.02, .05, W, f'board{(k+i) % 4}', seed=k+int(a*50), col=g.uniform(.7, 1.05)) if g.random() > .08 else None
        if rail: [craft.member(m, polar(a, r+wide+.03, z), polar(b, r+wide+.03, z+g.uniform(-.05, .05)), .05, .10, W, 'board2', seed=int(a*70), col=g.uniform(.7, 1.)) for z in (.5, .95) if g.random() > .15]
        m.hull([polar(t, q, z) for t in (a, b) for q in (r-.1, r+wide) for z in (-.2, .0)])
    if hoist_ is not None:
        e = polar(hoist_, r+wide+1.3, 2.35); craft.member(m, polar(hoist_, r-.4, 2.2), e, .20, .22, W, 'beam0', col=.7); craft.member(m, polar(hoist_, r-.05, .9), polar(hoist_, r+wide+.2, 2.2), .14, .14, W, 'beam1', col=.7); t = np.array([-math.sin(hoist_), math.cos(hoist_), 0]); c = polar(hoist_, r+wide+1.1, 2.05); hoist.sheave(m, c, t, .17, .08, I, 'bar'); f = c-[0, 0, rope]; craft.rope(m, [c, f], .02, F); craft.turned(m, f-[0, 0, .75], (0, 0, 1), [(0, .22), (.05, .30), (.45, .36), (.5, .34)], W, 'beam1', 10, .8); [craft.rope(m, [f, f+[.32*math.cos(q), .32*math.sin(q), -.28]], .010, F) for q in (.5, 2.6, 4.7)]
    return m


def lean(back, side):
    a, b = math.radians(back), math.radians(side); return np.array([[math.cos(b), 0, math.sin(b)], [0, 1, 0], [-math.sin(b), 0, math.cos(b)]]) @ np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])


def tilt(m, back, side=0., sink=0.):
    """The whole of a mesh leaned: degrees toward the south and toward the east. The piece is made leaning, for a game's towers cannot be made of straight ones with a crack between."""
    R = lean(back, side); q = Mesh()
    for mat, rows in m.parts.items():
        for P, U, C, N in rows: q._put(mat, P @ R.T-[0, 0, sink], U, C, N @ R.T)
    for x, y, z, w, d, h, t in m.boxes: c, s = math.cos(t), math.sin(t); q.hull([R @ np.array([x+i*w/2*c-j*d/2*s, y+i*w/2*s+j*d/2*c, z+k*h/2])-[0, 0, sink] for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)])
    for h in m.hulls: q.hull(np.asarray(h) @ R.T-[0, 0, sink])
    return q


def leaning_leaf(back=6, side=11, turn=0., w=1.18, h=2.10):
    """An oak door that leans with the drum it hangs in; `turn` is its drum's own. Hung at the origin."""
    from vault import leaf_wood
    m = Mesh(); m.add(leaf_wood(w, h, .2), (0, 0, 0), turn); return tilt(m, back, side)


def stack(tilts=((3, -8), (6, 11), (-4, -10)), seed=0, crown='broken', sink=1.4, door=1, radii=(7.5, 6.1, 5.9), off=((0, 0), (1.1, .9), (-.7, .3)), high=5.3):
    """Drums one on another, each leaning its own way: degrees south and east for each, the lowest first; `off`: how far each stands from the middle of the one below. Mud and grass lie on the ledge that is left."""
    m = Mesh(); z = -sink; x = y = 0.; m.ledges = []
    for i, (a, b) in enumerate(tilts):
        last = i == len(tilts)-1; r = radii[i]; dr = tilt(drum(seed+i, 6, crown if last else None, r=r, band=False, cornice=not last, proud=90, cracks=5, door=SOUTH-.3 if door == i else None, foot=sink if i == 0 else -9., high=high, sill=1.65 if door == i else 0., **({'low': SOUTH-.25} if last and crown == 'broken' else {})), a, b); m.add(dr, (x, y, z)); R = lean(a, b)
        if i: k_ = Mesh(); ringwall(k_, r*.965, -1.9, .06, 'iwdress', False, n=36, col=.62); m.add(tilt(k_, a, b), (x, y, z))          # what fills the crack behind the wedges
        if door == i: m.door = (R @ polar(SOUTH-.3, r-.12, 1.65)+[x, y, z], R @ polar(SOUTH-.3, 1, 0))
        if last: m.top = (R, np.array([x, y, z]), r); break
        g = np.random.default_rng(seed+i); q = r*.985; N = 28; A = np.linspace(0, TAU, N+1); rings = [(1.004, -.02), (.93, .10), (.80, .22), (.55, .30), (0., .34)]; G = np.array([[R @ polar(t, q*k, high-.05+h+(.09*math.sin(5*t+k*7+seed) if .5 < k < 1 else 0))+[x, y, z] for t in A] for k, h in rings]); m.grid('iwearth', G, G[..., :2]/BAY, np.array([.62, .74, .42]), True)
        for k in range(24):                                              # what the drum above has pushed off its bed
            t = g.uniform(0, TAU); block(m, R @ polar(t, q*g.uniform(.86, .985), high+.02)+[x, y, z], (g.uniform(.4, .9), g.uniform(.35, .55), g.uniform(.2, .42)), yaw=g.uniform(0, 3), seed=k, skip='', jag=.05, arris=.05)
        n2, off_ = tilts[i+1], off[i+1]; c = R @ np.array([off_[0], off_[1], high]); r2 = radii[i+1]; dip = r2*math.sin(math.radians(math.hypot(n2[0]-a, n2[1]-b)))*.62; m.ledges.append((R, np.array([x, y, z]), r, np.array([x+c[0], y+c[1]]), r2)); x, y, z = x+c[0], y+c[1], z+c[2]-dip
        for k in range(30):                                              # wedges and shores in the crack
            t = TAU*k/30+g.uniform(-.05, .05); f = lean(*n2) @ polar(t, r2*1.0, 0)+[x, y, z]; w = R.T @ (f-(m.ledges[-1][1])); gap = w[2]-high
            if .12 < gap < 1.7: block(m, f-[0, 0, gap+.12], (g.uniform(.45, .8), .7, gap+.25), yaw=t-math.pi/2, seed=k, skip='', jag=.04, arris=.05, col=g.uniform(.8, 1.)); m.solid(f-[0, 0, gap/2], (.6, .7, gap), t-math.pi/2)
    return m


def fortwall(seed=0, kind='slits', broken=False, high=5.4, lift=.5):
    """A bay of fort wall, its face at y = 0 toward the south, 1.5 m thick: grey stone, a band of brick, and at the right-hand edge a buttress. kinds: slits, arch (a brick arch down to the water), gate (a stone arch with a portcullis, `lift` metres off the ground), blank."""
    m = Mesh(); g = rnd(seed, 24); L = BAY; h = L/2; k = BAY; ph = g.uniform(0, 6.3, 2); t = lambda x: high if not broken else high-1.2-.8*math.sin(x*1.1+ph[0])-.4*math.sin(x*3.1+ph[1]); xs = np.linspace(h, -h, 13); crown = [(x, round(t(x)/.36)*.36) for x in xs]
    if broken: q = []; [q.extend([(a[0], a[1]), (b[0], a[1])]) if a[1] != b[1] else q.append(a) for a, b in zip(crown, crown[1:])]; crown = q+[crown[-1]]
    w, s, r = dict(arch=(1.25, .35, 1.25), gate=(1.30, 1.5, 1.30)).get(kind, (0, 0, 0)); foot = -1.6
    head = [(w*math.cos(a), s+r*math.sin(a)) for a in np.linspace(0, math.pi, 13)] if w else []
    P = [(-h, foot), *([(-w, foot), *head[::-1], (w, foot)] if w else []), (h, foot), *crown]
    for y, f in ((0, 1), (1.5, -1)): Q = np.array([(x, y, z) for x, z in P]); m.poly('iwstone', Q if f > 0 else Q[::-1], [(x/k+.5, z/k) for x, z in (P if f > 0 else P[::-1])], .96)
    for a, b in zip(crown, crown[1:]): m.quad('iwstone', (a[0], 0, a[1]), (a[0], 1.5, a[1]), (b[0], 1.5, b[1]), (b[0], 0, b[1]), None, .8)
    lo = 3.05; hi = 3.45; top = min(z for _, z in crown)
    if top > hi: block(m, (0, -.02, lo), (L, .16, hi-lo), 'iwbrick', arris=.01, skip='', seed=seed)
    if not broken:
        block(m, (0, .0, high-.55), (L, .28, .16), arris=.03, skip='', seed=1)
        for i in range(5): block(m, (-h+(i+.5)*L/5, -.13, high-.95), (.30, .34, .40), arris=.09, skip='', seed=i)
    if w:
        n = 13; mat = 'iwbrick' if kind == 'arch' else 'iwstone'; a = np.linspace(0, math.pi, n+1); o = .36 if kind == 'arch' else .42
        for i in range(n):
            q = [(w*math.cos(a[i]+.004), s+r*math.sin(a[i]+.004)), ((w+o)*math.cos(a[i]+.004), s+(r+o)*math.sin(a[i]+.004)), ((w+o)*math.cos(a[i+1]-.004), s+(r+o)*math.sin(a[i+1]-.004)), (w*math.cos(a[i+1]-.004), s+r*math.sin(a[i+1]-.004))]; y = -.07-g.uniform(0, .02); c = g.uniform(.84, 1.08); u = i*.17
            m.quad(mat, *[(x, y, z) for x, z in q], [(u, 0), (u+o/k, 0), (u+o/k, .10), (u, .10)] if kind == 'arch' else None, c); m.quad(mat, (q[1][0], y, q[1][1]), (q[1][0], .02, q[1][1]), (q[2][0], .02, q[2][1]), (q[2][0], y, q[2][1]), None, .8*c)
            m.quad(mat, (q[3][0], y, q[3][1]), (q[3][0], 1.5, q[3][1]), (q[0][0], 1.5, q[0][1]), (q[0][0], y, q[0][1]), [(0, u), (.37, u), (.37, u+.1), (0, u+.1)], .6)
        for x, f in ((-w, 1), (w, -1)): Q = [(x, -.03, foot), (x, 1.5, foot), (x, 1.5, s), (x, -.03, s)]; m.quad('iwstone', *(Q if f > 0 else Q[::-1]), None, .62)
        if kind == 'gate': m.add(portcullis(2*w-.06, max(1., s+r+.25-lift)), (0, .55, lift))
        m.solid((-(w+h)/2, .75, high/2-.8), (h-w, 1.5, high+1.6)); m.solid(((w+h)/2, .75, high/2-.8), (h-w, 1.5, high+1.6)); m.solid((0, .75, (s+r+high)/2+.1), (2*w, 1.5, high-s-r))
    else:
        m.solid((0, .75, (top+foot)/2), (L, 1.5, top-foot))
        if kind == 'slits':
            for x in (-1.0, 1.0): m.quad('iwearth', (x-.09, -.012, 1.35), (x+.09, -.012, 1.35), (x+.09, -.012, 2.45), (x-.09, -.012, 2.45), None, .04); [block(m, (x+q*.20, -.01, 1.25), (.22, .12, 1.3), arris=.02, seed=int(3+q), skip='b') for q in (-1, 1)]; block(m, (x, -.01, 2.5), (.70, .14, .22), arris=.02, skip='', seed=5); block(m, (x, -.03, 1.12), (.64, .18, .13), arris=.02, skip='', seed=6)
    return weathered(m, 0.)


def buttress(seed=0, high=4.6, wide=1.0):
    """A leaning buttress for the joint of two bays of fort wall, with two weathered set-offs."""
    m = Mesh(); z = -1.6
    for i, (d, h) in enumerate(((1.25, 3.1), (.92, 1.6), (.60, high-3.1))):
        y = -d/2+.05; block(m, (0, y, z), (wide-.06*i, d+.1, h), 'iwstone', arris=.05, seed=seed+i, jag=.01); z += h
        if i < 2: e = (1.25, .92, .60)[i+1]; m.hull([(x, yy, zz) for x in (-wide/2, wide/2) for yy, zz in ((-d, z), (-e, z), (-e, z+.42))]); w = wide/2-.02; m.quad('iwstone', (-w, -d+.0, z-.02), (w, -d+.0, z-.02), (w, -e-.0, z+.42), (-w, -e, z+.42), None, 1.05); [m.tris('iwstone', [[(s*w, -d, z-.02), (s*w, -e, z-.02), (s*w, -e, z+.42)][::s]], [[(0, 0), (.08, 0), (.08, .1)][::s]], .85) for s in (1, -1)]
        m.solid((0, y, z-h/2), (wide, d+.1, h))
    return weathered(m, 0.)


def portcullis(w=2.4, h=2.7, seed=0, bent=.0):
    """A gate of flat bars that drops in a slot, spiked at its foot."""
    m = Mesh(); v = (I.v('strap', 0), I.v('strap', 1)); n = max(4, round(w/.30)); q = max(3, round(h/.36))
    for i in range(n+1): x = -w/2+w*i/n; m.beam('iwmetal', (x, .012, 0), (x, .012, h), .07, .022, uvrow=v, up=(0, 1, 0)); m.tris('iwmetal', [[(x-.035, .0, 0), (x, .012, -.16), (x+.035, .0, 0)], [(x+.035, .024, 0), (x, .012, -.16), (x-.035, .024, 0)]], [[(0, .9), (.1, .8), (.1, .9)]]*2, 1.)
    for j in range(q): z = .18+(h-.3)*j/(q-1); m.beam('iwmetal', (-w/2, -.012, z), (w/2, -.012, z), .07, .022, uvrow=v, up=(0, 1, 0), ends=True); [craft.pin(m, (-w/2+w*i/n, -.03, z), (-w/2+w*i/n, .03, z), .016, I, 'worn', sides=5) for i in range(0, n+1, 2)]
    m.solid((0, 0, h/2), (w, .1, h)); return m


def roof(w=8.4, d=6., rise=2.6, fallen=.45, seed=0):
    """A hipped slate roof over a range of w by d, its frame bare where the slates have slid. fallen: the share gone, from the east end. Its eaves lie at z = 0."""
    m = Mesh(); g = rnd(seed, 25); h, e = w/2, d/2; rl = max(.4, h-e*.8); k = TILE['iwslate']; rid = [(-rl, 0, rise), (rl, 0, rise)]; ov = .45
    planes = [([(-h-ov, -e-ov, -.35), (h+ov, -e-ov, -.35), rid[1], rid[0]], 0), ([(h+ov, e+ov, -.35), (-h-ov, e+ov, -.35), rid[0], rid[1]], 0), ([(-h-ov, e+ov, -.35), (-h-ov, -e-ov, -.35), rid[0], rid[0]], 0), ([(h+ov, -e-ov, -.35), (h+ov, e+ov, -.35), rid[1], rid[1]], 1)]
    for P, _ in planes:
        P = np.array(P, float); L = np.linalg.norm(P[1]-P[0]); U = np.linalg.norm((P[3]+P[2])/2-(P[0]+P[1])/2); n, q = max(4, round(L/.55)), 7; a = (P[1]-P[0])/L; nn = np.cross(a, (P[3]+P[2])/2-(P[0]+P[1])/2); nn /= np.linalg.norm(nn)
        X = lambda s, t: (P[0]*(1-s)+P[1]*s)*(1-t)+(P[3]*(1-s)+P[2]*s)*t; bare = lambda p: (p[0]/h*.5+.5) > 1-fallen+.20*math.sin(p[1]*1.7+p[2]*2.1+seed)+.08*math.sin(5*p[1]+4*p[0])
        sag = lambda s, t: -.10*math.sin(s*math.pi)*math.sin(t*math.pi)
        for i in range(n):
            for j in range(q):
                c = [(i/n, j/q), ((i+1)/n, j/q), ((i+1)/n, (j+1)/q), (i/n, (j+1)/q)]; mid = X((i+.5)/n, (j+.5)/q)
                if bare(mid): continue
                V = np.array([X(*v)+nn*sag(*v) for v in c]); uv = [((V[r]-P[0]) @ a/k, v[1]*U/k) for r, v in enumerate(c)]; m.quad('iwslate', *(V+nn*.05), uv, g.uniform(.88, 1.04)); m.quad('iwwood', *V[::-1], None, .4)
                for r in range(4):                                       # the edge of the slates shows where they end
                    s, t = ((i+.5)/n, (j-.5)/q) if r == 0 else ((i+1.5)/n, (j+.5)/q) if r == 1 else ((i+.5)/n, (j+1.5)/q) if r == 2 else ((i-.5)/n, (j+.5)/q)
                    if (0 < s < 1 and 0 < t < 1 and bare(X(s, t))) or t < 0: A, B_ = V[r], V[(r+1) % 4]; m.quad('iwslate', A, B_, B_+nn*.05, A+nn*.05, [(0, 0), (.3, 0), (.3, .03), (0, .03)], .6)
        r = max(3, round(L/.95))
        for i in range(r+1):
            s = i/r; a0, b0 = X(s, 0)-nn*.10, X(s, 1)-nn*.10
            if np.linalg.norm(b0-a0) > .5: e1 = 1. if not bare(X(s, .8)) else g.uniform(.5, 1.); craft.member(m, a0, a0+(b0-a0)*e1, .11, .15, W, 'beam0', seed=i, col=.62, up=nn)
        for j in range(1, 6):
            t = j/6; s1 = g.uniform(.8, 1.); craft.member(m, X(0, t)-nn*.01, X(s1, t)-nn*.01, .09, .035, W, 'board1', seed=j, col=.75, up=nn) if np.linalg.norm(X(0, t)-X(1, t)) > .8 else None
    craft.member(m, (-rl, 0, rise-.12), (rl+.3, 0, rise-.12), .12, .26, W, 'beam0', col=.6); [craft.member(m, (x, -e-.1, -.12), (x, e+.1, -.12), .22, .24, W, 'beam1', col=.62) for x in np.linspace(-h+.4, h-.4, 4)]
    [craft.member(m, (x, 0, 0), (x, 0, rise-.2), .18, .18, W, 'beam0', col=.62) for x in (-rl, rl)]; return m
