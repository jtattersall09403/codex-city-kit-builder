"""What look.py draws: every piece where it stands, the ground, the pool and the rain ponds. Held pieces are not drawn: no stand-in is ever in a picture."""
import math
import os

import numpy as np

import leaves
import models
import plan
from stock import mesh


def make():
    P = {k: m.merged() for k, m in models.pieces().items()}
    if os.environ.get("FAR"):       # as the game shows it from other cells
        import far
        P.update({k: m.merged() for k, m in far.pieces().items()})
    R = [(k, x, y, a, z, 1.) for k, x, y, a, z, _ in plan.site()]
    P = {k: v for k, v in P.items() if k in {r[0] for r in R}}
    T = plan.land()
    M = mesh.Mesh()
    wet = np.clip((T[..., 2]-.05)/.35, 0, 1)[..., None]
    M.tris("ground", T, T[..., :2]/6, (1-wet)*np.array([.75, .62, .62])+wet*np.array([1., 1., 1.])*(.86+.09*np.sin(T[..., :1]*.31+np.sin(T[..., 1:2]*.23)*2)*np.sin(T[..., 1:2]*.27+1)+.05*np.sin(T[..., :1]*.9+T[..., 1:2]*1.3)))
    W = mesh.Mesh()
    W.quad("water", (-400, -400, 0), (500, -400, 0), (500, 400, 0), (-400, 400, 0))
    for x, y, z, r in plan.ponds():
        A = np.linspace(0, math.tau, 25)[:-1]
        W.poly("rain", [(x+r*math.cos(t), y+r/1.15*math.sin(t), z) for t in A])
    P.update(Ground=M.merged(), Water=W.merged())
    return dict(pieces=P, refs=R+[("Ground", 0, 0, 0, 0, 1.), ("Water", 0, 0, 0, 0, 1.)])


def lamps(S, night):
    """The lamps the plan asks for, as plain points of light."""
    for x, y, z, power, colour in plan.lamps():
        L = S.b.data.lights.new("lamp", "POINT")
        L.energy, L.color, L.shadow_soft_size = power*(1. if night else .5), colour, .12
        o = S.b.data.objects.new("lamp", L)
        o.location = (x, y, z)
        o.visible_glossy = False
        S.s.collection.objects.link(o)
