from collections import defaultdict
import numpy as np
from shapely.geometry import Polygon,Point
from shapely.ops import unary_union
from shapely import constrained_delaunay_triangles, orient_polygons, contains_xy

def polygons(g):
    if g.geom_type=='Polygon':return [g]
    if hasattr(g,'geoms'):return [p for k in g.geoms for p in polygons(k)]
    return []

def profile_massing(parts,tolerance=.06,axis=1,combine=True):
    """Masonry stock with measured orthogonal silhouette. Per material polygon union; conservative per island depth.
    Operates on true mid triangles; preserves aperture in projection, keeps world UVs inside one tile.
    Does not replace modular stock or collision. Shape-aware opt-in only.
    """
    result=defaultdict(list);uu=[i for i in range(3) if i!=axis]
    if combine:
        group=defaultdict(list)
        for m,tt in parts.items():
            key='ashlar' if m in ('ashlar','freestone','worn','patina','ivory','shadow') else 'cedar' if m in ('oak','cedar','endgrain') else m
            group[key].append(tt)
        parts={m:np.concatenate(a) for m,a in group.items()}
    for material,rows in parts.items():
        if material=='leafcards':continue
        tri=np.asarray(rows,float)[:,:3].reshape(-1,3,3);q=tri[:,:,uu];area=np.abs(np.linalg.det(np.stack([q[:,1]-q[:,0],q[:,2]-q[:,0]],axis=1)))*.5
        p=unary_union([Polygon(v).buffer(0) for v,a in zip(q,area) if a>1e-8]);cen=q.mean(1)
        for g in polygons(p):
            if g.area<.008:continue
            # Keep disjoint structural pieces separate. All height and extent data real.
            mask=contains_xy(g.buffer(1e-5),cen[:,0],cen[:,1]);
            if not mask.any():continue
            depth=tri[mask,:,axis];low,high=depth.min(),depth.max()
            if high-low<1e-3:continue
            w=g.simplify(tolerance,preserve_topology=True)
            if w.is_empty or w.area<.008:continue
            # Avoid tiny angular slivers but constrain to original global data bounds.
            for pp in polygons(orient_polygons(w,exterior_cw=False)):
                lo=np.array(pp.bounds[:2]);hi=np.array(pp.bounds[2:]);span=max((hi-lo).max(),1e-9)
                def xyz(p,y):
                    arr=np.zeros((len(p),3));arr[:,uu]=p;arr[:,axis]=y;return arr
                def emit(p,normal,uv):
                    pp=np.asarray(p,float);cr=np.cross(pp[1]-pp[0],pp[2]-pp[0]);
                    if np.linalg.norm(cr)<1e-10:return
                    normal=np.asarray(normal,float)
                    if np.dot(cr,normal)<0:pp=pp[[0,2,1]];uv=np.asarray(uv)[[0,2,1]]
                    result[material].extend(np.column_stack((pp,np.tile(normal,(3,1)),uv)).tolist())
                for tr in polygons(constrained_delaunay_triangles(pp)):
                    vec=np.asarray(tr.exterior.coords)[:3];uv=(vec-lo)/span
                    for y,sign in [(low,-1),(high,1)]:
                        n=np.zeros(3);n[axis]=sign;emit(xyz(vec,y),n,uv)
                for line in [pp.exterior,*pp.interiors]:
                    crd=np.asarray(line.coords)
                    for v,V in zip(crd,crd[1:]):
                        dv=V-v;ln=np.linalg.norm(dv)
                        if ln<1e-7:continue
                        n=np.zeros(3);n[uu]=[dv[1]/ln,-dv[0]/ln]
                        face=np.vstack([xyz(np.array([v,V]),low),xyz(np.array([V,v]),high)])
                        h=high-low;s=max(ln,h);uv=np.array([[0,0],[ln/s,0],[ln/s,h/s],[0,h/s]])
                        # Drop buried/bottom faces; preserve all crown and opening edges.
                        if n[2]<-.7:continue
                        for ii in [[0,1,2],[0,2,3]]:emit(face[ii],n,uv[ii])
    return {m:np.asarray(v,float) for m,v in sorted(result.items()) if v}
if __name__=='__main__':
 import objectlod,json
 from pathlib import Path
 r=Path('/tmp/thornfort-lod18/base/atlas');city=json.loads((r/'city.json').read_text());geo=[np.memmap(r/f'city{i}.bin','<f4','r').reshape(-1,8) for i in (0,1)];stock=objectlod.Stock(city,geo)
 for k in city['pieces']:
    for t in [.04,.08,.15]:
        m=profile_massing(stock.parts(k,(1.,1.,1.)),t);print(k,t,objectlod.count(m),flush=True)
