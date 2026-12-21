"""Run from prepared work/Thorn with the opaque atlas: python src/leaf_audit.py PATH.

Dry-bank and paddy stock, comparing opaque geometry to the opt-in card recipe.
One copy per key, both cuts, eight matching cameras. No packed atlas writes.
"""
import argparse
from collections import Counter
from functools import partial
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

FIBRE = ('leaf','moss','rush','straw')
CARD = 'leafcards'


def sha(file):
    with Path(file).open('rb') as inp:
        return hashlib.file_digest(inp,'sha256').hexdigest()


def pairing(buf):
    """Require a reverse triangle at each position with matching UVs.

    Winding and UV checks are independent. Include material in the caller.
    Count missing triangles with multiplicity even when distinct leaves overlap.
    """
    data = buf.reshape(-1,3,8)
    if not np.isfinite(data).all():
        raise ValueError('nonfinite packed leaf')
    xyz = data[:,:,:3]
    face = np.cross(xyz[:,1]-xyz[:,0],xyz[:,2]-xyz[:,0])
    invalid = np.linalg.norm(face,axis=1)<1e-10
    opposed = np.sum(face[:,None,:]*data[:,:,3:6],axis=2)<=0
    result = dict(triangles=len(data),degenerate=int(invalid.sum()),
                  nonpositiveCorners=int(opposed.sum()))
    for name,channels in [('unpaired',[0,1,2]),('unpairedWithUV',[0,1,2,6,7])]:
        a = data[:,:,channels].copy()
        a[a==0]=0  # canonicalise signed zero
        # Rotate to the same first spatial vertex without changing winding.
        j = np.lexsort((xyz[:,:,2],xyz[:,:,1],xyz[:,:,0]),axis=1)[:,0]
        q = a[np.arange(len(a))[:,None],(j[:,None]+np.arange(3))%3]
        counts = Counter(t.tobytes() for t in q)
        counts.subtract(t.tobytes() for t in q[:,[0,2,1]])
        result[name] = sum(n for n in counts.values() if n>0)
    return result


def cull_difference(carrier,pose,width):
    """Check one-sided depth through the same mask and quantised triangles."""
    import stock_lens as lens
    eye,aim,lens_mm = pose
    rays = lens.camera(eye,aim,lens_mm,width,width*3//4)
    origins = np.tile(np.array(eye,'f'),(len(rays),1))
    data = carrier.data
    # Front faces relative to the eye remain front faces over the whole pixel.
    front = np.sum((eye-data[:,0,:3])*carrier.normal,axis=1)>0
    if not front.any():
        raise ValueError('No front-facing surfaces')
    scene = lens.EmbreeScene()
    mesh = lens.TriangleMesh(scene,np.ascontiguousarray(data[front,:,:3]))
    if carrier.marked is None:
        base = carrier.scene.run(origins,rays,output=1)
        culled = scene.run(origins,rays,output=1)
    else:
        base = lens._through(carrier.scene,origins,rays,data,carrier.d,carrier.marked,carrier.alpha,{})
        culled = lens._through(scene,origins,rays,data[front],carrier.d[front],
                               carrier.marked[front],carrier.alpha,{})
    ids = base['primID']
    visible = (base['geomID']>=0)&(carrier.owners[ids]==1)
    if carrier.marked is not None:
        visible &= carrier.marked[ids]
    lost = visible & (culled['geomID']<0)
    deeper = visible & ~lost & (culled['tfar']>base['tfar']+.001)
    return [int(lost.sum()),int(deeper.sum())]


def compare(control, trial, alpha, width):
    from stock_sight import Carrier, cameras
    def carrier(parts):
        packed = {k:(v,np.full(len(v)//3,int(k in FIBRE or k==CARD)))
                  for k,v in parts.items() if len(v)}
        return Carrier(packed,2,alpha)
    a,b = map(carrier,(control,trial))
    out = dict(opaque=[],cards=[],discarded=0,cardTriangles=len(trial[CARD])//3,
               opaqueCulling=[],cardCulling=[])
    for pose in cameras(np.concatenate([a.data,b.data]),8,width):
        old,_ = a.frame(pose,width)
        new,stats = b.frame(pose,width)
        out['opaque'].append(old[1,:2].tolist())
        out['cards'].append(new[1,2:].tolist())
        out['opaqueCulling'].append(cull_difference(a,pose,width))
        out['cardCulling'].append(cull_difference(b,pose,width))
        out['discarded'] += stats['discarded']
    return out


def audit(root, width=160):
    import leaf_transfer, leafsheet, marsh_tree, thorn_water, stock_lens
    from fabric import Fabric
    index = root/'atlas/city.json'
    model = json.loads(index.read_bytes())
    if leaf_transfer.enabled(model):
        raise ValueError('Expected KIT_LEAFCARDS=0 control')
    dry = {'ThornSaltrice':thorn_water._rice,'ThornHist':thorn_water._hist}
    for i,(h,r) in enumerate(marsh_tree.STOCK):
        dry['MarshCrown'+str(i)] = partial(marsh_tree._tree,h=h,r=r)
    report = dict(script=sha(__file__),index=sha(index),width=width,
                  channels=['front','reverse'],cullingChannels=['lost','deeper1mm'],cuts=[])
    with TemporaryDirectory() as tmp, leaf_transfer.bindings(True):
        leafsheet.bake(Path(tmp))
        alpha,digest = stock_lens._mask(Path(tmp)/'materials')
        report['nativeMask'] = digest
        meta = {**model['surfaces'],CARD:[1.]}
        for level in (0,1):
            mesh = root/f'atlas/city{level}.bin'
            src = np.memmap(mesh,dtype='<f4',mode='r').reshape(-1,8)
            counts = {k:Counter() for k in FIBRE}
            examples = {}
            for key,info in sorted(model['pieces'].items()):
                if key not in dry and not key.startswith('ReedBank'):
                    continue
                parts = {m:src[offset//32:offset//32+n] for m,offset,n in info[str(level)]}
                for mat,buf in parts.items():
                    if mat in FIBRE:
                        counts[mat].update(pairing(buf))
                if key in dry:
                    f = Fabric(key,level,profile='game')
                    dry[key](f)
                    trial = f.pack(meta)
                    if not np.allclose(f.hulls,info['hulls']) or f.sockets!=info['sockets']:
                        raise ValueError((key,'changed collision or sockets'))
                    examples[key] = compare(parts,trial,alpha,width)
            if examples.keys()!=dry.keys():
                raise ValueError('Incomplete stock')
            report['cuts'].append(dict(level=level,mesh=sha(mesh),opaque=counts,examples=examples))
    return report


if __name__=='__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('out',type=Path)
    args = cli.parse_args()
    args.out.write_text(json.dumps(audit(Path.cwd()),sort_keys=True,indent=1)+'\n')
