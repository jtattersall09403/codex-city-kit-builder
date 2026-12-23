"""Rebuild the underground stock, test cuts and inspect identical lenses."""
import argparse
from contextlib import chdir
import json
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import numpy as np
from embreex.rtcore_scene import EmbreeScene
from embreex.mesh_construction import TriangleMesh

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path[:0] = [str(ROOT / p) for p in ('kits/core','kits/materials','kits/blackwood',
    'kits/thornmarsh','kits/arnesian','review','targets/skyrim-se',
    'targets/skyrim-argonia','tools','viewer','cities/thorn/workshop/export')]

import buried_ribs
import roomkit
import thorn_lens
from clearance import triangles
from fabric import Fabric
from roomcheck import geometry
from weathering import Loss, variant

NICHE = 'VelothiRecess'
RIB = 'AyleidRib'
# Keep these losses on the two excavated examples. New cuts choose their own.
LIB = {
    NICHE: variant(NICHE, buried_ribs.niche, [
        Loss('basalt',(-.949,-.512,1.32),(1,1,-1),(.112,.075,.103),.042,.039,9),
        Loss('basalt',(.901,-.442,1.86),(-1,1,0),(.124,.094,.102),.043,.043,8),
        Loss('patina',(.478,-.614,.713),(0,1,-1),(.10,.084,.064),.035,.033,1),
    ],budget=2100),
    RIB: variant(RIB, buried_ribs.rib, [
        Loss('ivory',(1.413,-.304,1.235),(-1,1,-1),(.079,.071,.134),.041,.042,3),
        Loss('ivory',(-1.52,-.303,.205),(1,1,-1),(.091,.087,.098),.058,.04,6),
        Loss('ivory',(-1.125,-.327,2.033),(-1,1,0),(.085,.065,.067),.037,.043,5),
    ],budget=2200)
}
LAYOUT = [[NICHE,-1.583,0,0,0,'Tsonac',1,1,1],[RIB,1.19,0,0,0,'Tsonac',1,1,1]]
VIEWS = {'main':([-1.196,-7.46,1.67],[-.05,0,1.84],43.),
         'shoulder':([.455,-2.08,1.16],[-.30,-.275,1.575],44.),
         'crown':([2.43,-3.4,1.03],[1.14,0,2.92],42.),
         'rear':([3.12,5.8,4.3],[0,.05,1.83],34.)}


def cast(mesh, origins, direction):
    scene = EmbreeScene()
    holder = TriangleMesh(scene,np.ascontiguousarray(mesh,'f'))
    points = np.asarray(origins,'f')
    rays = np.tile(np.asarray(direction,'f'),(len(points),1))
    hits = scene.run(points,rays,output=1)
    missed = hits['primID']<0
    if missed.any():
        raise ValueError(('Unseated',int(missed.sum()),points[missed][:4]))
    return hits['tfar']


def depth(mesh, key):
    """Probe the spring beds and 3 haunch lines on both sides, plus the shelf."""
    answer = {}
    if key == RIB:
        heights = np.arange(.012,2.141,.001)
        origins = [(s*x,-1,z) for s in (-1,1) for x in (1.214,1.325,1.436)
                   for z in heights]
        cast(mesh,origins,(0,1,0))
        answer['pierDepthRays'] = len(origins)
        # Sample along the actual thrust line at 0.0005 of the rise.
        origin = [buried_ribs._point(1.156,2.1,1.26,s,t,q,-1) for s in (-1,1)
                  for q in (.066,.169,.272) for t in np.linspace(0,1,2001)]
        cast(mesh,origin,(0,1,0))
        answer['haunchDepthRays'] = len(origin)
        # The left and right engaged rolls project beyond the dressed ground.
        cuts = [(1.156+q,-1,1.105) for q in (.083,.169,.255)]
        hits = cast(mesh,cuts,(0,1,0))
        answer['rollProjectionMM'] = [round(float(1000*(hits[1]-v)),2) for v in hits[[0,2]]]
        rise = [(x,y,4.1) for x in (-.008,0,.008) for y in (-.12,0,.12)]
        top = 4.1-cast(mesh,rise,(0,0,-1))
        answer['crownHeightMM'] = [round(float(u*1000),2) for u in (min(top),max(top))]
        if min(top)<3.68 or max(top)>3.705:
            raise ValueError(answer)
        # Depth steps between the two rolls measure the visible dressed joint.
        positions = [buried_ribs._point(1.156,2.1,1.26,s,(i+d)/7,.169,-1)
                     for s in (-1,1) for i in range(1,7) for d in (-.23,0,.23)]
        teeth = cast(mesh,positions,(0,1,0)).reshape(-1,3)
        answer['archJointRecessMM'] = [round(float((u-(a+b)/2)*1000),2) for a,u,b in teeth]
        if min(answer['rollProjectionMM'])<25 or min(answer['archJointRecessMM'])<2:
            raise ValueError(answer)
    else:
        origin = [(x,-1,z) for x in np.arange(-1.08,1.09,.036)
                  for z in np.arange(.006,3.052,.01)]
        cast(mesh,origin,(0,1,0))
        answer['backingRays'] = len(origin)
        # Checked support patch lies on the left stone, clear of its mitre.
        origin = [(x,y,1.04) for x in np.linspace(-.395,-.159,25)
                  for y in np.linspace(-.489,-.253,25)]
        z = 1.04-cast(mesh,origin,(0,0,-1))
        answer['sillPatchRays'] = len(origin)
        answer['sillHeightMM'] = [round(float(1000*u),2) for u in (min(z),max(z))]
        if min(z)<.705 or max(z)>.743:
            raise ValueError(answer)
    return answer


def passage(mesh):
    """Solid prism and lateral and upward obstruction controls."""
    ext = np.array([.9,.815,1.167])
    offsets = [(0,0,0),(.305,0,0),(0,0,.739)]
    hits = [int(triangles(mesh-np.add([0,0,1.168],d),ext).sum()) for d in offsets]
    if hits[0] or not all(hits[1:]):
        raise ValueError(('Passage',hits))
    return hits


def transfer(folder, info, key, cut, mats):
    import export, packcheck, mesh_audit, site_export
    from PIL import Image
    from uvpack import area2
    export.out=folder
    export.writer=export.writer.resolve()
    with chdir(folder):
        data = export.bake(key,np.ones(3),cut,'tsonac')
        output = dict(zip(('stem','shapes','vertices','triangles','collision','minUV2','bytes'),data))
        groups,boxes,layers = packcheck.decode(folder/(data[0]+'.nif'))
        output['nifSHA256'] = thorn_lens.digest(folder/(data[0]+'.nif'))
        output['layers'] = np.unique(layers).tolist()
        if output['layers'] != ([] if cut else [1]):
            raise ValueError(output)
        error = site_export.error([] if cut else info['hulls'],boxes,np.ones(3))
        if error>.002:
            raise ValueError(('collision corners',key,error))
        output['collisionMaxMM'] = round(float(error)*1000/70,7)
        output['checks'] = {}
        for mat,offset,count in info[str(cut)]:
            original = export.source(cut)[offset//32:offset//32+count]
            expected = export.vertex_rgb(key,mat,original,'tsonac')
            np.testing.assert_array_equal(groups[mat]['rgba'][:,:3],expected)
            checks=mesh_audit.compare(original,groups[mat],np.ones(3))
            xyz=groups[mat]['xyz'].reshape(-1,3,3).astype(float)/70
            area=np.linalg.norm(np.cross(xyz[:,1]-xyz[:,0],xyz[:,2]-xyz[:,0]),axis=1)
            uv=groups[mat]['uv'].reshape(-1,3,2).astype(float)
            with Image.open(mats/(mat+'.png')) as src:
                density=np.sqrt(abs(area2(uv*np.asarray(src.size)))/area)
            order=np.argsort(density)
            median=order[np.searchsorted(np.cumsum(area[order]),area.sum()*.5)]
            checks['medianTexelsPerMetre']=round(float(density[median]),2)
            output['checks'][mat]=checks
        if not cut and key==RIB:
            output['reopenedPassage'] = passage(np.asarray(boxes).reshape(-1,3,3)/70)
    return output


def build(folder, mats, dest):
    os.environ.update(KIT_PROFILE='game',SOIL_PLAN=str(ROOT/'cities/thorn/soil.json'),
                      SOIL_FORCE='tsonac',SOIL_STRENGTH='1')
    meta=roomkit.read(mats/'index.json')
    city,counts = roomkit.bake(folder,LIB,LAYOUT,meta)
    report={'triangles':counts,'layout':LAYOUT,'pieces':{},'renders':{},
            'generator':thorn_lens.digest(Path(buried_ribs.__file__))}
    atlas = folder/'atlas'
    for key,make in LIB.items():
        info=city['pieces'][key]
        master=Fabric(key,profile='source')
        make(master)
        parts=master.pack(meta,detail='master')
        item=report['pieces'][key]=dict(masterTriangles=sum(len(a)//3 for a in parts.values()),
            boxes=len(info['hulls']),sockets=info['sockets'])
        single=dict(city,layout=[[key,0,0,0,0,'Tsonac',1,1,1]])
        physical=geometry(atlas,single,'collision')
        item['collisionTriangles']=len(physical)
        if key==RIB:
            item['collisionPassage']=passage(physical)
        for cut,mode in enumerate(('near','mid')):
            rows=np.fromfile(atlas/f'city{cut}.bin','<f4').reshape(-1,8)
            pieces=info[str(cut)]
            xyz=np.concatenate([rows[i//32:i//32+n,:3] for m,i,n in pieces]).reshape(-1,3,3)
            result=item[mode]=dict(triangles=len(xyz),materials={m:n//3 for m,i,n in pieces},
                measurements=depth(xyz,key),bounds=np.asarray([xyz.min((0,1)),xyz.max((0,1))],float).round(6).tolist())
            if key==RIB:
                result['passage']=passage(xyz)
            if os.getenv('NIF_WRITER'):
                result['SSE']=transfer(folder,info,key,cut,mats.resolve())
            print(key,mode,result['triangles'],flush=True)
    for name,pose,cut,grey in [('near','main',0,False),('grey','main',0,True),('mid','main',1,False),
                               ('shoulder','shoulder',0,False),('crown','crown',0,False),('rear','rear',0,False)]:
        view=VIEWS[pose]
        out=dest/(name+'.jpg')
        pic,log=thorn_lens.render(atlas,view,880,cut,grey,mats,6,10,
                                  soiled=not grey,sun_direction=(-.6,-.94,.5))
        if log['missing'] or log['reverse']>.001*log['covered']:
            raise ValueError(log)
        pic.save(out,quality=92,optimize=True,subsampling=0)
        report['renders'][name]=dict(log,image=thorn_lens.digest(out))
        print(name,'reverse hits',log['reverse'],flush=True)
    (dest/'report.json').write_text(json.dumps(report,indent=1)+'\n')


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('materials',type=Path)
    parser.add_argument('--out',type=Path,required=True)
    args=parser.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory(dir=args.out) as tmp:
        build(Path(tmp).resolve(),args.materials,args.out)
