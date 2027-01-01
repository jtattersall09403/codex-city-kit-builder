"""python cities/show-woven-floating/paint.py [name ...]     Every sheet of the show into draft/maps; one already there is left."""
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from stock import CARVED, HERE, PAINT, ROOT, SIZE, field

OUT = HERE/"draft"/"maps"


def ground(seed=5):
    """For the pictures only: mud and short grass, where the game has its own ground."""
    n = field.noise
    big, mid = n(seed, 2, 9, 1.4), n(seed+1, 8, 60, 1.)
    blade = n(seed+2, 20, 500, .55, stretch=2.6)+.8*n(seed+3, 30, 600, .5, stretch=.45)
    grass = field.ease(.5*big+mid+.5*blade, -1.2, .9)
    C = field.mix(np.array((.105, .085, .058), "f4"), np.array((.085, .098, .040), "f4"), grass)*(1+.24*blade*grass+.10*mid)[..., None]
    h = .012*blade*grass+.008*mid+.010*big
    return (*field.develop(C.clip(0, 1).astype("f4"), h.astype("f4"), (.12+0*h).astype("f4"), 3., "plaster", .7), 3.)


ALL = {**PAINT, **dict.fromkeys(CARVED), "ground": ground}


def one(k):
    if k in CARVED:                                         # baked with its models: as it is, its shine from its tone
        from PIL import Image
        d, n = (Image.open(ROOT/f"kits/woven-reed/made/{CARVED[k]}_{q}.jpg").convert("RGB") for q in "dn")
        if k == "WrBeast":                                  # the carving is its own; the years are on it: stained from the ground and in its splits, pitted, bleached where the sun lies
            from sheets import beast
            S = d.width
            c, h, _ = beast.old_bone((S, S), S/1.4, base=(206, 188, 150), cracks=60, seed=9)[:3]
            r = c/np.median(c.reshape(-1, 3), 0)
            a = (np.asarray(d, "f4")/255)**2.2
            n_ = lambda s, lo, hi, b: field.noise(s, lo, hi, b, shape=(S, S))
            dirt = field.ease(n_(31, 2, 18, 1.4)+.5*n_(32, 20, 160, 1.), .1, 1.9)[..., None]
            deep = np.clip(1.25-a.mean(-1, keepdims=True)/max(1e-3, float(np.median(a.mean(-1)))), 0, 1)
            r = field.blur(r.mean(-1), 5)[..., None]; a = a*np.clip(r, .45, 1.15)**.45*(1-.66*np.maximum(dirt*.80, deep)*np.array([.52, .76, 1.]))*np.array([.84, .79, .70])
            d = Image.fromarray((np.clip(a, 0, 1)**(1/2.2)*255).astype("u1"))
            q = np.asarray(n, "f4")/127.5-1
            gy, gx = np.gradient(h*S/1.4)
            q[..., 0] -= .28*gx; q[..., 1] += .28*gy
            q /= np.linalg.norm(q, axis=-1, keepdims=True)
            n = Image.fromarray(((q+1)*127.5).clip(0, 255).astype("u1"))
        if k == "WrFaces":                                  # paint a generation old: duller, smoke in every cut, worn to the wood where a hand takes hold
            S = d.width
            n_ = lambda s, lo, hi, b: field.noise(s, lo, hi, b, shape=(S, S))
            a = (np.asarray(d, "f4")/255)**2.2
            lum = a.mean(-1, keepdims=True)
            soot = field.ease(n_(51, 2, 20, 1.4)+.5*n_(52, 30, 300, .8), .0, 1.8)[..., None]
            a = (a*.72+lum*.28*np.array([1.08, 1., .86]))*(1-.52*soot*np.array([.8, .92, 1.]))*(1+.16*n_(53, 60, 700, .5)[..., None])*.80
            d = Image.fromarray((np.clip(a, 0, 1)**(1/2.2)*255).astype("u1"))
        g = np.asarray(d.convert("L"), "f4")/255
        d.save(OUT/f"{k}_d.png", compress_level=1)
        d.save(OUT/f"{k}.png", compress_level=1)
        Image.fromarray(np.dstack([np.asarray(n), np.rint(np.clip(.10+.5*g, 0, 1)*255)]).astype("u1")).save(OUT/f"{k}_n.png", compress_level=1)
        return k
    c, h, s, m, *more = ALL[k]()
    a, g = (list(more)+[None, None])[:2]
    field.save(OUT, k, c, h, s, m, alpha=a, glow=g)
    (OUT/f"{k}.png").write_bytes((OUT/f"{k}_d.png").read_bytes())
    return k


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    want = sys.argv[1:]
    todo = [k for k in ALL if k in want or not want and not (OUT/f"{k}_d.png").exists()]
    with ProcessPoolExecutor(4) as ex:
        for k in ex.map(one, todo):
            print("painted", k, flush=True)
