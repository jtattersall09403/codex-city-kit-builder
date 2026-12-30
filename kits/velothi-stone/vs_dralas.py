"""Dralas Tomb. The wave on the founder’s stone repeats above the six households."""
import math
import numpy as np
import vs_island as I
import vs_made as M
import vs_mound as D
import vs_relief as relief
from vs_stock import Mesh, Face, Z, WALL, TRIM, METAL, BRZ, block, craft, egg, rand, row, tube, unit


def _swell(m, a, b, height, gauge):
    """Three bronze wave crests set into the green field."""
    t = np.linspace(0.,1.,10)[:,None]
    for i in range(3):
        crest = (.44+.09*i)*np.sin(math.pi*t)+.17*i
        tube(m,METAL,a+(b-a)*t+Z*height*crest,gauge,5,1.54)


def frieze():
    m=D.cornice()
    R=rand("salt wind")
    for i in range(-2,3):
        x=i*.543
        craft.member(m,(x-.27,-.168,-.19),(x+.27,-.168,-.19),.066,.211,
                     BRZ,"plate",arris=.009,col=(.64,.96,.9))
        a=np.array([x-.25,-.204,-.267])
        _swell(m,a,a+[.50,0,0],.163,.01)
        for s in (-1,1):
            craft.turned(m,(x+s*.21,-.199,-.127),I.FRONT,
                         [(0,.025),(.017,.021),(.024,.008)],BRZ,"strap",7,1.38)
        for z in (-.337,-.09):
            block(m,(x,-.154,z),(.538,.144,.058),R,col=1.21,solid=False)
    return m


def tablet(i,h):
    w=.45 if i==3 else .356
    m=M.tablet(w,h,.04,40+i)
    f=Face((-w/2,0,-.2),(w/2,0,-.2),(-w/2,.04,h),(w/2,.04,h))
    o=egg(w/2,.19,w-.064,h-.065,foot=.96,n=8)
    tube(m,TRIM,f.at(o[:,0],o[:,1],.013),.018,6,1.32)
    size=.45*w
    z=h+.115-size
    relief.fan(m,f,w/2,z,.033,size,7,.98)
    craft.turned(m,f.at(w/2,z,.005),f.out,
                 [(0,.032),(.028,.031),(.041,.014)],BRZ,"strap",10,1.44)
    return m


def shrine(seed):
    """Two little cast memorials fixed behind the beaker, opposite the held urn."""
    m=I.tier(seed)
    side=1 if seed<4 else -1
    q=Mesh()
    I._urn_relief(q,side*.34,.68+.062*(seed%4),.19,seed)
    I._urn_relief(q,side*.771,.41+.061*(seed%3),.141,seed+1)
    m.add(q,(0,0,-1.179))
    for z,d,h in ((.051,.33,.099),(.127,.284,.061),(1.31,.275,.052)):
        craft.member(m,(-1.195,-.009,z),(1.195,-.009,z),d,h,M.STONE,"rib",arris=.013)
    m.solid((0,-.077,.14),(2.22,.133,.28))
    m.solid((0,-.077,1.376),(2.22,.133,.168))
    return m


def mount(case):
    m=Mesh()
    # The woven travelling case fills its cage. The small local stone
    # vessels take narrower hoops and a lower socket below the lid.
    scale={None:(1,1,1),"48":(.61,.71,.73),"49":(.56,.65,.905)}
    m.add(I.urn_mount(True),scale=scale[case])
    return m


def altar():
    """Octagonal altar. A broken arris below a level top for the passage papers."""
    m,R=Mesh(),rand("seven crossings")

    def rim(x,y,z,cut):
        return np.array([(-x+cut,-y,z),(x-cut,-y,z),(x,-y+cut,z),(x,y-cut,z),
                         (x-cut,y,z),(-x+cut,y,z),(-x,y-cut,z),(-x,-y+cut,z)])

    def course(x,y,z,h,cut,tint):
        lo=rim(x-.017,y-.017,z,cut)
        hi=rim(x-.029,y-.029,z+h,cut)
        # Knocked corners and nicks occur on the lower bevel, never on the bed.
        for i in range(8):
            j=(i+1)%8
            n=max(5,round(math.dist(lo[i],lo[j])/.043))
            t=np.linspace(0,1,n)[:,None]
            bottom=lo[i]+(lo[j]-lo[i])*t
            top=hi[i]+(hi[j]-hi[i])*t
            jitter=np.array([R.uniform(-.014,.014) for k in t])[:,None]
            jitter[[0,-1]]=0
            edge=rim(x,y,z+.031,cut)
            a=edge[i]+(edge[j]-edge[i])*t
            normal=unit(np.cross(lo[j]-lo[i],Z))
            p=np.stack([bottom,a+jitter*(normal+Z),a+Z*(h-.058)+jitter*(normal-Z),top])
            uv=np.stack(np.broadcast_arrays(t.T*math.dist(lo[i],lo[j])*.5,
                        row("plain",np.array([.96,.78,.26,.06]))[:,None]),-1)
            m.grid(TRIM,p,uv,tint)
        m.poly(TRIM,lo[::-1],None,.49)
        m.poly(WALL,hi,None,tint)
        m.solid((0,0,z+h/2),(2*x,2*y,h))

    course(1.386,.668,0,.141,.229,1.06)
    course(1.318,.608,.127,.066,.219,1.28)
    course(1.366,.646,.515,.071,.205,1.17)
    course(1.38,.66,.572,.138,.131,1.36)
    P=rim(1.29,.571,.173,.217)
    for i,a in enumerate(P):
        b=P[(i+1)%8]
        n=unit(np.cross(b-a,Z))
        m.quad(TRIM,a,b,b+Z*.36,a+Z*.36,None,.72)
        count=3 if i in (0,4) else 1
        for j in range(count):
            left=a+(b-a)*j/count
            right=a+(b-a)*(j+1)/count
            u=unit(right-left)
            c=left+n*.009+Z*.179
            d=right+n*.009+Z*.179
            craft.member(m,c,d,.038,.314,BRZ,"plate",arris=.014,col=(.68,.92,.9))
            _swell(m,left+u*.042+n*.032+Z*.053,right-u*.042+n*.032+Z*.053,.246,.017)
            block(m,left+n*.021,(.072,.067,.352),R,yaw=math.atan2(u[1],u[0]),solid=False)
    m.solid((0,0,.35),(2.58,1.142,.36))
    return m
