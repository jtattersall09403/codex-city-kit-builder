"""The room of hands: a low winding chamber of root, 28 metres from the way in to the wall at its end. The tree practises hands here.

Metres from the foot of the way in, which looks along +y. One surface, asked by its length s and the angle f over the floor (0 on the right hand,
pi on the left), carries everything: the wall, the roots that run over it and the hands. Nine kinds of hand and four lengths of wall.
"""
import functools
import json
import math

import numpy as np

from stock import AMBER, HERE, SKIN, STRAND, Body, V, close, mesh, tube, unit
from chamber import Chamber  # noqa: I001
from grown import sheet
from hands import hand

LINE = [(0, 0), (.1, 3.2), (1.9, 7.2), (1.3, 11.6), (-1.7, 15.2), (-2.5, 19.4), (-.4, 23.2), (2.9, 25.6)]
SHAFT = 14.6                 # where the light comes in from above


def wide(s):
    return (1.78+.30*np.sin(s*.62+.5)+.16*np.sin(s*1.37)+.42*np.clip((s-20)/5, 0, 1))*(.84+.16*np.clip(s/1.6, 0, 1)), 2.66+.12*np.sin(s*.9+1)+.10*np.sin(s*.41)


C = Chamber(LINE, wide, 17, short=.7)
C.shade = lambda s: .43+.15*np.exp(-((np.asarray(s, float)-SHAFT)/4.0)**2)+.22*np.exp(-(np.asarray(s, float)/4.5)**2)
END, LEN = C.end, C.len
CUTS = C.cuts = [0., 7.4, 14.0, 20.6, END]
mid, along, half, skin, inward, shade = C.mid, C.along, C.half, C.skin, C.inward, C.shade


def length(i):
    """One of the four lengths of the chamber: wall, floor and the roots on it."""
    M = mesh.Mesh()
    s0, s1 = CUTS[i], CUTS[i+1]
    rim = C.wall(M, s0, s1, hole=(SHAFT, math.pi/2) if i == 2 else None)
    if i == 2:
        shaft(M, rim)
    C.floor(M, s0, s1)
    C.ribs(M, s0, min(s1, END-1.2), seed=60+i, clear=(END-3.1,))
    if i == 3:
        for k in range(5):          # amber in the wood at the far end
            S = np.linspace(END-4.0-.4*(k*3 % 7), END-.9, 5)
            C.vein(M, S, .40+k*.58+.18*np.sin(S*1.9+k), .015+.0015*(k*5 % 7), n=17, mat=AMBER, col=1., tip=.3)
    C.solids(M, s0, min(s1, END-.3))
    if i == 0:
        C.opening(M)
    return M


def shaft(M, R):
    """The way the light comes: a crooked pipe between roots, up to where it is lost to sight."""
    R = np.vstack([R, R[:1]])
    c = R[:4].mean(0)
    P = np.array([R, (R-c)*.92+c+(.04, .02, .55), (R-c)*.80+c+(.18, .10, 1.2), (R-c)*.72+c+(.45, .18, 1.9), (R-c)*.6+c+(.62, .2, 2.8)])
    axis = P[:, :4].mean(1)[:, None]
    UV = np.stack([np.broadcast_to(np.arange(5)[:, None]*.7, (5, 5)), np.broadcast_to(np.arange(5)[None]*.6, (5, 5))], -1)/2.4
    sheet(M, STRAND, P, UV, unit(axis-P), np.array([.8, .85, .9, .95, 1.])[:, None]*np.ones((1, 3)))
    for i in range(5):          # fine roots that hang into the light
        a = i*1.3
        p = c+np.array([.34*math.cos(a), .34*math.sin(a), .25])
        d = .45+.25*math.sin(i*2.2)
        tube(M, [p, p+(.02, .03, -d*.5), p+(.05*math.cos(i), .02, -d)], [.022, .017, .006], 3, STRAND, .9)


# --- the wall at the end
def corner():
    """Where the wall with the two sockets stands: a point on the floor in the middle between them, and the way it looks (an angle)."""
    t = along(END-2.4)
    a = math.atan2(-t[1], -t[0])+.42          # it looks back into the room, a little to one side
    m = mid(END-1.15)
    d = V(math.cos(a), math.sin(a))
    s = V(-d[1], d[0])
    return m-s*.10, a


def sockets(M):
    """The wall of the furthest corner. Two holes 0.45 over the floor and 0.4 apart, 0.16 wide and 0.35 deep, with root closed round each."""
    p, a = corner()
    B = Body(77)
    face = lambda Q: -.02-.05*np.sin(Q[:, 0]*3.1+.6)*np.clip(Q[:, 2]-.8, 0, 1)-.04*np.sin(Q[:, 0]*6+Q[:, 2]*2)*np.clip(abs(Q[:, 0])-.35, 0, 1)+.16*np.clip(abs(Q[:, 0])-.75, 0, 2)**1.3+.13*np.clip(Q[:, 2]-1.25, 0, 2)**1.5
    B.add(lambda Q: np.maximum(np.maximum(Q[:, 1]-face(Q), -.62-Q[:, 1]), abs(Q[:, 0])-2.7), 0)
    ways = []
    for q in (-1, 1):
        R = [(q*.20+.112*math.cos(t), .012, .45+.112*math.sin(t)) for t in np.linspace(0, 2*math.pi, 9)]
        B.limb(R, [.036]*9, .03)
        for way, r in (([(.27, .0, .52), (.52, .02, .80), (.60, .02, 1.35), (.34, .04, 2.0), (.22, .30, 2.8)], [.05, .065, .06, .055, .05]), ([(.31, .0, .47), (.72, .0, .62), (1.15, .06, 1.15), (1.75, .28, 1.75), (2.4, .7, 2.2)], [.045, .06, .06, .065, .06]),
                       ([(.24, .0, .34), (.34, .03, .14), (.62, .04, -.15)], [.045, .06, .07]), ([(.31, 0, .40), (.80, .02, .30), (1.35, .12, .22), (2.3, .5, .35)], [.035, .05, .06, .06])):
            B.limb([(q*x*(1+.10*q*i/4), y, z*(1+.05*q*(i > 1))) for i, (x, y, z) in enumerate(way)], r, .05, n=9)
    for q in (-1, 1):
        B.cut(lambda Q, q=q: np.maximum(np.hypot(Q[:, 0]-q*.20, Q[:, 2]-.45)-.08, -.35-Q[:, 1]), .012)
    up = Body(1).limb([(0, -.4, -.3), (0, -.4, 3.2)], [.5, .5], n=2)
    T, N = B.solid(.04, 660, lo=(-2.6, -.6, -.12), hi=(2.6, .9, 3.2), agg=4, keep=lambda c: (c[:, 1] > -.5) & (c[:, 2] > -.08) & (abs(c[:, 0]) < 2.5) & (c[:, 2] < 3.1))
    UV = B.bark(T, STRAND, [up]+B.limbs)
    dark = np.clip(1+(T[..., 1:2]+.10).clip(-1, 0)*3.4, .12, 1)*np.array([.85, .85, .85])
    c, s = math.cos(a-math.pi/2), math.sin(a-math.pi/2)
    R = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.]])
    M.tris(STRAND, T @ R.T+(*p, 0), UV, dark, N @ R.T)
    X = np.array([(q*2.4, -.46, z) for z in (-.1, 3.0) for q in (1, -1)]) @ R.T+(*p, 0)          # behind it, so that no light comes through a split
    M.grid(STRAND, X.reshape(2, 2, 3), np.array([[(0, 0), (3, 0)], [(0, 2), (3, 2)]], float), .16)
    M.hull(np.array([(x, y, z) for x in (-2.0, 2.0) for y in (-.45, 0) for z in (0, 2.2)]) @ R.T+(*p, 0))


# --- the hands. size, what it costs, how it is made; worst first
KINDS = [dict(n=2, thumbs=1, size=.29, sides=3, segs=2, fan=.30, wide=1.05, fat=.125, uneven=.08, lengths=(1.05, .90), point=True), dict(n=0, thumbs=1, fused=.42, size=.31, sides=3, segs=1, wide=1.3, point=True), dict(n=0, thumbs=0, fused=.95, size=.29, sides=3, segs=2, wide=.85),
         dict(n=3, thumbs=0, size=.30, sides=3, segs=2, fan=.52, uneven=.15, point=True, lengths=(1.2, 1.4, 1.15), fat=.066), dict(n=3, thumbs=1, size=.33, sides=3, segs=2, fan=.62, uneven=.1, point=True, lengths=(1.25, 1.45, 1.2), fat=.066, wide=1.1),
         dict(n=9, thumbs=0, size=.29, sides=3, segs=2, fan=1.0, uneven=.12, point=True), dict(n=6, thumbs=1, size=.25, sides=3, segs=2, fan=.5, uneven=.18, point=True),
         dict(n=4, thumbs=1, size=.235, sides=3, segs=2, fan=.32, uneven=.05, point=True), dict(n=4, thumbs=1, size=.172, sides=4, segs=3, fan=.22, point=True)]
WHERE = [(0, 9.5), (0, 12), (7, 14.5), (1, 18), (1, 20), (10.5, 21), (13, 24), (16.5, END-1.6), (21.8, END-1.6)]
FINDS = [("a", 3.4, 1), ("b", 6.6, 2.55), ("c", 9.6, .62), ("d", 12.4, 2.6), ("e", 16.4, .60), ("f", 18.7, 2.62), ("g", 21.6, .55), ("h", 23.6, 2.55)]          # id, where along, where round


def one(M, k, s, f, curl, seed, roll, lean, reach=None, **over):
    """A hand of kind k out of the wall at (s, f)."""
    g = np.random.default_rng(seed)
    p, n = C.face(s, f), inward(s, f)
    t = np.append(along(s), 0)
    up = unit(np.cross(n, t))
    up = up if up[2] > 0 or abs(up[2]) < .1 else -up
    d = unit(n+lean[0]*t+lean[1]*up)
    q = {**KINDS[k], **over}
    size = q.pop("size")*(1 if k == 8 else g.uniform(.86, 1.18))
    palm = unit(np.cos(roll)*up+np.sin(roll)*t)
    w = reach if reach is not None else g.uniform(.14, .32)
    if 1.0 < f < math.pi-1.0:            # overhead it stays short, out of the way of a person's head
        w = .11
    r = .150*size if k == 8 else .092*size
    side = 1 if g.random() < .5 else -1
    c = g.uniform(.92, 1.)
    root = dict(at=p, n=n, knee=p+unit(n+.6*d)*min(.10, w*.75), wall=lambda D: C.beside(s, f, D), shade=float(shade(s)))
    a, b = hand(M, p+d*w, d, palm, q.pop("side", side), size=size, curl=curl, wrist=r, seed=seed, col=c, back=root, **q)
    return a, b, d, size


@functools.lru_cache(None)
def placed():
    """Every hand: (kind, s, f, curl, seed, roll, lean, id). The finds and the last pair first, then the walls are filled, thick in some places and bare in others."""
    g = np.random.default_rng(23)
    out, P = [], []
    kind = lambda s: next(k for k in (8, 7, 6, 5, 4, 3, 1) if WHERE[k][0] <= s < WHERE[k][1] and k != 8) if s > 6 else 1
    for i, s, f in FINDS:
        k = 1 if s < 5 else 4 if s < 11 else 6 if s < 17.5 else 7
        out.append((k, s, f, .80, 900+ord(i), math.pi*.5 if False else .25, (0., .10), "hand."+i))
        P.append((*skin(s, f, .15), .34))
    p, a = corner()
    # the scarred one, open, at the height of a person's own hands, beside the wall at the end
    out.append((8, END-3.1, .56, .10, 7, math.pi, (.25, 1.5), "scar.hand"))
    P.append((*skin(END-3.1, .56, .12), .34))
    want = [15, 8, 3, 21, 43, 4, 10, 17, 8]
    wall = np.array([*p, .7])
    way = mid(np.linspace(.8, END-2, 90))
    # they come out of the wall in groups, and each group reaches one way: thirty groups, now on one side, now on the other, a few overhead
    groups = [(s, (g.uniform(.42, .72) if i % 2 else math.pi-g.uniform(.42, .72)) if i % 7 != 3 else g.uniform(1.0, 2.1), g.uniform(.75, 1.25), g.uniform(-.55, .55), g.uniform(-.15, .55)) for i, s in enumerate(np.linspace(1.3, END-1.9, 30))]
    for k in np.argsort([8-i for i in range(9)]):
        lo, hi = WHERE[k]
        n = tries = 0
        while n < want[k] and tries < 6000:
            tries += 1
            near = [c for c in groups if lo-.3 < c[0] < hi+.3]
            c = near[g.integers(len(near))]
            s, f = c[0]+g.normal()*.50*c[2], c[1]+g.normal()*.24*c[2]
            if not (max(lo-.6, .75) <= s <= END-1.7) or not .14 < f < math.pi-.14 or abs(s-SHAFT) < .9 and abs(f-math.pi/2) < .5:
                continue
            q = skin(s, f, .14)
            r = KINDS[k]["size"]*.80
            if any((q[0]-a_)**2+(q[1]-b_)**2+(q[2]-c_)**2 < (r*.5+r_*.5+.01)**2 for a_, b_, c_, r_ in P) or q[2] < .22:
                continue
            if np.linalg.norm((q-wall)[:2]) < 1.05 and q[2] < 1.7:          # nothing crowds the wall at the end
                continue
            curl = g.uniform(.9, 1.) if g.random() < .16 else g.uniform(.02, .42)
            row = (k, s, f, curl, int(g.integers(1e6)), g.uniform(-2.2, 2.2), (.5*c[3]+g.uniform(-.2, .2), .5*c[4]+g.uniform(-.16, .16)))
            if s < 15:          # by the way in they stand up from the wall, open, with their palms towards whoever comes, so that nobody takes them for twigs
                row = (k, s, f, curl if curl > .5 and s > 8 else g.uniform(.02, .20), row[4], -math.pi/2+g.uniform(-.40, .40), (g.uniform(-.25, .10), g.uniform(.75, 1.35)))
            M = mesh.Mesh()
            one(M, *row)
            t = np.concatenate([v[0].reshape(-1, 3) for v in M.parts[SKIN]])
            t = t[t[:, 2] < 2.12]
            if len(t) and np.linalg.norm(t[:, None, :2]-way[None], axis=2).min() < .62:          # room to walk between them, and under them
                continue
            P.append((*q, r*1.25))
            out.append((*row, None))
            n += 1
    return tuple(out)


def unseen(P):
    """Takes off what nobody can see from anywhere they can stand: the sides of wrists and palms that face the wall."""
    from lite import faces
    line = np.concatenate([np.stack([*(mid(s)+x*half(s)[0][:, None]*np.stack([along(s)[:, 1], -along(s)[:, 0]], -1)).T, np.full(len(s), z)], -1) for s in [np.linspace(.6, END-1.5, 34)] for x in (-.55, 0, .55) for z in (.9, 1.35, 1.7)])
    p, a = corner()
    line = np.concatenate([line, [(p[0]+r*math.cos(a+b), p[1]+r*math.sin(a+b), z) for r in (.7, 1.3) for b in (-.7, -.25, 0, .25, .7) for z in (.3, .55, 1.6)]])
    T = np.concatenate([q[0] for m in P.values() for rows in m.parts.values() for q in rows])
    ok = np.zeros(len(T), bool)
    ok[list(faces.seen(T, T, line, reach=14., least=0., each=70))] = True
    ok |= (np.linalg.norm(np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]), axis=1) < .0016) & np.concatenate([np.full(len(q[0]), k == STRAND) for m in P.values() for k, rows in m.parts.items() for q in rows])          # slivers of root are too thin to be judged by three points
    ok |= np.linalg.norm(T.mean(1)-(*p, .45), axis=1) < .62          # the two sockets, to their ends
    ok |= np.linalg.norm(np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]), axis=1) > .03*(1+9e9*(((T.mean(1)[:, :2]-corner()[0]) @ V(math.cos(corner()[1]), math.sin(corner()[1]))) < -.9))          # walls and floor stay whole, but for what lies behind the last wall
    n = 0
    for m in P.values():
        for rows in m.parts.values():
            for i, q in enumerate(rows):
                k = ok[n:n+len(q[0])]
                n += len(q[0])
                rows[i] = tuple(np.asarray(a)[k] for a in q)
            rows[:] = [q for q in rows if len(q[0])]
    n = sum(close(P, line+(0, 0, d)) for d in (0, -.13))
    print(f"{(~ok).sum()} faces that nobody can see are left out, {n} thin ones are closed from behind")


def pieces():
    out = {f"Hands{i+1}": length(i) for i in range(4)}
    spots = []
    for k, s, f, curl, seed, roll, lean, name in placed():
        i = min(3, int(np.searchsorted(CUTS[1:], s)))
        M = out[f"Hands{i+1}"]
        more = dict(sides=5, segs=4, point=False) if name == "scar.hand" else {}
        a, b, d, size = one(M, k, s, f, curl, seed, roll, lean, .12 if name else None, **more)
        if name == "scar.hand":          # a ridge across the palm, from the root of the first finger to the heel
            u = unit(np.cross(d, b))
            c = a-b*size*.10
            Q = [c+u*size*q-d*size*.32*q+b*size*(.092-.10*q*q) for q in (-.21, -.08, .06, .20)]
            tube(M, Q, [.0022, .0042, .0042, .0020], 3, SKIN, .42)
        if name:
            spots.append((name, a, d, b, size))
    sockets(out["Hands4"])
    unseen(out)
    out["Hands4"].spots = spots
    return out


def record(spots):
    """rooms/RoomOfHands/room.json, and its spots in the form of spots.json."""
    p, a = corner()
    door = [0., 0., 0.]
    R = lambda *v: [round(float(q), 3) for q in v]
    end = mid(END-3.4)
    m = mid(SHAFT)
    S = [dict(id=n, need="teel-fen", kind="thing", space="RoomOfHands", at=R(*q), turn=round(math.atan2(d[0], d[1]), 4), out=R(*b), size=round(z*.42, 3),
              **{"for": "a scar goes across the palm of this one" if n == "scar.hand" else "the place in a shut hand, left empty: a small thing that sank in the marsh"}, **({} if n == "scar.hand" else dict(ours="held"))) for n, q, d, b, z in spots]
    S.append(dict(id="body.wall", need="teel-fen", kind="body", space="RoomOfHands", at=R(*p, 0), turn=round(math.pi/2-a, 4), bearing=round(math.degrees(math.pi/2-a) % 360, 1), ours="held",
                  sockets=[R(p[0]-q*.20*math.sin(a), p[1]+q*.20*math.cos(a), .45) for q in (-1, 1)], clear=1.6, **{"for": "the point on the floor midway between the two sockets, and the way that somebody sitting there would look"}))
    lights = [dict(id="shaft", kind="daylight", at=R(*(m+along(SHAFT)*0), 2.45), radius=8., colour=[.80, .90, .82], strength=2.6, shadow=True, beam=R(*m, 0.), why="the one light from above: a beam of the game's own stands here"),
              dict(id="gap", kind="glow", at=R(*mid(.75), 1.75), radius=7.5, colour=[.78, .88, .84], strength=3., why="daylight that comes in with you through the gap"),
              dict(id="amber", kind="glow", at=R(*mid(END-2.6), 1.7), radius=4.2, colour=[1., .56, .18], strength=.8, why="the amber in the root at the far end")]
    lo = np.min([skin(s, f) for s in np.linspace(0, END, 60) for f in (0, 1.57, 3.14)], 0)
    hi = np.max([skin(s, f) for s in np.linspace(0, END, 60) for f in (0, 1.57, 3.14)], 0)
    line = [R(*mid(s), 0) for s in np.linspace(1.0, END-3.2, 12)]
    room = dict(shell="RoomOfHands", title="The room of hands", operator="nobody", arrival=[*R(*mid(1.3), 0), 0.],
                doors=[dict(id="teel-fen/hands/gap", slot="RoomOfHands", kind="entry", key="ARGTeelGap", position=door, turn=round(math.pi, 4), arrival=[*R(*mid(1.3), 0), 0.], leaf=False, partner="teel-fen/slump", what="the dark between two roots, from inside")],
                refs=[dict(id=f"teel-fen/hands/{i}", key=f"ARGTeelHands{i}", pos=[0., 0., 0.], turn=0., scale=1) for i in (1, 2, 3, 4)],
                bounds=dict(lo=R(*lo), hi=R(*hi)), headroom=2.4, zones=[dict(zone="A", lo=R(lo[0], lo[1], 0), hi=R(*hi), floor=round(float(np.trapezoid(2*half(LEN)[0], LEN)), 1), headroom=2.4)],
                checks=dict(half_way=R(*m, 0), end=R(*end, 0), wall=R(*(p+1.1*V(math.cos(a), math.sin(a))), 0)), routes=dict(way=line),
                views=dict(way_in=[R(*mid(1.2), 1.62), R(*mid(7), 1.3), 24], half_way=[R(*mid(10.4), 1.62), R(*mid(16), 1.3), 24], end=[R(*mid(END-6.2), 1.62), R(*mid(END-1.4), .9), 26], back=[R(*mid(END-3), 1.62), R(*mid(END-9), 1.3), 24], mittens=[R(*(mid(3.6)+[.9, 0]), 1.62), R(*skin(5.0, 2.7)), 30], many=[R(*mid(6.2), 1.62), R(*skin(8.9, .55)), 30], good=[R(*(mid(21.6)-[.5, 0]), 1.62), R(*skin(23.0, .45)), 30], scar=[R(*(skin(END-3.1, .56, 1.05)[:2]), 1.62), R(*(skin(END-3.1, .56, .15)+(0, 0, .12))), 40], shut=[R(*skin(16.4, .75, 1.3)[:2], 1.62), R(*skin(16.4, .60, .2)), 38]),
                lights=lights, fires=[], plants=[], uses=[], serves=[], walls=[], people=[],
                reserves=[dict(role="held body", id="body.wall", position=[*R(*p, 0), round(a+math.pi/2, 4)], extent=[.9, .9, 1.1], built=False)],
                built=dict(by="the tree", **{"for": "nobody: it is where the tree practises hands"}))
    return room, S


def write():
    P = pieces()
    room, S = record(P["Hands4"].spots)
    d = HERE/"draft"/"rooms"/"RoomOfHands"
    d.mkdir(parents=True, exist_ok=True)
    (d/"room.json").write_text(json.dumps(room, indent=1)+"\n")
    (d/"spots.json").write_text(json.dumps(S, indent=1)+"\n")
    n = placed()
    # room to walk: how far from the middle of the way the nearest thing is, under 2.1 metres
    q = np.concatenate([r[0].reshape(-1, 3) for m in P.values() for r in m.parts.get(SKIN, [])])
    q = q[(q[:, 2] < 2.1) & (q[:, 2] > .1)]
    free = np.min(np.linalg.norm(q[:, None, :2]-mid(np.linspace(.8, END-2, 300))[None], axis=2))
    assert free > .55, f"a hand is {free:.2f} m from the middle of the way"
    print(f"{2*free:.2f} m clear between the hands,", len(n), "hands,", sum(m.count for m in P.values()), "triangles:", {k: (m.count, len(m.parts)) for k, m in P.items()}, "kinds", [sum(q[0] == k for q in n) for k in range(9)], f"{END:.1f} m long, half widths {half(np.linspace(1, END-2.5, 40))[0].min():.2f} to {half(np.linspace(1, END-2.5, 40))[0].max():.2f}")


if __name__ == "__main__":
    write()
