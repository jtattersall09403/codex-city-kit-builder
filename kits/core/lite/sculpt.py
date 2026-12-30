"""python kits/core/lite/sculpt.py bake DIR OUT/SHEET NAME=HEIGHT[:TRIANGLES[:TURN]] ...     Sculpts to one sheet and light meshes, once, when a piece is made.

What a player looks in the face, or what a scene is known by, is not drawn by hand: a picture of it alone on a plain ground is made from its study, an image-to-model maker turns the picture into a sculpt
(DIR/NAME.glb), and this brings the sculpt to the game's cost: a few thousand triangles, laid out in its own square of one sheet, with the sculpt's folds baked into the sheet's colour and normals. What it
writes, SHEET.npz, SHEET_d.jpg and SHEET_n.jpg, is all the kit needs: the sculpts are not kept. Up to four pieces share a sheet. Height is in metres, turn in degrees; a piece looks to -y, its foot at 0."""
import math
import sys
from pathlib import Path

import numpy as np

SIZE = 2048


def skin(V, F, n=230):
    """The outside of a sculpt as one closed surface: a sculpt is full of shells that nobody sees, and they would take half the triangles and half the sheet."""
    from scipy import ndimage as nd
    from skimage.measure import marching_cubes
    h, pad = float(np.ptp(V, axis=0).max())/n, 6
    lo = V.min(0)-pad*h
    G = np.zeros(np.ceil((V.max(0)-lo)/h).astype(int)+pad, bool)
    for a in np.linspace(0, 1, 5):
        for b in np.linspace(0, 1-a, 5):
            q = ((V[F[:, 0]]*(1-a-b)+V[F[:, 1]]*a+V[F[:, 2]]*b-lo)/h).astype(int)
            G[tuple(q.T)] = True
    ball = nd.generate_binary_structure(3, 1)
    out, k = nd.label(~nd.binary_dilation(G, ball, 3))
    full = nd.binary_erosion(out != out[0, 0, 0], ball, 3) | G
    P, T, *_ = marching_cubes(nd.gaussian_filter(full.astype("f4"), .8), .5)
    own, k = nd.label(full)
    P = P*h+lo+h/2
    keep = P[T][..., 2].max(1) > h*2.5                                 # its underside stands on the floor
    return P, T[keep][:, ::-1]


def bake(src, wants):
    import bpy
    from PIL import Image
    bpy.ops.wm.read_factory_settings(use_empty=True)
    S = bpy.context.scene
    S.render.engine = "CYCLES"
    S.cycles.samples, S.cycles.device = 4, "CPU"
    out, sheets = {}, {}
    for k in ("d", "n", "o"):
        im = bpy.data.images.new(f"made_{k}", SIZE, SIZE, float_buffer=False)
        im.colorspace_settings.name = "sRGB" if k == "d" else "Non-Color"
        im.generated_color = (.5, .5, 1, 1) if k == "n" else (.5, .45, .36, 1) if k == "d" else (1, 1, 1, 1)
        sheets[k] = im
    for i, (name, height, tris, turn) in enumerate(wants):
        before = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=str(src/f"{name}.glb"))
        new = [o for o in set(bpy.data.objects)-before if o.type == "MESH"]
        bpy.ops.object.select_all(action="DESELECT")
        for o in new:
            o.select_set(True)
        bpy.context.view_layer.objects.active = new[0]
        if len(new) > 1:
            bpy.ops.object.join()
        hi = bpy.context.view_layer.objects.active
        bpy.ops.object.parent_clear(type="CLEAR_KEEP_TRANSFORM")
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
        V = np.empty(len(hi.data.vertices)*3, "f4")
        hi.data.vertices.foreach_get("co", V)
        V = V.reshape(-1, 3)
        c, s = math.cos(turn), math.sin(turn)
        V = V@np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]], "f4")
        lo_, hi_ = V.min(0), V.max(0)
        V = (V-[(lo_[0]+hi_[0])/2, (lo_[1]+hi_[1])/2, lo_[2]])*height/(hi_[2]-lo_[2])
        hi.data.vertices.foreach_set("co", V.ravel())
        hi.data.update()
        for m in hi.data.materials:                                   # colour as it is, never lit twice
            b = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
            if b:
                for l in list(m.node_tree.links):
                    if l.to_node == b and l.to_socket.name in ("Metallic", "Alpha"):
                        m.node_tree.links.remove(l)
                b.inputs["Metallic"].default_value = 0.
        F = np.empty(len(hi.data.polygons)*3, "i4")
        hi.data.polygons.foreach_get("vertices", F)
        A_, F_ = skin(V, F.reshape(-1, 3))
        me = bpy.data.meshes.new(f"lo{i}")
        me.from_pydata(A_.tolist(), [], F_.tolist())
        lo = bpy.data.objects.new(f"lo{i}", me)
        S.collection.objects.link(lo)
        bpy.ops.object.select_all(action="DESELECT")
        lo.select_set(True)
        bpy.context.view_layer.objects.active = lo
        d = lo.modifiers.new("d", "DECIMATE")
        d.ratio = min(1., tris/len(lo.data.polygons))
        bpy.ops.object.modifier_apply(modifier="d")
        while lo.data.uv_layers:
            lo.data.uv_layers.remove(lo.data.uv_layers[0])
        lo.data.uv_layers.new(name="u")
        bpy.ops.object.shade_smooth()
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.uv.smart_project(angle_limit=math.radians(80), island_margin=.003, area_weight=.3)
        bpy.ops.uv.pack_islands(margin=.003)
        bpy.ops.object.mode_set(mode="OBJECT")
        L = lo.data.uv_layers[0].data
        U = np.empty(len(L)*2, "f4")
        L.foreach_get("uv", U)
        U = U.reshape(-1, 2)
        n = 1 if len(wants) == 1 else 2
        U = (U*.985+.0075+[i % 2, i//2])/n
        L.foreach_set("uv", U.astype("f4").ravel())
        mat = bpy.data.materials.new(f"b{i}")
        mat.use_nodes = True
        lo.data.materials.clear()
        lo.data.materials.append(mat)
        for p in lo.data.polygons:
            p.material_index = 0
        node = mat.node_tree.nodes.new("ShaderNodeTexImage")
        mat.node_tree.nodes.active = node
        bpy.ops.object.select_all(action="DESELECT")
        hi.select_set(True)
        lo.select_set(True)
        bpy.context.view_layer.objects.active = lo
        k = dict(use_selected_to_active=True, cage_extrusion=height*.02, max_ray_distance=height*.05, margin=6, use_clear=False)
        node.image = sheets["d"]
        bpy.ops.object.bake(type="DIFFUSE", pass_filter={"COLOR"}, **k)
        node.image = sheets["n"]
        bpy.ops.object.bake(type="NORMAL", normal_space="TANGENT", normal_g="POS_Y", **k)
        S.cycles.samples = 24
        node.image = sheets["o"]
        bpy.ops.object.bake(type="AO", **k)
        S.cycles.samples = 4
        lo.data.calc_loop_triangles()
        T = np.array([t.loops for t in lo.data.loop_triangles])
        vi = np.array([l.vertex_index for l in lo.data.loops])
        P = np.array([v.co for v in lo.data.vertices], "f4")
        N = np.array([v.normal for v in lo.data.vertices], "f4")
        out.update({f"{name}_P": P[vi[T]], f"{name}_N": N[vi[T]], f"{name}_U": U[T].astype("f4")})
        print(name, len(T), "triangles from", len(hi.data.polygons), flush=True)
        for o in (hi, lo):
            bpy.data.objects.remove(o)
    A = {}
    for k, im in sheets.items():
        a = np.empty(SIZE*SIZE*4, "f4")
        im.pixels.foreach_get(a)
        A[k] = np.rint(np.clip(a.reshape(SIZE, SIZE, 4)[::-1, :, :3], 0, 1)*255).astype("u1")
    o = A["o"].mean(-1, keepdims=True)/255.
    return out, (A["d"]*(.35+.65*o)).astype("u1"), A["n"]


def main(a):
    from PIL import Image
    src, out_, wants, a = Path(a[0]), Path(a[1]), [], a[2:]
    out_.parent.mkdir(parents=True, exist_ok=True)
    for w in a:
        n, r = w.split("=")
        r = [float(q) for q in r.split(":")]
        wants.append((n, r[0], int(r[1]) if len(r) > 1 else 3000, math.radians(r[2]) if len(r) > 2 else 0.))
    out, d, n = bake(src, wants)
    np.savez_compressed(out_.with_name(out_.name+".npz"), **{k: v.astype("f2") if not k.endswith("U") else v for k, v in out.items()})
    Image.fromarray(d).save(out_.with_name(out_.name+"_d.jpg"), quality=90)
    Image.fromarray(n).save(out_.with_name(out_.name+"_n.jpg"), quality=88, subsampling=0)


def figure(folder, sheet, name):
    """A baked piece: (triangles' corners, their normals, their places on the sheet), its foot at 0, in metres, looking to -y."""
    z = np.load(Path(folder)/f"{sheet}.npz")
    return tuple(z[f"{name}_{k}"].astype(float) for k in "PNU")


if __name__ == "__main__":
    main(sys.argv[2:])
