"""python cities/highwater/below.py OUT [view ...]     The cavern by its own few lights: the lamp in the window, a red breath under the young leaves. SIZE, SPP, JOBS as look.py."""
import os
import subprocess
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1]/"kits"/"core")]
import afloat  # noqa: E402
import cave  # noqa: E402

R = afloat.RAFT
VIEWS = dict(foot=((-31.5, 0., 2.2), (-3., 3., 1.4), 24), far=((30, -9., 1.), (-3, 3.5, 3.), 22), house=((-9.6, .2, 1.5), (-1.6, 3.6, 1.7), 24), porch=((-4.7, 5.6, 2.05), (-1.2, 2.6, 1.5), 20),
             room=((-1.9, 4.3, 2.0), (2.3, 2.6, 1.3), 15), room2=((2.1, 2.2, 2.05), (-2.6, 4.4, 1.3), 15), leaves=((-26.5, 1.8, 1.9), (-12., 5.4, .1), 24), beach=((-19., -1., 1.4), (-31, 0., 1.8), 20),
             throat=((-31., -.1, 2.2), (-38, .4, 2.0), 16), roof=((-20, -8., .8), (2., 4., 9.5), 16), plan=((-2, 0, 70), (-2, 0.01, 0), 26))
# x, y, z, power, colour, radius of the lamp: written to the room as its lights
LIGHTS = [dict(id="window", at=(R[0]+afloat.LAMP[0], R[1]+afloat.LAMP[1], afloat.LAMP[2]), watts=95., colour=(1., .60, .28), radius=11., strength=1.5, shadow=True, fixture="the lantern in the window"),
          dict(id="stove", at=(R[0]+2.7, R[1]-1.05, 1.05), watts=22., colour=(1., .45, .20), radius=4., strength=1.0, shadow=False, fixture="the stove's fire"),
          dict(id="leaves-w", at=(-17.5, 3.4, -.55), watts=60., colour=(.95, .22, .12), radius=9., strength=.8, shadow=False, fixture="the young leaves, faintly lit from beneath"),
          dict(id="leaves-e", at=(11.5, 1.5, -.55), watts=60., colour=(.95, .22, .12), radius=10., strength=.8, shadow=False, fixture="the young leaves, faintly lit from beneath"),
          dict(id="leaves-s", at=(-8.5, -5.5, -.55), watts=40., colour=(.95, .22, .12), radius=8., strength=.7, shadow=False, fixture="the young leaves, faintly lit from beneath"),
          dict(id="stalk-n", at=(-22.6, 8.4, 9.0), watts=260., colour=(.66, .84, .86), radius=13., strength=.8, shadow=True, fixture="a thread of day beside the stalk of the fourth leaf"),
          dict(id="stalk-e", at=(16.2, 11.0, 8.8), watts=300., colour=(.66, .84, .86), radius=14., strength=.8, shadow=True, fixture="a thread of day beside the stalk of the first leaf"),
          dict(id="day", at=(-38., 4.6, 6.6), watts=130., colour=(.72, .86, .80), radius=9., strength=1.0, shadow=False, fixture="what is left of the day, down the throat")]


AMBIENT = dict(up=(.070, .108, .118), down=(.028, .031, .034), sides=(.048, .067, .075))


def ambient(S, k):
    """The game's own ambient: light from every side that nothing shades. Written to the room as its ambient."""
    for name, turn in (("up", (0, 0, 0)), ("down", (3.1416, 0, 0)), ("sides", (1.57, 0, 0)), ("sides", (-1.57, 0, 0)), ("sides", (0, 1.57, 0)), ("sides", (0, -1.57, 0))):
        L = S.b.data.lights.new("ambient", "SUN")
        c = AMBIENT[name]
        L.energy, L.color, L.use_shadow, L.angle, L.specular_factor = max(c)*3.14*k, [v/max(c) for v in c], False, 0., 0.
        o = S.b.data.objects.new("ambient", L)
        o.rotation_euler = turn
        o.visible_glossy = False
        S.s.collection.objects.link(o)


def main(out, want):
    want = want or list(VIEWS)
    jobs = int(os.environ.get("JOBS", "1"))
    if jobs > 1 and len(want) > 1:
        P = [subprocess.Popen([sys.executable, __file__, out, *want[i::jobs]], env={**os.environ, "JOBS": "1"}, stdout=subprocess.DEVNULL) for i in range(min(jobs, len(want)))]
        if any(p.wait() for p in P):
            raise SystemExit("a view failed")
        return
    from lite.inside import Inside
    from stock import LOOKS, mesh
    import models
    skins = {k: (1, (.4, .35, .25), v["gloss"], v["spec"]) for k, v in LOOKS.items()}
    skins["black"] = (1, (.004, .006, .006), 400, .6)
    S = Inside(skins, HERE/"draft"/"maps", ("HigMoss",), ambient=0., lit="HigUnder", glow=.10)
    ambient(S, float(os.environ.get("AMBIENT", "1")))
    P = models.pieces(["cave"])
    for k, at, a in cave.placed():
        S.piece(k, P[k].merged())
        S.place(k, at, a, 1.)
    W = mesh.Mesh()
    if want != ["plan"]:
        W.quad("black", (-40, -30, 0), (40, -30, 0), (40, 30, 0), (-40, 30, 0))
        S.piece("W", W.merged())
        S.place("W", (0, 0, 0), 0, 1.)
    for q in LIGHTS:
        S.lamp(q["at"], q["colour"], q["watts"], .1, q["shadow"])
    for o in S.b.data.objects:       # the water shows the lit window, never a bare point of light
        if o.type == "LIGHT":
            o.visible_glossy = False
    size = tuple(int(v) for v in os.environ.get("SIZE", "1200x750").split("x"))
    for w in want:
        eye, aim, lens = VIEWS[w]
        S.shoot(Path(out)/f"{w}.jpg", eye, aim, lens, size=size, spp=int(os.environ.get("SPP", "24")), exposure=float(os.environ.get("EXPOSURE", "1.9")))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:])
