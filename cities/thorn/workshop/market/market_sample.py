"""Bake the two sides of one repeatable market section and check both streams."""
from pathlib import Path
from functools import partial
from tempfile import TemporaryDirectory
import json
import os
import math
import numpy as np

import dres_bay, tsonac_bay, silt_way, streets
import market_walk, graincourt, fittings
import roomkit, roomcheck, thorn_lens, soil_render, export, headroom

HERE = Path(__file__).resolve().parents[2]
OUT = HERE/'research/Physical/restart'
MATS = Path('work/Thorn/materials').resolve()
VIEWS = {
    'street': ([7.4,-.12,1.65],[-1.5,0,2.71],16),
    'porch': ([-4.6,2.75,1.65],[0,-3.2,2.84],21),
    'shop': ([3.6,-2.69,1.65],[0,3,2.75],19),
}


def screen(f):
    # Bay at the back of the arcade, using the same 3.2 m module.
    f.box('oldstone',0,0,1.5,3.2,.32,3.11,0,True)
    for z in (.27,2.89):
        f.box('patina',0,-.15,z,3.197,.19,.23,.019)
    for x in (-1.34,1.34):
        f.box('patina',x,-.173,1.54,.265,.26,2.56,.015)
    for i in range(-4,5):
        f.box('oak',i*.225,-.193,1.51,.22,.1,1.95,.009)
    for z in (.67,2.31):
        f.box('drift',0,-.241,z,2.11,.112,.114,.006)


def section():
    stock = dict(GrainPaving=graincourt.paving, MarketStall=market_walk.stall,
                 BackScreen=screen, WallLamp=fittings.lamp,
                 DresFactor=dres_bay.factor, TsonacPorch=tsonac_bay.porch,
                 SiltWay0=silt_way.build, SiltWay1=partial(silt_way.build,variant=1),
                 MarketDoor=partial(streets.leaf,detailed=True))
    rows = []
    for i in (-1,0,1):
        x = i*6.4
        rows.extend([['DresFactor',x,3,0,0,'Dres shop',1,1,1],
                     ['MarketDoor',x,3.455,0,0,'Dres shop',1,1,1],
                     ['TsonacPorch',x,-3,0,math.pi,'Tsonac market',1,1,1],
                     ['SiltWay'+str(i%2),i*8,0,0,0,'Street surfaces',1,1,1]])
        for dx in (-1.6,1.6):
            for y in (-4.6,-7.8):
                rows.append(['GrainPaving',x+dx,y,0,0,'Tsonac market',1,1,1])
            rows.append(['BackScreen',x+dx,-9.24,0,math.pi,'Tsonac market',1,1,1])
        if i:
            rows.append(['MarketStall',x,-3.73,0,math.pi,'Tsonac market',1,1,1])
            rows.append(['WallLamp',x+2.44,-2.873,2.765,math.pi,'Tsonac market',1,1,1])
    return stock, rows


def compare_bytes(model):
    # Run in temporary site so exporter reads the same packed files.
    coats = soil_render.Coats(model)
    checked = {}
    for (k,tag),preset in coats.by_place.items():
        assert preset!='clean'
        for lod in (0,1):
            count = 0
            for mat,offset,n in model['pieces'][k][str(lod)]:
                rows = export.source(lod)[offset//32:offset//32+n]
                a = thorn_lens.corner_rgb(coats,k,export.local_bounds(k),preset,mat,rows)
                b = export.vertex_rgb(k,mat,rows,preset)
                np.testing.assert_array_equal(a,b)
                count += len(rows)
            checked[k+str(lod)] = count
    return checked


def check(atlas,model):
    result = {}
    for mode in ('render','collision'):
        tris = roomcheck.geometry(atlas,model,mode)
        # Three full, continuous paths along the stalls. Portals tested separately.
        for y in (-.95,0,1.1):
            hit = headroom.test(tris,np.array([-9.,y,0]),np.array([9.,y,0]),bottom=.08)
            if hit: raise ValueError((mode,y,hit))
        across = headroom.test(tris,np.array([0.,2.8,0]),np.array([0.,-8.3,0]),bottom=.08)
        if across: raise ValueError((mode,'central passage',across))
        from embreex.rtcore_scene import EmbreeScene
        from embreex.mesh_construction import TriangleMesh
        scene=EmbreeScene()
        mesh=TriangleMesh(scene,np.ascontiguousarray(tris,'f'))
        orig=np.array([[x,y,.5] for y in (-.95,0,1.1) for x in np.linspace(-9,9,361)],'f')
        # Include drain crossing, arcade seam and each door sill.
        cross=[[0.,y,.5] for y in np.arange(-8.3,2.9,.04)]
        sills=[[x,y,.5] for x in (-6.4,0,6.4) for y in np.arange(2.91,3.318,.01)]
        orig=np.vstack((orig,np.array(cross+sills,'f')))
        heights=.5-scene.run(orig,np.tile(np.array([0,0,-1],'f'),(len(orig),1)),output=1)['tfar']
        assert np.max(abs(heights))<.08, (mode,heights.min(),heights.max())
        result[mode]=dict(triangles=len(tris),lengths_m=[18,18,18,11.1],bedSamples=len(orig),
                          bedRange_m=[float(heights.min()),float(heights.max())])
    return result


def main():
    OUT.mkdir(exist_ok=True,parents=True)
    os.environ['SOIL_PLAN']=str(HERE/'soil.json')
    os.environ['KIT_PROFILE']='game'
    root=Path.cwd()
    with TemporaryDirectory() as tmp:
        folder=Path(tmp)/'section'
        stock,rows=section()
        model,counts=roomkit.bake(folder,stock,rows,json.loads((MATS/'index.json').read_text()),interior=False)
        atlas=folder/'atlas'
        result=dict(layout=rows,instanced=counts,clearance=check(atlas,model))
        os.chdir(folder)
        try:
            result['exporterMatchingCorners']=compare_bytes(model)
        finally:
            os.chdir(root)
        print(result['clearance'],flush=True)
        for name,view in VIEWS.items():
            for variant in (['soil','grey','clean'] if name=='street' else ['soil']):
                pic,r=thorn_lens.render(atlas,view,960,0,variant=='grey',MATS,5,12.,
                    soiled=variant=='soil',sun_direction=(.71,.32 if name!='shop' else -.38,.78))
                if r['missing']: raise ValueError(r['missing'])
                path=OUT/(name+'-'+variant+'.jpg')
                pic.save(path,quality=95,subsampling=0)
                r['image']=thorn_lens.digest(path)
                result[path.name]=r
                print(path.name,flush=True)
        (OUT/'sample.json').write_text(json.dumps(result,indent=2)+'\n')


if __name__=='__main__':
    main()
