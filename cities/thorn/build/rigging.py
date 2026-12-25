"""What makes a hull a working vessel: sails sewn from strips, sails rolled on their yards, reed tilts on hoops, a carved stern."""
import math
import numpy as np
import wares
from lite.mesh import Mesh
from lite import craft
from skins import OPEN, cell

SQ = [(0, 0), (1, 0), (1, 1), (0, 1)]; STEP = .66


def plain(i, v, u0=.68):
    """The plain canvas between two sack marks, there and back again, so no mark and no joint shows. i: how many steps along."""
    i, v = np.broadcast_arrays(np.asarray(i), np.asarray(v, float)); return wares.band('sack', u0+STEP*(i % 2), .04+.92*v)


def rope(m, a, b, r=.018, sag=0., n=6, col=1.):
    P = craft.sag(a, b, sag, n) if sag else [a, b]; [wares.pole(m, p, q, r, 'rope', 3, col) for p, q in zip(P, P[1:])]


def lateen(m, a, b, c, belly=.95, wide=.46):
    """A set sail: strips of canvas sewn side by side, each drawn a little at its seams, bellied by the wind it last held; a hem rope all round, two rows of reef ties.
    a: the yard's low end, b: its peak, c: the free corner."""
    a, b, c = (np.asarray(q, float) for q in (a, b, c)); n = max(4, round(np.linalg.norm(c-a)/wide)); T = np.linspace(.03, 1, n+1); out = np.cross(b-a, c-a); out /= np.linalg.norm(out); out *= 1 if out[1] > 0 else -1
    def at(t, v, seam=0.):          # t: from the low end to the free edge; v: from the foot to the yard
        foot, head = a+(c-a)*t, a+(b-a)*t; return foot+(head-foot)*v+[0, 0, .30*math.sin(math.pi*t)*(1-v)]+out*(belly*math.sin(math.pi*min(t, .93)**.8)*math.sin(math.pi*(.08+.84*v))**.8+.045*seam)
    for k, (s, t) in enumerate(zip(T, T[1:])):
        rows = max(1, round(np.linalg.norm((b-c)*t)/STEP)); V = np.linspace(0, 1, rows+1); G = np.array([[at(s+(t-s)*w, v, math.sin(math.pi*w)) for w in (0, .5, 1)] for v in V]); U = plain(np.arange(rows+1)[:, None], np.array([0, .5, 1.])[None], .68 if k % 2 else 1.68); C = np.broadcast_to(np.array([.66, 1., .74])[None]*(.86+.14*((k*7) % 5)/4), G.shape[:2])*(.80+.20*V[:, None])
        m.grid('wares', G, U, C, True, False); m.grid('wares', (G-out*.018)[:, ::2], U[:, ::2], C[:, ::2]*.95, True, True)
    H = [at(1, v) for v in np.linspace(0, 1, 7)]+[at(t, 0) for t in np.linspace(1, .03, 6)]; [wares.pole(m, p, q, .026, 'rope', 3) for p, q in zip(H, H[1:])]
    for v in (.20, .36):
        for t in T[3::2]: q = at(t, v); [wares.pole(m, q+out*g*.02, q+out*g*.05-[0, 0, .34], .009, 'rope', 3, .9) for g in (1,)]
    for t in np.linspace(.06, .98, 9): q = a+(b-a)*t; craft_ring(m, q, b-a, .10, .05)
    return at


def craft_ring(m, c, d, r, w, n=6, k='rope', col=1.):
    """A lashing round a spar at c, along d."""
    d = np.asarray(d, float); d = d/np.linalg.norm(d); s = np.cross(d, [0, 1., 0]); s /= np.linalg.norm(s); t = np.cross(s, d); A = np.linspace(0, math.tau, n+1); G = np.array([[c+d*x+(r+e)*(math.cos(a)*s+math.sin(a)*t) for a in A] for x, e in ((-w, -.45*r), (-w*.8, .004), (w*.8, .004), (w, -.45*r))]); m.grid('wares', G, wares.band(k, A[None]*r, np.array([.1, .2, .8, .9])[:, None]), .95*col, True, True)


def furled(m, A, B, r=.20, bays=7, seed=0):
    """A sail rolled on its yard: it bulges between its ties, is creased along its length and hangs a loose fold where a tie is slack."""
    A, B = np.asarray(A, float), np.asarray(B, float); L = np.linalg.norm(B-A); u = (B-A)/L; side = np.array([0, 1., 0]); down = np.cross(u, side); down *= 1 if down[2] < 0 else -1; g = np.random.default_rng(seed); full = g.uniform(.82, 1.2, bays); S = np.linspace(.05, .95, bays*4+1); n = 9; ang = np.linspace(0, math.tau, n+1); rows = []; tone = []
    for i, s in enumerate(S):
        k = min(i//4, bays-1); w = abs(math.sin(math.pi*i/4)); taper = .55+.45*math.sin(math.pi*s)**.5; R = r*taper*(.52+.62*w**.7*full[k]); c = A+(B-A)*s+down*(R*.72+.05+.09*w*full[k]); cr = 1+.13*np.cos(3*ang+k*1.7)+.07*np.cos(5*ang+i*.8); cr[-1] = cr[0]; rows.append(c+(R*cr)[:, None]*(np.cos(ang)[:, None]*side*1.05+np.sin(ang)[:, None]*down*1.2)); tone.append((.64+.36*w)*(.86+.18*cr-.16*np.sin(ang)))
    G = np.array(rows); m.grid('wares', G, plain(np.arange(len(S))[:, None], np.abs(np.linspace(-1, 1, n+1))[None]), np.array(tone), True, True)
    for e, q in ((0, 1), (-1, -1)): c = G[e][:-1].mean(0); [m.tris('wares', np.array([[G[e][j], G[e][j+1], c][::q]]), np.array([plain([0, 0, 0], [.2, .4, .3])]), .5) for j in range(n)]
    for k in range(bays+1):
        s = S[k*4]; R = r*(.55+.45*math.sin(math.pi*s)**.5)*.52; c = A+(B-A)*s; craft_ring(m, c+down*(R*.72+.02), u, R*1.25+.07, .05, 7)
        if 0 < k < bays: q = c+down*(R*2.3+.06); wares.pole(m, q, q+[.03, .05, -.32-.1*(k % 2)], .013, 'rope', 3)
    for k in g.choice(np.arange(1, bays-1), 2, False):          # loose folds
        s = np.linspace(S[k*4]+.012, S[k*4+4]-.012, 6); top = np.array([A+(B-A)*x+down*(r*1.35) for x in s]); fall = np.array([.05, .26, .36, .30, .40, .06])*g.uniform(.8, 1.2); E = np.stack([top+[0, .03*(-1)**i, 0] if False else top, top+np.outer(fall*.55, [0, 0, -1.])+np.array([[0, .05*math.sin(i*2.1), 0] for i in range(6)]), top+np.outer(fall, [0, 0, -1.])+np.array([[0, .09*math.sin(i*2.1+.4), 0] for i in range(6)])]); U = plain(np.arange(6)[None], np.array([.1, .5, .9])[:, None]); m.grid('wares', E, U, .84, True, False); m.grid('wares', E-[0, .012, 0], U, .66, True, True)


def tilt(m, x0, x1, w, z, side=.75, top=1.95, mats=3):
    """A reed tilt: mats lashed over bent hoops, open at both ends, each mat lapped on the next and a little ragged. w: half its width."""
    A = np.linspace(0, math.pi, 7); arc = np.array([[-w*math.cos(a), side+(top-side)*math.sin(a)**.85] for a in A]); arc = np.r_[[[-w, 0]], arc, [[w, 0]]]; arc[[0, -1], 0] *= .98; run = np.r_[0, np.cumsum(np.hypot(*np.diff(arc, axis=0).T))]; X = np.linspace(x0, x1, mats+1); g = np.random.default_rng(int(abs(x0)*10))
    for k, (a, b) in enumerate(zip(X, X[1:])):
        lift = .035*(k % 2); a, b = a-.10, b+.10; lo = np.array([[g.uniform(.0, .10) for _ in range(3)] for _ in range(2)]); P = np.array([[(x+(.03*math.sin(3*i+k) if j != 1 else 0), y*(1+lift/w), z+h+lift-(.05 if j == 1 and 1 < i < len(arc)-2 else 0)) for i, (y, h) in enumerate(arc)] for j, x in enumerate((a, (a+b)/2, b))]); keep = slice(1, len(arc)-1); P = P[:, keep]; P[:, 0, 2] -= .30+lo[0]; P[:, -1, 2] -= .30+lo[1]
        U = np.stack(np.broadcast_arrays(np.linspace(0, b-a, 3)[:, None]/2, run[keep][None]/2), -1); C = np.array([.72, .86, .98, 1.05, .98, .86, .72])[None]*np.ones((3, 1))*(.9+.1*(k % 2)); m.grid('weave', P, U, C, True, True); m.grid('weave', P-(P-[0, 0, z+.6])*[0, .03, .03], U, .52, True, False)
        for e, s in ((0, -1), (2, 1)): [wares.pole(m, p, q, .028, 'rope', 3, .9) for p, q in zip(P[e], P[e][1:])]
    for x in np.linspace(x0+.05, x1-.05, mats+1):
        H = np.array([(x, y*.965, z+h*.985) for y, h in arc]); [m.beam('wood', p, q, .06, .06, .8) for p, q in zip(H, H[1:])]
    for y, h in ((-w*.98, side), (w*.98, side), (0, top)): m.beam('wood', (x0-.1, y, z+h-.03), (x1+.1, y, z+h-.03), .05, .05, .75)
    for g_ in (-1, 1): m.solid(((x0+x1)/2, g_*w, z+side/2+.1), (x1-x0, .1, side+.2))


def baluster(m, p, h, tall=False):
    m.lathe('wood', p, [(.055, 0), (.030, h*.12), (.062, h*.42), (.028, h*.72), (.05, h)], 5, [.7, .8, 1., .9, .8])


def scroll(m, p, x, r=.24, w=.20, turn=1.):
    """A carved scroll on a post's head, curling over toward x."""
    x = np.asarray(x, float); A = np.linspace(0, 4.6, 12); R = r*(1-.13*A); C = np.asarray(p, float)+[0, 0, 0]; Q = [C+x*(r-R[i]*math.cos(a))+np.array([0, 0, 1.])*(R[i]*math.sin(a)) for i, a in enumerate(A)]
    for i, (a, b) in enumerate(zip(Q, Q[1:])): s = w*(1-.035*i); d = (b-a)*.22; m.beam('wood', a-d, b+d, s, s*.72, .85+.015*i, ends=i in (0, 10))
    m.lathe('gilt', Q[-1]-[0, 0, .06], [(.03, 0), (.075, .06), (.03, .12)], 6)


def fan(m, c, r, out, n=7):
    """A carved half flower of gilded petals on a board facing `out` (along x)."""
    c = np.asarray(c, float)
    for i in range(n):
        a = math.pi*(i+.5)/n; d = np.array([0, math.cos(a), math.sin(a)]); s = np.array([0, -math.sin(a), math.cos(a)]); L = r*(.82+.18*math.sin(a)); P = [c+d*r*.16+[out*.015, 0, 0], c+d*L*.62-s*r*.15+[out*.03, 0, 0], c+d*L+[out*.015, 0, 0], c+d*L*.62+s*r*.15+[out*.03, 0, 0]]; mid = c+d*L*.55+[out*.075, 0, 0]
        for j in range(4): t = [P[j], P[(j+1) % 4], mid]; n_ = np.cross(np.subtract(t[1], t[0]), np.subtract(t[2], t[0])); t = t if n_[0]*out > 0 else t[::-1]; m.tris('gilt', np.array([t]), np.array([[(0, 0), (.1, 0), (.05, .1)]]), 1. if j % 2 else .78)
    m.lathe('gilt', c-[0, 0, .02], [(r*.05, -r*.1), (r*.17, 0), (r*.12, r*.12), (0, r*.2)], 7)
