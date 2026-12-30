"""House carving and fittings for the drivers' towers. Distances in face metres."""
from vs_stock import (TRIM, FLOOR, METAL, BRZ, CUT, WOOD, Face, Mesh, craft, math,
                      np, rand, row, sweep, tube, unit, curve)
import vs_tower as T

STONE = craft.Stock(TRIM, dict(a=CUT["plain"], rib=CUT["rib"], end=CUT["plain"]), 2., "stone")


def frame(m, f, o, w, out, band, notch=False):
    """Rolls each side of a sunk ribbon. Measure its inscription along the middle."""
    p = np.roll(o, -1, axis=0) if notch else np.vstack((o,o[0]))
    tangents = unit(np.diff(p, axis=0))
    a = np.vstack((tangents[0] if notch else tangents[-1], tangents))
    b = np.vstack((tangents, tangents[-1] if notch else tangents[0]))
    normal = (a+b)[:, [1,0]]*[1,-1]/(1+(a*b).sum(1))[:,None]
    if notch:
        normal[[0,-1],1] = 0
    def course(d, depth):
        q = p+w*d*normal
        return f.at(q[:,0],q[:,1],out*depth)
    centre = course(.5,1)
    u = np.r_[0,np.cumsum(np.linalg.norm(np.diff(centre,axis=0),axis=1))]/2
    # Keep the corner of the fluting in shadow, with light on both arrises.
    profile = [(0,0), (0,.83), (.08,1), (.15,1), (.19,.80),
               (.81,.80), (.85,1), (.92,1), (1,.78), (1,0)]
    for i,(d,h) in enumerate(profile[:-1]):
        q = np.stack((course(d,h),course(*profile[i+1])),1)
        k = band if i==4 else "plain"
        v = [row(k,.98),row(k,.02)]
        uv = np.stack(np.broadcast_arrays(u[:,None],np.array(v)[None]),-1)
        m.grid(TRIM,q,uv,(.56,1.12,1,.58,.85,1.04,.98,.76,.6)[i],False)


def fan(m, f, x, z, depth, size=.32, count=7, spread=1.18):
    """A spray of fluted stone leaves, emerging from one heel."""
    for i,t in enumerate(np.linspace(-spread,spread,count)):
        length = size*(1-.22*abs(t))
        p = np.array([0,.35,.72,.9,1.])
        X = x+np.sin(t)*length*(p+.08)
        Z = z+np.cos(t)*length*p
        path = f.at(X,Z,depth+size*np.array([-.14,-.06,-.035,-.05,-.12]))
        sweep(m,TRIM,path,size*np.array([.036,.123,.202,.15,.025])*7/count,
              size*np.array([.18,.23,.24,.15,.07]), f.out, .96+.09*(i%2), band="plain")


def stirrups():
    """A matched pair of permanent tie rings for the archer's hanging gear."""
    m = Mesh()
    for x in (-.43,.43):
        craft.turned(m,(x,0,.125),(0,-1,0),[(0,.073),(.025,.073),(.033,.062),
                     (.047,.038),(.109,.038),(.119,.055),(.136,.045)],BRZ,"plate",12)
        a = np.linspace(0,math.tau,25)
        tube(m,METAL,np.stack([x+.129*np.sin(a),-.081-.021*np.cos(a),.13*np.cos(a)],1),.022,8,1.22)
    return m


def stair_trim(m, x, y, h, run):
    """A scarred wooden grip over the bronze strap, ferruled at every post."""
    n = round(h/.225)
    posts = np.array([(x+(i+.5)*run/n,y-.5,(i+1)*h/n+.85) for i in range(0,n-3,3)])
    if len(posts)<2:
        return
    along = unit(posts[-1]-posts[0])
    rise = np.array([-along[2],0,along[0]])
    for i,(a,b) in enumerate(zip(posts,posts[1:])):
        craft.member(m,a+.067*rise,b+.067*rise,.106,.068,WOOD,f"beam{i%2}",arris=.015,seed=i+12)
    for a in posts:
        craft.hoop(m,a+.031*rise,along,.124,.159,.055,BRZ,"strap",up=rise,gauge=.012)
        craft.turned(m,a,[0,0,-1],[(.06,.045),(.095,.061),(.124,.041),(.18,.035)],BRZ,"plate",8)


def stele(w=1., h=2., seed=0, *, deep=0.):
    """Pointed red-backed panel with a double edge and a carved flowering stem."""
    m = Mesh()
    f = Face((-w/2,0,0),(w/2,0,0),(-w/2,0,h),(w/2,0,h))
    a = np.array([(.5,0),(.5,.63),(.47,.76),(.36,.86),(.19,.94),(0,1)])
    o = np.vstack([a,a[-2::-1]*[-1,1]])*[w,h]+[w/2,0]
    if deep:
        # A projecting shrine over the cornice runs back into the vault.
        from vs_stock import mesh
        q = mesh.inset(o,[-.115]*len(o))
        front = f.at(q[:,0],q[:,1])
        for a,b in zip(front,np.roll(front,-1,0)):
            m.quad(FLOOR,a,a-f.out*deep,b-f.out*deep,b,None,.77)
        m.poly(FLOOR,front,None,.55)
        craft.member(m,(-w*.72,deep/2,-.139),(w*.72,deep/2,-.139),
                     deep+.124,.126,STONE,"rib",arris=.018)
    frame(m,f,o,.115,.11,"rib")
    m.poly(FLOOR,f.at(o[:,0],o[:,1],.012),o/2,(.72,.27,.19))
    s = o*[.69,.78]+[w*.155,.04*h]
    T.surround(m,f,s,.045,.068,"names",notch=False)
    m.poly(FLOOR,f.at(s[:,0],s[:,1],.048),s/2+seed*.13,1.08)
    for i in range(3):
        fan(m,f,w/2,h*(.13+.208*i),.074,min(w*.37,h*.23),5,1.04)
    return m


def crest(w=2.6):
    """An ancestral crescent above the open way into the captain's crypt."""
    m = Mesh()
    for i in range(3):
        a = w/2-i*.145
        craft.member(m,(-a,-.19, .095+i*.17),(a,-.19,.095+i*.17),.43+.068*i,
                     .176,STONE,"rib" if i!=1 else "a",arris=.031,seed=i)
    m.add(stele(.94,1.65),(0,-.04,.51))
    for s in (-1,1):
        p=curve([(0,-.36,.63),(s*.44,-.36,.67),(s*.86,-.36,.92),
                 (s*1.04,-.36,1.37),(s*.98,-.36,1.88)],4)
        q=np.linspace(0,1,len(p))
        sweep(m,TRIM,p,.32-.30*q*q,.18-.15*q*q,(0,-1,0),1.12)
        craft.member(m,(s*.96,-.05,-.45),(s*.96,-.29,.04),.17,.21,STONE,"a",arris=.026)
    return m


def chipped_pier(seed=0):
    """Broken skirts on the fluted post, with a ragged exposed core."""
    m,R=Mesh(),rand(f"spalled{seed}")
    for i in range(5):
        base = i*.61
        a = np.linspace(0,math.tau,17)
        extent = np.array([[.196,.148] for _ in a])
        ring = extent*np.stack([np.cos(a),np.sin(a)],1)/np.maximum(abs(np.cos(a)),abs(np.sin(a)))[:,None]
        z = np.array([R.uniform(.11,.42) if i in (0,3) and j in (2,3,4,5) else R.uniform(.012,.036) for j in range(16)])
        z = np.r_[z,z[0]]
        lower = np.c_[ring*.74,np.full(len(a),base)]
        broken = np.c_[ring,base+z]
        shoulder = np.c_[ring, np.full(len(a),base+.566)]
        cap = np.c_[ring*.86,np.full(len(a),base+.606)]
        for p,q,c in ((lower,broken,.65),(broken,shoulder,1.02),(shoulder,cap,1.13)):
            G = np.stack([p,q],0)
            length = np.r_[0,np.cumsum(np.linalg.norm(np.diff(ring,axis=0),axis=1))]
            m.grid(FLOOR,G,np.stack(np.broadcast_arrays(length[None]/3,G[:,:,2]/3),-1),c,False)
        m.poly(FLOOR,lower[-1:0:-1],None,.5)
        m.poly(FLOOR,cap[:-1],None,.87)
    return m
