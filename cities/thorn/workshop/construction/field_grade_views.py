"""Detached grade coupon camera replay; sloping ditch joins on both mouths."""
from pathlib import Path
from functools import partial
import argparse,json
import numpy as np
from math import cos
from field_culvert import prism,hull
from field_culvert_grade import graded_prism,graded_crossing
import field_grade_review as review
from cistern_probe import digest,triangles,scene,hits
import roomkit,roomcheck,thorn_water
from thorn_lens import render
MATS=Path('work/Thorn/materials')
def context(f,g):
    c=g.crossing;R,H,w=c.span,c.half,c.water/2
    # Use exact flat paths beside the deck; isolated graded ditch continuation.
    L=H+4.2
    grade=lambda z:lambda y:z+g.water(y)
    p=lambda mat,x,X,y,Y,z,Z,b=0:graded_prism(f,g,mat,x,X,y,Y,grade(z),grade(Z),b)
    for s in (-1,1):
        x,X=sorted((s*R,s*5.7));prism(f,c,'earth',x,X,-H,H,-.25,.45)
        hull(f,c,x,X,-H,H,-.25,.45)
        for d in (-1,1):
            a,A=sorted((d*H,d*L))
            x,X=sorted((s*(w+.30),s*5.7))
            p('earth',x,X,a,A,-.32,.02)
            x,X=sorted((s*w,s*(w+.30)))
            p('splash',x,X,a,A,-.22,.025,.006)
            n=max(1,round((A-a)/.48))
            for b,B in zip(np.linspace(a,A,n+1)[:-1],np.linspace(a,A,n+1)[1:]):
                p('patina',x,X,b+.003,B-.003,.015,.065,.008)
            x,X=sorted((s*R,s*5.7))
            def section(x):
                y=d*(H+.72);Y=y+c.k*x
                return [c.pos(x,d*H,-.25),c.pos(x,d*H,.45),
                        c.pos(x,y,g.water(Y)+.02),c.pos(x,y,g.water(Y)-.25)]
            f.loft('earth',[section(x),section(X)],wrap=False)
    for d in (-1,1):
        a,A=sorted((d*H,d*L))
        p('wet',-w,w,a,A,-.30,-.20)
        # Native/near oblique butt edges can leave precision cracks exactly
        # along the join. A bonded recessed sleeve carries both edges without
        # coincident top faces or a raised lip in the nominal invert.
        if abs(c.k)>1e-9:
            a,A=sorted((d*(H-.025),d*(H+.025)))
            p('wet',-w,w,a,A,-.29,-.205)
def join_check(a,m,g):
    c=g.crossing;H,w=c.half,c.water/2
    q={}
    for l in (0,1):
        S,keep=scene(triangles(a,m,l));counts=0;errors=[]
        for sign in (-1,1):
            X,Y=np.meshgrid(np.linspace(-w+.02,w-.02,31),
                           sign*(H+np.linspace(-.12,.12,97)))
            Y=Y.ravel()+c.k*X.ravel()
            p=np.c_[X.ravel(),Y,g.water(Y)+.03]
            h=hits(S,p,[0,0,-1]);e=float(abs(h-.23).max())
            assert np.isfinite(h).all() and e<.008,(l,sign,e)
            counts+=len(h);errors.append(e)
        q[str(l)]=dict(samples=counts,maxError=max(errors))
    return q

def coupon(out,g,primary):
    c=g.crossing
    lib={'FieldCrossGrade':partial(graded_crossing,g=g),'GradeContext':partial(context,g=g),'Saltrice':thorn_water._rice}
    rows=[['FieldCrossGrade',0,0,0,0,'Farm crossing',1,1,1],['GradeContext',0,0,0,0,'Approach',1,1,1]]
    # Existing rice stock for context only. Separate vegetation work elsewhere.
    for s in (-1,1):
        for d in (-1,1):
            x,y,_=c.pos(s*3.26,d*(c.half+2.62),0)
            rows.append(['Saltrice',x,y,g.water(y)+.02,0,'Saltrice',1,1,1])
    root=out/'build';a=root/'atlas'
    if (a/'city.json').exists():
        m=roomkit.read(a/'city.json');counts=[sum(n//3 for row in m['layout'] for _,_,n in m['pieces'][row[0]][str(l)]) for l in (0,1)]
    else:m,counts=roomkit.bake(root,lib,rows,roomkit.read(MATS/'index.json'),interior=False)
    views={'mouth':[[.52,-3.2,.95],[0,-c.half,.11],33.],
           'reverse':[[.52,3.20,.95],[0,c.half,.11],33.],
           'eye':[[-2.9,-5.65,1.75],[0,0,.20],42.],
           'deck':[[3.3,-1.8,3.5],[0,0,.30],42.]}
    receipts={}
    for name,v in views.items():
        if not primary and name not in ('mouth','reverse','eye'):continue
        for l,grey in ((0,False),(0,True),(1,False),(1,True)) if name=='mouth' else ((0,False),(0,True)):
            image=name+('-mid' if l else '')+('-grey' if grey else '')+'.jpg'
            im,r=render(a,v,1200,l,grey,MATS,5,18.,soiled=True,sun_direction=(.39,-.74,.88))
            im.save(out/image,quality=91,optimize=True);receipts[image]=dict(r,image=digest(out/image))
    (out/'views.json').write_text(json.dumps(dict(views=receipts,counts=counts,waterEnvelope=g.envelope()),indent=2,allow_nan=False)+'\n')
    # Read source walking sweeps on both bank approaches and deck.
    walking=review.old.walking(a,m,c)
    (out/'views.json').write_text(json.dumps(dict(views=receipts,counts=counts,walking=walking,join=join_check(a,m,g),waterEnvelope=g.envelope()),indent=2,allow_nan=False)+'\n')
    print(out,counts,flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--out',required=True,type=Path);p.add_argument('--plan',required=True,type=Path);p.add_argument('--native',required=True,type=Path)
    p.add_argument('--only',choices=('wide','steep','skew'));a=p.parse_args();data=review.gradefit(json.loads(a.plan.read_text()),json.loads(a.native.read_text()))
    for i,n in [(8,'wide'),(0,'steep'),(9,'skew')]:
        if a.only and a.only!=n:continue
        coupon(a.out/n,data[i][-1],i==8)
