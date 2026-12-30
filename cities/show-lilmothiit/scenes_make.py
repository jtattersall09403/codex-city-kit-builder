"""python cities/show-lilmothiit/scenes_make.py     Writes scenes.json and order.json. Eyes outside are given from the scene's middle and a height over the ground there."""
import json

import land
import rec

O = {}


def v(k, name, eye, look, lens=26, up=1.65, **m):
    x, y = land.AT[k]
    g = lambda p, h: [round(x+p[0], 2), round(y+p[1], 2), round(max(0., float(land.ground(x+p[0], y+p[1])))+h if len(p) < 3 else p[2], 2)]
    return dict(name=name, eye=g(eye, up), look=g(look, 1.4), lens=lens, **m)


def inside(room, k, module, func):
    import importlib
    R = getattr(importlib.import_module(module), func)()
    return [dict(name=n, room=room, eye=list(map(lambda q: round(q, 2), e)), look=list(map(lambda q: round(q, 2), l)), lens=lens) for n, (e, l, lens, ex) in R.views.items()]


def main():
    S = [dict(id="den-village", key="den", title="A fox-folk den village", peoples=["lilmothiit"], review=True, line="An empty village of the Lilmothiit, the fox-folk, round a pool. Someone from Blackrose has made camp under the great dome, and has not found the room behind the fire.", radius=36, rooms=["Warren"], start=(-3.5, -24., 8.), hour="dusk",
              views=[v("den", "from the path", (-4.2, -11.2), (-.6, 6., 2.6), 21), v("den", "across the pool", (9.4, -10.6), (-4., 7.), 24), v("den", "at the great door", (-3.4, 3.4), (-.6, 7.6, 2.5), 24), v("den", "the fallen dome", (6.8, 1.6), (12.4, 6.8), 26), v("den", "from the back door", (-7.4, 1.8), (-13., 8.4, 2.3), 26), v("den", "from the bank", (1.6, 21.8), (-1.6, 4., 2.2), 22)],
              inside=("Warren", "s_den", "warren"), stands_for=["lilmothiit-ruin-m6-m97", "lilmothiit-ruin-14-m113", "lilmothiit-ruin-23-m103", "lilmothiit-ruin-10-m103", "lilmothiit-ruin-m6-m104"],
              covers=["dome", "leaf-crown", "mouth", "den-door", "vent", "ridge", "chamber", "run", "coil", "hoops", "holes", "false-wall", "kit-cache", "hearth", "clay-shelf", "neck-jars", "charms", "murals", "fox-bed", "toys", "store-jars"])]
    for f in ("s_kites", "s_shell", "s_lake", "s_mould"):
        if (rec.HERE/f"{f}.py").exists():
            import importlib
            M = importlib.import_module(f)
            if hasattr(M, "SCENE"):
                S.append(M.SCENE(v))
    out, order = [], []
    for s in S:
        k = s.pop("key")
        ins = s.pop("inside")
        for q in ([ins] if isinstance(ins[0], str) else ins):
            s["views"] += inside(q[0], k, q[1], q[2])
        x, y = land.AT[k]
        a, b, t = s["start"]
        s.update(centre=[x, y], start=[x+a, y+b, round(float(land.ground(x+a, y+b)), 2), t])
        out.append(s)
    (rec.HERE/"scenes.json").write_text(json.dumps(dict(kit="lilmothiit", scenes=out), indent=1)+"\n")
    print(len(out), "scenes", [len(s["views"]) for s in out])


if __name__ == "__main__":
    main()
