"""Survey packed shell continuity, independently of visible pixels or materials.

Run in work/Thorn after building. Select one installed host per distinct
construction, width, depth, storey count, warehouse use and fort variant.
Include both cuts and the render-independent collision boxes.
"""
import json
from pathlib import Path
import tempfile

import numpy as np
from embreex.mesh_construction import TriangleMesh
from embreex.rtcore_scene import EmbreeScene

from fabric import frame
from joint_study import isolate
import roomcheck
import roomkit
from thorn_lens import digest


def geometry(folder, stream):
    model = json.loads((folder/'city.json').read_bytes())
    if stream != 'far':
        return roomcheck.geometry(folder,model,stream)
    # Adapt far batch offsets to roomcheck's single-cut reader.
    for piece in model['pieces'].values():
        piece['0'] = piece['1']
    with tempfile.TemporaryDirectory() as tmp:
        (Path(tmp)/'city0.bin').symlink_to((folder/'city1.bin').resolve())
        return roomcheck.geometry(Path(tmp),model,'render')


def plane(scene, name, xyz, direction, limit):
    rays = np.tile(np.array(direction,'f'),(len(xyz),1))
    hits = scene.run(np.ascontiguousarray(xyz,'f'),rays,output=1)
    holes = np.flatnonzero((hits['geomID']<0)|(hits['tfar']>limit))
    result = dict(rays=len(xyz),missed=len(holes))
    if len(holes):
        result.update(first=xyz[holes[0]].round(5).tolist(),
                      last=xyz[holes[-1]].round(5).tolist())
    return name,result


def axis(length, spacing=.025):
    # Include a dense +/- 10 mm witness across every bay join and the ridge.
    joints = np.arange(-length+3.2,length-.01,3.2)
    return np.unique(np.r_[np.arange(-length+.0273,length-.021,spacing),
                      (np.r_[joints,0][:,None]+np.arange(-.0097,.011,.001)).ravel()])


def survey(folder, b, stream):
    tri = geometry(folder,stream)
    scene = EmbreeScene()
    obj = TriangleMesh(scene,tri)
    w,d,h = b['w']*1.6,b['d']*1.6,b['levels']*3.4
    x,y = np.meshgrid(axis(w),axis(d))
    xyz = np.column_stack((x.ravel(),y.ravel(),np.full(x.size,h+11.)))
    result = dict([plane(scene,'roof',xyz,[0,0,-1],11.38)])
    for side,name in enumerate(('front','right','rear','left')):
        width,depth = (d,w) if side%2 else (w,d)
        levels = np.r_[np.arange(.0243,h-.012,.025),
                       np.arange(h-.0317,h+.003,.001)]
        if h>4:
            levels = np.r_[levels,np.arange(3.3833,3.418,.001)]
        u,z = np.meshgrid(axis(width),levels)
        p = np.column_stack((u.ravel(),np.full(u.size,.91-depth),z.ravel()))
        if side==0:
            # The moving leaf is allowed fitting clearance in its own bore.
            p = p[(abs(p[:,0])>.751)|(p[:,2]>2.291)]
        rot = frame(side*np.pi/2)
        result.update([plane(scene,name,p@rot.T,rot@[0,-1,0],1.52)])
    return result


def indoors(atlas):
    # Replay the workshop's enclosure check over the distant cut too.
    # Match the original room record to the exact bytes under review.
    rooms = atlas/'rooms'
    report = {}
    for job in json.loads((rooms/'index.json').read_bytes()).values():
        shell = job['shell']
        src = rooms/shell/'atlas'
        revision = roomcheck.digest([src/name for name in ('city.json','city0.bin','city1.bin')])
        if revision!=job['revision']:
            raise ValueError(('stale room',shell))
        model = json.loads((src/'city.json').read_bytes())
        with tempfile.TemporaryDirectory() as t:
            base = Path(t)
            (base/'atlas').mkdir()
            (base/'atlas/city0.bin').symlink_to((src/'city1.bin').resolve())
            for part in model['pieces'].values():
                part['0'] = part['1']
            far = roomkit.enclosure(base,job,model)
        near = job['enclosure']
        if near['escaped'] or near['nearestMetres'].keys()!=far['nearestMetres'].keys():
            raise ValueError(('room views',shell))
        report[shell] = dict(revision=revision,near=near,far=far)
    return report


def run(root):
    atlas = root/'atlas'
    buildings = {b['id']:b for b in json.loads((root/'survey/plan.json').read_bytes())['buildings']}
    report = dict(script=digest(Path(__file__)),atlas=digest(atlas/'city.json'),
                  geometry=[digest(atlas/f'city{i}.bin') for i in (0,1)],cases={})
    seen = set()
    for host,b in buildings.items():
        kind = (b['style'],b['w'],b['d'],b['levels'],host if 'place' in b else
                ('warehouse' if host in ('GuildGranary','Ulvarys') else 'house'))
        if kind in seen:
            continue
        seen.add(kind)
        with tempfile.TemporaryDirectory() as tmp:
            isolate(atlas,Path(tmp),host,buildings)
            case = report['cases'][host] = dict(kind=kind)
            for stream in ('render','far','collision'):
                probes = case[stream] = survey(Path(tmp),b,stream)
                print(host,stream,{n:r['missed'] for n,r in probes.items() if r['missed']},flush=True)
    report['rooms'] = indoors(atlas)
    (root/'Review/envelope.json').write_text(json.dumps(report,indent=1)+'\n')


    failed = [(host,stream,name,row['missed']) for host,case in report['cases'].items()
              for stream in ('render','far','collision') for name,row in case[stream].items()
              if row['missed']]
    if failed or not seen or not report['rooms']:
        raise ValueError(('envelope',failed))


if __name__=='__main__':
    run(Path.cwd())
