"""Remnants of the causeway, including the two faces where the road fell."""
import math
import numpy as np

import bays
import bloom_ay as bloom
import roots_ay as roots
from lite.mesh import Mesh
from stock import WHITE, FLOOD, TRIM, SILT, slab, jag, unit

UP=np.array([0.,0.,1.])
OUT=np.array([0.,1.,0.])


def broken(m,g,x0,x1,z0,z1,depth,tone):
    """Split one header along an old bed. Bury its tail in the wall."""
    lo,hi=x0+.011,x1-.011
    cut=g.uniform(.025,.094,8)
    edge=np.array([[lo+cut[0],z0],[lo,z0+cut[1]],[lo,z1-cut[2]],
                   [lo+cut[3],z1],[hi-cut[4],z1],[hi,z1-cut[5]],
                   [hi,z0+cut[6]],[hi-cut[7],z0]])
    p=np.column_stack([edge[:,0],np.full(8,-.082),edge[:,1]])
    lip=p.copy()
    lip[:,1]=depth+g.uniform(-.031,.048,8)
    lip[:,2]+=g.uniform(-.018,.012,8)
    q=lip+(lip.mean(0)-lip)*g.uniform(.045,.19,(8,1))
    q[:,1]+=g.uniform(.01,.09,8)
    for j in range(8):
        k=(j+1)%8
        m.quad(FLOOD,p[j],p[k],lip[k],lip[j],col=tone*np.array([.21,.21,.76,.76]))
        m.quad(FLOOD,lip[j],lip[k],q[k],q[j],col=tone*g.uniform(.72,1.12))
    jag(m,FLOOD,q,OUT,g,.074,tone)


def breach(seed):
    """A torn square pier, topped by the surviving ledge of the carriageway."""
    m=Mesh()
    g=bays.rng(f"cut road {seed}")
    for j in range(12):
        z=-.49+j*.486
        cuts=np.r_[-2.8,np.linspace(-1.9,1.92,5)+g.uniform(-.18,.18,5)+.19*(j%2),2.8]
        for lo,hi in zip(cuts,cuts[1:]):
            mid=(lo+hi)*.5
            damp=.39+.53*np.clip(z/2.,0.,1.)
            reach=.075+.11*abs(math.sin(mid*1.9+j*.38))+.28*math.exp(-max(z,0.))
            if abs(mid+.36*j-2.)<.74:
                reach*=.41
            broken(m,g,lo,hi,z,z+.468,reach,damp*g.uniform(.63,1.14))
    for i in range(7):
        z=5.354+g.uniform(-.015,.015)
        slab(m,TRIM,-2.8+i*.8,-.16,-2.009+i*.8,g.uniform(.29,.47),z,5.547,.033,
             g.uniform(.73,.98),True,bays.band("script"))
    return m


def broken_ribs(seed):
    """Fingers of the former arch buried in the courses, torn off at the bend."""
    m=Mesh()
    g=bays.rng(f"half vault {seed}")
    for sign in (-1,1):
        for k in range(3):
            x=sign*(1.91+.263*k)
            height=2.87+.52*sign+.32*k+g.uniform(-.16,.26)
            y=.238+.08*(k==1)
            prof=[(.214,-.48,"plain"),(.223,.23,"mould"),(.157,.34,"knots"),
                  (.132,1.56,"flutes"),(.156,1.63,"mould"),(.153,1.88,"script"),
                  (.131,1.93,"mould"),(.157,height,"flutes")]
            bays.spun(m,(x,y,0.),prof,14)
            a=np.arange(14)*math.tau/14
            d=np.stack([np.cos(a),np.sin(a),0*a],1)
            stem=np.array([x,y,height])+.157*d
            ring=stem+UP*g.uniform(.065,.375,(14,1))
            for j in range(14):
                m.quad(FLOOD,stem[j-1],stem[j],ring[j],ring[j-1],col=.76)
            jag(m,FLOOD,ring,UP,g,.12)
        for k in range(4):
            pos=np.array([sign*(1.35+.129*k),.159,2.54+.19*k+.45*sign])
            bloom.folio(m,pos,pos+[-sign*.64,.14,1.11],OUT,.13,.19,.03,FLOOD,.76)
    return m


def mantle(seed):
    """Bank roots follow the fracture from the torn upper lip into the mortar."""
    m=Mesh()
    g=bays.rng(f"bank roots {seed}")
    cover=bays.m_cover(m)
    for j in range(3):
        x=-1.01+j*.95
        t=np.linspace(0.,1.,47)
        run=x+.44*np.sin(4*t+j)-.27*np.cos(8*t+seed)+.09*np.sin(22*t)
        y=.227+.196*np.exp(-t*27)+.095*np.sin(t*12+j)
        p=np.stack([run,y,5.484-(3.18+j*.84)*t],1)
        p[0,1]=.068
        p[-1,1]=-.018
        roots._root(cover,p,.089*(1.-.88*t),7,j,1.07)
        for k in (2,7,17,23,33):
            tip=p[k]+[g.uniform(-.56,.56),-.18,-g.uniform(.48,1.16)]
            a=np.linspace(0.,1.,10)
            q=p[k]+a[:,None]*(tip-p[k])+np.sin(a*math.pi)[:,None]*[.091,.15,.02]
            roots._root(cover,q,.036*(1.-.91*a),5,k,.96)
            roots._ivy(m,g,q[4],OUT,.217,.46)
        roots._canopy(cover,g,p[2],.47)
    return m


def fit(P,base):
    import arches_ay as A
    # The same masonry returns around the backs of the inhabited spans.
    for x in (-12.6,-6.3,0.,6.3,12.6):
        P.put("AyRoadBand",A.arch,x,2.8,base,math.pi)
    for x in (-15.75,-9.45,-3.15,3.15,9.45,15.75):
        P.put("AyRoadPier",A.pier,x,2.8,base,math.pi)
    for x in (-12.6,12.6):
        P.put("AyRoadSoffit",lambda:soffit(7),x,0.,base)
    for side in (-1,1):
        for name,make in (("StairBed",retaining),("String",stringer),("WallFig",wall_vine)):
            # In the local frame +x runs uphill. Mirror the east face
            # about the bed plane, keeping the winding and normals.
            def side_piece(side=side,make=make):
                m=make(side)
                if side<0:
                    # At the dogleg by the market path the retaining wall
                    # has only a hand's breadth clear of a traveller.
                    for rows in m.parts.values():
                        for p,_,_,n in rows:
                            t=np.clip((p[...,0]+7.0)/1.45,0.,1.)
                            factor=.29+.71*t*t*(3.-2.*t)
                            n[...,0]-=p[...,1]*n[...,1]*(.71*6/1.45)*t*(1-t)/factor
                            p[...,1]*=factor
                            n[...,1]/=factor
                            n/=np.linalg.norm(n,axis=2,keepdims=True)
                if side==1:
                    for rows in m.parts.values():
                        for p,uv,c,n in rows:
                            p[:,:,1]*=-1
                            n[:,:,1]*=-1
                            for a in (p,uv,c,n):
                                a[:]=a[:,::-1].copy()
                return m
            P.put(f"AyRoad{name}{side+1}",side_piece,11.68+side*1.124,-2.8,base-.28,math.pi/2)
    for sign in (-1,1):
        for name,make in (("Breach",breach),("Remnant",broken_ribs),("Mantle",mantle)):
            P.put(f"AyRoad{name}{sign+1}",lambda:make(sign),sign*15.75,0.,base,-sign*math.pi/2)


def retaining(seed):
    """The loft steps are built on an old causeway ramp. Along each
    side short courses of reused stone diminish towards the bottom."""
    m=Mesh()
    g=bays.rng(f"side courses {seed}")
    step=5.83/32
    run=9.25/32
    for j in range(11):
        low=j*3*step-.025
        high=min((j+1)*3*step,5.83)-.042
        x=-9.25+3*j*run
        while x<-.25:
            length=g.uniform(.82,1.44)
            end=min(0.,x+length)
            if end>-.38:
                end=0.
            # The first two treads in a group stay exposed.
            start=x
            if x==-9.25+3*j*run:
                start+=run*(1 if j==10 else 2)
            if end-start>.22:
                wet=.51+.31*min(1.,low/1.6)
                broken(m,g,start,end,low,high,g.uniform(.052,.107),wet*g.uniform(.72,1.11))
            x=end
    return m


def stringer(seed):
    """A water-knot band rises just below the projecting parapet.
    Hanging stems pick up the dark joints at the foot of each scupper."""
    m=Mesh()
    g=bays.rng(f"slope knots {seed}")
    t=np.linspace(0,1,33)
    p=np.stack([-9.25+9.25*t,0*t+.204,.018+5.83*t],1)
    # Pitch each strip along the flag joints and return into the wall.
    top=p-.085*UP
    low=p-.351*UP
    v0,v1=bays.band("knots")
    uv=np.stack(np.meshgrid(t*4.5,[v0,v1]),2)
    m.grid(TRIM,np.stack([low,top]),uv,.72,back=True)
    for line in (top,low):
        bloom.bead(m,line,.054,FLOOD,OUT,.82,n=8)
        m.grid(FLOOD,np.stack([line-.262*OUT,line]),
               np.stack(np.meshgrid(t*2.8,[0.,.065]),2),.68,back=line is top)
    for j in range(4,32,4):
        mid=p[j]-.216*UP
        for hand in (-1,1):
            bloom.folio(m,mid,mid+[.15*hand,0.,-.35+.09*hand],OUT,.07,.086,.0,FLOOD,.8,n=5)
        base=mid-.098*OUT-.185*UP
        roots._ivy(m,g,base,OUT,.29,.59)
    return m


def wall_vine(seed):
    """A woody climber branches up a warm wall, gripping the stringer."""
    m=Mesh()
    cover=bays.m_cover(m)
    g=bays.rng(f"house fig {seed}")
    for i in range(3):
        u=np.linspace(0.,1.,37)
        x=-1.66-i*1.53+.59*np.sin(5*u+i)+.17*np.sin(13*u+seed)
        z=(5.83+.63*x-.11)*u-.09*(1-u)
        y=.164+.043*np.sin(11*u+seed+i)
        p=np.stack([x,y,z],1)
        p[-1,1]=.0
        roots._root(cover,p,.082*(1.-.81*u),7,i,1.1)
        for k in (4,11,17,26,33):
            t=np.linspace(0.,1.,11)
            d=(-1)**k
            q=p[k]+t[:,None]*[d*g.uniform(.39,.82),-.14,g.uniform(-.46,.21)]
            q+=np.sin(t*math.pi)[:,None]*[.07,.18,.14]
            roots._root(cover,q,.033*(1.-.88*t),5,i,.97)
            roots._ivy(m,g,q[4],OUT,g.uniform(.22,.36),.45)
        roots._canopy(cover,g,p[3],.502)
    return m


def soffit(seed):
    """Voussoirs across the underside. Deep joints mark the successive
    extension of the bridge. The bed behind them is the continuous vault."""
    m=Mesh()
    g=bays.rng(f"underside {seed}")
    o=bays.bone(5.2,5.8,h=-1.2)
    edge=np.vstack((o[1:],o[0]))
    line=np.stack([edge[:,0],np.zeros(len(edge)),edge[:,1]],1)
    inward=unit(np.cross(np.gradient(line,axis=0),OUT))
    length=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(line,axis=0),axis=1))]
    for j in range(18):
        a,b=line[j:j+2]
        n,r=inward[j:j+2]
        ends=np.r_[-2.8,np.linspace(-2.,2.,5)+g.uniform(-.16,.16,5),2.8]
        for lo,hi in zip(ends,ends[1:]):
            # An eased rim on each block. Project on the tangent plane
            # of the stone so the pores stay round at the spring.
            thick=g.uniform(.029,.066)
            last=None
            for trim,h in ((.005,-.018),(.009,thick-.017),(.032,thick)):
                start=a+trim*unit(b-a)+n*h
                end=b-trim*unit(b-a)+r*h
                ring=np.array([start+OUT*(lo+trim),end+OUT*(lo+trim),
                               end+OUT*(hi-trim),start+OUT*(hi-trim)])
                if last is not None:
                    for i in range(4):
                        m.quad(FLOOD,last[i-1],last[i],ring[i],ring[i-1],col=.46)
                last=ring
            m.quad(FLOOD,*ring,col=g.uniform(.42,.77))
    for y in (-2.46,-.11,2.42):
        spine=line+y*OUT+.091*inward
        for hand in (-1,1):
            bloom.bead(m,spine+.126*hand*OUT,.052,WHITE,OUT,.72,n=7)
        band=np.stack([spine-.12*OUT,spine+.12*OUT])
        uv=np.stack(np.meshgrid(length/2.81,bays.band("script")),2)
        m.grid(TRIM,band,uv,.77)
    return m
