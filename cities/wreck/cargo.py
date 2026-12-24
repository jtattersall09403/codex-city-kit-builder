"""Rice sacks: swollen, slumped, sprouted. A sack is a pillow of 72 to 110 triangles; its shoots are cards of the growth sheet."""
import math
import numpy as np
from lite import craft
from sheets import fibre, wood, metal
from paint import CELL

SACK = craft.Stock('sack', fibre.rows(), 2.); HULL = craft.Stock('hull', wood.rows(), 2.); IN = craft.Stock('lining', wood.rows(), 2.)
IRON = craft.Stock('iron', metal.rows(0), .5, 'iron', metal.EDGED)
SIZE = (.86, .54, .27)


def cell(name, U):
    a, b, c, d = CELL[name]; U = np.asarray(U, float); return np.stack([a+(c-a)*U[..., 0], b+(d-b)*U[..., 1]], -1)


def sack(m, at, turn, size=SIZE, up=(0, 0, 1), seed=0, fat=1., col=1., fine=True):
    """A full sack lying on `at` (the middle of its underside), along `turn`; its mouth is tied at the +x end."""
    g = np.random.default_rng(seed); a, b, h = np.array(size)/2; nu, nv = (9, 9) if fine else (7, 8)
    u, v = np.linspace(-1, 1, nu), np.linspace(0, math.tau, nv); e = .42
    r = (1-np.abs(u)**3.4)**.5; r[0] = r[-1] = .10; r[-2] *= .92
    cy, sy = np.cos(v), np.sin(v); q = lambda w: np.sign(w)*np.abs(w)**.72
    lump = 1+.07*g.normal(size=(nu, nv)); lump[:, -1] = lump[:, 0]
    X = np.broadcast_to((u*a)[:, None], (nu, nv)).copy(); X[-1] += .05
    Y = b*r[:, None]*q(cy)*lump*(1+.04*fat); Z = h*r[:, None]**e*q(sy)*lump; Z = np.maximum(Z, -h*.93); Z += h-.35*h*(np.abs(u)**4)[:, None]
    up = craft.unit(up); f = np.array([math.cos(turn), math.sin(turn), 0.]); f = craft.unit(f-up*(f@up)); s = np.cross(up, f); at = np.asarray(at, float)
    P = at+X[..., None]*f+Y[..., None]*s+Z[..., None]*up
    va, vb = SACK.v('mat', .03), SACK.v('mat', .97); o = g.random(); tri = 1-np.abs(np.linspace(-1, 1, nv))          # mirrored round, so no seam
    U = np.stack(np.broadcast_arrays((o+u*a/2)[:, None], (va+(vb-va)*(.5+.5*np.sin(v)*.95))[None]), -1)
    shade = np.clip(.55+.45*(Z/(2*h)), .45, 1.)*col*g.uniform(.82, 1.08); m.grid('sack', P, U, shade, True, False); return at+up*2*h, f, s, up


def shoots(m, at, out, wide, long, seed=0, col=1.):
    """One card of white shoots from `at`, falling along `out` (level) and then down, bent once."""
    g = np.random.default_rng(seed); out = craft.unit(out); s = np.array([-out[1], out[0], 0.])*wide/2; at = np.asarray(at, float); d = np.array([0, 0, -1.])
    P = np.array([[at-s-out*.10+[0, 0, .01], at+s-out*.10+[0, 0, .01]], [at-s+out*.05, at+s+out*.05], [at-s*1.05+out*.10+d*long*.5, at+s*1.05+out*.10+d*long*.5], [at-s*.9+out*g.uniform(.05, .16)+d*long, at+s*.9+out*g.uniform(.05, .16)+d*long]])
    w = min(1., wide/.55); u0 = g.uniform(0, 1-w) if w < 1 else 0.; T = np.array([1., .86, .45, .0]); U = cell('shoots', np.stack(np.broadcast_arrays(np.array([u0, u0+w])[None], T[:, None]), -1))
    m.grid('growth', P, U, np.broadcast_to((np.array([.75, 1., 1., .9])*col)[:, None], (4, 2)), True, False)


def heap(m, x, y, along, rows, cols, high, seed, floor=0., ragged=.4, grow=.8, hush=1., wall=None, fine=True):
    """Courses of sacks, headers and stretchers by turns, on the floor at (x, y). along: the turn of its long side.
    Returns the block it fills: centre, size, turn. wall(px, z) -> how far a row may reach on that side."""
    g = np.random.default_rng(seed); a, b, h = SIZE; h *= .86; W, D = cols*a*.96, rows*b*.96; c, s = math.cos(along), math.sin(along); place = lambda p, q: (x+c*p-s*q, y+s*p+c*q); top = 0.
    n = int(round(high/h))
    for k in range(n):
        cross = k % 2; C, Rr = (max(1, round(W/(b*.96))), max(1, round(D/(a*.96)))) if cross else (cols, rows); left = (n-k)/max(n, 1)
        for i in range(C):
            for j in range(Rr):
                if k and g.random() < ragged*(1-left)**1.5: continue
                p, q = (i-(C-1)/2)*W/C+g.normal(0, .025), (j-(Rr-1)/2)*D/Rr+g.normal(0, .025); X, Y = place(p, q); edge = i in (0, C-1) or j in (0, Rr-1); z = floor+k*h
                if wall is not None and not wall(X, Y, z): continue
                sack(m, (X, Y, z), along+(math.pi/2 if cross else 0)+g.normal(0, .06)+(math.pi if g.random() < .5 else 0), seed=int(g.integers(1 << 30)), fine=fine and edge, col=hush); top = max(top, z+h)
                if edge and g.random() < grow:          # shoots fall from the side of the sack that looks out
                    o = [(c*sg, s*sg) for sg, on in ((1, i == C-1), (-1, i == 0)) if on]+[(-s*sg, c*sg) for sg, on in ((1, j == Rr-1), (-1, j == 0)) if on]
                    for ox, oy in o:
                        r = ((a if cross == 0 else b) if abs(ox*c+oy*s) > .5 else (b if cross == 0 else a))/2; shoots(m, (X+ox*r*.88+g.normal(0, .05), Y+oy*r*.88+g.normal(0, .05), z+h*g.uniform(.72, 1.0)), (ox, oy, 0), g.uniform(.35, .62), g.uniform(.35, .85), int(g.integers(1 << 30)))
    return (x, y, floor+top/2-floor/2), (W, D, top-floor), along
