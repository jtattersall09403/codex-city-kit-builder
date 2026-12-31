"""Fluted marble over the lotus feet. The sweep and bearing belong to ward_ay."""
import numpy as np

import bays
import ward_ay
from lite.cover import moss
from lite.mesh import Mesh, TILE
from sheets import stains
from stock import WHITE, WASH, LOCKS, unit


def _surface(sign, seed, span, height):
    p, light, joints, bones, t = ward_ay._horn(span, height, sign, seed)
    g = bays.rng(f"spall-{seed}-{sign}")
    # Replace the old toothed fan with two broken lips, a deep rent between
    # them. Warp several stations together so the break cuts across the grain.
    p[-1] = p[-2]+.25*t
    light[-1] = light[-2]
    spacing = np.linalg.norm(np.diff(p, axis=0), axis=-1).mean(1)
    nums = np.maximum(1, np.ceil(spacing/.103).astype(int))
    rows = np.r_[0, nums.cumsum()]
    joints = rows[joints]
    v = np.interp(np.arange(rows[-1]+1), rows, np.arange(len(p)))
    # Broad outer shoulder, two raised lips and a fine fillet either side
    # of the deep channels. Concentrate the cuts on the exposed shoulder.
    steps = np.r_[np.full(7,5),np.full(13,2)]
    cols = np.r_[0,np.r_[steps,steps[::-1]].cumsum()]
    u = np.interp(np.arange(cols[-1]+1),cols,np.arange(41))
    shape = len(v),len(u)
    def noise():
        a = g.random(shape)
        a[:,-1] = a[:,0]
        return a

    s = np.sin(np.pi*u)
    U = u + .072*s*(noise()-.5)
    V = v[:,None]+np.abs(np.sin(np.pi*v[:,None]))*(noise()-.5)*.31
    def sample(a):
        i,k = np.minimum(V.astype(int),len(p)-2),np.minimum(U.astype(int),39)
        def mix(x,y,f):
            return x+(y-x)*(f[...,None] if a.ndim==3 else f)
        return mix(mix(a[i,k],a[i,k+1],U-k),mix(a[i+1,k],a[i+1,k+1],U-k),V-i)
    q, tone = sample(p), sample(light)
    axis = unit(np.gradient(q.mean(1),axis=0))
    r = q-q.mean(1)[:,None]
    radial = unit(r-(r*axis[:,None]).sum(-1)[...,None]*axis[:,None])
    a = np.minimum(U,40-U)
    outer = np.clip((11-a)/4,0,1)
    weather = np.clip((V-18)/13,0,1)
    cut = np.interp(a,[0,4,4.4,4.6,5.2,5.6,6.4,6.8,7,7.5,8,9,10,12,13,14,16,17,18,19,20],
                      [0,0,.019,.018,-.021,-.012,-.012,.021,.023,-.013,.026,0,-.027,-.022,.017,-.012,-.025,.024,0,-.036,.012])
    # Chip along the grain. A few larger losses bridge two adjacent flutes.
    pits = noise()**22
    pits = np.maximum(pits,.53*np.roll(pits,1,0))
    pits = np.maximum(pits,.36*np.roll(pits,-1,1))
    for _ in range(52):
        i = g.integers(len(v)//5,len(v))
        j = g.integers(len(u))
        d = ((V-v[i])/g.uniform(.33,1.6))**2 + ((U-u[j])/g.uniform(.45,1.7))**2
        pits += np.clip(1-d,0,1)*noise()*1.2
    pits = np.clip(pits,0,1)
    wear = (.024+.027*outer+.055*weather**2)*pits
    depth = cut+(noise()-.5)*(.004+.009*outer+.024*weather**3)-wear
    depth *= np.clip(V-1,0,1)
    q += radial*depth[...,None]
    gap = np.abs(a-8.3+.52*np.sin(U*2+sign))
    split = np.clip(1.55-gap*.71,0,1)
    slip = .047*np.sin(2.1*U)+.045*np.sin(.81*U+sign)+.068*(noise()-.55)
    shift = (.067+.037*sign-.22*split+.74*slip)*np.clip((V-27)/4,0,1)
    q += shift[...,None]*t
    tone *= np.clip(1+cut*5, .7,1.12)*(1-.72*pits)*(.91+.18*noise())
    tone *= 1-weather**2*(.14+.42*split+.19*noise())
    # Capillarity at the joints. Narrow, long green runs below the outer
    # high points drain into the moulding, with different courses per shaft.
    wet = weather**2*outer*(.24+.5*noise())
    for number,joint in enumerate(joints):
        for j in (*g.integers(2,41,4),*g.integers(len(u)-40,len(u)-2,4)):
            h = np.arange(len(v))[:,None]-joint
            d = np.abs(np.arange(len(u))-j+.7*np.sin(.65*h))
            wet += (.23 if (number+sign)%3==0 else 1.)*np.exp(-d/g.uniform(.6,3)-abs(h)/np.where(h>0,1.6,g.uniform(2,9)))
    wet = np.clip(wet*(.48+.94*noise()),0,1)
    col = tone[...,None]*[1.,.87,.68]*(1-wet[...,None]*[.79,.69,.88])
    # The bedding planes follow the assembled courses. Fractures are wider
    # than the remaining green hairline, chiefly where an arris is exposed.
    for k in joints:
        where = slice(k-1,k+2)
        spall = g.random((3,len(u)))**4
        spall += .68*np.roll(spall,1,axis=1)
        offset = g.uniform(-.009,.009,(1,len(u)))
        q[where,:,2] += offset+np.array([-.022,0.,.022])[:,None]*spall
        q[where] -= radial[where]*(.033*spall)[...,None]
        stain = np.clip(.17+.47*spall+.34*g.random(spall.shape),0,.87)
        if (k+sign)%3 == 0:
            stain *= .36
        col[where] *= 1.-stain[...,None]*[.77,.62,.89]
    q[:,-1],col[:,-1] = q[:,0],col[:,0]
    run = np.r_[0.,np.cumsum(np.linalg.norm(np.diff(q[8],axis=0),axis=1))]
    uv = np.stack(np.broadcast_arrays(run/TILE[WHITE]+.27*sign,
                      np.interp(V,np.arange(len(p)),np.r_[0.,spacing.cumsum()])/TILE[WHITE]),-1)
    return q,uv,col,joints,bones,t


def _fracture(m,q,t,g):
    # Three descending shelves around a dark crystalline core.
    ring = q[-1]
    c = ring[:-1].mean(0)
    f = np.array([1.,.88,.79,.71,.49,.38,.12])[:,None]
    offset = np.array([0,.016,-.049,-.084,-.047,-.093,-.118])[:,None]
    rough = g.uniform(-.034,.034,(len(f),len(ring)))
    rough = (rough+np.roll(rough,1,1)+np.roll(rough,-1,1))/3
    rough[:, -1] = rough[:,0]
    rough[0] = 0.
    p = c+f[...,None]*(ring-c)+(rough+offset)[...,None]*t
    # Finish the hollow with a planar plug. Ear clipping the splintered
    # rim directly can discard faces where the stone doubles back.
    a = np.linspace(0,np.pi*2,len(ring))[:,None]
    u = unit(np.cross(t,ring[0]-c))
    p[-1] = c-.134*t+.034*(np.cos(a)*np.cross(u,t)+np.sin(a)*u)
    p[0] = ring
    p[:,-1] = p[:,0]
    uv = np.stack([p[...,1],p @ np.cross(t,[0,1,0])],-1)/TILE[WHITE]
    col = np.clip(.74+rough*4+offset*3.6,.21,.88)
    m.grid(WHITE,p,uv,col[...,None]*[.91,.76,.57],smooth=False)
    m.poly(WHITE,p[-1,:-1],col=.33)


def _pieces(sign, seed=4, span=5.52, height=9.25):
    q,uv,col,joints,bones,t = _surface(sign,seed,span,height)
    q,uv,col = _crumble(q,uv,col,sign,t,bays.rng(f"core-{seed}-{sign}"))
    # One set of smooth normals over the whole sweep. Divide the resulting
    # skin between shop pieces, keeping the joins invisible.
    skin = Mesh()
    skin.grid(WHITE,q,uv,col)
    # In the fractured stone, keep the planes where a flake came away.
    p,_,_,n = skin.parts[WHITE][0]
    face = unit(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]))
    sharp = np.clip((p[...,2]-height*.60)/2.9,0,1)*.69
    n[:] = unit(n*(1.-sharp[...,None])+face[:,None]*sharp[...,None])
    keep,holes = _pockmarks(skin,q,joints,bays.rng(f"pits-{seed}-{sign}"))
    stride = 2*(q.shape[1]-1)
    parts = {}
    rows = 12
    cuts = np.flatnonzero(~keep[::2])//(q.shape[1]-1)
    for i,start in enumerate(range(0,len(q)-1,rows)):
        m = Mesh()
        sl = slice(start*stride,(start+rows)*stride)
        m.tris(WHITE,*(a[sl][keep[sl]] for a in skin.parts[WHITE][0]))
        where = (cuts//rows == i).repeat(18)
        m.tris(WHITE,*(a[where] for a in holes.parts[WHITE][0]))
        parts[f"Flute{i}"] = m
    parts["Flute0"].solid((sign*span/2,0,.11),(1.61,1.61,1.05))
    for lo,hi in zip(bones,bones[1:]):
        z = np.mean([lo[:,2],hi[:,2]])
        i = np.argmin(abs(q.mean(1)[:,2]-z))
        parts[f"Flute{min(i,len(q)-2)//rows}"].hull(np.vstack([lo,hi]))
    m = Mesh()
    _fracture(m,q,t,bays.rng(f"cleave-{seed}-{sign}"))
    parts["Cleft"] = m
    parts.update(_life(q,joints,seed,sign))
    return parts


def crown(P,x,y,z):
    """Two opposed sweeps at the origin of ward_ay.arch_leaves."""
    for side,sign in (("L",-1),("R",1)):
        for name,m in _pieces(sign).items():
            P.put(f"AyHorn{side}{name}",lambda m=m:m,x,y,z)


def _pad(m,g,at,n,side,r):
    """An undercut cushion with an olive underside and a torn ochre top."""
    up = unit(np.cross(n,side))
    side = np.cross(up,n)
    a = np.linspace(0,np.pi*2,9)
    f = np.array([1.,.93,.51,.11])[:,None]
    h = np.array([-.31,.08,.32,.36])[:,None]
    rough = g.uniform(.61,1.29,(4,len(a)))
    rough[:,-1] = rough[:,0]
    u = rough*f*np.cos(a)
    v = rough*f*np.sin(a)*g.uniform(.65,1.44)
    p = at+r*(u[...,None]*side+v[...,None]*up+(h*rough)[...,None]*n)
    # Use the feathered moss cell across the mound. At its perimeter the
    # alpha falls away into the stain that occupies the same stone seam.
    x,y,X,Y = stains.cells()["moss" if g.random()<.52 else "moss-2"]
    centre = np.array([(x+X)/2,(y+Y)/2])
    uv = np.stack([np.cos(a)*f,np.sin(a)*f],-1)*.116+centre
    colour = np.array([1.45,1.52,1.06])*g.uniform(.87,1.18,3)
    tone = np.array([.38,.86,1.12,1.06])[:,None]*rough
    m.grid(WASH,p,uv,tone[...,None]*colour)
    m.poly(WASH,p[-1,:-1],uv[-1,:-1],col=colour)



def _life(q,joints,seed,sign):
    g = bays.rng(f"watercourse-{seed}-{sign}")
    cells = stains.cells()
    last,around = np.subtract(q.shape[:2],1)
    n = unit(np.cross(np.gradient(q,axis=1),np.gradient(q,axis=0)))
    side = unit(np.gradient(q,axis=1))
    parts = {}
    for upper in (False,True):
        stains_mesh, growth = Mesh(), Mesh()
        roots = []
        def trace(i,j,rows,width,cell):
            lo,hi = max(0,i-rows),min(last,i+1)
            a = np.arange(lo,hi+1)
            b = np.arange(j-width,j+width+1)%around
            take = np.ix_(a,b)
            p = q[take]+n[take]*g.uniform(.004,.009)
            u,v,s,t = cells[cell]
            uv = np.stack(np.meshgrid(np.linspace(u,s,len(b)),np.linspace(v,t,len(a))),-1)
            stains_mesh.grid(WASH,p,uv,g.uniform(1.,1.59))

        if upper:
            # Wind leaves the taller face bare. Growth collects along the
            # broken rim and follows one outer arris back to the shoulder.
            groups = [(last-g.integers(2,32),d*g.integers(5,39))
                      for d in (-1,1) for _ in range(9)]
            groups += [(last-2,j) for j in (-30,-9,16,36)]
        else:
            groups = [(k,d*g.integers(7,39)) for k in joints for d in (-1,1)
                      for _ in range(1 if g.random()<.45 else 2)]

        for i,j in groups:
            # Leave dry shoulders between the damp beds. Stains gather on
            # the lee side of the two horns at different heights.
            if not upper and (i+sign)%3==0 and j*sign>0:
                continue
            trace(i+1,j,g.integers(3,7),g.integers(2,5),g.choice(["moss","moss-2"]))
            if not upper or g.random()<.46:
                rows = g.integers(3,13)
                width = g.integers(1,4)
                cell = g.choice(["run-blue","run-red"])
                trace(i,j,3 if upper else rows,width,"dry" if upper else cell)
            for k in range(3 if upper else 4):
                a = min(last-1,i+g.integers(-2,3)) if upper else i+g.choice([-1,1])
                b = (j+g.integers(-3,4))%around
                r = g.uniform(.041,.126) if upper else g.uniform(.017,.05)
                _pad(growth,g,q[a,b],n[a,b],side[a,b],r)
                if k%2==1:
                    roots.append(q[a,b]+r*.29*n[a,b])
        moss(growth,roots,LOCKS,seed*6+sign+int(upper),long=(.044,.155),wide=(.039,.11),col=1.18)
        end = "Rim" if upper else "Bed"
        parts[end+"Wash"] = stains_mesh
        parts[end+"Moss"] = growth
    # The porous bedding draws water sideways under the raised rim.
    # Keep the wicking narrow and its ends broken.
    for joint in joints:
        stains_mesh = parts["BedWash"]
        for j in (-46,-34,-21,17,29,44):
            trace(joint+1,j+g.integers(-4,5),2,5,g.choice(["moss-2","moss","dry"]))
    # Dry mineral crust on the exposed break, where chisel marks are lost.
    stains_mesh = parts["RimWash"]
    for i in range(14):
        trace(last-g.integers(1,33),g.choice([-1,1])*g.integers(14,52),3,5,"dry")
    return parts


def _pockmarks(skin,q,joints,g):
    """Replace selected skin quads with open, bevelled sockets.

    Locate long failures by walking from the end grain or wet joints. Lone
    smaller chips are more likely on the broad exposed back of the stone.
    The four original corners are unchanged so a depression can cross the
    boundary between two pieces without opening a seam.
    """
    h,w = np.subtract(q.shape[:2],1)
    depth = np.zeros((h,w))
    for i in (*joints,h,h):
        for direction in (-1,1):
            j = g.integers(11,43)*direction
            drift = g.choice([-1,1])
            n = g.integers(5,12)
            for k in range(n):
                depth[i-2-k,j] = g.uniform(.02,.042)*(1-.7*k/n)
                j += g.choice([0,drift,-drift],p=[.43,.46,.11])
    i = g.integers(11,h,161)
    j = g.integers(-46,46,len(i))
    depth[i,j] = g.uniform(.009,.033,len(i))
    # Dense pinholes below the cleft, where the polishing has gone.
    i = g.integers(h-22,h,112)
    j = g.integers(23,w-22,len(i))
    depth[i,j] = g.uniform(.014,.046,len(i))
    # Smaller impacts on exposed ribs and shoulders extend right to the
    # lower courses. The outer flutes have lost much of their polish.
    i = g.integers(13,h-14,272)
    j = g.integers(17,57,len(i))*g.choice([-1,1],len(i))
    depth[i,j] = g.uniform(.014,.047,len(i))
    selected = depth.ravel()>0
    vertices,uv,col,norm = skin.parts[WHITE][0]
    def boundary(a):
        return a.reshape(h*w,6,-1)[selected][:,[0,1,2,5]]
    p,t,c = map(boundary,(vertices,uv,col))
    n = unit(np.cross(p[:,2]-p[:,0],p[:,3]-p[:,1]))
    amount = depth.ravel()[selected,None,None]
    width = g.uniform(.34,.92,p.shape[:2])[...,None]
    # Place the bite off-centre against one edge, with one damaged corner.
    bias = g.uniform(.12,1.,width.shape)
    width[np.arange(len(p)),g.integers(0,4,len(p))] *= .49
    bottom = g.uniform(.27,.77,p.shape[:2])[...,None]
    def inward(r):
        centre = (r*bias).sum(1,keepdims=True)/bias.sum(1,keepdims=True)
        return np.stack([r,centre+width*(r-centre),centre+width*bottom*(r-centre)],axis=1)
    point = inward(p)
    point[:,1] += .002*n[:,None]
    point[:,2] -= amount*n[:,None]*g.uniform(.72,1.3,width.shape)
    shade = np.stack([c,c*g.uniform(.72,1.16,width.shape),c*g.uniform(.16,.54,width.shape)],axis=1)
    facets = [(0,1,5),(0,5,4),(4,5,9),(4,9,8)]
    index = [[4*(v//4)+(v+j)%4 for v in tri] for j in range(4) for tri in facets]
    index += [[8,9,10],[8,10,11]]
    def cut(a):
        return a.reshape(len(p),12,-1)[:,index]
    fractured = Mesh()
    fractured.tris(WHITE,cut(point),cut(inward(t)),cut(shade))
    return ~selected.repeat(2),fractured


def _crumble(q,uv,col,sign,t,g):
    """At the exposed end the casing has split away from the uncarved heart.

    Lose a short length of each moulding, from the underside first. The
    remaining lips end at different levels on the two halves of the arch.
    """
    count = 19
    shoulder = len(q)-count
    station = np.r_[np.arange(shoulder),np.linspace(shoulder,len(q)-1,count+4)]
    def refine(a):
        i = np.minimum(station.astype(int),len(a)-2)
        return a[i]+(station-i)[:,None,None]*(a[i+1]-a[i])
    q,uv,col = map(refine,(q,uv,col))
    end = q[shoulder:]
    h,w = end.shape[:2]
    j = np.arange(w)[None,:]
    i = np.arange(h)[:,None]
    # The ridges of the intrados roll off into the broken core. Let the
    # outer spine survive further up one arm than on the other.
    inner = np.minimum(j,w-1-j)
    start = 7+2*np.sin(.23*j+sign)+1.8*np.cos(.45*j)-.066*inner
    loss = np.clip((i-start)/9,0,1)
    along = np.clip((i-5)/17,0,1)
    centre = (end[:,0]+end[:,61])*.5
    across = unit(np.cross([0,sign,0],t))
    # Follow the angular distribution of the original unevenly spaced cuts.
    phase = np.interp(inner,[0,5,10,15,20,25,30,35,41,49,55,61],
                      np.radians([0,13,26,39,52,65,76,84,96,115,141,180]))
    phase = .62*phase+.38*inner*np.pi/61
    phase = np.where(j>61,-phase,phase)
    direction = np.cos(phase)[...,None]*across+np.sin(phase)[...,None]*(0,sign,0)
    # Chunks shed along short, oblique bedding cracks. A few broad planes
    # preserve the grain through the smaller pits and fresh facets.
    bedding = np.sin(.81*i+.22*j+sign)+.55*np.cos(1.2*i-.15*j)
    pocket = np.clip(.76*bedding,0,1)
    rough = g.uniform(-1,1,(h,w))
    # A coarse fracture across a thin moulding must lose whole wedges,
    # otherwise closely spaced points shear into needles along the cut.
    grain = .48*rough+.26*(np.roll(rough,1,1)+np.roll(rough,-1,1))
    radius = .47-.224*along-.053*pocket+.031*grain
    underside = np.clip((inner-28)/28,0,1)
    height = .029*np.cos(.46*j+sign)+.009*grain
    if sign>0:
        height -= .206*underside+.104*np.cos(.11*j)
    else:
        height -= .16*np.exp(-((inner-37)/6)**2)+.055*np.sin(.21*j)
    core = centre[:,None]+radius[...,None]*direction+(along*height)[...,None]*t
    end += loss[...,None]*(core-end)
    col[shoulder:] *= 1.-(loss*(.18+.49*pocket-.16*rough))[...,None]*[1.,.98,1.18]
    # Shear passes across the mouldings. A group of short overlapping
    # scallops gives the broken stone crosswise lips and pockets.
    ii,jj = np.indices((h,w))
    shear = np.zeros((h,w))
    for _ in range(57):
        y,x = g.uniform(1,h),g.uniform(0,w)
        width = g.uniform(2.7,8.)
        d = ((jj-x)/width)**2 + ((ii-y+(jj-x)*g.uniform(-.33,.33))/1.38)**2
        shear = np.maximum(shear,np.clip((1-d)*1.9,0,1))
    fade = np.clip(i/4,0,1)
    end += direction*(fade*(.015-.042*shear+.008*rough))[...,None]
    end += t*(fade*g.uniform(-.023,.023,(h,w)))[...,None]
    # Expose fresh limestone. The baked flute shading ceases where the
    # broken core interrupts each carved channel.
    bare = (fade*(.73+.21*loss))[...,None]
    limestone = (.85-.34*shear+.18*rough-.16*pocket)[...,None]*[1.,.83,.61]
    col[shoulder:] = col[shoulder:]*(1.-bare)+bare*limestone
    # At the break the original fillets are spaced more closely than the
    # transverse cuts. Span a whole splinter with a single stone facet.
    # Resample back onto the shared grid for the moss and the closed cap.
    for k in range(1,h):
        stride = 4 if k<11 else 6
        sample = np.r_[0,np.arange(g.integers(2,stride+1),w-2,stride),w-1]
        ids = np.interp(np.arange(w),sample,np.arange(len(sample)))
        a = np.minimum(ids.astype(int),len(sample)-2)
        def plane(field):
            points = field[k,sample].copy()
            points[-1] = points[0]
            return points[a]+(ids-a)[:,None]*(points[a+1]-points[a])
        weight = min(.98,k*.25)
        end[k] += weight*(plane(end)-end[k])
        color = col[shoulder:]
        color[k] += weight*(plane(color)-color[k])
    end[:,-1] = end[:,0]
    col[:,-1] = col[:,0]
    return q,uv,col
