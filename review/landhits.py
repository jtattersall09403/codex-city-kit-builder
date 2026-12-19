"""Classify the terrain a visitor can see inside each named ground domain.

    python landhits.py atlas plans/ground-intent.json --out Review/ground
    python landhits.py atlas plans/ground-intent.json --out Review/ground --only "Curtain body" --strict

A domain is a box or boxes, a polygon, a surveyed outline, the plan of a cover prefix, a
ring around another domain, a corridor along surveyed roads, the plan of named road spans or the
footprint of every placed wall panel and guard, to the faces measured in the site's wall file
(plans/curtain.json beside the intent). It may name the paving skin that lies
over its terrain. It expects cover, named soil or
natural ground. Terrain counts as seen when the sky ray, the ray down from
1.8 m or one of four eye rays from 0.85 m away reaches it first, and neither
the sample nor that eye lies inside masonry: behind the first face above it,
behind the first faces on three of its four sides, or between two back faces
of one opposite pair. Clusters are listed for
every domain. Only a covered domain can fail, outside its allowed boxes.
"""
import argparse,json,math
from collections import Counter
from pathlib import Path
import numpy as np
import shapely as sh
from scipy.ndimage import label,find_objects
from ground_probe import Terrain,Rays,detect
from curtain_panel import is_panel

EYES=np.array([[0.,0.,.05],[.85,0.,1.62],[-.85,0.,1.62],[0.,.85,1.62],[0.,-.85,1.62]])

def footprint(layout,site):
    """Plan of each placed wall panel to both measured faces and of each guard, as rotated rectangles.
    A guard is a keep-out plan with clearance; where the wall file gives a piece's measured base, that is used."""
    size={site['wall']['piece']:(site['wall']['panel'],2*site['wall']['face']),**{k:tuple(v) for k,v in {**site['guards'],**site.get('bases',{})}.items()}}
    rects=[]
    for key,x,y,z,a,group,sx,sy,sz in layout:
        if is_panel(key,site['wall']['piece']):key=site['wall']['piece']
        if key not in size:continue
        w,d=size[key];c,s=math.cos(a),math.sin(a)
        rects.append(sh.Polygon([(x+u*c-v*s,y+u*s+v*c) for u,v in [(-w*sx/2,-d*sy/2),(w*sx/2,-d*sy/2),(w*sx/2,d*sy/2),(-w*sx/2,d*sy/2)]]))
    if not rects:raise ValueError('No wall pieces placed')
    return sh.union_all(rects)

def shapes(spec,scene,survey,plans=None):
    """Resolve the domains in file order. A ring may only name an earlier domain."""
    made={}
    for d in spec['domains']:
        if 'box' in d:pg=sh.box(*d['box'])
        elif 'boxes' in d:pg=sh.union_all([sh.box(*b) for b in d['boxes']])
        elif 'polygon' in d:pg=sh.Polygon(d['polygon'])
        elif 'survey' in d:
            file,key=d['survey']
            pg=sh.Polygon(json.loads((survey/file).read_text())[key])
        elif 'cover' in d:
            # Wall faces are vertical slivers in plan. Keep faces with area and snap to a millimetre grid.
            def plan(i):
                tri=sh.polygons(scene.mesh(i)[:,:,:2].astype(float))
                return sh.union_all(tri[sh.area(tri)>1e-6],grid_size=.001)
            parts=[plan(i) for i in scene.box if scene.keys[i].startswith(d['cover'])]
            if not parts:raise ValueError(('No cover',d['name']))
            pg=sh.union_all(parts).buffer(0)
        elif 'ring' in d:
            base,near,far=d['ring']
            pg=made[base].buffer(far).difference(made[base].buffer(near))
        elif 'roads' in d:
            roads=json.loads((survey/'district.json').read_text())['roads']
            pg=sh.union_all([sh.LineString([p[:2] for p in roads[k]]).buffer(d['half'],cap_style='flat') for k in d['roads']])
        elif 'spans' in d:
            found=json.loads((survey/'outbound.json').read_text())['crossings']
            pg=sh.union_all([sh.LineString([k['a'][:2],k['b'][:2]]).buffer(d['half'],cap_style='flat') for name in d['spans'] for k in found[name]])
        elif 'walls' in d:
            if plans is None:raise ValueError(('Wall footprint needs the plans folder',d['name']))
            pg=footprint(scene.layout,json.loads((Path(plans)/d['walls']).read_text()))
        else:raise ValueError(('No geometry',d['name']))
        for other in d.get('outside',()):
            # An entry is a domain name with the shared clearance, or [name, its own clearance].
            name,clear=(other,d.get('clear',0)) if isinstance(other,str) else other
            pg=pg.difference(made[name].buffer(clear))
        if pg.is_empty:raise ValueError(('Empty domain',d['name']))
        made[d['name']]=pg
    return made

def buried(scene,points,skip=()):
    """True inside masonry: the first face above, three of four sides or both faces of one opposite pair
    within 3 m are seen from behind. A pair counts because a run of wall has no end face within reach
    and may carry a walk shell whose soffit lies inside it."""
    aims=np.array([[0,0,1],[1,0,0],[-1,0,0],[0,1,0],[0,-1,0.]])
    back=np.zeros((len(points),len(aims)),bool)
    dist=np.full((len(points),len(aims)),np.inf)
    batch=[];size=0
    def run(batch):
        rays=Rays(scene,batch)
        for j,aim in enumerate(aims):
            i,d,front=rays.cast(points,aim)
            use=(i>=0)&(d<dist[:,j])&((j==0)|(d<=3.))
            dist[use,j]=d[use];back[use,j]=~front[use]
    for i,(lo,hi) in scene.box.items():
        if i in skip:continue
        if not np.any(np.all((points[:,:2]>=lo[:2]-3)&(points[:,:2]<=hi[:2]+3),axis=1)):continue
        batch.append(i);size+=sum(n//3 for _,_,n in scene.groups[scene.keys[i]]['0'])
        if size>=950000:run(batch);batch=[];size=0
    if batch:run(batch)
    return back[:,0]|(back[:,1:].sum(1)>=3)|(back[:,1]&back[:,2])|(back[:,3]&back[:,4])

def sample(scene,pg,pitch,land,under=None,water=.02,tile=40.):
    """Terrain points above water with their six visibility flags."""
    low=Rays(scene,land)
    l,b,r,t=pg.bounds
    xs,ys=np.meshgrid(np.arange(l+pitch*.5,r,pitch),np.arange(b+pitch*.5,t,pitch))
    keep=sh.contains_xy(pg,xs,ys)
    xy=np.column_stack((xs[keep],ys[keep]))
    i,d,_=low.cast(np.column_stack((xy,np.full(len(xy),scene.sky))),[0,0,-1])
    p=np.column_stack((xy,scene.sky-d))[i>=0]
    wet=int((p[:,2]<=water).sum());p=p[p[:,2]>water]
    screened=0
    if under:
        # A continuous skin with its front face above the terrain hides it from every ray.
        # Only the remainder needs the full placement pass.
        skin=Rays(scene,[i for i in scene.box if scene.keys[i].startswith(under)])
        k,e,front=skin.cast(np.column_stack((p[:,:2],np.full(len(p),scene.sky))),[0,0,-1])
        hidden=(k>=0)&front&(scene.sky-e>p[:,2])
        screened=int(hidden.sum());full=p;p=p[~hidden]
    seen=np.zeros((len(p),3),bool);owner=np.full(len(p),-1)
    skip={*land,*(i for i in scene.box if scene.keys[i]=='Water')}
    cell=np.floor(p[:,:2]/tile).astype(int)
    for c in np.unique(cell,axis=0):
        m=np.flatnonzero((cell==c).all(1))
        first,front,direct=detect(scene,p[m],land)
        direct&=front
        solid=np.zeros((len(m),len(EYES)),bool)
        check=direct[:,1:].any(1)&~direct[:,0]
        # Only a sample hidden from the sky needs its eyes tested for enclosure.
        if check.any():solid[check]=buried(scene,(p[m][check,None,:]+EYES).reshape(-1,3),skip).reshape(-1,len(EYES))
        seen[m,0]=direct[:,0]
        seen[m,1]=direct[:,1]&~solid[:,0]
        seen[m,2]=(direct[:,2:]&~solid[:,1:]).any(1)&~solid[:,0]
        owner[m]=first[:,0]
    if under:
        # Keep every dry sample for the map and the counts.
        merged=np.zeros((len(full),3),bool);merged[~hidden]=seen
        who=np.full(len(full),-1);who[~hidden]=owner
        p,seen,owner=full,merged,who
    return dict(points=p,seen=seen,owner=owner,samples=len(xy),missing=int((i<0).sum()),underwater=wet,screened=screened)

def clusters(scene,r,pitch,land,limit=40):
    p=r['points'];any_seen=r['seen'].any(1)
    if not any_seen.any():return []
    lo=p[:,:2].min(0)
    ij=np.round((p[:,:2]-lo)/pitch).astype(int)
    grid=np.zeros(ij.max(0)+1,bool);grid[tuple(ij[any_seen].T)]=True
    index=np.full(grid.shape,-1);index[tuple(ij.T)]=np.arange(len(p))
    marks,count=label(grid,structure=np.ones((3,3)))
    rows=[]
    for n,box in enumerate(find_objects(marks),1):
        k=index[box][marks[box]==n]
        q=p[k];s=r['seen'][k]
        near=Counter(str(scene.keys[i]) for i in r['owner'][k] if i>=0 and i not in land)
        rows.append(dict(area=round(len(k)*pitch*pitch,3),centre=q[:,:2].mean(0).round(2).tolist(),
            bounds=[*q[:,:2].min(0).round(2).tolist(),*q[:,:2].max(0).round(2).tolist()],
            z=[round(float(q[:,2].min()),3),round(float(q[:,2].max()),3)],
            sky=int(s[:,0].sum()),actor=int(s[:,1].sum()),eye=int(s[:,2].sum()),above=dict(near.most_common(4))))
    rows.sort(key=lambda c:-c['area'])
    return rows[:limit]

def picture(path,r,pg,pitch,scale=None):
    from PIL import Image,ImageDraw
    l,b,rt,t=pg.bounds
    scale=scale or min(1/pitch,1800/max(rt-l,t-b))
    w,h=int((rt-l)*scale)+1,int((t-b)*scale)+1
    im=np.full((h,w,3),255,np.uint8)
    p=r['points'];s=r['seen']
    x=np.clip(((p[:,0]-l)*scale).astype(int),0,w-1);y=np.clip(((t-p[:,1])*scale).astype(int),0,h-1)
    for mask,colour in [(np.ones(len(p),bool),(214,214,214)),(s[:,2],(255,170,0)),(s[:,1],(40,80,255)),(s[:,0],(225,0,0))]:
        im[y[mask],x[mask]]=colour
    im=Image.fromarray(im);draw=ImageDraw.Draw(im)
    step=10 if max(rt-l,t-b)>60 else 5
    for v in np.arange(math.ceil(l/step)*step,rt,step):
        draw.line([((v-l)*scale,0),((v-l)*scale,h)],fill=(170,205,170));draw.text(((v-l)*scale+2,2),str(int(v)),fill=(0,90,0))
    for v in np.arange(math.ceil(b/step)*step,t,step):
        draw.line([(0,(t-v)*scale),(w,(t-v)*scale)],fill=(170,205,170));draw.text((2,(t-v)*scale+2),str(int(v)),fill=(0,90,0))
    im.save(path)

def review(scene,spec,survey,out=None,only=None,plans=None):
    land=[i for i in scene.box if scene.keys[i]==spec.get('terrain','Land')]
    made=shapes(spec,scene,survey,plans)
    report=[]
    for d in spec['domains']:
        if only and d['name'] not in only:continue
        pg=made[d['name']];pitch=d.get('pitch',spec.get('pitch',.1))
        r=sample(scene,pg,pitch,land,d.get('under'))
        s=r['seen'];any_seen=s.any(1)
        allowed=np.zeros(len(s),bool);notes=[]
        for a in d.get('allow',()):
            l,b,rt,t=a['box'];p=r['points']
            inside=(p[:,0]>=l)&(p[:,0]<=rt)&(p[:,1]>=b)&(p[:,1]<=t)
            notes.append(dict(a,seen=int((inside&any_seen).sum()),area=round(float((inside&any_seen).sum())*pitch*pitch,3)))
            allowed|=inside
        open_=any_seen&~allowed
        row=dict(name=d['name'],expect=d['expect'],owner=d.get('owner'),pitch=pitch,planArea=round(pg.area,2),
            samples=r['samples'],terrainMissing=r['missing'],underwater=r['underwater'],dry=len(s),underSkin=r['screened'],
            sky=int(s[:,0].sum()),actor=int((s[:,1]&~s[:,0]).sum()),eye=int((s[:,2]&~s[:,1]&~s[:,0]).sum()),
            seen=int(any_seen.sum()),seenArea=round(float(any_seen.sum())*pitch*pitch,2),
            unintended=int(open_.sum()) if d['expect']=='covered' else 0,
            layer=d.get('layer'),grass=d.get('grass'),note=d.get('note'),allowed=notes)
        r['seen']=s&~allowed[:,None] if d['expect']=='covered' else s
        row['clusters']=clusters(scene,r,pitch,set(land))
        report.append(row)
        if out:
            r['seen']=s
            picture(out/(d['name'].replace(' ','-')+'.png'),r,pg,pitch)
        print(row['name'],row['expect'],'samples',row['samples'],'sky',row['sky'],'actor',row['actor'],'eye',row['eye'],'unintended',row['unintended'],flush=True)
    return dict(source=scene.hashes,rays='Sky down, 1.8 m down and four eye rays 0.85 m away at 1.62 m. Front faces only. A sample or eye under a back face is inside masonry.',
        limits='Geometry only. Landscape textures, grass and collision are separate game checks.',domains=report)

def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('atlas',type=Path);cli.add_argument('intent',type=Path)
    cli.add_argument('--survey',type=Path,default=Path('survey'));cli.add_argument('--out',type=Path,required=True)
    cli.add_argument('--only',action='append');cli.add_argument('--strict',action='store_true')
    a=cli.parse_args()
    a.out.mkdir(parents=True,exist_ok=True)
    doc=review(Terrain(a.atlas),json.loads(a.intent.read_text()),a.survey,a.out,a.only,a.intent.parent)
    (a.out/'landhits.json').write_text(json.dumps(doc,indent=1,allow_nan=False)+'\n')
    if a.strict and any(d['unintended'] for d in doc['domains']):raise SystemExit(1)
if __name__=='__main__':main()
