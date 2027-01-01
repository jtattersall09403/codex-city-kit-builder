"""Open shafts and the two signs above them, a split crown and an inward ward.

Metres. The arch faces +Y. A stake leans towards +Y from the centre of its
soil contact. The coping fits each wall of a twelve-bay ring, about +X.
"""
import math

import numpy as np

import bays
import works_ay as works
from lite import craft
from lite.mesh import Mesh, TILE
from stock import COVER, DARK, F, PAVE, SILT, TRIM, W, WHITE, jag, unit


def lip(landing=False, outside=10.1):
    """Level annular paving. Extend one bay inwards over the end of a spiral."""
    m = Mesh()
    half = math.pi/12
    ap = works.SIDES_OF[12]
    inner = ap-1.82 if landing else ap-.17
    # The opening follows the straight chords of the wall. Three joints
    # divide each cap, while the outer rim follows the curve of the mound.
    def point(x, angle, z=0.):
        return (x, x*math.tan(angle), z)

    angles = np.linspace(-half, half, 5)
    edges = [inner, ap+.45, ap+.54]
    for a, b in zip(angles, angles[1:]):
        for i, x in enumerate(edges):
            ya, yb = (edges[i+1],)*2 if i<2 else (outside*math.cos(a), outside*math.cos(b))
            pts = np.array([point(x, a), point(ya, a), point(yb, b), point(x, b)])
            if i == 2:
                # Turf has reclaimed the outer paving. Fold the row at
                # every metre, right up to the exposed cap stones.
                stations = np.linspace(0., 1., 5)
                p = np.stack([(1.-t)*pts[[3,0]]+t*pts[[2,1]] for t in stations])
                uv = np.stack([p[...,1]/4, np.broadcast_to(
                    np.array([.756,.994,.756,.994,.756])[:,None], p.shape[:2])], -1)
                m.grid(COVER, p, uv, .79)
            elif i == 1:
                # Damp flag edges disappear under the sod.
                m.quad(PAVE, *pts, pts[:,:2]/TILE[PAVE],
                       np.outer([.37,.11,.15,.30],[.82,.83,.54]))
            else:
                # The four stones darken on both sides of the joint and
                # under the turf, with one worn strip beside the open well.
                g=bays.rng(f"rim-{a}-{landing}")
                across=np.array([0,.016,.18,.39,.73,.98,1.])[:,None,None]
                line=(1-across)*pts[[0,1]]+across*pts[[3,2]]
                out=np.array([0,.027,.19,.64,.94,1.])[None,:,None]
                top=line[:,0:1]*(1-out)+line[:,1:2]*out
                wear=g.random(top.shape[:2])**2
                top[...,2]-=.004*wear
                top[[0,-1],:,2]=-.009
                shade=np.array([.22,.74,.67,.68,.59,.74,.26])[:,None]
                tide=np.array([.52,1.,.98,.83,.53,.31])[None,:]
                col=(tide*shade*(1-.38*wear))[...,None]*[1.05,1.,.85]
                m.grid(PAVE,top,top[...,:2]/TILE[PAVE],col)
        for x, y, d, mat in ((inner, inner, -.34, TRIM), (ya, yb, -.48, WHITE)):
            pts = [point(x, a), point(y, b), point(y, b, d), point(x, a, d)]
            if mat == WHITE:
                pts.reverse()
            m.quad(mat, *pts, [(0., .24), (.19, .24), (.19, .14), (0., .14)], .88)
        ground = np.array([point(inner, a), point(ya, a), point(yb, b), point(inner, b)])
        m.hull(np.vstack((ground, ground-(0., 0., .34))))
        if landing:
            m.quad(WHITE, *(ground[::-1]-(0., 0., .34)), col=.65)
    if landing:
        for a in (-half, half):
            p = [point(inner, a), point(ap, a), point(ap, a, -.34), point(inner, a, -.34)]
            m.quad(WHITE, *(p if a > 0 else p[::-1]), col=.78)
    return m


def arch_leaves(span=5.52, seed=4, veins=False):
    """Nested stone lotus leaves. The second rank stands in the first's gaps."""
    m, g = Mesh(), bays.rng(f"calyx{seed}")
    g2 = bays.rng(f"leaf-lichen-{seed}")
    detail = Mesh()
    for x in (-span/2, span/2):
        bays.spun(m, (x, 0, -.48), [(.91, 0, "plain"), (.91, .55, "plain"),
                                     (.946, .59, "mould"), (.94, .685, "mould"),
                                     (.89, .75, "plain"), (.56, .76, "plain")], 32,
                  col=(.84,.76,.63))
        for tier in range(2):
            for i in range(8):
                a = (i+.5*tier)*math.pi/4+.09
                d = np.array([math.cos(a), math.sin(a), 0.])
                t = np.array([-d[1], d[0], 0.])
                # A folded midrib, a hollow and a rolled rim. The edge
                # continues back into the round shank, under the next leaf.
                scale = (1.09 if tier else .61)*g.uniform(.94,1.06)
                p = []
                for z, w, r in ((0.,.21,.84), (.22,.31,.88), (.43,.335,.89),
                                (.63,.29,.9), (.82,.18,.91), (.965,.045,.88), (1.,.008,.61)):
                    centre = (x,0.,.205+z*scale)
                    fold = min(1.,w/.17)
                    s = np.array([-1.,-.99,-.89,-.74,-.14,0.,.14,.74,.89,.99,1.])
                    radii = r-.111*tier + fold*np.array([0.,-.025,.025,-.037,.004,.05,.004,-.037,.025,-.025,0.])
                    radii -= (s*w)**2*.59
                    radii[[0,-1]] = .525
                    p.append(centre+radii[:,None]*d+(s*w+.048*z*(1-2*tier))[:,None]*t)
                grid = np.asarray(p)
                along = np.cumsum(np.linalg.norm(np.diff(grid,axis=1),axis=2),axis=1)
                uv = np.stack([np.pad(along,((0,0),(1,0)))/4+.29*i, grid[...,2]/4],-1)
                tone = np.outer([.44,.76,.92,1.,1.,1.,.58],
                                [.36,.78,1.14,.76,.92,1.07,.92,.76,1.14,.78,.36])
                stain=np.clip((g2.uniform(.13,.28)+.05*g2.normal(size=tone.shape)-grid[...,2]*.24)*3.,0,1)
                tone=tone[...,None]*(1.,.89,.71)*(1.-stain[...,None]*[.73,.59,.85])
                m.grid(WHITE, grid, uv, tone)
                if veins:
                    # Turn both arrises into a rolled lip veined dark at the root.
                    from bloom_ay import bead
                    for j in (2,8):
                        bead(detail,grid[:6,j]+d*.006,.022,WHITE,d,
                             [.34,.62,.97,1.,.84,.55],[.88,1.,1.,.88,.69,.13],n=5)
                    bead(detail,grid[:6,5]+d*.004,.015,WHITE,d,
                         [.31,.48,.61,.72,.79,.61],[1.,.94,.83,.62,.46,.11],n=4)
    return detail if veins else m


def _horn(span, height, sign, seed):
    """Ruled flutes converge above the spur. Return the surface for its lichen too."""
    g = bays.rng(f"tusk{sign}-{seed}")
    x = sign*span/2
    stations = [0.,.111,.174,.249,.334,.409,.488,.567,.603,.626,.643,
                .653,.659,.67,.692,.72,.754,.791,.826,.858,.889,.917,.941,.96,.981,1.]
    # The inner half of the section is a succession of hollow channels
    # and narrow beads, with a knife edge at the first turn into the arch.
    half = [0,13,26,39,52,65,76,84,88,91,96,106,111,115,119,127,134,141,149,165,180]
    angle = np.radians(half+[360-a for a in half[-2::-1]])
    profile = [1.,1.,1.,1.,1.,1.,1.,1.,1.02,1.,.83,.78,.91,1.,.93,.76,.81,1.,.97,.83,1.]
    radii = np.array(profile+profile[-2::-1])
    hoop, light, joints, bones = [], [], [], []
    for f in stations:
        # Nearly straight at the foot, with an accelerating turn into the break.
        z = height*f*(1 if sign>0 else .992)
        centre = np.array([x*(1-.088*f*f-.78*f**5), 0., z])
        t = unit([x*(-.176*f-3.9*f**4),0.,height])
        across = np.array([sign*t[2], 0., -sign*t[0]])
        r = .733-.20*f-.205*f**8
        beak = np.interp(f,[0,.567,.603,.626,.643,.653,.659,.67,.692,.72,.754,.826,.917,1],
                         [0,0,.024,.072,.16,.28,.45,.473,.446,.383,.301,.139,.02,0])
        inward = np.clip(-np.cos(angle),0.,1.)
        off = radii*np.cos(angle)*r - beak*inward**.65
        ring = off[:,None]*across + (radii*np.sin(angle)*r)[:,None]*(0.,sign,0.)
        erosion = max(0., (f-.84)/.16)**1.6
        wear = g.random(len(angle))**3
        wear[-1] = wear[0]
        ring *= (1-(.012+.23*erosion)*wear)[:,None]
        if f == 1.:
            ring += (.13*np.cos(angle*2+sign)-.21*wear)[:,None]*t
        tone = radii**2.9*(1.-wear*(.062+.42*erosion))
        if f in (.249,.409,.567):
            joints.append(len(hoop)+1)
            for j, (shrink, shade) in enumerate(((1.,.91),(.968,.25),(1.,.92))):
                hoop.append(centre+(j-1)*.019*t+ring*shrink)
                light.append(tone*shade)
        else:
            hoop.append(centre+ring)
            light.append(tone*(.53 if f<.12 else 1.))
        bones.append(hoop[-1][[0,5,10,15,20,25,30,35]])
    return np.array(hoop), np.array(light), joints, bones, t


def split_arch(span=5.52, height=9.25, seed=4):
    """Continuous split crown with three fine joints below each spring."""
    m, g = Mesh(), bays.rng(f"split{seed}")
    for sign in (-1,1):
        p, light, joints, bones, t = _horn(span,height,sign,seed)
        m.solid((sign*span/2,0,.11),(1.61,1.61,1.05))
        for lo, hi in zip(bones,bones[1:]):
            m.hull(np.vstack([lo,hi]))
        length = np.r_[0., np.cumsum(np.linalg.norm(np.diff(p.mean(1),axis=0),axis=1))]
        run = np.r_[0., np.cumsum(np.linalg.norm(np.diff(p[6],axis=0),axis=1))]
        uv = np.stack(np.broadcast_arrays(run[None,:]/TILE[WHITE]+.27*sign,
                                           length[:,None]/TILE[WHITE]),-1)
        m.grid(WHITE,p,uv,light[...,None]*(1.,.885,.69))
        jag(m, WHITE, p[-1,:-1], t, g, .17, .67)
    return m


def arch_growth(span=5.52, height=9.25, seed=4):
    """Torn moss plates follow the actual fracture and the wet stone seams."""
    from lite.cover import moss
    from sheets import stains
    from stock import LOCKS, WASH

    m, g = Mesh(), bays.rng(f"lichen{seed}")
    cells = stains.cells()
    for sign in (-1,1):
        p, _, joints, _, _ = _horn(span,height,sign,seed)
        n = unit(np.cross(np.gradient(p,axis=1),np.gradient(p,axis=0)))
        def patch(lo, hi, j, w, cell):
            where = np.s_[lo:hi, np.arange(j,j+w)%40]
            u,v,s,t = cells[cell]
            uv = np.stack(np.meshgrid(np.linspace(u,s,w),np.linspace(v,t,hi-lo)),axis=-1)
            surface = p[where]+.007*n[where]
            if hi-lo == 5:
                # The long sides of a stone extend far past the damp joint.
                # Keep the stain close to it with an irregular lower edge.
                for i in (0,-1):
                    inner = 1 if i==0 else -2
                    surface[i] = surface[inner]+g.uniform(.15,.52,(w,1))*(surface[i]-surface[inner])
            m.grid(WASH,surface,uv,1.38)
        stems = []
        for joint in joints:
            for k in range(5):
                j = int(g.integers(-10,10))
                patch(joint-2,joint+3,j,4,g.choice(['moss','moss-2']))
                stems.append(p[joint-1,j]+.026*n[joint-1,j])
        moss(m,stems,LOCKS,seed*3+sign,long=(.045,.17),wide=(.045,.105),col=1.48)
        stems.clear()
        for k in range(17):
            lo = int(g.integers(len(p)-10,len(p)-2))
            j = int(g.integers(-11,8))
            patch(lo,min(lo+4,len(p)),j,6,g.choice(['moss','moss-2']))
        # Where the break is silhouetted, root each beard under a cushion.
        # The crown of the cushion is rough stone with a damp green stain.
        for i in range(len(p)-8,len(p)):
            for j in range(-9,10):
                if g.random()>.22:
                    continue
                out=n[i,j]
                side=unit(p[i,j+1]-p[i,j-1])
                along=unit(np.cross(out,side))
                r=g.uniform(.031,.089)
                a=np.linspace(0,math.tau,9)
                u=np.array([1.,.91,.63,.07])[:,None]
                high=np.array([-.32,.065,.19,.33])[:,None]
                ridge=g.uniform(.45,1.32,(4,9))
                ridge[:,-1]=ridge[:,0]
                at=p[i,j]
                q=at+r*((ridge*u*np.cos(a))[...,None]*side+
                        (ridge*u*np.sin(a))[...,None]*along*1.81+
                        (ridge*high)[...,None]*out)
                uv=np.stack([u*np.cos(a),u*np.sin(a)],2)*.17+.62
                col=g.uniform(.69,1.22,(4,9))*np.array([.26,.47,.78,.93])[:,None]
                m.grid(WHITE,q,uv,col[...,None]*[.25,.38,.064])
                m.poly(WHITE,q[-1,:-1],col=[.29,.39,.09])
                if abs(out[2])<.66:
                    stems.append(at+r*.09*out)
        moss(m,stems,LOCKS,seed*3+sign,long=(.064,.21),wide=(.018,.062),col=1.22)
    return m


def _watcher(m, neck, axis, s, seed):
    """An eye inside a carved spindle. The outer eye is narrower and slants back."""
    from stock import SILVER
    a = np.linspace(0,math.tau,25)
    ca, sa = np.cos(a), np.sin(a)
    def ring(x,z,depth):
        z = z+.311
        return neck+z[:,None]*axis+np.stack([s*x,s*(.093+depth)+.24*z*z,z*0],axis=1)

    # The eye points up the grain, its ends hooked off to either side.
    def lid(w,h,d):
        pinch=(.38,.09,.61,.28)[seed%4]
        rake=(.14,-.19,.0,.21)[seed%4]
        return ring(w*ca*(1-pinch*abs(sa))+s*rake*h*sa,h*sa,d)
    def circle(r,d):
        wear = .004*np.cos(5*a+.57*seed)**3
        return ring((r+wear)*ca*(1.,.85,.67,.94)[seed%4],
                    (r+wear)*sa*(1.,1.18,1.47,.88)[seed%4],d+.32*wear)

    def cut(lo,hi,tone,metal=False):
        grid = np.stack([lo,hi])
        stock, row = (SILVER,"worn") if metal else (W,"beam1")
        scale=1. if metal else 1.77
        uv = np.stack([scale*grid[...,2]/stock.metres,stock.v(row,.5+3.9*(grid[...,0]-neck[0]))],-1)
        m.grid(stock.mat,grid,uv,tone*np.array([1.,.78,.38]) if metal else tone,back=True)
    h = (.209 if s>0 else .187)+.008*(seed%3)
    # V-cut inside the lip, then a low domed boss held by a scalloped bezel.
    teeth = np.arange(len(a))%2
    rim = [lid(.112,h+.019,-.018),lid(.107,h+.009,.007),
           lid(.097,h-.006,.019),lid(.088,h-.025,.016),
           lid(.079,h-.044,.005),lid(.070,h-.063,.014),
           circle(.059+.008*teeth,.009),circle(.055,.019),
           circle(.047,.016),circle(.041,.029),circle(.029,.04),
           circle(.021,.023),circle(.018,.012)]
    for j,tone in enumerate([.2,1.7,1.29,.21,1.32,.69,1.6,.19,1.14,1.56,1.23,.12]):
        cut(rim[j],rim[j+1],tone,j in ((1,8,9,10),(2,3,9),(4,7,8),(2,5,10))[seed%4])
    # Short radial knife cuts continue out of the silver seat. Let each
    # terminate at a different depth in the wood below the lid.
    for j in range(seed%2,24,2):
        tooth=[]
        for row,w in zip((7,6,5,4),(.04,.21,.11,.018)):
            here=rim[row][j]
            q=here+np.array([0,s*.002,0])
            tooth.append([q+w*(1+.38*math.sin(j*4+seed))*(rim[row][(j+d)%24]-here) for d in (-1,1)])
        tooth=np.array(tooth)
        uv=np.stack([tooth[...,2]/W.metres,W.v("edge",.5+3*(tooth[...,0]-neck[0]))],-1)
        m.grid(W.mat,tooth,uv,.13 if j%4<2 else 1.62,back=True)
    m.poly(W.mat,rim[-1][-2::-1],col=.11)
    for j in range(1,24):
        if j in (6,12,18):
            continue
        # Taper the facets towards the hooked tips of the eyelid.
        off = np.array([0,s*.001,0])
        groove = np.array([[r[j]+off+(r[j+b]-r[j])*w for b in (-1,1)]
                           for r,w in zip(rim[1:5],(.035,.17,.12,.015))])
        uv = np.stack([groove[...,2]/W.metres,
                       W.v("beam1",.5+3*(groove[...,0]-neck[0]))],-1)
        m.grid(W.mat,groove,uv,.22,back=True)


def _unlay(m, path, radius, colour, taper, sides=3):
    """Carry each dangling ply from the core to its fine broken end."""
    path=np.asarray(path)
    strand=Mesh()
    craft.rope(strand,path,radius,F,sides=sides,col=colour,tail=False)
    # The rope maker sets U to distance along the ply. Taper each ring
    # about its centre, leaving the twisted fibre coordinates intact.
    length=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(path,axis=0),axis=1))]
    for p,uv,c,n in strand.parts[F.mat]:
        ring=np.abs(uv[...,0,None]*F.metres-length).argmin(axis=-1)
        centre=path[ring]
        p[:]=centre+(p-centre)*np.asarray(taper)[ring,None]
    m.add(strand)


def ward(h=2., carved=True, seed=0):
    """An inward leaning, split timber with an eye on either side of the blade."""
    m, g = Mesh(), bays.rng(f"ward{seed}")
    axis = np.array([g.uniform(-.07,.07),g.uniform(.14,.30),1.])
    neck = axis*(h-.61)
    # Deep checks run out at different heights on the four quarters.
    rows = np.linspace(-.54,h-.55,8)
    p, light = [], []
    for z in rows:
        points, tones = [], []
        for i in range(4):
            d = np.array([math.cos(math.pi*i/2),math.sin(math.pi*i/2),0.])
            t = np.array([-d[1],d[0],0.])
            r = .102-.012*z/h
            split = (.012+.007*(seed%5))*math.sin(z*(1.9+.6*seed)+i+seed)
            w = g.uniform(.002,.016)
            for u,v,c in [(-.068,0.,.91),(split-w,.003,1.),(split,-2*w,.14),
                          (split+w,.001,.86),(.068,0.,1.04)]:
                points.append(axis*z+d*(r+v)+t*u)
                tones.append(c)
        p.append(points+[points[0]])
        light.append(tones+[tones[0]])
    # Each of the four sawn faces has its own straight grain. Do not
    # interpolate the last corner back across the other three quarters.
    for j in range(0,20,5):
        band=np.stack(np.broadcast_arrays(rows[:,None]/W.metres+j*.13,
                        W.v("beam0",[.05,.27,.4,.56,.81,.96])),-1)
        m.grid(W.mat,np.asarray(p)[:,j:j+6],band,
               np.array(light)[:,j:j+6,None]*(.97,.88,.77),False)
    rows = [(-.06,.094,.087),(.067,.108,.091),(.16,.139,.093),(.31,.158,.093),
            (.43,.137,.092),(.52,.093,.077),(.584,.037,.035),(.61,.008,.008)]
    path = np.array([neck+z*axis+(0.,z*z*.24,0.) for z,_,_ in rows])
    section = np.array([[-1,0],[-.73,-1],[.73,-1],[1,0],[.73,1],[-.73,1],[-1,0]])
    points = np.array([c+np.pad(section*(w,d),((0,0),(0,1)))
                       for c,(_,w,d) in zip(path,rows)])
    for j in range(6):
        uv = np.stack(np.broadcast_arrays(path[:,2:3]/W.metres,W.v("beam1",[.06,.94])),-1)
        m.grid(W.mat,points[:,j:j+2],uv,.93 if j in (1,4) else .66)
    m.poly(W.mat,points[-1,:-1],col=.8)
    if carved:
        for s in (-1,1):
            _watcher(m,neck,axis,s,seed)
        # Fish-scale cuts go round the arris. Follow the taper of the
        # blade so the heel of each scale sinks into the timber.
        for side in (0,2,3,5):
            for z in np.linspace(.093,.496,10):
                z += g.uniform(-.006,.006)
                grid = []
                chip=g.uniform(.47,1.1)
                for dz,relief in [(-.009,-.008),(0.,.012),(.014,.015),(.053,-.007)]:
                    line = []
                    for u in (0.,.28,.68,1.):
                        f = u if side in (0,3) else 1-u
                        level = z+dz+.039*(1-f)**2-.008*math.sin(f*math.pi)
                        k = min(len(rows)-2,np.searchsorted(path[:,2],neck[2]+level)-1)
                        v = (level-rows[k][0])/(rows[k+1][0]-rows[k][0])
                        a = points[k]*(1-v)+points[k+1]*v
                        q = a[side]*(1-u)+a[side+1]*u
                        normal = unit(np.cross(a[side+1]-a[side],axis))
                        line.append(q+normal*(relief*chip-.077*(u-.5)**2))
                    grid.append(line)
                grid = np.array(grid)
                uv = np.stack(np.broadcast_arrays(grid[...,2]*1.28+g.random(),
                             W.v("edge",np.linspace(.07,.93,4))),-1)
                tone = np.outer([.24,.52,1.13*chip,.68],[.47,1.,1.06,.57])
                m.grid(W.mat,grid,uv,tone[...,None]*(1.,.91,.72),False)

    # One continuous winding. The last turn crosses the ones below it.
    turns = (4,2,5,3,2)[seed%5]
    straw = np.array([1.51,1.18,.81])*(1.17,.84,.97,1.26,.72)[seed%5]
    winding = []
    corners = [(.069,.11),(-.07,.11),(-.109,.068),(-.11,-.068),
               (-.067,-.11),(.067,-.11),(.11,-.068),(.11,.069)]
    for i in range(turns*8+1):
        x,y = corners[i%8]
        z = (i/8-turns*.5)*.031+.126*x+.078*y+g.uniform(-.006,.006)
        winding.append(neck+z*axis+np.array([x,y,0])*g.uniform(.98,1.04))
    craft.rope(m,winding,.017,F,sides=6,col=straw)
    for s in (-1,1):
        end = neck+(s*.064,s*.136,0.)
        tie = [neck+(-s*.11,s*.053,.052),neck+(-s*.087,s*.114,.037),
               neck+(-s*.036,s*.151,.009),end+(0.,s*.006,-.043),
               neck+(s*.119,s*.08,-.036),neck+(s*.113,-s*.066,.032),
               neck+(s*.121,s*.035,.055),end+(.021*s,0.,.021),end]
        # The free end leaves the knot sideways, then falls under its
        # own weight. Unlay three tapered plies along the final handspan.
        drop = g.uniform(.26,.58)
        lead = g.uniform(-.09,.1)
        def fall(f):
            return end+(s*.058*(1-math.exp(-9*f))+lead*f*f,
                        s*(.03*math.sin(4*f)+.048*f),-drop*f)
        tie.extend(fall(f) for f in (.055,.15,.32,.5,.63))
        # Round the turns of the knot before the rope falls free.
        loop=np.array(tie[:9])
        bends=np.stack([.72*loop[:-1]+.28*loop[1:],.28*loop[:-1]+.72*loop[1:]],1)
        tie=[loop[0],*bends.reshape(-1,3)[1:-1],*tie[9:]]
        craft.rope(m,tie,.016,F,col=straw*1.12)
        for strand in range(3):
            tail=[]
            for f in np.linspace(0.,1.,8):
                a=math.tau*(strand/3+.86*f)
                r=.005+.005*f+.021*f**4
                tail.append(fall(.57+.43*f)+(r*math.cos(a),r*math.sin(a),-.019*strand*f))
            _unlay(m,tail,.012,straw*(1.31-.19*strand),[1.,1.,.91,.84,.78,.69,.46,.09])
            if strand==1:
                tie.extend(tail)
        # A hitch and a shorter, unlaid end beside the long tail.
        hitch = [end+(s*x,s*y,z) for x,y,z in
                 [(-.022,-.032,-.05),(-.019,.012,-.024),(-.012,.014,.017),
                  (.017,.008,.023),(.039,.007,.002),(.043,.036,-.017),
                  (.018,.053,-.028),(-.009,.037,-.018),(-.022,.022,-.059),
                  (-.018,.043,-.107),(-.029,.038,-.152)]]
        _unlay(m,hitch,.011,straw*1.22,[1.]*8+[.93,.74,.29],sides=5)
        for tail in (tie,hitch):
            for i in range(3):
                a = i*math.tau/3
                length = g.uniform(.038,.159)
                # Start inside a still-intact ply before the last taper.
                root = .63*tail[-1]+.37*tail[-2]
                spray = [root+(r*math.cos(a+2*f),r*math.sin(a+2*f),-f*length)
                         for r,f in [(0.,0.),(.004,.24),(.014,.57),(g.uniform(.019,.05),1.)]]
                _unlay(m,spray,g.uniform(.002,.0048),straw*g.uniform(.8,1.42),[1.,.84,.53,.08])
        for i in range(turns):
            k = i*8+(3 if s>0 else 7)
            q = winding[k]+g.uniform(.0,.85)*(winding[k+1]-winding[k])
            out = unit(q-neck)
            t=np.linspace(0.,1.,4)[:,None]
            loose=q+out*g.uniform(.012,.046)*np.sin(2.36*t)
            loose+=t*(g.uniform(-.021,.024),0.,-.014)+t*t*(0.,0.,-g.uniform(.027,.105))
            _unlay(m,loose,.0028,straw*1.3,[1.,.78,.48,.08])
    m.hull(np.vstack([p+np.array([[-.11,-.1,0.],[.11,-.1,0.],[.11,.10,0.],[-.11,.10,0.]])
                      for p in (-axis*.25,path[-1])]))
    return m


def fan(x0, y0, x1, y1, high, seed=1, flood=False):
    """Silt with wet green edges. 'high' includes the local ground height."""
    m = works.silt(x0, y0, x1, y1, high, seed, -9, step=.245 if flood else .7)
    for p, _, c, _ in m.parts[SILT]:
        x, y = p[..., 0], p[..., 1]
        r = np.hypot((x-(x0+x1)/2)/(x1-x0), (y-(y0+y1)/2)/(y1-y0))
        if not flood:
            wet=np.clip((r-.10)*4.6+.075*np.sin(2*x+y),0.,1.)[...,None]
            c *= (1.-wet)*(.94,.83,.72)+wet*(.14,.22,.084)
        else:
            wet = np.clip((r-.15)*5.+.19*np.sin(2*x+y), 0., 1.)[...,None]
            c *= (1.-wet)*(.94,.83,.72)+wet*(.36,.41,.22)
            # Flood deposits sort by height, with small fragments left on
            # the exposed ridges. Sample the actual triangles for each foot.
            z = p[...,2]+.055*np.sin(4*x+1.4*y)
            c *= np.interp(z,[.55,.67,.71,.85,1.,1.08,1.10,1.37,1.41,1.8],
                           [.55,1.52,.86,1.35,1.2,1.64,.90,1.25,1.59,1.12])[...,None]
            g = bays.rng("wash"+str(seed))
            for tri in p:
                point = tri.mean(0)
                if point[2] < .56 or g.random() > .067:
                    continue
                size = g.uniform(.055,.21)
                bays.block(m,point-(0,0,size*.18),g,size,
                           DARK if g.random()<.77 else WHITE,g.uniform(.42,.93))
    return m


def chips(seed=0):
    """Worn fragments at the waterline, set into the soil."""
    m, g = Mesh(), bays.rng(f"chip{seed}")
    for i in range(4):
        a = i*math.tau/4+seed
        r = .16*i
        bays.block(m, (r*math.cos(a), r*math.sin(a), -.046), g,
                   .39-.065*i, DARK if i or seed % 2 else WHITE, .76, solid=i == 0)
    return m


def heel(right=False, seed=4):
    """Tufts of lichen rooted in the open joints of the two plinths."""
    from roots_ay import _wash, _ivy, direction, lock
    g=bays.rng(f"calyx-wash-{seed}")
    # Either pad can be reused on a free pier. Advance the seed through
    # the first pad on the right so the two have distinct runs of moss.
    for _ in range(2 if right else 1):
        m=Mesh()
        cover=bays.m_cover(m)
        for i in range(14):
            a=i*math.tau/14+g.uniform(-.24,.24)
            f=direction(a)
            t=direction(a+math.pi/2)
            _wash(cover,g,(0,0,.061)+f*.928,t,-f,.58,g.uniform(.19,.32))
            start=(0,0,.221)+f*.935
            for _ in range(6):
                p=start+t*g.uniform(-.2,.2)
                w=t*g.uniform(.021,.097)
                lock(cover,p-w,p+w,.035*f-(0,0,g.uniform(.06,.18)),
                     'beard',bow=.026,N=f,col=1.36)
            if i%3==1:
                _ivy(m,g,start,f,.156,.14)
    return m
