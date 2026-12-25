"""Opt-in silhouette-preserving world LOD for rectilinear masonry.

Project real source mid triangles into the nominated horizontal elevation;
construct simplified material islands with measured depth. Treat the top
crown band independently in plan, so merlons are not extruded across a wall
or tower. Holes are preserved by constrained triangulation. The result is
surface-only world massing, never physical collision or navigation geometry.
Review all axes, alternative views and real block costs for each opt-in key.
"""
from collections import defaultdict
import numpy as np
from shapely.geometry import Polygon,LineString,box,Point
from shapely.ops import unary_union
from shapely import constrained_delaunay_triangles, orient_polygons, contains_xy

def polygons(g):
    if g.geom_type=='Polygon':return [g]
    if hasattr(g,'geoms'):return [p for k in g.geoms for p in polygons(k)]
    return []

def side_envelope(parts,axis,tolerance):
    """Measure the two exterior side-depth curves at 30mm vertical stations.

    Use the real side-projected surface union. Simplify depth curves in (Z,Y)
    at the requested tolerance; keep every resulting knot for consistent
    piecewise-linear adjacent bands. Share this envelope only among explicit
    structural material islands. Thin or disconnected fittings are excluded.
    """
    ps=[]
    for a in parts:
        t=np.asarray(a,float)[:,:3].reshape(-1,3,3)[:,:,[axis,2]]
        ps.extend(Polygon(v) for v in t if Polygon(v).area>1e-9)
    g=unary_union(ps)
    if g.is_empty:return None
    lo,z0,hi,z1=g.bounds
    # Dense source measurement, with exact upper/lower support and boundary knots.
    zs=np.linspace(z0,z1,max(3,int(np.ceil((z1-z0)/.03))+1))
    l=[];r=[];zz=[]
    for z in zs:
        q=g.intersection(LineString([(lo-1,z),(hi+1,z)]))
        if not q.is_empty:
            a,_,b,_=q.bounds;zz.append(z);l.append(a);r.append(b)
    if len(zz)<2:return None
    a=np.asarray(LineString(np.column_stack([zz,l])).simplify(max(.055,tolerance*.85)).coords)
    b=np.asarray(LineString(np.column_stack([zz,r])).simplify(max(.055,tolerance*.85)).coords)
    knots=np.unique(np.r_[a[:,0],b[:,0]])
    return knots,np.interp(knots,a[:,0],a[:,1]),np.interp(knots,b[:,0],b[:,1])

def silhouette(parts,tolerance=.06,axis=1,merges=None,occlude=None,side=None,sideSolo=None):
    """Masonry stock with measured orthogonal silhouette. Per material polygon union; conservative per island depth.
    Operates on true mid triangles; preserves aperture in projection, keeps world UVs inside one tile.
    Explicit occlusion relationships subtract a higher-priority material island from the lower-priority
    silhouette, retaining visible base bands without moving either measured surface.
    Does not replace modular stock or collision. Shape-aware opt-in only.
    """
    result=defaultdict(list);uu=[i for i in range(3) if i!=axis]
    if merges:
        group=defaultdict(list)
        for m,tt in parts.items():
            key=merges.get(m,m)
            group[key].append(tt)
        parts={m:np.concatenate(a) for m,a in group.items()}
    # Explicitly shared body envelope preserves meeting planes at material boundaries.
    envelope=side_envelope([parts[m] for m in side if m in parts],axis,tolerance) if side and axis in (0,1) else None
    projections={}
    for material,rows in parts.items():
        if material in ('leafcards','ricecards'):continue
        t=np.asarray(rows,float)[:,:3].reshape(-1,3,3);q=t[:,:,uu]
        area=np.abs(np.linalg.det(np.stack([q[:,1]-q[:,0],q[:,2]-q[:,0]],axis=1)))*.5
        p=unary_union([Polygon(v).buffer(0) for v,a in zip(q,area) if a>1e-8])
        projections[material]=(t,q,p)
    cuts={m:unary_union([p.simplify(tolerance,preserve_topology=True)
                         for p in polygons(d[2]) if p.area>=.008])
          for m,d in projections.items()}
    for material,(tri,q,p) in projections.items():
        cen=q.mean(1)
        for g in polygons(p):
            if g.area<.008:continue
            # Keep disjoint structural pieces separate. All height and extent data real.
            mask=contains_xy(g.buffer(1e-5),cen[:,0],cen[:,1]);
            if not mask.any():continue
            depth=tri[mask,:,axis];low,high=depth.min(),depth.max()
            if high-low<1e-3:continue
            w=g.simplify(tolerance,preserve_topology=True)
            if occlude and material in occlude:
                cover=[cuts[m] for m in occlude[material] if m in cuts]
                if cover:w=w.difference(unary_union(cover))
            if w.is_empty or w.area<.008:continue
            e=envelope if side and material in side else side_envelope([parts[material]],axis,tolerance) if sideSolo and material in sideSolo and axis in (0,1) else None
            # Split the front polygon at the measured side-contour height knots.
            if e is not None:
                zl,zh=w.bounds[1],w.bounds[3];ks=e[0][(e[0]>zl)&(e[0]<zh)]
                cuts_z=np.r_[zl,ks,zh]
                xmin,_,xmax,_=w.bounds
                bands=[(p,z0,z1) for z0,z1 in zip(cuts_z,cuts_z[1:]) if z1-z0>1e-8
                       for p in polygons(w.intersection(box(xmin-1,z0,xmax+1,z1))) if p.area>1e-9]
            else:bands=[(p,None,None) for p in polygons(w)]
            for poly,b0,b1 in bands:
                pp=orient_polygons(poly,exterior_cw=False)
                # All band faces retain one material projection chart; no repeated stripe UV.
                lo=np.array(w.bounds[:2]);hi=np.array(w.bounds[2:]);span=max((hi-lo).max(),1e-9)
                def xyz(p,y):
                    arr=np.zeros((len(p),3));arr[:,uu]=p
                    if e is not None:
                        edge=e[1] if y==low else e[2]
                        arr[:,axis]=np.interp(arr[:,2],e[0],edge)
                    else:arr[:,axis]=y
                    return arr
                def emit(p,normal,uv):
                    pp=np.asarray(p,float);cr=np.cross(pp[1]-pp[0],pp[2]-pp[0]);
                    if np.linalg.norm(cr)<1e-10:return
                    normal=np.asarray(normal,float)
                    if np.dot(cr,normal)<0:pp=pp[[0,2,1]];uv=np.asarray(uv)[[0,2,1]];cr=-cr
                    if e is not None:normal=cr/np.linalg.norm(cr)
                    result[material].extend(np.column_stack((pp,np.tile(normal,(3,1)),uv)).tolist())
                for tr in polygons(constrained_delaunay_triangles(pp)):
                    vec=np.asarray(tr.exterior.coords)[:3];uv=(vec-lo)/span
                    for y,sign in [(low,-1),(high,1)]:
                        n=np.zeros(3);n[axis]=sign;emit(xyz(vec,y),n,uv)
                for line in [pp.exterior,*pp.interiors]:
                    crd=np.asarray(line.coords)
                    for v,V in zip(crd,crd[1:]):
                        # Joining bands share exact contour vertices. No buried interior faces at artificial cuts.
                        if e is not None and abs(v[1]-V[1])<1e-7 and w.boundary.distance(Point((v+V)*.5))>1e-7:continue
                        dv=V-v;ln=np.linalg.norm(dv)
                        if ln<1e-7:continue
                        n=np.zeros(3);n[uu]=[dv[1]/ln,-dv[0]/ln]
                        face=np.vstack([xyz(np.array([v,V]),low),xyz(np.array([V,v]),high)])
                        h=high-low;s=max(ln,h);uv=np.array([[0,0],[ln/s,0],[ln/s,h/s],[0,h/s]])
                        if side and axis in (0,1) and abs(n[2])<.7:
                            # Maintain vertical weathering on projecting end faces;
                            # chart across horizontal depth and common material height.
                            tangent=np.cross([0.,0.,1.],n);tangent/=np.linalg.norm(tangent)
                            hz=face@tangent;z=face[:,2]
                            top,bottom=w.bounds[3],w.bounds[1]
                            span=max(hi[1]-lo[1],np.ptp(hz),1e-9)
                            uv=np.column_stack(((hz-hz.min())/span,(z-bottom)/span))
                        # Drop buried/bottom faces; preserve all crown and opening edges.
                        if n[2]<-.7:continue
                        for ii in [[0,1,2],[0,2,3]]:emit(face[ii],n,uv[ii])
    return {m:np.asarray(v,float) for m,v in sorted(result.items()) if v}
def validate(spec):
    """Only explicit architectural profile policies; no default mesh behavior changes."""
    if not {'axis','crown','stone','merges'}<=set(spec) or set(spec)-{'axis','crown','stone','merges','occlude','side','sideSolo','parapet','endProject'}:raise ValueError('Expected silhouette policy axis, crown, stone, merges and optional occlude')
    axis,crown=spec['axis'],spec['crown']
    if type(axis) is not int or axis not in (0,1) or type(crown) not in (int,float) or not np.isfinite(crown):raise ValueError('Expected horizontal profile axis and finite crown datum')
    if not isinstance(spec['stone'],list) or any(not isinstance(k,str) or not k.isalnum() for k in spec['stone']):raise ValueError('Expected stone material names')
    if len(set(spec['stone']))!=len(spec['stone']):raise ValueError('Duplicate stone material')
    if not isinstance(spec['merges'],dict) or any(not isinstance(k,str) or not k.isalnum() or not isinstance(v,str) or not v.isalnum() for k,v in spec['merges'].items()):raise ValueError('Invalid profile material merge')
    for name in ('side','sideSolo','endProject'):
        side=spec.get(name,[])
        if not isinstance(side,list) or any(not isinstance(m,str) or not m.isalnum() for m in side) or len(set(side))!=len(side):raise ValueError('Invalid profile material group '+name)
    if 'parapet' in spec and (type(spec['parapet']) not in (float,int) or not np.isfinite(spec['parapet']) or spec['parapet']>=crown):raise ValueError('Expected parapet below crown')
    occlude=spec.get('occlude',{})
    if not isinstance(occlude,dict) or any(not isinstance(k,str) or not k.isalnum() or not isinstance(v,list) or not v or any(not isinstance(m,str) or not m.isalnum() or m==k for m in v) for k,v in occlude.items()):raise ValueError('Invalid material overlap policy')
    if any(m in occlude for v in occlude.values() for m in v):raise ValueError('Nested material overlap policies')
    if any(v in spec['merges'] and spec['merges'][v]!=v for v in spec['merges'].values()):raise ValueError('Nested profile material merges')

def profile_massing(parts,tolerance,spec):
    validate(spec)
    crown,axis=spec['crown'],spec['axis']
    top={};parapet={};below={};end={}
    for m,rows in parts.items():
        t=np.asarray(rows).reshape(-1,3,8)
        if m in spec.get('endProject',[]):end[m]=rows;continue
        high=(t[:,:,2].mean(1)>crown+.05) if m in spec['stone'] else np.zeros(len(t),bool)
        para=(t[:,:,2].mean(1)>spec['parapet']+.05)&~high if 'parapet' in spec and m in spec['stone'] else np.zeros(len(t),bool)
        if high.any():top[m]=t[high].reshape(-1,8)
        if para.any():parapet[m]=t[para].reshape(-1,8)
        if (~high&~para).any():below[m]=t[~high&~para].reshape(-1,8)
    groups=[silhouette(below,tolerance,axis,spec['merges'],spec.get('occlude'),spec.get('side'),spec.get('sideSolo')),
            silhouette(parapet,tolerance,2,spec['merges']),silhouette(top,tolerance,2,spec['merges']),
            silhouette(end,tolerance,1-axis,spec['merges'])]
    return {m:np.concatenate([p[m] for p in groups if m in p]) for m in sorted(set().union(*groups))}

