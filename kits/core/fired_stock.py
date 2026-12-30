"""Hollow fired stock, with a single bearing wall behind repeated socket rolls."""
from math import pi,tau,sin,cos,acos,ceil
import numpy as np
from polish import circle,cut_profile

def vessel(f,x,y,profile,bore,*,m='fired'):
    """Metre stations (height, outer radius), open ends and a continuous throat.
    Skirt and throat meet through folded annular rims. Keep both axial end
    planes for stacking. Use piece-local variation without consuming site RNG.
    """
    if (m not in ('smoked','fired') or len(profile)<2 or
        not np.isfinite([x,y,bore]).all() or not np.isfinite(profile).all()
        or bore<.02 or min(r for _,r in profile)<bore+.011
        or min(b[0]-a[0] for a,b in zip(profile,profile[1:]))<.002):
        raise ValueError('Expected increasing finite fired wall with 11 mm land')
    game=getattr(f,'profile','source')=='game'
    radius=max(r for _,r in profile)
    n=7 if f.lod else ceil(pi/acos(1-.00136/radius)) if game else circle(radius,24,m)
    lo,ro=profile[0]
    hi,ri=profile[-1]
    if getattr(f,'lean',False):
        # The outside, the rim, and a dark throat a hand deep. Nobody sees further down a pipe.
        u,v,w=f.org+f.R@[x,y,lo];p=11.2*u+3.45*v+6.32*w;ring=lambda r,z:[(x+r*cos(pi/2+j*tau/7),y+r*sin(pi/2+j*tau/7),z) for j in range(7)]
        out=[ring(r,z) for z,r in profile];down=max(lo+.01,hi-.12)
        f.loft(m,out+[ring(bore,hi)],(.53+.41*cos(p),.51+.36*sin(p)),cap=False)
        f.loft('smoked',[ring(bore,hi),ring(bore,down)],cap=False,wrap=False);f.face('smoked',ring(bore,down));return
    shape=list(profile)
    if not f.lod:
        # The return of the socket is touched more often than the buried end.
        e=min(.004,(ri-bore)*.22,(hi-profile[-2][0])*.31)
        shape[-1]=(hi-e,ri)
        shape.extend([(hi,ri-e),(hi,bore+e),(hi-e,bore)])
        if not game:shape=cut_profile(shape,m)
    else:
        shape.append((hi,bore))
    shape.append((lo,bore))
    u,v,w=f.org+f.R@[x,y,lo]
    phase=11.2*u+3.45*v+6.32*w
    shift=(.53+.41*cos(phase),.51+.36*sin(phase))
    rings=[]
    for z,r in shape:
        ring=[]
        for j in range(n):
            a=pi/2+j*tau/n
            runout=.0012*cos(3*a+phase+z)+.00067*sin(5*a-2*phase+3*z)
            rad=r+runout
            ring.append((x+rad*cos(a),y+rad*sin(a),z))
        rings.append(ring)
    # Split in the shadow under the rim, away from the broad glaze.
    k=len(rings)-2
    f.loft(m,rings[:k+1],shift,cap=False)
    f.loft(m,rings[k:]+rings[:1],shift,cap=False)

def flue(f,x,y,z):
    """Socket starts at the buried seat. Keep a 186 mm smoke path."""
    profile=[(0,.145),(.458,.116),(.471,.12),(.49,.15),(.56,.149),(.57,.144)]
    if f.lod:profile=[profile[0],profile[1],profile[3],profile[-1]]
    vessel(f,x,y,[(z+h,r) for h,r in profile],.093)

def stack(f,x,y,z,sections=5):
    """Socketed rainwater pipe. One clear throat through all couplings."""
    if not isinstance(sections,int) or sections<1:raise ValueError('Expected pipe sections')
    path=[]
    for i in range(sections):
        stations=[(0,.1),(.563,.104),(.569,.13),(.642,.13),(.65,.121)]      # a straight barrel in a plain collar
        if i+1<sections:stations.extend([(.666,.12),(.672,.114),(.675,.1)])
        else:stations.append((.68,.12))
        if getattr(f,'lean',False):stations=[(0,.1),(.563,.103),(.569,.131),(.68,.12) if i+1==sections else (.65,.128)]
        elif f.lod:stations=[stations[0],(.565,.13),(.645,.13)]+([(.68,.12)] if i+1==sections else [])
        path.extend((z+i*.68+h,r) for h,r in stations)
    vessel(f,x,y,path,.076)

def fold(f,points,*,starter=False):
    """A tapering pan course across a skew roof. Corners run counter-
    clockwise from left lip to right lip to right head to left head.
    """
    p,q,b,a=np.asarray(points,dtype=float)
    width=max(np.linalg.norm(q-p),np.linalg.norm(b-a))
    if width<.08 or min(np.linalg.norm(b-q),np.linalg.norm(a-p))<.043:
        raise ValueError('Short course')
    game=getattr(f,'profile','source')=='game'
    n=max(1,ceil(width/(3.1 if game else .97)))
    phase=(.37+.25*cos(p[2]*7+p[0]),.44+.37*sin(8*q[2]+q[1]))
    rows=[]
    for j in range(n+1):
        t=j/n
        low=(1-t)*p+t*q
        high=(1-t)*a+t*b
        h=.019+.003*sin(13*phase[0]+low[0]*4+low[1]*2.3)
        turn=.006/np.linalg.norm(high-low)
        rows.append([low-[0,0,.006],low+[0,0,h-.005],
                     low+turn*(high-low)+[0,0,h],high+[0,0,.002],high-[0,0,.013]])
    closed=starter or not game
    uv=[]
    for row in rows:
        distance=np.r_[0,np.cumsum(np.linalg.norm(np.diff(row+row[:1],axis=0),axis=1))]
        uv.append([(np.linalg.norm(u-v),d) for u,v,d in zip(row+row[:1],rows[0]+rows[0][:1],distance)])
    for left,right,p,q in zip(rows,rows[1:],uv,uv[1:]):
        # On a twisted course the underside folds the other way and comes up through the face. The game's lies on boards: it needs none.
        for i in range(3 if game else 5):
            k=(i+1)%5
            f.face('fired',[left[i],right[i],right[k],left[k]],phase,
                   [p[i],q[i],q[i+1],p[i+1]])
    if closed:
        f.face('fired',rows[0],phase)
        f.face('fired',rows[-1][::-1],phase)


def underlap(f,start,end,count,r):
    """Upper rib from one hidden bearing to another, on a continuous
    bed. Each exposed section bows over the next joint. The broad
    virtual underside is already closed off by the pan field.
    """
    if start>=end or r<.02 or count<1:raise ValueError('Invalid rolled bearing')
    n=3 if getattr(f,'lean',False) else 6
    span=(end-start)/count
    grain=((11.2*f.org[0]+f.org[2])%1,(3.66*f.org[1]-f.org[2])%1)
    prev=None
    for i in range(count+1):
        h=start+i*span
        R=r-.005*i/count
        row=[]
        for j in range(n+1):
            a=pi*j/n
            s=R+.0012*sin(a*4+5*h+grain[0]*6)
            row.append((s*cos(a),h,s*sin(a)))
        if prev:
            for j in range(n):
                u=pi*r*j/n
                v=pi*r*(j+1)/n
                f.face('smoked',[prev[j+1],prev[j],row[j],row[j+1]],grain,
                       [(v,h-span),(u,h-span),(u,h),(v,h)])
        prev=row
