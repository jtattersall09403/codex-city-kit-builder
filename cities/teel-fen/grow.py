"""What grows along the walks and round the spaces, in drifts: a few full groups, each mostly of one plant with others come up among it, where such a plant would come up by itself. Writes
draft/plants.json. After yards.py; the game puts its own plants on these rows.

    python cities/teel-fen/grow.py

The free ground is found first from the real triangles; then each drift goes where most of the bare looks are. No plant stands on a walk, on a
spot, on the road, in the tree's room or in its pool, and none hides what the quests need to be seen."""
import json
import math
import sys
from pathlib import Path

import numpy as np
from scipy.ndimage import distance_transform_edt

sys.path[:0] = [str(Path(__file__).resolve().parent)]
import dressing  # noqa: E402
import plan  # noqa: E402
import sight  # noqa: E402
import spaces  # noqa: E402
from lite import dressed, plants  # noqa: E402

STEP = .15
MARGIN = 1.03          # the bar is met with this much to spare; the stand-ins have thinner leaves than the game's plants, so the real figure is higher
X, Y = np.arange(-134, 96, STEP), np.arange(-50, 34, STEP)
GX, GY = np.meshgrid(X, Y)
Z = plan.ground(GX, GY)
ROAD = ((-6.34, 11.76), (.6, .8), 4.6)      # the world's road where it goes by the slump: a point of its middle, its way, and how far off a plant stays


def stamp(P):
    full = np.zeros(GX.shape, bool)
    a, b = np.floor((P[:, 0]-X[0])/STEP).astype(int), np.floor((P[:, 1]-Y[0])/STEP).astype(int)
    on = (a >= 0) & (a < len(X)) & (b >= 0) & (b < len(Y))
    full[b[on], a[on]] = True
    return full


def off(line):
    """Metres from every point of the ground to a line."""
    out = np.full(GX.shape, np.inf)
    L = np.asarray(line, float)
    for a, b in zip(L[:-1], L[1:]):
        d = b-a
        t = (((GX-a[0])*d[0]+(GY-a[1])*d[1])/max(d @ d, 1e-9)).clip(0, 1)
        out = np.minimum(out, np.hypot(GX-a[0]-t*d[0], GY-a[1]-t*d[1]))
    return out


def room():
    """Metres of free ground round every point: to whatever is built or set down there, to the walks' edges, the spots, the road and the tree's room."""
    full = np.zeros(GX.shape, bool)
    for i in range(len(spaces.SEATED)):
        P = spaces.cloud(i, .08)
        g = plan.ground(P[:, 0], P[:, 1])
        full |= stamp(P[(P[:, 2] > g-.02) & (P[:, 2] < g+1.3)])
    for *_, T in dressing.furniture():
        full |= stamp(np.concatenate([T.reshape(-1, 3), T.mean(1)]))
    d = distance_transform_edt(~full)*STEP
    for _, line, wide in dressing.walks():
        d = np.minimum(d, off(line)-wide/2)
    w = json.loads((dressing.D/"walk.json").read_text())          # the way as it is really walked winds a little about the line above
    d = np.minimum(d, off(np.array(w["line"])[:, :2])-w["wide"]/2)
    for q in json.loads((dressing.D/"spots.json").read_text()):
        if q["need"] == "teel-fen" and "metres" in q and q["kind"] in ("stand", "sit", "sleep", "kneel", "thing", "bed", "switch", "view") and "space" not in q:
            d = np.minimum(d, np.hypot(GX-q["metres"][0], GY-q["metres"][1])-.75)
    for f in json.loads((dressing.D/"fires.json").read_text()):
        x, y = dressing.back(f["at"])
        d = np.minimum(d, np.hypot(GX-x, GY-y)-1.1)
    x, y = plan.TREE[:2]
    d = np.minimum(d, np.hypot(GX-x, GY-y)-plan.TREE_ROOM)
    d = np.minimum(d, np.hypot(GX-x-2.2, GY-y+2.2)-3.4)
    d = np.where((abs(GX-plan.GATE[0]) < 3.2) & (GY > plan.GATE[1]-8.4) & (GY < plan.GATE[1]+2.4), 0, d)
    (x, y), (u, v), r = ROAD
    near = np.hypot(GX-x, GY-y) < 30
    d = np.where(near, np.minimum(d, abs((GX-x)*v-(GY-y)*u)-r), d)
    slope = np.hypot(*np.gradient(Z, STEP))
    return np.where((Z < .12) | (slope > .75), 0, d)


def tallest():
    """How tall a plant may stand: low between the walk and the figures, so that every one of them is seen to its feet; taller to the south and by water."""
    h = np.full(GX.shape, 1.75)
    line = np.array([(x, y) for _, x, y, _ in plan.line()][::-1])
    w = np.array([(q[0], q[1]) for q in dressing.walks()[0][1]])
    w = w[np.argsort(w[:, 0])]
    north = GY > np.interp(GX, w[:, 0], w[:, 1])
    on = (GX > -66) & (GX < 47)
    h = np.where(on & north & (GY < np.interp(GX, line[:, 0], line[:, 1])+1.2), .62, h)
    h = np.where(on & (off(w) < 3.), np.minimum(h, 1.1), h)
    x, y = plan.TREE[:2]
    return np.where(np.hypot(GX-x, GY-y) < 9.6, np.minimum(h, .95), h)


def views():
    """[(eye, [points])] of what has to be seen."""
    s = {q["id"]: q["metres"] for q in json.loads((dressing.D/"spots.json").read_text()) if "metres" in q}
    up = lambda i, h: np.array(s[i])+(0, 0, h)
    three = [up("npc.mn03.sap-taker-1", .9), up("npc.mn03.sap-taker-2", 1.3), up("npc.mn03.sap-taker-3", .35)]
    figures = [(r[1], r[2], r[4]+h) for r in plan.seated() if r[0].startswith(("Figure", "Last")) for h in (.8, 1.4)]
    x, y, a, z = spaces.SEAT["Beast"]
    back = [spaces.at("Beast", u, v, h) for u in (-1.5, 0, 1.5) for v in np.arange(-9, 9, 1.5) for h in (1.6, 2.6)]
    hx, hy = plan.HOUSE[:2]
    egg = [(hx, hy, plan.HOUSE[2]+h) for h in ()]+[(*spaces.at("House", 0, -2.4)[:2], plan.floor_house()+h) for h in (.6, 1.4)]
    tree = [(*plan.TREE[:2], plan.ground(*plan.TREE[:2])+h) for h in (.8, 2., 3.5)]
    return [(up("vision", sight.EYE), tree+figures+back), (up("arrive.road", sight.EYE), tree+egg+[f for f in figures if f[0] > 20]), (up("bow.sedge", 1.2), three), (up("stand.sealed-scar", sight.EYE), [up("thing.mn03.sealed-scar", 0)]+tree)]


def kind(z, k, tall, by):
    """What comes up there: stiff sword leaves by water, ferns in shade at the foot of something, broad leaf on the open rise."""
    if z < .75:
        return "leafy", (1.0, 1.75)
    if tall < .66:
        return "fern", (.50, .62)
    if by < 1.3:
        return "fern", (.75, 1.2)
    return ("leafy", "shrub", "fern", "leafy")[k % 4], ((.95, 1.6), (.9, 1.5), (.8, 1.25), (1., 1.7))[k % 4]


def main():
    g = np.random.default_rng(11)
    free, high = room(), tallest()
    solid = distance_transform_edt(~stamp(np.concatenate([spaces.cloud(i, .15)[:, :3] for i in range(len(spaces.SEATED))])))*STEP
    P = dressing.measured([])
    V = views()
    eyes = np.concatenate([np.tile(e, (len(t), 1)) for e, t in V])
    aims = np.concatenate([np.array(t, float) for _, t in V])
    rows, T = [], []
    areas = [("street", i, dressed.lengths(line, w)) for i, line, w in P["streets"]]
    areas = [(k, f"{i} {n+1}", q) for k, i, cut in areas for n, (_, q) in enumerate(cut)]+[("space", i, dressed.grid(poly)) for i, poly in P["spaces"] if i != "Egg"]
    stop, drift, past = set(), 0, {}
    for turn in range(400):
        S = dressed.Scene(P["solid"], np.concatenate([P["dressing"], *T]))
        worst, pick = 9, None
        for k, i, q in areas:
            if i in stop:
                continue
            s = dressed.stands(S, q, P["top"](q))
            v = dressed.looks(S, s)
            r = dressed.read(v)
            least, most = dressed.BARS[k]
            need = min(r["dressed"]/least/MARGIN, 1+(most/MARGIN-r["blank"]) if r["blank"] > most/MARGIN else 9)
            if need < 1 and need < worst:
                worst, pick = need, (k, i, s, v, least)
        if pick is None:
            break
        k, i, s, v, least = pick
        past.setdefault(i, []).append(worst)
        if len(past[i]) > 14 and worst-past[i][-13] < .04:
            stop.add(i)
            print("growth alone does no more for", i, round(worst, 2), flush=True)
            continue
        want = np.zeros(GX.shape)
        b, a = np.nonzero(v < least)
        for m in np.unique(b):       # every poor look asks for something from 2.5 to 9 metres off, within its own breadth
            i0, j0 = int((s[m, 1]-8-Y[0])/STEP), int((s[m, 0]-8-X[0])/STEP)
            box = (slice(max(i0, 0), i0+int(16/STEP)), slice(max(j0, 0), j0+int(16/STEP)))
            dx, dy = GX[box]-s[m, 0], GY[box]-s[m, 1]
            d = np.hypot(dx, dy)
            on = (d > 2.0) & (d < 8.)
            j = np.round(np.arctan2(dx[on], dy[on])/(math.tau/36)).astype(int) % 36
            poor = np.zeros(36)
            poor[a[b == m]] = 1
            want[box][on] += (poor+np.roll(poor, 1)+np.roll(poor, -1))[j]/np.maximum(d[on], 4.5)
        want *= free > .42
        if rows:
            old = np.array([p["xy"] for p in rows])
            for x, y in old[-400:]:
                on = (slice(max(0, int((y-1.6-Y[0])/STEP)), max(0, int((y+1.6-Y[0])/STEP))), slice(max(0, int((x-1.6-X[0])/STEP)), max(0, int((x+1.6-X[0])/STEP))))
                want[on] *= .55
        if want.max() <= 0:
            stop.add(i)
            print("no free ground is left for", i, round(worst, 2))
            continue
        c = np.unravel_index(np.argmax(want*g.uniform(.9, 1.1, want.shape)), want.shape)
        cx, cy, z = X[c[1]], Y[c[0]], Z[c]
        what, (lo, hi) = kind(z, drift, high[c], solid[c])
        n, a0, long = g.integers(3, 9), g.uniform(0, math.pi), g.uniform(.8, 1.5)
        main, among = what, [q for q in ("fern", "shrub", "leafy") if q != what]
        new = []
        for t in range(n*14):
            if len(new) == n:
                break
            u, w = g.normal(0, 1.1*long), g.normal(0, 1.05)
            x, y = cx+u*math.cos(a0)-w*math.sin(a0), cy+u*math.sin(a0)+w*math.cos(a0)
            jx, jy = int(round((x-X[0])/STEP)), int(round((y-Y[0])/STEP))
            if not (0 <= jx < len(X) and 0 <= jy < len(Y)):
                continue
            what = main if g.random() < .62 else among[int(g.random() < .4)]
            if solid[jy, jx] < 1.3:          # at the foot of what is built there is only fern
                what = "fern"
            tall = min(high[jy, jx]*g.uniform(.72, 1.), (hi-(hi-lo)*min(1, math.hypot(u, w)/2.2))*g.uniform(.58, 1.1))
            K = plants.KINDS[what]
            tall = min(max(tall, K["least"]), K["most"])
            r = K["spread"]*tall/2*.8
            if tall > high[jy, jx] or free[jy, jx] < max(.25, r*.8) or any(math.hypot(x-p["xy"][0], y-p["xy"][1]) < .42*(r+p["r"]) for p in rows[-600:]+new):
                continue
            row = dict(kind=what, at=plan.world(x, y, plan.ground(x, y)-.02), tall=round(float(tall), 2), wide=round(float(r*2.3), 2), turn=round(float(g.uniform(0, math.tau)), 2), xy=(x, y), r=r)
            q = dressing.shape(row)
            new.append({**row, "T": q})
        good = []
        for p in new:          # none that hides what has to be seen
            H = dressed.Scene(np.zeros((0, 3, 3)), p["T"])
            d = aims-eyes
            L = np.linalg.norm(d, axis=1)
            t, _ = H.hit(eyes, d/L[:, None])
            if not (t < L-.1).any():
                good.append(p)
        if len(good) < 2:
            free[max(0, c[0]-3):c[0]+4, max(0, c[1]-3):c[1]+4] = 0
            continue
        drift += 1
        for p in good:
            T.append(p.pop("T"))
            rows.append({**p, "drift": drift, "by": i})
        if drift % 20 == 0:
            print(drift, "drifts,", len(rows), "plants; the poorest is", i, round(worst, 2), flush=True)
    why = dict(leafy="broad and stiff leaves, in the wet and on the rise", fern="ferns in the shade at the foot of the figures and the roots", shrub="a low bush where nobody walks")
    out = [dict(id=f"teel-fen/drift-{p['drift']:02}-{k+1:03}", kind=p["kind"], at=p["at"], tall=p["tall"], wide=p["wide"], turn=p["turn"], why=why[p["kind"]]) for k, p in enumerate(rows)]
    (dressing.D/"plants.json").write_text("[\n"+",\n".join(json.dumps(p) for p in out)+"\n]\n")
    print(drift, "drifts,", len(out), "plants;", {k: sum(p["kind"] == k for p in out) for k in why})


if __name__ == "__main__":
    main()
