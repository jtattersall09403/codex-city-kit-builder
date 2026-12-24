"""Pictures of the wreck on her slope: made by python, shot by Blender.

    python cities/wreck/look.py [view...]
"""
import os, subprocess, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; sys.path[:0] = [str(HERE), str(HERE.parents[1]/'kits/core')]
SK = dict(hull=(2., (.3, .28, .2), 40, .35), lining=(2., (.2, .13, .08), 40, .3), sack=(2., (.4, .33, .22), 12, .1), iron=(.5, (.2, .15, .1), 90, .6), growth=(1., (.6, .6, .5), 20, .2), gleam=(1., (.4, .6, .5), 10, .1), bed=(1., (.20, .20, .16), 5, .05), sea=(1., (.10, .22, .2), 80, .5))
UP = -9.5


def bed():
    from lite.mesh import Mesh
    m = Mesh(); X, Y = np.meshgrid(np.linspace(-34, 34, 24), np.linspace(-26, 26, 20)); Z = np.maximum(-7.95-.27*Y-.04*-X, -30); Z = np.minimum(Z, -5.); m.grid('bed', np.dstack((X, Y, Z)), np.dstack((X, Y))/4, 1.); return m


def rooms():
    import hold, form
    r = hold.pieces(); print({k: (m.count, len(m.parts), len(m.hulls)+len(m.boxes)) for k, m in r.items()}); g = [form.lay(p) for p in hold.GLEAMS]
    return {a: form.heel(m) for a, m in r.items()}, g


def parts():
    import ship, form
    n = len(ship.XS)-1; k = 11; r = {}
    r['aft'] = ship.hull(0, k); r['fore'] = ship.hull(k, n); r['decks'] = ship.decks(); r['rig'], _ = ship.rig(); r['frame'] = ship.frame(); r['grown'] = ship.grown(ship.Mesh()); l = ship.Mesh(); l.add(ship.leaf(), at=ship.leafplane(-form.DOOR['wide']/2, form.DOOR['sill'])+[0, -.02, 0]); r['leaf'] = l
    return {a: form.heel(m) for a, m in r.items()}


VIEWS = dict(flank=((9, -23, 0.5), (1, 0, -5), 24), door=((9.5, -11.5, -4.2), (6.5, -3, -5), 28), aft=((-24, -13, 1), (-4, 0, -5.), 26), port=((-4, 24, 0), (0, 0, -6), 24), top=((-3, -12, 14), (0, 0, -5), 20), yard=((10, -26, 2.), (-2, 0, 2.5), 45))


def shoot(names):
    from lite import show
    Z = np.load(HERE/'views/parts.npz'); P = {}
    for k in Z.files: a, b, i = k.split('|'); P.setdefault(a, {}).setdefault(b, [None]*4)[int(i)] = Z[k]
    S = show.Stage(SK, {'growth'}, HERE/'maps', sun=(55, 215))
    for k, m in P.items(): S.piece(k, m); S.place(k, (0, 0, 0 if k == 'bed' else UP))
    for v in names or VIEWS: e, a, l = VIEWS[v]; S.shoot(HERE/f'views/{v}.jpg', e, a, l, (960, 620), 10)


IN = dict(enter=((6.6, -2.2, 4.6), (-5, .6, 1.6), 20), aisle=((3.0, -1.5, 2.55), (-6, -1.4, 1.9), 20), port_aisle=((5.6, 1.6, 2.55), (-6, 1.5, 1.8), 20), back=((-5.2, 1.4, 2.7), (8, -1.6, 2.2), 20), after=((-6.2, -.2, 2.65), (-12.4, .3, 1.7), 18))


def lay(p, h=__import__('math').radians(8)):
    from math import cos, sin
    return (p[0], p[1]*cos(h)+p[2]*sin(h), p[2]*cos(h)-p[1]*sin(h))


def shoot_in(names):
    from lite.inside import Inside
    Z = np.load(HERE/'views/rooms.npz'); P = {}
    for k in Z.files:
        if k == 'lights': continue
        a, b, i = k.split('|'); P.setdefault(a, {}).setdefault(b, [None]*4)[int(i)] = Z[k]
    S = Inside(SK, HERE/'maps', {'growth'}, ambient=.10, tone=(.72, .95, .86), lit='gleam', glow=7.)
    for k, m in P.items(): S.piece(k, m); S.place(k)
    for q in Z['lights']: S.lamp(q, (.62, 1., .80), 34., .2)
    for v in names or IN: e, a, l = IN[v]; S.shoot(HERE/f'views/{v}.jpg', lay(e), lay(a), l, (960, 620), 14, 1.)


def blender(*args):
    r = subprocess.run(['blender', '-b', '-t', '3', '--python', __file__, '--', *args], capture_output=True, text=True); print(*[q for q in (r.stdout+r.stderr).splitlines() if 'Error' in q or 'File "' in q], sep='\n')


if __name__ == '__main__':
    if '--' in sys.argv and 'in' in sys.argv[sys.argv.index('--')+1:]: shoot_in([a for a in sys.argv[sys.argv.index('--')+1:] if a != 'in']); raise SystemExit
    if len(sys.argv) > 1 and sys.argv[1] == 'in':
        R, L = rooms(); (HERE/'views').mkdir(exist_ok=True); np.savez(HERE/'views/rooms.npz', lights=np.array(L), **{f'{k}|{a}|{i}': v for k, m in R.items() for a, q in m.merged().items() for i, v in enumerate(q)}); blender(*sys.argv[1:]); raise SystemExit
    if '--' in sys.argv: shoot(sys.argv[sys.argv.index('--')+1:]); raise SystemExit
    P = parts(); print({k: (m.count, len(m.parts), len(m.hulls)) for k, m in P.items()}); P['bed'] = bed(); (HERE/'views').mkdir(exist_ok=True)
    np.savez(HERE/'views/parts.npz', **{f'{k}|{a}|{i}': v for k, m in P.items() for a, q in m.merged().items() for i, v in enumerate(q)})
    blender(*sys.argv[1:])
