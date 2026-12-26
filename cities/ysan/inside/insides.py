"""What stands where inside Ysan, once: pieces, placings, lights and eyes. look.py draws it, rooms.py writes it down."""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
import figures  # noqa: E402
import hall  # noqa: E402
import headroom  # noqa: E402
import models  # noqa: E402
import works  # noqa: E402
from stock import mesh  # noqa: E402

A, CH = hall.AXIS, hall.CH
DAY = (.62, 1., .80)
VIEWS = {"DrownedHall/round": ((-39.0, -1.7, 2.95), (-33.6, -3.0, 1.9), 15), "DrownedHall/figure": ((-22.9, -5.2, .75), (-22.35, -7.0, .55), 26), "DrownedHall/three": ((-21.5, -4.0, .8), (-24.8, -7.3, .4), 20), "DrownedHall/lintel": ((-26.2, A, 1.0), (-28, A, 1.4), 24), "DrownedHall/door": ((.4, -3.4, .55), (-3.4, -2.6, -.6), 17), "DrownedHall/pocket": ((-7.1, -3.0, .5), (-8.6, -2.3, -.1), 15), "DrownedHall/under": ((-4.6, A, -1.6), (-11, A, -1.9), 18), "DrownedHall/stairs": ((-10.2, A, -1.4), (-14, A, -.6), 18),
         "DrownedHall/hall": ((-14.5, A, .72), (-28, A, .7), 18), "DrownedHall/back": ((-26.6, -4.9, .72), (-14, -1.2, .8), 17), "DrownedHall/cell": ((-20.4, -2.9, .72), (-21.3, 5, .9), 20), "DrownedHall/inner": ((-21.4, 3.0, 1.2), (-21.0, 6, .5), 16),
         "DrownedHall/stair": ((-27.2, A, .72), (-32, A, 2.2), 20), "DrownedHall/chamber": ((-33.4, -1.4, 3.0), (-39.2, -3.2, 2.4), 17), "DrownedHall/shaft": ((-38.4, -2.4, 3.0), (-42.6, A, 4.6), 18),
         "HeadHall/in": ((.1, 1.6, 2.65), (-.1, -4.8, 2.0), 15), "HeadHall/back": ((-.9, -4.4, 2.6), (.6, 1.5, 2.2), 15), "HeadHall/steps": ((1.6, -3.9, 2.6), (-2.6, -.6, 3.4), 16), "HeadHall/jaws": ((.35, 7.2, 2.6), (-.2, -1.5, 2.0), 17), "HeadHall/tongue": ((-.5, 4.6, 2.69), (.5, 1.2, 3.1), 15), "HeadHall/throat": ((.5, 1.0, 2.69), (-.5, 6.2, 3.1), 15), "HeadHall/climb": ((-1.6, -2.9, 3.0), (-2.6, .3, 5.0), 17), "HeadHall/top": ((-2.05, -1.7, 4.2), (-2.8, .8, 5.3), 15), "HeadHall/sill": ((-2.35, -.05, 5.35), (-1.5, -2.4, 3.9), 14), "HeadHall/wall": ((1.2, -1.4, 2.7), (-2.4, -3.6, 2.7), 18), "HeadHall/table": ((-.7, -2.9, 2.6), (2.1, -1.0, 1.7), 19),
         "DrownedHall/eye": ((-37.1, -3.5, 2.95), (CH[0], CH[1], 2.0), 22), "DrownedHall/dome": ((-38.6, -4.4, 3.0), (-33.5, -1.2, 3.6), 16)}


DRY = {"DrownedHall/under", "DrownedHall/stairs"}       # seen from under the water


def head_scene():
    """The giant's head alone, in its own frame, with its lamp and the day at its mouth."""
    import math
    import head
    import plan
    import standins
    P = {**models.pieces(["head"]), "HeadLife": models.pieces(["life"])["HeadLife"], "HeadBoards": headroom.boards()}
    if hasattr(head, "climb"):
        P["HeadSteps"] = headroom.steps()
    (hx, hy, ha, _z), c, s = plan.HEAD, math.cos(plan.HEAD[2]), math.sin(plan.HEAD[2])
    P["Standins"] = standins.furniture("HeadHall", lambda q: np.array([c*(q[0]-hx)+s*(q[1]-hy), -s*(q[0]-hx)+c*(q[1]-hy), q[2]+headroom.DECK]))
    W = mesh.Mesh()
    W.quad("water", (-34, -9, -40), (3, -9, -40), (3, 7, -40), (-34, 7, -40))
    P["Water"] = W
    lamps = [dict(at=(0, -2.2, 3.75), colour=(1., .70, .38), watts=300, radius=.08), dict(at=(0, 5.5, 3.2), colour=(.80, .90, 1.), watts=500, radius=1.2), dict(at=(-4.6, 1.2, 6.2), colour=(.80, .90, 1.), watts=260, radius=.6)]
    return P, [(k, (0, 0, 0), 0.) for k in P], lamps, VIEWS


def scene(want=()):
    if want and all(w.startswith("HeadHall") for w in want):
        return head_scene()
    P = {k: f()[0] for k, f in hall.ROOMS.items()}
    P.update(figures.pieces(), ArchDoor=works.slab())
    refs = [(k, (0, 0, 0), 0.) for k in hall.ROOMS]+hall.placed()
    W = mesh.Mesh()
    W.quad("water", (-34, -9, 0), (3, -9, 0), (3, 7, 0), (-34, 7, 0))
    P["Water"] = W
    import standins
    P["Standins"] = standins.furniture("DrownedHall")
    refs.append(("Standins", (0, 0, 0), 0.))
    bx, by = hall.BLOCK
    lamps = [dict(at=(bx, by, 6.4), colour=DAY, watts=3000, radius=.6), dict(at=(bx+.6, by, 4.5), colour=DAY, watts=700, radius=.5), dict(at=(hall.LID[0]+.35, A, 5.2), colour=(.8, .95, .9), watts=90, radius=.2), dict(at=(0, -1.6, .9), colour=DAY, watts=40, radius=.3),
             dict(at=(-7.7, A, .9), colour=DAY, watts=14, radius=.2), dict(at=(-39.3, A, 2.95), colour=(.8, .95, .9), watts=170, radius=.3)]
    return P, refs+[("Water", (0, 0, 0), 0.)], lamps, VIEWS
