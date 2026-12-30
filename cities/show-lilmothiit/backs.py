"""python cities/show-lilmothiit/backs.py [scene ...]     Every one-sided face whose back somebody can see, room by room and outside each scene (lite.faces.backs).
The export runs cured() before it writes a model. What is left here are slivers at the rims of things, found from another point each time: over 40 in one place, or one over a square metre, is a fault.
The leaves are not asked with lite.leaves: ours turn on a post at their own foot. Each is opened and walked by tools/explore.py --walk and stands in a view."""
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import build
import land
import rec
import den_stock as D
from lite import faces

TWO = {k for k, v in D.LOOKS.items() if v.get("two")}|{D.MURAL}                 # a painting lies on its wall: nobody sees its back


def world(p):
    T, who = [], []
    for k, x, y, a, z in p.placed:
        for mat, rows in p.pieces[k].parts.items():
            if mat == D.COVER:                              # grass and thatch ends: air to the eye
                continue
            for r in rows:
                q = np.asarray(r[0], float).reshape(-1, 3) @ rec.spin(a).T+(x, y, z)
                T.append(q.reshape(-1, 3, 3))
                who += [(k, mat)]*len(T[-1])
    return np.concatenate(T), who


def stood(T, P):
    """The eyes at a man's height over points P that have air to stand in: 1.7 m clear, and not inside a thing."""
    S = faces._scene(T)
    N = np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0])
    O = (P+[0, 0, .12]).astype("f4")
    up = np.tile(np.array([0, 0, 1.], "f4"), (len(O), 1))
    h, d = S.run(O, up), S.run(O, up, query="DISTANCE")
    ok = (h < 0) | ((d > 1.6) & (N[np.maximum(h, 0), 2] < 0))
    E = P[ok]+[0, 0, 1.55]
    g = np.random.default_rng(2)                            # an eye that meets backs all round stands inside the earth or a wall, where nobody can
    d = g.normal(size=(len(E), 96, 3))
    d /= np.linalg.norm(d, axis=-1, keepdims=True)
    h = S.run(np.repeat(E, 96, 0).astype("f4"), d.reshape(-1, 3).astype("f4"))
    b = (h >= 0) & (np.sum(N[np.maximum(h, 0)]*d.reshape(-1, 3), -1) > 0)
    E = E[b.reshape(-1, 96).sum(1) < .30*np.maximum((h >= 0).reshape(-1, 96).sum(1), 12)]
    return np.concatenate([E, E-[0, 0, .75]])


def grid(P, step):
    return P[np.unique(np.round(P/step), axis=0, return_index=True)[1]]


def eyes_in(r, T):
    N = np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0])
    L = np.maximum(np.linalg.norm(N, axis=1), 1e-9)
    return stood(T, grid(T[(N[:, 2]/L > .93) & (L > .04)].mean(1), .9))


def eyes_out(k, T):
    cx, cy = land.AT[k]
    g = np.arange(-40, 41, 2.2)
    P = np.array([(cx+x, cy+y, float(land.ground(cx+x, cy+y))) for x in g for y in g])
    N = np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0])
    L = np.maximum(np.linalg.norm(N, axis=1), 1e-9)
    return stood(T, np.concatenate([P, grid(T[(N[:, 2]/L > .95) & (L > .06)].mean(1), 1.5)]))


def cure(p, E):
    """Faces turned or doubled in the pieces themselves where an eye meets a back. The sheets that are drawn from both sides stay as they are."""
    keep = {(k, mat): list(m.parts[mat]) for k, m in p.pieces.items() for mat in m.parts if mat in TWO}
    refs = [(q[0], (q[1], q[2], q[4]), q[3], (1., 1., 1.), q[0]) for q in p.placed]
    got = faces.repair(p.pieces, refs, E, D.CUT, 1400, 4, .01)               # what is behind a painting or a net is seen through its holes, so those do not stand in the way
    for (k, mat), rows in keep.items():
        p.pieces[k].parts[mat] = rows
    for _ in range(5):                                      # what is still found, face by face, gets its other side
        T, who = world(p)
        found = [t for t in faces.backs(T, E) if who[t][1] not in TWO]
        if not found:
            break
        starts = {}
        at = 0
        for k, *_q in p.placed:                             # where each placing's faces begin in T
            for mat, rows in p.pieces[k].parts.items():
                if mat != D.COVER:
                    starts[at] = (k, mat)
                    at += sum(len(r[0]) for r in rows)
        S = np.array(sorted(starts))
        todo = {}
        for t in found:
            a = S[S.searchsorted(t, "right")-1]
            todo.setdefault(starts[a], set()).add(int(t-a))
        for (k, mat), I in todo.items():
            rows, n, new = p.pieces[k].parts[mat], 0, []
            for P, U, C, N in rows:
                i = [q-n for q in I if n <= q < n+len(P)]
                n += len(P)
                if i:
                    C = np.broadcast_to(C, np.shape(P))
                    new.append((np.asarray(P)[i][:, ::-1], np.asarray(U)[i][:, ::-1], C[i][:, ::-1], -np.asarray(N)[i][:, ::-1]))
            rows += new
            got["closed"] = got.get("closed", 0)+sum(len(q[0]) for q in new)
    return got


def _cure(row):
    p, k = row
    return p.pieces, cure(p, eyes_out(k, world(p)[0]) if k else eyes_in(p, world(p)[0]))


class Part:
    """The pieces of the site that stand by one scene."""
    def __init__(self, s, k):
        self.placed = [q for q in s.placed if min(land.AT, key=lambda n: np.hypot(q[1]-land.AT[n][0], q[2]-land.AT[n][1])) == k]
        self.pieces = {q[0]: s.pieces[q[0]] for q in self.placed}


def cured(s, rooms, keys):
    """Every model of the site and of its rooms with no back to be seen: {key: mesh}. A model that stands in several places keeps the version with most faces."""
    todo = [(Part(s, k), k) for k in keys]+[(r, None) for r in rooms]
    out = {}
    with ProcessPoolExecutor(4) as ex:
        for pieces, got in ex.map(_cure, todo):
            for k, m in pieces.items():
                if k not in out or m.count > out[k].count:
                    out[k] = m
    return out


def look(name, T, who, E):
    got = [t for t in faces.backs(T, E) if who[t][1] not in TWO]
    C = Counter(who[t] for t in got)
    out = [f"{name}: {len(E)} eyes, {len(got)} backs seen"]
    for k, n in C.most_common(30):
        t = max((t for t in got if who[t] == k), key=lambda t: np.linalg.norm(np.cross(T[t, 1]-T[t, 0], T[t, 2]-T[t, 0])))
        out.append(f"   {n} of {k[0]} {k[1]}, the largest {np.linalg.norm(np.cross(T[t, 1]-T[t, 0], T[t, 2]-T[t, 0]))/2:.3f} m2 at {np.round(T[t].mean(0), 2).tolist()}")
    return out, len(got)


def one(k):
    say, bad = [], 0
    for r in build.rooms(k):
        T, who = world(r)
        E = eyes_in(r, T)
        got = cure(r, E)
        o, n = look(f"{r.name} {got}", *world(r), E)
        say, bad = say+o, bad+n
    s = build.site([k])
    T, who = world(s)
    E = eyes_out(k, T)
    got = cure(s, E)
    o, n = look(f"outside {k} {got}", *world(s), E)
    say, bad = say+o, bad+n
    return say, bad


if __name__ == "__main__":
    keys = build.have(sys.argv[1:])
    with ProcessPoolExecutor(3) as ex:
        R = list(ex.map(one, keys))
    print("\n".join(x for r in R for x in r[0]))
    sys.exit(bool(sum(r[1] for r in R)))
