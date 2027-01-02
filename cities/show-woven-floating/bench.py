"""python cities/show-woven-floating/bench.py OUT [name ...]     Pieces alone, small, to work on. Never a hand-over's picture."""
import math
import sys
from pathlib import Path

from stock import AGA, CUT, FIBRE, HERE, INN, LIT, LOOKS, PANE, THREE, TUM, mesh  # noqa: F401


def skins(P):
    return {k: (1, (.5, .45, .38), LOOKS.get(k, {}).get("gloss", 30), LOOKS.get(k, {}).get("spec", .3)) for k in P}


def stage(P, glow=2., **k):
    from lite.show import Stage
    used = {q for m in P.values() for q in m.parts}
    K = skins(used)
    K.update(ground=(1, (.2, .17, .13), 6, .04), water=(1, (.018, .030, .026), 300, .6))
    S = Stage(K, cutout=CUT, maps=HERE/"draft"/"maps", **k)
    for n in (LIT, PANE):
        if n in used:
            m = S.material(n)
            t = m.node_tree.nodes.new("ShaderNodeTexImage")
            t.image = S.b.data.images.load(str(HERE/"draft"/"maps"/f"{n}_g.png"))
            p = m.node_tree.nodes["Principled BSDF"]
            m.node_tree.links.new(t.outputs[0], p.inputs["Emission Color"])
            p.inputs["Emission Strength"].default_value = glow
    return S


def show(out, P, at, eye, aim, lens=30, size=(1000, 620), spp=12, flat=True, **k):
    S = stage(P, **k)
    if flat:
        g = mesh.Mesh()
        g.quad("ground", (-60, -60, 0), (60, -60, 0), (60, 60, 0), (-60, 60, 0), [(-20, -20), (20, -20), (20, 20), (-20, 20)])
        S.piece("ground", g.merged())
        S.place("ground")
    for n, m in P.items():
        S.piece(n, m.merged())
        S.place(n, *at[n])
    S.shoot(out, eye, aim, lens, size, spp)


if __name__ == "__main__":
    import woven as W
    out = Path(sys.argv[1])
    A = dict(hall=W.run(THREE, [(0, 0), (0, 9.6)], 4.8, 3.6, windows=((.4, -1),), hole=.55, age=.25), dome=W.round_(THREE, 2.6, 3.4, "dome", doors=(-1.2,), windows=((-2.6, 1.5),), age=.1),
             cone=W.round_(THREE, 2.6, 5.6, "cone", doors=(-1.8,), age=.45), quill=W.round_(AGA, 1.6, 7., "quill", "painted", doors=(-1.6,), windows=((-1.6, 4.4),), lean=.8), basket=W.round_(THREE, 2.6, 5., "basket", "woven", doors=(-1.5,)),
             hide=W.run(TUM, [(0, 0), (0, 7.2)], 4.8, 3.4, skin="hide"), shell=W.round_(THREE, 2.2, 3.4, "dome", "shell", doors=(-1.6,)), vane=W.vane(THREE))
    at = dict(hall=((0, 0, 0), .5), dome=((-8, 1, 0),), cone=((-14, 3, 0),), quill=((7, 4, 0),), basket=((12, 6, 0),), hide=((18, 4, 0), .2), shell=((25, 6, 0),), vane=((-3.5, 6, 0),))
    for k, m in A.items():
        print(k, m.count, len(m.parts), m.bounds()[0].round(1), m.bounds()[1].round(1))
    show(out/"bench.jpg", A, at, (4, -20, 4.2), (4, 0, 2.4), 22, (1500, 640), 14)
