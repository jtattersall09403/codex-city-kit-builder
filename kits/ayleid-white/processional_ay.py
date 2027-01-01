"""The lapidary's porch. Widths in metres, fittings face +Y."""
import math
import numpy as np

import bays
import works_ay as W
from bloom_ay import bead, folio, outline
from stock import FLOOD, WHITE, PAVE, TRIM, BRONZE, DARK, slab
from lite import cliff
from lite.mesh import Mesh


def steps(run=3.,rise=1.5,width=3.,n=10,seed=8):
    """Staggered joints and spalls taken out of the nosings."""
    # More short slabs need more end caps. Thin stations on the straight
    # runs first, keeping every station inside a spall and room for backs.
    for density in (8,7,6,5,4):
        m=_stair_flight(run,rise,width,n,seed,density)
        if m.count<=5660:
            break
    return m


def _pitted(m,mat,p,uv,tint,g,number,depth,smooth=False,weights=None):
    """Flake selected facets in place, preserving all adjoining edges and UVs."""
    skin=Mesh()
    skin.grid(mat,p,uv,tint,smooth)
    face,maps,shade,normal=skin.parts[mat][0]
    sides=face[:,1:]-face[:,:1]
    cross=np.cross(sides[:,0],sides[:,1])
    area=np.linalg.norm(cross,axis=1)
    chance=np.sqrt(area)
    if weights is not None:
        chance*=np.repeat(weights.ravel(),2)
    ids=g.choice(len(face),size=min(number,np.count_nonzero(chance)),replace=False,p=chance/chance.sum())
    whole=np.ones(len(face),bool)
    whole[ids]=False
    m.tris(mat,face[whole],maps[whole],shade[whole],normal[whole])
    # Uneven bites, some just flecks in the polished remaining edge. Each
    # hollows towards its own face normal, even on smooth-shaded flutes.
    length=np.linalg.norm(sides[ids],axis=2).max(axis=1)
    aspect=area[ids]/length**2
    k=g.uniform(.23,.74,(len(ids),3,1))*np.clip(aspect[:,None,None]*5,.21,1.)
    recess=np.minimum(depth,np.sqrt(area[ids])*.38)*g.uniform(.46,1.,len(ids))
    delta=(cross[ids]*(recess/area[ids])[:,None])[:,None,:]
    def pit(values,offset=0.,edge=1.,core=1.):
        f=values[ids]
        centre=f.mean(axis=1,keepdims=True)
        return np.concatenate((f,(k*f+(1-k)*centre)*edge,(centre-offset)*core),1)
    ix=np.array([[i,(i+1)%3,3+(i+1)%3,i,3+(i+1)%3,3+i,
                  3+i,3+(i+1)%3,6] for i in range(3)]).reshape(-1,3)
    def cut(v):
        return v[:,ix].reshape(-1,3,v.shape[-1])
    m.tris(mat,cut(pit(face,delta)),cut(pit(maps)),cut(pit(shade,edge=.88,core=.18)))


def _stair_flight(run,rise,width,n,seed,density):
    m=Mesh()
    g=bays.rng(f'nosing{seed}')
    d,h=run/n,rise/n
    wear=bays.rng(f'lip{seed}')
    for i in range(n):
        y,z=-run/2+i*d,i*h
        seams=[-width/2,*sorted(g.uniform(-width*.32,width*.32,2)),width/2]
        if seams[2]-seams[1]<.25:
            seams.pop(2)
        slab(m,WHITE,-width/2,y+.045,width/2,y+d,z-.02,z+h-.029,.006,.57)
        for x,u in zip(seams,seams[1:]):
            # Carve the riser and tread in one skin. Closely spaced stations
            # at each bruise keep it jagged even across a long paving stone.
            count=round((u-x)*density)+2
            bruise=g.uniform(x+.093,u-.093)
            row=np.linspace(x+.004,u-.004,count)
            row=row[abs(row-bruise)>.077]
            a=np.sort(np.r_[row,bruise+np.array([-.069,-.041,-.036,-.013,0,.029,.051,.058])])[None,:]
            chip=g.uniform(.0005,.008,a.shape)*g.choice([.25,1.,1.51],a.shape)
            chip+=np.exp(-((a-bruise)/.042)**2)*g.uniform(.034,.068)*g.uniform(.51,1.,a.shape)
            chip[:,[0,-1]]+=g.uniform(.009,.023,2)
            traffic=np.exp(-(a/.69)**2)
            y0=np.array([.02,.008,-.009,-.004,.023,d+.029])[:,None]
            Y=y0+(.013*traffic+chip)*np.array([0,.17,.51,.79,1.33,0])[:,None]
            z0=np.array([-h-.012,-.082,-.039,-.014,0,0])[:,None]
            Z=z0-(.009*traffic+.87*chip)*np.array([0,.31,.62,.85,.29,0])[:,None]
            P=np.stack(np.broadcast_arrays(a,Y+y,Z+z+h),2)
            shade=.855+.04*np.sin(a*27+i)-.19*np.abs(a/1.56)**2
            tone=shade-chip*7.+np.array([-.298,-.14,-.06,.19,.24,.13])[:,None]
            v=np.cumsum(np.r_[0.,np.linalg.norm(np.diff(P[:,0,1:],axis=0),axis=1)])
            uv=np.stack(np.broadcast_arrays(a,v[:,None]),2)/4
            # A spall exposes two rough planes under the polished edge.
            # Wet staining rises up the cuts between neighbouring stones.
            wet=np.exp(-np.minimum(a-x,u-a)/.049)
            wet=wet*np.array([.91,.66,.59,.41,.51,.78])[:,None]
            tint=tone.clip(.31,1.)[...,None]*(1-wet[...,None]*[.48,.41,.63])
            uv+=g.random(2)
            m.grid(WHITE,P[:3],uv[:3],tint[:3],True)
            # Keep the corners of the original faces shared while hollowing
            # isolated pits in the arris. These catch light below the notch.
            _pitted(m,FLOOD,P[2:5],uv[2:5],tint[2:5],wear,5,.017,True)
            m.grid(FLOOD,P[4:],uv[4:],tint[4:],False)
            for end in (0,-1):
                side=np.vstack((P[:,end],[P[-1,end,0],P[-1,end,1],P[0,end,2]]))
                m.poly(WHITE,side if end==0 else side[::-1],col=.51)
        m.solid((0,y+d/2,z+h-.245),(width,d,.49))
    return m


def _fault(m,ring,g,axis=2,sign=1,rough=.024):
    """Return the individual flutes onto a shattered lip, then broken grains
    on a common shear plane. The core uses local triangles across the cut."""
    from scipy.spatial import Delaunay
    u,v=(axis+1)%3,(axis+2)%3
    # A continuous, concave outer margin abuts a round inner patch.
    uv=ring[:,[u,v]]
    mid=uv[:-1].mean(axis=0)
    r=np.linalg.norm(uv-mid,axis=1)
    direction=(uv-mid)/r[:,None]
    core=.84*r.min()
    border=mid+direction*core
    design=np.column_stack([uv,np.ones(len(uv))])
    plane=np.linalg.lstsq(design,ring[:,axis],rcond=None)[0]

    # Two bedding steps and a recessed seam run across the whole cut. Keep
    # the terraces quiet so the silhouette, not individual triangles, reads.
    phase=g.uniform(0,math.tau)
    along=np.array([math.cos(phase),math.sin(phase)])
    def split(xy):
        p=np.empty((len(xy),3))
        p[:,[u,v]]=xy
        x=(xy-mid)@along/core
        y=(xy-mid)@(along[::-1]*[1,-1])/core
        cut=x+.167*np.abs(y+.23)+.042*np.sin(13*y)
        relief=(.84*np.tanh(22*(cut-.36))-.58*np.tanh(19*(cut+.57))
                -1.19*np.exp(-((y+.37*x+.09)/.083)**2)
                +.19*np.sin(12*x+3*y)+.21*np.cos(7*y-4*x))
        p[:,axis]=xy@plane[:2]+plane[2]+rough*(relief+g.uniform(-.14,.14,len(xy)))
        return p

    shoulder=split(uv*.62+border*.38)
    inner=split(border)
    inner[-1],shoulder[-1]=inner[0],shoulder[0]
    p=np.stack([ring,shoulder,inner])
    m.grid(WHITE,p,p[...,[u,v]]/4,g.uniform(.76,1.,p.shape[:2]),True,back=sign<0)
    pts=g.uniform(-1,1,(315 if axis==2 else 136,2))
    xy=np.concatenate((border[:-1],mid+core*pts[np.linalg.norm(pts,axis=1)<.932]))
    centre=split(xy)
    centre[:len(inner)-1]=inner[:-1]
    tri=centre[Delaunay(xy).simplices]
    if sign<0:
        tri=tri[:,::-1]
    relief=(tri[...,axis]-tri[...,[u,v]]@plane[:2]-plane[2])/rough
    tone=np.clip(.855+.14*relief,.39,1.)[...,None]*np.ones_like(tri)
    m.tris(WHITE,tri,tri[...,[u,v]]/4,tone)


def _chips(m,g,at,extent,tone=.85,n=7,*,rolled=False):
    """Fractured chips tilted into their bed, some with a surviving broad face."""
    from scipy.spatial import ConvexHull
    a,b,h=extent
    angle=g.uniform(0,math.tau)
    c,s=math.cos(angle),math.sin(angle)
    tilt=g.uniform(-.45,.45,2)
    # A lopsided crown on a wider buried root. Let the hull omit broken
    # corners, instead of continuing every vertex through parallel slices.
    pts=[]
    for i,(z,r,k) in enumerate([(-.26,.83,n-1),(.41,1.,n+1),(1.,g.uniform(.28,.86),n-2)]):
        t=(np.arange(k)+g.random()+g.uniform(-.28,.28,k))*math.tau/k
        d=r*g.uniform(.69,1.17,k)
        xy=np.column_stack((np.cos(t)*d,np.sin(t)*d))+i*tilt*.39
        height=h*(z+xy@tilt+g.uniform(-.18,.18,k))
        pts.extend(np.column_stack(((xy*[a,b])@np.array([[c,s],[-s,c]]),height)))
    pts=np.asarray(pts)
    hull=ConvexHull(pts)
    faces=pts[hull.simplices]
    normal=hull.equations[:,:3]
    inward=np.sum(np.cross(faces[:,1]-faces[:,0],faces[:,2]-faces[:,0])*normal,axis=1)<0
    faces[inward]=faces[inward,::-1]
    colour=tone*np.clip(.67+.39*faces[...,2]/h,.37,1.)[...,None]*np.ones_like(faces)
    # Project each facet along its dominant axis. An oblique single UV frame
    # turned edge-on fragments into streaks across the fallen masonry.
    axis=np.argmax(abs(normal),axis=1)
    idx=(axis[:,None]+[1,2])%3
    uv=np.take_along_axis(faces+at,idx[:,None,:],axis=2)/4
    # Fractured edges keep their planes, with a short bevel on larger pieces.
    if rolled or a>.16 and n>5 and sum(len(row[0]) for row in m.parts.get(WHITE,[]))<2200:
        centre=faces.mean(axis=1,keepdims=True)
        # Roll the normals across each arris. A raised rim on *every*
        # triangle outlines even the diagonals of a single planar facet.
        inset=faces*.867+centre*.133
        ids=hull.simplices.copy()
        ids[inward]=ids[inward,::-1]
        corner=np.zeros_like(pts)
        for j in range(3):
            np.add.at(corner,ids[:,j],normal)
        corner/=np.maximum(np.linalg.norm(corner,axis=1,keepdims=True),1e-9)
        for j in range(3):
            k=(j+1)%3
            edge=np.stack((faces[:,j],faces[:,k],inset[:,k],inset[:,j]),1)
            coords=np.take_along_axis(edge+at,idx[:,None,:],axis=2)/4
            tri=[0,1,2,0,2,3]
            roll=np.stack((corner[ids[:,j]],corner[ids[:,k]],normal,normal),1)
            m.tris(WHITE,edge[:,tri]+at,coords[:,tri],colour[:,[j,k,k,j,k,j]],roll[:,tri])
        uv=np.take_along_axis(inset+at,idx[:,None,:],axis=2)/4
        faces=inset
    m.tris(WHITE,faces+at,uv,colour)


def stump(radius=.306,high=1.94,veins=13,seed=21):
    """The fracture climbs to the right as seen from the stair."""
    m=Mesh()
    g=bays.rng('shaft break'+str(seed))
    base=[(.53,-.038),(.53,.094),(.511,.126),(.455,.139),
          (.449,.15),(.469,.18),(.462,.2),(.433,.224),
          (.411,.23),(.372,.30),(.382,.325),(.414,.34),(.411,.361),
          (.398,.379),(.361,.386),(.369,.411),(.362,.427),(.284,.439)]
    m.lathe(WHITE,(0,0,0),base,47,[.52,.72,.95,.6,.54,.98,.94,.74,.64,
              .83,.71,.96,.9,.78,.56,.95,.85,.66])
    patches=[3.42,4.86,5.67,1.57]
    def damp(p,n=None):
        a=np.arctan2(p[:,1],p[:,0])
        z=p[:,2]
        a+=.058*np.sin(18*z+a*3)+.03*np.sin(44*z+a*7)
        wet=np.max(np.exp(54*(np.cos(a[:,None]-patches)-1)),axis=1)
        vein=np.sin(26*a+39*z)+np.cos(53*a-19*z)
        wet=np.clip(wet*(1.22+.46*vein)+.15*np.exp(-12*z),0,1)
        return 1.-wet[:,None]*[.37,.33,.46]
    m.shade(damp)
    n=veins*7
    a=np.linspace(0,math.tau,n+1)[None,:]
    f=np.array([0,.04,.16,.29,.49,.67,.775,.87,.956,.989,1.])[:,None]
    rib=(.5+.5*np.cos(veins*a))**2.32
    r=radius*(.955+.129*rib*np.clip(f/.074,0.,1.)+.065*(1-f)**8)
    # Break off the top of a few ridges, leaving full-length flutes below.
    r=r-f**28*(.004+rib*g.uniform(.008,.039,a.shape))
    bites=np.zeros_like(r)
    for line in (-2,-3,-4,-5):
        for angle in g.uniform(0,math.tau,14):
            bites[line]+=np.exp((np.cos(a[0]-angle)-1)*g.uniform(197,608))*g.uniform(.009,.038)
    r-=bites.clip(0,.047)
    scar=high+.295*np.cos(a-.54)+.027*np.sin(a*4.0)
    for angle in g.uniform(0,math.tau,6):
        scar-=g.uniform(.03,.105)*np.exp((np.cos(a-angle)-1)*g.uniform(39,220))
    # Fracture each proud rib separately, leaving longer tongues in the grooves.
    scar-=rib*g.uniform(.019,.082,a.shape)
    z=.405+f*(scar-.405)+f**19*g.uniform(-.011,.011,a.shape)
    p=np.stack((r*np.cos(a),r*np.sin(a),z),2)
    p[:,-1]=p[:,0]
    stain=np.clip(np.sin(5*a+1.3)+.6*np.cos(8*a)-.6,0,1)
    tone=(.754+.368*rib)*(.96-.31*(1-f)**6-.12*f**15)
    tint=tone[...,None]-stain[...,None]*(1-f[...,None])**3*[.31,.23,.35]
    tint*=1-(1-f[...,None])**5*(1-damp(p.reshape(-1,3)).reshape(p.shape))
    # Mineral wash follows each channel. Rain has exposed the crowns and
    # carried fragments of soil from the fracture down the shaft.
    runoff=(.53+.33*np.sin(a*7+z*2.5)+.14*np.cos(a*17-z*7))*(1.-rib)
    tint*=1.-runoff[...,None]*[.36,.305,.41]
    uv=np.stack(np.broadcast_arrays(a*.082,z/4),2)
    wear=bays.rng(f'flutes-{seed}')
    crest=.08+rib[0,:-1]+rib[0,1:]
    _pitted(m,WHITE,p[:6],uv[:6],tint[:6],wear,46,.027,True,
            np.broadcast_to(crest,(5,n)))
    tint*=1.-np.clip(bites[...,None]*11.,0.,.51)
    _pitted(m,WHITE,p[5:],uv[5:],tint[5:],wear,35,.029)
    _fault(m,p[-1],g)
    # Cracks traverse the ridges. Interpolate on the very same polygon chords.
    def seam(a0,z0,da,dz,w,steps):
        t=np.linspace(0,1,steps)
        theta=a0+t*da+g.uniform(-.32,.32,len(t))*abs(da)/(steps-1)*np.sin(math.pi*t)
        h=z0+t*dz+g.uniform(-.017,.017,len(t))*np.sin(math.pi*t)
        # Insert the actual ridge crossings so the fissure never cuts
        # through a projecting flute or bridges air over a hollow.
        stops=theta*n/math.tau
        sign=np.sign(da)
        knots=np.arange(np.ceil(stops.min()),stops.max())
        d=np.sort(np.r_[stops,knots]*sign)*sign
        h=np.interp(sign*d,sign*stops,h)
        theta=d*math.tau/n
        steps=len(d)
        i=np.floor(d).astype(int)%n
        k=(d%1)[:,None]
        path=(1-k)*p[4,i]+k*p[4,i+1]
        path[:,:2]*=1.004
        path[:,2]=h
        # A narrow fissure with a swollen fork, drawn directly on the shaft.
        spread=w*g.uniform(.58,1.47,steps)*np.linspace(1.,.13,steps)
        q=path[:,None,:]+spread[:,None,None]*np.array([[0,0,-1],[0,0,1]])
        uv=np.stack(np.broadcast_arrays(theta[:,None]*.08,q[...,2]/4),2)
        m.grid(DARK,q,uv,.75,back=da>0)
        return theta,h
    for a0,z0 in [(3.67,.94),(4.21,1.26),(5.29,1.16)]:
        angle,height=seam(a0,z0,.66,.31,.008,22)
        seam(a0,z0,-g.uniform(.17,.34),g.uniform(.076,.18),.006,10)
        seam(a0,z0,g.uniform(.17,.31),-g.uniform(.18,.32),.006,13)
        for j in (6,15,21):
            seam(angle[j],height[j],-.19 if j==15 else .23,
                 g.uniform(.04,.129)*(1 if j==15 else -1),.004,9)
    m.solid((0,0,.17),(.85,.85,.34))
    m.solid((0,0,high*.47),(radius*2,radius*2,high*.94))
    return m


def drums(radius=.32,veins=15,seed=48,*,layout=None):
    """A pair of fallen fluted drums. Local +X lies along the old colonnade."""
    m=Mesh()
    g=bays.rng(f'fallen-{seed}')
    wear=bays.rng(f'drum-rims-{seed}')
    for j,(x,y,turn,L) in enumerate(layout or [(-.124,-.034,.138,.846),(.954,.013,-.098,.94)]):
        part=Mesh()
        a=np.linspace(0,math.tau,veins*(3 if layout else 5)+1)[None,:]
        f=np.array([0,.016,.048,.068,.088,.14,.83,.91,.979,1.])[:,None]
        flute=(.5+.5*np.cos(veins*a+j))**1.35
        scale=np.array([.94,1.,1.013,.985,.955,.933,.933,.964,.99,.93])[:,None]
        r=radius*(scale+.094*flute*np.clip(16*np.minimum(f,1-f)-1.09,0,1))
        r+=g.uniform(-.005,.004,r.shape)
        # Both rims are broken asymmetrically across the fluting.
        nick=np.zeros_like(a)
        for angle in g.uniform(0,math.tau,11):
            nick+=np.exp((np.cos(a-angle)-1)*g.uniform(96,308))*g.uniform(.009,.057)
        # A missing section of roll at either end, broken at different
        # angles. Return the cut behind the fillet onto the first flutes.
        split=np.zeros_like(r)
        for end,angle in [(0,2.35+j),(1,1.48-j)]:
            scar=np.clip(1.28+10*(np.cos(a-angle)-1),0,1)
            split+=scar*np.clip(1-abs(f-end)/.151,0.,1.)*wear.uniform(.055,.097,r.shape)
        nick=nick.clip(0,.057)
        r-=nick*(2*f-1)**12+split
        axial=L*(f-.5)+g.uniform(-.006,.006,r.shape)*(2*f-1)**8
        axial+=(.067*np.cos(a+2*j)+.017*np.sin(4*a+j))*(1-f)**5
        axial-=(.088*np.sin(a+j)+.025*np.cos(3*a-j))*f**5
        axial-=(nick+.71*split)*(2*f-1)**15
        p=np.stack((axial,r*np.cos(a),r*np.sin(a)),2)
        p[:,-1]=p[:,0]
        colour=(.81+.19*flute)*(.779+.18*np.sin(a))*np.ones_like(r)
        colour*=np.array([.59,.98,1.13,.83,.63,.94,.94,.61,1.11,.69])[:,None]
        colour*=1.-np.clip(split*6.+nick*(2*f-1)**8*4.,0.,.46)
        colour*=1.-(.14+.13*np.sin(4*a+axial*8))*(1-flute)
        uv=np.stack(np.broadcast_arrays(a*radius/4,axial/4),2)
        for begin,end in [(0,2),(2,4),(4,7),(7,8),(8,9)]:
            sl=slice(begin,end+1)
            _pitted(part,WHITE,p[sl],uv[sl],colour[sl],wear,2 if layout else 8,.029,begin==4)
        _fault(part,p[0],g,0,-1,.009)
        _fault(part,p[-1],g,0,1,.014)
        part.solid((0,0,0),(L,radius*1.76,radius*1.78))
        m.add(part,(x,y,radius*.98),turn)
    return m


def breach(seed=27):
    """Laminated limestone around an exposed pocket of soil and roots."""
    from roots_ay import _bark
    m=Mesh()
    g=bays.rng('breach'+str(seed))
    slab(m,DARK,-.54,-.54,.54,.54,.43,.62,.02,.46,True)
    cover=bays.m_cover(m)
    # A torn socket, squared at the joints, becoming round as the hole narrows.
    a=np.linspace(0,math.tau,37)[None,:]
    span=.51/np.maximum(abs(np.cos(a)),abs(np.sin(a)))
    h=np.array([.21,-.025,-.12,-.108,-.019,.067,.091,.175,.208,.269,.415,.49])[:,None]
    rad=span*np.array([1.02,1.02,.904,.784,.705,.703,.775,.712,.591,.604,.42,.36])[:,None]
    rad[2:]+=g.uniform(-.047,.042,rad[2:].shape)
    z=h+g.uniform(-.021,.021,rad.shape)+.044*np.sin(4*a)+.017*np.cos(11*a)
    p=np.stack([rad*np.cos(a),rad*np.sin(a),z],2)
    p[:,-1]=p[:,0]
    tone=np.array([.46,.81,.87,.72,.49,.32,.16,.36,.53,.28,.32,.18])[:,None]*g.uniform(.76,1.,rad.shape)
    m.grid(WHITE,p,np.stack(np.broadcast_arrays(a/math.tau,(z-rad)/4),2),
           tone,False,back=True)
    for j in range(24):
        t=math.tau*j/24
        c=np.array([math.cos(t),math.sin(t),0.])
        d=np.array([-math.sin(t),math.cos(t),0.])*g.uniform(.061,.154)
        r=g.uniform(.271,.394)
        _chips(m,g,c*r+[0,0,g.uniform(.016,.144)],
               (g.uniform(.052,.117),.096,.158),g.uniform(.62,.92),5)
        at=c*r+[0,0,.171]
        cliff.card(cover,at-d,at+d,c*.08+[0,0,-g.uniform(.19,.34)],'beard',N=-c)
    shoots=bays.rng(f'root-tips-{seed}')
    for i in range(5):
        t=np.linspace(0,1,20)
        angle=math.tau*i/5
        height=g.uniform(1.03,1.69)
        run=.164*np.cos(4*t+angle)*np.sin(t*math.pi)
        path=np.stack([.17*math.cos(angle)+run+.047*np.sin(14*t+angle),
                       .14*math.sin(angle)+.13*np.cos(6*t+angle)+.024*np.cos(21*t),
                       .49-height*t+.025*np.sin(19*t)],1)
        _bark(cover,path,.041*(1.-.96*t)**1.22,6,angle,1.21)
        for j in [4,8,11]:
            u=np.linspace(0,1,9)
            v=u*math.pi
            offset=g.uniform(-.28,.28)
            lateral=np.stack([offset*u+.029*np.sin(2.37*v),
                              .066*np.sin(1.49*v),
                              -.421*u+.021*np.sin(3*v)],1)
            twig=path[j]+lateral
            _bark(cover,twig,.018*(1-.91*u),4,angle,1.35)
            # Two fine secondary roots bend away from each fork. Keep
            # their base inside the parent and taper to a millimetre.
            for k in (3,6):
                v=np.linspace(0,1,8)
                angle0=shoots.uniform(0.,math.tau)
                length=shoots.uniform(.16,.39)
                branch=v*shoots.uniform(.064,.175)+.026*np.sin(v*7.)
                shoot=twig[k]+np.stack([branch*np.cos(angle0),
                    branch*np.sin(angle0)+.014*np.sin(v*11.),-length*v],1)
                _bark(cover,shoot,.007*(1.-.89*v),3,angle0,1.59)
            if j==8:
                v=np.linspace(0,1,11)
                end=twig[4]+np.stack([-.073*v,.046*np.sin(4*v),-.21*v],1)
                _bark(cover,end,np.linspace(.008,.0017,len(v)),5,angle,.98)
    return m


def lotus(scale=1.):
    """A calyx of alternately tall and short leaves with turned-over margins.
    The whole section turns with the spine, right round the drooping tip."""
    m=Mesh()
    # Radial distance, height, half breadth. Densify the recurve at the end.
    r,z,w=np.array([
        (.317,0,.056),(.361,.103,.084),(.403,.209,.103),
        (.466,.357,.126),(.511,.492,.146),(.54,.615,.153),
        (.562,.73,.142),(.591,.83,.119),(.623,.897,.093),
        (.661,.946,.065),(.704,.977,.043),(.747,.986,.026),
        (.782,.976,.015),(.799,.956,.007),(.799,.939,.008)
    ]).T
    # A raised, rounded lip, a hollow and a low midrib. Return on the back.
    side=np.array([[0,.028],[.19,.014],[.45,.008],[.72,.012],
                   [.81,.017],[.865,.031],[.94,.033],[.991,.026],
                   [1.,.012],[.955,-.003],[.78,-.014],[.45,-.026]])
    x,d=np.vstack((side[:0:-1]*[-1,1],side,[0,-.031])).T
    x=np.r_[x,x[0]]
    d=np.r_[d,d[0]]
    for j in range(7):
        a=math.pi*(j+.5)/7
        u=np.array([math.cos(a),math.sin(a),0])
        v=np.array([-u[1],u[0],0])
        h=z*(1.025 if j%2 else .813)
        radial=r-(.063 if j%2 else 0)*np.sin(math.pi*z*.68)
        dr,dh=np.gradient(radial),np.gradient(h)
        normal=(dh[:,None]*u-dr[:,None]*[0,0,1])/np.hypot(dr,dh)[:,None]
        spine=radial[:,None]*u+(3.744+h[:,None])*[0,0,1]
        depth=np.minimum(1,w/.063)
        relief=d[None,:]*depth[:,None]
        front=spine[:,None]+w[:,None,None]*x[None,:,None]*v
        P=front+relief[...,None]*normal[:,None]
        m.poly(WHITE,P[-1,:-1],col=.82)
        length=np.r_[0,np.cumsum(np.linalg.norm(np.diff(spine,axis=0),axis=1))]
        arc=np.r_[0,np.cumsum(np.hypot(np.diff(x)*.132,np.diff(d)))]
        uv=np.stack(np.broadcast_arrays(arc/4+j*.137,length[:,None]/4+.31),2)
        tone=np.interp(d,[-.031,.008,.017,.033],[.58,.76,.91,1.08])
        m.grid(WHITE,P,uv,tone[None,:]*(1-.39*np.exp(-z[:,None]*10)))
    return Mesh().add(m,scale=scale)


def braid(r=.32,z=1.71,scale=1.):
    """High pierced plait on a fluted half-column. An upright sconce grows from it."""
    m=Mesh()
    a=np.linspace(0,math.pi,49)
    for q in (-1,1):
        s=r+.024*q*np.cos(8*a)
        bead(m,np.stack((s*np.cos(a),s*np.sin(a),z+.083*q*np.sin(8*a)),1),.021,WHITE,(0,0,1),n=8)
        bead(m,np.stack((r*np.cos(a),r*np.sin(a),z+.129*q+0*a),1),.027,WHITE,(0,0,1),n=7)
    # Undercut pair of rolls, with an independent shadow line between them.
    collar=[(.267,3.571),(.303,3.582),(.329,3.588),(.349,3.602),
            (.358,3.62),(.358,3.633),(.35,3.647),(.33,3.657),
            (.326,3.667),(.359,3.675),(.389,3.685),(.403,3.703),
            (.409,3.725),(.404,3.747),(.389,3.764),(.361,3.773),(.305,3.775)]
    m.lathe(WHITE,(0,0,0),collar,54,
            [.46,.58,.76,.89,.96,1.,.88,.61,.45,.59,.79,.94,1.,.96,.84,.65,.54],
            a1=math.pi,wraps=.32)
    # Four open lancets spring from the cup. Alternate the rake of their
    # rims so the pierced shape is legible in profile down the aisle.
    bead(m,[(0,.238,2.327),(0,.363,2.49),(0,.461,2.72),(0,.526,2.99)],
         .039,BRONZE.mat,taper=[1.35,.79,.71,1.33],tone=1.12,n=8)
    m.lathe(BRONZE.mat,(0,.526,0),[(.035,2.948),(.074,2.989),(.06,3.012),
            (.102,3.065),(.104,3.087),(.067,3.094)],12,.88)
    for q in (-1,1):
        bead(m,[(0,.249,2.351),(q*.064,.35,2.59),(q*.087,.427,2.76),
                (q*.063,.472,2.89),(0,.521,3.013)],.022,BRONZE.mat,n=6,
                taper=[.47,.72,1.,.73,1.],tone=1.26)
        for side in (-1,1):
            d=np.array([q*.78,side*.626,0.])
            base=np.array([0,.526,3.])
            h=.37 if side==1 else .442
            for edge in (-1,1):
                t=np.linspace(0,1,8)
                spread=.045+.148*t+.044*np.sin(math.pi*t)+edge*.049*np.sin(math.pi*t)**.82
                path=base+spread[:,None]*d+(h*t)[:,None]*[0,0,1]
                bead(m,path,.017,BRONZE.mat,normal=(-d[1],d[0],0),n=6,
                     taper=[1.,1.,.88,.82,.7,.59,.46,.2],tone=1.25 if edge>0 else .87)
    W.crystal(m,(0,.526,3.068),.604,.111)
    return Mesh().add(m,scale=scale)


def scatter(seed=39):
    """Broad flaked limestone under a fan of small chips and loose chert."""
    m=Mesh()
    g=bays.rng(str(seed))
    for i in range(143):
        a=g.uniform(0,math.tau)
        r=g.uniform(.49,1.38)
        # Keep the largest slabs to the sides of the shaft, off the stair.
        if i<8:
            a,r,size=[(3.02,.91,.253),(3.34,.81,.18),(3.39,1.06,.14),
                      (4.19,.78,.205),(5.06,.83,.315),(5.35,.95,.17),
                      (5.92,.756,.14),(2.67,.78,.183)][i]
        elif i<26:
            a=g.choice([3.13,4.21,5.19])+g.uniform(-.26,.26)
            r=g.uniform(.67,1.18)
            size=g.uniform(.074,.148)
        else:
            size=g.uniform(.006,.062) if i<104 else g.uniform(.004,.029)
        offset=np.array([r*math.cos(a)-.10,r*math.sin(a)-.39,-.003])
        axes=size*np.array([1.,g.uniform(.41,.96),g.uniform(.24,.99)])
        if i<8:
            axes[2]=size*g.uniform(.55,.91)
        _chips(m,g,offset,axes,g.uniform(.67,1.),8 if i<26 else 5)
    return m


def alcove(w=1.57,d=.42,high=2.86):
    """Split arches over the bench for matching each mounting to a cut crystal."""
    m=Mesh()
    slab(m,WHITE,-w/2,-d/2,w/2,-d/2+.06,0,high,.023,.68)
    for x in (-w*.47,0.,w*.47):
        slab(m,WHITE,x-.047,-d/2,x+.047,d/2,0,high,.015,.83)
    for x in (-w*.235,w*.235):
        for j in range(2):
            a=outline(.47+j*.051,w*.19+j*.036,high-.58,d/2,n=11)
            bead(m,a+(x,0,0),.038-j*.009,WHITE)
    for z in (.14,.52,1.,1.49,1.93,2.29):
        slab(m,WHITE,-w*.51,-d/2,w*.51,d/2+.036,z-.084,z,.011,.86,True)
    # Fluted closed cabinets, their cast butterfly locks integral with the fronts.
    for i,z in enumerate((.14,.52,1.,1.49,1.93)):
        for q in (-1,1):
            if (i,q) in [(2,-1),(3,1),(1,-1)]:
                continue
            x=q*w*.234
            slab(m,TRIM,x-.29,-d*.39,x+.29,d*.43,z,z+.163,.016,.8,row=bays.band('flutes'))
            slab(m,WHITE,x-.299,-d*.41,x+.299,d*.451,z+.163,z+.219,.016,.89)
            for t in (-1,1):
                folio(m,(x,d*.47,z+.061),(x+t*.097,d*.47,z+.191),(0,1,0),.037,.011,.009,BRONZE.mat,n=4)
    return m


def bridge(width=4.94,rise=1.37):
    """Vault arch matching the crowns of the twin stone niches."""
    m=Mesh()
    a=np.linspace(0,math.pi,42)
    for j in range(4):
        r=width*.5+.081*j
        path=np.stack((r*np.cos(a),0*a+j*.048,(rise+.085*j)*np.sin(a)),1)
        bead(m,path,[.055,.034,.077,.046][j],WHITE,n=8)
        for q in (-1,1):
            bead(m,[(q*r,.048*j,-.613),(q*r,.048*j,.0)],.06,WHITE,n=7)
    for q in (-1,1):
        # Gather all four hanging ribs onto a single stepped impost, then
        # return its lower point into the reveal of the witness niche.
        x=q*(width*.5+.11)
        slab(m,WHITE,x-.226,-.083,x+.226,.335,-.682,-.58,.022,.86,under=True)
        m.lathe(WHITE,(x,.112,0),[(.021,-1.18),(.091,-1.096),(.119,-.879),
                (.17,-.756),(.164,-.726),(.217,-.708),(.218,-.662)],24,.78)
        for j in range(7):
            f=math.pi*(1.04+.92*j/6)
            d=np.array([math.cos(f),math.sin(f),0.])
            folio(m,np.array([x,.112,-1.114])+d*.065,
                  np.array([x,.112,-.69])+d*.182,d,.075,.037,.016,WHITE,.92,n=5)
        # Overlapping leaves sheath the straight return of the arch.
        for j in range(3):
            folio(m,(x,-.087,-.631),(x+(j-1)*.146,-.066,.046-.115*abs(j-1)),
                  (0,-1,0),.072,.044,.024,WHITE,n=6)
        for j in range(5):
            a=.108*j+.188
            folio(m,(q*width*.5,-.065,.03),
                  (q*(width*.5+.133*j)*math.cos(a),-.024,rise+.039),
                  (0,-1,0),.091,.068,.021,WHITE,n=7)
        # Gather the veins underneath the ring of the springer.
        bead(m,[(x-.21,-.083,-.637),(x,-.105,-.645),(x+.21,-.083,-.637)],
             .029,WHITE,normal=(0,0,1),n=6)
    return m


def arcaded_edge(run=3.,rise=1.5):
    """Blind arcades in the cheeks below the staircase lip."""
    m=Mesh()
    for i in range(5):
        x=(i-2)*run/5
        for j in range(3):
            path=outline(.35-.036*j,.297-.045*j,rise-.673,.069-.016*j)
            bead(m,path+(x,0,0),.036-.004*j,WHITE,n=6)
            for q in (-1,1):
                u=x+q*(.297-.045*j)
                bead(m,[(u,.069-.016*j,.21),(u,.069-.016*j,rise-.673)],.036-.004*j,WHITE)
    return m


def tide(w=2.95,seed=0):
    """Copper-rich staining wicked down the high face of the arch."""
    m=Mesh()
    g=bays.rng('runoff'+str(seed))
    for q in (-1,1):
        z=np.linspace(2.01,3.977,27)[:,None]
        x=np.linspace(1.064,w*.5,22)[None,:]
        x=np.maximum(.73,x-.294*(z-2.).clip(0,2.)**3/8)
        y=.0015+0*z
        t=g.uniform(0.,1.,x.shape[1])[None,:]
        v=np.clip((z-2.14-t)*1.74,0.,1.)
        c=np.clip((.794+.195*t)*(1-.59*v**2*g.uniform(.7,1.,x.shape)),.18,1.)
        P=np.stack(np.broadcast_arrays(q*x,y,z),2)
        m.grid(WHITE,P,np.stack(np.broadcast_arrays(q*x/4,z/4),2),
               c[...,None]*np.stack((1.-.49*v,.99-.08*v,1.+.063*v),2),True,back=q>0)
    return m


def fluted_pier(height=6.,flutes=11):
    """A fluted shaft, paired astragals, the calyx and its ribbed impost.
    The stone continues to the springing point inside the row of curled petals."""
    m=Mesh()
    base=[(.48,0),(.49,.031),(.471,.074),(.443,.095),(.422,.128),(.454,.171),
          (.452,.221),(.399,.254),(.36,.276),(.304,.352)]
    m.lathe(WHITE,(0,0,0),base,40,[.47,.55,.67,.76,.51,.83,.9,.78,.57,.69],
            a1=math.pi,wraps=.35)
    # Local close rings keep the flutes round right up to the undercut and
    # keep their shading separate from the turned profiles above and below.
    a=np.linspace(0,math.pi,flutes*8+1)[None,:]
    rib=np.interp(np.cos(a*flutes*2),[-1,-.707,0,.707,1],[0,.05,.21,.81,1])
    for stations in [
        [(.279,.347,0),(.336,.327,.27),(.377,.316,.82),(.443,.305,1),
         (.76,.283,1),(1.37,.275,1),(1.471,.28,1),(1.512,.284,.83),
         (1.533,.291,.37),(1.557,.293,0)],
        [(1.855,.295,0),(1.88,.285,.46),(1.90,.277,.89),(1.943,.274,1),
         (2.41,.264,1),(2.99,.26,1),(3.285,.263,1),(3.462,.266,1),
         (3.535,.271,1),(3.566,.278,.84),(3.582,.285,.47),(3.603,.29,0)]
    ]:
        z,r,amp=np.array(stations).T[:,:,None]
        R=r+.032*amp*rib
        P=np.stack(np.broadcast_arrays(R*np.cos(a),R*np.sin(a),z),2)
        tone=np.interp(z,[.28,.53,1.4,1.56,1.855,1.97,3.43,3.59],
                       [.57,.99,.98,.53,.53,1.,.95,.54])
        uv=np.stack(np.broadcast_arrays(a*.091,z/4),2)
        m.grid(WHITE,P,uv,(.708+.332*amp*rib)*tone)
    m.lathe(WHITE,(0,0,0),[(.278,1.513),(.311,1.54),(.315,1.561),(.293,1.597),
            (.291,1.801),(.313,1.851),(.306,1.872),(.268,1.899)],34,
            [.54,.85,.94,.62,.61,.94,.85,.56],a1=math.pi,wraps=.25)
    m.lathe(WHITE,(0,0,0),[(.288,3.585),(.308,3.77),(.34,3.92),(.379,4.13),
            (.417,4.35),(.462,4.58),(.406,4.82),(.417,5.04),(.485,5.31),(.491,6.)],
            32,[.55,.58,.66,.7,.71,.8,.63,.81,.92,.95],a1=math.pi,wraps=.34)
    m.solid((0,0,3.),(.62,.62,6.))
    return Mesh().add(m,scale=(1,1,height/6))


def scree(seed=39):
    """Moss caught on projecting rolls of the stump, and its crushed stone."""
    m=Mesh()
    g=bays.rng(f'scree{seed}')
    cover=bays.m_cover(m)
    up=np.array([0.,0.,1.])
    moss=bays.rng(f'moss{seed}')
    # Shingled mats turn over the lip of each moulding. Their lower
    # fringes spread onto the next return, with short strands in damp spots.
    for a0,z0,r in [(3.52,.139,.464),(4.19,.216,.447),(4.35,.388,.373),
                    (4.95,.136,.481),(5.41,.217,.444),(5.59,.392,.377),
                    (1.15,.382,.372),(2.98,.138,.465),(3.73,.001,.534)]:
        # The cushions follow the sloping returns of the roll. Sink their
        # frayed margins back into the stone so no cut ends sit above it.
        t=np.linspace(-1,1,19)[None,:]
        v=np.linspace(-1,1,8)[:,None]
        a=a0+t*moss.uniform(.18,.39)+.013*np.sin(7*v+11*t)
        cushion=np.maximum(0.,1.-t*t-v*v)**.5
        mound=cushion*moss.uniform(.016,.043,a.shape)-.008
        rho=r-.047*v+mound*.68-.028*np.minimum(v,0.)**4
        z=z0+.018*v+mound+.004*np.sin(8*t+v)
        p=np.stack([rho*np.cos(a),rho*np.sin(a),z],2)
        shade=moss.uniform(.61,1.22,a.shape)*(.6+.4*cushion)
        uv=np.stack([a*r,-rho],2)
        m.grid(WHITE,p,uv,shade[...,None]*[.52,.71,.26],True)
        # Sparse shoots set into the tufts, not overlapping curtains.
        for j in (4,8,13):
            at=p[3,j]
            c=np.array([math.cos(a[3,j]),math.sin(a[3,j]),0.])
            side=np.cross(up,c)*moss.uniform(.017,.046)
            cliff.card(cover,at-side,at+side,c*.028-up*moss.uniform(.019,.057),
                       'beard' if j==8 else 'moss',col=1.67,N=c)
    for j in range(20):
        a=g.uniform(2.35,6.07)
        center=g.uniform(.61,1.19)*np.array([math.cos(a),math.sin(a),0.])
        for k in range(10):
            xy=center+g.normal(0.,[.122,.098,0.])
            if np.linalg.norm(xy)<.524 or xy[0]<-1.34:
                continue
            size=g.uniform(.006,.033)*(1.92 if k==0 else 1.)
            _chips(m,g,xy,(size,size*.57,size*g.uniform(.43,.91)),g.uniform(.53,1.),4)
    return m


def stair_detritus(run=3.,rise=1.5,width=3.,n=10,seed=8):
    """Fines washed into the margins where feet do not sweep the stone."""
    m=Mesh()
    g=bays.rng(f'wash{seed}')
    for i in range(n):
        for side in (-1,1):
            for j in range(g.integers(4,13)):
                s=g.uniform(.006,.028)
                x=side*(width*.5-g.uniform(.061,.318))
                y=-run/2+run*(i+g.uniform(.49,.975))/n
                _chips(m,g,[x,y,(i+1)*rise/n-.004],(s,.6*s,.63*s),g.uniform(.49,.95),4)
    return m
