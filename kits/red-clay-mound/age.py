"""What years do to clay: damp that climbs from the floor and drips, soot over every fire, floors stained where things stood, no two arm-lengths of a wall the same.

    age.wear(m, seed, foot, soot=[(x, y, z, reach)], damp=.8, high=.45, stain=.5, mottle=.16)

It darkens the colour of the corners of a skin that is made already, so it costs nothing, and runs over a frieze and a patch of plaster as it would.
foot(x, y): the height of the floor under a point. damp: how dark the wet foot of a wall is, high: how far it climbs, in metres."""
import numpy as np

from lite.rock import _noise

WET, SOOT, STAIN = np.array([.40, .44, .31]), np.array([.15, .13, .12]), np.array([.58, .52, .46])
ease = lambda v: np.clip(v, 0, 1)**2*(3-2*np.clip(v, 0, 1))


def wear(m, seed, foot, soot=(), damp=.7, high=.45, stain=.5, mottle=.15, tint=WET):
    def f(P, N):
        P = np.asarray(P, float); big, small = _noise(P*[1, 1, .8], seed+1, 1.9, 3), _noise(P, seed+2, .42, 3); out = (1+mottle*big+.55*mottle*small)[:, None]*np.ones(3)
        h = P[:, 2]-np.asarray(foot(P[:, 0], P[:, 1]), float); up = np.abs(N[:, 2]) < .72; a = P*[1, 1, 0]; run = _noise(a, seed+3, .30, 2); top = high*(1+.55*_noise(a, seed+4, 1.4, 2)+.55*np.maximum(run, 0)); q = damp*ease((top-h)/.22)*up; out = out*(1-q[:, None])+out*tint*q[:, None]
        q = damp*.8*np.exp(-((h-top)/.045)**2)*up*(h > .05); out = out*(1+.22*q[:, None])          # the pale line of salt the wet leaves at its edge
        q = stain*ease((_noise(P*[1, 1, .2], seed+5, 1.1, 3)-.10)/.30)*(N[:, 2] > .6); out = out*(1-q[:, None])+out*STAIN*q[:, None]
        for x, y, z, r in soot: d = P-[x, y, z]; d[:, 2] *= np.where(d[:, 2] > 0, .50, 1.5); q = .88*np.exp(-(np.linalg.norm(d, axis=1)/(r*1.25))**2)*(1+.35*small); q = np.clip(q, 0, .92)[:, None]; out = out*(1-q)+out*SOOT*q
        return out
    m.shade(f); return m
