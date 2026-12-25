"""Physical filled bund/culvert coupon and measured plan series."""
from pathlib import Path
from math import pi,atan2,cos,sin
import json,argparse,hashlib
from functools import partial
import numpy as np
from shapely.geometry import LineString,Point
import roomkit,roomcheck
from field_culvert import hull
from field_culvert import Crossing,crossing,prism
from cistern_probe import triangles,scene,hits,digest
from thorn_lens import render
import thorn_water,fieldwork
MATS=Path('work/Thorn/materials')
NET=Path('cities/thorn/fields/network.json')
def plan():
    n=json.loads(NET.read_text());paths={p['id']:p for p in n['paths']};out=[]
    for i,c in enumerate(n['crossings']):
        p=paths[c['path']];a,b=min(zip(p['xy'],p['xy'][1:]),key=lambda q:LineString(q).distance(Point(c['xy'])))
        X,Y=map(np.array,n['water'][c['water']]['xyz'])
        v=Y[:2]-X[:2];v=v/np.linalg.norm(v)
        u=np.array(b)-a;u=u/np.linalg.norm(u)
        side=np.array([v[1],-v[0]])
        if u@side<0:u=-u
        skew=float(atan2(u@v,u@side))
        C=Crossing(c['deckWidth'],c['waterWidth'],skew)
        t=float((np.array(c['xy'])-X[:2])@(Y[:2]-X[:2])/np.linalg.norm(Y[:2]-X[:2])**2)
        z=float(X[2]+t*(Y[2]-X[2]));out.append(dict(**c,ordinal=i,skew=skew,waterZ=z,
             deckZ=z+.45,invert=z-.20,clearLength=2*C.half,span=2*C.span,
             yaw=atan2(side[1],side[0]),status='uninstalled trial grade'))
    return out

def context(f,c):
    R,H,w=c.span,c.half,c.water/2
    # Bank/approach dry crest at identical edge datum. Context only;
    # actual terrain cut/fill and surveyed native water remain open.
    for s in (-1,1):
        x,X=sorted((s*R,s*5.7))
        prism(f,c,'earth',x,X,-H,H,-.25,.45)
        hull(f,c,x,X,-H,H,-.25,.45)
        for d in (-1,1):
            a,A=sorted((d*H,d*6))
            # Raised muddy field shoulder, planted on dry top.
            x,X=sorted((s*(w+.30),s*5.7))
            prism(f,c,'earth',x,X,a,A,-.3,.02)
            # Ditch low masonry walls and bed line, real clear channel.
            x,X=sorted((s*w,s*(w+.3)))
            prism(f,c,'splash',x,X,a,A,-.22,.025,.006)
            # Attach a course of low coping stones set on the wall.
            n=max(1,round((A-a)/.48))
            for b,B in zip(np.linspace(a,A,n+1)[:-1],np.linspace(a,A,n+1)[1:]):
                prism(f,c,'patina',x,X,b+.003,B-.003,.015,.065,.008)
            # Sloping earth bank fits the stone wing into the lower field.
            # This is a local coupon: no actual terrain is implied.
            x,X=sorted((s*R,s*5.7))
            def section(x):
                return [c.pos(x,d*u,z) for u,z in ((H,-.25),(H,.45),(H+.72,.02),(H+.72,-.25))]
            f.loft('earth',[section(x),section(X)],wrap=False)
            # Footposts are out of the reserved deck, embedded into the bank.
            y=d*H
            f.beam('drift',c.pos(s*3.2,y+d*.26,.0),c.pos(s*3.2,y+d*.26,.91),.13,rounds=8)
            f.beam('drift',c.pos(s*5.5,y+d*.26,0),c.pos(s*5.5,y+d*.26,.99),.13,rounds=8)
            f.beam('oak',c.pos(s*3.2,y+d*.26,.75),c.pos(s*5.5,y+d*.26,.81),.085,rounds=6)
    for d in (-1,1):
        a,A=sorted((d*H,d*6))
        prism(f,c,'wet',-w,w,a,A,-.3,-.20)

def check(a,city,c,key='FieldCross'):
    H,w,R=c.half,c.water/2,c.span
    only=dict(city,layout=[city['layout'][0]])
    streams={}
    for kind,t in [('near',triangles(a,only,0)),('mid',triangles(a,only,1)),('collision',roomcheck.geometry(a,only,'collision'))]:
        S,holder=scene(t)
        x,z=np.meshgrid(np.linspace(-w+.012,w-.012,31),np.linspace(-.18,.19,23))
        para=np.c_[x.ravel(),np.asarray(x.ravel())*c.k-H-.04,z.ravel()]
        bore=hits(S,para,[0,1.,0])
        bad=int((bore<2*H+.06).sum())
        assert bad==0,(kind,'bore',bad)
        x,y=np.meshgrid(np.linspace(-R+.03,R-.03,73),np.linspace(-H+.022,H-.022,61))
        p=np.c_[x.ravel(),y.ravel()+c.k*x.ravel(),np.full(x.size,1.)]
        f=hits(S,p,[0,0,-1.])
        top=1-f
        assert np.isfinite(f).all() and .407<top.min()<=top.max()<.46,(kind,'deck',top.min(),top.max())
        # Distinct up/down and across bore sections locate floor, soffit
        # and jambs from inside the actual decoded triangle channel.
        q=np.array([c.pos(0,y,0.) for y in np.linspace(-H+.03,H-.03,121)])
        d=hits(S,q,[0,0,-1.]);u=hits(S,q,[0,0,1.])
        l=hits(S,q,[-1.,0,0]);r=hits(S,q,[1.,0,0])
        # At ends skew across-ray may exit the opening along the front plane.
        core=abs(np.linspace(-H+.03,H-.03,121))<H-abs(c.k)*w-.03
        assert np.allclose(d,.20 if kind!='collision' else .22,atol=.006)
        assert np.allclose(u,.22,atol=.006)
        assert all(np.max(np.abs(j[core]-w))<.026 for j in (l,r)),(kind,'jamb')
        streams[kind]=dict(bore=int(len(bore)),blocked=bad,deck=int(len(f)),minHeight=float(top.min()),maxHeight=float(top.max()),soffitRange=[float(u.min()),float(u.max())],invertRange=[float(-d.max()),float(-d.min())],jambError=max(float(np.max(np.abs(j[core]-w))) for j in (l,r)),triangles=int(len(t)))
    return streams


def walking(a,city,c):
    # Clear central and, where width permits, two independent actor paths.
    from math import cos
    paths={'centre':[c.pos(x,0,.45) for x in (-4.,4.)]}
    if c.way>=2:
        for label,y in [('left',-.49/cos(c.skew)),('right',.49/cos(c.skew))]:
            paths[label]=[c.pos(x,y,.45) for x in (-4.,4.)]
    targets={'arrival':paths['centre'][0],'far':paths['centre'][1]}
    root=a.parent/'walk-driver';root.mkdir(exist_ok=True)
    _,driver=roomcheck.recast(root)
    streams={}
    for kind,t in [('near',triangles(a,city,0)),('mid',triangles(a,city,1)),('collision',roomcheck.geometry(a,city,'collision'))]:
        result=roomcheck.validate(t,driver,4,targets,{},'FieldCrossing')
        result['directPaths']=roomcheck.direct(t,paths)
        streams[kind]=result
    return streams

def coupon(out,c,images):
    out.mkdir(parents=True,exist_ok=True)
    lib={'FieldCross':partial(crossing,c=c),'FieldContext':partial(context,c=c),'Saltrice':thorn_water._rice}
    rows=[['FieldCross',0,0,0,0,'Farm crossing',1,1,1],['FieldContext',0,0,0,0,'Farm approach',1,1,1]]
    # Four planted beds either side of the protected path and ditch.
    for s in (-1,1):
        for d in (-1,1):
            x,y,z=c.pos(s*3.26,d*(c.half+2.62),.02)
            rows.append(['Saltrice',x,y,z,0,'Saltrice',1,1,1])
    root=out/'build';city,counts=roomkit.bake(root,lib,rows,roomkit.read(MATS/'index.json'),interior=False)
    a=root/'atlas';proof={'streams':check(a,city,c),'counts':counts,'source':digest(Path(__file__).parent/'field_culvert.py'),'atlas':{p.name:digest(p) for p in a.glob('*')},'sockets':city['pieces']['FieldCross']['sockets'],'walking':walking(a,city,c)}
    if images:
        views={'eye':[[-2.9,-5.65,1.75],[0,0,.20],42.],
               'reverse':[[-2.5,5.00,1.68],[0,0,.2],42.],
               'mouth':[[.52,-3.2,.95],[0,-c.half,.11],33.],
               'deck':[[3.3,-1.8,3.5],[0,0,.30],42.]}
        proof['views']={}
        for name,v in views.items():
            for level,g in [(0,False),(0,True),(1,False),(1,True)] if name=='eye' else [(0,False),(0,True)]:
                fname=name+('-mid' if level else '')+('-grey' if g else '')+'.jpg'
                im,m=render(a,v,1200,level,g,MATS,5,18.,soiled=True,sun_direction=(.39,-.74,.88))
                im.save(out/fname,quality=89,optimize=True);proof['views'][fname]=dict(m,image=digest(out/fname))
    (out/'proof.json').write_text(json.dumps(proof,indent=2,allow_nan=False)+'\n')
    return proof
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',required=True,type=Path);p.add_argument('--images',action='store_true');a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True)
    data=plan();(a.out/'plan.json').write_text(json.dumps(data,indent=2)+'\n')
    # Distinct dimensional crossing families, represented once each.
    sizes={ (r['deckWidth'],r['waterWidth'],round(r['skew'],9)) for r in data}
    for way,w,skew in sorted(sizes):
        name=f'w{way:g}-c{w:g}-s{skew:.3f}'.replace('.','p')
        print(name,flush=True);pr=coupon(a.out/name,Crossing(way,w,skew),a.images and (way==2.8 or abs(skew)>0.1)); print(pr['streams'],flush=True)
