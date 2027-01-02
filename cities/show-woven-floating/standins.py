"""For our own pictures only: what the game's held pieces and loose things would fill, as plain shapes of the right size in the right place. Never exported."""
import json
import math

import numpy as np

from stock import BASE, ROOT, THREE, mesh
from lite import cover, wares

H = json.loads((ROOT/"kits/core/furnish/held.json").read_text())["things"]
TONES = dict(book=(.42, .16, .10), fish=(.52, .50, .44), meat=(.40, .15, .11), glass=(.16, .26, .20), clay=(.62, .36, .22), bone=(.80, .76, .66), hide=(.44, .30, .19), herb=(.24, .32, .12), wood=(.45, .33, .22), gem=(.6, .1, .12))
WORDS = (("book", "book"), ("chart", "hide"), ("trodh", "fish"), ("snapper", "fish"), ("fish", "fish"), ("meat", "meat"), ("bottle", "glass"), ("ink", "glass"), ("resin", "gem"), ("shell", "bone"), ("bone", "bone"), ("teeth", "bone"), ("claw", "bone"), ("tusk", "bone"), ("skull", "bone"), ("clam", "bone"), ("oyster", "bone"),
         ("pelt", "hide"), ("hide", "hide"), ("moss", "herb"), ("stinkhorn", "herb"), ("gem", "gem"), ("candle", "bone"), ("doll", "wood"), ("dagger", "glass"), ("pen", "bone"))


def thing(m, name, size, p, yaw, g):
    w, d, h = size
    tone = np.array(next((TONES[t] for k, t in WORDS if k in name), TONES["clay"]))*g.uniform(.8, 1.15)
    at = np.asarray(p, float)
    if any(k in name for k in ("bowl", "dish", "beaker", "pot", "crock", "ewer", "bottle", "mortar", "ink", "candle", "porridge", "soup", "kettle", "theilul", "noodles")):
        r = min(w, d)/2
        prof = [(r*.45, 0), (r*.95, h*.35), (r, h*.6), (r*.4, h*.85), (r*.4, h)] if h > 1.4*r and "beaker" not in name else [(r*.55, 0), (r*.9, h*.6), (r, h), (r*.8, h*.92), (r*.3, h*.3)]
        m.lathe(BASE["earth"], at, prof, n=10, col=np.tile(tone*1.5, (len(prof), 1)))
        return
    if "basket" in name or "bucket" in name:
        cover.bundle(m, [at, at+[0, 0, h*.8]], min(w, d)/2, THREE.fibre, tie=.2, sides=9, seed=int(g.integers(99)), rope=.010, row="cane")
        return
    if "book" in name or "chart" in name or "flatbread" in name:
        m.box("WrSkin", at, (w, d, h), yaw, col=tuple(tone*1.4))
        return
    L, a = (w, yaw) if w > d else (d, yaw+math.pi/2)
    f = np.array([math.cos(a), math.sin(a), 0])*L/2
    r = max(.012, min(w, d, h)/2 if h > .02 else .012)
    c = at+[0, 0, r]
    cover.bundle(m, [c-f, c-f*.3, c+f*.4, c+f], [r*.4, r, r*.9, r*.25], BASE["skin"], tie=.4, sides=7, row="hide", col=tuple(tone*1.3), rope=0, pinch=.98)


def lots(r, furnish):
    """A mesh of every held piece and loose lot of a room, where furnish.json's checked poses and the room's own tops have them."""
    m, g = mesh.Mesh(), np.random.default_rng(5)
    T = json.loads((ROOT/"kits/core/furnish/table.json").read_text())["pieces"]
    R = {q["id"]: q for q in r.reserves}
    for t in furnish["things"]:
        if t.get("role") == "goods":
            names = [(H[i]["name"], H[i]["size"]) for i in t.get("items", ())]
            n = dict(few=3, some=5, full=8)[t.get("amount", "some")]
            on = t["put"].get("on")
            if on in R:
                (x, y, z, a), (w, d, _) = R[on]["position"], R[on]["extent"]
                u = -w/2+.08
                k = 0
                while u < w/2-.10 and k < n:
                    nm, s = names[k % len(names)]
                    q = min(1., (d-.04)/max(s[1], .01), .55/max(s[0], .01))
                    s = [v*q for v in s]
                    u += s[0]/2
                    if u+s[0]/2 > w/2-.02:
                        break
                    v = g.uniform(-1, 1)*max(0, d/2-s[1]/2-.02)
                    p = np.array([x+math.cos(a)*u-math.sin(a)*v, y+math.sin(a)*u+math.cos(a)*v, z])
                    thing(m, nm, s, p, a+g.uniform(-.3, .3), g)
                    u += s[0]/2+g.uniform(.03, .10)
                    k += 1
            elif t.get("pose") and "against" in t["put"]:
                x, y, z, a = t["pose"]
                u = -t["wide"]/2
                for k in range(8):
                    nm, s = names[k % len(names)]
                    if u+s[0] > t["wide"]/2+.1:
                        break
                    p = np.array([x+math.cos(a)*(u+s[0]/2), y+math.sin(a)*(u+s[0]/2), z])
                    thing(m, nm, s, p, a, g)
                    u += s[0]+.04
        elif t.get("pose") and t.get("piece") in T:
            x, y, z, a = t["pose"]
            q = T[t["piece"]]
            w, d, h = q["size"]
            lo = q["layers"][0]["z"][0]
            if any(k in t["piece"] for k in ("jar", "basket", "urn")):
                m.add(wares.jar(BASE["goods"], f"ware{len(t['id']) % 2}", h, min(w, d)/2, lid=THREE.wood) if "jar" in t["piece"] or "urn" in t["piece"] else basket(h, min(w, d)/2), (x, y, z), a)
            elif "rug" in t["piece"]:
                c = [np.array([x, y, z+.02])+craftspin(a) @ np.array([i*w/2, j*d/2, 0]) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                cover.mat_over(m, c, THREE.fibre, fringe=.1)
            else:
                for l in q["layers"]:
                    for o in l["outlines"]:
                        o = np.array(o)
                        o = o if np.sum(o[:, 0]*np.roll(o[:, 1], -1)-np.roll(o[:, 0], -1)*o[:, 1]) > 0 else o[::-1]
                        P = o @ craftspin(a)[:2, :2].T+(x, y)
                        z0, z1 = z+l["z"][0], z+l["z"][1]
                        m.poly("WrWood", np.column_stack((P, np.full(len(P), z1))), None, .8)
                        for i in range(len(P)):
                            j = (i+1) % len(P)
                            m.quad("WrWood", (*P[i], z0), (*P[j], z0), (*P[j], z1), (*P[i], z1), None, .62)
                del lo
    return m


def craftspin(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.]])


def basket(h, r):
    m = mesh.Mesh()
    for s, k in ((1, .9), (-1, .3)):
        cover.skin(m, lambda u, t: craftspin(u*math.tau) @ np.array([r*(.78+.22*math.sin(math.pi*(.15+.6*t)))*(1 if s > 0 else .95), 0, h*t]), THREE.fibre, "cane", lambda u, t: craftspin(u*math.tau) @ np.array([s, 0, 0.]), wide=.2, col=k)
    cover.bundle(m, [craftspin(a) @ np.array([r*.92, 0, h]) for a in np.linspace(0, math.tau, 13)], .03, THREE.fibre, tie=.3, sides=5, rope=.008)
    return m
