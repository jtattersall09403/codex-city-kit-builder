"""Render isolated hosts from both cuts of the actual packed survey.

From work/Thorn run python src/joint_study.py Review/Joints. Retain
uncompressed captures locally. Sheets and the receipt travel together.
"""
import argparse
from collections import Counter
import json
from pathlib import Path
import tempfile

from embreex.mesh_construction import TriangleMesh
from embreex.rtcore_scene import EmbreeScene
import numpy as np
from PIL import Image, ImageDraw

from fabric import frame
import thorn_lens as lens


# Exterior poses relative to the host, with its entry facing -Y.
VIEWS = {
    'returns': [
        ('SaintRoris', [12,-14,16], [0,-2,6], 30),
        ('SaintRoris', [2.8,-7.5,4.2], [1.56,-4.4,2.79], 50),
        ('SaintRoris', [-3.2,-6,1.58], [-1.52,-4.39,2.74], 33),
        ('ThornPalace', [0,-24,1.65], [0,-5.3,6.58], 24),
        ('ThornPalace', [11,-14,12.5], [2,-4.6,8.4], 35),
        ('Riana', [7,-8,1.61], [3,-5,5.32], 23),
        ('TwoLanterns', [13.2,-23,5.5], [0,0,3.14], 38),
        ('TwoLanterns', [6.7,-6.1,1.53], [4.1,-3.1,3.39], 31),
    ],
    'garrison': [
        ('MothBarracks', [8,-18,8], [0,0,4.8], 32),
        ('MothCaptain', [-6,-11,1.65], [-1,-3.3,3.8], 28),
        ('MothArms', [8,-9,4], [2.4,-3.16,3.8], 30),
        ('MothBond', [8,-16,12], [0,0,4.5], 33),
        ('MothBond', [-7,-6,1.63], [-4.4,-3.1,3.4], 24),
    ],
    'inside': [
        ('HomeThorn_MothBond', [3.4,-1.42,4.91], [4.64,-.4,4.82], 22),
        ('HomeThorn_MothBond', [2.3,-2,4.88], [2.45,-.4,5.67], 21),
        ('HomeThorn_MothBond', [-2.4,-2.41,1.62], [-3.72,-.36,1.37], 24),
        ('HomeThorn_SaintRoris', [1.65,-1.75,1.53], [0,-3.04,2.47], 24),
        ('HomeThorn_TwoLanterns', [1.6,-.5,1.64], [4.51,-2.97,2.24], 27),
    ],
    'arches': [
        ('First burning', [1.74,-4.58,1.57], [0,0,1.6], 34),
        ('Nine precinct', [-1.67,-2.44,2.97], [0,0,2.69], 41),
        ('First burning', [.64,-1.35,.37], [0,-.16,.86], 32),
        ('Nine precinct', [1.74,4.1,2.52], [0,0,1.69], 30),
    ],
}


def front_only(folder, view, level, width):
    """Compare depth of first hits with all camera-facing triangles.

    Keep coincident two-sided splints. Discard only triangles whose outward
    face turns away from the eye. A missing hit matters even on a thin edge.
    """
    eye, aim, focal = view
    eye, aim = np.asarray(eye,'f'), np.asarray(aim,'f')
    scene, objects, tags, _ = lens.scene_at(folder,level,eye,aim,focal,8.)
    rays = lens.camera(eye,aim,focal,width,width*3//4)
    hits = scene.run(np.tile(eye,(len(rays),1)),rays,output=1)
    rev = (hits['geomID']>=0) & (np.sum(hits['Ng']*rays,axis=1)>0)
    owners = Counter(tags[i][0] for i in hits['geomID'][rev])
    report = dict(samples=len(rays), reverse=int(rev.sum()), materials=dict(owners),
                  lost=0, deeper1mm=0, maxDeltaMm=0.)
    if not rev.any():
        return report
    data = json.loads((folder/'city.json').read_bytes())
    buf = np.memmap(folder/f'city{level}.bin',dtype='<f4',mode='r').reshape(-1,8)
    front = EmbreeScene()
    meshes = []
    for k,x,y,z,a,_,sx,sy,sz in data['layout']:
        rot = frame(a).astype('f') * np.array([sx,sy,sz],'f')
        for mat,start,n in data['pieces'][k][str(level)]:
            q = buf[start//32:start//32+n,:3].reshape(-1,3,3)@rot.T + np.array([x,y,z],'f')
            v = q.astype(float)
            normal = np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0])
            visible = np.sum(normal*(eye-v[:,0]),1)>0
            if visible.any():
                meshes.append(TriangleMesh(front,np.ascontiguousarray(q[visible])))
    probe = front.run(np.tile(eye,(int(rev.sum()),1)),rays[rev],output=1)
    ok = probe['geomID']>=0
    mm = (probe['tfar'][ok]-hits['tfar'][rev][ok])*1000
    report.update(lost=int((~ok).sum()), deeper1mm=int((mm>1).sum()),
                  maxDeltaMm=round(float(mm.max(initial=0)),4))
    return report


def isolate(src, target, host, buildings):
    for cut in (0,1):
        (target/f'city{cut}.bin').symlink_to((src/f'city{cut}.bin').resolve())
    data = json.loads((src/'city.json').read_bytes())
    rows = [r for r in data['layout'] if r[5]==host]
    if host in buildings:
        b = buildings[host]
        origin, yaw = [b['x'],b['y'],b['z']], b['a']
    else:
        (origin,yaw), = [(row[1:4],row[4]) for row in rows if row[0]=='OldNiche']
    data['layout'] = [[key,*((np.array([x,y,z])-origin)@frame(yaw)),a-yaw,*args]
                      for key,x,y,z,a,*args in rows]
    data['pieces'] = {row[0]:data['pieces'][row[0]] for row in rows}
    (target/'city.json').write_text(json.dumps(data))


def run(out, width, groups):
    out.mkdir(parents=True,exist_ok=False)
    src = Path('atlas')
    buildings = {b['id']:b for b in json.loads(Path('survey/plan.json').read_bytes())['buildings']}
    report = dict(script=lens.digest(Path(__file__)), model=lens.digest(src/'city.json'),
                  sheets={}, frames={})
    h = width*3//4+21
    for group in groups:
        rows = VIEWS[group]
        sheet = Image.new('RGB',(width*3,h*len(rows)),(26,33,36))
        draw = ImageDraw.Draw(sheet)
        for i,(host,eye,aim,focal) in enumerate(rows):
            print(group,i,host,flush=True)
            view = [eye,aim,focal]
            with tempfile.TemporaryDirectory() as tmp:
                folder = Path(tmp)
                if host.startswith('HomeThorn_'):
                    folder = src/'rooms'/host/'atlas'
                else:
                    isolate(src,folder,host,buildings)
                for j,(level,grey,label) in enumerate(((0,False,'near'),(0,True,'clay'),(1,False,'far'))):
                    name = f'{group}-{i}-{host}-{label}'
                    image,r = lens.render(folder,view,width,level,grey,Path('materials'),4,8.)
                    if r['missing']:
                        raise ValueError((host,r['missing']))
                    if not grey:
                        r['oneSided'] = front_only(folder,view,level,width)
                        assert r['oneSided']['reverse']==r['reverse']
                    image.save(out/(name+'.png'))
                    draw.text((width*j+6,h*i+3),name,fill='white')
                    sheet.paste(image,(width*j,h*i+21))
                    report['frames'][name] = r
        target = out/(group+'.jpg')
        sheet.save(target,quality=91,subsampling=0)
        report['sheets'][group] = lens.digest(target)
        (out/'joints.json').write_text(json.dumps(report,sort_keys=True)+'\n')


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('out',type=Path)
    parser.add_argument('--width',type=int,default=448)
    parser.add_argument('--groups',nargs='+',choices=list(VIEWS),default=list(VIEWS))
    args = parser.parse_args()
    run(args.out,args.width,args.groups)
