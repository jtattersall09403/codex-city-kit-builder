"""Thorn street entrance, in metres. Party edges at ±width/2. Street faces −Y.
The open portal and its paired supports carry a common wall plate. Supply the
leaf, approach and roof independently. The floor is z=0 and the face is y=0.
"""
from math import pi
import numpy as np

WIDTHS = (3.2, 4.0)


def build(f,width=4.0,height=4.0,*,canted=False):
    if width not in WIDTHS or not 3.8<=height<=4.4:
        raise ValueError('Expected a 3.2 or 4 metre frontage and 3.8–4.4 metre plate')
    half = width/2
    foot = .54
    narrow = width==3.2
    post = 1.29 if narrow else 1.44
    breadth = .207 if narrow else .303
    cant = (.132 if narrow else .187) if canted else (.056 if narrow else .085)
    spring = 2.10
    plate = height-.18
    rise = plate-spring-.54
    n = 5 if f.lod else 10

    # Keep the bearing plane and the two party planes exact after the
    # shared weather field, including inserted master-profile stations.
    origin, axes = f.org.copy(),f.R.copy()
    def edges(material,before,rows):
        if material not in ('dresochre','oak','endgrain','basalt'):
            return
        base=(before.reshape(-1,3)-origin)@axes
        # Source timber is already bowed at the input to this guide.
        # Retain its texture and heel while paring any proud wood back
        # to the upper bearing plane. Game stock starts square.
        if material in ('oak','endgrain') and f.profile=='source':
            top=base[:,2]
            inset=(top>height-.024)&(top<height+.009)
            base[inset,2]=np.minimum(top[inset],height)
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

    # Lower and upper sections control the bow independently of cant.
    # The effective front break is above the workshop smoothing angle.
    def curve(t):
        u=min(1.,max(0.,(t-.34)/.6))
        s=u*u*(3-2*u)
        a=breadth*(1-.27*t-.37*s)
        return post-cant*(.23*t+.77*s),a,.72-.102*t-.364*s+.034*t**8

    def blade(side,t,pad=0.):
        x,a,d=curve(t)
        x*=side
        z=foot+(plate-foot)*t
        return [(x+u*(a+pad),y,z) for u,y in [
            (-1.,.022),(-.93,-d+.565*a-pad),(0.,-d-pad),
            (.93,-d+.565*a-pad),(1.,.022)]]

    def boot(side):
        # Two courses continue to the wall, with a battered riser and
        # worn step. Keep both cuts seated under the same fired shaft.
        base=breadth+.052
        for lo,hi,a,b,d,e in [(-.004,.329,base,base-.006,.83,.817),
                              (.316,foot,base-.024,breadth+.014,.774,.746)]:
            def ring(z,w,depth):
                return [(side*post+u*w,v,z) for u,v in [
                    (-1.,.026),(-1.,-depth+.073),(-.76,-depth),
                    (.76,-depth),(1.,-depth+.073),(1.,.026)]]
            cuts=[ring(lo,a,d)]
            if not f.lod:cuts.append(ring(hi-.013,b,e))
            cuts.append(ring(hi,b-.009,e-.01) if not f.lod else ring(hi,b,e))
            f.loft('basalt',cuts,shift=(.24*side,.65*lo),wrap=True)
        f.hit(side*post,-.394,foot*.5,2*base,.816,foot)

    def flank(side):
        # A true recess in the outer plaster field. The amber backing
        # closes it behind the fine diamond grille. No light reference.
        x=1.482 if narrow else 1.79
        radius=.066 if narrow else .079
        left,right=x-radius,x+radius
        sill,head=plate-.937,plate-.304
        def panel(a,b,lo,hi):
            f.slab('dresochre',[(side*u,z) for u,z in
                   [(a,lo),(b,lo),(b,hi),(a,hi)]][::side],.16,.32)
        panel(.844,left,-.011,plate+.006)
        panel(right,half,-.011,plate+.006)
        panel(left,right,-.011,sill)
        panel(left,right,head,plate+.006)
        # Close the reveal with a 120 mm amber reveal return. Preserve
        # the inner wall finish behind the vent in the assembled room.
        f.box('amber',side*x,.16,(sill+head)/2,2*radius+.022,.08,head-sill+.022)
        f.slab('dresochre',[(side*u,z) for u,z in
               [(left,sill),(right,sill),(right,head),(left,head)]][::side],.255,.13)
        if not f.lod:
            for i in range(3):
                a=sill-.015+i*(head-sill+.03)/3
                b=a+(head-sill+.03)/3
                for sign in (-1,1):
                    u=sign*(radius+.008)
                    y=.052+.007*sign
                    p,q=side*x-u,side*x+u
                    f.slab('gilt',[(p-.009,a),(p+.009,a),(q+.009,b),(q-.009,b)],y,.018)
        f.loft('basalt', [[(side*u,y,z) for u,y in
                 [(.974,-.089),(half,-.089),(half,.028),(.974,.028)]][::side]
                 for z in (-.004,.412)],wrap=False)

    for side in (-1,1):
        boot(side)
        steps=5 if f.lod else 10
        rings=[blade(side,t) for t in [-.014/(plate-foot)]+[i/steps for i in range(1,steps)]+[1+.014/(plate-foot)]]
        f.loft('fired',rings,shift=(.31*side+.13*canted,.22*side),wrap=True)
        # A single gold collar at shoulder and a smaller bearing band.
        for z,w in [(spring,.091),(plate-.042,.089)]:
            profile=[(-.5,.021),(.5,.021)] if f.lod else [(-.5,.012),(-.39,.027),(.39,.027),(.5,.012)]
            f.loft('gilt',[blade(side,(z+w*u-foot)/(plate-foot),p) for u,p in profile],wrap=True)
        for i in range(5):
            t=(i+.5)/5
            x,a,d=curve(t)
            h=(plate-foot)/5
            f.hit(x*side,-d/2,foot+(i+.5)*h,2*a,d,h)
        # The rear reveal is recessed behind two shadow steps. The arch
        # profiles follow the throat all the way to the point.
        for low,high,front,back in [(0.,.106,-.052,.357),(.084,.248,-.231,.050)]:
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
                for d,y in [(.053,-.072),(.075,-.072),(.075,-.041),(.053,-.041)]:
                    u,z=arc(side,max(0,t),d)
                    row.append((u,y,.035 if t<0 else z))
                rings.append(row[::side])
            f.loft('gilt',rings,wrap=True)
        # Plaster stops inside the outer ring. Inner ring masks the reveal.
        cut=.094
        flank(side)
        for i in range(n):
            u,z=arc(side,i/n,cut)
            v,k=arc(side,(i+1)/n,cut)
            f.slab('dresochre',[(v,k),(u,z),(u,plate+.006),(v,plate+.006)][::side],.16,.32)
        f.hit(side*(half+.75)/2,.16,plate/2,half-.75,.32,plate)
        f.hit(side*.875,.067,spring/2,.25,.588,spring)
        # Conservative stepped transom leaves a full 1.50 x 2.10 m door.
        for i in range(3):
            u,k=arc(side,i/3,0)
            v,z=arc(side,(i+1)/3,0)
            f.hit((u+v)/2,.067,(z+plate)/2,abs(u-v),.588,plate-z)
        f.socket('blade-seat',side*curve(1)[0],-.12,plate)
    f.box('oak',0,-.033,plate+.09,width,.682,.18,.009,True)
    f.socket('load',0,.19,0,pi)
