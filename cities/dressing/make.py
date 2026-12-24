"""The four makes. A shape asks for an upright, a rail, a deck, a joint, a peg, a panel; the make says how its people build one.

    arg   Argonian: poles and bundled reed, lashed; reed decks bound at the edge; bone pins, clay, shell. No nail shows.
    imp   marsh Imperial: squared oak, eased and pegged; wicker; worn green paint.
    dun   Dunmer: dark red timber on bent feet, bronze studs and hooks, black lacquer.
    poo   poor and patched: driftwood and crate boards of odd lengths, rope where a joint should be.

Metres. The back of a piece stands against the wall at y = 0 and its front looks to -y; its foot, or its lowest point, is at z = 0.
Parts come from kits/core/lite/craft.py; nothing here is a second way of drawing one.
"""
import math
import sys
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
if str(HERE.parents[1]/'kits/core') not in sys.path: sys.path[:0] = [str(HERE), str(HERE.parents[1]/'kits/core')]
from lite import craft, mesh                                      # noqa: E402
from lite.mesh import Mesh                                        # noqa: E402
import paint                                                      # noqa: E402

mesh.TILE.update({k: paint.METRES for k in paint.MAKES.values()})
ROWS = paint.rows()
WORDS = dict(arg='Argonian', imp='marsh Imperial', dun='Dunmer', poo='poor and patched')
DYES = dict(arg=[(.62, .27, .19), (.80, .60, .30), (.30, .50, .46), (.86, .78, .62), (.44, .30, .24)],
            imp=[(.55, .24, .20), (.36, .46, .56), (.86, .80, .68), (.42, .50, .36), (.72, .56, .34)],
            dun=[(.44, .13, .13), (.72, .50, .24), (.26, .20, .24), (.78, .66, .50), (.36, .22, .34)],
            poo=[(.62, .56, .46), (.46, .44, .42), (.58, .44, .34), (.44, .50, .50), (.74, .68, .56)])
Z = np.array([0, 0, 1.])


def chance(*p): return math.sin(sum(v*w for v, w in zip(p, (127.1, 311.7, 74.7, 53.3))))*43758.5453 % 1


class K:
    def __init__(self, make):
        self.make, self.m, self.spots = make, Mesh(), []; self.S = craft.Stock(paint.MAKES[make], ROWS, paint.METRES); self.tops = []; self.n = 0
        self.arg, self.imp, self.dun, self.poo = (make == k for k in ('arg', 'imp', 'dun', 'poo'))
        self.dye = DYES[make]

    def pick(self, arg, imp, dun, poo): return dict(arg=arg, imp=imp, dun=dun, poo=poo)[self.make]

    def tone(self, col=1., amount=.14):
        """Every part its own tone, the same every time."""
        self.n += 1; return np.asarray(col, float)*(1-amount*chance(self.n, 3))

    # ---- plain parts, in any make ----
    def bar(self, a, b, w, h=None, row=None, col=1., up=(0, 0, 1), arris=.004, ends=(True, True), taper=1.):
        """A squared timber or a board between two points: w across, h along `up`."""
        h = h or w; row = row or (f'beam{self.n%2*(self.make in ("imp", "dun"))}' if max(w, h) < .13 else f'board{self.n%2}')
        craft.member(self.m, a, b, w, h, self.S, row, arris=min(arris, .22*min(w, h)), up=up, col=self.tone(col), seed=self.n, ends=ends, taper=taper)

    def board(self, x0, x1, y0, y1, z0, z1, row=None, col=1., arris=.003, ends=(True, True)):
        """A board between two corners, its grain along its longest side."""
        d = np.array([x1-x0, y1-y0, z1-z0]); a = int(np.argmax(d)); c = np.array([x0+x1, y0+y1, z0+z1])/2
        p, q = c.copy(), c.copy(); p[a], q[a] = (x0, y0, z0)[a], (x1, y1, z1)[a]
        w, h, up = {0: (d[1], d[2], (0, 0, 1)), 1: (d[0], d[2], (0, 0, 1)), 2: (d[0], d[1], (0, 1, 0))}[a]
        self.bar(p, q, w, h, row, col, up, arris, ends)

    def round(self, path, r, row='beam0', sides=6, col=1., caps=(True, True), squash=1., cap='end', capcol=.9, smooth=True):
        """A stick, a bundle, a roll: round, along a path, the grain along it. r: one radius or one for each point."""
        P = np.asarray(path, float); r = np.broadcast_to(np.asarray(r, float), len(P)); S = self.S
        d = np.diff(P, axis=0); L = np.r_[0, np.cumsum(np.linalg.norm(d, axis=1))]; T = [craft.unit(craft.unit(d[max(i-1, 0)])+craft.unit(d[min(i, len(d)-1)])) for i in range(len(P))]
        up = Z if abs(T[0][2]) < .9 else np.array([1., 0, 0]); A = np.linspace(0, math.tau, sides+1); R = []
        for p, t, q in zip(P, T, r):
            up = craft.unit(up-t*(up @ t)); x = np.cross(t, up); R.append([p+(up*math.cos(a)*squash+x*math.sin(a))*q for a in A])
        c = self.tone(col); lay = min(1., math.pi*r.max()/S.tall(row)); v0 = (1-lay)*chance(self.n, 7); u0 = chance(self.n, 5)
        v = S.v(row, v0+lay*np.abs(A/math.pi-1)); U = np.stack(np.broadcast_arrays((u0+L/S.metres)[:, None], v[None]), -1)
        self.m.grid(S.mat, np.array(R), U, c, smooth)
        for on, ring, n, q in ((caps[0], R[0], -T[0], r[0]), (caps[1], R[-1], T[-1], r[-1])):
            if on and q > .002: self.cap(np.array(ring[:-1]), n, cap, np.asarray(c)*capcol)

    def cap(self, ring, n, row='end', col=1.):
        """Close a ring of points with a cut end, or any row."""
        if np.cross(ring[1]-ring[0], ring[2]-ring[1]) @ n < 0: ring = ring[::-1]
        S = self.S; c = ring.mean(0); f, x, y = craft.frame(c, c+n); q = np.column_stack(((ring-c) @ x, (ring-c) @ y)); big = np.abs(q).max(); t = S.tall(row)/2*.94; k = min(1., t/big) if row != 'end' else t/big
        u0 = (math.floor(chance(self.n, 9)*16)+.5)/16
        self.m.poly(S.mat, ring, np.column_stack((u0+q[:, 0]*k/S.metres, S.v(row, .5)+q[:, 1]*k/S.metres)), col)

    def turned(self, at, axis, prof, row='beam0', sides=8, col=1., cap=(True, True), squash=1., grain=None, capcol=.9):
        """Turned, thrown or coiled work about an axis. prof: (along, radius) or (along, radius, tint). Wood keeps its grain along the axis;
        clay, cane, rope and metal run round it. The picture goes there and back, so no seam shows."""
        sides += sides % 2 if sides > 7 else 0                                      # an odd ring would smear where its picture turns back
        S = self.S; at = np.asarray(at, float); f, x, y = craft.frame(at, at+np.asarray(axis, float)); A = np.linspace(0, math.tau, sides+1)
        P = np.array([p[:2] for p in prof], float); tint = np.array([np.broadcast_to(np.asarray(p[2] if len(p) > 2 else 1., float), 3) for p in prof])*self.tone(col)
        G = np.array([[at+f*z+(x*math.cos(a)+y*math.sin(a)*squash)*r for a in A] for z, r in P]); run = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; big = P[:, 1].max()
        grain = row.startswith(('beam', 'board', 'reed', 'paint', 'bone')) if grain is None else grain; 
        turn = round((math.atan2(-y[1], -x[1])+math.pi/2)/math.tau*sides)*math.tau/sides if sides % 2 == 0 and abs(f[2]) > .7 else 0.; A = A-turn; there = np.abs((A/math.pi) % 2-1); u0 = chance(self.n, 5)      # seen from the front the picture runs through; it turns back at the sides
        if grain:
            fold = max((p for p in range(1, max(1, round(math.pi*big/S.tall(row)))+1) if sides % (2*p) == 0), default=1)      # a thick log goes over the row several times
            there = np.abs(2*((A*fold/math.tau) % 1.)-1); lay = min(1., math.pi*big/fold/S.tall(row)); U = np.stack(np.broadcast_arrays((u0+run/S.metres)[:, None], S.v(row, (1-lay)*chance(self.n, 7)+lay*there)[None]), -1)
            self.m.grid(S.mat, G, U, np.repeat(tint[:, None], sides+1, 1).reshape(len(P), sides+1, 3), True, flip=True)
        else:
            tall = S.tall(row); w = run/tall                                            # up the row and down again, cut where it turns
            cuts = [t for t in np.arange(1, math.floor(w[-1]-.15)+1)]
            for t in cuts:
                i = int(np.searchsorted(w, t)); s = (t-w[i-1])/max(w[i]-w[i-1], 1e-9) if abs(w[min(i, len(w)-1)]-t) > .02 else None
                if s is not None and s > .02: w = np.insert(w, i, t); G = np.insert(G, i, G[i-1]*(1-s)+G[i]*s, 0); tint = np.insert(tint, i, tint[i], 0); P = np.insert(P, i, P[i-1]*(1-s)+P[i]*s, 0)
            fold = np.abs((w+1) % 2-1) if w[-1] > 1.15 else np.minimum(w, 1)
            U = np.stack(np.broadcast_arrays((u0+math.pi*big/S.metres*(1-there))[None], S.v(row, fold)[:, None]), -1)
            self.m.grid(S.mat, G, U, np.repeat(tint[:, None], sides+1, 1).reshape(len(P), sides+1, 3), True, flip=True)
        for on, i, n in ((cap[0], 0, -f), (cap[1], -1, f)):
            if on and P[i, 1] > .003: self.cap(G[i][:-1], n, 'end' if grain and row != 'bone' else row, tint[i]*capcol)

    def sheet(self, a, b, c, d, row, col=1., thick=None):
        """A flat face, a to b along the grain, in as many strips of the row as it needs, turned about so they meet."""
        a, b, c, d = (np.asarray(q, float) for q in (a, b, c, d)); S = self.S; tall = np.linalg.norm(d-a); long = np.linalg.norm(b-a); n = max(1, round(tall/S.tall(row)+.2)); u0 = chance(self.n, 5); L = long/S.metres; lay = min(1., tall/n/S.tall(row)); v0 = 0 if n > 1 else (1-lay)*chance(self.n, 6); col = self.tone(col, .08)
        planks = n > 1 and row[:5] in ('board', 'paint'); cut = [0., *([.05/long] if long > .6 else []), *[j/max(1, round(long/.5)) for j in range(1, max(1, round(long/.5)))], *([1-.05/long] if long > .6 else []), 1.]; e = min(.0022/max(tall, 1e-6), .06/n); at = lambda x, y: (a+(b-a)*x)*(1-y)+(d+(c-d)*x)*y
        for i in range(n):
            s, t = i/n, (i+1)/n; p, q = (v0, v0+lay) if i % 2 == 0 else (v0+lay, v0); u, k = u0, col
            if planks: u = chance(self.n, i, 11); k = col*(.86+.14*chance(self.n, i, 12)); p, q = (v0, v0+lay) if chance(self.n, i, 13) > .5 else (v0+lay, v0); s, t = s+e*(i > 0), t-e*(i < n-1)      # each board its own, with a dark joint between
            rim = .045/max(tall, 1e-6); band = [s, *([s+rim] if planks and row == 'paint' and long > .6 and tall > .3 and i == 0 else []), *([t-rim] if planks and row == 'paint' and long > .6 and tall > .3 and i == n-1 else []), t]; r_ = lambda y: p+(q-p)*(y-s)/(t-s)
            for y0, y1 in zip(band, band[1:]):
                for f, g in zip(cut, cut[1:]):                                           # a long face in lengths, a painted one with a band at its rim, so its shade does not run across it in one wedge
                    self.m.quad(S.mat, at(f, y0), at(g, y0), at(g, y1), at(f, y1), [(u+L*f, S.v(row, r_(y0))), (u+L*g, S.v(row, r_(y0))), (u+L*g, S.v(row, r_(y1))), (u+L*f, S.v(row, r_(y1)))], k)
            if planks and i < n-1: self.m.quad(S.mat, at(0, t), at(1, t), at(1, t+2*e), at(0, t+2*e), [(u0, S.v(row, .1)), (u0+L, S.v(row, .1)), (u0+L, S.v(row, .12)), (u0, S.v(row, .12))], col*.22)

    def slab(self, x0, x1, y0, y1, z0, z1, row='mat', edge='bark', col=1., skip='', along='x', edgecol=.8):
        """A thin made panel (mat, reed, wicker, cloth) with a face on each open side. skip: letters of n s e w t b."""
        F = dict(t=[(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], b=[(x0, y1, z0), (x1, y1, z0), (x1, y0, z0), (x0, y0, z0)], s=[(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)],
                 n=[(x1, y1, z0), (x0, y1, z0), (x0, y1, z1), (x1, y1, z1)], e=[(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)], w=[(x0, y1, z0), (x0, y0, z0), (x0, y0, z1), (x0, y1, z1)])
        thin = 'xyz'[int(np.argmin([x1-x0, y1-y0, z1-z0]))]; face = dict(x='ew', y='ns', z='tb')[thin]
        for k, q in F.items():
            if k in skip: continue
            if k in face:
                if along == 'y' or along == 'z': q = q[1:]+q[:1]
                self.sheet(*q, row, col)
            else:
                if np.linalg.norm(np.subtract(q[1], q[0])) < np.linalg.norm(np.subtract(q[3], q[0])): q = q[1:]+q[:1]
                self.sheet(*q, edge, np.asarray(col)*edgecol)

    def tie(self, p, axis, w, h=None, n=3, r=.004, col=1., up=(0, 0, 1), row='rope'):
        """Turns of cord round what is joined."""
        craft.turns(self.m, p, axis, w, h or w, n, r, self.S, row, up); L = self.m.parts[self.S.mat]; P, U, C, N = L[-1]; L[-1] = (P, U, C*self.tone(col), N)

    def rope(self, path, r=.009, col=1., sides=5, tail=True): craft.rope(self.m, path, r, self.S, 'rope', sides, self.tone(col), tail)

    def pin(self, p, n, r=.007, row=None, col=1., sides=5):
        """The head of a pin or peg standing from a face at p, along n."""
        n = craft.unit(n); row = row or self.pick('bone', 'beam0', 'strap', 'strap'); craft.pin(self.m, np.asarray(p, float)-n*.02, p, r, self.S, row, sides, (False, True), 1.25, self.tone(col))

    def solid(self, x0, x1, y0, y1, z0, z1): self.m.solid(((x0+x1)/2, (y0+y1)/2, (z0+z1)/2), (x1-x0, y1-y0, z1-z0))

    def top(self, x0, x1, y0, y1, z, goods=('household',), fits='', solid=False):
        """A flat place for goods, and what may lie in it."""
        self.tops.append(dict(z=round(z, 3), box=[round(v, 3) for v in (x0, y0, x1, y1)], goods=list(goods), **(dict(fits=fits) if fits else {})))
        if solid: self.solid(x0, x1, y0, y1, z-.02, z)

    # ---- what the makes build differently ----
    def upright(self, x, y, z0, z1, w=.045, foot=None, col=1., head=True):
        """A post. foot: (dx, dy), the way its foot turns out, where it stands on the floor. head: its top is seen."""
        self.solid(x-w/2, x+w/2, y-w/2, y+w/2, z0, z1); h = z1-z0; k = self.n
        if self.arg:
            q = lambda i: (chance(k, i, x)-.5)*w*.18
            zs = np.linspace(z0, z1, 3 if h < 1.3 else 4); P = [(x+q(i)*(0 < i < len(zs)-1), y+q(i+9)*(0 < i < len(zs)-1), z) for i, z in enumerate(zs)]
            self.round(P, [w*.52, *[w*.47]*(len(zs)-2), w*.43], 'beam1' if k % 3 else 'beam0', 7, col, (z0 > .02, head))
        elif self.imp: self.bar((x, y, z0), (x, y, z1), w, w, None, col, (0, 1, 0), .005, (z0 > .02, head))
        elif self.dun:
            if foot and h > .3:
                f = craft.unit((*foot, 0)); t = min(.16, h*.3); r = .026
                P = [np.array((x, y, z0))+f*r*1.0+Z*0, np.array((x, y, z0+t*.22))+f*r*.55, np.array((x, y, z0+t*.55))-f*r*.12, np.array((x, y, z0+t))]
                craft.bent(self.m, P, w*1.02, w*1.02, self.S, 'beam0', (0, 1, 0), .005, 1., self.tone(col), self.n); self.bar((x, y, z0+t-.004), (x, y, z1), w, w, None, col, (0, 1, 0), .005, (False, head))
                self.cuff(x, y, z0+t, w)
            else: self.bar((x, y, z0), (x, y, z1), w, w, None, col, (0, 1, 0), .005, (z0 > .02, head))
        else:
            q = lambda i: (chance(k, i, x)-.5)*w*.2
            zs = np.linspace(z0, z1, 4); P = [(x+q(i)*(0 < i < 3), y+q(i+9)*(0 < i < 3)*.6, z) for i, z in enumerate(zs)]
            self.round(P, [w*(.44+.14*chance(k, i, 2)) for i in range(4)], 'beam1' if k % 2 else 'beam0', 6, col, (z0 > .02, head))

    def cuff(self, x, y, z, w, tall=.022):
        """A bronze band round a post."""
        craft.hoop(self.m, (x, y, z), Z, w, w, tall, self.S, 'strap', (0, 1, 0), .004, self.n)

    def rail(self, a, b, w=.032, h=None, col=1., ends=(True, True), row=None):
        """A cross timber from a to b."""
        a, b = np.asarray(a, float), np.asarray(b, float); h = h or w*1.25
        if self.arg: self.round([a, (a+b)/2+Z*.002*(chance(self.n)-.5), b] if np.linalg.norm(b-a) > .5 else [a, b], w*.52, row or ('beam0' if self.n % 2 else 'beam1'), 6, col, ends)
        elif self.poo and self.n % 2 == 0 and not row: self.round([a, a+(b-a)*.4+Z*w*.12, b], [w*.55, w*.5, w*.44], 'beam1', 6, col, ends)
        else: self.bar(a, b, w*.8, h, row, col, ends=ends)

    def joint(self, p, n, axis, w=.045, h=None):
        """Where a rail meets a post, seen from n. axis: the post's own line. w: the post."""
        p, n = np.asarray(p, float), craft.unit(n)
        if self.arg or (self.poo and self.n % 3): self.tie(p, axis, w*1.0, w*1.0, 3 if self.arg else 2, w*.12, up=n, col=1. if self.arg else .9)
        elif self.imp: self.pin(p+n*w*.5, n, .0065)
        elif self.dun: self.pin(p+n*w*.5, n, .008, 'strap', sides=6)
        else: self.pin(p+n*w*.5, n, .006, 'strap', sides=5); self.n += 1

    def deck(self, x0, x1, y0, y1, z, t=.022, goods=('household',), fits='', front=True, ends=(True, True), keep=True, bear=True):
        """A shelf or a top: its upper face at z all over. front: its long edge at y0 is seen."""
        w, d = x1-x0, y1-y0; self.solid(x0, x1, y0, y1, z-t, z)
        if keep: self.top(x0+.01, x1-.01, y0+.012, y1-.005, z, goods, fits)
        if self.arg:
            u = t*.62; r = t*.5; g = r*1.6 if front else 0
            self.slab(x0+.004, x1-.004, y0+g, y1, z-u, z, 'reed', 'bark', 1., '')
            if front:
                self.round([(x0, y0+r, z-r), ((x0+x1)/2, y0+r, z-r-.0015), (x1, y0+r, z-r)], r, 'beam0', 6, 1., ends)
                for i in range(n := max(2, round(w/.24))): self.tie((x0+w*(i+.5)/n+.02*(chance(self.n)-.5), y0+r, z-r), (1, 0, 0), r*1.9, r*1.9, 2, .0032)
            if bear and w > .3:
                for i in range(2): x = x0+w*(.22+.56*i); self.round([(x, y0+g, z-u-.008), (x, y1, z-u-.008)], .009, 'beam1', 5, .9, (False, False))
        elif self.poo:
            n = max(2, round(d/.13)); q = np.linspace(y0, y1, n+1)
            for i in range(n):
                a, b = x0+.022*chance(self.n, i, 1)*ends[0], x1-.022*chance(self.n, i, 2)*ends[1]
                self.board(a, b, q[i]+.003*(i > 0), q[i+1]-.003, z-t*(.8+.2*chance(i, self.n)), z-.0012*(i % 2), 'paint' if chance(self.n, i, z) > .72 else None)
        else:
            n = max(1, round(d/.2)); q = np.linspace(y0, y1, n+1)
            for i in range(n): self.board(x0, x1, q[i], q[i+1]-.002*(i < n-1), z-t, z-.0008*(i % 2), f'board{(self.n+i)%2}', ends=ends)
            if self.dun and front: self.board(x0-.0, x1, y0-.006, y0+.006, z-t-.004, z+.007, 'paint', arris=.003, ends=ends)

    def panel(self, x0, x1, z0, z1, y, t=.012, n=-1, frame=True, w=.035, row=None, col=1., bat=.2):
        """A closed face looking along y (n = -1 to the front): a cupboard's side of its people. y: its outer face."""
        a, b = sorted((y, y-n*t*1.8)); out = lambda d: y-n*d; self.solid(x0, x1, a, b, z0, z1)
        if frame and not self.poo:
            for x in (x0+w/2, x1-w/2):
                if self.arg: self.round([(x, out(w*.32), z0), (x, out(w*.32), z1)], w*.36, 'beam0', 6)
                else: self.board(x-w/2, x+w/2, a, b, z0, z1)
            for z in (z0+w/2, z1-w/2):
                if self.arg: self.round([(x0+w*.3, out(w*.34), z), (x1-w*.3, out(w*.34), z)], w*.34, 'beam1', 6, 1., (False, False))
                else: self.board(x0+w, x1-w, a, b, z-w/2, z+w/2, ends=(False, False))
                for x in (x0+w/2, x1-w/2): self.joint((x, out(w*.32 if self.arg else 0), z), (0, n, 0), Z if self.arg else Z, w*.72 if self.arg else 0.)
            x0, x1, z0, z1 = x0+w*.7, x1-w*.7, z0+w*.7, z1-w*.7
        if self.poo:
            k = max(2, round((x1-x0)/.12)); q = np.linspace(x0, x1, k+1)
            for i in range(k): self.board(q[i]+.002, q[i+1]-.002, *sorted((out(.003*(i % 2)), out(t))), z0+.012*chance(i, self.n), z1-.012*chance(self.n, i), 'paint' if chance(self.n, i) > .6 else None, col)
            for z in (z0+(z1-z0)*bat, z0+(z1-z0)*(1-bat)): self.board(x0+.01, x1-.01, *sorted((out(-.012), out(.001))), z-.02, z+.02)
            return
        d = out(t*.75); c = [(x0, d, z0), (x1, d, z0), (x1, d, z1), (x0, d, z1)]
        if n > 0: c = [c[1], c[0], c[3], c[2]]
        row = row or self.pick('mat', 'paint', 'paint', None)
        if row in ('paint', 'board0', 'board1') and z1-z0 > x1-x0*1.: c = c[1:]+c[:1]
        self.sheet(*c, row, col)

    def pull(self, p, n=(0, -1, 0), r=.012):
        """What a hand takes a door or a drawer by."""
        p, n = np.asarray(p, float), craft.unit(n)
        if self.arg: self.round([p-n*.004+Z*.012, p+n*.022+Z*.006, p+n*.022-Z*.012, p-n*.004-Z*.018], .0045, 'rope', 5, .9, (False, False))
        elif self.dun:
            self.turned(p-n*.001, n, [(0, r*1.3), (.004, r*1.2), (.005, r*.4), (.014, r*.4), (.018, r*.95), (.026, r*.7), (.028, .002)], 'strap', 6, cap=(False, False), grain=False)
        elif self.imp: self.turned(p-n*.001, n, [(0, r*.55), (.010, r*.5), (.016, r*1.1), (.026, r*1.05), (.031, r*.4)], 'beam0', 7, .95, (False, True))
        else: self.bar(p-Z*.03+n*.007, p+Z*.03+n*.007, .02, .014, None, .9, n); self.pin(p+n*.014, n, .005, 'strap')

    def hook(self, p, n=(0, -1, 0), L=.07, r=.008):
        """A peg to hang things from, its root at p; gives the place where a loop lies."""
        p, n = np.asarray(p, float), craft.unit(n); q = p+n*L*.72+Z*L*.14
        if self.arg: self.round([p-n*.006, p+n*L*.5+Z*L*.03, p+n*L*.85+Z*L*.22, p+n*L+Z*L*.55], [r*1.15, r, r*.85, r*.35], 'bone', 6, 1., (False, False))
        elif self.imp and L < .06: self.turned(p-n*.002, n+Z*.16, [(0, r*1.3), (L*.7, r*.9), (L*.8, r*1.4), (L, r)], 'beam0', 5, 1., (False, True))
        elif self.imp: self.turned(p-n*.002, n+Z*.16, [(0, r*1.5), (.008, r*1.35), (.013, r*.85), (L*.72, r*.7), (L*.80, r*1.25), (L*.95, r*1.3), (L, r*.7)], 'beam0', 7, 1., (False, True))
        elif self.dun:
            self.turned(p-n*.001, n, [(0, r*2.), (.004, r*1.8), (.0055, r*.6)], 'strap', 7, 1., (False, False), grain=False); self.round([p, p+n*L*.55-Z*L*.10, p+n*L*.92+Z*L*.02, p+n*L*.98+Z*L*.32], [r*.6, r*.6, r*.55, r*.4], 'strap', 5, 1., (False, True), cap='strap')
        else: self.round([p-n*.006, p+n*L*.55+Z*L*.08, p+n*L*.95+Z*L*.36], [r*1.1, r*.95, r*.6], 'beam1', 5, 1., (False, True))
        return q

    def bracket(self, x, z, d, h, w=.024, y=0.):
        """What carries a shelf from the wall: out to d, down by h, its top at z."""
        if self.arg:
            self.round([(x, y-w*.45, z-h), (x, y-w*.45, z)], w*.45, 'beam1', 6, 1., (True, False)); self.round([(x, y, z-w*.42), (x, y-d, z-w*.42)], w*.42, 'beam0', 6, 1., (False, True))
            self.round([(x, y-w*.5, z-h*.82), (x, y-d*.42, z-h*.55), (x, y-d*.84, z-w*.6)], [w*.42, w*.36, w*.34], 'beam1', 6, .95, (False, False))
            self.tie((x, y-w*.45, z-h*.80), Z, w*1.05, w*1.05, 2, .0036); self.tie((x, y-d*.80, z-w*.5), (0, 1, 0), w*1.0, w*1.15, 2, .0036)
        elif self.imp:
            P = [(0, 0), (d, 0), (d, .022), (d*.86, .030), (d*.60, h*.34), (d*.36, h*.52), (d*.30, h*.70), (.030, h), (0, h)]; self.plate([(y-a, z-b) for a, b in P], x-w/2, x+w/2)
            self.pin((x, y-.018, z-h*.86) if 0 else (x-w/2, y-.016, z-h*.80), (-1, 0, 0), .005); self.pin((x+w/2, y-.016, z-h*.80), (1, 0, 0), .005)
        elif self.dun:
            self.board(x-w/2, x+w/2, y-.018, y, z-h, z); self.board(x-w/2, x+w/2, y-d, y-.018, z-.024, z)
            craft.bent(self.m, [(x, y-.012, z-h*.88), (x, y-d*.30, z-h*.80), (x, y-d*.62, z-h*.42), (x, y-d*.80, z-.02)], w*.8, w*.75, self.S, 'beam0', (1, 0, 0), .003, .8, self.tone(), self.n); self.pin((x, y-.018, z-h*.93), (0, -1, 0), .007)
        else:
            self.board(x-w/2, x+w/2, y-.022, y, z-h, z); self.board(x-w/2, x+w/2, y-d*.95, y-.022, z-.028, z); self.round([(x, y-.014, z-h*.85), (x, y-d*.4, z-h*.5), (x, y-d*.82, z-.02)], [.012, .011, .009], 'beam1', 5, 1., (False, False)); self.tie((x, y-.012, z-h*.82), Z, w*1.25, .034, 2, .0045)

    def plate(self, ring, x0, x1, row=None, col=1., edge=True):
        """A board sawn to an outline of (y, z), its faces at x0 and x1."""
        ring = np.asarray(ring, float); nx = np.roll(ring, -1, 0)
        if (ring[:, 0]*nx[:, 1]-ring[:, 1]*nx[:, 0]).sum() < 0: ring = ring[::-1]
        S = self.S; row = row or f'board{self.n%2}'; col = self.tone(col); lo, d = ring.min(0), np.ptp(ring, axis=0); a = int(d[1] >= d[0]); f = min(1., d[1-a]/S.tall(row)); u0 = chance(self.n, 4)
        U = np.column_stack((u0+ring[:, a]/S.metres, S.v(row, (ring[:, 1-a]-lo[1-a])/max(d[1-a], 1e-6)*f))); P = lambda x: np.column_stack((np.full(len(ring), x), ring))
        self.m.poly(S.mat, P(x1), U, col); self.m.poly(S.mat, P(x0)[::-1], U[::-1], col)
        if edge:
            run = 0.; far = x1-x0 > .30
            for i in range(len(ring)):
                j = (i+1) % len(ring); L = np.linalg.norm(ring[j]-ring[i])
                if far:                                                      # a long piece: its grain runs from end to end
                    self.sheet((x1, *ring[i]), (x0, *ring[i]), (x0, *ring[j]), (x1, *ring[j]), row, 1.); continue
                w = min(1., (x1-x0)/S.tall('beam0'))
                self.m.quad(S.mat, (x0, *ring[i]), (x0, *ring[j]), (x1, *ring[j]), (x1, *ring[i]), [(u0+run/S.metres, S.v('beam0', .3)), (u0+(run+L)/S.metres, S.v('beam0', .3)), (u0+(run+L)/S.metres, S.v('beam0', .3+w*.7)), (u0+run/S.metres, S.v('beam0', .3+w*.7))], col*1.04); run += L

    def face(self, ring, y0, y1, row=None, col=1.):
        """A board sawn to an outline of (x, z), its front at y0 and its back at y1: plate() turned to the front."""
        k = K.__new__(K); k.__dict__.update(self.__dict__); k.m = Mesh(); k.plate([(a, b) for a, b in ring], -y1, -y0, row, col)
        self.n = k.n; self.m.add(k.m, yaw=-math.pi/2) if 0 else self.turn_in(k.m)

    def turn_in(self, other):
        """(x, y, z) of a plate becomes (y, -x, z): its x faces look along y."""
        for mat, rows in other.parts.items():
            for P, U, C, N in rows: self.m._put(mat, np.stack((P[..., 1], -P[..., 0], P[..., 2]), -1), U, C, np.stack((N[..., 1], -N[..., 0], N[..., 2]), -1))

    def ribbon(self, path, w, n, row='bark', col=1.):
        """A flat strip lying on a face whose normal is n: a painted line, a river on a map, a binding."""
        P = np.asarray(path, float); n = craft.unit(n); d = np.diff(P, axis=0); L = np.r_[0, np.cumsum(np.linalg.norm(d, axis=1))]; w = np.broadcast_to(np.asarray(w, float), len(P)); u0 = chance(self.n, 5); S = self.S
        T = [craft.unit(craft.unit(d[max(i-1, 0)])+craft.unit(d[min(i, len(d)-1)])) for i in range(len(P))]; X = [np.cross(n, t) for t in T]; f = min(1., w.max()/S.tall(row)); v0 = (1-f)*chance(self.n, 8)
        G = np.array([[p-x*q/2, p+x*q/2] for p, x, q in zip(P, X, w)]); U = np.array([[(u0+l/S.metres, S.v(row, v0)), (u0+l/S.metres, S.v(row, v0+f))] for l in L]); self.m.grid(S.mat, G, U, self.tone(col), True, flip=True)

    def patch(self, ring, n, row='cloth', col=1.):
        """A flat shape cut from a sheet, facing n: its picture goes there and back across the row in strips no wider than the row."""
        P = np.asarray(ring, float); n = craft.unit(n); a = int(np.argmax(np.abs(n))); i, j = sorted((q for q in range(3) if q != a), key=lambda q: -np.ptp(P[:, q])); S = self.S; t = S.tall(row); u0 = chance(self.n, 5); lo = P[:, j].min(); k = max(1., np.ptp(P[:, j])/t)
        if np.cross(P-P.mean(0), np.roll(P, -1, 0)-P.mean(0)).sum(0) @ n < 0: P = P[::-1]
        self.m.poly(S.mat, P, np.column_stack((u0+P[:, i]/S.metres/(1 if k < 1.6 else k**.5), S.v(row, (P[:, j]-lo)/t/k))), self.tone(col))

    def back(self, dim=.8, off=.0015):
        """The other face of the thin sheet just drawn: the same triangles turned about, so that neither shows through the other."""
        P, U, C, N = self.m.parts[self.S.mat][-1]; self.m._put(self.S.mat, (P-N*off)[:, ::-1], U[:, ::-1], np.broadcast_to(C, P.shape)[:, ::-1]*dim, -N[:, ::-1])

    def hang(self, a, b, drop, row='cloth', col=1., n=7, fold=.018, out=(0, -1, 0), seed=1, rows=4, over=None, hem=.92, narrow=.94, sag=None):
        """A cloth hung from the line a to b: it sags between its ends, its folds start at the top and widen, its foot is uneven and hemmed; both faces drawn. over: it goes over a rail of this radius, with a short back fall."""
        a, b = np.asarray(a, float), np.asarray(b, float); out = craft.unit(out); S = self.S; col = self.tone(col, .08); W = np.linalg.norm(b-a); n = max(3, n); fold = max(fold, min(.016, W*.06)); u0 = chance(self.n, 5); T = np.linspace(0, 1, n*2+1); tall = S.tall(row); sag = min(.02, W*.05) if sag is None else sag
        ply = lambda t: math.sin(math.pi*n*t+seed+1.3*math.sin(3*t+seed)); side = lambda v: 1-(1-narrow)*v**.6-.012*math.sin(6*v+seed)*v
        def grid(drop, y, depth):
            V = np.r_[np.linspace(0, 1-.016/drop, rows+1), 1.]; G = []
            for v in V:
                s = (T-.5)*side(v)+.5+.012*v*math.sin(4*v+2*seed); f = np.array([(1+ply(t+.05*math.sin(5*v+seed)))*(.55+.45*math.sin(2.3*t+seed)**2) for t in T])*fold*(.30+.95*v)*depth*min(1, v*4)      # it only ever falls outward, so its two falls never cross
                fall = drop*v*(1+.05*np.sin(2.6*T+seed)*v+.018*np.array([ply(t) for t in T])*v); G.append(a+(b-a)*s[:, None]+out*(y+f)[:, None]*1.-Z*(fall+sag*4*T*(1-T)*(1-.6*v))[:, None])
            G = np.array(G); w = drop*V/tall; U = np.stack(np.broadcast_arrays((u0+T*W/S.metres)[None], S.v(row, np.abs((w+1) % 2-1))[:, None]), -1)
            f = np.array([[.86+.18*ply(t+.05*math.sin(5*v+seed))*min(1, .3+v) for t in T] for v in V]); f[-2] *= .72; f[-1] *= hem; tint = f[..., None]*np.broadcast_to(col, 3)      # the hem's stitches draw it in
            self.m.grid(S.mat, G, U, tint, True, flip=True); self.back(.8, .0025)
        r = over or 0.
        if over:
            A = np.linspace(0, math.pi, 5); C = np.array([[p+out*(math.cos(q)*r)+Z*(math.sin(q)*r-sag*4*t*(1-t)) for t, p in zip(T, a+(b-a)*T[:, None])] for q in A]); self.m.grid(S.mat, C, np.stack(np.broadcast_arrays((u0+T*W/S.metres)[None], S.v(row, np.linspace(.0, .3, 5))[:, None]), -1), col*1.05, True)
            grid(drop*(.55+.2*chance(self.n)), -r, -.3)
        grid(drop, r, 1.)

    def spot(self, word, at, lies='hangs'):
        """A place for one held thing: the word a goods row uses, and how it is put there."""
        self.spots.append(dict(word=word, at=[round(float(v), 3) for v in at], lies=lies))

    def net(self, a, b, drop, cols=8, rows=6, r=.0022, col=1., out=(0, -1, 0), gather=.75, sag=.05, seed=1):
        """A net hung along a to b: cords that cross and part again, drawn in towards its foot."""
        a, b = np.asarray(a, float), np.asarray(b, float); out = craft.unit(out)
        P = lambda t, v: a+(b-a)*(.5+(t-.5+.025*math.sin(8*v+7*t+seed)*v)*(1-(1-gather)*v))+out*(.012+(.034+.030*math.sin(15*t+3*v+seed))*v*(1.2-.4*v))-Z*(drop*v*(1+.10*math.sin(5*t+seed)*v)+sag*4*t*(1-t)*(1-v))
        foot = [P(i/cols, 1.) for i in range(cols+1)]; self.rope([P(t, 0.) for t in np.linspace(0, 1, 9)], r*1.9, np.asarray(col)*.9, 4, False)      # it hangs from a head rope
        for i in range(cols+1):
            for s in (-1, 1):
                L = []
                for j in range(rows+1):
                    t = (i+(s*.5 if j % 2 else 0))/cols
                    if -.01 <= t <= 1.01: L.append(P(t, j/rows))
                if len(L) > 2: self.rope(L, r, col, 3, False)
        return foot

    def loose(self, c, W, D, H, row='cloth', col=1., n=14, seed=1, rough=.18):
        """A low heap on the floor or in a sack: thin at its edge, uneven on top."""
        c = np.asarray(c, float); A = np.linspace(0, math.tau, n+1); S = self.S; q = lambda i, j: 1+rough*(2*chance(i % n, j, seed)-1); R = [(1., 0.), (.74, .34), (.42, .78), (0., 1.)]; u0 = chance(self.n, 5)
        G = np.array([[c+(math.cos(a)*W/2*r*q(i, 1), math.sin(a)*D/2*r*q(i, 1), H*h*(q(i, j) if 0 < j < 3 else 1)) for i, a in enumerate(A)] for j, (r, h) in enumerate(R)])
        U = np.stack((u0+(G[..., 0]-c[0])/S.metres, S.v(row, .5+(G[..., 1]-c[1])/D/1.4*min(1, D/S.tall(row)))), -1); self.m.grid(S.mat, G, U, self.tone(col), True)

    # ---- soft and thrown things that never leave their place ----
    @property
    def no(self): return 'arg imp dun poo'.split().index(self.make)

    def pot(self, at, prof, col=1., sides=10, lip=True, row='clay', band=None, inside=True):
        """A thrown pot: prof (radius, height) up the outside. band: (lowest, highest, tint) of a slip band painted round it."""
        P = [(z, r, 1.) for r, z in prof]
        if band is not None:
            lo, hi, t = band; r_ = lambda z: float(np.interp(z, [p[0] for p in P], [p[1] for p in P]))
            P = sorted([p for p in P if not lo-.004 < p[0] < hi+.004]+[(lo-.001, r_(lo), 1.), (lo, r_(lo), t), (hi, r_(hi), t), (hi+.001, r_(hi), 1.)]+[(z, r, t) for z, r, _ in P if lo+.004 < z < hi-.004], key=lambda p: p[0])
        if inside:
            z, r, t = P[-1]; h = z-P[0][0]; R = lambda q: max(.004, float(np.interp(q, [p[0] for p in P], [p[1] for p in P]))-.007); deep = [z-h*.10, z-h*.24]      # the hollow follows the wall, and is dark before its floor is seen
            P += [(z+.002, r-.006, t), (deep[0], R(deep[0]), .5), (deep[1], R(deep[1]), .22), (deep[1]-.004, .002, .16)]
        self.turned(at, (0, 0, 1), P, row, sides, col, (True, False), grain=False)

    def basket(self, at, r0, r1, h, col=1., sides=12, squash=1., row='cane', rim=True, belly=1.05):
        """An open basket: woven wall, plaited rim, a hollow that is really there."""
        at = np.asarray(at, float); mid = (r0+r1)/2*belly
        self.turned(at, Z, [(0, r0, .7), (h*.45, mid, 1.), (h, r1, 1.)], row, sides, col, (False, False), squash)
        self.turned(at, Z, [(h, r1-.008, .8), (h*.4, mid*.90, .5), (.016, r0*.92, .32), (.017, .002, .32)], row, sides, col, (False, False), squash)
        if rim: self.ring(at+Z*h, r1-.003, .011, 'braid', sides, col, squash)

    def ring(self, c, R, r, row='braid', sides=12, col=1., squash=1.):
        """A rim laid flat round c."""
        A = np.linspace(0, math.tau, sides+1); nb = 5 if r < .012 else 7; B = np.linspace(0, math.tau, nb); c = np.asarray(c, float); S = self.S; run = np.linspace(0, max(1, round(math.tau*R/S.metres*4))/4 if 0 else math.tau*R/S.metres, sides+1)
        G = np.array([[c+(math.cos(a)*(R+r*math.cos(b)), math.sin(a)*(R+r*math.cos(b))*squash, r*math.sin(b)) for a in A] for b in B])
        self.m.grid(S.mat, G, np.stack(np.broadcast_arrays(run[None], S.v(row, np.linspace(0, 1, nb))[:, None]), -1), self.tone(col), True)

    def coil(self, c, n, R, r=.009, col=1., loops=3, drop=.0, seg=9, squash=1.):
        """A coil of rope hung over a peg at c, facing n: loops that do not lie true, with a turn about its neck."""
        c, n = np.asarray(c, float), craft.unit(n); x = np.cross(Z, n)
        for i in range(loops):
            u = i/max(1, loops-1)-.5; q = R*(1+.24*u+.08*(chance(self.n, i)-.5)); w = .80+.10*chance(i, self.n)-.14*u; sh = ((i % 2)*2-1)*R*(.07+.10*chance(self.n, i, 3))
            A = np.linspace(0, math.tau, seg+1)
            P = [c+x*(math.sin(a)*q*w*(1-.18*math.cos(a))+sh*(1-math.cos(a))/2)-Z*(q*1.15*(1-math.cos(a)))+n*((i-(loops-1)/2)*r*1.7+.004*math.sin(3*a+i)) for a in A]
            self.rope(P, r, np.asarray(col)*(1-.10*(i % 2)), 4 if r < .008 else 5, False)
        self.tie(c-Z*r*3.2, Z, r*5.+R*.10, r*2*loops, 3, r*.8, up=n, col=np.asarray(col)*.95)

    def folds(self, x0, x1, y0, y1, z, h, col, layers=2):
        """A folded cloth: soft folds one on the other, each with a round front and rounded, uneven ends. Gives the height of its top."""
        S = self.S; layers = max(layers, 1); t = h/layers; w = x1-x0; u0 = chance(self.n, 3); c0 = self.tone(col, .10)
        for i in range(layers):
            r = lambda j: chance(self.n, i, j)-.5; X0, X1, Y0, Y1 = x0+.006+r(1)*.014, x1-.006+r(2)*.014, y0+.004+r(3)*.012, y1; z0 = z+i*t; end = min(.030, w*.16); q = [X0, X0+end, (X0+X1)/2, X1-end, X1]; thin = [.86, .97, 1., .97, .86]
            A = np.linspace(-math.pi/2, math.pi/2, 5); path = [(Y1, -.5)]+[(Y0+t/2-math.cos(g)*t/2, math.sin(g)*.5) for g in A]+[(Y1, .5)]
            G = np.array([[(X, y+(.006*math.sin(11*X+2.1*i)+(1-m)*.014 if 0 < j < len(path)-1 else 0), z0+t*(.5-.30*(1-m)+o*m)-.10*t*math.sin(9*X+2.7*i+u0*9)*(o > 0)) for X, m in zip(q, thin)] for j, (y, o) in enumerate(path)])
            run = np.r_[0, np.cumsum([math.hypot(g[0]-p[0], (g[1]-p[1])*t) for p, g in zip(path, path[1:])])]; v = S.v('cloth', np.abs((run/S.tall('cloth')+1) % 2-1)); U = np.stack(np.broadcast_arrays((u0+.13*i+np.array(q)/S.metres)[None], v[:, None]), -1)
            tint = (np.array([.42, .46, .84, 1., .96, .62, .96])[:, None]*np.array([.84, .96, 1., .96, .84])[None])[..., None]*np.asarray(c0)*(.93+.10*chance(self.n, i, 7)); self.m.grid(S.mat, G, U, tint, True)
            for e, X, col_ in ((0, X0, 0), (1, X1, -1)):                                      # its cut end: two or three thicknesses of cloth, a dark line where they part, the outer one turned round the front
                lo, hi = G[1, col_, 2], G[-2, col_, 2]; ys = (Y0+t*.42, (Y0+Y1)/2, Y1); os_ = (0, .27, .33, .40, .63, .70, 1.); P = np.array([[(X+(.0015 if g in (2, 5) else -.002)*(1 if e else -1)*-1, y+(.004*(g % 3) if j == 0 else 0), lo+(hi-lo)*o_) for j, y in enumerate(ys)] for g, o_ in enumerate(os_)]); V = np.array([[(u0+y/S.metres, S.v('cloth', .15+.5*o_)) for y in ys] for o_ in os_])
                self.m.grid(S.mat, P if e else P[:, ::-1], V if e else V[:, ::-1], np.array([.62, .92, .30, .95, .92, .32, 1.])[:, None, None]*np.ones((7, 3, 1))*np.asarray(c0), False)
        return z+h

    def bolt(self, a, b, r, col, sides=9, core=True):
        """A roll of cloth from a to b with its loose edge showing."""
        self.round([a, b], r, 'cloth', sides, col, cap='cloth', capcol=.72); a, b = np.asarray(a, float), np.asarray(b, float); f, x, y = craft.frame(a, b)
        for i, s in ((a, -1), (b, 1)):
            if core: self.round([i-f*s*.002 if 0 else i, i+f*s*.012], r*.30, 'beam0', 6, .8, (s < 0, s > 0))
        w = r*.30; q = x*r*.72+y*r*.72; t = craft.unit(x-y)
        self.m.quad(self.S.mat, *(lambda A, B, C, D: (A, B, C, D) if np.cross(B-A, C-A) @ (x+y) > 0 else (D, C, B, A))(a+q-t*w+f*.003, b+q-t*w-f*.003, b+q*1.03+t*w*.2-f*.003, a+q*1.03+t*w*.2+f*.003), [(0, self.S.v('cloth', 0)), (.3, self.S.v('cloth', 0)), (.3, self.S.v('cloth', .2)), (0, self.S.v('cloth', .2))], self.tone(np.asarray(col)*1.08))

    def swag(self, a, b, n, sag, r=.0045, col=1., seg=6):
        """A cord looped along from a to b in n hanging curves."""
        a, b = np.asarray(a, float), np.asarray(b, float); self.rope([a+(b-a)*t-Z*sag*(1-(2*((t*n) % 1.)-1)**2)*(1 if t < 1 else 0) for t in np.linspace(0, 1, n*seg+1)], r, col, 4, False)

    def wind(self, c, R, n, r, col=1., axis=Z, squash=1., seg=11, tail=True):
        """Separate round turns of rope drawn tight about a post at c, the last end tucked and hanging."""
        c = np.asarray(c, float); f, x, y = craft.frame(c, c+np.asarray(axis, float)); m = round(n*seg); P = [c+(x*math.cos(a)+y*math.sin(a)*squash)*(R+r*.75)+f*(t*n-n/2)*r*2.02 for t in np.linspace(0, 1, m+1) for a in (t*n*math.tau,)]
        if tail: P += [P[-1]+craft.unit(P[-1]-P[-2])*r*3-Z*r*2, P[-1]+craft.unit(P[-1]-P[-2])*r*4-Z*r*9]
        self.rope(P, r, col, 5, False)

    def staves(self, at, axis, prof, n=12, row='board0', col=1., gap=.10):
        """Coopered work: n staves about an axis, each a board of its own, with a dark joint between. prof as for turned()."""
        S = self.S; at = np.asarray(at, float); f, x, y = craft.frame(at, at+np.asarray(axis, float)); A = np.array([(i+g)*math.tau/n for i in range(n) for g in (gap/2, 1-gap/2)]+[math.tau+gap/2*math.tau/n]); P = np.array([p[:2] for p in prof], float); tint = np.array([p[2] if len(p) > 2 else 1. for p in prof]); run = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]/S.metres; w = min(1., math.tau*P[:, 1].max()/n/S.tall(row))
        G = np.array([[at+f*z+(x*math.cos(a)+y*math.sin(a))*r for a in A] for z, r in P]); C = np.repeat(tint[:, None], len(A), 1); self.m.grid(S.mat, G, np.stack(np.broadcast_arrays(run[:, None], np.zeros(len(A))[None]), -1), np.repeat(C[..., None], 3, 2)*self.tone(col), True, flip=True)
        Q, U, K_, N = self.m.parts[S.mat][-1]; q = (np.arange(len(Q))//2) % (len(A)-1); U = U.copy(); K_ = np.broadcast_to(K_, Q.shape).copy(); ang = np.arctan2((Q-at) @ y, (Q-at) @ x)/math.tau*n
        for i in range(n):
            on = q == 2*i; v0 = (1-w)*chance(self.n, i, 5); mid = i+.5; d = (ang[on]-mid+n/2) % n-n/2; U[on, :, 0] += chance(self.n, i, 6); U[on, :, 1] = S.v(row, np.clip(v0+w*(d+.5), 0, 1)); K_[on] *= .80+.20*chance(self.n, i, 7)
        on = q % 2 == 1; U[on, :, 1] = S.v(row, .5); K_[on] *= .28; self.m.parts[S.mat][-1] = (Q, U, K_, N)

    def head(self, c, f, R, n=4, row='board1', col=1., turn=0., m=20):
        """A round head or lid of n boards laid side by side at c, seen from f."""
        c = np.asarray(c, float); f, x, y = craft.frame(c, c+np.asarray(f, float)); ca, sa = math.cos(turn), math.sin(turn); x, y = x*ca+y*sa, y*ca-x*sa; S = self.S; e = R*.012; self.cap(np.array([c-f*.002+(x*math.cos(a)+y*math.sin(a))*R for a in np.linspace(0, math.tau, m+1)[:-1]]), f, row, .2)
        for i in range(n):
            lo, hi = -R+2*R*i/n+e, -R+2*R*(i+1)/n-e; V = np.linspace(lo, hi, 4) if i in (0, n-1) else np.array([lo, (lo+hi)/2, hi]); h = lambda v: math.sqrt(max(R*R-v*v, 0)); ring = [(h(v), v) for v in V]+[(-h(v), v) for v in V[::-1]]; ring = [p for j, p in enumerate(ring) if j == 0 or math.dist(p, ring[j-1]) > 1e-4]; ring = ring if np.cross(x, y) @ f > 0 else ring[::-1]
            u = chance(self.n, i, 4); self.m.poly(S.mat, np.array([c+x*a+y*b for a, b in ring]), [(u+a/S.metres, S.v(row, .06+.88*(b-lo)/(hi-lo)*min(1, (hi-lo)/S.tall(row)))) for a, b in ring], self.tone(col, .22))

    def pad(self, cx, cy, z, W, D, H, col, cord=None):
        """A stuffed cushion lying at z: full in the middle, thin at its seam, a little dented where one sits."""
        S = self.S; m = 16; A = np.linspace(0, math.tau, m+1); e = lambda a: (np.sign(math.cos(a))*abs(math.cos(a))**.55, np.sign(math.sin(a))*abs(math.sin(a))**.55); R = [(.80, 0.), (1., .42), (.86, .82), (.55, .96), (.0, .86)]
        G = np.array([[(cx+e(a)[0]*W/2*r, cy+e(a)[1]*D/2*r, z+H*h*(1+.05*math.sin(3*a) if 0 < r < 1 else 1)) for a in A] for r, h in R]); U = np.stack((.2+(G[..., 0]-cx)/S.metres, S.v('cloth', np.abs(((G[..., 1]-cy)/S.tall('cloth')+.5) % 2-1))), -1); t = np.repeat(np.array([.5, .82, 1., 1., .93])[:, None], m+1, 1)[..., None]*self.tone(col); self.m.grid(S.mat, G, U, t, True)
        self.rope([G[1][i] for i in range(m+1)], .004, col if cord is None else cord, 4, False)

    def over_rim(self, c, R, a0, a1, drop, col, inside=.05, seed=1, n=9, row='cloth'):
        """A cloth laid over the rim of a round basket or pot whose rim lies at c, between two angles: from the inside, over the rim, down the outside in folds."""
        c = np.asarray(c, float); S = self.S; T = np.linspace(a0, a1, n); V = [(-.030, -inside, 0.), (-.012, .008, .2), (.004, .016, .3), (.017, .004, .5), (.021, -drop*.45, .9), (.018, -drop, 1.2)]; w = lambda t: (1+math.sin(2.8*(t-a0)*3+seed))
        G = np.array([[c+(math.cos(t)*(R+r+.008*f*w(t)), math.sin(t)*(R+r+.008*f*w(t)), z*(1+.10*math.sin(5*t+seed)*(f > 1))) for t in T] for r, z, f in V]); run = np.r_[0, np.cumsum([math.hypot(p[0]-q[0], p[1]-q[1]) for p, q in zip(V, V[1:])])]/S.tall(row); U = np.stack(np.broadcast_arrays((.3+T*R/S.metres)[None], S.v(row, np.abs((run+1) % 2-1))[:, None]), -1)
        tint = np.array([[(.5, .9, 1., .95, .9, .8)[j]*(.84+.10*w(t)) for t in T] for j in range(6)])[..., None]*self.tone(col); self.m.grid(S.mat, G, U, tint, True); self.back(.75, .002)
