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
from stock import BOOK, BRONZE, PAVE, SILT, TRIM, WHITE, W as OAK, jag, slab, sweep, unit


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
        # A bronze leaf nailed to each face of the new boards.
        a = np.linspace(0.,math.tau,13)
        eye = np.column_stack((.44+.082*np.sin(a), sign*(.118+.046*np.cos(a)), 1.13+.115*np.cos(a)))
        craft.bent(m,eye,.027,.026,BRONZE,"worn",up=(0.,1.,0.),arris=0.)
        craft.member(m,(.44,0.,1.245),(.44,.18*sign,1.245),.053,.052,BRONZE,"bar",arris=.007)
        for side in (-1,1):
            path = [(x*side,sign*.023,z) for x,z in
                    ((.12,.53),(.32,.89),(.57,1.29),(.5,1.67),(.19,2.29),(.056,2.5))]
            W._rib(m,path,(0.,sign,0.),.059,.041)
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
        return points[:,:2]/2.

    # Expose the soil core at the scarp. Each triangle has a separate
    # tangent plane here, so earth on the steeper face keeps its scale.
    if np.ptp(q[:,2]) > .50 and (signed.min()>1.43 or signed.max()<-1.43):
        for ids in ([0,1,2],[0,2,3]):
            p = q[ids]
            u = p[1]-p[0]
            u /= np.linalg.norm(u)
            v = np.cross(np.cross(u,p[2]-p[0]),u)
            v /= np.linalg.norm(v)
            m.poly(SILT,p,(p-p[0]) @ np.column_stack((u,v))/2.,tone*.74)
        return

    # A worn gradient across the path, continuous through triangle edges.
    t=np.clip((abs(signed)-.24)/1.03,0.,1.)
    t=(t*t*(3.-2.*t))[:,None]
    c=(1.-t)*[.54,.412,.29]+t*tone*[.73,.79,.58]
    m.quad(SILT,*q,project(q),c)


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
    for p,uv,c,n in m.parts[SILT]:
        i,j=np.rint((p[...,:2]-grid[0,0,:2])/step).astype(int).transpose(2,0,1)
        n[:]=normals[i,j]
        x,y=p[...,0],p[...,1]
        damp=.49+.23*np.sin(3*x+y)+.28*np.sin(5*y-x)
        c*=1.-damp[...,None]*[.24,.16,.29]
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

def shell(radius=8.7, foot=6.65, courses=10, seed=53):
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


def throat():
    """Stone surround for a tunnel cut into the mound. The entrance faces +Y."""
    m = bays.wall("door")
    slab(m,TRIM,-1.79,-.8,1.79,.1,4.44,4.73,.082,row=bays.band("script"),under=True)
    slab(m,PAVE,-1.34,-.67,1.34,1.38,-.28,.018,.036)
    m.solid((0.,.355,-.13),(2.68,2.05,.296))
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
        x=.17-w/2
        while x<w/2-.34:
            thick=g.uniform(.057,.118)
            tilt=g.uniform(-.10,.10)
            if g.random()<.104:
                x+=g.uniform(.05,.24)
                tilt=-g.uniform(.17,.48)
            if x+thick>w/2-.18:
                break
            volume(m,g,(x+thick/2,g.uniform(.266,.335),z),thick,g.uniform(.204,.274),
                   g.uniform(.247,pitch-.071),lean=tilt,yaw=g.uniform(-.064,.064),pages=g.random()<.073)
            x+=thick+.008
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
        bloom.bead(m,rib,.114,WHITE,(0,1,0),n=9)
        bloom.bead(m,rib-.092*normal-[0,0,.066],.043,WHITE,(0,1,0),n=7)
        for j in range(10,24,3):
            p=rib[j]
            v=np.array([-math.sin(a[j]),math.cos(a[j]),0.])
            for sign in (-1,1):
                tip=rib[j+2]+sign*.24*v
                bloom.folio(m,p,tip,-normal[j]-[0,0,1],.091,.13,.04)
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
        x=trail(y)+(-1)**j*(.46+g.exponential(.21))
        z=height_at(grid,x,y)
        r=g.uniform(.018,.078)
        bays.block(m,(x,y,z-.34*r),g,r,WHITE if j%3==0 else SILT,g.uniform(.63,.85))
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


def margin(grid,seed):
    """Graded grit, stone flakes and moss in the seam alongside the track."""
    import roots_ay as roots
    from stock import FLOOD
    m=Mesh()
    g=bays.rng(f"verge {seed}")
    for j in range(29):
        y=g.uniform(-15.9,-1.03)
        x=trail(y)+(-1)**seed*g.uniform(.72,1.49)
        at=np.array([x,y,height_at(grid,x,y)])
        r=g.uniform(.055,.214)
        bays.block(m,at-[0,0,r*.39],g,r,FLOOD,g.uniform(.49,.89))
        for k in range(2):
            u,v=at[:2]+g.uniform(-.27,.27,2)
            bays.block(m,(u,v,height_at(grid,u,v)-.013),g,g.uniform(.031,.064),SILT,.66)
    return m
