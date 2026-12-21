"""Thorn street entrance, in metres. Party edges at ±width/2. Street faces −Y.
The open portal and its paired supports carry a common wall plate. Supply the
leaf, approach and roof independently. The floor is z=0 and the face is y=0.
"""
from math import sin, pi
import numpy as np

WIDTHS = (3.2, 4.0)


def build(f,width=4.0,height=4.0):
    if width not in WIDTHS or not 3.8<=height<=4.4:
        raise ValueError('Expected a 3.2 or 4 metre frontage and 3.8–4.4 metre plate')
    half = width/2
    foot = .54
    post = 1.30 if width==3.2 else 1.43
    breadth = .243 if width==3.2 else .313
    spring = 2.10
    plate = height-.18
    rise = plate-spring-.54
    n = 5 if f.lod else 10

    # Keep the bearing plane and the two party planes exact after the
    # shared weather field, including inserted master-profile stations.
    origin, axes = f.org.copy(),f.R.copy()
    def edges(material,before,rows):
        if material not in ('dresochre','oak','endgrain'):
            return
        base=(before.reshape(-1,3)-origin)@axes
        inside=((np.abs(base[:,0])<=half+.00001)&(base[:,1]>=-.39)&
                (base[:,1]<=.34)&(base[:,2]>=-.011)&(base[:,2]<=height+.00001))
        for axis,edge in ((0,half),(2,height)):
            distance=edge-(np.abs(base[:,0]) if axis==0 else base[:,2])
            use=inside&(distance<.024)
            relative=(rows[use,:3]-origin)@axes[:,axis]
            u=np.clip(distance[use]/.024,0,1)
            rows[use,:3]+=(base[use,axis]-relative)[:,None]*(1-u*u*(3-2*u))[:,None]*axes[:,axis]
    vars(f).setdefault('normal_guides',[]).append(edges)

    def arc(side,t,d):
        # A pointed pair of parabolas with vertical tangents at springing.
        return side*(.75+d)*(1-t*t), spring+(rise+1.11*d)*t

    def blade(x,t,pad=0.):
        # Five weather faces. The prow recedes above a full bowed haunch.
        a = breadth*(1-.62*t+.115*sin(pi*t))+pad
        y = -.776+.492*t-.136*sin(pi*t)-pad
        z = foot+(plate-foot)*t
        sweep = [(x+a*u,v,z) for u,v in
                 [(-1.,.022),(-.93,y+.124),(-.66,y+.042),(0.,y),
                  (.66,y+.042),(.93,y+.124),(1.,.022)]]
        return sweep

    for side in (-1,1):
        x=side*post
        # Basalt footing. Set the shaft 14 mm into both seats.
        f.box('basalt',x,-.4,(foot-.004)/2,2*breadth+.065,.846,foot+.004,.013,
              True,as_course=False)
        steps=4 if f.lod else 10
        rings=[blade(x,t) for t in [-.014/(plate-foot)]+[i/steps for i in range(1,steps)]+[1+.014/(plate-foot)]]
        f.loft('fired',rings,shift=(.31*side,.22*side),wrap=True)
        # Framed gold collars at shoulder, foot and bearing. The two fine
        # beads disappear at the forced mid cut.
        for z,w in [(spring,.091),(plate-.055,.094)]+([] if f.lod else [(foot+.018,.024)]):
            profile=[(-.5,.019),(.5,.019)] if f.lod else [(-.5,.008),(-.39,.026),(.39,.026),(.5,.008)]
            f.loft('gilt',[blade(x,(z+w*u-foot)/(plate-foot),p) for u,p in profile],wrap=True)
        for i in range(4):
            t=(i+.5)/4
            d=.776-.492*t+.136*sin(pi*t)
            h=(plate-foot)/4
            f.hit(x,-d/2,foot+(i+.5)*h,2*breadth*(1-.62*t+.115*sin(pi*t)),d,h)
        # The rear reveal is recessed behind two shadow steps. The arch
        # profiles follow the throat all the way to the point.
        for low,high,front,back in [(0.,.106,-.052,.357),(.084,.248,-.193,.050)]:
            b=.014
            section=[(low,front+b),(low+b,front),(high-b,front),(high,front+b),
                     (high,back),(low,back)]
            if f.lod:section=[(low,front),(high,front),(high,back),(low,back)]
            jamb=[(side*(.75+d),y,-.003) for d,y in section][::side]
            rings=[jamb]
            for i in range(n+1):
                ring=[]
                for d,y in section:
                    u,z=arc(side,i/n,d)
                    ring.append((u,y,z))
                rings.append(ring[::side])
            f.loft('basalt',rings,wrap=True)
        # A returned metal line in the step, set into the basalt.
        if not f.lod:
            rings=[]
            for t in [-1]+[i/n for i in range(n+1)]:
                row=[]
                for d,y in [(.056,-.067),(.074,-.067),(.074,-.044),(.056,-.044)]:
                    u,z=arc(side,max(0,t),d)
                    row.append((u,y,.035 if t<0 else z))
                rings.append(row[::side])
            f.loft('gilt',rings,wrap=True)
        # Plaster stops inside the outer ring. Inner ring masks the reveal.
        cut=.094
        rim=.75+cut
        f.box('dresochre',side*(rim+half)/2,.16,(plate-.004)/2,half-rim,.32,
              plate+.016,as_course=False)
        for i in range(n):
            u,z=arc(side,i/n,cut)
            v,k=arc(side,(i+1)/n,cut)
            f.slab('dresochre',[(v,k),(u,z),(u,plate+.006),(v,plate+.006)][::side],.16,.32)
        f.hit(side*(half+.75)/2,.16,plate/2,half-.75,.32,plate)
        f.hit(side*.877,-.082,spring/2,.246,.2,spring)
        # Conservative stepped transom leaves a full 1.50 x 2.10 m door.
        for i in range(3):
            u,k=arc(side,i/3,0)
            v,z=arc(side,(i+1)/3,0)
            f.hit((u+v)/2,.113,(z+plate)/2,abs(u-v),.444,plate-z)
        f.socket('blade-seat',x,-.12,plate)
    f.box('oak',0,-.033,plate+.09,width,.682,.18,.009,True)
    f.socket('load',0,.19,0,pi)
