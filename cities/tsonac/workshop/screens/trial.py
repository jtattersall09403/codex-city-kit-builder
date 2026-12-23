"""Render the blind on a test opening and read back the isolated game part."""
import argparse
from contextlib import chdir
import json
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path[:0] = [str(ROOT/p) for p in (
    'kits/core','kits/materials','kits/blackwood','kits/thornmarsh',
    'kits/arnesian','review','targets/skyrim-se','targets/skyrim-argonia',
    'tools','viewer')]
from embreex.rtcore_scene import EmbreeScene
from embreex.mesh_construction import TriangleMesh
from clearance import triangles
from fabric import Fabric
import roomkit
from roomcheck import geometry
import screens
import thorn_lens

KEY = 'ArnesianBlind'
HOST = 'ScreenHost'
DROP = .985
VIEWS = {
    'main': ([1.20,-3.50,-1.80],[0,-.18,-.485],65.),
    'reverse': ([-1.02,2.49,.15],[0,-.155,-.531],46.),
    'end': ([1.82,-.937,-1.288],[.585,-.213,-.985],52.),
    'seat': ([1.16,-1.145,.202],[.764,-.146,-.061],59.)
}


def sample(f):
    screens.blind(f,drop=DROP)


def backing(f):
    # Straight test jambs. Only the first course and lintel carry the
    # knees. The other courses establish clearance along the full return.
    f.box('patina',0,.075,.164,2.32,.38,.182,.014,True)
    for sign in (-1,1):
        for index in range(4):
            f.box('freestone',sign*.952,.134,-.118-.38*index,
                  .444,.268,.385,.016,True)


def rays(mesh, nx, depth):
    scene = EmbreeScene()
    hold = TriangleMesh(scene,np.ascontiguousarray(mesh,'f'))
    x,z = np.meshgrid(np.linspace(-.692,.692,nx),np.arange(-depth-.055,.02,.001))
    start = np.column_stack([x.ravel(),np.full(x.size,-1.),z.ravel()]).astype('f')
    count = 0
    for sign in (1,-1):
        start[:,1] = -sign
        direction = np.zeros_like(start)
        direction[:,1] = sign
        hit = scene.run(start,direction)
        if np.any(hit<0):
            raise ValueError(('Gap',int((hit<0).sum()),start[hit<0][:5]))
        first = mesh[hit]
        normal = np.cross(first[:,1]-first[:,0],first[:,2]-first[:,0])
        if np.any(normal[:,1]*sign>=0):
            raise ValueError('Reverse face seen through weave')
        count += x.size
    return count


def export_test(folder,model):
    import export,packcheck
    export.writer = export.writer.resolve()
    export.out = folder
    checks = []
    with chdir(folder):
        for level in (0,1):
            data = export.bake(KEY,np.ones(3),level,'tsonac')
            log = dict(zip(('stem','shapes','vertices','triangles','collision','minUV2','bytes'),data))
            parts,hulls,layers = packcheck.decode(folder/(data[0]+'.nif'))
            if not level:
                collision = geometry(folder/'atlas',dict(model,layout=model['layout'][:1]),'collision')
                np.testing.assert_allclose(np.unique(hulls.reshape(-1,3)/70,axis=0),
                                           np.unique(collision.reshape(-1,3),axis=0),rtol=0,atol=.000001)
                log['layers'] = np.unique(layers).tolist()
                log['collisionClearAndControl'] = trace(hulls/70)
            diff = {}
            for material,offset,count in model['pieces'][KEY][str(level)]:
                rows = export.source(level)[offset//32:offset//32+count]
                actual = parts[material]
                np.testing.assert_allclose(actual['xyz']/70,rows[:,:3],rtol=0,atol=1.e-6)
                expected = export.vertex_rgb(KEY,material,rows,'tsonac')
                np.testing.assert_array_equal(actual['rgba'][:,:3],expected)
                delta = actual['uv'].astype(float)-np.column_stack((rows[:,6],1-rows[:,7]))
                diff[material] = round(float(abs(delta-np.rint(delta)).max()),7)
            log['uvMaxErrorTiles'] = diff
            log['verifiedCorners'] = sum(len(v) for v in parts.values())
            checks.append(log)
    return checks


def cast(mesh,origins,axis,sign):
    scene = EmbreeScene()
    hold = TriangleMesh(scene,np.ascontiguousarray(mesh,'f'))
    rays = np.zeros_like(origins)
    rays[:,axis] = sign
    hits = scene.run(np.ascontiguousarray(origins,'f'),np.ascontiguousarray(rays,'f'),output=1)
    if np.any(hits['geomID']<0):
        raise ValueError(('Lost contact sample',axis,sign))
    return origins[:,axis]+sign*hits['tfar']


def contacts(wood,wall):
    # Intersect two independent sweeps at 25 positions per joint. The
    # carrying surface faces up, the underside of the pole faces down.
    base = np.linspace(-.03,.03,5)
    normal = np.cross(wood[:,1]-wood[:,0],wood[:,2]-wood[:,0])
    underside = wood[(normal[:,2]<0)&(wood[:,:,2].min(1)>-.052)]
    bed = wood[(normal[:,2]>0)&(wood[:,:,2].max(1)<-.02)]
    result = []
    for x in (-.811,.811):
        p = np.array([[x+u,0.,-.18+v] for u in base for v in base])
        heel = cast(wood,p+[0,.3,0],1,-1)-cast(wall,p-[0,.3,0],1,1)
        q = np.array([[x+u,-.175+v,0.] for u in base for v in base*.16])
        rail = cast(bed,q+[0,0,.1],2,-1)-cast(underside,q-[0,0,.1],2,1)
        if np.min(heel)<.04 or np.min(rail)<=0:
            raise ValueError(('Unseated bearing',heel.min(),rail.min()))
        result.append(dict(heelRangeMm=np.round(np.array([heel.min(),heel.max()])*1000,2).tolist(),
                           railRangeMm=np.round(np.array([rail.min(),rail.max()])*1000,2).tolist()))
    return result


def trace(mesh):
    # Position of a 1.5 by .9 m clear strip in front of the blind. Move it
    # 100 mm inboard for the negative control at the lower roll.
    half = np.array([.75,.45,1.1])
    contacts = [int(triangles(mesh-[0,-.81+d,-.84],half).sum()) for d in (0,.1)]
    if contacts[0] or not contacts[1]:
        raise ValueError(contacts)
    return contacts


def density(rows,pixels):
    pts = rows.astype(float).reshape(-1,3,8)
    a,b = (pts[:,1:]-pts[:,:1]).transpose(1,0,2)
    obj = np.linalg.norm(np.cross(a[:,:3],b[:,:3]),axis=1)
    uv = abs(a[:,6]*b[:,7]-a[:,7]*b[:,6])
    if not (obj.min()>0 and uv.min()>0):
        raise ValueError('Collapsed chart')
    scale = pixels*np.sqrt(uv/obj)
    order = np.argsort(scale)
    area = np.cumsum(obj[order])
    return round(float(scale[order[np.searchsorted(area,.5*area[-1])]]),2)


def check(folder,mats,dest):
    from PIL import Image
    os.environ.update(KIT_PROFILE='game',SOIL_PLAN=str(ROOT/'cities/thorn/soil.json'),
                      SOIL_FORCE='tsonac',SOIL_STRENGTH='1')
    meta = roomkit.read(mats/'index.json')
    recipes = {KEY:sample,HOST:backing}
    layout = [[key,0,0,0,0,'Tsonac',1,1,1] for key in recipes]
    city,counts = roomkit.bake(folder,recipes,layout,meta,interior=False)
    info = city['pieces'][KEY]
    atlas = folder/'atlas'
    report = dict(profile='game',includingBacking=counts,sockets=info['sockets'],
                  collisionBoxes=len(info['hulls']),cuts={},renders={})
    if os.getenv('NIF_WRITER'):
        report['SSE'] = export_test(folder,city)
    f = Fabric(KEY,profile='source')
    sample(f)
    report['source'] = {path.relative_to(ROOT).as_posix():thorn_lens.digest(path)
                        for path in (Path(__file__).resolve(),Path(screens.__file__).resolve(),
                                     ROOT/'kits/blackwood/fibre_stock.py')}
    report['masterTriangles'] = sum(len(v)//3 for v in f.pack(meta,detail='master').values())
    for level,name in enumerate(('near','mid')):
        data = np.fromfile(atlas/f'city{level}.bin','<f4').reshape(-1,8)
        groups = {m:data[j//32:j//32+n] for m,j,n in info[str(level)]}
        meshes = {m:r[:,:3].reshape(-1,3,3) for m,r in groups.items()}
        mesh = np.concatenate(list(meshes.values()))
        pitches = {}
        for mat,rows in groups.items():
            with Image.open(mats/(mat+'.png')) as source:
                pitches[mat] = density(rows,source.width)
        coverage = rays(np.concatenate([meshes['cedar'],meshes['rush']]),43,DROP)
        wall = data[len(mesh)*3:,:3].reshape(-1,3,3)
        wood = np.concatenate([meshes['cedar'],meshes['endgrain']])
        joints = contacts(wood,wall)
        try:
            contacts(wood,wall+[0,.065,0])
        except ValueError as exc:
            if exc.args[0][0]!='Unseated bearing':
                raise
        else:
            raise ValueError('Detached knee passed the control')
        report['cuts'][name] = dict(triangles=len(mesh),perMaterial={m:len(v) for m,v in meshes.items()},
            clearAndControl=trace(mesh),bearingGrids=joints,failedGapControlMm=65,throughRays=coverage,
            medianTexelsPerMetre=pitches,bounds=np.array([mesh.min((0,1)),mesh.max((0,1))],float).round(5).tolist())
    hulls = geometry(atlas,dict(city,layout=layout[:1]),'collision')
    report['cuts']['collision'] = dict(triangles=len(hulls),clearAndControl=trace(hulls))
    for name,key,level,grey in [('near','main',0,False),('grey','main',0,True),
                             ('mid','main',1,False),('reverse','reverse',0,False),
                             ('end','end',0,False),('seat','seat',0,False)]:
        out = dest/(name+'.jpg')
        pic,log = thorn_lens.render(atlas,VIEWS[key],880,level,grey,mats,6,10,
                                    soiled=not grey,sun_direction=(-.65,-.89,.36))
        if log['missing'] or log['reverse']>.001*log['covered']:
            raise ValueError(log)
        pic.save(out,quality=92,optimize=True,subsampling=0)
        report['renders'][name] = dict(log,image=thorn_lens.digest(out))
        print(name,counts,log['reverse'],flush=True)
    (dest/'report.json').write_text(json.dumps(report,indent=1)+'\n')


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('materials',type=Path)
    parser.add_argument('--out',type=Path,default=HERE)
    args = parser.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory() as tmp:
        check(Path(tmp),args.materials,args.out)
