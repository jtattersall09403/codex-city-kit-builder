"""CPU review views only. python cities/show-ayleid/quick_ay.py theatre outside [from-the-stage ...]
QUICK_OUT=/tmp/quick, SIZE=2560x1568, THREADS=2, AO=2, CLEAN=1 to omit planning trees as in look.py.
DRESSED=1 adds the explorer props indoors and outdoors. Run record.py and export_ay.py first.
Requires g++, libembree4.so.4 and the workshop's Python environment.
"""
import ctypes as ct
import importlib.util
import math
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time

import numpy as np
from PIL import Image

import ground
import look
import stock
import view_ay
from lite import plants, fire
from lite.mesh import Mesh
from lite.show import CUBES, Stage, stand_apart

CUT = {"preview-frond", stock.LEAF, stock.COVER, stock.FIBRE, stock.SHED, stock.LOCKS, stock.WASH}
BOTH = CUT | {"land", "water", stock.CLOTH, "preview-leaf", "preview-trunk"}
SKINS = {**view_ay.SKINS, "preview-frond": (1, (.55,.55,.55), 10,.5), "preview-leaf": (1, (.055,.10,.022), 10,.5),
         "preview-trunk": (1, (.10,.07,.045), 10,.5)}
OUT = Path(os.getenv("QUICK_OUT","/tmp/quick"))


def agx(tmp, stage):
    """Sample this installation's colour transform on a log lattice."""
    s = stage.s
    s.render.image_settings.file_format = "PNG"
    s.render.image_settings.color_depth = "16"
    s.render.dither_intensity = 0.
    n = 64
    grid = np.exp2(np.linspace(-14., 8., n))
    data = np.ones((n,n,n,4), "f4")
    data[..., :3] = np.stack(np.meshgrid(grid, grid, grid, indexing="ij"), -1)
    im = stage.b.data.images.new("calibration", n*n, n, float_buffer=True)
    im.pixels.foreach_set(data.ravel())
    path = tmp/"agx.png"
    im.save_render(str(path), scene=s)
    stage.b.data.images.remove(im)
    return np.ascontiguousarray(np.asarray(Image.open(path))[::-1,:,:3])


def ptr(a):
    return ct.c_void_p(a.ctypes.data) if a is not None else None


def room_preview(scene,inside=True,growth=()):
    """Use the explorer layout for the measured loose goods in scene-local metres.
    Stand-ins are temporary draw calls, never written to the export.
    """
    import sys
    here=Path(__file__).resolve().parent
    sys.path.insert(0,str(here.parents[1]/"viewer"/"explorer"))
    import pack
    city=pack.City("show-ayleid")
    record=next(row for row in pack.load(here/"scenes.json")["scenes"] if row["id"]==scene)
    shop=pack.props.Shop(record.get("props") or pack.guess(city,record))
    shop.mine=city.mine()
    out=Mesh()
    from record import SPACES
    # Both records use poses relative to the scene, before the exterior
    # translation into the joint world. The kit furniture is in P already.
    spaces=record["rooms"] if inside else [SPACES[scene][0]]
    for name in spaces:
        folder=city.draft/("rooms" if inside else "outdoors")/name
        room=pack.load(folder/"room.json")
        shop.standing={str(row.get("mesh")).lower() for row in room.get("refs",[])}
        space=pack.Space(name)
        count=pack.furnish(city,shop,space,folder,room,np.eye(4),lambda p:p)
        if city.wrong:
            raise ValueError(city.wrong)
        print(name,count,"loose stand-ins",flush=True)
        for plant in growth:
            key,scale=shop.plant(plant)
            pose=pack.turn(float(plant.get("turn") or 0.),plant["at"])
            space.add(key,shop.made[key],pose@scale)
        for key,shapes,M in space.parts:
            if key not in shop.made:
                continue
            for shape in shapes:
                idx=shape["I"]
                uv=shape["UV"][idx].copy()
                uv[...,1]=1-uv[...,1]
                normal=shape["N"]@np.linalg.inv(M[:3,:3])
                normal/=np.maximum(1e-8,np.linalg.norm(normal,axis=1,keepdims=True))
                mat="preview-frond" if shape["sheet"]==pack.props.LEAF else "preview-goods"
                out.tris(mat,pack.move(M,shape["P"])[idx],uv,shape["C"][idx],normal[idx])
    paint=pack.props.paint
    paint.OUT.mkdir(exist_ok=True,parents=True)
    paint.one(shop.make)
    SKINS["preview-goods"]=(1,(.5,.5,.5),35.,.3)
    return out,paint.OUT/paint.MAKES[shop.make]


def maps(key, inside, hour, arrays, lib, goods=None):
    _, rgb, gloss, spec, *mirror_slot = SKINS[key]
    def sheet(suffix):
        if key=="preview-frond":
            if suffix:
                return None
            from props import leaves
            rgba,_=leaves()
            return np.ascontiguousarray(np.rint(rgba[::-1]*255).clip(0,255).astype("u1"))
        file = stock.HERE/"draft"/"maps"/f"{key}{suffix}.png"
        if key=="preview-goods":
            file=goods.with_name(goods.name+suffix+".png")
        if not file.exists():
            return None
        im = Image.open(file).convert("RGBA")
        return np.ascontiguousarray(np.asarray(im)[::-1])
    d, normal, glow = [sheet(suffix) for suffix in ("", "_n", "_g")]
    arrays.extend((d, normal, glow))
    h, w = (0,0) if d is None else d.shape[:2]
    assert all(m is None or m.shape == d.shape for m in (normal, glow))
    energy = 4.6 if key == stock.PANE and not inside else (2.6 if inside or hour == "night" else 1.4)
    props = np.array([*rgb, gloss, spec, energy, key in CUT, key in BOTH,
                      key == "water", key == stock.PANE and inside], "f4")
    mid = lib.material(ptr(props), w,h, ptr(d), ptr(normal), ptr(glow))
    # Stage.metal takes the optional mirror slot from the material record.
    mirror = mirror_slot[0] if mirror_slot else stock.LOOKS.get(key, {}).get("env")
    if mirror:
        name, scale = mirror
        ramp = (np.asarray(CUBES[name])/255.)**2.2
        ramp = np.asarray(2.*scale*ramp, "f4")
        lib.mirror(mid,ptr(ramp))
    return mid


def geometry(P, extra):
    pieces = {}
    for k, x,y,z,a in P.refs:
        if k not in pieces:
            pieces[k] = {m: (v[0] if m in BOTH else stand_apart(v[0]), *v[1:])
                         for m,v in view_ay.Place.PIECES[k].merged().items()}
        yield pieces[k], (x,y,z), a
    for m in extra.values():
        yield m.merged(), (0,0,0), 0.
    for row in P.water:
        m = Mesh()
        m.poly("water", [(*p, 0.) for p in row["outline"]], [(0,0)]*len(row["outline"]))
        yield m.merged(), row["at"], 0.
    for p in P.plants:
        for k,v in zip(("preview-leaf", "preview-trunk"), plants.stand_in(p)):
            if len(v):
                yield {k:(v, np.zeros(v.shape[:2]+(2,)), np.ones_like(v), np.zeros_like(v))}, (0,0,0), 0.


def assemble(lib, P, extra, inside, hour, arrays, stage, goods=None):
    ids = {}
    for merged, xyz, yaw in geometry(P, extra):
        c,s = math.cos(yaw), math.sin(yaw)
        R = np.array([[c,s,0],[-s,c,0],[0,0,1]], "f4")
        for key,(p,uv,col,n) in merged.items():
            if key not in ids:
                ids[key] = maps(key, inside, hour, arrays, lib, goods)
            data = np.empty((*p.shape[:2],11), "f4")
            data[...,:3] = p@R+xyz
            data[...,3:6] = n@R
            data[...,6:9] = col
            data[...,9:] = uv
            lib.mesh(ptr(data), len(p), ids[key])
    if P.fires:
        # Read the preview flame cards and coal geometry directly from the same generator.
        for ob in fire.draw(stage.b, P.fires, bright=1.2):
            mesh = ob.data
            mesh.calc_loop_triangles()
            for i, mat in enumerate(mesh.materials):
                tris = [q for q in mesh.loop_triangles if q.material_index == i]
                if not tris:
                    continue
                tex = [node.image for node in mat.node_tree.nodes if node.type == "TEX_IMAGE"]
                heat = None
                w = h = 0
                if tex:
                    w,h = tex[-1].size
                    heat = np.empty((h,w,4), "f4")
                    tex[-1].pixels.foreach_get(heat.ravel())
                    arrays.append(heat)
                node = mat.node_tree.nodes.get("Principled BSDF")
                rgb = list(node.inputs[0].default_value[:3]) if node else [0]*3
                energy = 1 if node else mat.node_tree.nodes["Emission"].inputs[1].default_value
                props = np.array([*rgb, 3,.1,energy, 0,1,0,0], "f4")
                mid = lib.material(ptr(props), w,h,None,None,None)
                lib.flame(mid,ptr(heat),int(not node))
                data = np.zeros((len(tris),3,11),"f4")
                for j,q in enumerate(tris):
                    data[j,:,:3] = [mesh.vertices[v].co for v in q.vertices]
                    data[j,:,6:9] = 1
                    data[j,:,9:] = [mesh.uv_layers.active.data[l].uv for l in q.loops]
                lib.mesh(ptr(data),len(data),mid)
    if lib.build():
        raise RuntimeError("Embree could not assemble the scene")


def lighting(P, hour, inside, eye, aim):
    h = view_ay.HOURS[hour]
    el,az = np.radians(h["sun"])
    sun = (np.cos(el)*np.sin(az),np.cos(el)*np.cos(az),np.sin(el))
    power,colour = dict(night=(.35,(.55,.68,1)), dawn=(4.8,(1,.72,.47)),
                        dusk=(2.6,(1,.62,.38))).get(hour,(5.6,(1,.87,.70)))
    sky = dict(dawn=(1,.69,.47,.64,.53,.62,.14,.27,.48,.17),
               dusk=(1,.52,.23,.44,.27,.30,.09,.17,.38,.21)).get(
                   hour,(.66,.68,.66, .41,.49,.59, .16,.30,.52,.275))
    carried = inside and not (P.lights or P.fires)
    ambient = (.018,.021,.024) if carried else (.030,.034,.038)
    world = np.array([*sun,*(np.array(colour)*power/math.pi),*sky,1.35*h["sky"],inside,*ambient], "f4")
    lights = list(P.lights)
    for q in fire.lights(P.fires):
        lights.append(dict(at=q["at"], watts=45*q["radius"]/3.7, colour=(1,.60,.28)))
    if carried:
        f = np.subtract(aim,eye,dtype=float)
        f /= np.linalg.norm(f)
        r = np.cross(f,[0,0,1])
        r /= max(np.linalg.norm(r),1e-6)
        lights.append(dict(at=eye-.19*r+.23*f-.22*np.cross(r,f),watts=248,colour=(1,.54,.27)))
    lamps = np.array([[*q["at"],*(np.array(q["colour"])*q["watts"]/(4*math.pi**2)),
                       inside or q.get("shadow",False) or bool(q.get("beam")), q.get("beam",0),
                       .4 if q.get("beam") else (.30 if carried else .12)] for q in lights],"f4")
    return world,lamps


def main(scene,side="outside",*want):
    start = time.monotonic()
    # Keep the scene out of the explorer's import namespace. Its own
    # library.py supplies the measured stand-ins for every scene.
    spec = importlib.util.spec_from_file_location("ay_scene_"+scene, Path(__file__).with_name(scene+".py"))
    M = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(M)
    cameras = {**M.VIEWS[side], **getattr(M,"CLOSE",{}).get(side,{})}
    views = {k.replace(" ","-"):v for k,v in cameras.items()}
    inside = side != "outside"
    hour = "day" if inside else M.HOUR
    exposure = getattr(M,"EXPOSURE",{}).get(side,1. if inside else .3)
    w,h = map(int,os.getenv("SIZE","2560x1568").split("x"))
    threads = int(os.getenv("THREADS","2"))
    out = OUT/scene
    out.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory() as path:
        tmp = Path(path)
        subprocess.run(["g++","-std=c++17","-shared","-fPIC","-march=native","-O3","-fopenmp",
                        Path(__file__).with_suffix(".cpp"),"-o",tmp/"quick.so","-l:libembree4.so.4"],check=True)
        stage = Stage({})
        lut = agx(tmp, stage)
        lib = ct.CDLL(str(tmp/"quick.so"))
        lib.setup(threads,ptr(lut))
    P = getattr(M,side)()
    if not inside:
        P.water.append(ground.water(scene))
        if os.getenv("CLEAN"):
            P.plants = [p for p in P.plants if p["kind"] not in {"banana","tree","slim","tallpalm"}]
    arrays = []
    extra={} if inside else look.land(scene,P)
    goods=None
    if os.getenv("DRESSED")=="1":
        # Match the Explorer's temporary plants, including their painted
        # leaves. Neither preview meshes nor textures go into the kit.
        extra["props"],goods=room_preview(scene,inside,P.plants)
        P.plants=[]
    assemble(lib,P,extra,inside,hour,arrays,stage,goods)
    print("assembled",round(time.monotonic()-start,1),"s",flush=True)
    pixels = np.empty((h,w,3),"u1")
    for slug in want or views:
        start = time.monotonic()
        eye,aim,lens,*e = views[slug]
        world,lamps = lighting(P,hour,inside,eye,aim)
        cam = np.array([*eye,*aim,lens,2**(exposure+sum(e))],"f4")
        lib.render(ptr(cam),ptr(world),ptr(lamps),len(lamps),w,h,int(os.getenv("AO","2")),ptr(pixels))
        filename = out/f"{slug}.jpg"
        Image.fromarray(pixels).save(filename,quality=95,subsampling=0)
        print(filename,round(time.monotonic()-start,1),"s",flush=True)


if __name__ == "__main__":
    main(*sys.argv[1:])
