"""What fire needs in clay: pot kilns, the kiln that climbs a hill, fire-mouths, chimneys, ovens, hearths with a hood."""
import math

import numpy as np

import clay
from clay import Round
from stock import BRICK, COIL, RED, SLIP, TROD, WOOD
from lite import craft, works
from lite.mesh import TILE, Mesh

SOOT = (.34, .29, .27)


def collar(m, at, r, high, seed=0, mat=RED, col=.85):
    """A ring of fired clay round a smoke hole, black inside."""
    g = np.random.default_rng(seed); k = g.uniform(-.04, .04, 4); prof = [(r*1.18, -.25), (r*1.05+k[0], high*.35), (r*1.0+k[1], high*.75), (r*1.16, high*.92), (r*1.06, high), (r*.80, high-.02), (r*.70, high*.6), (r*.66, -.1)]
    m.lathe(mat, at, prof, 12, np.array([.9, .95, .9, .75, .55, .28, .16, .08])*col, phase=g.uniform(0, 6))


def chimney(s, c, z, high, r=.3, lean=(0, 0), smoke=True):
    """A tapering chimney joined to what it stands on, soot at its lip."""
    c = np.asarray(c, 'f4'); L = np.asarray(lean, 'f4')
    def f(P): q = np.clip((P[:, 2]-z)/high, 0, 1); return clay.smax(np.hypot(P[:, 0]-c[0]-L[0]*q, P[:, 1]-c[1]-L[1]*q)-r*(1.35-.45*q+.18*np.exp(-((q-.93)/.06)**2)), np.maximum(P[:, 2]-z-high, z-.5-P[:, 2]), .10)
    e = r*1.6+np.abs(L); s.b.put(clay.Shape(f, (*(c-e), z-.5), (*(c+e), z+high)), k=.25); t = c+L; s.b.dig(clay.Shape(lambda P: np.maximum(np.hypot(P[:, 0]-t[0], P[:, 1]-t[1])-r*.58, z+high-.8-P[:, 2]), (*(t-r), z+high-.8), (*(t+r), z+high+.3)), k=.05)
    s.b.chart(Round(c+L/2, r*1.1, z-.3, z+high, .4+float(np.abs(L).max())))
    if smoke: s.fire('smoke', (*t, z+high)); s.fires[-1].update(light=False, why='smoke')
    s.soot.append((*t, z+high-.7, .45))


BRICKS = craft.Stock(BRICK, {f'b{i}': (.02+.115*i, .075+.115*i) for i in range(6)} | {'end': (.03, .07)}, 3., 'stone')


def arch_of_bricks(m, at, a, w, h, seed=0, proud=.06, col=.95):
    """A ring of bricks on edge round a round-topped mouth, each its own, sooted at the crown; the clay is packed about them. at: the middle of the mouth's foot on its face, a: the way it looks."""
    o = np.array([math.cos(a), math.sin(a), 0.]); v = np.array([-o[1], o[0], 0]); at = np.asarray(at, float); g = np.random.default_rng(seed); r = w/2+.07; top = max(h-w/2, .02); L = []; n = max(7, round(math.pi*r/.105)); leg = max(0, int(top/.105)); up = np.array([0, 0, 1.])
    for sg in (-1, 1): L += [(at+v*sg*r+up*(.055+.105*i), v*sg, .55) for i in range(leg)]
    L += [(at+v*r*math.cos(t)+up*(top+r*math.sin(t)), v*math.cos(t)+up*math.sin(t), .75-.45*math.sin(t)) for t in (np.arange(n)+.5)*math.pi/n]
    for i, (p, d, k) in enumerate(L): e = proud+g.uniform(-.02, .02); p = p+d*g.uniform(-.012, .012); side = np.cross(o, d); craft.member(m, p-o*.16, p+o*e, .088, .15+g.uniform(-.015, .015), BRICKS, f'b{i % 6}', col=col*k*g.uniform(.8, 1.2)+.12, arris=.010, up=tuple(d), seed=i); del side


def mouth(s, at, a, w=.85, h=.9, deep=1.3, z=0., lit=True, hood=.3, bricks=True):
    """A fire-mouth: a low arch with a thick lip, coals behind it. a: the way it looks."""
    o = np.array([math.cos(a), math.sin(a), 0.]); at = np.r_[np.asarray(at, float)[:2], z]; yaw = a+math.pi/2
    s.b.put(clay.door(at-o*.1, yaw, w+2*hood, h+hood, .7, low=.2), k=.22); s.b.dig(clay.door(at-o*(deep/2-.5), yaw, w, h, deep+.7, low=-.02), k=.08); s.soot.append((*(at+o*.15)[:2], z+h*.8, .7))
    if bricks: f = np.linspace(-.1, hood+.9, 60); q = at+o*f[:, None]+[0, 0, h+.14]; d = s.b.field(q.astype('f4')); i = int(np.argmax(d > 0)); arch_of_bricks(s.m, at+o*(f[i]-.03 if d[i] > 0 else .2), a, w, h, int(abs(at[0]*13+at[1]*7)) % 97)
    v = np.array([-o[1], o[0], 0]); s.b.rule(lambda C, n: ((C-at) @ o < .22) & ((C-at) @ o > -deep-.2) & (np.abs((C-at) @ v) < w/2+.03) & (C[:, 2] < z+h+.03) & (C[:, 2] > z-.06), RED, SOOT)
    if lit == 'embers': p = at-o*(deep*.5); import living; s.m.add(living.embers(w*.42, int(abs(at[0]*7))), (*p[:2], z+.03)); s.fire('coals', (*p[:2], z+.06), max(.5, round(w*.7, 2)))['light'] = False
    elif lit: p = at-o*(deep*.5); import living; s.m.add(living.embers(w*.42, int(abs(at[0]*7))), (*p[:2], z+.03)); s.fire('coals', (*p[:2], z+.06), max(.56, round(w*.8, 2)), light_at=[round(float(q), 3) for q in at+o*.35+[0, 0, h*.62]])


def kiln(s, c, z=0., r=1.25, high=2., door=-math.pi/2, lit=True, seed=0):
    """One family's pot kiln: a beehive on a plinth, sooted over its mouth, a vent at its crown."""
    s.b.put(clay.drum(c, r+.35, z-.3, z+.32, .0, .12, soft=.15, seed=seed), k=.2); s.b.put(clay.blob((*c, z+.55), (r, r, high-.55)), k=.22); s.b.chart(Round(c, r, z, z+high+.1, .7, dome=True)); s.b.dig(clay.Shape(lambda P: np.maximum(np.hypot(P[:, 0]-c[0], P[:, 1]-c[1])-.22, z+high-.6-P[:, 2]), (c[0]-.3, c[1]-.3, z+high-.6), (c[0]+.3, c[1]+.3, z+high+.4)), k=.10)
    collar(s.m, (*c, z+high-.05), .24, .30, seed, COIL, .7); s.b.rule(lambda C, n: (np.hypot(C[:, 0]-c[0], C[:, 1]-c[1]) < r+.05) & (C[:, 2] > z+.42), COIL, lambda P, N: np.clip(1.05-.55*np.exp(-((P[:, 2]-z-high)/.5)**2)-.62*np.exp(-(np.hypot(P[:, 0]-c[0]-math.cos(door)*r, P[:, 1]-c[1]-math.sin(door)*r)/.75)**2), .22, 1.)[:, None]*np.array([.92, .84, .80]))
    q = np.array([math.cos(door), math.sin(door), 0]); v = np.array([-q[1], q[0], 0]); e = np.r_[c, z]+q*(r+.62); s.m.lathe(SLIP, e-[0, 0, .10], [(.62, 0), (.40, .12), (.18, .17), (.001, .18)], 11, (.42, .40, .39)[seed % 3]); [works.pole(s.m, e+q*(.05*i-.1)+v*(.16*i-.4)+[0, 0, .10], e+q*(.5+.05*i)+v*(.2*i-.5)+[0, 0, .05], .04, WOOD, sides=6, seed=i+seed*7, col=.32) for i in range(4)]; [works.pole(s.m, np.r_[c, z+.36]+q*(r*.45)+v*x+[0, 0, h], np.r_[c, z+.36]+q*(r*.98)+v*(x*.8)+[0, 0, h], .05, WOOD, sides=6, seed=int(x*90)+30, col=.30) for x, h in ((-.2, .04), (0, .04), (.2, .04), (-.1, .13), (.1, .13))]
    o = np.array([math.cos(door), math.sin(door)]); mouth(s, np.asarray(c)+o*(r*.93), door, .76, .78, r*1.1, z+.32, lit, .22); s.soot.append((*c, z+high-.6, .5)); lit and lit != 'embers' and (s.fire('smoke', (*c, z+high+.3)), s.fires[-1].update(light=False, why='smoke')); A = np.linspace(0, math.tau, 11)[:-1]; s.m.hull([(c[0]+q*math.cos(a), c[1]+q*math.sin(a), z+h) for a in A for q, h in ((r+.35, -.2), (r+.35, .3), (r*.95, 1.), (r*.4, high))])


def climbing_kiln(s, line, r=(2., 2.3), door=None, holes=True, lit=True):
    """One kiln that climbs a hill: a hump for each point of the line (x, y, height of the ground), each opening into the next, one fire at the foot.
    door: (which hump, angle) of a way in. Returns the row of that door."""
    from houses import opening
    P = np.asarray(line, float); n = len(P); d = None
    for i, (x, y, z) in enumerate(P):
        q = r[0]+(r[1]-r[0])*i/max(n-1, 1); w = P[min(i+1, n-1)]-P[max(i-1, 0)]; w /= np.hypot(*w[:2]); h = q*1.15
        s.b.put(clay.blob((x, y, z-.2), (q, q, h+.2)), k=.35); s.b.chart(Round((x, y), q*.95, z-1, z+h+.1, q*.25, dome=True)); v = np.array([-w[1], w[0]]); A = np.linspace(0, math.tau, 11)[:-1]
        gone = door is not None and door[0] == i
        if not gone: s.m.hull([(x+q*k*math.cos(a), y+q*k*math.sin(a), z+t) for a in A for k, t in ((1., -.5), (.9, h*.4), (.35, h))])
        else:
            for a, b in zip(A, np.roll(A, -1)):
                m_ = a+((b-a) % math.tau)/2
                if abs((m_-door[1]+math.pi) % math.tau-math.pi) > .36: s.m.hull([(x+q*k*math.cos(t), y+q*k*math.sin(t), z+u) for t in (a, b) for k in (1., .55) for u in (-.4, h*.75)])
        chimney(s, (x-v[0]*q*.25, y-v[1]*q*.25), z+h-.18, .6+.1*(i % 2), .24, smoke=i % 2 == 1 or i == n-1)
        if holes and not gone:
            for sg in (-1, 1):          # the stoke holes, stopped with a plug of clay
                p = np.array([x, y])+v*sg*q*.93; s.b.put(clay.blob((*p, z+.75), .36), k=.10); s.b.dig(clay.blob((*(p+v*sg*.34), z+.75), .20), k=.05); s.soot.append((*(p+v*sg*.2), z+.7, .4))
        if gone: a = door[1]; o = np.array([math.cos(a), math.sin(a)]); s.b.put(clay.door((x+o[0]*(q*.75), y+o[1]*(q*.75), z), a+math.pi/2, 2.1, 2.5, 1.5, low=.3), k=.3); d = opening(s, (x+o[0]*(q*.75+.75), y+o[1]*(q*.75+.75), z), a, 1.3, 2.05, leaf='LeafLow', deep=.7)
    w = P[0]-P[1]; a = math.atan2(w[1], w[0]); o = np.array([math.cos(a), math.sin(a)]); mouth(s, P[0][:2]+o*(r[0]+.45), a, 1.1, 1.15, 1.6, P[0][2], lit, .34); return d


def oven(s, c, z=0., door=-math.pi/2, r=.72, stand=.75, lit=True):
    """A bread oven on a clay stand, wood kept under it."""
    o = np.array([math.cos(door), math.sin(door)]); s.b.put(clay.block((*c, z+stand/2-.1), (r*2.3, r*2.2, stand+.2), door+math.pi/2, .14), k=.12); s.b.put(clay.blob((*c, z+stand+.05), (r, r, .72)), k=.12); p = np.asarray(c)+o*(r*1.12); s.b.dig(clay.door((*p, z), door+math.pi/2, .62, .56, .95, low=-.03), k=.06); mouth(s, np.asarray(c)+o*r*.93, door, .52, .46, .8, z+stand, lit, .14)
    e_ = np.r_[np.asarray(c)+o*r*.55, z+stand]; s.m.lathe(SLIP, e_, [(.24, -.02), (.18, .03), (.07, .05), (.001, .05)], 11, .36); [works.pole(s.m, e_+np.r_[o, 0]*(.02*i)+np.r_[-o[1], o[0], 0]*(.09*i-.13)+[0, 0, .05], e_-np.r_[o, 0]*(.20-.03*i)+np.r_[-o[1], o[0], 0]*(.06*i-.05)+[0, 0, .08], .026, WOOD, sides=6, seed=i, col=.22) for i in range(4)]
    if lit: s.fires[-1].update(kind='cook', width=.56); q_ = np.asarray(c)-o*r*.25; collar(s.m, (*q_, z+stand+.70), .12, .20, 5, RED, .7); s.fire('smoke', (*q_, z+stand+.95)); s.fires[-1].update(light=False, why='smoke')
    v = np.array([-o[1], o[0]]); [works.pole(s.m, (*(p-o*.50+v*x), z+.08+h), (*(p-o*.02+v*x), z+.09+h), .055*(1+.35*math.sin(i*2.3)), WOOD, sides=8, seed=int(x*50)+i, col=.62+.22*math.sin(i*3.1)) for i, (x, h) in enumerate(((-.18, 0), (-.05, 0), (.09, .0), (.2, .02), (-.11, .1), (.03, .1), (.14, .11)))]
    s.m.solid((*c, z+stand/2), (r*2.3, r*2.1, stand), door+math.pi/2); s.m.solid((*c, z+stand+.3), (r*1.4, r*1.4, .7), door)


def smoke_stack(m, at, r=.2, high=1.2): collar(m, at, r, high)


def hearth(s, at, a, z=0., r=.92, high=1.5, top=3.4, lit=True, id='hearth', wood=True, pot=False):
    """A hearth of clay with a hood drawn in to a flue: a high fire bed under a round arch, wood kept beneath it. at: the middle of its back foot, by the wall; a: the way it looks."""
    o = np.array([math.cos(a), math.sin(a), 0.]); c = np.r_[np.asarray(at, float)[:2], z]; yaw = a+math.pi/2
    s.b.put(clay.blob(c+[0, 0, .55], (r, r, high-.5)), clay.drum(c[:2], r*.98, z-.3, z+.6, 0., .06, soft=.12), k=.2)
    def flue(P): h = np.clip((P[:, 2]-z-high*.55)/(top-high*.55), 0, 1); return np.maximum(np.hypot(P[:, 0]-c[0]+o[0]*.25*h, P[:, 1]-c[1]+o[1]*.25*h)-(r*.62*(1-h)**1.6+.27), z+high*.5-P[:, 2])
    s.b.put(clay.Shape(flue, (*(c[:2]-r), z+high*.5), (*(c[:2]+r), z+top+.6)), k=.2); p = c+o*(r*.80)
    s.b.dig(clay.door(p-o*.15+[0, 0, .52], yaw, 1.02, .78, 1.05), k=.08); s.b.flat(clay.block(p-o*.18+[0, 0, .45], (1.14, 1.0, .12), yaw, .01), cut=s.b.air, k=.0)
    if wood: s.b.dig(clay.door(p+[0, 0, .05], yaw, .66, .34, .8), k=.05); v = np.array([-o[1], o[0], 0]); [works.pole(s.m, p-o*.45+v*x+[0, 0, .10+h], p+o*(.06+.05*math.sin(i*2.7))+v*x+[0, 0, .10+h], .05*(1+.35*math.sin(i*1.9)), WOOD, sides=8, seed=i, col=.62+.22*math.sin(i*3.3)) for i, (x, h) in enumerate(((-.2, 0), (-.08, .0), (.05, .01), (.18, 0), (-.13, .09), (.0, .09), (.12, .09)))]
    edge = clay.door(p-o*.15+[0, 0, .50], yaw, 1.10, .86, 1.3); s.b.rule(lambda C, n: (edge(C.astype('f4')) < 0) & ((C-p) @ o < .12), getattr(s, 'wall', RED), SOOT, edge); s.soot.append((*(p+o*.12)[:2], z+1.05, .5))
    g = np.random.default_rng(int(abs(c[0]*31+c[1]*7))); b = p-o*.20+[0, 0, .53]; w_ = np.array([-o[1], o[0], 0]); s.m.lathe(SLIP, b-[0, 0, .03], [(.40, 0), (.30, .035), (.12, .05), (.001, .05)], 11, .16); [works.pole(s.m, b+w_*(.30*math.cos(q))+o*.22*math.sin(q)+[0, 0, .05], b-w_*.10*math.cos(q)+[0, 0, .11+.03*n], .030+.016*abs(math.sin(n*2.1)), WOOD, sides=8, seed=n+3, col=np.array([.13, .115, .11])*(1+.9*(n % 3 == 0))) for n, q in enumerate((.2, .9, 1.6, 2.7, 3.6, 4.4, 5.3))]
    if pot: import living; [living.turned(s.m, TROD, [(.055, -.02), (.05, .06), (.001, .07)], .5, 7, b+w_*(.17*math.cos(q))+o*.17*math.sin(q), lump=.1, seed=int(q*9)) for q in (.5, 2.6, 4.7)]; getattr(s, 'fit', s.m).add(living.kettle(.155), b+[0, 0, .06+2.35*.155])          # it stands on three stones in the embers
    import living; getattr(s, 'fit', s.m).add(living.embers(.30, int(abs(c[0]*7))), b+[0, 0, .012])
    if lit: s.fire('cook', (*(p-o*.20)[:2], z+.53), .62, light_at=[round(float(q), 3) for q in p+o*.75+[0, 0, .95]], id=id)
    A = np.linspace(0, math.tau, 9)[:-1]; s.m.hull([(c[0]+r*math.cos(t), c[1]+r*math.sin(t), z+h) for t in A for h in (0, .5)]); s.m.hull([(c[0]-o[0]*.35+r*.6*math.cos(t), c[1]-o[1]*.35+r*.6*math.sin(t), z+h) for t in A for h in (.5, 1.9)]); getattr(s, 'levels', set()).update({z+.51})
    if hasattr(s, 'hold'): s.hold(id, 'hearth', c+o*(r*.2), a-math.pi/2, (2*r, 2*r, 1.6), z)
    return p
