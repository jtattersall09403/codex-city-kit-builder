"""Read actual packed Canal25 top UVs and rendered map digests without rebuilding."""
from hashlib import sha256
import json
from pathlib import Path
import sys

import numpy as np
from PIL import Image


def digest(p):
    return sha256(p.read_bytes()).hexdigest()


def summarize(tri, scale):
    delta = tri[:, 1:] - tri[:, :1]
    xyz, uv = delta[:, :, :3], delta[:, :, 6:]
    uv_area = np.linalg.det(uv)
    valid = abs(uv_area)>1.e-12
    axes = np.linalg.svd(np.linalg.solve(uv[valid], xyz[valid]), compute_uv=False)
    ratio = axes[:, 0]/axes[:, 1]
    area = np.linalg.norm(np.cross(xyz[:,0],xyz[:,1]), axis=1)/2
    deviation = tri[:,:,6:] - tri[:,:,:2]/scale
    dev = np.linalg.norm((deviation - np.round(deviation))*scale, axis=-1)
    return dict(count=len(tri), area_m2=float(area.sum()), degenerate=int((~valid).sum()),
                ratioMedian95Max=np.percentile(ratio,[50,95,100]).tolist(),
                areaOver105_pct=100*float(area[valid][ratio>1.05].sum()/area.sum()),
                metresPerRepeatMinMax=[float(axes.min()),float(axes.max())],
                xyProjectionResidualMm95Max=np.percentile(dev*1000,[95,100]).tolist())


def centres(top):
    # Interior samples 31 mm off central diagonals. Match the actual nine
    # paving rows and the half lengths on alternating courses.
    uv = {}
    w,d = 4.425, 2.825
    for j in range(9):
        cuts=[-w]+[(i+(j%2)*.5)*w/5 for i in range(-4-j%2,5)]+[w]
        for i,(a,b) in enumerate(zip(cuts,cuts[1:])):
            p=np.array([(a+b)/2+.031, ((2*j+1)/9-1)*d])
            for m,tri in top.items():
                mat=tri[:,1:,:2]-tri[:,:1,:2]
                beta=np.linalg.solve(mat.transpose(0,2,1), (p-tri[:,0,:2])[:,:,None]).squeeze(-1)
                ids=np.flatnonzero((beta.min(axis=1)>=-1e-6)&(beta.sum(axis=1)<=1.000001))
                if not len(ids):continue
                t=ids[0]
                uv[(j,i)]=(m, tri[t,0,6:]+beta[t]@(tri[t,1:,6:]-tri[t,0,6:]))
    if len(uv)!=94:raise ValueError(('incomplete sample',len(uv)))
    return uv


def inspect(root, level):
    atlas = root / 'rooms' / 'HomeThorn_Canal25' / 'atlas'
    model = json.loads((atlas/'city.json').read_bytes())
    path = atlas / f'city{level}.bin'
    data = np.memmap(path, mode='r', dtype='<f4').reshape(-1,8)
    out = dict(mesh=digest(path), atlas=digest(atlas/'city.json'))
    top = {}
    for m, offset, n in model['pieces']['HomeThorn_Canal25'][level]:
        if m not in ('patina','freestone','worn'):
            continue
        tri = data[offset//32:offset//32+n].reshape(-1,3,8).astype(float)
        a, b = np.moveaxis(tri[:,1:,:3]-tri[:,:1,:3],1,0)
        normal = np.cross(a,b)
        x,y,z = tri[:,:,:3].mean(axis=1).T
        keep = (abs(x)<4.425)&(abs(y)<2.825)&(abs(z-.011)<.005)&(normal[:,2]>.97*np.linalg.norm(normal,axis=1))
        if not keep.any(): continue
        top[m] = tri[keep]
        out[m] = summarize(tri[keep], model['surfaces'][m][0])
    return out, centres(top)


def map_pattern(path):
    rgb = np.asarray(Image.open(path).convert('RGB'),dtype=float)
    y = rgb @ np.array([.2126,.7152,.0722])
    lag = round(len(y)/32)
    slopes = [float(np.sqrt(np.mean((np.roll(y,lag,axis=ax)-y)**2))) for ax in (1,0)]
    return dict(sha256=digest(path), size=len(y), pixelLag=lag, rmsHorizontalVertical=slopes,
                horizontalOverVertical=slopes[0]/slopes[1])


if __name__ == '__main__':
    mats, *roots = map(Path,sys.argv[1:])
    maps={m:map_pattern(mats/(m+'.png')) for m in ('patina','freestone','worn','plaster','ochre')}
    print(json.dumps(maps,indent=1))
    for root in roots:
        samples={}
        for level in '01':
            measure, samples[level] = inspect(root,level)
            for suffix in ('','-grey'):
                base = root / f'lens/Control-{level}{suffix}'
                receipt = json.loads(base.with_suffix('.json').read_bytes())
                if digest(base.with_suffix('.jpg')) != receipt['image']:
                    raise ValueError(('image mismatch',base))
                for m, row in maps.items():
                    if m in receipt['materials'] and receipt['materials'][m]['colour']!=row['sha256']:
                        raise ValueError(('colour mismatch',base,m))
                if measure['mesh']!=receipt['mesh'] or measure['atlas']!=receipt['atlas']:
                    raise ValueError(('atlas mismatch',base))
            print(root,level,json.dumps(measure,indent=1))
        jumps={}
        for stone,(m,uv) in samples['0'].items():
            other,mid=samples['1'][stone]
            if other!=m: raise ValueError(('changed material',stone,m,other))
            delta=uv-mid
            jumps.setdefault(m,[]).append(float(np.linalg.norm(delta-np.round(delta))))
        for m,d in jumps.items():
            print(m,'samples',len(d),'over .005',sum(x>.005 for x in d),'min,median,max cycles',np.percentile(d,[0,50,100]))
