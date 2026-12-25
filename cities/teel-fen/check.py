"""python cities/teel-fen/check.py     Can anybody see the back of a face, outside or in the room of hands? And does an arm cross the line walk below 2.1 metres?"""
import json
import math

import numpy as np

import models
import plan
import room
from lite import faces
from stock import HERE, MOSS, double


def turned(m, x=0., y=0., a=0., z=0.):
    T = np.concatenate([q[0] for k, rows in m.parts.items() if k != MOSS for q in rows])
    c, s = math.cos(a), math.sin(a)
    return T @ np.array([[c, s, 0], [-s, c, 0], [0, 0, 1.]])+(x, y, z)


def outside():
    P = models.finished()
    T, own = [], []
    for k, x, y, a, z, _ in plan.seated():
        if k in P:
            T.append(turned(P[k], x, y, a, z))
            own += [k]*len(T[-1])
    eyes = models.eyes(P)
    return np.concatenate(T), own, np.array(eyes)


def inside():
    P = room.pieces()
    T = [turned(m) for m in P.values()]
    s = np.linspace(.8, room.END-1.8, 40)
    eyes = [(*(room.mid(q)+o*np.array([room.along(q)[1], -room.along(q)[0]])), z) for q in s for o in (-.5, 0, .5) for z in (.9, 1.65)]
    return np.concatenate(T), [k for k, t in zip(P, T) for _ in t], np.array(eyes)


if __name__ == "__main__":
    for name, (T, own, eyes) in (("outside", outside()), ("inside", inside())):
        twice = double(T)
        B = {i: e for i, e in faces.backs(T, eyes).items() if not twice[i]}
        n = {}
        for i in B:
            n[own[i]] = n.get(own[i], 0)+1
        print(name, len(T), "faces,", len(eyes), "eyes,", len(B), "backs seen", n)
        for i in list(B)[:12]:
            print("  ", own[i], T[i].mean(0).round(2), "from", np.round(eyes[B[i]], 1))
    W = np.array(json.loads((HERE/"draft"/"walk.json").read_text())["line"])[:, :2]
    T, own, _ = outside()
    q = T.reshape(-1, 3)
    h = q[:, 2]-plan.ground(q[:, 0], q[:, 1])
    k = (h > .3) & (h < 2.1)
    print(f"nearest thing under 2.1 metres to the line walk: {np.linalg.norm(q[k][:, None, :2]-W[None], axis=2).min():.2f} metres")
