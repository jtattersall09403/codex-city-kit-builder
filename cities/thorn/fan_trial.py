"""Follow incidence warnings into installed wall, hold and sheaf surfaces.

From the prepared game site run python src/fan_trial.py Review/Fans.
Each isolated exterior host keeps its complete local assembly. Interior
checks retain the door and the room's programmed camera positions.
"""
import argparse
from collections import Counter
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from embreex.mesh_construction import TriangleMesh
from embreex.rtcore_scene import EmbreeScene
import numpy as np
from PIL import Image,ImageDraw

import edge_audit
import envelope
from fabric import frame
import joint_study
import thorn_lens as lens


def samples(xyz,rows):
    """Inspect each use next to the common edge, avoiding exact edge ties."""
    probes,owners = [],[]
    for j,row in enumerate(rows):
        line = np.array(row['endpoints'])
        points = np.linspace(*line,11)[1:-1]
        for tri in xyz[row['faces']]:
            distances = np.linalg.norm(tri[:,None,:]-line,axis=2)
            if (distances.min(0)>1.e-6).any():
                raise ValueError('Fan no longer matches the piece')
            apex = tri[distances.min(1).argmax()]
            # Sample toward the opposite vertex, at most 2 mm away.
            d = apex-points
            probes.extend(points+d*np.minimum(.1,.002/np.linalg.norm(d,axis=1,keepdims=True)))
            owners.extend([j]*len(points))
    return np.array(probes),np.array(owners)


def precision(mesh,eye,ray):
    # Same strict barycentric acceptance as edge_probe, using the
    # transformed mesh submitted to Embree and the exact same float ray.
    a,b,c = mesh.transpose(1,0,2).astype(float)
    e,f = b-a,c-a
    normal = np.cross(e,f)
    facing = normal@ray
    with np.errstate(divide='ignore',invalid='ignore'):
        depth = ((a-eye)*normal).sum(1)/facing
        q = eye+depth[:,None]*ray-a
        det = (normal**2).sum(1)
        u = (np.cross(q,f)*normal).sum(1)/det
        w = (np.cross(e,q)*normal).sum(1)/det
    margin = np.minimum(np.minimum(u,w),1-u-w)
    result = {}
    for label,side in [('front',facing<0),('back',facing>0)]:
        ids = np.flatnonzero(side & (depth>0) & (margin>=0))
        if len(ids):
            i = ids[depth[ids].argmin()]
            result[label] = dict(face=int(i),metres=float(depth[i]),weight=float(margin[i]))
    return result


def trace(mesh,eyes,targets,owners,recheck=None):
    """Measure visibility and compare against front-facing geometry only."""
    scene = EmbreeScene()
    obj = TriangleMesh(scene,np.ascontiguousarray(mesh,'f'))
    m = mesh.astype(float)
    normal = np.cross(m[:,1]-m[:,0],m[:,2]-m[:,0])
    exposure = np.zeros(owners.max()+1,int)
    counts = Counter(rays=0,visible=0,lost=0,deeper1mm=0)
    for pos in eyes:
        eye = np.asarray(pos,'f')
        vec = targets-eye
        dist = np.linalg.norm(vec,axis=1)
        if dist.min()<=.001:
            raise ValueError('Invalid eye')
        ray = np.ascontiguousarray(vec/dist[:,None],'f')
        origin = np.tile(eye,(len(ray),1))
        hit = scene.run(origin,ray,output=1)
        seen = (hit['geomID']>=0)&(np.abs(dist-hit['tfar'])<=.001)
        np.add.at(exposure,owners[seen],1)
        counts.update(rays=len(ray),visible=int(seen.sum()))
        back = seen & ((hit['Ng']*ray).sum(1)>0)
        if not back.any():
            continue
        keep = np.sum(normal*(eye-m[:,0]),1)>0
        if not keep.any():
            counts.update(lost=int(back.sum()))
            continue
        front = EmbreeScene()
        faces = TriangleMesh(front,np.ascontiguousarray(mesh[keep],'f'))
        trial = front.run(origin[back],ray[back],output=1)
        valid = trial['geomID']>=0
        if recheck is not None:
            changed = ~valid | (trial['tfar']>hit['tfar'][back]+.001)
            for i in np.flatnonzero(back)[changed]:
                recheck.append(dict(eye=pos,ray=ray[i].tolist(),site=targets[i].tolist(),
                                    double=precision(mesh,eye,ray[i])))
        counts.update(lost=int((~valid).sum()),
                      deeper1mm=int((valid & (trial['tfar']>hit['tfar'][back]+.001)).sum()))
    return counts,exposure


def find(folder,key,cut,model):
    batches = model['pieces'][key][str(cut)]
    if not batches:
        return [],None
    src = np.memmap(folder/f'city{cut}.bin',mode='r',dtype='<f4').reshape(-1,8)
    xyz = np.concatenate([src[o//32:o//32+n,:3] for _,o,n in batches])
    rows = []
    for mat,kind,row in edge_audit.classify(xyz,[n for _,o,n in batches]):
        if kind in ('partialPair','unbalancedFan'):
            rows.append(dict(row,kind=kind,materials=[batches[k][0] for k in row['materials']]))
    return rows,xyz.reshape(-1,3,3)


def inspect(folder,key,cut,rows,xyz,eyes):
    model = json.loads((folder/'city.json').read_bytes())
    _,x,y,z,a,host,sx,sy,sz = next(r for r in model['layout'] if r[0]==key)
    if (sx,sy,sz)!=(1,1,1):
        raise ValueError('Expected unit scale')
    points,owners = samples(xyz,rows)
    matrix = frame(a).T
    world = points@matrix+[x,y,z]
    mesh = envelope.geometry(folder,('render','far')[cut])
    recheck = []
    counts,seen = trace(mesh,eyes,world,owners,recheck)
    longest = max(range(len(rows)),key=lambda j:rows[j]['lengthMM'])
    case = rows[longest]
    target = np.mean(case['endpoints'],0)@matrix+[x,y,z]
    return dict(host=host,edges=len(rows),exposed=int(np.count_nonzero(seen)),eyes=eyes,
                kinds=Counter(r['kind'] for r in rows),longest=case,aim=target.tolist(),
                recheck=recheck,longestClear=int(seen[longest]),counts=counts,
                model=lens.digest(folder/'city.json'),mesh=lens.digest(folder/f'city{cut}.bin'))


def audit():
    result = {}
    src = Path('atlas')
    jobs = json.loads(Path('survey/plan.json').read_bytes())['buildings']
    buildings = {b['id']:b for b in jobs}
    model = json.loads((src/'city.json').read_bytes())
    for key in sorted(model['pieces']):
        for cut in (0,1):
            rows,xyz = find(src,key,cut,model)
            if not rows:
                continue
            host = next(r[5] for r in model['layout'] if r[0]==key)
            b = buildings[host]
            w,d,h = 1.6*b['w'],1.6*b['d'],3.4*b['levels']
            eyes = [[i*(w+2),j*(d+2),z] for z in (1.55,h+5) for i in (-1,0,1)
                    for j in (-1,0,1) if i or j]
            with TemporaryDirectory() as tmp:
                folder = Path(tmp)
                joint_study.isolate(src,folder,host,buildings)
                result[key+'/'+str(cut)] = inspect(folder,key,cut,rows,xyz,eyes)
    for room in sorted((src/'rooms').glob('*/room.json')):
        record = json.loads(room.read_bytes())
        folder = room.parent/'atlas'
        model = json.loads((folder/'city.json').read_bytes())
        key = record['shell']
        eyes = [np.add(record['arrival'][:3],[0,0,1.5]).tolist(),
                *[v[0] for v in record['views'].values()]]
        for cut in (0,1):
            rows,xyz = find(folder,key,cut,model)
            if rows:
                result[key+'/'+str(cut)] = inspect(folder,key,cut,rows,xyz,eyes)
    return result



CAMERAS = {
    'TmSheaf2Stop':[-5.17,5.38,2.37],
    'TmSheaf2Run':[.38,5.84,4.39],
    'TmSheaf3Stop':[-4.21,7.04,2.21],
    'TmSheaf3Run':[.14,7.98,4.55],
    'WestForge':[-6.8,-6.8,1.55],
    'HomeThorn_MothArms':[-3.5,-1.325,1.632],
    'QueenHold':[-3.844,.389,1.234],
    'PacketHold':[.025,-.395,1.147],
}


def render(out,data):
    width = 336
    step = width*3//4+21
    sheet = Image.new('RGB',(3*width,len(CAMERAS)*step),'#1a2125')
    pen = ImageDraw.Draw(sheet)
    frames = {}
    buildings = {b['id']:b for b in json.loads(Path('survey/plan.json').read_bytes())['buildings']}
    for i,(key,eye) in enumerate(CAMERAS.items()):
        entry = data[('TmSheaf3Stop' if key=='WestForge' else key)+'/0']
        view = [eye,entry['aim'],35]
        if key=='WestForge':
            view = [eye,[-3.3262,-5.4662,3.5067],178]
        with TemporaryDirectory() as tmp:
            folder = Path('atlas/rooms')/key/'atlas'
            if key.startswith('Tm') or key=='WestForge':
                folder = Path(tmp)
                joint_study.isolate(Path('atlas'),folder,entry['host'],buildings)
            if entry['model']!=lens.digest(folder/'city.json'):
                raise ValueError('Different source')
            for j,(cut,grey,label) in enumerate(((0,False,'near'),(0,True,'clay'),(1,False,'far'))):
                im,r = lens.render(folder,view,width,cut,grey,Path('materials'),4,8.,
                                   sun_direction=(.85,.41 if eye[1]>0 else -.41,.36))
                name = key+' / '+label
                if r['missing']:
                    raise ValueError(r['missing'])
                if not grey:
                    r['cull'] = joint_study.front_only(folder,view,cut,width)
                    print(name,r['cull'],flush=True)
                frames[name] = r
                sheet.paste(im,(j*width,i*step+21))
                pen.text((j*width+5,i*step+3),name)
    sheet.save(out/'fans.jpg',quality=92,subsampling=0)
    return frames


def replay(source):
    # The two thin, oblique cuts at the lip of WestForge were first
    # identified by the automated targets at 4db727d. Hold these rays
    # fixed even if the number or order of edge warnings changes.
    eye = np.asarray([-6.8,-6.8,1.55],'f')
    rays = np.asarray([[.8265780806541443,.31668752431869507,.46527162194252014],
                       [.8259608149528503,.3178468346595764,.4655771553516388]],'f')
    buildings = {b['id']:b for b in json.loads(Path('survey/plan.json').read_bytes())['buildings']}
    with TemporaryDirectory() as tmp:
        folder = Path(tmp)
        joint_study.isolate(source,folder,'WestForge',buildings)
        mesh = envelope.geometry(folder,'render')
        return dict(layout=lens.digest(source/'city.json'),mesh=lens.digest(source/'city0.bin'),
                    eye=eye.tolist(),rays=rays.tolist(),hits=[precision(mesh,eye,r) for r in rays])


def run(out,previous=None):
    out.mkdir(exist_ok=False,parents=True)
    data = audit()
    report = dict(script=lens.digest(Path(__file__)),cases=data,current=replay(Path('atlas')))
    if previous:
        report['before'] = replay(previous)
    report['frames'] = render(out,data)
    report['sheet'] = lens.digest(out/'fans.jpg')
    (out/'fans.json').write_text(json.dumps(report,sort_keys=True,allow_nan=False)+'\n')


if __name__=='__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('out',type=Path)
    cli.add_argument('--previous',type=Path,help='Earlier exterior atlas directory for the WestForge control')
    args = cli.parse_args()
    run(args.out,args.previous)
