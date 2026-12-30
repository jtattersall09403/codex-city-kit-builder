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
    profile = [(0,0), (0,.83), (.08,1), (.122,1), (.157,.76),
               (.843,.76), (.878,1), (.92,1), (1,.78), (1,0)]
    for i,(d,h) in enumerate(profile[:-1]):
        q = np.stack((course(d,h),course(*profile[i+1])),1)
        k = band if i==4 else "plain"
        v = [row(k,.98),row(k,.02)]
        uv = np.stack(np.broadcast_arrays(u[:,None],np.array(v)[None]),-1)
        m.grid(TRIM,q,uv,(.56,1.12,1,.58,.85,1.04,.98,.76,.6)[i],False)


    if band=="web":
        # Two plaits laid across the carved web. Lift only the overpassing
        # strand at each crossing and seat the other in the ribbon.
        arc = u*2
        knots = round(arc[-1]/.43)
        s = np.linspace(0,arc[-1],knots*10+1)
        phase = math.tau*knots*s/arc[-1]
        for sign in (-1,1):
            d = .5+sign*.241*np.cos(phase)
            xy = np.array([np.interp(s,arc,p[:,i])+w*d*np.interp(s,arc,normal[:,i]) for i in range(2)])
            path = f.at(*xy,out*.73+.019*sign*np.sin(phase))
            sweep(m,TRIM,path,.037,.039,f.out,1.19,band="plain")


def fan(m, f, x, z, depth, size=.32, count=7, spread=1.18):
    """A spray of fluted stone leaves, emerging from one heel."""
    for i,t in enumerate(np.linspace(-spread,spread,count)):
        length = size*(1-.22*abs(t))
        p = np.array([0,.35,.72,.9,1.])
        X = x+np.sin(t)*length*(p+.08)
        Z = z+np.cos(t)*length*p
        path = f.at(X,Z,depth+size*np.array([-.14,-.06,-.035,-.05,-.12]))
        blade = sweep(m,TRIM,path,size*np.array([.036,.123,.202,.15,.025])*7/count,
                      size*np.array([.18,.23,.24,.15,.07]), f.out, 1.02+.09*(i%2), band="plain")
        mid = (blade[:,2]+blade[:,3])*.5
        ridge = mid+f.out*size*np.array([.002,.025,.029,.017,.002])[:,None]
        relief = np.stack([mid*.42+blade[:,2]*.58,ridge,mid*.42+blade[:,3]*.58],1)
        uv = np.stack(np.broadcast_arrays((p*length/2)[:,None],row("plain",np.array([.28,.49,.73]))[None]),-1)
        m.grid(TRIM,relief,uv,np.broadcast_to(np.array([1.24,.96,.65])[None,:,None],relief.shape),False)


def stirrups():
    """A matched pair of permanent tie rings for the archer's hanging gear."""
    m = Mesh()
    for x in (-.43,.43):
        craft.turned(m,(x,0,.125),(0,-1,0),[(0,.084),(.015,.085),(.028,.067),
                     (.047,.038),(.109,.038),(.119,.055),(.136,.045),
                     (.144,.042),(.146,.026),(.152,.024),(.158,.012)],BRZ,"plate",16)
        # Keep the bronze on one strip through the whole loop. The seam lies
        # beneath the peg and the wire has a shallow ridge at its outside edge.
        a,b = np.meshgrid(np.linspace(0,math.tau,49),np.linspace(0,math.tau,13))
        r = .022+.003*np.cos(3*b)
        d = .129+r*np.cos(b)
        p = np.stack((x+d*np.sin(a),-.081-.16*d*np.cos(a)+r*np.sin(b),d*np.cos(a)),2)
        uv = np.stack((a*.129/BRZ.metres,BRZ.v("plate",.5+.412*np.cos(b))),2)
        m.grid(METAL,p,uv,1.22,True)
        for t in (-.57,.57):
            c = (x+.129*np.sin(t),-.081-.021*np.cos(t),.129*np.cos(t))
            craft.turned(m,c,(np.cos(t),.16*np.sin(t),-np.sin(t)),
                        [(-.019,.024),(-.015,.031),(-.01,.029),(.01,.029),(.016,.031),(.021,.024)],BRZ,"strap",12)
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


    # Flared ends of the treads, the long lower moulding and its worn metal bead.
    r = rand("handrail")
    for i in range(n):
        t = h/n
        c = np.array([x+(i+.5)*run/n,y-.55,(i+1)*t-.114])
        craft.member(m,c-[run/n*.493,0,0],c+[run/n*.493,0,0],
                     r.uniform(.069,.089),r.uniform(.154,.203),STONE,"rib",arris=.018,seed=i)
    a = np.array([x,y-.55,0])
    d = np.array([run,0,h-.1])
    for i in range(0,n,3):
        p = a+d*(i+.012)/n
        q = a+d*(i+2.98)/n
        craft.hoop(m,p,d,.146,.16,.039,BRZ,"strap",up=rise,gauge=.006)
        for side in (-1,1):
            o = np.array([0,-.076,0])+side*rise*.055
            craft.member(m,p+o,q+o,.016,.024,BRZ,"bar",up=rise,arris=.005,col=r.uniform(.86,1.24))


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
    m.poly(TRIM,f.at(s[:,0],s[:,1],.048),np.stack((s[:,1]/2+seed*.13,row("plain",.06+.88*s[:,0]/w)),1),.75)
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
        sweep(m,TRIM,p,.32-.30*q*q,.18-.15*q*q,(0,-1,0),1.37)
        tube(m,METAL,p-np.array([0,1,0])*(.18-.15*q*q)[:,None],.029-.019*q,8,1.4)
        craft.member(m,(s*.96,-.05,-.45),(s*.96,-.29,.04),.17,.21,STONE,"a",arris=.026)
    return m


def chipped_pier(seed=0):
    """A spalling outer course that follows the taper of the vault rib beneath it."""
    m = Mesh()
    rng = np.random.default_rng(448+seed)
    x = np.linspace(-.195,.195,35)

    def surface(z, offset):
        # Existing rib depth relative to the placement, .17 from the wall.
        d = np.interp(z,[0.,1.2,2.4,3.05],[.34,.20,.17,.152])
        return np.stack((x,d+offset,z),1)

    for i in range(5):
        base = i*.61
        flute = .024*np.cos(6*math.pi*x/.39)
        high = np.full_like(x,base+.578)
        low = np.full_like(x,base+.002)
        core = rng.uniform(.004,.013,len(x))
        if i in (0,1,3):
            centre = rng.uniform(-.097,.097)
            radius = rng.uniform(.087,.174)
            loss = np.sqrt(np.maximum(0.,1-((x-centre)/radius)**2))
            rough = rng.uniform(.48,1.,len(x))*.36
        else:
            loss,rough = 0.,0.
        split = low+.037+loss*rough+rng.uniform(.0,.025,len(x))
        profile = [
            (low,-.10,.55),
            (low,core,.61),
            (split-.02,core,.73),
            (split-.014,core+rng.uniform(.012,.04,len(x)),.89),
            (split,.044+flute*.6,.57),
            (split+.014,.066+flute,1.04),
            (high,.066+flute,1.09),
            (high+.022,.04+flute*.78,1.16),
            (high+.024,-.1,.8)]
        rows = [surface(z,t) for z,t,c in profile]
        for j,(p,q) in enumerate(zip(rows,rows[1:])):
            # Run the stone along the exposed core and across the flute.
            g = np.stack((p,q))
            v = np.stack([row("plain",.05+np.arange(len(x))*.9/(len(x)-1))]*2)
            u = (g[:,:,2]+g[:,:,1]*.48)/1.25+seed*.43
            col = profile[j][2]*rng.uniform(.88,1.09,(2,len(x),1))*np.ones(3)
            m.grid(TRIM,g,np.stack((u,v),2),col,False,flip=True)
        for k,d in [(0,-1),(-1,1)]:
            p = np.array([r[k] for r in rows])[::d]
            m.poly(FLOOR,p,None,.81)
    return m


def cheek(run=4.15,h=4.,width=1.1):
    """Continuous carved cheek under the exposed tread ends, ascending towards +X."""
    m=Mesh()
    r=rand("flight scuffs")
    n=round(h/.225)
    v=unit([run,0.,h])
    normal=np.array([-v[2],0.,v[0]])
    a=np.array([0,-width/2-.041,-.132])
    for i in range(6):
        p=a+np.array([run,0,h])*i/6
        q=p+np.array([run,0,h])/6
        craft.member(m,p,q,.122,.245,STONE,"rib",up=normal,arris=.021,seed=89+i)
        for j in (-1,1):
            o=normal*.098*j-[0,.069,0]
            tube(m,METAL,[p+o,q+o],.013,7,1.29)
    for i in range(n):
        base=a+np.array([run*(i+.5)/n,-.073,h*(i+.5)/n])
        craft.turned(m,base,(0,-1,0),[(-.031,.046),(.011,.047),(.026,.035),
                    (.034,.022)],BRZ,"plate",9,col=r.uniform(1.04,1.4))
        for j in range(5):
            x=i*run/n-.059
            y=r.uniform(-.48,.48)
            z=h*(i+1)/n-.038
            d=r.uniform(.026,.074)
            tube(m,TRIM,[(x+.005,y,z),(x-.003,y+.34*d,z-.012),(x+.002,y+d,z+.009)],
                 [.001,.008,.002],5,r.uniform(.47,.79))
    return m
