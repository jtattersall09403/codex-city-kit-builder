"""python kits/ayleid-white/trial.py bays|arches OUT     The parts by themselves, for whoever works on them."""
import math
import sys

import numpy as np

import bays
import halls
import view_ay
import works_ay as W


def main(what, out):
    if what == "bays":
        h = halls.Halls("trial", seed=2)
        h.room(0, 0, 3, 4, high=7.5)
        h.hall(1, 4, 1, 1)
        h.stair(1, 5, "n")
        h.hall(1, 6, 1, 2, z=1.5)
        h.open((1, 3), (1, 4), "door")
        h.wall((0, 1), "w", "grate"), h.wall((0, 2), "w", "niche"), h.wall((2, 1), "e", "broken"), h.wall((2, 2), "e", "arch"), h.wall((0, 3), "w", "arch"), h.wall((2, 3), "e", "niche")
        h.set(1, 1, slab="glow"), h.set(1, 2, ceil="open"), h.set(1, 6, slab="drain")
        h.lamp((0, 3), "n"), h.lamp((2, 3), "n"), h.lamp((0, 0), "w"), h.lamp((2, 0), "e"), h.lamp((1, 7), "n", along=.8)
        h.finish()
        h.light((3, 6, 9.4), (.75, .88, 1.), 900, 12, "day", True, beam=.9)
        h.light((3, 3, .5), watts=60)
        for x, y, k in ((1.5, 1.5, 0), (4.5, 1.5, 0), (1.5, 7.5, 2.2), (4.5, 7.5, 0)):
            h.put(f"col{k}", lambda k=k: W.column(7.5, .32, k), x, y)
        h.put("tomb", W.tomb, 3, 7.6), h.put("altar", W.altar, 3, 4.8)
        h.put("bench", W.bench, .1, 6), h.put("cab", W.cabinet, 6, -1.38), h.put("stand", W.lamp_stand, 1.2, -.6), h.put("plinth", lambda: W.plinth(rods=True), 6.6, 4.4), h.put("table", W.table, 1., 3.2, 0, 1.57)
        print(len(h.refs), sum(halls.Place.PIECES[r[0]].count for r in h.refs))
        view_ay.shots(h, dict(a=((3.2, -1.1, 1.7), (3, 12, 1.8), 17), b=((6.9, 9.6, 1.7), (0, 1, 1.9), 17), c=((-1., 9.6, 2.2), (7.5, 2.4, 1.4), 17), d=((3, 12, 1.7), (3, 20, 2.6), 17)), out, inside=True, exposure=.9)
        view_ay.sheet([f"{out}/{k}.jpg" for k in "abcd"], f"{out}/{what}.jpg")
    elif what == "round":
        h = halls.Place("round")
        for i in range(12):
            a = math.pi/24+i*math.pi/12
            k = dict(state=("whole", "worn", "broken")[i % 3], aisle=i % 4 == 1, seed=i)
            h.put(f"seat{i}", lambda k=k: W.seats(**k), 0, 0, 0, a)
        h.put("disc", W.disc, 0, 0, .02), h.put("key", W.keystone, 0, 1.)
        for i in range(24):
            h.put(f"rim{i % 5 == 0}", lambda i=i: W.rim(state="broken" if i % 5 == 0 else "whole"), 34, 0, 0, i*math.pi/12)
        h.put("steps", W.steps, 34, -13.6), h.put("sl", W.sluice, 22, -12), h.put("dead", lambda: W.keystone(False), 26, -15)
        h.put("half", W.half_dome, -28, 2, 0, math.pi/2)
        for i in range(3):
            h.put(f"st{i}", lambda i=i: W.stake(seed=i), 25+i*1.2, -17+i*.3, 0, math.pi)
        from lite.mesh import Mesh
        g = Mesh()
        g.quad("land", (-90, -90, -.05), (90, -90, -.05), (90, 90, -.05), (-90, 90, -.05), [(0, 0), (60, 0), (60, 60), (0, 60)])
        print({k: halls.Place.PIECES[k].count for k in halls.Place.PIECES})
        view_ay.shots(h, dict(a=((-5, -13, 5), (1, 6, 1), 20), b=((23, -21, 2.2), (32, -4, 1), 20), c=((-28, -20, 2), (-28, 4, 6), 20)), out, extra=dict(ground=g), size=(900, 540), spp=10)
        view_ay.sheet([f"{out}/{k}.jpg" for k in "abc"], f"{out}/{what}.jpg", 1, 900)
    elif what == "well":
        h = halls.Place("well")
        for f in range(2):
            for i in range(12):
                a = i*math.pi/6
                k = "door" if (f, i) == (0, 3) else ("arch", "plain", "niche")[(i+f) % 3]
                h.put(f"w{k}", lambda k=k: bays.wall(k), W.SIDES_OF[12]*math.cos(a), W.SIDES_OF[12]*math.sin(a), f*4.5, a+math.pi/2)
                b = a+math.pi/12
                h.put("pier", bays.pier, 5.79*math.cos(b), 5.79*math.sin(b), f*4.5, b+math.pi/2)
        for i in range(12):
            a = i*math.pi/6
            h.put("spi", W.spiral_step, W.SIDES_OF[12]*math.cos(a), W.SIDES_OF[12]*math.sin(a), i*.75, a+math.pi/2)
        h.put("fl", W.round_floor, 0, 0)
        h.put("d8", W.dome, 20, 0, 4.5)
        for i in range(8):
            a = i*math.pi/4
            h.put("warch", lambda: bays.wall("arch"), 20+W.SIDES_OF[8]*math.cos(a), W.SIDES_OF[8]*math.sin(a), 0, a+math.pi/2)
        h.put("fl8", lambda: W.round_floor(8), 20, 0)
        h.light((0, 0, 14), (.8, .9, 1.), 3000, 20, "day", True, beam=1.0), h.light((20, 0, 2.5), watts=120)
        print({k: halls.Place.PIECES[k].count for k in halls.Place.PIECES})
        view_ay.shots(h, dict(a=((-3.8, -2.6, 8.6), (2, 1.5, .5), 14), b=((17.5, -2, 1.7), (22, 2, 4.4), 14)), out, inside=True, size=(900, 600), spp=10, exposure=.9)
        view_ay.sheet([f"{out}/{k}.jpg" for k in "ab"], f"{out}/{what}.jpg", 1, 900)
    elif what == "orma":
        import carve
        h = halls.Place("orma")
        R = carve.Hollow("Orma", seed=3, rough=.03, hand=1.12)
        R.way([(0, -6, 0), (0, 4, 0), (2, 9, 0)], 2.4, 2.8).vault((3, 14, 0), (5.2, 4.4), 4.2).way([(3, 14, 0), (12, 16, -1.2), (18, 15, -1.2)], 2.2, 2.6)
        for i in range(3):
            R.hole((1.35*(-1)**i, -3+i*2.6, 1.75), .38)
        R.slot((-1.9, 15, .75), (.55, 1.05, .45)), R.slot((7.8, 12.6, .75), (.5, 1.0, .45))
        for k, m in {**R.pieces(tris=14000), **carve.rail(R, (1.12,))}.items():
            h.put(k, lambda m=m: m, 0, 0)
        W_ = carve.ways("w", [[(o*.24, -5), (o*.24, 4), (2+o*.24, 9.), (2.6+o*.24, 13)] for o in (-1, 0, 1)]+[[(3+r*math.cos(a), 14+r*math.sin(a)) for a in np.linspace(0, math.tau, 40)] for r in (.6, 1.1, 1.6)], lambda x, y: 0.)
        h.put("w", lambda: W_["w"], 0, 0)
        h.light((3, 14, 2.6), (.5, .8, .95), 130), h.light((0, 0, 1.6), (.7, .8, .8), 40), h.light((0, -5, 1.6), (.7, .8, .8), 40)
        print({k: (halls.Place.PIECES[k].count, len(halls.Place.PIECES[k].boxes), len(halls.Place.PIECES[k].hulls)) for k in halls.Place.PIECES})
        view_ay.shots(h, dict(a=((0, -5.5, 1.65), (.4, 6, 1.2), 15), b=((-.6, 12, 1.65), (7, 15.5, 1.1), 15)), out, inside=True, size=(900, 560), spp=10, exposure=.9)
        view_ay.sheet([f"{out}/{k}.jpg" for k in "ab"], f"{out}/{what}.jpg", 1, 900)
    else:
        h = halls.Place("arches")
        for i, (k, f) in enumerate(dict(a=lambda: W.tusk_arch(), b=lambda: W.tusk_arch(standing=(1., .55)), c=lambda: W.tusk_arch(2.2, 7.), d=lambda: W.column(5.), e=lambda: W.column(5., broken=2.4), f=lambda: W.column(5., lean=1.4), g=W.drums, h=W.throne, i=lambda: W.tomb(True), j=lambda: W.cluster(1), k=W.lamp_stand).items()):
            h.put(k, f, [0, 5, 10, 13.5, 15.5, 18, -5, 4, 8, 11.5, 13][i], [0, 0, 0, 0, 0, 0, -3, -4.5, -4.5, -4.5, -4.5][i])
        for i in range(3):
            h.put(f"cw{i}", lambda i=i: W.causeway(seed=i), -2+i*6.3, 9.)
        from lite.mesh import Mesh
        g = Mesh()
        g.quad("land", (-60, -60, 0), (60, -60, 0), (60, 60, 0), (-60, 60, 0), [(0, 0), (30, 0), (30, 30), (0, 30)])
        print({k: halls.Place.PIECES[k].count for k in halls.Place.PIECES})
        view_ay.shots(h, dict(a=((3, -15, 1.8), (7, 0, 2.4), 24), b=((-7, -7, 2.4), (6, 6, 2.4), 24)), out, extra=dict(ground=g), size=(1300, 740))
        view_ay.sheet([f"{out}/a.jpg", f"{out}/b.jpg"], f"{out}/{what}.jpg", 1, 1100)


if __name__ == "__main__":
    main(*sys.argv[1:])
