"""python cities/show-lilmothiit/look.py OUT SCENE [view ...]     A scene outside (its views in scenes.json that name no room), or ROOM: a room by its own lights. SIZE, SPP, MADE=0 leaves the furniture's blocks out."""
import json
import math
import os
import sys
from pathlib import Path

import numpy as np

import stage
import build
import land
import rec
from lite import fire
from lite.mesh import Mesh

SIZE = tuple(int(v) for v in os.environ.get("SIZE", "960x600").split("x"))
SPP = int(os.environ.get("SPP", "14"))
WARM = (1., .60, .30)
HOURS = dict(day=dict(sun=(46, 235), sky=1.), morning=dict(sun=(26, 110), sky=.8, power=4.6, colour=(1., .84, .66)), dusk=dict(sun=(13, 250), sky=.62, power=4.2, colour=(1., .60, .34)), night=dict(sun=(35, 160), sky=.05, power=.35, colour=(.55, .68, 1.)))


def ground(S, k):
    import den_stock as D
    from lite import cliff
    import den_turf
    X, Y, Z = land.patch(k)
    m = Mesh()
    P = np.stack([X, Y, Z], -1)
    N = np.stack([-np.gradient(Z, .8, axis=1), -np.gradient(Z, .8, axis=0), np.ones_like(Z)], -1)
    N /= np.linalg.norm(N, axis=-1, keepdims=True)
    q = np.arange(Z.size).reshape(Z.shape)
    t = np.concatenate([np.stack([q[:-1, :-1], q[:-1, 1:], q[1:, 1:]], -1).reshape(-1, 3), np.stack([q[:-1, :-1], q[1:, 1:], q[1:, :-1]], -1).reshape(-1, 3)])
    p, n = P.reshape(-1, 3)[t], N.reshape(-1, 3)[t]
    wet = p[..., 2].mean(1) < .28
    sand = k == "shell"
    g = ~wet & ~(sand & (p[..., 1].mean(1)-land.AT[k][1] < -2))
    w = 1+.16*F_noise(p[g], 5, 9.)
    cliff.lay(m, "turf", p[g], p[g][..., 0]*.9, p[g][..., 1]*.9, np.clip(w[..., None]*np.array([1.25, 1.1, .8]), 0, 1.6), n[g])
    m.tris(D.FLOOR, p[~g], p[~g][..., :2]/4, np.array([.55, .5, .42]) if not sand else np.array([1., .98, .9]), n[~g])
    rng = np.random.default_rng(3)
    c = np.array(land.AT[k])
    xy = c+rng.uniform(-30, 30, (900 if not sand else 240, 2))
    zz = land.ground(xy[:, 0], xy[:, 1])
    ok = zz > .35
    if sand:
        ok &= xy[:, 1]-c[1] > 6
    for path in PATHS.get(k, ()):
        ok &= path(xy-c)
    den_turf.tufts(m, np.column_stack([xy, zz-.03])[ok], np.tile([0, 0, 1.], (int(ok.sum()), 1)), 5, (.2, .55), col=(1.3, 1.2, .9))
    S.piece("_ground", m.merged())
    S.place("_ground")
    w = Mesh()
    w.quad("water", (c[0]-400, c[1]-400, 0), (c[0]+400, c[1]-400, 0), (c[0]+400, c[1]+400, 0), (c[0]-400, c[1]+400, 0))
    if k == "lake":
        stage.pool(S, [(c[0]-300, c[1]-300), (c[0]+300, c[1]-300), (c[0]+300, c[1]+300), (c[0]-300, c[1]+300)], 0., (.10, .16, .13))
    else:
        S.piece("_water", w.merged())
        S.place("_water")
    f = Mesh()
    R0, R1 = 45.9, 400
    for a, b in ((0, 1), (1, 2), (2, 3), (3, 0)):
        s = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
        z = -.4 if k == "lake" and a != 2 else .9 if not (sand and a == 0) else -.4
        A, B = np.array(s[a]), np.array(s[b])
        f.quad("far", (*(c+A*R0), z), (*(c+A*R1), z), (*(c+B*R1), z), (*(c+B*R0), z))
    S.piece("_far", f.merged())
    S.place("_far")


def F_noise(p, s, w):
    import den_form
    return den_form.noise3(p*[1, 1, 0], s, w)


def off_paths(P):
    return np.hypot(P[:, 0]+3.5, P[:, 1]+16) > 2.5


PATHS = {"den": (lambda p: ~((abs(p[:, 0]+3.5) < 1.5) & (p[:, 1] < -9)) & ~((abs(p[:, 0]) < 7) & (p[:, 1] > .5) & (p[:, 1] < 6)),)}


def outside(out, k, want):
    J = {s["id"]: s for s in json.loads((rec.HERE/"scenes.json").read_text())["scenes"]}[IDS[k]]
    h = os.environ.get("HOUR", J["hour"])
    S = stage.outside(**HOURS[h])
    s, _ = build.site([k]), None
    for q, m in s.pieces.items():
        S.piece(q, m.merged())
    for q, x, y, a, z in s.placed:
        S.place(q, (x, y, z), a)
    ground(S, k)
    from lite import plants
    plants.draw(S.b, [{**p, "at": [v/70 for v in p["at"]]} for p in s.plants]) if s.plants else None
    dark = h in ("dusk", "night")
    F = [{**f, "at": [v/70 for v in f["at"]]} for f in s.fires if f["kind"] != "smoke"]
    fire.draw(S.b, [f for f in F if f["kind"] not in ("lantern", "shut")], bright=1.3)
    for f in F:
        stage.point(S, np.array(f["at"])+[0, 0, .3 if f["kind"] != "lantern" else 0], (150 if f["kind"] == "lantern" else 260)*(1 if dark else .25), WARM)
    if getattr(s, "glows", None):
        for g in s.glows:
            stage.point(S, *g)
    for v in J["views"]:
        if v.get("room") or (want and v["name"] not in want):
            continue
        S.shoot(Path(out)/f"{k}-{v['name'].replace(' ', '-')}.jpg", v["eye"], v["look"], v.get("lens", 26), size=SIZE, spp=SPP, exposure={"day": .1, "morning": .25, "dusk": 1.25, "night": 2.3}[h]+v.get("exposure", 0))


IDS = dict(den="den-village", kites="kite-hall", shell="shell-pits", lake="lake-tavern", mould="mould-halls")


def inside(out, k, name, want):
    R = next(r for r in build.rooms(k) if r.name == name)
    S = stage.inside(R.ambient)
    for q, m in R.pieces.items():
        S.piece(q, m.merged())
    for q, x, y, a, z in R.placed:
        S.place(q, (x, y, z), a)
    S.skins["_block"] = (1., (.16, .105, .065), 20, .1)
    if os.environ.get("MADE") == "0":
        S.furnished = True
    else:
        S.furnish(rec.DRAFT/"rooms"/name)
    for ring, z, *t in getattr(R, "pools", ()):
        stage.pool(S, ring, z, *t)
    fire.draw(S.b, [f for f in R.fires if f["kind"] not in ("lantern", "shut")], bright=1.1)
    for f in R.fires:
        n = f["kind"]
        stage.point(S, np.array(f["at"])+[0, 0, .55 if n == "hearth" else .25 if n in ("candle",) else -.36], {"hearth": 190, "brazier": 120, "candle": 24}.get(n, 85), WARM, .16 if n == "hearth" else .1)
    for q in R.lights:
        if q["kind"] == "daylight":
            stage.beam(S, q["at"], q["look"], q["watts"], q["colour"], q["beam"], q["soft"])
        else:
            stage.point(S, q["at"], q["watts"], q["colour"], q["soft"], q["shadow"])
    todo = [v for v in R.views if not want or v in want]
    for v, (e, l, lens, ex) in R.views.items():
        if v not in todo:
            continue
        S.shoot(Path(out)/f"{name}-{v.replace(' ', '-')}.jpg", e, l, lens, size=SIZE, spp=SPP, exposure=1.35+ex)


if __name__ == "__main__":
    out, k, *want = sys.argv[1:]
    Path(out).mkdir(parents=True, exist_ok=True)
    if ":" in k:
        inside(out, *k.split(":"), want)
    else:
        outside(out, k, want)
