"""Explain reverse-winding camera hits on existing Thorn room atlases."""
from argparse import ArgumentParser
from pathlib import Path
from collections import Counter
import json
import numpy as np
import thorn_lens as lens


def rear_seam(tags,nominal):
    # The east wall's mat is attached in the plane X=4.5915. Find the
    # straight and segmented vertical edges at its two outer returns.
    knots={}
    edge_counts={}
    for m,verts,*_ in tags:
        if m not in ('cord','lozenge'):
            continue
        triangles=verts[:,:,:3].astype(float)
        edges=np.stack((triangles,np.roll(triangles,-1,axis=1)),axis=2).reshape(-1,2,3)
        mask=(np.abs(edges[:,:,0]-4.5915)<1e-5)&(np.abs(edges[:,:,1]-nominal)<.007)
        edges=edges[np.all(mask,axis=1)]
        # Source refinement can put shared diagonals in the same band.
        # Only unmatched edges delimit the two material patches.
        pairs=Counter(tuple(sorted(map(tuple,e))) for e in edges)
        edges=np.array([e for e,c in pairs.items() if c==1])
        if not len(edges):
            continue
        assert m not in knots
        knot=np.unique(edges.reshape(-1,3)[:,[2,1]],axis=0)
        order=np.argsort(edges[:,:,2],axis=1)
        ordered=edges[np.arange(len(edges))[:,None],order][:,:,[2,1]]
        assert len(knot)==len(edges)+1
        assert np.array_equal(ordered[np.argsort(ordered[:,0,0])],np.stack((knot[:-1],knot[1:]),axis=1))
        knots[m]=knot
        edge_counts[m]=len(edges)
    rear,side=knots['lozenge'],knots['cord']
    endpoint_delta=float(np.linalg.norm(rear[[0,-1]]-side[[0,-1]],axis=1).max())
    heights=np.unique(np.concatenate((rear[:,0],side[:,0])))
    yz=lambda q,z:np.interp(z,q[:,0],q[:,1])
    # Positive residual = rear material overhangs the return and is
    # exposed to a front camera. Negative = side return overhangs rear.
    side_sign=np.sign(nominal+1.6)
    residual=side_sign*(yz(rear,heights)-yz(side,heights))*1000
    return dict(nominalY=nominal,edgeCount=edge_counts,maxEndDeltaMM=endpoint_delta*1000,
                knotsZY={m:k.tolist() for m,k in knots.items()},
                maxRearOverhangMM=float(residual.max()),
                maxSideOverhangMM=float(-residual.min()))


def diagnose(root,name):
    atlas=root/'stock/HomeThorn_Canal25/atlas'
    receipt=root/'lens'/(name+'.json')
    rec=json.loads(receipt.read_bytes())
    data=json.loads((atlas/'city.json').read_bytes())
    eye,aim,focal=rec['view']
    eye,aim=np.asarray(eye,'f'),np.asarray(aim,'f')
    level=rec['level']
    scene,objects,tags,info=lens.scene_at(atlas,level,eye,aim,focal,rec['frustumPaddingMetres'])
    for k,v in info.items():
        assert v==rec[k],(k,v,rec[k])
    assert lens.digest(Path(lens.__file__))==rec['renderer']
    assert lens.digest(receipt.with_suffix('.jpg'))==rec['image']
    assert info['culled']==0
    parts=[]
    for n,row in enumerate(data['layout']):
        key=row[0]
        for m,start,count in data['pieces'][key][str(level)]:
            if count:
                parts.append((n,key,m,start))
    width,height=rec['width'],rec['height']
    rays=lens.camera(eye,aim,focal,width,height)
    hits=scene.run(np.tile(eye,(len(rays),1)),rays,output=1)
    keep=hits['geomID']>=0
    assert int(keep.sum())==rec['covered']
    sign=(lens.unit(hits['Ng'][keep])*rays[keep]).sum(1)
    indices=np.flatnonzero(keep)[sign>0]
    assert len(indices)==rec['reverse']==lens.pixels(tags,hits,keep,rays)[-1]
    seams=[rear_seam(tags,y) for y in (-2.05,-1.15)]
    for seam in seams:
        assert seam.pop("maxEndDeltaMM")==0
    groups={}
    rear_over=[]
    inside=[]
    for idx in indices:
        geom,prim=int(hits['geomID'][idx]),int(hits['primID'][idx])
        m,vertices,normal,world=tags[geom]
        n,key,mat,start=parts[geom]
        assert mat==m
        t=vertices[prim,:,:3]
        w=t@world.T+np.asarray(data['layout'][n][1:4],'f')
        label=f'{key}/{m}/{prim}'
        g=groups.setdefault(label,dict(geomID=geom,byteOffset=start+prim*96,
                         world=w.tolist(),pixels=[]))
        point=eye.astype(float)+rays[idx]*float(hits['tfar'][idx])
        seam=seams[int(point[1]>-1.6)]
        assert m=='lozenge' and abs(point[0]-4.5915)<1.e-5
        ys=[]
        for material in ('lozenge','cord'):
            z,y=np.array(seam['knotsZY'][material]).T
            ys.append(np.interp(point[2],z,y))
        sign_y=np.sign(seam['nominalY']+1.6)
        mm=[float(sign_y*(point[1]-ys[1])*1000),float(sign_y*(ys[0]-point[1])*1000)]
        rear_over.append(mm[0])
        inside.append(mm[1])
        g['pixels'].append([int(idx%width),int(idx//width)])
        g.setdefault('clearOfReturnMM',[]).append(round(mm[0],6))
    print(name,len(indices),Counter({k:len(v['pixels']) for k,v in groups.items()}),flush=True)
    explained=sum(a>=-1.e-3 and b>=-1.e-3 for a,b in zip(rear_over,inside))
    return dict(seams=seams,withinRearOverhang=explained,clearOfReturnRangeMM=[min(rear_over),max(rear_over)] if rear_over else [],
                inwardOfRearBoundaryRangeMM=[min(inside),max(inside)] if inside else [],
                camera={k:rec[k] for k in ['view','width','height','atlas','mesh','renderer','reverse']},
                receipt=lens.digest(receipt),triangles=groups)


if __name__=='__main__':
    p=ArgumentParser()
    p.add_argument('root',type=Path)
    p.add_argument('view')
    p.add_argument('out',type=Path)
    a=p.parse_args()
    result=diagnose(a.root,a.view)
    a.out.write_text(json.dumps(result,indent=1)+'\n')
