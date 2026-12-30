"""The silt carried down to the captain's hall, measured from its first bay."""
from vs_stock import ASH, Mesh, np, noise2, math


def silt(length, *, cracked=False):
    """A continuous crust tapering at the edges with a scatter of detached flakes."""
    m = Mesh()
    rng = np.random.default_rng(402)
    def track(y):
        return .18*np.sin(1.36*y)+.11*np.sin(y*2.33+.9)
    def bank(y, sign):
        rough = noise2(y*9,y*3,67+sign)
        return track(y)+sign*(1.23+.22*np.sin(y*1.92+sign)+.135*np.sin(y*3.44)+.19*rough+.024*np.sin(y*39+sign))
    def ground(x,y):
        d = np.minimum(x-bank(y,-1),bank(y,1)-x)
        worn = noise2(x*5., y*5.,43)
        drift = .031+.026*np.cos((x-track(y))*1.91)+.017*worn+.016*noise2(x,y,1)
        return np.minimum.reduce([drift,.17*d+.003+worn*.012,.28*y-.16,.28*(length-y)-.16])
    a,b = np.meshgrid(np.linspace(-1,1,31),np.linspace(0,length,552))
    # Pack more vertices along the two crumbling edges than on the beaten path.
    t = .5+.5*(1.33*a-.33*a**3)
    x = (1-t)*(bank(b,-1)-.13)+t*(bank(b,1)+.13)
    z = ground(x,b)
    p = np.stack((x,b,z),2)
    brown = np.array([.46,.38,.30])
    shade = .88+.22*np.clip(z/.04,0,1)+.15*noise2(x*11,b*11,2)
    # Fine, darker sediment clings to the damp flags under the thinning lip.
    shade *= .74+.26*np.clip(z/.038,0,1)
    m.grid(ASH,p,p[:,:,:2]/2.5,shade[...,None]*brown,True)
    # A deeper stationary bank below the broken last bay.
    u,v = np.meshgrid(np.linspace(-3.7,-.72,36),np.linspace(max(0.,length-4.5),length,49))
    h = .295*np.exp(-((v-length+1.4)/1.22)**2-((u+3.4)/1.48)**2)+.037*noise2(4*u,4*v,53)-.029
    h = np.minimum(h,.64*np.minimum.reduce([u+3.7,-.72-u,length-v,v-max(0.,length-4.5)])-.04)
    p = np.stack((u,v,h),2)
    m.grid(ASH,p,p[:,:,:2]/2.5,brown*.88,True)
    # The crust is a separate removable dressing. The floor beneath
    # is continuous, so it also works as a swept and packed surface.
    if not cracked:
        return m
    m = Mesh()
    def bed(xy):
        """Height on the two actual triangles of each strip of the silt bed."""
        out = xy.shape[:-1]
        u,v = xy.reshape(-1,2).T
        j = np.clip(v*(len(x)-1)/length,0,len(x)-1.00001)
        lo = j.astype(int)
        t = (j-lo)[:,None]
        # Cut the strip by the transverse line through each point. Interleave
        # the intersections with the diagonal edges to retain every bend.
        def section(field):
            straight = (1-t)*field[lo]+t*field[lo+1]
            diag = (1-t)*field[lo,:-1]+t*field[lo+1,1:]
            cut = np.empty((len(u),2*field.shape[1]-1))
            cut[:,::2],cut[:,1::2] = straight,diag
            return cut
        X,H = section(x),section(z)
        i = np.arange(len(u))
        k = np.clip((X<=u[:,None]).sum(1)-1,0,X.shape[1]-2)
        f = np.clip((u-X[i,k])/np.maximum(1.e-8,X[i,k+1]-X[i,k]),0,1)
        return (H[i,k]+f*(H[i,k+1]-H[i,k])).reshape(out)

    def fissure(path, strength, across):
        # A fine dark split exposes damp clay. The bright, lifted flake
        # on either side turns down into the bed. Vary each lip independently.
        n = len(path)
        left,right = rng.uniform(.46,1.29,(2,n))
        width = .001+.005*strength
        curl = .001+.009*strength
        offsets = np.column_stack((-width-5*left*curl,-width-2*left*curl,
                                   -width-.38*left*curl,-width,0*width,
                                   width,width+.32*right*curl,
                                   width+2*right*curl,width+5*right*curl))
        xy = path[:,None]+offsets[...,None]*across
        cover = bed(xy)
        lift = np.column_stack((-curl,.42*left*curl,left*curl,0*width,0*width,
                                0*width,right*curl,.37*right*curl,-curl))
        h = cover+.0016+lift
        h -= .012*(1-np.clip(strength[:,None]*6,0,1))
        h[0] = cover[0]-.003
        h[-1] = cover[-1]-.003
        p = np.dstack((xy,h))
        value = np.array([.72,1.,1.19,.48,.28,.49,1.17,.98,.68])
        colour = value[None,:,None]*brown*rng.uniform(.86,1.14,(n,1,1))
        m.grid(ASH,p,xy/2.5,colour)

    # Paired drying lines follow the worn margins of the cart track. Short
    # irregular forks bleed off into the packed ground and gradually close.
    sources = []
    for side in (-1,1):
        v = np.linspace(.72,length-.72,554)
        u = track(v)*.58+side*(.61+.093*np.sin(v*2.7+side)+.042*np.sin(9*v))
        u += .027*np.cos(v*17+side)+rng.normal(0,.012,len(v))
        path = np.column_stack((u,v))
        strength = np.clip(.55+.36*np.sin(v*5+side)+.27*np.cos(13*v)+
                           rng.uniform(-.27,.27,len(v)),0,1)
        fissure(path,strength,np.array([1.,0.]))
        sources.append(path[strength>.64])
        starts = np.flatnonzero((strength>.55)&(v>1.)&(v<length-1.))
        for start in rng.choice(starts,30):
            a = rng.uniform(.32,1.31)*rng.choice([-1,1])
            direction = np.array([math.sin(a),math.cos(a)])
            normal = np.array([direction[1],-direction[0]])
            t = np.linspace(0,1,11)
            kink = .018*np.sin(7*t)+rng.normal(0,.008,len(t))
            kink[0] = 0
            branch = (path[start]+direction*t[:,None]*rng.uniform(.16,.42)
                      +normal*kink[:,None])
            fissure(branch,.72*(1-t)*rng.uniform(.53,1.27,len(t)),normal)
            sources.append(branch[:5])

    # Broken flakes accumulate in small groups along the splits and on
    # the paving at either side. Their five-sided tops sag toward the centre.
    n = 664
    points = np.concatenate(sources)
    xy = points[rng.choice(len(points),n)]+rng.normal(0,.037,(n,2))
    v = rng.uniform(.74,length-.74,284)
    sign = rng.choice([-1,1],len(v))
    xy[:len(v),0] = np.where(sign>0,bank(v,1),bank(v,-1))+rng.normal(0,.049,len(v))
    xy[:len(v),1] = v
    r = rng.uniform(.009,.043,(n,1))
    a = rng.uniform(0,math.tau,(n,1))+np.arange(5)*(math.tau/5)
    radius = r*rng.uniform(.71,1.24,(n,5))
    rim = xy[:,None]+radius[...,None]*np.stack((np.cos(a),np.sin(a)),2)
    h = np.maximum(0,bed(rim))
    height = .0018+r*rng.uniform(.025,.26,(n,5))
    top = np.dstack((rim,h+height))
    bottom = np.dstack((rim,h-.008))
    centre = np.c_[xy,np.maximum(0,bed(xy))+.002+r[:,0]*.047]
    adjacent = np.roll(top,-1,1)
    faces = np.stack([np.stack([bottom,np.roll(bottom,-1,1),adjacent],2),
                      np.stack([bottom,adjacent,top],2),
                      np.stack([top,adjacent,np.broadcast_to(centre[:,None],top.shape)],2)],2)
    shade = np.array([[.42,.47,.89],[.42,.89,.91],[1.14,1.11,.91]])
    colours = rng.uniform(.74,1.20,(n,1,1,1,1))*shade[None,None,:,:,None]*brown
    m.tris(ASH,faces,faces[...,:2]/2.5,np.broadcast_to(colours,faces.shape))
    return m
