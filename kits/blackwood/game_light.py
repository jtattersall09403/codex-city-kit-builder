"""Game cuts of the lamp stock. Keep silhouette, major rolls and open guards.
Build directly to a triangle budget. No new materials or baked atlases.
"""
from math import pi, tau, sin, cos, hypot
import numpy as np

def fold(f,m,profile,n=6,phase=0):
    """Fixed samples per folded edge or circular sweep. Preserve the actual number of folds."""
    ring=[(cos(tau*j/n+phase),sin(tau*j/n+phase)) for j in range(n)]
    f.loft(m,[[(r*x,r*y,z) for x,y in ring] for z,r in profile])

def bar(f,m,p,q,w,d=None,n=4):
    z=np.array(q)-p
    h=np.linalg.norm(z)
    z=z/h
    x=np.cross([0,1,0] if abs(z[1])<.95 else [1,0,0],z)
    x/=np.linalg.norm(x)
    with f.at(*p,axes=np.stack([x,np.cross(z,x),z],1)):
        if n>4:
            fold(f,m,[(0,w*.5),(h,w*.5)],n)
        else:
            a,b=w*.5,(d or w)*.5
            f.loft(m,[[(-a,-b,t),(a,-b,t),(a,b,t),(-a,b,t)] for t in (0,h)])

def mount(f):
    f.socket('wall',0,0,0)
    bar(f,'iron',(0,-.049,-.5655),(0,-.049,.2155),.132,.178)
    bar(f,'iron',(0,.033,0),(0,-1.116,0),.068,.075)
    bar(f,'iron',(0,-.115,-.471),(0,-.67,-.017),.045,.043)
    bar(f,'bronze',(0,-1.081,0),(0,-1.185,0),.111,n=6 if f.lod else 8)
    if f.lod:return
    for z in (.102,-.208,-.474):
        bar(f,'bronze',(0,-.13,z),(0,-.164,z),.062,n=6)
    # Swage two continuous scrolls. No overlapping cuboids or internal caps.
    for y,z,r in [(-.317,-.161,.166),(-.668,-.137,.124)]:
        rows=[]
        for a in np.linspace(0,2.49*pi,15 if f.lean else 18):
            rows.append([(x,y+(r-.012*a+t)*sin(a),z+(r-.012*a+t)*cos(a)) for x,t in
                        (((-.012,-.012),(0.,.014),(.012,-.012)) if f.lean else ((-.012,-.012),(-.012,.012),(.012,.012),(.012,-.012)))])
        f.loft('iron',rows)

def _eye(f,top):
    r=(top-.316+.011)*.5
    n,segs=(8,3) if f.lod else (7,3) if f.lean else (16,5)
    rows=[]
    for j in range(n):
        a=tau*j/n
        rows.append([((r+.011*cos(t))*cos(a),-.011*sin(t),.316+r+(r+.011*cos(t))*sin(a))
                     for t in (tau*i/segs for i in range(segs))])
    f.loft('iron',[r[::-1] for r in rows+rows[:1]],cap=False)

def screens(f,z,r,Z,R,n):
    """Only the outer surface can be seen through an opaque oil lamp."""
    c,s=cos(pi/n),sin(pi/n)
    for i in range(n):
        with f.at(a=tau*(i+.5)/n):
            p=[(c*r,-s*r+.005,z),(c*r,s*r-.005,z),(c*R,s*R-.005,Z),(c*R,-s*R+.005,Z)]
            shift=((.173*i+.381)%1,(.839*i+.197)%1)
            if f.lod:f.face('amber',p,shift,[(x[1],x[2]-z) for x in p])
            else:
                mid=(c*(r+R)/2+.00198+.00084*cos(i*4.3),0,(z+Z)/2)
                for a,b in zip(p[-1:]+p[:-1],p):
                    tri=[a,b,mid]
                    f.face('amber',tri,shift,[(x[1],x[2]-z) for x in tri])

def _button(f,x,z,r,*,n=7):
    """Hammered guard pin. X is the tip, rear in the metal flange."""
    rim=[(r*cos(tau*i/n+.17),r*sin(tau*i/n+.17))for i in range(n)]
    rows=[[(x-l,y*s,z+h*s)for y,h in rim]for l,s in ((.01,1.),(.0017,.94))]
    f.loft('bronze',rows,cap=False)
    for i,(u,v) in enumerate(rim):
        a,b=rows[1][i-1],rows[1][i]
        f.face('bronze',[a,b,(x,.00053,z)],(.263,.379),[rim[i-1],(u,v),(.00053,0)])

def _stile(f):
    """Paired bends in the forward face of the folded case."""
    profile=[(-.013,-.0145),(.009,-.0145),(.013,-.0105),(.013,.0105),(.009,.0145),(-.013,.0145)]
    f.loft('iron',[[(r+x,y,z)for x,y in profile]for z,r in ((-.161,.132),(.157,.157))])

def lantern(f,wall,eye):
    if not wall:
        bar(f,'iron',(0,0,.405),(0,0,.604),.038,n=5)
        if not f.lod:bar(f,'bronze',(0,-.032,.425),(0,.032,.425),.041,n=6)
        eye=.443
    _eye(f,eye)
    if f.lod:
        fold(f,'iron',[(-.217,.13),(-.192,.164),(-.147,.155)])
        fold(f,'iron',[(.143,.177),(.207,.218),(.291,.068),(.344,.051)])
        fold(f,'bronze',[(-.302,.022),(-.29,.031),(-.27,.026),(-.26,.049),(-.25,.042),(-.24,.071),(-.211,.059)],6)
    elif f.lean:
        # The hood, the cup, the drip and the pan below: every shape that shows against the light, none of the pins, seams and small stays.
        fold(f,'iron',[(-.219,.138),(-.186,.166),(-.147,.149)])
        fold(f,'iron',[(.143,.176),(.206,.218),(.248,.123),(.3,.06),(.343,.045)])
        fold(f,'bronze',[(-.302,.019),(-.29,.032),(-.262,.034),(-.24,.073),(-.215,.072)],6)
        fold(f,'bronze',[(.329,.05),(.336,.076),(.345,.043)],6)
        f.loft('bronze',[[(x*r,y*r,z) for x,y in ((cos(tau*j/6),sin(tau*j/6)) for j in range(6))] for z,r in ((.139,.163),(.184,.216))],cap=False)
    else:
        fold(f,'iron',[(-.219,.138),(-.214,.154),(-.202,.154),(-.19,.165),(-.179,.165),(-.173,.153),(-.147,.149)])
        fold(f,'bronze',[(-.176,.156),(-.165,.156)])
        fold(f,'iron',[(.143,.176),(.171,.181),(.192,.218),(.206,.218),(.211,.195),
                      (.248,.123),(.28,.082),(.299,.069),(.3,.049),(.339,.046)])
        from light_stock import reflector
        reflector(f)
        fold(f,'iron',[(.333,.074),(.341,.073),(.345,.043)],10)
        fold(f,'iron',[(-.297,.022),(-.27,.026),(-.263,.049),(-.256,.049),
                       (-.253,.042),(-.247,.042),(-.24,.071),(-.229,.071),(-.215,.072)],12)
        fold(f,'bronze',[(-.302,.019),(-.296,.032),(-.29,.032),(-.285,.021)],12)
        fold(f,'bronze',[(-.242,.066),(-.239,.073),(-.235,.074),(-.233,.069)],12)
        fold(f,'iron',[(-.228,.09),(-.222,.106),(-.215,.108)],16)
        for i in range(12):
            with f.at(a=tau*i/12):
                # Both ends hidden in solid folds of the hood.
                f.loft('bronze',[[(.058+x,y,z) for x,y in ((-.0045,-.0045),(.0045,-.0045),
                                  (.0045,.0045),(-.0045,.0045))] for z in (.291,.338)],cap=False)
    screens(f,-.161,.131,.157,.156,6)
    for i in range(6):
        with f.at(a=i*pi/3):
            if f.lean:
                # The front of the stay and its two sides: the back is on the glass, the ends are in the hood and the cup.
                a,b=[[(r+x,y,z) for x,y in ((-.013,-.0145),(.013,-.0145),(.013,.0145),(-.013,.0145))] for r,z in ((.132,-.161),(.157,.157))]
                for j in range(3):f.face('iron',[a[j],a[j+1],b[j+1],b[j]])
            elif f.lod:bar(f,'iron',(.132,0,-.161),(.157,0,.157),.026,.029)
            else:_stile(f)
            if f.lod or f.lean:continue
            for z,x in ((-.13,.135),(.126,.155)):
                _button(f,x+.018,z,.0073)
            # A narrow continuous fold along the cap seam.
            pts=[(.212,.206),(.19,.211),(.12,.248),(.078,.28),(.066,.298)]
            f.loft('bronze',[[(x+d,side,z+height) for d,side,height in
                   ((.004,-.004,.004),(.004,.004,.004),(-.004,.004,-.004),(-.004,-.004,-.004))]
                   for x,z in pts])
        if not f.lod and not f.lean:
            with f.at(a=(i+.5)*pi/3):
                for side in (-1,1):bar(f,'iron',(.118,0,-.154),(.121,side*.067,-.096),.01)
    f.socket('light',0,0,0)

def four_light(f):
    for m,w,h,z in [('bronze',.467,.053,1.149),('iron',.402,.106,1.202),('iron',.444,.057,1.663)]:
        bar(f,m,(0,0,z-h*.5),(0,0,z+h*.5),w)
    with f.at(a=pi/4):
        screens(f,1.245,.229,1.647,.229,4)
        if not f.lod:
            from light_stock import reflector
            reflector(f,4)
        fold(f,'iron',[(1.685,.325),(1.724,.342),(1.887,.099),(1.91,.067)] if f.lod else
             [(1.685,.315),(1.709,.344),(1.724,.344),(1.745,.281),(1.815,.177),(1.879,.101),(1.91,.067)],4)
    for i in range(4):
        with f.at(a=i*pi/2):
            bar(f,'iron',(.171,-.17,1.22),(.171,-.17,1.674),.039)
            if not f.lod:
                for d in (-1,1):
                    y=-.17-d*.0048
                    bar(f,'iron',(-.158,y,1.446+d*.197),(.158,y,1.446-d*.197),.021,.019)
                bar(f,'bronze',(0,-.177,1.446),(0,-.194,1.446),.035,n=6)
    fold(f,'bronze',[(1.872,.041),(1.932,.073),(1.987,.046),(2.018,.023)],6 if f.lod else 10)
    f.socket('light',0,0,1.445)
