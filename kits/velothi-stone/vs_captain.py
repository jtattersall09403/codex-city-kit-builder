"""The silt carried down to the captain's hall, measured from its first bay."""
from vs_stock import ASH, Mesh, np, noise2, math, sh


def silt(length, *, cracked=False):
    """A continuous crust tapering at the edges with a scatter of detached flakes."""
    m = Mesh()
    rng = np.random.default_rng(402)
    def track(y):
        return .18*np.sin(1.36*y)+.11*np.sin(y*2.33+.9)
    def bank(y, sign):
        rough = noise2(y*9,y*3,67+sign)
        return track(y)+sign*(1.23+.22*np.sin(y*1.92+sign)+.135*np.sin(y*3.44)+.35*rough)
    def ground(x,y):
        d = np.minimum(x-bank(y,-1),bank(y,1)-x)
        worn = noise2(x*5., y*5.,43)
        drift = .031+.026*np.cos((x-track(y))*1.91)+.017*worn+.016*noise2(x,y,1)
        return np.minimum.reduce([drift,.17*d+.003+worn*.012,.28*y-.16,.28*(length-y)-.16])
    a,b = np.meshgrid(np.linspace(-1,1,33),np.linspace(0,length,355))
    # Pack more vertices along the two crumbling edges than on the beaten path.
    t = .5+.5*(1.33*a-.33*a**3)
    x = (1-t)*(bank(b,-1)-.13)+t*(bank(b,1)+.13)
    z = ground(x,b)
    p = np.stack((x,b,z),2)
    brown = np.array([.46,.38,.30])
    shade = .88+.22*np.clip(z/.04,0,1)+.15*noise2(x*11,b*11,2)
    m.grid(ASH,p,p[:,:,:2]/2.5,shade[...,None]*brown,True)
    # A deeper stationary bank below the broken last bay.
    u,v = np.meshgrid(np.linspace(-3.7,-.72,36),np.linspace(length-4.5,length,49))
    h = .295*np.exp(-((v-length+1.4)/1.22)**2-((u+3.4)/1.48)**2)+.037*noise2(4*u,4*v,53)-.029
    h = np.minimum(h,.64*np.minimum.reduce([u+3.7,-.72-u,length-v,v-length+4.5])-.04)
    p = np.stack((u,v,h),2)
    m.grid(ASH,p,p[:,:,:2]/2.5,brown*.88,True)
    # The crust is a separate removable dressing. The floor beneath
    # is continuous, so it also works as a swept and packed surface.
    if not cracked:
        return m
    m = Mesh()
    # Flat plates of dried mud: sink one edge and leave the other curling up.
    q = 390
    v = rng.uniform(.68,length-.68,q)
    side = rng.choice([-1,1],q)
    u = np.where(side>0,bank(v,1),bank(v,-1))+side*rng.exponential(.073,q)-.027
    radius = rng.uniform(.007,.046,(q,1))*rng.uniform(.58,1.3,(q,5))
    t = rng.uniform(0,math.tau,(q,1))+np.arange(5)*(math.tau/5)
    edge = np.stack((u[:,None]+radius*np.cos(t),v[:,None]+radius*np.sin(t),
                     rng.uniform(-.007,.009,(q,5))),2)
    # Chisel the thin, turned up lip on each broken plate. Sink the
    # torn undersides into the paving so no shape appears to float.
    centre = np.stack((u,v,rng.uniform(.005,.016,q)),1)
    lip=.76*edge+.24*centre[:,None]
    lip[:,:,2]+=radius*.22
    foot=edge.copy()
    foot[:,:,2]=-.004
    peaks=np.broadcast_to(centre[:,None],edge.shape)
    right=np.roll(lip,-1,1)
    hull=np.stack([np.stack([foot,np.roll(foot,-1,1),right],2),
                   np.stack([foot,right,lip],2),np.stack([lip,right,peaks],2)],2)
    p=hull.reshape(-1,3,3)
    col=rng.uniform(.68,1.23,(q,1,1,1,1))*brown
    col=col*np.array([.46,.82,1.13])[None,None,:,None,None]
    m.tris(ASH,p,p[:,:,:2]/2.5,np.broadcast_to(col,hull.shape).reshape(p.shape))
    # The cracks are open joints between neighbouring plates. Break each
    # common edge in the same place on both sides before parting the lips.
    n = 431
    v = rng.uniform(.61,length-.61,n)
    u = track(v)+rng.uniform(-1.18,1.18,n)
    # The bedding breaks up most densely in local patches at the
    # margins. Wheel tracks and swept areas have no raised lip.
    u[:168]=track(v[:168])+rng.choice([-1.,1.],168)*rng.uniform(.63,1.23,168)
    cells = sh.voronoi_polygons(sh.MultiPoint(np.c_[u,v]))
    pieces = sh.intersection(sh.get_parts(cells),sh.box(-1.59,.61,1.59,length-.61))
    pieces = pieces[~sh.is_empty(pieces)]
    xy, ids = sh.get_coordinates(sh.orient_polygons(pieces),return_index=True)
    first = np.r_[True,np.diff(ids)!=0]
    ends = np.stack([xy[~np.roll(first,-1)],xy[~first]],1)
    ids = ids[~first]
    mid = ends.mean(1)
    dist = np.linalg.norm(ends[:,0]-ends[:,1],axis=1)
    mid += np.sin(mid*[133.,93.])*np.minimum(dist[:,None]*.074,.019)
    # The polygon centroid keeps the fan inside even on the boundary.
    c = sh.get_coordinates(sh.centroid(pieces))[ids]
    taper = rng.uniform(.008,.025,len(pieces))[ids,None]
    curl = rng.uniform(.005,.016,len(pieces))[ids,None]
    def rings(xy):
        lip = xy+taper*(c-xy)
        core = xy+.32*(c-xy)
        cover = ground(*lip.T)
        # Foot traffic at the centre crushes the edges almost flush.
        d = np.abs(lip[:,0]-track(lip[:,1]))
        lift = curl[:,0]*(.83+.23*np.sin(lip[:,0]*48+lip[:,1]*19))
        exposed=np.clip((d-.26)*1.83+.35*np.sin(8*lip[:,1]+5*lip[:,0]),0,1)
        lift=lift*exposed-.016*(1-exposed)
        lift *= np.clip(cover/.021,0,1)
        toe = xy+.74*taper*(c-xy)
        return (np.c_[toe,cover-.014],np.c_[lip,cover+lift],
                np.c_[core,ground(*core.T)+.46*lift])
    start, hinge, end = rings(ends[:,0]),rings(mid),rings(ends[:,1])
    peak = np.c_[c,ground(*c.T)+.004-.021*np.clip(1.-abs(c[:,0]-track(c[:,1]))/.68,0,1)]
    tint = rng.uniform(.94,1.07,len(pieces))[ids,None,None,None]*brown
    for (a,b,c0),(d,e,f) in ((start,hinge),(hinge,end)):
        vertices = np.stack((a,b,c0,d,e,f,peak),1)
        faces = [[0,3,4],[0,4,1],[1,4,5],[1,5,2],[2,5,6]]
        tri = vertices[:,faces]
        # Dark dust below the rim, sun-bleached flakes on the curl.
        shade = np.array([[.67,.67,.91],[.67,.91,.91],[1.06,1.06,1.],
                          [1.11,1.,1.],[1.,1.,.98]])
        col = tint*shade[None,:,:,None]
        p = tri.reshape(-1,3,3)
        m.tris(ASH,p,p[:,:,:2]/2.5,col.reshape(p.shape))
    # Each crumbling edge leaves a small family of flakes. Bury the
    # feet in the road, leaving the disturbed lip above the dust.
    n=1640
    chosen=rng.choice(len(mid),n)
    centre=mid[chosen]
    r=rng.uniform(.006,.039,(n,1))
    a=rng.uniform(-math.pi,math.pi,(n,1))+np.arange(4)*math.pi/2
    xy=centre+rng.normal(0.,.033,(n,2))
    h=ground(*xy.T)
    q=xy[:,None]+r[...,None]*np.stack([np.cos(a),np.sin(a)],2)
    top=np.c_[xy,np.maximum(h,0.)+r[:,0]*.70+.009]
    edge=np.dstack([q,np.minimum(h[:,None]-.006+0*a,ground(*np.moveaxis(q,2,0))-.002)])
    chips=np.stack([edge,np.roll(edge,-1,1),np.broadcast_to(top[:,None],edge.shape)],2)
    chips=chips[h>.005]
    col=rng.uniform(.38,1.42,(len(chips),1,1,1))*brown
    p=chips.reshape(-1,3,3)
    m.tris(ASH,p,p[...,:2]/2.5,np.broadcast_to(col,chips.shape).reshape(p.shape))
    return m
