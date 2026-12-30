"""Upright stone with two exposed returns. The rear edge keys into masonry."""
from math import pi,cos,sin,ceil,dist
import numpy as np

def stone(f,m,x,y,z,w,d,h,b,*,exposed=False):
    """Match Fabric.box stock with a finite run of keyed vertical stones.

    The exposed face is local -Y. A tall post is made in lifts of about
    1.8 m or less. Call only on non-collision trim in front of a wall.
    Unsupported materials, source and distant profiles keep their standard
    box operator, including any existing exposed course treatment.
    """
    if (f.lod or getattr(f,'profile','source')!='game' or
        m not in ('freestone','ivory','basalt') or
        min(w,d)<.15 or h<.34 or h>4 or not .006<=b<=.016):
        return f.box(m,x,y,z,w,d,h,b,exposed=exposed)
    shift=(f.r.random(),f.r.random())
    if getattr(f,'lean',False):
        e=.016;a,c=w/2,d/2;ring=[(x-a,y-c+e),(x-a+e,y-c),(x+a-e,y-c),(x+a,y-c+e),(x+a,y+c),(x-a,y+c)]
        if not f.around:
            # Set in a wall: its front, its two knocked edges and its two returns. The back and the beds are in the masonry.
            u=0.;run=[ring[5],*ring[:5]]
            for p,q in zip(run,run[1:]):
                v=u+dist(p,q);f.face(m,[(*p,z-h/2),(*q,z-h/2),(*q,z+h/2),(*p,z+h/2)],shift,[(u,-h/2),(v,-h/2),(v,h/2),(u,h/2)]);u=v
            return
        return f.loft(m,[[(*p,t) for p in ring] for t in (z-h/2,z+h/2)],shift)
    count=ceil(h/1.88)
    previous=z-.5*h
    for i in range(count):
        # Give the two seats a concealed 1.5 mm overlap. The arrises of
        # adjoining courses recede to expose a shallow bedding joint.
        end=z-.5*h+h*(i+1)/count
        if i+1<count:end+=.107*sin(19.4*shift[0]+i)+.034*cos(16.5*shift[1])
        _cut(f,m,x,y,(previous+end)*.5,w,d,end-previous,b,shift,2.87*i)
        previous=end-.0015

def _cut(f,m,x,y,z,w,d,h,b,shift,offset):
    y0,z0=y-d*.5,z-h*.5
    phase=shift[0]*11+shift[1]*23+offset
    radius=1.32*b
    allowance=.92*b
    def emit(rows):
        f.face(m,[r[0] for r in rows],shift,uv=[r[1] for r in rows])
    def point(a,q,t,u):
        return (x+a,y0+q,z0+t),(u,t+z0)
    # Side lengths are measured along the section from the centre of
    # the face. One narrow worn edge retains the same grain as its face.
    marks=[]
    rings=[]
    # One short runout follows a chisel blow between the longer cuts.
    shoulder=.404+.08*sin(phase)
    stop=shoulder+max(.138+.032*cos(phase),.069/h)
    for station,fraction in enumerate((0.,shoulder,stop,1.)):
        end=station in (0,3)
        t=allowance+(h-2*allowance)*fraction
        ring=[]
        for sign in (-1,1):
            p=phase+sign*1.641
            stroke=sin(14*t+p)
            cut=(.54*sin(9.47*t+p)+.46*cos(23.74*t-p))
            flake=max(0.,(sin(16*t-2*p)+.49*sin(36*t+p)-.49)) if not end else 0.
            if not end:
                edge=(sign==1)==(sin(phase)>.0)
                blow=(station==1)==(cos(phase)>.0)
                if blow:flake+= (.88+.21*cut if edge else .43)
                else:flake*=.15
            flake=min(1.33,flake)
            front=.5+.48*cos(phase+sign)
            wear=radius*(.84+.20*stroke+.18*cut+.66*flake)
            bevel=.5+.40*cos(phase+sign*1.93)
            # The transverse slope is shallower on a bruised face.
            angle0=pi*.25+.16*sin(phase+t*7.19+sign)+.19*(bevel-.5)*flake
            face=.00035+(.0016+.0011*cut+(.001+.008*front)*flake if not end else 0.)
            side=.00024+(.0013-.00111*stroke+(.008-.007*front)*flake if not end else 0.)
            pts=[]
            for j,angle in enumerate((0.,angle0,pi*.5)):
                a=w*.5-side-wear*(1-sin(angle))
                q=face+wear*(1-cos(angle))
                u=(a if not j else u+dist((a,q),prev))
                prev=(a,q)
                pts.append(point(sign*a,q,t,sign*u))
                turn=angle+(.009+.011*stroke+.021*flake)*(1-j)+(.115*cut+.106*flake*(1.-2.*front))*(j==1)
                rake=0. if end else .076*sin(6*t+p)+.12*flake*(2*bevel-1)
                marks.append((pts[-1][0],(sign*sin(turn),-cos(turn),rake)))
            ring.extend(pts[::sign])
        rings.append(ring)
    for lo,hi in zip(rings,rings[1:]):
        for i in range(5):
            emit((lo[i],lo[i+1],hi[i+1],hi[i]))
    # Leave the rear edge and the mortar beds square. A tall stone
    # has a middle station at the back to support the side chart.
    ends=[]
    for t,sign,ring in ((0,-1,rings[0]),(h,1,rings[-1])):
        pad=[point(s*(w*.5-1.18*b),allowance,t,s*(w*.5-1.18*b)) for s in (-1,1)]
        heel=[point(s*w*.5,d,t,s*(w*.5+d-.42*radius)) for s in (-1,1)]
        ends.append((pad,heel))
        f.face(m,[p[0] for p in (pad+heel[::-1])[::sign]],shift)
        # A separate eased bed meets each corner of the pad.
        for i in range(5):
            sides=[ring[i],ring[i+1]]
            if i==2:sides+=pad[::-1]
            else:sides+=[pad[int(i>2)]]
            f.face(m,[r[0] for r in sides[::sign]],shift)
    backs=[ends[0][1]]
    if h>=.95:
        t=rings[2][0][0][2]-z0
        backs.append([point(s*w*.5,d,t,s*(w*.5+d-.42*radius)) for s in (-1,1)])
    backs.append(ends[1][1])
    for lo,hi in zip(backs,backs[1:]):
        f.face(m,[r[0] for r in (lo[1],lo[0],hi[0],hi[1])],shift)
    for j,sign in enumerate((-1,1)):
        a=[ends[0][0][j]]+[ring[-j] for ring in rings]+[ends[1][0][j]]
        rear=[r[j] for r in backs]
        k=0
        for lo,hi in zip(a,a[1:]):
            while k+1<len(rear) and (rear[k][0][2]+rear[k+1][0][2])*.5<(lo[0][2]+hi[0][2])*.5:
                emit([lo,rear[k],rear[k+1]][::sign])
                k+=1
            if lo is a[0] or hi is a[-1]:
                f.face(m,[lo[0],rear[k][0],hi[0]][::sign],shift)
            else:emit([lo,rear[k],hi][::sign])
    _normals(f,m,marks)

def _normals(f,m,marks):
    # Retain hard horizontal bedding cuts. Carry the transverse sweep
    # over vertical faces. Keep the vertical slope of the dressed stock.
    if not hasattr(f,'upright_marks'):
        groups=f.upright_marks={}
        def guide(mat,before,v):
            if mat not in groups:return
            from tooling import identify
            points,directions=map(np.concatenate,zip(*groups[mat]))
            unique,ids=identify(np.vstack((points,before.reshape(-1,3))).astype('f'))
            field=np.zeros_like(unique)
            field[ids[:len(points)]]=directions
            normals=field[ids[len(points):]]
            change=np.any(normals,axis=1)&(np.sum(normals*v[:,3:6],axis=1)>.76)
            n=.29*v[change,3:6]+.71*normals[change]
            v[change,3:6]=n/np.linalg.norm(n,axis=1,keepdims=True)
        vars(f).setdefault('normal_guides',[]).append(guide)
    pts,ns=zip(*marks)
    f.upright_marks.setdefault(m,[]).append((np.asarray(pts)@f.R.T+f.org,np.asarray(ns)@f.R.T))
