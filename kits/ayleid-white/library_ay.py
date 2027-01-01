"""Architecture for a library torn by the mass of its own books.

Ruin masonry, earth and waterlogged shelf stock are fixed scenery.
A reader's loose books belong to the place record. Metres, +Z up.
"""
import math

import numpy as np

import bays
import works_ay as W
from lite import cliff, craft
from lite.mesh import Mesh
from stock import TRACK, BOOK, BRONZE, PAVE, SILT, TRIM, WHITE, W as OAK, jag, slab, sweep, unit


def book_door():
    """A door made by somebody since: boards off a shelf, hung in the bone of the old one."""
    m = Mesh()
    o = bays.bone(1.85, 3.18, 32)[1:34][::-1]
    for i in range(8):
        x = (i-3.5)*.23
        # Plane the shoulders after the planks are fitted. Each board follows
        # the actual edge of the opening, retaining its two vertical arrises.
        board=Mesh()
        craft.member(board,(x,0,.0),(x,0,3.18),.228,.064,OAK,f"board{i%4}",
                     up=(0,1,0),col=.78+.06*(i%3),arris=.004)
        for rows in board.parts.values():
            for points,uv,_,_ in rows:
                z=np.interp(abs(points[...,0]),o[:,0],o[:,1])
                points[...,2]*=z/3.18
        m.add(board)
    for side in (-1,1):
        p=np.stack([o[:,0]*side,o[:,0]*0+.041,o[:,1]],1)
        W._rib(m,p,(0,1,0),.075,.039)
    for z in (.5, 1.6):
        for y in (-.045, .045):
            craft.member(m, (-.74+.1*(z > 1), y, z), (.74-.1*(z > 1), y, z), .16, .035, OAK, "board1", up=(0, 0, 1), arris=.003)
    for sign in (-1,1):
        # The ironwood rails were salvaged. Bronze shoes pin the fresh
        # cuts to the planks and turn into paired, rolled leaf terminals.
        import bloom_ay as bloom
        out=np.array([0.,sign,0.])
        for level,span in ((.5,.74),(1.6,.64)):
            for hand in (-1,1):
                x=(span-.07)*hand
                base=np.array([x,sign*.065,level])
                for k in (-1,1):
                    tip=base+[-hand*.177,-.023*sign,k*.223]
                    bloom.folio(m,base,tip,out,.049,.024,.014,BRONZE.mat,.89,6)
                end=base-[.42*hand,0,0]
                craft.member(m,base,end,.051,.016,BRONZE,"worn",up=(0,0,1),arris=.005)
                for f in (.012,.92):
                    stud=base+f*(end-base)
                    craft.member(m,stud-.017*out,stud+.021*out,.037,.037,BRONZE,"bar",
                                 up=(0,0,1),arris=.008)
        # A bronze leaf nailed to each face of the new boards.
        a = np.linspace(0.,math.tau,13)
        eye = np.column_stack((.44+.082*np.sin(a), sign*(.118+.046*np.cos(a)), 1.13+.115*np.cos(a)))
        craft.bent(m,eye,.027,.026,BRONZE,"worn",up=(0.,1.,0.),arris=0.)
        craft.member(m,(.44,0.,1.245),(.44,.18*sign,1.245),.053,.052,BRONZE,"bar",arris=.007)
        for side in (-1,1):
            path = [(x*side,sign*.037,z) for x,z in
                    ((.12,.53),(.32,.89),(.57,1.29),(.5,1.67),(.19,2.29),(.056,2.5))]
            W._rib(m,path,(0.,sign,0.),.082,.055)
    m.solid((0, 0, 1.4), (1.5, .12, 2.8))
    return m


def trail(y):
    return 1.6*math.sin(y*.45)


def passage(x,y):
    """Signed distance along the door and distance out from it."""
    dx,dy = x-7.1,y+8.
    return dx*math.cos(.55)-dy*math.sin(.55),-dx*math.sin(.55)-dy*math.cos(.55)


def _tread(m, q, tone, g):
    """Cut the path through the actual slope triangles, leaving their grade intact."""
    signed = np.array([x-trail(y)+.116*math.sin(4.9*y)+.048*math.cos(8.*x-y) for x,y,_ in q])
    # Give the track a continuous grain. Only re-project the steep cut beyond it.
    def project(points):
        # Follow the packed strip around the bends of the walk.
        x,y=points[:,:2].T
        side=x-1.6*np.sin(.45*y)
        slope=.72*np.cos(.45*y)
        # The transverse projection follows the unit normal of the path.
        # Ease its correction to zero beyond the verge to avoid folds.
        reach=np.exp(-.24*side**2)
        u=side/np.sqrt(1.+slope*slope*reach)+.041*np.sin(2.43*y+.52*x)
        v=1.06*y+.186*np.sin(1.3*y)+.68*slope*side*reach
        return np.stack([.5+u/4.,v/4.],axis=1)

    # Expose the soil core at the scarp. Each triangle has a separate
    # tangent plane here, so earth on the steeper face keeps its scale.
    if np.ptp(q[:,2]) > .64 or (np.ptp(q[:,2]) > .50 and (signed.min()>1.43 or signed.max()<-1.43)):
        for ids in ([0,1,2],[0,2,3]):
            p = q[ids]
            u = p[1]-p[0]
            u /= np.linalg.norm(u)
            v = np.cross(np.cross(u,p[2]-p[0]),u)
            v /= np.linalg.norm(v)
            m.poly(TRACK,p,(p-p[0]) @ np.column_stack((u,v))/4.,tone*.74)
        return

    # A worn gradient across the path, continuous through triangle edges.
    t=np.clip((abs(signed)-.24)/1.03,0.,1.)
    t=(t*t*(3.-2.*t))[:,None]
    x,y,z=q.T
    blot=.064*np.sin(x*7.+y*2.)+.09*np.cos(5*y-x)+.044*np.sin(x*3.1-y*3.8)
    damp=np.clip(.36-z*.26+blot+.17*np.sin(2.3*y+x)**6,0.,.63)
    c=((1.-t)*[.54,.412,.29]+t*tone*[.73,.79,.58])*(1.-damp[:,None]*[.62,.48,.51])
    m.quad(TRACK,*q,project(q),c)


def slope(high, step=.625):
    """Conforming collision under the trodden way. Each flat group is one
    box, steep facets share no supporting plane with the path beside them.
    """
    m = Mesh()
    g = bays.rng("slope")
    X,Y = np.arange(-15.,15.+step/2,step),np.arange(-18.75,10.+step/2,step)
    grid = np.array([[(x,y,high(x,y)) for y in Y] for x in X])
    fields = {}
    for i,x in enumerate(X[:-1]):
        for j,y in enumerate(Y[:-1]):
            q = grid[[i,i+1,i+1,i],[j,j,j+1,j+1]]
            if q[:,2].max() <= .007:
                continue
            xc,yc,h = q.mean(0)
            wear = abs(xc-trail(yc))
            if q[:,2].min() > 4.999:
                m.quad(PAVE,*q,q[:,:2]/4,.76)
            else:
                tone = g.uniform(.67,.72)*np.interp(h,[.0,1.,3.],[.49,.76,.82])
                _tread(m,q,tone,g)
            # Full resolution under the path, its shoulders and the entrance.
            close = (wear<2.2 and yc<.75) or (abs(xc-6.)<2.5 and yc< -6.)
            key = (i,j,1) if close or np.ptp(q[:,2]) > .23 else (i//2,j//2,2)
            if q[:,2].min()>4.999:
                key = (j,0,0)
            fields.setdefault(key,[]).append(q)
    for (_,_,wide),quads in fields.items():
        q = np.vstack(quads)
        if wide == 0:
            lo,hi = q.min(0),q.max(0)
            m.solid(((lo[0]+hi[0])/2,(lo[1]+hi[1])/2,2.35),(hi[0]-lo[0],hi[1]-lo[1],5.30))
        else:
            floor = q.copy()
            floor[:,2] = -.31
            m.hull(np.vstack([q,floor]))
    # The steep cut has its own texture planes. Share lighting normals
    # across the path and into the soil, keeping the collision facets intact.
    dx,dy=np.gradient(grid[...,2],step)
    normals=unit(np.stack([-dx,-dy,np.ones_like(dx)],2).reshape(-1,3)).reshape(grid.shape)
    for p,uv,c,n in m.parts[TRACK]:
        i,j=np.rint((p[...,:2]-grid[0,0,:2])/step).astype(int).transpose(2,0,1)
        n[:]=normals[i,j]
        x,y=p[...,0],p[...,1]
        if x.min()>8 and y.max()<=0:
            # Carry one slanting plane across the falling east shoulder.
            # The door cut and its steep transverse facets retain true scale.
            z=p[...,2]
            axis=np.array([.6,0.,.8])
            face=unit(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]))
            use=face@axis>.65
            uv[use]=np.stack([.8*x-.6*z,y],axis=-1)[use]/4.
            wet=np.clip(.55-.46*z+.17*np.sin(4*y-2*x),0.,1.)
            c[:]=(.39+.06*np.sin(5*y+3*x)+.035*np.cos(7*z-3*x))[...,None]*[.71,.83,.54]
            c*=1.-wet[...,None]*[.52,.43,.4]
        damp=.46+.34*np.sin(2*x+.5*y)+.16*np.sin(3.2*y-x)
        c*=1.-damp[...,None]*[.24,.16,.29]
    # Subdivide only the walk. Test shared edges by their midpoints so
    # the coarser triangles on the banks still meet the walk exactly.
    rows=m.parts[TRACK]
    m.parts[TRACK]=[]
    for p,uv,c,n in rows:
        mid=(p+np.roll(p,-1,axis=1))*.5
        x,y=mid[...,0],mid[...,1]
        cut=(abs(x-1.6*np.sin(.45*y))<1.62)&(y<-.1)&(y>-16.6)
        if not cut.any():
            m.parts[TRACK].append((p,uv,c,n))
            continue
        for tri,edges in zip(np.concatenate([p,uv,c,n],axis=2),cut):
            # Start at the split edge in a one-cut triangle or the
            # untouched edge in a two-cut triangle.
            count=edges.sum()
            if count in (1,2):
                tri=np.roll(tri,-int(np.argmax(edges==(count==1))),axis=0)
            a,b,d=tri
            ab,bd,da=(tri+np.roll(tri,-1,axis=0))*.5
            if count==3:
                faces=[[a,ab,da],[ab,b,bd],[da,bd,d],[ab,bd,da]]
            elif count==2:
                faces=[[a,b,bd],[a,bd,da],[da,bd,d]]
            elif count==1:
                faces=[[a,ab,d],[ab,b,d]]
            else:
                faces=[tri]
            pos,tex,col,norm=np.split(np.asarray(faces),[3,5,8],axis=2)
            # Small hollows collect dark silt. Vary their shoulders and
            # let them peter out independently as the trail turns.
            x,y=pos[...,0],pos[...,1]
            side=x-1.6*np.sin(.45*y)
            fade=np.clip((1.15-abs(side))*3.,0.,1.)*np.clip(-y-.45,0.,1.)
            for hand in (-1,1):
                offset=side-hand*(.39+.16*np.sin(1.57*y+hand))+.12*np.cos(2.8*y)
                width=.213+.066*np.sin(2.5*y+hand)
                damp=fade*(.65+.35*np.sin(1.72*y+hand*2.))
                groove=damp*np.exp(-(offset/width)**2)
                col*=1.-groove[...,None]*[.72,.61,.44]
                norm[...,0]-=.385*offset/width*groove
                norm[...,1]+=.277*np.cos(.45*y)*offset/width*groove
            norm/=np.linalg.norm(norm,axis=2,keepdims=True)
            m.tris(TRACK,pos,tex,col,norm)
    return m,grid


def height_at(grid,x,y):
    """Piecewise linear interpolation on the same diagonal as Mesh.quad."""
    u,v = (x-grid[0,0,0])/(grid[1,0,0]-grid[0,0,0]),(y-grid[0,0,1])/(grid[0,1,1]-grid[0,0,1])
    i,j = int(u),int(v)
    if not (0<=i<grid.shape[0]-1 and 0<=j<grid.shape[1]-1):
        return 0.
    u,v = u-i,v-j
    return float(grid[i:i+2,j:j+2,2].T.ravel() @ [1-max(u,v),max(0.,u-v),max(0.,v-u),min(u,v)])


def bindings(grid, sign, count=475, seed=4):
    """Fixed projecting spines and torn covers in the two banks of the slide.
    Map separate strips of the pressed-book sheet to leather and paper.
    """
    g = bays.rng(f"binding{seed}{sign}")
    m = Mesh()
    for _ in range(count):
        for attempt in range(36):
            y = g.uniform(-16.,-.54)
            x = trail(y)+sign*(.695+g.random()**1.68*10.)
            z = height_at(grid,x,y)
            side,out = passage(x,y)
            if z>.06 and not (abs(side)<1.52 and out>-.8):
                break
        else:
            continue
        a = g.uniform(0.,math.tau)
        w,d = g.uniform(.115,.185),g.uniform(.153,.223)
        f,t = np.array([math.cos(a),math.sin(a)]),np.array([-math.sin(a),math.cos(a)])
        h = g.uniform(.055,.144)
        gradient = np.array([height_at(grid,x+.11,y)-height_at(grid,x-.11,y),
                             height_at(grid,x,y+.11)-height_at(grid,x,y-.11)])/.22
        lean = gradient*.78+g.uniform(-.29,.29,2)
        # Embedded books keep their own dimensions even at the vertical
        # cut. Project the binding onto the local tangent plane.
        axis = np.array([*f, f@lean])
        axis /= np.linalg.norm(axis)
        normal = np.array([-lean[0],-lean[1],1.])
        normal /= np.linalg.norm(normal)
        across = np.cross(normal,axis)
        top = np.array([(x,y,z+h)+i*w*axis+j*d*across
                        for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))])
        lower = top-(0,0,h+.096)
        u0,u1 = ((.132,.258),(.27,.371),(.39,.518),(.762,.882))[g.integers(4)]
        tint = g.uniform(.63,1.23)
        m.quad(BOOK,*top,[(u0,.975),(u1,.975),(u1,.994),(u0,.994)],tint)
        for k in range(4):
            j = (k+1)%4
            a,b = (u0,u1) if k==3 else (.003,.127)
            m.quad(BOOK,lower[k],lower[j],top[j],top[k],
                   [(a,.97),(b,.97),(b,.998),(a,.998)],tint*.82)
    return m


def spill(grid, low, high, seed=8, bands=10):
    """Bindings half buried in the compressed face of the slide. Worn
    rounded spines rolled downhill, fore-edges and raised boards visible.
    """
    m,g = Mesh(),bays.rng(f"spill{seed}")
    # The shape of a binding seen from one end. A board overhangs the
    # leaves at the fore-edge, the spine curls around their sewn ends.
    profile = np.array([[-.94,0.],[.96,0.],[.96,.86],[1.07,.88],
                        [1.07,1.],[-.92,1.],[-1.09,.76],[-1.09,.25]])
    for j in range(bands):
        y0 = low+(high-low)*(j+.45)/bands
        angle = g.uniform(-.53,.53)
        for i in range(19):
            y = y0+g.uniform(-.14,.14)
            x = trail(y)-1.31-.43*i+g.uniform(-.113,.113)
            z = height_at(grid,x,y)
            if z < .048:
                continue
            a = angle+g.uniform(-.66,.66)+(math.pi if g.random()<.19 else 0.)
            axis = np.array([math.cos(a),math.sin(a)])
            cross = np.array([-axis[1],axis[0]])
            w,d = g.uniform(.176,.265),g.uniform(.123,.209)
            h = g.uniform(.091,.183)
            grade = np.array([height_at(grid,x+.14,y)-height_at(grid,x-.14,y),
                              height_at(grid,x,y+.14)-height_at(grid,x,y-.14)])/.28
            grade += g.uniform(-.26,.26,2)
            grade /= max(1.,np.linalg.norm(grade)/.72)
            ends = []
            for sign in (-1,1):
                delta = axis*(sign*w)+cross*profile[:,:1]*d
                ends.append(np.column_stack([delta+(x,y),z-.062+h*profile[:,1]+delta @ grade]))
            u,v = ((.132,.258),(.27,.371),(.39,.518),(.762,.882))[g.integers(4)]
            tint = g.uniform(.65,1.16)
            # The end grain of the pages is paler than the spine leather.
            for end in range(2):
                uv = np.column_stack([.064+profile[:,0]*.056,.970+profile[:,1]*.027])
                step = 1 if end else -1
                m.poly(BOOK,ends[end][::step],uv[::step],tint*.79)
            for k in range(len(profile)):
                nxt = (k+1)%len(profile)
                if k==1:
                    left,right = .003,.127
                    va,vb = .970,.998
                elif k>=5:
                    left,right = u,v
                    va,vb = .970+profile[[k,nxt],1]*.027
                else:
                    # Keep the raised cords on the spine, with worn leather
                    # on the broad surface and a thin edge on the board.
                    left,right = u+.024,v-.035
                    va,vb = .978,.991
                m.quad(BOOK,ends[0][k],ends[0][nxt],ends[1][nxt],ends[1][k],
                       [(left,va),(left,vb),(right,vb),(right,va)],
                       tint*(.46 if k==0 else 1.))
    return m


def stack(w=3.05,h=3.1,seed=1):
    """Rows of packed leather spines set over the whole width of each shelf."""
    m = W.cabinet(w,h,.52,6)
    g = bays.rng(f"stack{seed}")
    for i in range(6):
        z = .16+(h-.36)*i/6
        W.guard_stock(m,w,z,(h-.36)/6)
        x = -w/2+.152
        while x<w/2-.21:
            edge = min(w/2-.15,x+g.uniform(.24,.64))
            front = g.uniform(.334,.462)
            top = z+g.uniform(.27,.397)
            u = g.uniform(0,.73)
            v = .869
            tone = g.uniform(.65,1.03)
            m.quad(BOOK,(edge,front,z),(x,front,z),(x,front,top),(edge,front,top),
                   [(u,v),(u+(edge-x)*.4,v),(u+(edge-x)*.4,.967),(u,.967)],tone)
            m.quad(BOOK,(x,.05,top),(edge,.05,top),(edge,front,top),(x,front,top),
                   [(.003,.970),(.127,.970),(.127,.997),(.003,.997)],tone*.62)
            for e,s in ((x,-1.),(edge,1.)):
                p = [(e,.05,z),(e,front,z),(e,front,top),(e,.05,top)]
                m.quad(BOOK,*(p if s>0 else p[::-1]),
                       [(.39,.976),(.518,.976),(.518,.993),(.39,.993)],tone)
            x = edge+g.uniform(.0,.032)
    return m
def _fringe(m, rim, g):
    """A few moss mats lodged on a fracture, with single trailing shoots."""
    start,end = (rim[0]+rim[3])*.5,(rim[1]+rim[2])*.5
    if np.linalg.norm((end-start)[:2])<.28:
        return
    along = unit(end-start)
    cover = bays.m_cover(m)
    for fraction in (.18,.45,.78):
        p = start+(end-start)*fraction+(0.,0.,.093)
        w = along*g.uniform(.12,.27)
        tip = [g.uniform(-.11,.11),-.26,-g.uniform(.46,1.46)]
        cliff.card(cover,p-w,p+w,tip,"beard",bow=.072,N=(0.,-.8,.6))
        cliff.card(cover,p-1.24*w,p+1.24*w,(0.,-.33,-.35),"moss",N=(0.,-.8,.6))


HEM=(3,5,6,9,8,10,10,9,10,10,10,10,9,8,7,8,5,4,2,1)

def shell(radius=8.7, foot=6.65, courses=10, seed=53, *, spalls=None):
    """North half of a dome, torn through the west ribs. Both faces
    and every exposed fracture share their actual collision vertices.
    """
    m,g = Mesh(),bays.rng(f"hem{seed}")
    # Number of complete courses retained above the upright wall.
    hem = HEM
    limit = [max(1,round(v*courses/10))+1 for v in hem]
    angles = np.linspace(0.,math.pi,len(hem)+1)
    phi = np.r_[0.,np.linspace(0.,math.pi/2,courses+1)]
    # Joints at the broken upper edge vary from one course to the next.
    shape = g.uniform(-.095,.095,(len(angles),len(phi)))
    shape[:,[0,1,-1]] = 0.
    def shell_points(depth):
        r = (radius-depth)*np.cos(phi)
        h = foot+(.89*radius-depth)*np.sin(phi)
        h[0] = -.34
        return np.stack([np.outer(np.cos(angles),r),np.outer(np.sin(angles),r),h+shape],-1)
    outer,inner = shell_points(0.),shell_points(.57)
    for i,end in enumerate(limit):
        for j in range(end):
            idx = ([i,i+1,i+1,i],[j,j,j+1,j+1])
            p,q = outer[idx],inner[idx]
            u,v = i*.34,(j-1)*.34 if j else -foot/4
            uv = [(u,v),(u+.34,v),(u+.34,j*.34),(u,j*.34)]
            tint = g.uniform(.88,1.)
            m.quad(WHITE,*p,uv,tint)
            m.quad(WHITE,*q[::-1],uv[::-1],.86*tint)
            m.hull(np.vstack([p,q]))
            boundaries = []
            if not i or limit[i-1]<=j:
                boundaries.append((3,0))
            if i+1==len(limit) or limit[i+1]<=j:
                boundaries.append((1,2))
            if j+1==end and end<len(phi)-1:
                boundaries.append((2,3))
            for a,b in boundaries:
                rim = np.array((p[b],p[a],q[a],q[b]))
                if j == 0:
                    m.quad(WHITE,*rim,col=.74)
                else:
                    jag(m,WHITE,rim,unit(np.cross(rim[1]-rim[0],rim[2]-rim[1])),g,.27,.79)
                    if spalls is not None:
                        _splinters(spalls,rim,i,j,a)
                    if j+1==end and i%5!=2:
                        _fringe(m,rim,g)
    for i,a in enumerate(angles):
        d = np.array([math.cos(a),math.sin(a),0.])
        t = np.array([-d[1],d[0],0.])
        stop = max(limit[max(i-1,0)],limit[min(i,len(limit)-1)])+1
        # The ribs terminate at the open edge instead of crossing the break.
        if stop == len(phi):
            stop -= 1
        if i%2==0:
            craft.bent(m,outer[i,:stop],.33,.27,W.RIB,"rib",up=t,arris=.028)
        if 0 < i < len(limit) and stop > 2:
            start = inner[i,:stop].copy()
            start[0,2] = 4.73
            craft.bent(m,start,.22,.19,W.RIB,"rib",up=t,arris=0.)
    for z,row in ((2.34,"script"),(foot-.22,"mould")):
        for i in range(len(hem)):
            p = outer[i:i+2,0]
            a,b = p[0,:2],p[1,:2]
            v0,v1 = bays.band(row)
            for z0,z1,k,l in ((-.08,0.,.996,1.018),(0.,.24,1.018,1.018),(.24,.32,1.018,.996)):
                m.quad(TRIM,(*a*k,z+z0),(*b*k,z+z0),(*b*l,z+z1),(*a*l,z+z1),
                       [(0.,v0),(.33,v0),(.33,v1),(0.,v1)],.94)
    return m


def crown(w=3.05, h=3.10):
    """Shelf surround. The pointed flower rises above the shelf cornice."""
    m = Mesh()
    for sign in (-1,1):
        x = sign*(w/2+.13)
        bays.spun(m,(x,.09,0.),bays.shaft(h,.139),9)
        m.solid((x,.09,h/2),(.26,.26,h))
        # Each corbel branches in two directions. A stone under-arch
        # spans the case and a longer rib braces the vault behind it.
        bays.capital(m,h,.139,9,seed=37)
        section = [(-.19,-.10),(-.08,-.21),(.08,-.21),(.19,-.10),(.20,.15),(-.20,.15)]
        rail = [(sign*x,y,h+z) for x,y,z in
                ((1.68,.07,-.27),(1.65,.14,.36),(1.54,.34,1.26),
                 (1.34,.70,2.29),(1.07,1.25,3.31),(.72,2.1,4.13),(.32,3.26,5.13))]
        sweep(m,TRIM,rail,section,up=(0.,1.,0.),row=bays.band("mould"),
              scale=(.71,1.32,1.13,1.,.92,.82,.72),caps=(False,True))
        W._rib(m,[(x,.16,h-.68),(x,.44,h-.13),(x,.52,h+.14),(x*.90,.42,h+.72)],
               (0.,1.,0.),.24,.17,stone=True)
    # Branches of two stems spring towards one another above the board.
    path = [(x,.16,h+z) for x,z in ((-1.68,-.13),(-1.50,.14),(-1.14,.42),
                                     (-.72,.56),(-.28,.71),(0.,.91),(.28,.71),
                                     (.72,.56),(1.14,.42),(1.50,.14),(1.68,-.13))]
    craft.bent(m,path,.32,.47,W.RIB,"rib",up=(0.,1.,0.),arris=.041)
    panel = np.array(path)+(0.,-.11,0.)
    m.poly(WHITE,panel,col=.82)
    for x in (-1.,-.54,0.,.54,1.):
        a = np.array([0.,.045,h-.03])
        f = np.array([x,0.,.70-.43*abs(x)])
        t = .108*unit([f[2],0.,-f[0]])
        grid = np.array([a+u*f+np.array([-v,0.,v])[:,None]*t+
                         np.array([0.,.132*v,0.])[:,None]*[0.,1.,0.]
                         for u,v in ((0.,0.),(.54,1.),(.8,.68),(1.,0.))])
        uv = np.stack([grid[...,0]/4,.006+(grid[...,2]-h+.04)*.14],-1)
        m.grid(TRIM,grid,uv,np.broadcast_to([.62,1.,.73],(4,3)),back=True)
    return m


def _sill(m):
    """The surviving centre flags carry the walking line across a broken sill."""
    from stock import FLOOD
    import bloom_ay as B
    g=bays.rng("reed doorstep")
    # The split runs through the outer nosing only. The centre still bears
    # on the flat solid and stands at the old door datum.
    for j,(lo,hi) in enumerate(zip((-1.34,-.82,-.24,.41,.89),(-.82,-.24,.41,.89,1.34))):
        x=np.linspace(lo+.003,hi-.003,10)
        y=1.38-.31*(abs(x)/1.34)**3-.046*np.sin(7*x)
        y-=g.uniform(.0,.045,len(x))
        y[g.integers(1,9)]-=g.uniform(.044,.162)
        if j in (0,4):
            y-=.118
        height=.017-.004*np.sin(11*x)-g.uniform(0,.002,len(x))
        deck=[]
        for d,z in ((-.67,0),(.39,.001),(.66,.001)):
            deck.append(np.stack([x,0*x+d,height+z],1))
        for d,z in ((-.07,-.001),(-.019,-.004),(0.,-.02),(.005,-.051),(-.028,-.082),(-.01,-.31)):
            deck.append(np.stack([x,y+d,height+z],1))
        p=np.stack(deck)
        distance=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=2).mean(1))]
        uv=np.stack(np.meshgrid(x/4+j*.3,distance/4),2)
        shade=np.outer([.44,.68,.72,.76,.84,.65,.53,.33,.24],g.uniform(.89,1.,len(x)))
        shade[:,[0,-1]]*=.61
        m.grid(FLOOD,p,uv,shade)
        for i in (0,-1):
            q=p[:,i,:]
            m.poly(FLOOD,np.vstack((q,[x[i],-.67,-.29]))[::1 if i==0 else -1],col=.39)
        reach=y.mean()
        m.solid(((lo+hi)/2,(reach-.67)/2,-.13),(hi-lo,.67+reach,.296))
        # Broken line of bronze rosettes under the arch.
        if j in (1,2,3):
            centre=np.array([(lo+hi)/2,.485,np.interp((lo+hi)/2,x,height)+.001])
            a=np.arange(10)*math.tau/10
            rim=centre+np.stack([.038*np.cos(a),.038*np.sin(a),.006+0*a],1)
            for i in range(10):
                m.quad(BRONZE.mat,rim[i-1]-[0,0,.018],rim[i]-[0,0,.018],
                       rim[i],rim[i-1],col=.64)
            m.poly(BRONZE.mat,rim,col=.85)
            for k in range(6):
                a=k*math.pi/3
                if j==3 and k in (0,5):
                    continue
                tip=centre+[.18*math.cos(a),.118*math.sin(a),0.]
                B.folio(m,centre,tip,[0,0,1],.033,.013,.002,BRONZE.mat,.78,n=5,shallow=True)
    # A buried bed closes the narrow joints.
    slab(m,PAVE,-1.33,-.67,1.33,.742,-.28,-.012,.01,.35)



def throat():
    """Stone surround for a tunnel cut into the mound. The entrance faces +Y."""
    m = bays.wall("door")
    slab(m,TRIM,-1.79,-.8,1.79,.1,4.44,4.73,.082,row=bays.band("script"),under=True)
    _sill(m)
    # Deep haunches keep the stone gateway tied back into the fallen dome.
    for sign in (-1,1):
        x,y = sorted((sign*1.45,sign*1.96))
        slab(m,WHITE,x,-2.15,y,.095,-.42,4.54,.055,.84)
        m.solid(((x+y)/2,-1.,2.05),(.51,2.25,4.96))
        bays.spun(m,(sign*1.45,.10,-.14),bays.shaft(4.61,.205),10)
        for j in range(6):
            lo,hi=sorted([sign*1.91,sign*(1.98+.033*(j%2))])
            z=.742*j
            slab(m,WHITE,lo,-2.09,hi,.092,z,z+.741,.024,.69+.09*(j%3))
        slab(m,TRIM,x-.067,-2.17,y+.067,.14,4.18,4.42,.032,row=bays.band("script"))
    slab(m,WHITE,-1.5,-2.19,1.5,-.36,3.1,4.49,.086,.89,under=True)
    slab(m,WHITE,-1.52,-2.5,1.52,-1.95,-.44,3.18,.04,.83)
    m.solid((0.,-2.2,1.38),(3.,.5,3.6))
    m.add(W.tusk_arch(1.87,3.19,.34,.44,drop=False),(0.,.09,0.))
    # Follow both edges of the swept front fillet. The inlay fades
    # under the key and disappears into the top of each socket.
    arc=bays.bone(2.21,3.36,11)[1:13]
    u=np.sin(np.linspace(0.,math.pi/2,12))
    width=np.interp(u,[0,.12,.5,1.],[1.18,.92,.98,1.12])
    for sign in (-1,1):
        line=np.column_stack([sign*arc[:,0],.086+.22*width,arc[:,1]])
        edge=unit(np.cross(np.gradient(line,axis=0),[0.,1.,0.]))
        for hand in (-1,1):
            W._rib(m,line+edge*(hand*.058*width[:,None]),(0.,1.,0.),.034,.021)
        x=sign*arc[0,0]
        for h in (-1,1):
            strap=[(x+.17*t,.403,.142+h*.072*math.sin(t*math.pi))
                   for t in np.linspace(-1.,1.,11)]
            W._rib(m,strap,(0.,1.,0.),.032,.018)
    return m
def east_respond():
    """Blind opening around the corner from the working door. Same local origin."""
    from stock import FLOOD
    import bloom_ay as bloom
    import roots_ay as roots
    m=Mesh()
    # The spandrel is the original tunnel wall. The broken half columns
    # turn the door moulding and take the thrust of the lowest rib.
    path=bloom.outline(1.24,.81,2.74,.14)
    p=np.stack([-1.94+0*path[:,0],-1.04+path[:,0],path[:,2]],1)
    for r,x,mat in ((.176,-.088,FLOOD),(.063,-.263,WHITE),(.031,-.324,BRONZE.mat)):
        bloom.bead(m,p+[x,0,0],r,mat,(-1,0,0),.86,n=8)
    for k in (0,-1):
        y=p[k,1]
        bays.spun(m,(-2.023,y,-.067),bays.shaft(2.81,.205),9)
        for j in (-1,0,1):
            base=np.array([-2.17,y+.057*j,2.07])
            tip=base+[-.051,.121*j,.66]
            bloom.folio(m,base,tip,(-1,0,0),.112,.13,.035,WHITE,.83,n=5,shallow=True)
    for j in range(-3,4):
        u=.163*j
        bloom.folio(m,(-1.958,-1.04,2.39),(-2.012,-1.04+u,3.67-2.4*u*u),
                    (-1,0,0),.094,.108,.085,FLOOD,.76,n=6,shallow=True)
    # The narrow band projects beneath the script course.
    slab(m,TRIM,-2.26,-2.23,-1.83,.114,4.02,4.21,.043,.85,True,bays.band("knots"))
    return m


def stair_hood():
    """The rising back of a covered stair survives between gate and dome.

    Work from the island datum. The section starts over the portal and
    turns into the remaining wall at the east spring of the shell.
    """
    from stock import FLOOD
    import bloom_ay as bloom
    m=Mesh()
    g=bays.rng("east return vault")
    # Carry the shoulders down into the debris. At the front the flattened
    # underside bears on the script course above the entry.
    def surface(t,u):
        s=1.-t
        angle=.55*s**2
        width=1.99+.24*math.sin(t*math.pi)-.31*t
        x=7.1+1.92*t*s+.074*t
        y=-8.11+7.96*t
        crown=5.27+3.97*t-.44*math.sin(math.pi*t)
        z=crown-(.72+2.25*t)*abs(u)**1.48-.21*u*u
        return np.array([x+width*u*math.cos(angle),y-width*u*math.sin(angle),z])
    cuts=np.array([0.,.086,.176,.31,.409,.55,.645,.759,.845,.931,1.])
    spans=np.linspace(-1.,1.,13)
    def border(t):
        return np.stack([surface(t,u) for u in spans])
    for i,(a,b) in enumerate(zip(cuts,cuts[1:])):
        p,q=border(a),border(b)
        for j in range(len(p)-1):
            lost=(i,j) in ((4,1),(5,2),(5,1),(6,3),(7,4),(8,2),(8,3))
            dip=.19 if lost else g.uniform(.003,.056)
            corners=np.array([p[j],p[j+1],q[j+1],q[j]])
            mid=corners.mean(0)
            edge=mid+.94*(corners-mid)-[0.,0.,dip]
            tone=g.uniform(.54,.71) if lost else g.uniform(.69,.91)
            m.quad(FLOOD,*edge,col=tone)
            for k in range(4):
                m.quad(FLOOD,corners[k-1],corners[k],edge[k],edge[k-1],col=tone*.64)
        def foot(row):
            return row[[0,-1]]*[1.,1.,0.]+[0.,0.,.03]
        for j in (0,-1):
            left,right=foot(p)[j],foot(q)[j]
            eye=left+[-2. if not j else 2.,0.,1.]
            bays.toward(m,FLOOD,[p[j],q[j],right,left],eye,.58)
        for j in (0,6):
            # Over the doorway the entire underside must stay high.
            # The first three blocks rest on the jambs, clear of the player.
            seat=4.16 if i<3 else .03
            top=np.vstack((p[j:j+7],q[j:j+7]))
            m.hull(np.vstack((top,top[[0,6,7,13]]*[1,1,0]+[0,0,seat])))
    for t,n in ((0.,-1),(1.,1)):
        row=border(t)
        for j in range(12):
            # The gate already closes the face under the front arch.
            z=4.32 if not t else .03
            a,b=row[j:j+2]
            bays.toward(m,FLOOD,[a,b,[b[0],b[1],z],[a[0],a[1],z]],a+[0.,n,0.],.73)
        bloom.bead(m,row,.13,FLOOD,(0,n,0),.88,n=8)
        bloom.bead(m,row+[0,.083*n,-.116],.043,BRONZE.mat,(0,n,0),.74,n=6)
    # Long voussoir ribs and courses tie across the changes of pitch.
    for j,u in enumerate((-1.,-.52,0.,.52,1.)):
        path=np.stack([surface(t,u) for t in cuts])
        if j==1:
            path=path[:5]
        craft.bent(m,path,.245,.273,W.RIB,"rib",up=(0,0,1),arris=.034)
        bloom.bead(m,path+[0,0,.121],.037,FLOOD,(0,0,1),.77,n=5)
    for i in (2,5,7,9):
        path=border(cuts[i])
        if i in (5,7):
            path=path[5:]
        bloom.bead(m,path,.107,FLOOD,(0,0,1),.82,n=7)
    # A forked root catches the outer rib where the return wall peels
    # away. Carry it over the roll before turning its ends onto the wall.
    import roots_ay as roots
    cover=bays.m_cover(m)
    for i,t in enumerate((.205,.424,.77)):
        direction=np.array([1.,0.,0.])
        path=[surface(t+.09,.51)-[0,0,.08],surface(t+.04,.61)+[0,0,.19],
              surface(t,.88)+[0,0,.12],surface(t,1.)+[.07,0,.24],
              surface(t,1.)+[.27,0,0],surface(t+.019,1.)+[.18,0,-.39],
              surface(t-.025,1.)+[.07,0,-1.13],surface(t+.017,1.)+[.054,0,-2.16],
              surface(t-.014,1.)+[-.11,0,-3.2]]
        line=roots._curve(path,23)
        roots._root(cover,line,np.linspace(.108,.011,23),6,t,.89)
        for k in (3,6,10,13,16):
            roots._ivy(m,g,line[k],direction,g.uniform(.34,.52),g.uniform(.32,.94))
    return m


def return_wall(seed=17):
    """Broken shoulder continuing from the shell into a lower entrance bay."""
    m,g = Mesh(),bays.rng(f"return{seed}")
    rings = []
    # y, centre, half width, elevation, overhang at the crown
    for y,x,w,z,lean in ((.26,8.39,.31,9.64,-.87),(-.9,8.65,.43,8.16,-.64),
                        (-2.53,8.83,.57,8.34,-.58),(-3.17,8.94,.61,7.12,-.55),
                        (-4.72,8.75,.78,6.58,-.42),(-6.31,8.32,1.15,5.27,-.25),
                        (-6.94,8.11,1.19,4.51,-.09)):
        rings.append(np.array([(x-w,y,-.04),(x+w,y,-.04),(x+w+lean,y,z),(x-w+lean,y,z-.17)]))
    for a,b in zip(rings,rings[1:]):
        m.hull(np.vstack([a,b]))
        for pair in ((3,0),(1,2)):
            i,j=pair
            m.quad(WHITE,a[i],a[j],b[j],b[i],col=.93)
        jag(m, WHITE,[a[3],a[2],b[2],b[3]][::-1],(0.,0.,1.),g,.24)
    m.quad(WHITE,*rings[-1],col=.85)
    for i,offset in ((3,-.09),(2,.09)):
        path = [q[i]+(offset,0.,-.08) for q in rings]
        craft.bent(m,path,.25,.39,W.RIB,"rib",up=(1.,0.,0.),arris=.032)
        for s in (-.15,.14):
            foot = path[-1]+(s,0.,0.)
            p = np.array(path)+(s,0.,.16)
            p[:,0] += g.uniform(-.13,.13,len(path))
            p[-1] = foot+(0.,-.08,.16)
            bays.root(m,list(p)+[foot+(s,-.38,-.54),foot+(.5*s,-.84,-1.21)],.12, .95)
    # Erosion breaks the two hard outlines of the descending wall.
    # Short pendulous roots follow joints in the shell on the uphill side.
    import roots_ay as roots
    from stock import FLOOD
    cover=bays.m_cover(m)
    for j,(a,b) in enumerate(zip(rings,rings[1:])):
        for i in (2,3):
            out=np.array([1. if i==2 else -1.,0.,0.])
            for k in range(2):
                u=(k+g.uniform(.05,.86))/2
                foot=a[i]*(1-u)+b[i]*u
                at=foot-.052*out+[0.,0.,g.uniform(-.18,.02)]
                bays.block(m,at,g,g.uniform(.11,.33),FLOOD,g.uniform(.41,.79))
            if i==2 and j%2:
                continue
            at=a[i]*.61+b[i]*.39
            t=np.linspace(0.,1.,19)
            line=at+np.outer(.17+.083*np.sin(3.9*t),out)
            line[:,1]+=.17*np.sin(5.1*t+j)
            line[:,2]-=g.uniform(1.22,2.79)*t**1.54
            line[0]=at-.085*out
            roots._root(cover,line,.067*(1.-.94*t),6,j,.89)
            for k in (2,5,9):
                roots._ivy(m,g,line[k],out,g.uniform(.22,.51),g.uniform(.42,1.18))
    return m


def shell_shard(width=1.68, seed=9):
    """A burst rib or the wedge between two ribs, rolled into the slide."""
    m,g = Mesh(),bays.rng(f"shell-cut{seed}")
    sections = []
    height = (.97,1.28,.61,.76)[seed%4]
    tilt = (.34,-.67,.46,-.24)[seed%4]
    depth = width*.22+.17
    for i,s in enumerate(np.linspace(-1.,1.,8)):
        x = s*width
        z = height*(.91-s*s+tilt*s)+g.uniform(-.093,.093)
        a = -depth*g.uniform(.68,1.19)
        b = depth*g.uniform(.82,1.13)
        # Chips on the exposed side interrupt the original smooth course.
        chip = g.uniform(.07,.29) if (i+seed)%3==0 else .045
        sections.append(np.array([(x,a,z-.62),(x,b,z-.58),(x,b,z),
                                  (x,a+chip,z+.044),(x,a,z-chip)]))
    for i,(a,b) in enumerate(zip(sections,sections[1:])):
        for j in range(5):
            k = (j+1)%5
            face = np.array([a[j],a[k],b[k],b[j]])
            if j==4 and (i+seed)%3==1:
                jag(m,WHITE,face,(0.,-1.,0.),g,-.18,.62)
            else:
                m.quad(WHITE,*face,col=g.uniform(.61,.9) if j!=3 else .57)
        m.hull(np.vstack((a,b)))
    for end in (0,-1):
        jag(m,WHITE,sections[end] if end else sections[end][::-1],
            (1. if end else -1.,0.,0.),g,.31,.65)
    if seed%2==0:
        path = [.5*(s[2]+s[3]) for s in sections]
        craft.bent(m,path,.32,.28,W.RIB,"rib",up=(0.,1.,0.),arris=.035)
    # Damp rising up from the pressed paper in the hollows.
    def damp(p,n):
        mark = p[:,2]-.15*np.sin(5*p[:,0]+seed)+.087*np.sin(17*p[:,1])
        stain = np.clip((.55-mark)*2,0.,1.)[:,None]
        return 1.-stain*(.64,.54,.73)
    m.shade(damp)
    return m


def pages(soil, grid, span=(12.5, 26.), count=200, seed="pages", water=0.):
    """Torn paper pulp pressed into the wet mud far beyond the slide."""
    m,g = Mesh(),bays.rng(seed)
    for _ in range(count):
        a,r = g.uniform(-2.92,-.19),g.uniform(*span)
        x,y = r*math.cos(a),r*math.sin(a)
        if abs(x)<2.5 or height_at(grid,x,y)>.05:
            continue
        angle,w,d = g.uniform(0.,math.tau),g.uniform(.081,.134),g.uniform(.115,.192)
        f,t = np.array([math.cos(angle),math.sin(angle)]),np.array([-math.sin(angle),math.cos(angle)])
        p = np.array([[((x,y)+u*w*f+v*d*t) for u in (-1,0,1)] for v in (-1,1)])
        p += g.uniform(-.055,.055,p.shape)
        z = np.array([[soil(*q) for q in row] for row in p])
        if z.min()<water+.01:
            continue
        z += np.array([[-.022,.007,-.008],[.004,.009,-.018]])
        uv = np.array([[(u,v) for u in (.003,.062,.125)] for v in (.971,.997)])
        m.grid(BOOK,np.dstack([p,z]),uv,g.uniform(.46,.8))
    return m


def shelf_end():
    """Exposed level top of a broken shelf thrust through the slide."""
    m = Mesh()
    slab(m,TRIM,-.36,-.29,.36,.29,0.,.56,.023,row=bays.band("script"))
    m.solid((0,0,.28),(.72,.58,.56))
    return m


def gallery(span=.60):
    """An annular stone gallery. The bookcases sit on the back of the slab."""
    import bloom_ay as bloom
    m=Mesh()
    a=np.linspace(-span/2,span/2,25)
    normal=np.stack([np.sin(a),np.cos(a),a*0],1)
    def arc(r,z):
        return normal*r+[0,0,z]
    # The front cornice rolls out over an undercut channel.
    r,z=np.array([(7.37,2.78),(4.28,2.78),(4.26,2.82),(4.16,2.85),
                       (4.14,2.91),(4.21,2.94),(4.23,2.97),(4.19,3.05),
                       (4.16,3.06),(4.13,3.11),(4.17,3.15),(7.37,3.15),(7.37,2.78)]).T
    tone=[.52,.68,.79,.94,.81,.49,.68,.86,.5,.98,.79,.73,.58]
    runs=np.r_[0.,np.cumsum(np.hypot(np.diff(r),np.diff(z)))]
    P=np.stack([arc(rad,h) for rad,h in zip(r,z)])
    m.grid(WHITE,P,np.stack(np.meshgrid(4.2*a/4,runs/4),2),np.broadcast_to(np.array(tone)[:,None],P.shape[:2]),smooth=False)
    for i in range(0,24,4):
        m.hull(P[[0,1,10,11]][:,[i,i+4]].reshape(-1,3))
    for j in (0,-1):
        m.poly(WHITE,P[:-1,j][::1 if j==0 else -1],col=.72)
    for rad,h,w in ((4.25,3.215,.074),(4.25,3.92,.077),(4.24,3.82,.032)):
        bloom.bead(m,arc(rad,h),w,WHITE,(0,0,1),n=8)
    # The pierced stone parapet has five repeating buds and a raised bronze vein.
    for theta in np.linspace(-span*.4,span*.4,5):
        d=np.array([math.sin(theta),math.cos(theta),0.])
        v=np.array([d[1],-d[0],0.])
        for side in (-1,1):
            t=np.linspace(0.,1.,12)
            q=4.25*d+side*(.246*np.sin(math.pi*t)**1.6)[:,None]*v
            q[:,2]=3.2+.71*t
            bloom.bead(m,q,.037,WHITE,-d,n=6)
            bloom.bead(m,q-.036*d,.011,BRONZE.mat,-d,n=4)
        bloom.folio(m,4.25*d+[0,0,3.24],4.25*d+[0,0,3.74],-d,.089,.054,.04)
    return m


def bracket():
    """Paired ribs carry the balcony edge back to the piers beside each press."""
    import bloom_ay as bloom
    m=Mesh()
    for s in (-1,1):
        t=np.linspace(0.,1.,17)
        p=np.stack([s*(1.93-.71*t),.02+2.38*t**1.47,1.58+1.27*(2*t-t*t)],1)
        for off,r in ((-.114,.07),(.0,.123),(.114,.07)):
            bloom.bead(m,p+[off,0,0],r,WHITE,(0,0,1),n=8)
        bays.spun(m,(s*1.93,.02,0.),bays.shaft(2.78,.16),12)
        m.solid((s*1.93,.02,1.39),(.30,.30,2.78))
        for j in range(5):
            v=np.array([math.cos(j*math.pi/4),math.sin(j*math.pi/4),0.])
            base=np.array([s*1.93,.02,1.84])+.14*v
            bloom.folio(m,base,base+[0,0,.84]+.15*v,v,.089,.054,.084)
    return m


def codices(w,h,n,seed,clear=(),rows=None):
    """Broken runs of volumes, with page edges showing where a book has turned."""
    from aisles_ay import volume
    m=Mesh()
    g=bays.rng(f"burnished leather {seed}")
    pitch=(h-.36)/n
    for j in range(n):
        if j in clear or (rows is not None and j not in rows):
            continue
        z=.16+pitch*j
        # Fill from either end. Only a square upright can take the next
        # head edge along its full shared depth.
        hand=g.choice((-1,1))
        edge=.17-w/2
        support=0.
        while edge<w/2-.22:
            thick=g.uniform(.057,.118)
            depth=g.uniform(.204,.274)
            height=g.uniform(.247,pitch-.071)
            tilt=yaw=0.
            if support and g.random()<.21:
                # Tip the centre of mass past the heel. The lower corner
                # of the head must still meet leather below the top.
                tilt=g.uniform(math.atan(thick/min(height,support-.003))+.02,.56)
                height=min(height,(support-.003)/math.cos(tilt))
                reach=height*math.sin(tilt)
                half=thick*math.cos(tilt)/2
                foot=edge+reach+half
                edge=foot+half
            else:
                if support:
                    edge+=g.uniform(.003,.011)
                if g.random()<.28:
                    yaw=g.uniform(-.064,.064)
                half=(thick*math.cos(yaw)+(depth+.028)*abs(math.sin(yaw)))/2
                foot=edge+half
                edge=foot+half
            if edge>w/2-.17:
                break
            volume(m,g,(hand*foot,g.uniform(.266,.315),z),thick,depth,height,
                   lean=-hand*tilt,yaw=yaw,pages=g.random()<.073)
            support=height if not (tilt or yaw) else 0.
            if not support:
                edge+=g.uniform(.004,.019)
    return m


def drift(seed=0):
    """Collapsed piles under the shelves, turning from upright to lying open-side out."""
    from aisles_ay import volume
    m=Mesh()
    g=bays.rng(f"drift {seed}")
    for x in np.arange(-1.23,1.25,.34):
        if abs(x)<.3:
            continue
        y=g.uniform(.7,.764)
        z=0.
        for j in range(g.integers(2,8)):
            thick=g.uniform(.044,.084)
            volume(m,g,(x-.1425,y,z),thick,.216,.285,lean=math.pi/2,yaw=g.uniform(-.45,.45),pages=j%3==0)
            z+=thick
    return m


def canopy():
    """Spring a pointed traceried arch from the two stiles and into the curved shell."""
    import bloom_ay as bloom
    m=Mesh()
    for hand in (-1,1):
        x=hand*1.51
        bays.spun(m,(x,.45,0),bays.shaft(2.39,.11),12)
        t=np.linspace(0.,1.,15)
        for j,(w,r) in enumerate(((1.55,.122),(1.405,.059),(1.3,.038))):
            p=np.stack([hand*w*np.cos(t*math.pi/2),.43+.85*t*t+.083*j,2.35+(1.86-.18*j)*t**.78],1)
            bloom.bead(m,p,r,WHITE,(0,1,0),n=7)
            bloom.bead(m,p+[0,r,0],.019,BRONZE.mat,(0,1,0),n=4)
        # The raised fan is bedded in the stone sill, including the two outer bays
        # where the broken shell opens directly to the sky.
        slab(m,TRIM,min(.0,hand*1.45),.36,max(.0,hand*1.45),.698,2.34,2.51,.023,
             row=bays.band("script"),under=True)
        for j in range(4):
            foot=np.array([.016*hand,.61,2.49])
            tip=np.array([hand*(.11+j*.255),1.05-.13*j,3.81-.201*j])
            bloom.folio(m,foot,tip,(0,1,0),.121,.125,.05,WHITE,n=7)
            bloom.bead(m,foot+(tip-foot)*t[:,None]+(.21*np.sin(math.pi*t)+.034*t)[:,None]*[0,1,0],.018,WHITE,n=4)
        for j in range(4):
            d=np.array([math.cos(math.pi*j/3),math.sin(math.pi*j/3),0.])
            base=np.array([x,.45,1.71])+.124*d
            bloom.folio(m,base,base+.14*d+[0,0,.63],d,.074,.083,.08)
    return m


def shadow(seed):
    """Rooted mats on the upper sills and loose tails under the parapet."""
    import roots_ay as roots
    g=bays.rng(f"fern lintel {seed}")
    m=Mesh()
    for j in range(5):
        x=g.uniform(-1.38,1.38)
        at=np.array([x,.494,5.64])
        roots._rosette(bays.m_cover(m),g,at,g.uniform(.31,.77))
        for k in range(3):
            roots._ivy(m,g,at+[.117*(k-1),.08,-.055],np.array([0.,1.,0.]),
                       g.uniform(.18,.47),g.uniform(.34,1.56))
    for j in range(9):
        x=g.uniform(-1.17,1.17)
        y=5.86-math.sqrt(4.19**2-x*x)
        at=np.array([x,y,3.1])
        roots._ivy(m,g,at,np.array([-x,5.86-y,0.])/4.19,g.uniform(.18,.37),g.uniform(.51,.96 if seed==0 else 1.5))
    return m


def vault_rib():
    """Forking inner ribs run onto the coffers behind the second gallery."""
    import bloom_ay as bloom
    m=Mesh()
    t=np.linspace(0.,1.,27)
    for side in (-1,1):
        a=(.268-.152*t)*side
        arc=.19+1.34*t
        normal=np.stack([np.cos(a),np.sin(a),t*0],1)
        rib=normal*(7.99*np.cos(arc))[:,None]+(6.65+7.06*np.sin(arc))[:,None]*[0,0,1]
        # Use the normal to the dome even near the zenith. A horizontal
        # inset would die within the cut stone on the upper courses.
        outward=normal*np.cos(arc[:,None])
        outward[:,2]=np.sin(arc)
        across=np.stack([-np.sin(a),np.cos(a),t*0],1)
        bloom.bead(m,rib,.189,WHITE,(0,1,0),.86,n=9)
        bloom.bead(m,rib-.176*outward,.094,WHITE,(0,1,0),1.06,n=7)
        bloom.bead(m,rib-.26*outward,.038,BRONZE.mat,(0,1,0),1.44,n=5)
        for j in range(9,23,3):
            p=rib[j]-.18*outward[j]
            v=across[j]
            for sign in (-1,1):
                tip=rib[j+2]+sign*.32*v
                bloom.folio(m,p,tip,-outward[j],.118,.181,.082)
        # Fork each spring towards the centre of the bay. Both arms
        # return to the same boss below the keystone.
        u=np.linspace(.34,1.24,14)
        az=side*.251*np.cos(np.linspace(0.,math.pi/2,len(u)))
        d=np.stack([np.cos(az),np.sin(az),u*0],1)
        line=d*(7.945*np.cos(u))[:,None]+(6.65+6.96*np.sin(u))[:,None]*[0,0,1]
        line[-1,2]+=.19
        bloom.bead(m,line,.107,WHITE,(0,1,0),.72,n=7)
        bloom.bead(m,line-[.058,0,.076],.035,BRONZE.mat,(0,1,0),1.28,n=5)
    return m


def door_crown():
    """Three stone returns on the broken shoulder enclose a bronze palmette."""
    import bloom_ay as bloom
    from stock import FLOOD
    m=Mesh()
    for hand in (-1,1):
        t=np.linspace(0.,1.,16)
        for j in range(3):
            x=(1.32-.089*j)*hand*(1-t**2.75)**.68
            p=np.stack([x,.173+.055*j+.093*np.sin(math.pi*t),.32+(3.95-.231*j)*t],1)
            bloom.bead(m,p,.097 if not j else .05,FLOOD,(0,1,0),n=5)
            bloom.bead(m,p+[0,.081 if not j else .045,0],.02,BRONZE.mat,n=4)
        for j in range(5):
            base=np.array([hand*(.06+.079*j),.252,3.29-.073*j])
            tip=np.array([hand*(.078+.18*j),.263,4.1-.117*j])
            bloom.folio(m,base,tip,(0,1,0),.101,.095,.028,WHITE,.87,8)
        for a in np.linspace(-1.16,1.16,5):
            d=np.array([math.sin(a),math.cos(a),0.])
            p=np.array([hand*1.45,.1,.44])+d*(.185+.061*t)[:,None]+(3.27*t)[:,None]*[0,0,1]
            bloom.bead(m,p,.033,FLOOD,d,n=4)
            base=p[-1]
            bloom.folio(m,base,base+d*.16+[0,0,.67],d,.066,.089,.065,n=5)
    return m


def verge(grid,seed=21):
    """A margin of small pebbles detaching from the worn earth."""
    g=bays.rng(f"pebbles {seed}")
    m=Mesh()
    for j in range(94):
        y=g.uniform(-15.23,-.64)
        x=trail(y)+.18*math.sin(2.7*y)+(-1)**j*min(1.42,g.exponential(.48))
        z=height_at(grid,x,y)
        r=g.uniform(.018,.078)
        shingle(m,grid,g,x,y,r,WHITE if j%3==0 else SILT,g.uniform(.49,.78))
    # At the door the coarse island meets the steep clay cut. Carry
    # a fan of wet alluvium across their seam, below the flag tops.
    across=np.array([math.cos(.55),-math.sin(.55)])
    out=np.array([-math.sin(.55),-math.cos(.55)])
    u=np.linspace(-2.04,2.07,23)
    t=np.linspace(0.,1.,8)[:,None]
    lip=2.21+.17*np.cos(5*u)+g.uniform(-.19,.19,len(u))
    xy=[7.1,-8.]+u[:,None]*across+((t*lip-.18)[...,None]*out)
    edge=np.clip(2.06-abs(u),0.,.33)/.33
    z=-.009+edge*(.019+.017*t)*np.sin(math.pi*t)**.31
    z+=.002*np.sin(13*xy[...,0]+7*xy[...,1])
    z=np.minimum(z,.009+.06*np.maximum(0.,abs(u)-1.34)+.067*np.maximum(0.,t*lip-1.54))
    c=(.46+.14*np.sin(6*u)+.06*np.cos(t*16))[...,None]*[.61,.54,.39]
    m.grid(SILT,np.dstack([xy,z]),xy/4,c,flip=True)
    return m


def web_edge(i):
    """Carve both sides of one torn gore. The ribs die inside the broken courses."""
    import bloom_ay as bloom
    import roots_ay as roots
    from stock import FLOOD
    m=Mesh()
    g=bays.rng(f"dome hem {i}")
    span=math.pi/20
    limit=HEM[i]*math.pi/20
    def shell_at(u,t,depth):
        return roots.direction(u)*(8.7-depth)*math.cos(t)+[0,0,6.65+(7.743-depth)*math.sin(t)]
    # Tie the outer voussoirs together. The inner moulding ends just short of
    # the moulding in the adjacent bay, exposing a thin dark bed at each joint.
    for j in range(1,HEM[i]+1):
        phi=j*span
        p=np.stack([shell_at(u,phi,.004) for u in np.linspace(.0,span,7)])
        if phi<1.49:
            bloom.bead(m,p,.047,FLOOD,(0,0,1),.63,n=6)
        if i in (0,1,2,3,15,16,17,18,19) and j<HEM[i]:
            t=np.linspace(0.,1.,7)
            for hand in (-1,1):
                q=np.stack([shell_at(.5*span+hand*span*.4*math.sin(math.pi*v),
                                     phi+.144*v,-.009) for v in t])
                bloom.bead(m,q,.029,FLOOD,(0,1,0),.82,n=5)
    angles=np.linspace(0.,limit,HEM[i]*2+1)
    for depth in (-.042,.604):
        for u in (.021,span-.021):
            p=np.stack([shell_at(u,v,depth) for v in angles])
            bloom.bead(m,p,.087,FLOOD,roots.direction(u+math.pi/2),.83,n=7)
    if limit<1.5:
        for j in range(11):
            u=g.uniform(0,span)
            pos=shell_at(u,limit,g.uniform(.083,.492))
            bays.block(m,pos,g,g.uniform(.072,.19),FLOOD,g.uniform(.47,.97))
        side=roots.direction(span*.5-math.pi/2)
        for j in range(5):
            u=g.uniform(.01,.14)
            at=shell_at(u,limit,.47)
            d=-roots.direction(u)
            end=g.uniform(1.02,2.89)
            t=np.linspace(0.,1.,13)
            p=at+t[:,None]*[0.,0.,-end]+d*(.293*np.sin(t*2.7))[:,None]+side*(.19*np.sin(t*6+j))[:,None]
            roots._root(bays.m_cover(m),p,.056*(1-t*.94),6,u,.81)
            for k in (0,4,7,10):
                roots._ivy(m,g,p[k],d,g.uniform(.17,.4),g.uniform(.41,.93))
            roots._rosette(bays.m_cover(m),g,at,.56)
    return m


def shingle(m, grid, g, x, y, size, mat, tone):
    """Water-sorted flakes follow the actual pitch of each bank triangle.
    A dark contact rim rises from below grade to each broken flake.
    """
    n=int(g.integers(5,8))
    heading=g.uniform(0.,math.tau)
    angles=heading+(np.arange(n)+g.uniform(-.27,.27,n))*math.tau/n
    points=np.column_stack((np.cos(angles),np.sin(angles)))*g.uniform(.63,1.12,(n,1))
    points[:,1]*=g.uniform(.38,.82)
    u=math.cos(heading)
    v=math.sin(heading)
    flat=points@np.array([[u,v],[-v,u]])*size*.61
    h=height_at(grid,x,y)
    # Make one hard edge high, the other little more than a sliver above the soil.
    crest=size*g.uniform(.22,.54)*(.57 if y< -12 and abs(x-trail(y))<1.65 else 1.)
    rings=[]
    for scale,lift in ((1.28,-.056),(1.06,.045),(.74,.78)):
        xy=flat*scale+[x,y]
        bed=np.array([height_at(grid,*p) for p in xy])
        z=bed+crest*lift
        if scale<1.:
            z+=crest*(.35*points[:,0]+g.uniform(-.16,.16,n))
        rings.append(np.column_stack((xy,z)))
    top=np.array([x,y,h+crest*1.06])
    damp=tone*np.array([.39,.352,.26])
    for i in range(n):
        j=(i+1)%n
        a,b,c=rings
        # At pebble scale the lower bevel is buried. Carry its dark
        # contact colour on a single sloping face instead.
        if size<.24:
            b=a
        else:
            m.quad(SILT,a[i],a[j],b[j],b[i],col=damp)
        m.quad(mat,b[i],b[j],c[j],c[i],col=tone*np.array([.37,.37,.74,.84]))
        m.poly(mat,[c[i],c[j],top],col=tone*g.uniform(.72,1.01))


def margin(grid,seed):
    """Pockets of grit, stone flakes and damp clay in the seam beside the track."""
    from stock import FLOOD
    m=Mesh()
    g=bays.rng(f"verge {seed}")
    for j in range(9):
        centre=g.uniform(-15.25,-1.55)
        reach=g.uniform(.66,1.64)
        for k in range(16):
            y=centre+g.uniform(-.61,.61)
            x=trail(y)+(-1)**seed*(reach+g.uniform(-.47,.47))
            r=min(.17*abs(x-trail(y)),g.uniform(.133,.295) if k<4 else g.uniform(.017,.11))
            shingle(m,grid,g,x,y,r,FLOOD if k%3 else SILT,g.uniform(.39,.85))
    # Small, partly buried fans wash out across the middle of the track.
    for j in range(5):
        base=-15.46+2.76*j+g.uniform(-.31,1.24)
        shift=g.uniform(-.7,.7)
        for k in range(6):
            y=base+.073*k+g.uniform(-.12,.12)
            x=trail(y)+shift+(-1)**seed*(.093*k+g.uniform(-.091,.091))
            shingle(m,grid,g,x,y,g.uniform(.024,.086),FLOOD if k%2 else SILT,g.uniform(.45,.78))
    return m


def torn_arch(hand, seed=74):
    """Remaining voussoirs on the two exposed vault ribs. Hand faces the breach."""
    import bloom_ay as bloom
    import roots_ay as roots
    from stock import FLOOD
    g=bays.rng(f"torn arch {seed} {hand}")
    m=Mesh()

    def frame(t):
        a=hand*(.268-.152*t)
        phi=.19+1.34*t
        radial=roots.direction(a)
        side=roots.direction(a+math.pi/2)*hand
        n=math.cos(phi)*radial+[0.,0.,math.sin(phi)]
        axis=radial*7.99*math.cos(phi)+[0.,0.,6.65+7.06*math.sin(phi)]
        return axis,side,n

    # The narrow foliate roll survives underneath. A broken outer layer
    # keys into the neighbouring web where the web still stands.
    cuts=np.linspace(0.,1.,13)
    cuts[1:-1]+=g.uniform(-.019,.019,11)
    scars={3,4,9} if hand==1 else {2,6,7,10}
    for j,(lo,hi) in enumerate(zip(cuts,cuts[1:])):
        damaged=j in scars
        height=g.uniform(.24,.39) if damaged else g.uniform(.55,.72)
        width=g.uniform(.45,.61)
        p,v,n=map(np.stack,zip(*(frame(t) for t in np.linspace(lo+.0009,hi-.0009,5))))
        path=p+n*(height*.5+.032)
        craft.bent(m,path,height,width,W.RIB,"rib",up=v[0],arris=.046,
                   taper=g.uniform(.69,.96) if damaged else .99,col=g.uniform(.69,.92))
        bloom.bead(m,p+.12*n+width*.49*v,.068,FLOOD,v[0],.84,n=7)
        if damaged:
            for k in (0,2,3):
                at=p[k]+height*.78*n[k]+g.uniform(-.11,.11)*v[k]
                bays.block(m,at,g,g.uniform(.17,.34),FLOOD,g.uniform(.55,.87))
            continue
        back=p+n*(height-.055)-.11*v
        craft.bent(m,back,.25,width+.32,W.RIB,"rib",up=v[0],arris=.026,col=.84)
        bloom.bead(m,back+.5*(width+.32)*v,.047,WHITE,v[0],.94,n=6)
        for s in (-1,1):
            bloom.folio(m,p[0]+.17*n[0]+.49*width*v[0],
                        p[4]+(.34+s*.115)*n[4]+.48*width*v[4],v[2],.088,.07,.022,n=6)
    # Vary the fracture across the section. Keep the inner bead intact
    # and pull the two exposed arrises away from the weak joint.
    for mat,parts in list(m.parts.items()):
        rows=[]
        for p,uv,c,normal in parts:
            x,y,z=p.reshape(-1,3).T
            radius=np.hypot(x,y)
            phi=np.arctan2((z-6.65)/7.06,radius/7.99)
            t=(phi-.19)/1.34
            a=hand*(.268-.152*t)
            rad=np.stack([np.cos(a),np.sin(a),0*t],1)
            out=rad*np.cos(phi[:,None])
            out[:,2]=np.sin(phi)
            tangent=-rad*np.sin(phi[:,None])
            tangent[:,2]=np.cos(phi)
            height=np.hypot(radius, z-6.65)-np.hypot(7.99*np.cos(phi),7.06*np.sin(phi))
            edge=np.clip((height-.11)*1.92,0.,1.)
            delta=t[:,None]-cuts[None,:]
            j=np.abs(delta).argmin(1)
            seam=t-cuts[j]
            grain=.52*np.sin(18*x+4*y-14*z)+.35*np.sin(7*x+8*z)+.24*np.sin(35*z+11*y)
            crack=np.exp(-(seam/.009)**2)
            gouge=edge*crack*np.clip(.65+.38*grain,.21,1.)
            p=p.reshape(-1,3)+out*(.034*edge*grain-.103*gouge)[:,None]
            p+=tangent*(edge*crack*(.093*grain+.02*np.sign(seam)))[:,None]
            col=c.reshape(-1,3)
            col*=1.-(.38*gouge+.13*edge*np.maximum(0.,grain))[:,None]*[1.,.88,1.]
            rows.append((p.reshape(-1,3,3),uv,c,normal))
        m.parts[mat]=rows
    return m


def split_pier(hand, seed=29):
    """Dressed end of the vertical shell, with roots bearing on the carved shoulder."""
    import bloom_ay as bloom
    import roots_ay as roots
    from stock import FLOOD
    m=Mesh()
    g=bays.rng(f"split pier {seed} {hand}")
    # -Y faces the lost half. The chord, rather than the ideal circle,
    # carries the facing so the middle of a course cannot float.
    step=math.pi/20
    def at(u,z,relief):
        k=min(18,max(0,int(u)))
        a,b=roots.direction(step*k),roots.direction(step*(k+1))
        pos=(a+(u-k)*(b-a))*(8.7+relief)
        pos[0]*=hand
        pos[2]=z
        return pos
    for i in range(4):
        up=unit(at(i+.5,0,0))
        cuts=[.07,1.17,2.38,3.69,4.98,6.42]
        for j,(z0,z1) in enumerate(zip(cuts,cuts[1:])):
            zs=np.linspace(z0+.012,z1-.012,3)
            path=[at(i+.5,z,.006) for z in zs]
            craft.bent(m,path,1.35,.116,W.RIB,"rib",up=up,arris=.019,col=g.uniform(.68,.91))
            if j<2:
                continue
            bottom,tip=at(i+.5,z0+.06,.064),at(i+.5,z1-.06,.064)
            for sign in (-1,1):
                t=np.linspace(0.,1.,9)
                roll=[at(i+.5+.38*sign*math.sin(math.pi*q**1.28),z0+.07+(z1-z0-.14)*q,.07) for q in t]
                bloom.bead(m,roll,.053,FLOOD,up,.87,n=5)
                if j==4:
                    bloom.folio(m,bottom,roll[6],up,.143,.15,.06,n=5)
            bloom.folio(m,bottom,tip,up,.135,.10,.033,n=5)
    return m


def _root_path(hand,i):
    step=math.pi/20
    # Run the wood over the exposed lip and root the back in the web.
    a=.42+1.16*i
    row=HEM[i if hand==1 else -1-i]
    end=6.65+7.743*math.sin(row*step)
    t=np.linspace(0.,1.,49)
    u=a+((.31+.077*i)*np.sin((6+2*i)*t+i+hand)+.113*np.sin(23*t+hand+i))*np.minimum(1.,5*t)
    u=np.maximum(.045,u)
    z=end-(end+.19)*t
    radii=((.103,.055,.082)[i]+.049*np.sin(t*5+.53+i)**2)*(1-t**3)+.013
    return a,row,t,u,z,radii


def _root_stain(m,index):
    """Stain the relief under the three actual leaders. Drainage follows gravity."""
    hand=1 if index<10 else -1
    step=math.pi/20
    paths=[_root_path(hand,i)[3:] for i in range(3)]
    def weather(p,n):
        x,y,z=p.T
        course=index+np.arctan2(y,x)/step
        if hand<0:
            course=20.-course
        wet=np.zeros(len(x))
        for u,level,r in paths:
            offset=course-np.interp(z,level[::-1],u[::-1])
            band=.14+np.interp(z,level[::-1],r[::-1])
            wet=np.maximum(wet,np.exp(-(offset/band)**2))
        salts=.12*np.sin(27*z+16*y)+.21*np.sin(43*y-5*x+z)
        return 1.-(wet*(.69+salts))[:,None]*[.89,.72,.93]
    m.shade(weather)


def shell_roots(hand, seed=71, *, index=0):
    """Forks follow joints and swell as they pass over the projecting stone bands."""
    import roots_ay as roots
    m=Mesh()
    cover=bays.m_cover(m)
    g=bays.rng(f"split root {seed} {hand}")
    step=math.pi/20
    def point(a,z,r,lift=0.):
        # Offset the wood from the chord of the nearest gore.
        angle=a*step
        span=math.cos(.5*step)/math.cos((a%1-.5)*step)
        h=max(0,z-6.65)
        rad=8.7*math.sqrt(max(0.,1-(h/7.743)**2))*span
        rise=max(math.exp(-((z-b)/.32)**4) for b in (2.45,6.51))
        seam=math.exp(-(math.sin(math.pi*a)*1.86)**4)
        d=roots.direction(angle)
        d[0]*=hand
        # On the dome the tallest leaves sit in the middle of the
        # stone panels. Allow for the increasing pitch towards the hem.
        leaf=min(1.,h/.47)*(1.+.056*h)*math.sin(math.pi*a)**2
        return d*(rad+.132+.102*rise+.092*seam+.094*leaf+.62*r+lift)+[0,0,z]
    i=index
    a,row,t,u,z,radii=_root_path(hand,i)
    trunk=np.stack([point(x,h,r) for x,h,r in zip(u,z,radii)])
    d=roots.direction(a*step)
    d[0]*=hand
    crest=trunk[0]
    n=d*math.cos(row*step)+[0,0,math.sin(row*step)]
    curl=np.array([crest-f*n+[0,0,h] for f,h in ((.42,-.16),(.41,.04),(.28,.18),(.12,.15))])
    spine=np.vstack((curl,trunk))
    roots._root(cover,spine,np.r_[[.11,.14,.15,.16],radii],8,a,1.31)
    roots._rosette(cover,g,curl[2],.32+.17*i)
    for handoff in (0,1):
        # Young roots cling to either side of the parent, then seek a
        # mortar joint on their own. Each thins into the paving.
        drift=.127+.186*np.sin(15*t+i+handoff)+.059*np.sin(28*t+hand)
        v=u+drift*(-1)**handoff*np.minimum(1.,6*t)
        v=np.maximum(.03,v)
        r=(.061-.017*handoff)*(1.-.94*t)
        lift=.118*np.exp(-(drift/.105)**2)
        runner=np.stack([point(x,h,w,b) for x,h,w,b in zip(v,z,r,lift)])
        runner[0]=trunk[0]
        roots._root(cover,runner,r,6,1.7*i+handoff,1.52)
    def lateral(origin,course,level,radius,f,phase):
        # Rise over the high parts of the carving, then tuck the hairline
        # tip into the stone. Leave a little daylight at crossing points.
        lift=.053+.042*np.sin(8*f+phase)-.334*f**9
        path=np.stack([point(x,h,w,b) for x,h,w,b in zip(course,level,radius,lift)])
        path[0]=origin
        return path
    forks=bays.rng(f"shell forks {hand} {seed} {i}")
    for j,k in enumerate((1,8,14,21,28,34,40)):
        f=np.linspace(0.,.69,6)
        side=(-1)**(i+j)
        phase=a+j*2.39
        reach=g.uniform(.43,1.13)
        if u[k]<.45:
            side=1
        bend=.103*np.sin(7*f+phase)-.029*np.sin(13*f)
        v=np.maximum(.038,u[k]+side*(f*reach+bend*np.minimum(1.,4*f)))
        heights=z[k]-f*g.uniform(1.17,2.45)+.096*np.sin(8*f)
        r=.078*(1-.96*f)**1.23
        branch=lateral(trunk[k],v,heights,r,f,phase)
        # Keep all six rings on this crotch. Attach the offshoots at
        # the centres of the eased bark rings so they never float free.
        joints=roots._root(cover,branch,r,6,a+j,1.27).mean(axis=1)
        out=unit(trunk[k]*[1,1,0])
        for q in (1,2,3):
            roots._ivy(m,g,joints[q]+.039*out,out,g.uniform(.23,.47),g.uniform(.26,.94))
        # A returning shoot crosses behind the main fork. Two finer
        # strands split away at different heights and wind back into it.
        shoots=((2,-side,.041,16),(3,side,.025,10),(4,-side,.021,8),(5,side,.019,8))
        for q,direction,size,steps in shoots:
            w=np.linspace(0.,1.,steps)
            turn=forks.uniform(-math.pi,math.pi)
            length=forks.uniform(.68,1.47)*(size/.034)**.5
            wave=.087*(np.sin(6*w+turn)-math.sin(turn))+.021*np.sin(12*w)
            uu=np.maximum(.019,v[q]+direction*(forks.uniform(.14,.56)*w+wave))
            zz=heights[q]-length*w+.049*np.sin(7*w)
            rr=size*(1.-.96*w)**1.06+.001
            origin=joints[q] if q<5 else .91*joints[5]+.09*joints[4]
            finger=lateral(origin,uu,zz,rr,w,turn)
            roots._root(cover,finger,rr,4,phase+q,1.17)
    return m


def gate_jamb(hand, seed=57):
    """The narrow stone cheek outside each fluted jamb, damp under the overhang."""
    import bloom_ay as bloom
    import roots_ay as roots
    from stock import FLOOD
    m=Mesh()
    g=bays.rng(f"gate cheek {hand} {seed}")
    out=np.array([0.,1.,0.])
    for j in range(6):
        z=.742*j
        a,b=sorted((hand*1.61,hand*g.uniform(1.97,2.04)))
        slab(m,FLOOD,a,.036,b,.164,z,z+.729,.029,g.uniform(.69,.91))
        base=np.array([hand*1.79,.16,z+.055])
        for sign in (-1,1):
            tip=base+[hand*.099*sign,0.,.59]
            bloom.folio(m,base,tip,out,.072,.078,.019,FLOOD,.91,n=6)
    for j in range(3):
        t=np.linspace(0.,1.,27)
        x=1.81+.091*j+.103*np.sin(7*t+hand+j)+.042*np.cos(17*t+j)
        z=4.58-(3.95-.79*j+.34*hand)*t
        p=np.stack([hand*x,.216+.048*np.cos(9*t+j),z],1)
        p[0,1]=.069
        roots._root(bays.m_cover(m),p,.056*(1-t*.94),6,j,.75)
        for k in (2,5,8,14,18,21):
            roots._ivy(m,g,p[k],out,g.uniform(.18,.43),g.uniform(.2,.69))
    return m


def exposed_end(hand, seed=1):
    """Broken outer arris and pierced balcony end at the split in the dome."""
    import bloom_ay as bloom
    import roots_ay as roots
    from stock import FLOOD
    m=Mesh()
    g=bays.rng(f"shell end {hand} {seed}")
    out=np.array([0.,-1.,0.])
    cover=bays.m_cover(m)
    # Shell side facing the shore. Pull the dressing forward of the last meridian.
    for j in range(8):
        z=.83*j
        x0,x1=sorted((hand*8.14,hand*8.74))
        slab(m,FLOOD,x0,-.146,x1,.045,z,z+.818,.038,.77+.13*g.random())
        for sign in (-1,1):
            a=np.array([8.43*hand,-.146,z+.055])
            b=a+[sign*.17,-.012,.52+g.uniform(-.09,.04)]
            bloom.folio(m,a,b,out,.097,.099,.038,n=6)
    # The southern edge of the first and last gallery is at pi/2 - 1.5.
    d=roots.direction(math.pi/2-1.5)
    d[0]*=hand
    face=np.array([d[1]*hand,-abs(d[0]),0.])
    for z in (7.83,8.066):
        craft.bent(m,[4.22*d+[0,0,z],7.37*d+[0,0,z]],.085,.105,W.RIB,"rib",up=face,arris=.012)
    for j in range(9):
        start=d*(4.35+.33*j)+face*.018+[0,0,7.87]
        bloom.folio(m,start,start+d*.26+[0,0,.14],face,.072,.065,.023,n=5)
        if j in (0,1,2,6,8):
            roots._ivy(m,g,start+[0,0,.21],face,g.uniform(.32,.55),g.uniform(.49,1.14))
    # Trail across the damaged stone, following the vaulted edge down to its spring.
    for i in range(3):
        t=np.linspace(0.,1.,29)
        p=np.stack([hand*(8.44+.14*np.sin(7*t+i)+.07*np.cos(21*t+i)),
                    -.21+.083*np.sin(12*t+2*i),
                    6.75-(2.1+1.58*i)*t],1)
        p[0,1]=.1
        roots._root(cover,p,.075*(1-.94*t),6,i,.84)
        for k in range(1,22,3):
            roots._ivy(m,g,p[k],out,g.uniform(.23,.59),g.uniform(.4,.91))
    return m


def archive_steps(length, drop, seed, radius=1.4):
    """Worn limestone above the same solid steps as the archive press runs.
    The treads descend along +Y. Low, raised bronze eyes mark the two margins.
    """
    from stock import FLOOD
    import bloom_ay as bloom
    n=round(drop/.15)
    pitch=length/n
    m=Mesh()
    g=bays.rng(f"archive treads {seed}")
    profile=np.array([(0.,0.),(pitch-.065,0.),(pitch-.022,-.002),
                      (pitch+.001,-.009),(pitch+.012,-.024),(pitch+.014,-.043),
                      (pitch+.006,-.061),(pitch,-.064),(pitch,-.24)])
    v=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(profile,axis=0),axis=1))]/4.
    for i in range(n):
        y=i*pitch
        z=-drop*(i+1)/n
        m.solid((0.,y+pitch*.5,z-.13),(2*radius,pitch,.26))
        split=g.uniform(-.38,.38)
        for lo,hi in ((-radius,split),(split,radius)):
            x=np.linspace(lo,hi,10)
            X=np.broadcast_to(x,(len(profile),len(x)))
            p=np.stack([X,y+profile[:,0,None]+X*0,z+profile[:,1,None]+X*0],2)
            wear=g.uniform(.002,.014,len(x))*np.exp(-x*x*3)
            wear[[0,-1]]=.009
            p[1:6,:,2]-=wear[None,:]*np.array([.27,.62,.84,.66,.35])[:,None]
            p[2:7,:,1]-=g.uniform(.002,.017,(5,len(x)))*np.sin(np.linspace(0.,math.pi,5))[:,None]
            chip=g.integers(2,8)
            p[2:6,chip,1]-=g.uniform(.016,.037)
            p[2:6,chip,2]-=.012
            tone=np.outer([.59,.78,.86,.95,.86,.6,.44,.35,.42],g.uniform(.85,1.,len(x)))
            tone[:,[0,-1]]*=.53
            tone[2:6,chip]*=.53
            uv=np.stack(np.meshgrid(x/4.+i*.3,v+.23*i),2)
            m.grid(FLOOD,p,uv,tone)
            for k in (0,-1):
                side=p[:,k]
                # Drop to the body beneath the rolled lip.
                m.poly(WHITE,np.vstack([side,[x[k],y,z-.24]])[::1 if k==0 else -1],col=.46)
        for s in (-1,1):
            t=np.linspace(0.,math.pi,8)
            path=np.stack([s*(.63+.073*np.sin(t)),y+(pitch-.056)*t/math.pi,z-.007+t*0],1)
            bloom.bead(m,path,.014,BRONZE.mat,normal=(0,0,1))
            if g.random()<.72:
                size=g.uniform(.019,.052)
                at=(s*g.uniform(.77,.91),y+g.uniform(.046,.17),z-size*.23)
                bays.block(m,at,g,size,FLOOD,g.uniform(.48,.72))
    return m


def carved_web(index, height=6.65):
    """Curling sprays between the standing ribs. The three incisions meet under a bud."""
    import bloom_ay as bloom
    import roots_ay as roots
    from stock import FLOOD
    g=bays.rng(f"raised shell {index}")
    m=Mesh()
    step=math.pi/20
    last=min(HEM[index],5)
    for j in range(last):
        def point(u,v,depth):
            a=u*step
            phi=(j+v)*step
            # Follow the underlying stone panels, which have straight chords.
            skin=math.cos(.5*step)**2/(math.cos((u-.5)*step)*math.cos((v-.5)*step))
            return roots.direction(a)*(8.7*skin+depth)*math.cos(phi)+[0,0,height+(7.743*skin+depth)*math.sin(phi)]
        outward=unit(point(.5,.5,.1)-point(.5,.5,0.))
        # The stone carvers paired open and closed buds. Interrupt the
        # spray at old fractures, leaving one or two shorter stubs.
        pattern=(index*3+j)%5
        skew=.043*math.sin(index+j*4)
        origin=point(.5+skew,.085,.014)
        if pattern in (1,4):
            # Alternate the tall reed with a cupped, open flower. A ring
            # of paired petals catches light on opposite sides of its eye.
            centre=point(.5,.52,.068)
            phase=.47*index+1.12*j
            for k in range(8):
                a=phase+k*math.pi/4
                if pattern==4 and k in (1,2):
                    continue
                scale=1. if k%2 else .76
                tip=point(.5+.313*scale*math.sin(a),.52+.34*scale*math.cos(a),.018)
                bloom.folio(m,centre-.045*outward,tip,outward,.091 if k%2 else .072,
                            .14*scale,.045,FLOOD,g.uniform(.72,.99),n=6,shallow=True)
            a=np.linspace(0.,math.tau,13)
            bead=np.stack([point(.5+.072*math.sin(q),.52+.073*math.cos(q),.139) for q in a])
            bloom.bead(m,bead,.045,FLOOD,outward,.81,n=6)
            # Bed the eye back through the tips. Its centre is a shallow
            # cup with an undercut wall, chipped around the rim.
            bed=bead-.224*outward
            for k in range(12):
                bays.toward(m,FLOOD,[bed[k],bed[k+1],bead[k+1],bead[k]],
                            bead[k]+bead[k+1]-centre,.61)
            jag(m,FLOOD,bead[:-1],outward,g,.047,.71)
            for hand in (-1,1):
                t=np.linspace(0.,1.,11)
                strand=np.stack([point(.5+hand*.36*math.sin(v*math.pi),.071+.857*v,.013) for v in t])
                bloom.bead(m,strand,.045 if pattern==1 else .028,FLOOD,outward,.69,n=5)
        else:
            for sign in (-1,1):
                for slot in range(2):
                    clipped=(pattern==0 and sign<0 and slot==1) or (pattern==3 and sign>0)
                    if pattern==3 and slot==1 and sign>0:
                        continue
                    v=(.29 if clipped else .41+.31*slot)+.043*math.sin(sign*index+j)
                    tip=point(.5+sign*(.31-.12*slot)+skew,v,.053)
                    bloom.folio(m,origin,tip,outward,.122,.13,.065,FLOOD,g.uniform(.77,.91),6)
                # A second cut sits within the first pointed frame.
                extent={(2,1):.65,(3,1):.34,(0,-1):.57}.get((pattern,sign),1.)
                t=np.linspace(0.,extent,10)
                arc=np.stack([point(.5+sign*.354*math.sin(math.pi*q**.89),.08+.79*q,.034) for q in t])
                bloom.bead(m,arc,.032,FLOOD,outward,.74,n=5)
            if pattern in (0,2,3):
                # Flecks of stone on the scar where the short branch broke.
                hand=-1 if pattern==0 else 1
                for k in range(2):
                    q={0:.57,2:.65,3:.34}[pattern]+g.uniform(-.074,.087)
                    position=point(.5+hand*.354*math.sin(math.pi*q**.89),.08+.79*q,.005)
                    bays.block(m,position,g,g.uniform(.047,.129),FLOOD,g.uniform(.42,.83))
            bloom.folio(m,origin,point(.5,.867,.038),outward,.105,.183,.056,n=7)
        if pattern in (0,3):
            # A fracture in the field branches into the moulding.
            # Keep most of its length buried. The chipped bed shows
            # through only between the raised leaves.
            cut=bays.rng(f"fissure {index} {j}")
            sign=1 if pattern==3 else -1
            path=np.stack([point(.5+sign*(.47-.34*t+cut.uniform(-.044,.044)),
                                 .982-.57*t,.006+cut.uniform(-.011,.008)) for t in np.linspace(0,1,12)])
            bloom.bead(m,path,.018,FLOOD,outward,.27,n=4,taper=np.linspace(1.,.21,12))
        if j==last-1:
            for k in range(4):
                u=g.uniform(.15,.85)
                position=point(u,.93,.026)
                roots._ivy(m,g,position,unit(position*[1,1,0]),g.uniform(.22,.38),g.uniform(.38,.92))
    _root_stain(m,index)
    return m


def fractured_lip(hand,seed=103):
    """Chipped stone beneath the torn crown. Vary gaps along the sloping seam."""
    import roots_ay as roots
    from stock import FLOOD
    from lite.mesh import TILE, planar
    m=Mesh()
    g=bays.rng(f"split lip {hand} {seed}")
    cover=bays.m_cover(m)
    for j in range(8):
        t=(j+g.uniform(.18,.67))*.109+.024
        a=hand*(.268-.152*t)
        phi=.19+1.34*t
        d=roots.direction(a)
        side=roots.direction(a+math.pi/2)*hand
        n=math.cos(phi)*d+[0,0,math.sin(phi)]
        along=unit(np.cross(n,side))*hand
        axis=d*7.99*math.cos(phi)+[0,0,6.65+7.06*math.sin(phi)]
        p=axis+.205*side+.204*n
        # An irregular cross fracture exposes the thickness beside the roll.
        span=g.uniform(.18,.41)
        angle=np.arange(9)*math.tau/9
        q=np.outer(np.cos(angle),along)*span+np.outer(np.sin(angle),n)*.174
        inner=p+q-.139*side
        edge=p+q*g.uniform(.59,1.21,(len(q),1))+side*g.uniform(.041,.153,(len(q),1))
        jag(m,FLOOD,edge,side,g,.123,.68)
        for k in range(len(q)):
            b=(k+1)%len(q)
            shade=g.uniform(.46,.86)
            for tri in ((inner[k],inner[b],edge[b]),(edge[b],edge[k],inner[k])):
                m.tris(FLOOD,tri[::hand],planar(tri[::hand],FLOOD),shade)
        # The outer beds peel up over the roll in uneven flights. Each
        # shares a buried heel with the rib, even where its cap is gone.
        chip=bays.rng(f"torn beds {hand} {j}")
        rise=(.31,.95,.41,.23,.57,.98,.73,.27) if hand==1 else (.24,.13,.92,.64,.22,.33,.27,.98)
        lift=rise[j]
        rake=chip.uniform(-.21,.21)
        # The fracture cuts broad blocks. Sink the heels into the rib
        # and overlap successive beds through the depth of their bevels.
        across=unit(along+rake*n)
        normal=unit(n-rake*along)
        count=3 if lift>.52 else 2
        pitch=(.47+lift*.67)/count
        for layer in range(count):
            height=.015+pitch*(layer+.5)
            reach=(.36+.43*lift)*chip.uniform(.72,1.04)
            half=chip.uniform(.27,.49)
            thick=pitch*chip.uniform(.59,.67)
            heel=axis+(.034+.37*height)*n-.095*side
            nose=axis+height*n+reach*side+rake*height*along
            profile=((-1,-.38),(-.77,.79),(-.19,1),(.63,.92),(1,.35),
                     (.91,-.56),(.45,-1),(-.64,-.9))
            offsets=np.array([half*u*across+thick*v*normal for u,v in profile[::-hand]])
            shear=chip.uniform(-.24,.24)
            root=heel+offsets
            shoulder=nose+offsets+((offsets@across)*shear)[:,None]*side
            tip=nose+.081*side+.77*(shoulder-nose)
            for front,back in ((root,shoulder),(shoulder,tip)):
                for k in range(len(profile)):
                    m.quad(FLOOD,front[k-1],front[k],back[k],back[k-1],col=chip.uniform(.64,.93))
            # One stone grain across the whole exposed face. The fan
            # drops back into a shallow hollow inside the chipped rim.
            centre=tip.mean(0)-.018*side
            mid=centre+.56*(tip-centre)+chip.uniform(-.012,.017,(8,1))*side
            axes=np.stack((across,normal),axis=1)
            for k in range(len(profile)):
                for tri in ((tip[k-1],tip[k],mid[k]),(mid[k],mid[k-1],tip[k-1]),
                            (mid[k-1],mid[k],centre)):
                    m.tris(FLOOD,tri,np.asarray(tri)@axes/TILE[FLOOD],.79)
            m.poly(FLOOD,root[::-1],col=.55)
        if j%3==1:
            continue
        # Narrow woody runners lodge along the projecting spalls.
        line=roots._curve([p-side*.186+n*.23,p+side*.12+n*.15,
                           p+.216*side,p+.193*side-n*.146,
                           p+.128*side-n*.214-[0,0,.36],p+.21*side-n*.18-[0,0,g.uniform(.65,1.39)]],23)
        roots._root(cover,line,np.linspace(.048,.004,23),6,j,1.16)
        for k in (2,4,6,9,13):
            roots._ivy(m,g,line[k],side,g.uniform(.17,.42),g.uniform(.29,.89))
        roots._rosette(cover,g,p+.09*side+n*.16,.43)
    return m


def outwash(grid):
    """Shallow scallops of displaced mud where the track levels at the reed bed."""
    from stock import FLOOD
    m=Mesh()
    g=bays.rng("lower trail fans")
    def point(x,y,z):
        return np.array([x,y,height_at(grid,x,y)+z])
    # Water carries the fines in thin crescents across the walking line.
    # Keep the high edge against the slope and the toe below the ground.
    for j in range(17):
        y0=g.uniform(-16.46,-12.21)
        x0=trail(y0)+g.uniform(-1.32,1.32)
        length=g.uniform(.15,.51)
        width=g.uniform(.12,.235)
        angle=g.uniform(-1.28,1.28)+.34*math.cos(.45*y0)
        sin,cos=math.sin(angle),math.cos(angle)
        crest=g.uniform(.017,.04)
        surface=[]
        for t in np.linspace(-1.,1.,13):
            bend=width*(.62*t*t+.04*math.cos(12*t)+g.uniform(-.07,.07))
            ring=[]
            high=crest*(1-t*t)**.78*g.uniform(.84,1.07)
            # Feather the damp lip into the soil in uneven tongues.
            pinch=.8+.15*math.sin(6*t+j)+.05*math.cos(13*t-j)
            for u,v in ((-1.,-.27),(-.61,.23),(-.29,.69),(.06,.94),(.28,1.),(.61,.5),(1.,-.35)):
                a=length*t
                b=bend+u*width*pinch
                ring.append(point(x0+a*cos-b*sin,y0+b*cos+a*sin,high*v-.008-.008*(1.-pinch)))
            surface.append(ring)
        surface=np.stack(surface).transpose(1,0,2)
        colour=np.array([.12,.17,.28,.47,.53,.3,.14])[:,None]
        tone=colour*g.uniform(.8,1.04,surface.shape[:2])
        if np.min(np.linalg.norm(surface[:,:,:2]-[-.96,-13.55],axis=-1))<.38:
            # At the grassy margin the last fans have broken into a line
            # of damp crumbs. Keep the unbroken crust on the packed path.
            crumbs=bays.rng(f"scattered silt {j}")
            for x,y,_ in surface[3,1:-1:2]:
                shingle(m,grid,crumbs,x,y,crumbs.uniform(.046,.117),
                        SILT,crumbs.uniform(.23,.45))
        else:
            m.grid(SILT,surface,surface[:,:,:2]/4,tone[...,None]*[.63,.56,.43])
        shingle(m,grid,g,x0+g.uniform(-.13,.14),y0-width,g.uniform(.018,.056),
                FLOOD if j%4==0 else SILT,g.uniform(.26,.47))
    return m


def washout(grid,hand):
    """Runoff cuts under the clay. Roots bind shelves of silt on either bank."""
    from stock import FLOOD
    import roots_ay as roots
    m=Mesh()
    g=bays.rng(f"wash {hand}")
    def point(x,y,z):
        return np.array([x,y,height_at(grid,x,y)+z])
    for j in range(16):
        y0=-15.8+j*.89+g.uniform(-.32,.27)
        reach=g.uniform(.61,1.47)
        length=g.uniform(.47,1.06)
        width=g.uniform(.053,.174)
        high=g.uniform(.042,.103)*min(1.,reach)
        phase=g.uniform(-3.,3.)
        last=None
        stem=[]
        for k in range(10):
            t=k/9.
            y=y0+t*length
            edge=reach+.087*math.sin(y*4.1+phase)+g.uniform(-.026,.026)
            x=trail(y)+hand*edge
            a=math.sin(math.pi*t)**.45
            w=width*(.18+a)*g.uniform(.72,1.13)
            h=high*a*g.uniform(.5,1.2)
            # A wet apron disappears into the tread before the next
            # root takes hold. Leave the ledge supporting the root intact.
            wet=.5+.5*math.sin(8.*y+phase)
            ring=[point(x+hand*w*u,y,h*v-.011) for u,v in
                  ((-.54-.91*wet,-.27),(.05,.22+.16*wet),(.0,.75),(.33,1.),(1.17,-1.2))]
            stem.append(point(x-hand*.024,y,h*.65))
            if hand<0:
                ring.reverse()
            if last:
                for i in range(4):
                    tone=(.19,.36,.51,.31)[i if hand>0 else 3-i]
                    m.quad(SILT,last[i],last[i+1],ring[i+1],ring[i],
                           col=tone*g.uniform(.68,1.2)*np.array([.82,.67,.39]))
            last=ring
            if k%2:
                shingle(m,grid,g,x-hand*g.uniform(.04,.27),y,g.uniform(.029,.126),
                        FLOOD if k==3 else SILT,g.uniform(.21,.64))
        if j%3:
            stem=np.stack(stem)
            stem[[0,-1],2]-=.032
            roots._root(bays.m_cover(m),stem,np.linspace(.038,.007,len(stem)),6,phase,.68)
    return m


def _splinters(m,rim,i,j,side):
    """Fragments of the outer skin that project over the weathered core."""
    from stock import FLOOD
    g=bays.rng(f"course {i} {j} {side}")
    direction=unit(np.cross(rim[1]-rim[0],rim[2]-rim[1]))
    def at(u,v,w):
        p,q,r,s=rim
        return (p*(1-u)+q*u)*(1-v)+(s*(1-u)+r*u)*v+direction*w
    for k in range(4):
        # One root sunk into the last course and a single long chipped face.
        left=k*.25
        right=left+g.uniform(.16,.267)
        if g.random()<.23:
            continue
        depth=g.uniform(.18,.61)
        reach=g.uniform(.087,.39) if (i+j+k)%3 else g.uniform(.068,.142)
        heel=np.stack([at(u,v,-.16) for u,v in
                       ((left,.067),(right,.067),(right,depth),(left,depth))])
        tip=np.stack([at(u,v,w*reach) for u,v,w in
                      ((left+.028,-.112,.68),(right-.016,-.043,1.),
                       (right-.059,depth,.7),(left+.013,.68*depth,.22))])
        mid=(heel+tip).mean(0)*.5
        for a,b in zip(range(4),(1,2,3,0)):
            bays.toward(m,FLOOD,[heel[a],heel[b],tip[b],tip[a]],(heel[a]+heel[b]+tip[a]+tip[b])*.5-mid,g.uniform(.38,.7))
        jag(m,FLOOD,tip,direction,g,.09,g.uniform(.5,.96))
    # Tilt broken outer slabs above the shell, anchored behind the cut.
    if np.linalg.norm(rim[1]-rim[0])<.52 or g.random()<.36:
        return
    u=g.uniform(.34,.66)
    lift=g.uniform(.12,.46)
    for layer in range(2):
        half=g.uniform(.23,.34)
        h=lift*(1.+layer*.48)
        w=g.uniform(.21,.59)
        heel=[at(u+x*half,v,-.13) for x,v in ((-1,.18),(1,.18),(1,.58),(-1,.58))]
        tip=[at(u+x*half,-h+v,w*z) for x,v,z in
             ((-.73,.18,.72),(.68,0.,1.),(.91,.45,.76),(-.43,.54,.37))]
        mid=(np.mean(heel,0)+np.mean(tip,0))*.5
        for k in range(4):
            face=[heel[k-1],heel[k],tip[k],tip[k-1]]
            bays.toward(m,FLOOD,face,2*np.mean(face,0)-mid,g.uniform(.64,.96))
        jag(m,FLOOD,tip,direction,g,.14,.74)


def pendant(hand):
    """Hold all three archivolts in one stone at the torn ends of the gallery."""
    import bloom_ay as bloom
    import roots_ay as roots
    from stock import FLOOD
    m=Mesh()
    g=bays.rng(f"pendent {hand}")
    # The rolls arrive at y 1.28, 1.36 and 1.45. Bed a narrow key across them.
    y=np.array([1.27,1.35,1.45,1.51])
    z=np.array([4.28,4.1,3.87,3.72])
    beam=np.stack([y*0,y,z],1)
    craft.bent(m,beam,.33,.41,W.RIB,"rib",up=(1,0,0),arris=.04,taper=.39,col=.78)
    for s in (-1,1):
        for i in range(3):
            u=np.linspace(0.,.19+.113*i,9)
            t=2/np.pi*np.arccos(u/(1.55-.125*i))
            p=np.stack((u*s,.43+.85*t*t+.083*i,2.35+(1.86-.18*i)*t**.78),1)
            bloom.bead(m,p+[0,.089-.035*i,.026],.038,FLOOD,(0,1,0),.76,n=6)
        for i in range(3):
            out=np.array([.38*s,1.,-.21])
            bloom.folio(m,[0.,1.59,3.71],[s*(.075+.094*i),1.442-.083*i,4.32-.11*i],
                        out,.065,.107,.029,FLOOD,.81,n=7)
    # The key is carried back to the *standing* strip of shell. At the ends
    # the web above the crown is gone. The tie lands one gore farther in.
    # A second, short spur supports the edge of the torn meridian.
    for side in (-hand,hand):
        t=np.linspace(0.,1.,12)
        if side==-hand:
            # Use the middle of a complete course two gores in.
            angle=.328
            phi=.91
            radius=8.39*math.cos(phi)
            rise=6.65+7.431*math.sin(phi)
        else:
            # Meet the centreline of the exposed arch at this station.
            station=.395
            angle=.268-.152*station
            phi=.19+1.34*station
            radius=7.99*math.cos(phi)
            rise=6.65+7.06*math.sin(phi)
        target=np.array([side*radius*math.sin(angle),5.86-radius*math.cos(angle),rise-8.15])
        limb=(1-t[:,None])*beam[0]+t[:,None]*target
        limb[:,2]+=.124*np.sin(math.pi*t)
        craft.bent(m,limb,.29,.39,W.RIB,"rib",up=(1,0,0),arris=.037,taper=1.21,col=.69)
        for k in (-1,1):
            rib=limb+[.183*k,0.,0.]
            bloom.bead(m,rib,.062,FLOOD,(0,0,1),.82,n=7)
            bloom.bead(m,rib+[0.,0.,-.049],.024,BRONZE.mat,(0,0,1),.81,n=5)
        for j in (1,4,7):
            for k in (-1,1):
                foot=limb[j]-[0.,0.,.13]
                tip=limb[j+3]+[k*.15,0.,-.126]
                bloom.folio(m,foot,tip,(0,0,-1),.067,.065,.014,n=6)
    # A creeper grows out through the underside of the cracked key.
    t=np.linspace(0.,1.,26)
    p=np.stack([hand*(.186*np.sin(4*t)+.081*np.sin(9*t)),1.236+.43*np.sin(t*2.56),
                4.31-(.91+.25*hand)*t+.03*np.sin(t*14)],1)
    roots._root(bays.m_cover(m),p,.032*(1-.94*t),6,hand,.67)
    for k in (1,5,8,14):
        roots._ivy(m,g,p[k],np.array([0.,1.,0.]),g.uniform(.14,.28),g.uniform(.21,.62))
    return m


def haunch(hand):
    """The sloping cheek of the outermost press, fitted to the torn rib."""
    import bloom_ay as bloom
    import roots_ay as roots
    from stock import FLOOD
    m=Mesh()
    g=bays.rng(f"haunch {hand}")
    def bands(t):
        # The surviving roll and the bare edge of the dome diverge.
        u=.29+.65*t
        foot=np.array([hand*1.55*math.cos(math.pi*u*.5),.43+.85*u*u,2.35+1.86*u**.78])
        q=.427+.279*t
        angle=.268-.152*q
        phi=.19+1.34*q
        radial=7.99*math.cos(phi)
        head=np.array([hand*radial*math.sin(angle),5.86-radial*math.cos(angle),
                       7.06*math.sin(phi)-1.5])
        return foot,head
    side=np.array([float(hand),0.,0.])
    for j in range(7):
        lo,hi=(j+.013)/7,(j+.987)/7
        p,q=bands(lo)
        a,b=bands(hi)
        w=g.uniform(.133,.22)
        rim=np.stack([p,a,b,q])
        top=rim+w*side
        top[2:]+=side*g.uniform(-.08,.04,(2,1))
        back=rim-.13*side
        bays.toward(m,FLOOD,back,back.mean(0)-side,.51)
        if j in (0,4,5):
            jag(m,FLOOD,top,side,g,.095,.67)
        else:
            bays.toward(m,FLOOD,top,top.mean(0)+side,g.uniform(.72,.94))
        for i in range(4):
            k=(i+1)%4
            eye=rim[i]+rim[k]-rim.mean(0)
            bays.toward(m,FLOOD,[top[i],top[k],back[k],back[i]],eye,.44)
        if j%2:
            bloom.folio(m,top[0],top[2],side,.079,.071,.02,n=7)
    a,b=np.stack([bands(t) for t in np.linspace(0.,1.,18)]).transpose(1,0,2)
    for r in (.18,.87):
        line=a*(1.-r)+b*r+.155*side
        bloom.bead(m,line,.052,WHITE,side,.77,n=7)
    at=a[10]*.44+b[10]*.56
    path=roots._curve([at,at+.24*side,at+.26*side+[0.,-.32,-.21],
                       a[9]+.16*side,a[7]+.17*side,a[4]+.15*side,a[1]],27)
    roots._root(bays.m_cover(m),path,np.linspace(.053,.005,27),6,hand,1.06)
    for k in (4,8,14):
        roots._ivy(m,g,path[k],side,g.uniform(.13,.33),g.uniform(.31,.81))
    return m
