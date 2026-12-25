"""python cities/teel-fen/look.py OUT [--big] [view ...]     The place from a walker's eye. Needs Blender's own Python (the bpy package)."""
import json
import math
import pickle
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1]/"kits"/"core")]
from lite.show import Stage  # noqa: E402


def views(at):
    """name: eye, aim, lens. at(k): where a piece stands."""
    V = dict(road=((31, 21.5, 4.4), (50, 13.5, 3.3), 24), line=((46, -6.5, 4.2), (10, -2.5, 3.6), 26), last=((47.6, .2, 3.5), (50.05, -2.1, 2.75), 40), face=((49.3, -.95, 3.15), (50.03, -2.1, 3.12), 60), back=((52.2, -4.6, 3.6), (50.1, -2.0, 2.8), 38),
             house=((50.5, 11.5, 3.9), (54.4, 21, 4.0), 24), lip=((45.6, 17.5, 3.8), (52, 21.0, 3.6), 24), slump=((-2.74, -1.94, 5.4), (-2.74, 8.86, 2.6), 24), crust=((-7.6, 14.6, 5.5), (-2.4, 10.2, 4.2), 24), bank=((-6.9, 5.2, 5.2), (-2.2, 10.0, 3.3), 22), through=((-124.6, -25.6, 3.7), (-124.4, -12, 3.2), 20), mouth=((-2.34, 3.86, 3.8), (-2.74, 8.86, 2.9), 24),
             beast=((-144.5, -30, 3.4), (-125.5, -16.5, 4.7), 23), belly=((-136, -20, 3.7), (-124, -15, 3.6), 22), neck=((-121.5, 2.5, 3.6), (-124.6, -10, 3.4), 26), inside=((-124.2, -7.6, 3.6), (-124.5, -24, 3.0), 18), hill=((-92, -7, 5.4), (-124, -17, 4.0), 32),
             far=((52, 9.5, 4.2), (-60, -6, 3.6), 20), rump=((-112, -36, 4.6), (-124, -18, 3.6), 24), wait=((29.5, 20.8, 4.4), (37.6, 14.6, 3.7), 40), air=((30, -46, 34), (22, 2, 2), 26), kinds=((-16, -10.5, 4.9), (-3, -2.5, 4.0), 30), post=((-52.6, -9.8, 5.5), (-48.2, -6.6, 4.7), 30), egg=((54.6, 17.0, 3.9), (52.9, 22.2, 3.5), 18), end=((-65, -12.2, 5.3), (-50, -7, 4.6), 32))
    V.update(walk=((41.5, -5.6, 3.95), (24, -6.0, 3.3), 24), middle=((-8, -5.0, 5.3), (-24, -5.6, 4.4), 24), last_walk=((-36, -8.6, 5.65), (-56, -8.6, 4.7), 24), creek=((60.4, -2.2, 3.1), (66.5, 4.6, 1.1), 24), kneel=((37.6, 9.6, 4.3), (45.0, 5.0, 2.7), 24), south=((60, -4.4, 3.3), (76, -17, 1.6), 24), hair=((-123.2, -13.6, 3.7), (-125.2, -7.4, 3.5), 18))
    for i in range(1, 34):       # one figure close, from in front and to the side
        k = next((r for r in at if r[5] == f"figure {i+1} of the line, counted from the tree"), None)
        if k:
            _, x, y, a, z, _ = k
            d = np.array([math.sin(-a+.75), math.cos(-a+.75)])
            V[f"f{i+1}"] = ((x+3.3*d[0], y+3.3*d[1], z+1.6), (x, y, z+1.05), 32)
    return V


def main():
    a = sys.argv[1:]
    a = a[a.index("--")+1:] if "--" in a else a
    big, sun = "--big" in a, (27, 62) if "--morning" in a else (27, 262) if "--west" in a else (27, 238)          # what looks east is drawn in the morning; --west: later, when the raised leg's shadow falls clear of the ridge
    out, *want = [q for q in a if not q.startswith("--")]
    D = pickle.loads((HERE/"draft"/"maps"/"scene.pkl").read_bytes())
    sys.path.insert(0, str(HERE))
    at = json.loads((HERE/"draft"/"maps"/"seated.json").read_text())
    S = Stage(D["skins"], cutout=D["cut"], maps=D["maps"], sun=sun, sky=.9, both=("water", "ground", "sedge", "leaf"))
    m = S.material("ground")
    n, l = m.node_tree.nodes, m.node_tree.links
    p = n["Principled BSDF"]
    p.inputs["IOR"].default_value = 1.0          # bare earth has no sheen when the sun is low
    for k, v in (("RooMud.png", "Base Color"), ("RooMud_n.png", "Normal")):
        t = n.new("ShaderNodeTexImage")
        t.image = S.b.data.images.load(str(Path(D["maps"])/k))
        if v == "Normal":
            t.image.colorspace_settings.name = "Non-Color"
            q = n.new("ShaderNodeNormalMap")
            q.inputs[0].default_value = .5
            l.new(t.outputs[0], q.inputs[1])
            l.new(q.outputs[0], p.inputs[v])
        else:
            c, x = n.new("ShaderNodeVertexColor"), n.new("ShaderNodeMix")
            x.data_type, x.blend_type = "RGBA", "MULTIPLY"
            x.inputs[0].default_value = 1
            l.new(t.outputs[0], x.inputs[6])
            l.new(c.outputs[0], x.inputs[7])
            l.new(x.outputs[2], p.inputs[v])
    for k, m in D["pieces"].items():
        S.piece(k, {q: [np.frombuffer(a[0], "f4").reshape(a[1]) for a in v] for q, v in m.items()})
    for k, x, y, a, z, s in D["refs"]:
        S.place(k, (x, y, z), a, s)
    for q in json.loads((HERE/"draft"/"fires.json").read_text()):          # the lanterns that hang in the egg and in the beast shine here as they do in the game
        if q["kind"] != "lantern":
            continue
        L = S.b.data.lights.new("lamp", "POINT")
        L.energy, L.color, L.shadow_soft_size = 110, (1., .66, .34), .10
        o = S.b.data.objects.new("lamp", L)
        x, y, z = q["at"]
        o.location = ((x+81000)/70, (y-141066)/70, z/70-.12)
        S.s.collection.objects.link(o)
    W = views(at)
    for v in want or [k for k in W if not k[1:].isdigit()]:
        eye, aim, lens = W[v]
        S.shoot(Path(out)/f"{v}.jpg", eye, aim, lens, size=(1280, 803) if big else (900, 565), spp=20 if big else 14)


if __name__ == "__main__":
    main()
