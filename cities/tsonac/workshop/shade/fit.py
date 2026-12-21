"""Test the privacy blind against the two real game cuts of the return."""
import argparse
from contextlib import chdir
import importlib.util
import json
import os
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0,str(HERE.parent/'returns'))
spec = importlib.util.spec_from_file_location('return_fit', HERE.parent/'returns/fit.py')
shop = importlib.util.module_from_spec(spec)
spec.loader.exec_module(shop)
from embreex.rtcore_scene import EmbreeScene
from embreex.mesh_construction import TriangleMesh
from fabric import Fabric, frame
from clearance import triangles
from roomcheck import geometry
import return_course
import roomkit
import screens
import shop_shade
import thorn_lens

KEY = 'ArnesianPrivacy'
HOST = 'MarketReturn'
FIT = shop_shade.Fit()
TEST = 'MarketShade'
CAMERA = ([-.86,.642,1.17],[1.08,1.67,1.36],23.)
SUN = (-.52,-.98,.415)


def stage(folder,meta,*,baseline=False):
    # Keep a distinct screen instance and local socket frame for export.
    key,make = (TEST,shop.blind) if baseline else (KEY,shop_shade.shade)
    host = Fabric(HOST,profile='game')
    return_course.shop(host)
    socket, = [s for s in host.sockets if s[0]=='screen']
    layout = [[HOST,0,0,0,0,'Tsonac',1,1,1],[key,*socket[1:],'Tsonac',1,1,1]]
    layout.extend(entry for entry in shop.layout() if entry[0] not in (HOST,TEST))
    model,counts = roomkit.bake(folder,{**shop.LIB,key:make},layout,meta,interior=False)
    return model,counts


def world(rows,pose):
    return rows@frame(pose[4]).T+pose[1:4]


def pieces(folder,model,level):
    atlas = folder/'atlas'
    if level is None:
        return [geometry(atlas,dict(model,layout=[pose]),'collision') for pose in model['layout'][:2]]
    data = np.memmap(atlas/f'city{level}.bin',mode='r',dtype='<f4').reshape(-1,8)
    parts = []
    for pose in model['layout'][:2]:
        groups = model['pieces'][pose[0]][str(level)]
        parts.append({m:data[i//32:i//32+n,:3].reshape(-1,3,3) for m,i,n in groups})
    return parts


def sweep(mesh,step=.005):
    # Pass through the face plane on a fixed grid. The line parameter is
    # displacement in X. Only hits between x=.58 and 1.86 obstruct the ray.
    scene = EmbreeScene()
    hold = TriangleMesh(scene,np.ascontiguousarray(mesh,'f'))
    y,z = np.meshgrid(np.arange(1.04+step*.5,2.36,step),np.arange(.88+step*.5,1.93,step))
    p = np.column_stack([np.full(y.size,1.08),y.ravel(),z.ravel()]).astype('f')
    records = []
    for yaw in (-60,-45,-25,0,25,45,60):
        for rise in (-45,-25,0,25,45):
            direction = np.tile([1,np.tan(np.deg2rad(yaw)),np.tan(np.deg2rad(rise))],(len(p),1)).astype('f')
            misses = []
            for start,sign in ((-.5,1),(.78,-1)):
                hits = scene.run(p+start*direction,direction*sign,output=1)
                misses.append(int(((hits['geomID']<0)|(hits['tfar']>1.28)).sum()))
            records.append([yaw,rise,*misses])
    return dict(rays=len(records)*len(p)*2,leakingAngles=sum(max(r[2:])>0 for r in records),
                openLinesByDirection=np.sum(np.array(records)[:,2:],axis=0).tolist(),
                direct=records[17][2:])


def held(mesh):
    scene = EmbreeScene()
    hold = TriangleMesh(scene,np.ascontiguousarray(mesh,'f'))
    targets = np.array([[1.91,y,z] for y in np.linspace(1.05,2.35,27)
                       for z in np.linspace(.89,1.92,23)],'f')
    result = {}
    for height in (.97,1.20,1.62,1.80):
        eyes = np.array([[x,y,height] for x in (-.9,-.21,.47)
                         for y in np.linspace(.55,2.97,13)],'f')
        start = np.repeat(eyes,len(targets),axis=0)
        rays = np.tile(targets,(len(eyes),1))-start
        hits = scene.run(start,rays,output=1)
        visible = ((hits['geomID']<0)|(hits['tfar']>1)).sum()
        result[str(height)] = [len(hits['tfar']),int(visible)]
    return result


def interval(data):
    return (np.array([data.min(),data.max()],float)*1000).round(3).tolist()


def seats(wood,metal,wall):
    # All measurements in screen-local coordinates. Exclude the rear
    # stops from rail measurements using the z limit of the two knees.
    base = np.linspace(-.03,.03,5)
    normal = np.cross(wood[:,1]-wood[:,0],wood[:,2]-wood[:,0])
    underside = wood[(normal[:,2]<0)&(wood[:,:,2].min(1)>-.052)]
    bed = wood[(normal[:,2]>0)&(wood[:,:,2].max(1)<-.02)]
    results = []
    peg = FIT.width*.5+.111
    for x in (-peg,peg):
        p = np.array([[x+u,0.,-.18+v] for u in base for v in base])
        heel = shop.contact.first(wood,p+[0,.3,0],1,-1)-shop.contact.first(wall,p-[0,.3,0],1,1)
        q = np.array([[x+u,-.175+v,0.] for u in base for v in base*.16])
        rail = shop.contact.first(bed,q+[0,0,.1],2,-1)-shop.contact.first(underside,q-[0,0,.1],2,1)
        centres = np.array([[x+u*.26,0.,-.218+v*.26] for u in base for v in base])
        # The game reduction removes both buried cap fans at near.
        # Sample the retained metal rim against the actual front of the knee.
        ring = np.unique(metal.reshape(-1,3),axis=0)
        ring = ring[(abs(ring[:,0]-x)<.03)&(ring[:,1]>-.064)]
        if len(ring)<6:
            raise ValueError('Missing pin rim')
        pin = ring[:,1]-shop.contact.first(wood,ring-[0,.15,0],1,1)
        projection = (shop.contact.first(wood,centres-[0,.24,0],1,1)-
                      shop.contact.first(metal,centres-[0,.24,0],1,1))
        if np.min(heel)<.035 or np.min(rail)<=0 or np.min(pin)<=0 or np.min(projection)<=0:
            raise ValueError(('Loose fixing',heel.min(),rail.min(),pin.min()))
        results.append(dict(heelMm=interval(heel),railMm=interval(rail),pinMm=interval(pin),capProjectionMm=interval(projection)))
    return results


def aisle(mesh):
    # 1.40 by 2.40 m ribbon past the counter. Deliberate counter incursion.
    radius = np.array([.70,1.20,1.09])
    hits = [int(triangles(mesh-[-.21+offset,1.76,1.10],radius).sum()) for offset in (0,.24)]
    if hits[0] or not hits[1]:
        raise ValueError(('Passage check',hits))
    return hits


def evidence(folder,model,control,base,level):
    a,b = pieces(folder,model,level)
    c,d = pieces(control,base,level)
    pose = model['layout'][1]
    report = {}
    if level is not None:
        wall = np.concatenate(list(a.values()))
        wood = np.concatenate([b['cedar'],b['endgrain']])
        local = (wall-pose[1:4])@frame(pose[4])
        report['grids'] = seats(wood,b['bronze'],local)
        try:
            seats(wood,b['bronze'],local+[0,.075,0])
        except ValueError as exc:
            if exc.args[0][0]!='Loose fixing':
                raise
        else:
            raise ValueError('Missing support accepted')
        a,b,c,d = [world(np.concatenate(list(mesh.values())),p)
                   for mesh,p in zip((a,b,c,d),model['layout'][:2]+base['layout'][:2])]
    combined = np.concatenate([a,b])
    raw = sweep(np.concatenate([c,d]))
    fitted = sweep(combined)
    raw['held'] = held(np.concatenate([c,d]))
    fitted['held'] = held(combined)
    if min(raw['direct'])==0 or fitted['leakingAngles'] or any(v[1] for v in fitted['held'].values()):
        raise ValueError(('Privacy test',raw,fitted))
    # Test the whole bottom against the counter with the stone body
    # shrunk by 3 mm at its joints. Only the rear stop may bed there.
    sill = np.array([.781,1.70,.8075])
    half = np.array([.152,.767,.0695])
    clear = [int(triangles(b-sill-[0,0,r],half).sum()) for r in (0,.06)]
    if clear[0] or not clear[1]:
        raise ValueError(('Dropped shade',clear))
    gallery = shop.contact.pieces(folder/'atlas',model,level)
    route = shop.contact.route(gallery,level is None)
    return dict(report,baseline=raw,privacy=fitted,route=route,aisleAndControl=aisle(combined),
                sillAndDropControl=clear,screenTriangles=len(b),hostTriangles=len(a))


def readback(folder,model):
    import export,packcheck
    export.writer = export.writer.resolve()
    export.out = folder
    result = []
    with chdir(folder):
        for level in (0,1):
            data = export.bake(KEY,np.ones(3),level,'tsonac')
            info = dict(zip(('stem','shapes','vertices','triangles','collision','minUV2','bytes'),data))
            parts,hulls,layers = packcheck.decode(folder/(data[0]+'.nif'))
            for m,i,n in model['pieces'][KEY][str(level)]:
                src = export.source(level)[i//32:i//32+n]
                np.testing.assert_allclose(parts[m]['xyz']/70,src[:,:3],rtol=0,atol=1.e-6)
                np.testing.assert_array_equal(parts[m]['rgba'][:,:3],export.vertex_rgb(KEY,m,src,'tsonac'))
            if not level:
                actual = world(hulls/70,model['layout'][1])
                expected = pieces(folder,model,None)[1]
                # The quarter-turn puts several X coordinates within round-off.
                # Match physical corners one-to-one before measuring displacement.
                from scipy.optimize import linear_sum_assignment
                from scipy.spatial.distance import cdist
                actual = np.unique(actual.reshape(-1,3),axis=0)
                expected = np.unique(expected.reshape(-1,3),axis=0)
                if actual.shape!=expected.shape:
                    raise ValueError('Collision corner count changed')
                i,j = linear_sum_assignment(cdist(actual,expected))
                np.testing.assert_allclose(actual[i],expected[j],rtol=0,atol=1.e-6)
                info['collisionMaxMm'] = round(1000*float(abs(actual[i]-expected[j]).max()),6)
                info['layers'] = np.unique(layers).tolist()
            result.append(info)
    return result


def build(work,base_maps,stone_maps,out):
    ship = work/'gallery'
    ship.mkdir()
    shop.probe.soil(ship)
    os.environ['SOIL_STRENGTH']='1.42'
    mats,meta = shop.overlay(base_maps,stone_maps,ship)
    folder,control = work/'fitted',work/'control'
    model,counts = stage(folder,meta)
    base,control_counts = stage(control,meta,baseline=True)
    report = dict(controlWithHost=control_counts,trianglesWithHost=counts,layout=model['layout'],sockets=model['pieces'][KEY]['sockets'],
                  cuts={},renders={})
    report['source'] = {path.relative_to(ROOT).as_posix():thorn_lens.digest(path)
                        for path in (Path(__file__).resolve(),Path(shop_shade.__file__).resolve(),
                                     Path(screens.__file__).resolve(),Path(return_course.__file__).resolve(),
                                     Path(shop.contact.__file__).resolve(),Path(shop.__file__).resolve(),
                                     Path(shop.probe.__file__).resolve(),Path(shop.probe.stone.__file__).resolve(),
                                     Path(shop.probe.surface.__file__).resolve(),ROOT/'kits/blackwood/fibre_stock.py')}
    if os.getenv('NIF_WRITER'):
        report['SSE'] = readback(folder,model)
    for name,level in [('near',0),('mid',1),('collision',None)]:
        result = evidence(folder,model,control,base,level)
        report['cuts'][name] = result
        print(name,result,flush=True)
    for name,root,level,grey in [('near',folder,0,False),('grey',folder,0,True),
                                 ('mid',folder,1,False),('control',control,0,False)]:
        path = out/(name+'.jpg')
        image,r = thorn_lens.render(root/'atlas',CAMERA,880,level,grey,mats,6,10,
                                    soiled=not grey,sun_direction=SUN)
        if r['missing'] or r['reverse']>.001*r['covered']:
            raise ValueError(r)
        image.save(path,quality=90,optimize=True,subsampling=0)
        report['renders'][name] = dict(r,image=thorn_lens.digest(path))
        print(name,r['reverse'],flush=True)
    (out/'report.json').write_text(json.dumps(report,indent=1)+'\n')


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('materials',type=Path)
    parser.add_argument('stone_maps',type=Path)
    parser.add_argument('--out',type=Path,default=HERE)
    args = parser.parse_args()
    args.out.mkdir(exist_ok=True,parents=True)
    with TemporaryDirectory() as tmp:
        build(Path(tmp),args.materials,args.stone_maps,args.out)
