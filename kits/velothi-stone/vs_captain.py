"""The silt carried down to the captain's hall, measured from its first bay."""
from vs_stock import ASH, Mesh, np, noise2, math


def silt(length):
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
    # Flat plates of dried mud: sink one edge and leave the other curling up.
    q = 1080
    v = rng.uniform(.68,length-.68,q)
    side = rng.choice([-1,1],q)
    u = np.where(side>0,bank(v,1),bank(v,-1))+side*rng.exponential(.106,q)
    radius = rng.uniform(.008,.062,(q,1))*rng.uniform(.58,1.3,(q,5))
    t = rng.uniform(0,math.tau,(q,1))+np.arange(5)*(math.tau/5)
    edge = np.stack((u[:,None]+radius*np.cos(t),v[:,None]+radius*np.sin(t),
                     rng.uniform(-.004,.006,(q,5))),2)
    centre = np.stack((u,v,rng.uniform(.005,.016,q)),1)
    chips = np.stack((edge,np.roll(edge,-1,1),np.broadcast_to(centre[:,None],edge.shape)),2)
    p = chips.reshape(-1,3)
    col = np.repeat(rng.uniform(.76,1.23,(q,1))*brown,15,0)
    m.tris(ASH,p,p[:,:2]/2.5,col)
    # Hairline splits collect darker dust in two lines where carts ran.
    # A lip of brittle fragments along the splits. One end of each flake
    # is still in the road and the opposite side curls above the crevice.
    spall=[]
    for i in range(68):
        y0=rng.uniform(1.,length-1.)
        x0=track(y0)+rng.choice((-1,1))*rng.uniform(.23,.83)
        angle=rng.uniform(-.8,.8)
        def vein(x0,y0,angle,reach,width,n):
            a=angle+rng.uniform(-.94,.94,n)
            xy=np.c_[x0+reach*np.cumsum(np.sin(a))/n,y0+reach*np.cumsum(np.cos(a))/n]
            t=np.arange(n)
            d=width*(1-t/n)*rng.uniform(.31,1.51,n)
            points=np.c_[xy,ground(*xy.T)+.0035]
            points[:,2]=np.maximum(points[:,2],.001)
            shift=d[:,None]*np.c_[np.cos(a),-np.sin(a),0*t]
            cut=np.stack([points-shift,points,points+shift],1)
            m.grid(ASH,cut,cut[...,:2]/2.5,np.broadcast_to(
                np.array([.69,.21,.63])[None,:,None]*brown,cut.shape),False)
            return xy
        v=vein(x0,y0,angle,.49,.016,11)
        for j in range(1,9):
            along=v[j+1]-v[j]
            cross=along[::-1]*[1.,-1.]*rng.choice([-1,1])*rng.uniform(.48,1.15)
            x=v[j]+.09*cross
            spall.append([x,x+.8*along,x+.78*along+cross,x+cross*.68])
        for sign,j in ((-1,4),(1,7)):
            vein(*v[j],angle+sign*1.18,.19,.009,5)
    plates=np.array(spall)
    # Keep the two banks facing up, with the high edge next to the cut.
    z=ground(*np.moveaxis(plates,2,0))+[.011,.014,-.002,-.004]
    plates=np.concatenate([plates,z[...,None]],2)
    t=plates[:,[0,1,2,0,2,3]].reshape(-1,3,3)
    turn=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])[:,2]<0
    t[turn]=t[turn,::-1]
    c=rng.uniform(.69,1.37,(len(t),1,1))*brown
    m.tris(ASH,t,t[...,:2]/2.5,np.broadcast_to(c,t.shape))
    return m
