"""The south web of Gandranen, fallen among the reeds. Metres, +Z up."""
import math

import numpy as np

import bays
import bloom_ay as bloom
import library_ay as L
import roots_ay as roots
from lite.mesh import Mesh
from stock import TRIM, WHITE, FLOOD, RAIN, jag, unit
from well_ay import _seam_moss


def rib(length=4.6, depth=.82, pitch=.15, roll=.27, radius=7.7, seed=0):
    """Piece of a meridian, convex edge up. Pitch tips one break into
    the earth and roll turns the carved face skyward. Both in radians.
    """
    m, g = Mesh(), bays.rng(f"rib-fall-{seed}")
    count = max(11,round(length*4)+1)
    t = np.linspace(-.5,.5,count)*length
    angle = pitch-t/radius
    centre = radius*np.column_stack((math.sin(pitch)-np.sin(angle), t*0.,
                                     np.cos(angle)-math.cos(pitch)))
    radial = np.column_stack((-np.sin(angle), t*0., np.cos(angle)))
    front = math.sin(roll)*radial-(0.,math.cos(roll),0.)
    up = math.cos(roll)*radial+(0.,math.sin(roll),0.)
    # The arrises of the web are independently spalled. The band between
    # the two beads is left broad enough for the folded leaves to survive.
    profile = np.array([(-.25,-.5),(.20,-.5),(.30,-.39),(.30,.39),(.23,.5),
                        (-.26,.5),(-.34,.41),(-.34,-.40)])
    profile[:,1] *= depth
    wear = g.random((count,len(profile),1))**5
    web = centre[:,None]+(profile[:,0,None]*front[:,None]+profile[:,1,None]*up[:,None])*(1.-.21*wear)
    # Stagger the torn ends across the thickness of the web.
    for i in (0,-1):
        tangent = np.cross(up[i],front[i])
        web[i] += tangent*g.uniform(-.14,.14,(len(profile),1))
        # A second broken rim inside the coarse face. Erode the mortar
        # right back to the core, exposing pale slivers on the other side.
        n=tangent*(1 if i else -1)
        c=web[i].mean(0)
        chip=bays.rng(f"rib {seed} spall {i}")
        edge=c+(web[i]-c)*chip.uniform(.63,.94,(8,1))+n*chip.uniform(-.158,.074,(8,1))
        for a in range(8):
            b=(a+1)%8
            shade=chip.uniform(.38,.84)
            bays.toward(m,RAIN,[web[i,a],web[i,b],edge[b],edge[a]],c+n,shade)
        jag(m,WHITE,edge,n,g,.28,.49)
    for j in range(len(profile)):
        a,b = j,(j+1)%len(profile)
        face = web[:,[a,b]]
        uv = np.stack(np.broadcast_arrays(t[:,None], [0.,math.dist(profile[a],profile[b])]),2)/4
        # Water enters from the two broken ends and from the lowest arris.
        age=np.minimum(1.,np.abs(2*t/length)**4)
        m.grid(FLOOD,face,uv,.91-.43*wear[:,[a,b],0]-.46*age[:,None],back=True)
    for i in range(0,count-1,3):
        m.hull(web[i:i+4].reshape(-1,3))

    # Two narrow fillets on the face and a surviving raised outer rib.
    # The lower moulding has lost its footing at one end.
    for j,(offset,level,wide,proud) in enumerate(((.28,.37,.055,.071),
                                                  (.28,-.38,.06,.05),(0.,.5,.17,.17))):
        start = 1+int(g.integers(3))*(j==1)
        stop = count-1
        if j==2 and seed%3==0:
            stop -= count//3
        elif j==0 and seed%3==1:
            start += count//3
        span = slice(start,stop)
        out,across = (front,up) if j!=2 else (up,-front)
        path = centre+offset*front+level*depth*up
        section = [(-1,-.73),(-1,.39),(-.75,.56),(-.58,.50),(-.42,.84),
                   (0.,1.),(.42,.84),(.58,.50),(.75,.56),(1.,.39),(1.,-.73)]
        ring = np.array([path+u*wide*across+v*proud*out for u,v in section]).transpose(1,0,2)[span]
        ring += g.uniform(-.008,.008,ring.shape)
        # The break runs obliquely through the moulding.
        for end in (0,-1):
            k=start if not end else stop-1
            tangent=np.cross(up[k],front[k])
            ring[end]+=tangent*(.093*np.sin(3.47*np.arange(len(section))+seed+j))[:,None]
        # Collapse part of the lip towards the core at one or two seams.
        for k in (len(ring)//3, len(ring)*3//4):
            bite=(.61+.36*math.sin(k+seed))*proud
            ring[k,2:9] -= bite*out[start+k]
        if j in (0,2):
            # A fissure runs across the raised face. Its two cheeks are
            # parts of the same stone, joined at the recessed bed.
            crack=bays.rng(f"rib cleft {seed}")
            k=min(len(ring)-3,max(2,len(ring)//2+seed%3-1+(2 if j==0 else 0)))
            tangent=np.cross(up[start+k],front[start+k])
            lengthwise=crack.uniform(-.049,.049,(len(section),1))
            notch=np.maximum(0.,np.array(section)[:,1,None]+.47)
            bed=ring[k]-notch*out[start+k]*proud*.94
            left=ring[k]+lengthwise*tangent-.077*tangent
            right=ring[k]+lengthwise*tangent+.071*tangent
            left-=crack.uniform(.004,.34*proud,notch.shape)*notch*out[start+k]
            right-=crack.uniform(.008,.25*proud,notch.shape)*notch*out[start+k]
            for a,b in ((left,bed),(bed,right)):
                border=np.array([a,b])
                uv=np.stack(np.broadcast_arrays(np.linspace(0.,.091,len(a)),[[0.],[.06]]),2)
                tone=[.79,.39] if a is left else [.39,.83]
                m.grid(RAIN,border,uv,np.repeat(tone,len(a)).reshape(2,-1),smooth=False,back=True)
            # Cut out the old span so the fracture is open to the light.
            ring[k]=left
            ring=np.insert(ring,k+1,right,axis=0)
        ring = np.concatenate([ring,ring[:,:1]],axis=1)
        v = np.linspace(*bays.band("mould"),ring.shape[1])
        uv = np.stack(np.broadcast_arrays(np.linspace(t[start],t[stop-1],len(ring))[:,None]/4,v),2)
        salt=np.exp(-((np.arange(len(ring))[:,None]-len(ring)//3)/.84)**2)
        tint=.89-.41*salt+.079*np.sin(ring[...,0]*34+ring[...,2]*27)
        if j==2:
            # Rough limestone shows through the lost top dressing. Follow
            # the profile length so that the grain turns with each bevel.
            profile_length=np.linalg.norm(np.diff(ring,axis=1),axis=2)
            uv[:,1:,1]=np.cumsum(profile_length,axis=1)/4
            uv[:,0,1]=0.
            tint*=.75+.11*np.cos(15*ring[...,1]+8*ring[...,0])
            if seed in (2,3,5):
                # Shallow rows of carved buds on the outer bead. The
                # broken tips on either side die into the exposed bed.
                for row in range(1,len(ring)-1):
                    if row in (k-1,k,k+1) or row%4==0:
                        continue
                    n=out[min(stop-1,start+row)]
                    for sign in (-1,1):
                        a=ring[row,5]-n*.024
                        b=ring[row+1,5+2*sign]-n*.006
                        bloom.folio(m,a,b,n,.04,.043,.009,FLOOD,.77,n=5,shallow=True)
        if seed==3 and j in (0,2):
            # Above the reed bed, lichen stays in the broken grooves on
            # both lips. Use the dressed surface itself as the support.
            moss=bays.rng(f"wet arris {j}")
            for a,b in ((k-1,k+1),(k+1,k+3)):
                # Transposing keeps the stone's diagonal and reverses
                # the winding. A resampled strip cuts across the folds.
                bed=ring[a:b,1:10].transpose(1,0,2)
                _seam_moss(m,moss,bed,out[start+a])
                tint[a:b,1:10]*=.75
            for i in (k,k+1):
                for q in (2,8):
                    n=out[start+i]
                    a=moss.uniform(.0,math.pi)+np.arange(6)*math.tau/6
                    u=across[start+i]
                    v=np.cross(n,u)
                    base=ring[i,q]-.016*n
                    flat=np.outer(np.cos(a),u)+np.outer(np.sin(a),v)
                    bed=base+flat*moss.uniform(.015,.044,(6,1))
                    chip=base+n*.031+flat*moss.uniform(.007,.029,(6,1))
                    for h in range(6):
                        m.quad(FLOOD,bed[h-1],bed[h],chip[h],chip[h-1],col=.48)
                    jag(m,RAIN,chip,n,moss,.017,.71)
        spans=(slice(None,k+1),slice(k+1,None)) if j in (0,2) else (slice(None),)
        for part in spans:
            m.grid(FLOOD if j==2 else TRIM,ring[part],uv[part],tint[part],smooth=False,back=True)
        for i,k in ((0,start),(-1,stop-1)):
            jag(m,WHITE,ring[i,:-1],np.cross(up[k],front[k])*(1 if i else -1),g,.049,.72)
    # A fan of leaves at the junction with a hoop. On some fragments
    # only the vine from one junction towards the next survives.
    if seed%2==0:
        i = count//2
        base = centre[i]+front[i]*.26-.27*depth*up[i]
        for j in (-2,-1,0,1,2):
            k = i+j
            tip = centre[k]+front[k]*.286+(.31-.142*abs(j))*depth*up[k]
            bloom.folio(m,base,tip,front[i],depth*.083,.116,.067,n=7)
    for i in range(2,count-3,2):
        if seed%2==0 and abs(i+1-count//2)<3:
            continue
        out = front[i]
        root = centre[i]+out*.268
        for sign in (-1,1):
            tip = centre[i+2]+front[i+2]*.285+sign*depth*.307*up[i+2]
            bloom.folio(m,root,tip,out,depth*.088,.089,.044,n=6)
    cover = bays.m_cover(m)
    for i in (1+seed%2,count//2-1,count-5):
        # Two smaller stains, each on one actual triangular facet.
        # Stay beneath the lip, away from the open field of the carving.
        start=g.uniform(.07,.51)
        for j in (i,i+1):
            corner=web[j,3]
            along=web[j+1,3]-corner
            low=web[j,2]-corner
            u=np.array([.05,.54])[:,None,None]
            v=np.array([.02,.33+.16*start])[None,:,None]
            patch=corner+along*u+low*v
            _seam_moss(m,g if j==i else bays.rng(f"rib moss {seed} {i}"),patch,front[j])
        a,b = web[i,4],web[i+1,4]
        # Separate locks spring from different points along the lip.
        # The shorter ends fan out to either side of the long one.
        drop=g.uniform(.32,.68)
        for f,rake,reach in ((.18,-.23,.54),(.43,.07,.89),(.76,.31,.39)):
            root=a+f*(b-a)
            width=.21*(b-a)
            down=front[i]*(.092+.12*reach)-up[i]*drop*reach+rake*(b-a)
            roots.lock(cover,root-width,root+width,down,'beard',
                       bow=.036+.03*f,N=front[i])
        roots._rosette(cover,g,(a+b)*.5,g.uniform(.14,.31))
    if seed%3!=2:
        # Where the raised fillet survives, the climber must cross its
        # full 170 mm relief before diving back onto the recessed web.
        i = count-4 if seed%3==0 else 3
        proud=.0 if seed%3==0 else .17
        def local(u,x,z):
            return centre[i]+x*front[i]+z*up[i]+u*np.cross(up[i],front[i])
        path=np.stack([local(u,x,z*depth+.038+f*proud) for u,x,z,f in (
            (.04,-.36,.18,0.),(.08,-.376,.399,0.),(.147,-.275,.501,.16),
            (.133,-.165,.506,.82),(.096,-.04,.51,1.),(.03,.074,.51,1.),
            (-.037,.172,.512,.77),(-.092,.259,.506,.22),(-.159,.341,.374,.0),
            (-.263,.382,.17,0.),(-.474,.373,.01,0.),(-.651,.249,-.12,0.))])
        branch=roots._curve([path[8],local(.014,.377,.227*depth),web[i+1,2]+front[i]*.056,
                             web[i+1,1]],16)
        roots._root(cover,roots._curve(path,43),np.linspace(.076,.009,43),8,roll,1.21)
        roots._root(cover,branch,np.linspace(.044,.006,16),6,pitch,1.12)
        for k in (1,4,7,9):
            roots._ivy(m,g,path[k],front[i],g.uniform(.12,.29),g.uniform(.16,.48))
    # Fern litter collects in the channel beneath the raised lip.
    for j in range(4):
        i=g.integers(1,count-2)
        roots._wash(cover,g,web[i,4],unit(web[i+1,4]-web[i,4]),-front[i],.27,.124)
        for k in range(4):
            a=g.uniform(.04,.91)
            at=web[i,4]*(1.-a)+a*web[i+1,4]+up[i]*.009
            roots._fallen(m,g,at,up[i],g.uniform(.041,.134))

    def damp(p,n):
        # Water gathers at the underside of the arch and rises in streaks.
        x,y,z = p.T
        line = z*math.cos(pitch)-x*math.sin(pitch)+(x*x+z*z)/(2*radius)
        rise = .083*np.sin(9*x+seed)+.046*np.cos(17*y+x)
        run=.19*np.sin(6.2*x+seed)+.16*np.sin(11*z+16*x+seed)+.06*np.cos(38*x+7*y)
        stain=np.clip(.16+run+.53*(.08-line),0.,.72)
        return (1.-np.clip((rise-line)*2.,0.,1.)[:,None]*(.65,.53,.74))*(1.-stain[:,None]*[.91,.74,.88])
    m.shade(damp)
    return m


def _slab(m,g,at,size,along,normal,carved):
    """A piece of the web between two ribs. Its corners break at different
    depths under the rounded lip. Keep the foot in the soil, even on a bank.
    """
    across = np.cross(normal,along)
    span = size*along
    width = size*g.uniform(.51,.89)*across
    thick = size*g.uniform(.35,.59)
    a,b,c,d = g.uniform(.04,.37,4)
    outline = np.array([(-.5+a,-.5),(.5-b,-.5),(.5,-.5+b),(.5,.5-c),
                        (.5-c,.5),(-.5+d,.5),(-.5,.5-d),(-.5,-.5+a)])
    flat = outline[:,:1]*span+outline[:,1:]*width
    foot = at+flat*g.uniform(.85,1.06,(8,1))-.86*thick*normal
    edge = at+flat*g.uniform(.91,1.04,(8,1))+thick*normal*g.uniform(.25,.52,(8,1))
    lip = at+flat*g.uniform(.77,.89,(8,1))+.59*thick*normal
    # Sink short breaks along the old arris. Keep the contact points below.
    crack=(.5+.5*np.sin(13.13*lip[:,0]+8.32*lip[:,1]))**4
    lip-=normal*(.245*thick*crack)[:,None]
    tint = g.uniform(.56,.87)
    m.poly(FLOOD,foot[::-1],col=tint*.38)
    crown=lip.mean(0)+.026*normal
    # A broken stone keeps its old surface on a single plane. Project the
    # pieces of that plane together so mineral runs cross the fractures.
    axes=np.column_stack([along,across])
    rind=FLOOD if size>.35 and abs(normal[2])>.35 else RAIN
    offset=np.asarray(at)[:2]/3.1
    groove=int(abs(at[0]*3+at[1]*5))%8
    heart=crown+(lip-crown)*.54
    for j in (groove,(groove+3)%8):
        heart[j]-=normal*.19*thick
    for j in range(8):
        k=(j+1)%8
        tone=tint*(1.-.58*crack[j])
        if size<.48:
            q=np.stack([lip[j],lip[k],crown])
            m.tris(rind,q,q@axes/4.+offset,tone)
        else:
            q=np.stack([lip[j],lip[k],heart[k],heart[j]])
            m.quad(rind,*q,q@axes/4.+offset,tone*np.array([.57,.7,.94,.8]))
            q=np.stack([heart[j],heart[k],crown])
            m.tris(rind,q,q@axes/4.+offset,tone)
    for j in range(8):
        k = (j+1)%8
        shade=tint*g.uniform(.63,1.02)
        if size<.43 and not carved:
            # On small flakes the entire lower arris lies in the soil.
            m.quad(FLOOD,foot[j],foot[k],lip[k],lip[j],col=shade*np.array([.18,.21,.91,.95]))
        else:
            m.quad(FLOOD,foot[j],foot[k],edge[k],edge[j],col=tint*np.array([.19,.23,.67,.86]))
            m.quad(FLOOD,edge[j],edge[k],lip[k],lip[j],col=shade)
    if size>.84:
        m.hull(np.vstack((foot,lip)))
    if carved:
        # Sink both margins all the way through the fractured rind.
        # Expose the carved midrib where the old panel has worn away.
        base=crown-.29*span
        for i,(x,y) in enumerate(((.31,0.),(.14,-.29),(.14,.29))):
            length=.57 if i==groove else 1.
            t=np.linspace(0.,length,7)
            f=t[:,None]
            tangent=(x+.29)*span+y*width
            side=unit(np.cross(tangent,normal))
            axis=base+f*tangent+.025*size*np.sin(math.pi*f)*side
            half=size*(.002+.063*np.sin(math.pi*f)**.76)
            fade=np.sin(math.pi*f)
            sunk=axis-normal*(.045+thick*.264)
            ridge=axis+normal*size*(.055*fade+.013-.032*(2*f-1)**4)
            rim=axis+normal*size*(.018*fade-.008)
            rings=np.stack((sunk-side*half,rim-.84*side*half,
                            ridge,rim+.84*side*half,sunk+side*half),1)
            # Continue the grain down both shoulders. Projecting onto the
            # slab here would flatten the UV of the steep cut to a sliver.
            arc=np.linalg.norm(np.diff(rings,axis=1),axis=2)
            cross=np.cumsum(np.pad(arc,((0,0),(1,0))),axis=1)
            cross-=cross[:,2:3].copy()
            uv=np.stack([np.broadcast_to(f*np.linalg.norm(tangent),cross.shape),cross],2)/4.+offset
            tinting=np.broadcast_to([.29,.63,.98,.77,.28],(len(t),5))*tint
            m.grid(FLOOD,rings,uv,tinting,smooth=False)
            if length<1.:
                jag(m,FLOOD,rings[-1],unit(tangent),bays.rng(f"bud {at[0]}"),.027,.51)
    if size>.52 and g.random()<.73:
        i = g.integers(4)*2
        _seam_moss(m,g,np.stack([foot,edge,lip])[:,[i,i+1]],normal+unit(flat[i]+flat[i+1]))
        roots._rosette(bays.m_cover(m),g,(lip[i]+lip[i+1])/2,size*.29)


def _clear(x,y,r):
    # Winding path and the branch from its foot to the tunnel door.
    if abs(x-L.trail(y)) < .95+1.24*r or y+r>-.53:
        return False
    side,out = L.passage(x,y)
    if abs(side)<2.13+r and out> -2.24-r:
        return False
    if -16.-r<y<-13.+r and abs(x-(3.+2.135*(y+14.)))<2.4*(r+1.):
        return False
    # Three wet books with their own bearings, one beside each bend.
    return all(math.hypot(x-L.trail(v)-s*1.36,y-v)>r+.54
               for v,s in [(-13.,1),(-9.,-1),(-4.,1)])


def _drift(grid,x0,y0,seed):
    """Broad fragments grouped on the high side of each slide, splinters
    spread further down. Centres and slopes come from the actual facets.
    """
    m,g = Mesh(),bays.rng(f"slide-stone-{seed}")
    for j in range(6):
        x,y = (x0,y0)+g.uniform(-1.33,1.33,2)
        for i in range(8):
            u,v = (x,y)+g.uniform((-.86,-1.31),(.86,.41))
            size = g.uniform(.64,1.47) if i<2 else g.uniform(.11,.62)
            h = L.height_at(grid,u,v)
            if h < .05 or not _clear(u,v,.79*size):
                continue
            if i>=4:
                L.shingle(m,grid,g,u,v,size*.89,RAIN if j%2 else FLOOD,g.uniform(.46,.84))
                continue
            delta = .34*size
            grade = np.array([(L.height_at(grid,u+a,v+b)-L.height_at(grid,u-a,v-b))/(2*delta)
                              for a,b in ((delta,0.),(0.,delta))])
            lean = grade/max(1.,np.linalg.norm(grade)) + g.uniform(-.56,.56,2)
            normal = unit([-lean[0],-lean[1],1.])
            turn = g.uniform(0.,math.tau)
            along = unit(np.cross([math.sin(turn),math.cos(turn),0.],normal))
            _slab(m,g,(u,v,h+size*g.uniform(-.084,.087)),size,along,normal,i==0 and j%2==0)
    # Darken the marble at its actual burial height, with damp along cracks.
    for p,uv,c,n in (row for mat in (WHITE,FLOOD,RAIN) for row in m.parts.get(mat,())):
        pts=p.reshape(-1,3)
        height=np.array([L.height_at(grid,x,y) for x,y,_ in pts])
        u,v,z=pts.T
        tone=np.clip(1.15-3.4*(z-height)+.19*np.sin(11*u-19*v),0.,1.)
        c*=1.-tone.reshape(p.shape[:2]+(1,))*[.81,.71,.88]
    return m


def _bank(grid,index):
    """The tunnel cut exposes the edges of the fallen courses. Step along
    it in doorway coordinates and bed each stone in its own facet.
    """
    m,g = Mesh(),bays.rng(f"bank-stone-{index}")
    cover = bays.m_cover(m)
    east = np.array([math.cos(.55),-math.sin(.55),0.])
    downhill = np.array([-math.sin(.55),-math.cos(.55),0.])
    for i in range(34):
        out = .38+index*1.46+g.uniform(-.21,1.53)
        side = g.uniform(-2.78,-1.63)
        x,y,_ = (7.1,-8.,0.)+out*downhill+side*east
        height = L.height_at(grid,x,y)
        # The two paths converge sharply near the toe.
        free = min((x-L.trail(y)-.91)/1.23,-side-1.02,out+.09)
        size = min(g.uniform(.48,1.14) if i<15 else g.uniform(.16,.61),free*1.39)
        if size<.12 or height<.055:
            continue
        at = np.array([x,y,height])
        normal = unit(east+g.uniform(-.32,.46)*downhill+[0.,0.,g.uniform(.16,.93)])
        length = unit(np.cross(normal,(0.,0.,1.)))
        angle = g.uniform(-.89,.89)
        along = length*math.cos(angle)+np.cross(length,normal)*math.sin(angle)
        _slab(m,g,at,size,along,normal,i%7==0)
        if size>.41 and i%2:
            joint = at+size*.16*normal
            roots._canopy(cover,g,joint,size*.62)
            roots._ivy(m,g,joint,east,size*.61,size*g.uniform(.57,1.16))
            roots.lock(cover,joint-size*.18*length,joint+size*.18*length,
                       size*(.29*east+[0.,0.,-.65]),'beard',bow=.07,N=east)
    return m


def _abutment(grid,y,sign):
    """Rubble bank against the exposed square shelf end. Keep the stone
    bearing clear for a loose book and the near side free for its reader.
    """
    m,g = Mesh(),bays.rng(f"abutment-{y}")
    cover = bays.m_cover(m)
    x = L.trail(y)+1.36*sign
    h = L.height_at(grid,x,y)
    front = np.array([0.,-1.,0.])
    outer = np.array([float(sign),0.,0.])
    for side,across,w,d in ((front,outer,.36,.29),(outer,front,.29,.36)):
        base = (x,y,h-.15)+d*side
        roots._wash(cover,g,base,across,-side,w*2,.45)
        for a in (-.81,-.23,.64):
            at = base+across*a*w+side*.012+[0.,0.,g.uniform(.19,.31)]
            roots._ivy(m,g,at,side,.19,.32)
        if y!=-13.:
            roots._canopy(cover,g,base+across*w*.71+side*.085+[0.,0.,.10],.29)
    if y==-13.:
        # The lowest plinth is right on the fork. Chock its overhang with
        # upright splinters and keep the trailing plants on the uphill end.
        for i,(dx,dy,size) in enumerate(((-.16,-.34,.48),(.07,-.34,.38),
                                        (.37,.09,.49),(.41,.28,.39),(.23,.54,.56))):
            u,v = x+dx,y+dy
            at = np.array((u,v,L.height_at(grid,u,v)))
            normal = unit([g.uniform(-.35,.35),-1.,.37] if i<2 else [1.,-.31,.48])
            along = unit(np.cross(normal,[1.,.45,.0]))
            _slab(m,g,at,size,along,normal,False)
            roots._rosette(cover,g,at+size*.15*normal,size*.46)
        for i in range(15):
            u,v = x+g.uniform(-.29,.15),y+g.uniform(-.49,-.31)
            z = L.height_at(grid,u,v)
            L.shingle(m,grid,g,u,v,g.uniform(.075,.21),FLOOD,g.uniform(.46,.77))
        return m
    # Slabs stacked under the projecting downhill corner.
    for i in range(38):
        a = g.uniform(-.09,1.64)
        t = g.uniform(.52,1.55)
        u,v,_ = (x,y,0.)+t*(math.cos(a)*outer+math.sin(a)*front)
        size = min(g.uniform(.26,.78) if i<12 else g.uniform(.11,.47),
                   (abs(u-L.trail(v))-.94), (t-.42)*1.65)
        if size<.09:
            continue
        z = L.height_at(grid,u,v)
        at = np.array([u,v,z])
        if i>=12:
            L.shingle(m,grid,g,u,v,size,FLOOD,g.uniform(.47,.86))
            continue
        normal = unit([g.uniform(-.6,.6),g.uniform(-.9,.14),1.])
        along = unit(np.cross(normal,front))
        _slab(m,g,at,size,along,normal,False)
        roots._rosette(cover,g,at+normal*size*.19,size*.53)
    return m


def _verge(grid):
    """Loose chips above the west edge of the tread. Leave the faces bare."""
    m,g = Mesh(),bays.rng("verge-chips")
    for y in (-14.7,-13.1,-12.3,-10.7,-9.75,-8.28,-6.34,-4.45,-2.66):
        for i in range(8):
            v = y+g.uniform(-.64,.64)
            size = g.uniform(.39,.71) if i<2 else g.uniform(.08,.32)
            u = L.trail(v)-g.uniform(1.04,1.71)-size
            if not _clear(u,v,.73*size):
                continue
            h = L.height_at(grid,u,v)
            at = np.array([u,v,h])
            if i<2:
                normal = unit([g.uniform(-.21,.24),g.uniform(-.76,-.1),1.])
                _slab(m,g,at,size,unit(np.cross(normal,(0.,1.,0.))),normal,False)
            else:
                L.shingle(m,grid,g,u,v,size,FLOOD,g.uniform(.45,.84))
    return m


def scatter(P,grid,ground=.95):
    """Gandranen's fallen shell, measured from the island datum."""
    for i,(x,y,length,turn,pitch,roll,depth,lift) in enumerate((
            (-5.98,-3.14,4.64,.21,.40,.26,.89,.44),
            (-7.44,-7.63,4.84,.78,.54,.16,.98,.51),
            (-3.43,-9.78,4.72,-.22,-.18,.63,.84,.22),
            (-4.11,-13.69,3.63,.64,.39,.33,.69,.32),
            (3.48,-2.54,4.55,-.61,-.36,.27,.93,.44),
            (2.53,-5.86,3.11,-.29,-.43,.68,.79,.32),
            (9.86,-10.49,3.6,1.17,.41,.51,.93,.35))):
        P.put(f"AyTornRib{i}",lambda i=i,length=length,depth=depth,pitch=pitch,roll=roll:
              rib(length,depth,pitch,roll,seed=i),x,y,ground+L.height_at(grid,x,y)+lift,turn)
    banks = [(-6.,-2.),(-4.,-4.9),(-8.,-5.4),(-6.,-8.),(-2.8,-7.8),
             (-8.4,-10.9),(-4.,-11.4),(-1.5,-11.7),(-6.8,-13.4),(-3.6,-13.9),
             (2.1,-2.5),(5.7,-2.9),(2.65,-5.9),(2.8,-7.4),(10.4,-10.4),(9.5,-13.4)]
    for i,(x,y) in enumerate(banks):
        P.put(f"AyShellBed{i}",lambda x=x,y=y,i=i:_drift(grid,x,y,i),0.,0.,ground)
    for i in range(4):
        P.put(f"AyCutBed{i}",lambda i=i:_bank(grid,i),0.,0.,ground)
    for i,(y,s) in enumerate([(-13.,1),(-9.,-1),(-4.,1)]):
        P.put(f"AyLostFoot{i}",lambda y=y,s=s:_abutment(grid,y,s),0.,0.,ground)
    P.put("AySlideVerge",lambda:_verge(grid),0.,0.,ground)
