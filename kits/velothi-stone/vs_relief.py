"""House carving and fittings for the drivers' towers. Distances in face metres."""
from vs_stock import (TRIM, FLOOR, METAL, LAMP, BRZ, CUT, WOOD, Face, Mesh, craft, math,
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


    if band=="rib" and not notch and math.isclose(f.L,2.9):
        # The driver's blind niches have two vine scrolls growing out of
        # the heel of each fan and following the curve of its moulding.
        arc = 2*u
        apex = np.argmax(p[:,1])
        for side in (-1,1):
            for top in (False,True):
                if not top and w<.17:
                    continue
                origin = arc[apex] if top else arc[1]*.5
                length = min(.92,arc[1]*.48) if not top else 1.49
                def scroll(t,shift):
                    at = origin+t*length*side
                    c = .51+.112*np.sin(t*12)*side+shift
                    return np.stack([np.interp(at,arc,p[:,j])+w*c*np.interp(at,arc,normal[:,j]) for j in range(2)],1)
                t = np.linspace(0,1,31)
                stem = scroll(t,0)
                sweep(m,TRIM,f.at(*stem.T,out*.69),.023-.014*t,.028-.013*t,
                      f.out,1.19,band="plain")
                for i in range(7 if top else 4):
                    t = np.linspace(.023+i*.128,.167+i*.128,5)
                    phase = np.linspace(0.,math.pi*.87,5)
                    tip = scroll(t,(-1)**i*.24*np.sin(phase))
                    sweep(m,TRIM,f.at(*tip.T,out*.73),[.007,.02,.033,.021,.004],
                          [.016,.021,.027,.02,.009],f.out,1.13,band="plain")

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
    # A flared stone ferrule bridges the heel and the raised strands below.
    h=np.array([-.16,-.08,-.057,.019,.058,.09])
    axis=f.at(x+0*h,z+size*h,depth+size*(.023+.08*h))
    sweep(m,TRIM,axis,size*np.array([.18,.26,.31,.34,.43,.41]),
          size*np.array([.14,.21,.245,.23,.275,.246]),f.out,1.12,band="plain")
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
    compact = math.isclose(run,4.15)
    for i,(a,b) in enumerate(zip(posts,posts[1:])):
        if compact:
            length = np.linalg.norm(b-a)
            craft.turned(m,a+.068*rise,along,
                         [(0,.057),(.047,.057),(.078,.054),(.24*length,.052),
                          (.63*length,.05),(length-.058,.054),(length,.057)],
                         WOOD,f"beam{i%2}",16,1.23)
        else:
            craft.member(m,a+.067*rise,b+.067*rise,.106,.068,WOOD,f"beam{i%2}",arris=.015,seed=i+12)
    for a in posts:
        if compact:
            craft.turned(m,a+.068*rise,along,[(-.041,.054),(-.036,.065),(-.026,.066),
                         (-.021,.061),(.021,.061),(.026,.066),(.036,.065),(.041,.054)],
                         BRZ,"strap",16,1.33)
            craft.turned(m,a,[0,0,-1],[(.112,.047),(.172,.046),(.189,.053),
                         (.202,.053),(.222,.041),(.697,.039),(.742,.055),(.78,.05)],BRZ,"bar",12)
        else:
            craft.hoop(m,a+.031*rise,along,.124,.159,.055,BRZ,"strap",up=rise,gauge=.012)
        craft.turned(m,a,[0,0,-1],[(.06,.045),(.095,.061),(.124,.041),(.18,.035)],BRZ,"plate",8)


    # Flared ends of the treads, the long lower moulding and its worn metal bead.
    r = rand("handrail")
    for i in range(n):
        t = h/n
        c = np.array([x+(i+.5)*run/n,y-.55,(i+1)*t-.114])
        if compact:
            # Stepped stone return behind the rounded nose. The top
            # radius wears away towards the exposed end of the tread.
            end = c-[run/n*.5+.025,0,-.069]
            craft.turned(m,end,(0,-1,0),[(-.31,.045),(-.12,.044),(.02,.043),
                         (.043,.042),(.054,.036),(.061,.026),(.063,.017)],STONE,"a",12,
                         col=r.uniform(.97,1.17))
            craft.turned(m,end,(0,-1,0),[(.059,.022),(.066,.021),(.07,.016),(.072,.006)],
                         BRZ,"plate",10,1.21)
            craft.member(m,c-[run/n*.52,0,0],c+[run/n*.5,0,0],.096,.218,
                         STONE,"a",arris=.037,seed=i)
        else:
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


    if compact:
        # The cut ends of four floor beams rest in iron shoes on the
        # stair header. Turn the straps under each joist and pin them.
        for u in np.linspace(x-.15,x+run+.3,6)[1:-1]:
            p = np.array([u,y-.955,h-.24])
            craft.hoop(m,p,(0,1,0),.22,.30,.092,BRZ,"strap",gauge=.009)
            craft.member(m,p+[0,-.10,-.164],p+[0,.319,-.164],.079,.021,BRZ,"strap",arris=.004)
            for v in (-.063,.26):
                craft.pin(m,p+[0,v,0],p+[0,v,-.174],.015,BRZ,"plate",heads=(False,True),sides=9)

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
    # Paired shoots fork off the stalk behind each spray. The last one
    # stops short of the pointed arch, with a bud in place of the shoots.
    for i in range(3):
        z=h*(.13+.208*i)
        fan(m,f,w/2,z,.074,min(w*.37,h*.23),5,1.04)
        if i==2:
            continue
        for side in (-1,1):
            xp=w*(.5+side*np.array([.0,.118,.218,.243,.205,.174]))
            zp=z+h*np.array([.012,.078,.104,.148,.164,.141])
            branch=f.at(xp,zp,.063)
            sweep(m,TRIM,branch,[.038,.034,.028,.024,.028,.012],.031,f.out,1.21,band="plain")
            tip=branch[2:4].copy()
            tip[1]+=np.array([.038*side,0.,.045])
            tip=np.vstack((tip[0],tip.mean(0),tip[1]))
            sweep(m,TRIM,tip,[.015,.052,.006],.043,f.out,1.21,band="plain")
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
        sweep(m,TRIM,p,.41-.38*q*q,.18-.15*q*q,(0,-1,0),1.85)
        # The broad chased bronze inset follows the full arc to either
        # point, picked out against the white stone with a line of bosses.
        face=p-np.array([0,1,0])*(.18-.15*q*q)[:,None]
        craft.bent(m,face,.174,.087,BRZ,"plate",up=(0,-1,0),taper=.12,
                   arris=.017,col=2.06,edge=1.26)
        # A run of red glass is held in the bronze channel. Its four
        # interruptions are the heads of the pins holding the band down.
        channel=face-np.outer(.042*(1-.82*q*q),[0.,1.,0.])
        for a,b in ((0,4),(4,7),(7,10),(10,13),(13,len(p)-1)):
            line=channel[a:b+1].copy()
            line[0]+=.086*(line[1]-line[0])
            line[-1]+=.086*(line[-2]-line[-1])
            tube(m,LAMP,line,.031*(1-.83*q[a:b+1]**2),7,(.76,.31,.14),cap=True)
        for j in (4,7,10,13):
            r=.055-.034*q[j]**2
            seat=face[j]-[0,.036-.035*q[j],0]
            craft.turned(m,seat,(0,-1,0),[(0,r),(.014,r),(.031,r*.57),(.038,r*.15)],
                         BRZ,"plate",10,1.82)
        craft.member(m,(s*.96,-.05,-.45),(s*.96,-.29,.04),.17,.21,STONE,"a",arris=.026)
    craft.turned(m,(0,-.535,.63),(0,-1,0),[(0,.153),(.072,.156),(.091,.144),
                 (.093,.108),(.119,.096),(.15,.048),(.158,.014)],BRZ,"plate",16,1.8)
    return m


def chipped_pier(seed=0):
    """Five fluted stones returning over both shoulders of the 7.4 m vault."""
    from vs_stock import Z
    m = Mesh()
    rng = np.random.default_rng(448+seed)
    # Match the actual three spring sections of vs_hall.rib. The wall
    # is .17 behind this origin. Roll out over the chamfer and bury the
    # last row in the wall, preserving the taper and the clear aisle.
    shoulder = np.array([.335,.389,.435,.474,.498,.514,.521,.525,.522,.516])
    sink = np.array([.003,.021,.055,.106,.168,.238,.317,.432,.687,1.11])
    section = np.r_[-shoulder[::-1],np.linspace(-.282,.282,23),shoulder]
    depth = 1.-np.r_[sink[::-1],np.zeros(23),sink]
    g = np.arange(len(section))-len(section)//2
    bevel = np.clip((abs(g)-11)/6,0,1)
    # A worn cove on each return catches grazing light. The three
    # channels on the front die into the pecked bed at the loss.
    flute = np.minimum(1.,np.maximum(0.,12-abs(g)))*(.5+.5*np.cos(g*math.pi/3.6))**2
    cove = .005*np.exp(-((abs(g)-18.)/1.05)**2)
    for i in range(5):
        low = .61*i
        # Follow a meandering shallow fracture from the raised rib to
        # the broad edge and over the shoulder. Short hairline forks run
        # back into the flutes above the lip.
        a = rng.choice([-1,1])*rng.uniform(9,15)
        rise = rng.uniform(.102,.26)
        rough = rng.normal(0,.007,len(g))
        crest = .141+.067*np.sin(.19*g+i+seed)+rough
        crest += rise*np.exp(-((g-a)/6.3)**2)
        crest = np.clip(crest,.081,.421)
        z = low+np.stack([0*g,.012+0*g,.40*crest,crest-.034,crest-.012,
                         crest,crest+.015,crest+.047,(crest+.587)*.5,
                         .593+0*g,.608+0*g])
        width = np.interp(z,[0,1.2,3.4],[.575,.45015,.41917])
        reach = np.interp(z,[0,1.2,3.3744],[.51,.37221,.30721])
        # The rolled arris is lower than the face. Never let a nick
        # break through to the smooth inner rib.
        damage = np.exp(-((g-a)/7.4)**2)
        lost = np.array([.25,.32,.78,.95,1.,.42,.11,.08,.04,.01,0.])[:,None]*damage
        nick = np.array([.006,.001,0.,.001,.002,-.001,0.,0.,0.,.001,.006])[:,None]
        cut = .030-.016*flute-.010*lost-nick
        cut += rng.uniform(-.0014,.0014,z.shape)
        y = depth*reach-.17+cut*(1-bevel)
        x = section*width+np.sign(g)*bevel*(.011-.008*lost-nick-cove)
        p = np.stack([x,y,z],2)
        lengths = np.linalg.norm(np.diff(p[7,:,:2],axis=0),axis=1)
        # One quarried stone per bed. Keep the UVs between the two
        # hairline seams of the blank field on the carved sheet. The
        # paving map would add false courses across the flutes.
        u = np.r_[0,np.cumsum(lengths)]
        u = .27+.44*u/u[-1]
        if i%2:
            u = u[::-1]
        uv = np.stack([np.broadcast_to(u,z.shape),row("plain",.94-1.43*(z-low))],2)
        # Darken the broken bed and lighten its narrow projecting lip.
        edge = np.array([.54,.88,.99,.94,.54,1.17,1.04,1.,.97,.88,.51])
        tone = (.68+.41*bevel-.22*flute)*edge[:,None]*(1-.18*lost)
        tone *= rng.uniform(.934,1.07,z.shape)
        # Dust catches in the granular core just under the broken skin.
        tone[2:5] *= 1.+.38*damage
        m.grid(TRIM,p,uv,tone,True,back=True)
        # Key the entire top and bottom into the solid core, including
        # both returns, with a narrow annular bed.
        for j in (0,-1):
            back = p[j].copy()
            back[:,:2] *= .674
            back[:,1] -= .17*(1-.674)
            cap = np.stack([p[j],back])
            m.grid(TRIM,cap,np.stack([.51+cap[...,0]*.37,row("plain",.55-cap[...,1])],2),.53,False,back=j<0)

        for sign in (1,-1):
            # Leave two scales of surface stone on the underside of
            # the larger spall. Each starts on the actual rolled lip.
            j = len(g)//2+sign*(12+(seed+i)%4)
            for c in (j,j+3*sign):
                line = p[5,[c-sign,c,c+sign]]
                n = unit(np.cross(Z,line[2]-line[0]))*sign
                scale = np.stack([line+.001*n,
                                  line+.009*n-np.outer([.003,.021,.009],Z),
                                  line+.004*n-np.outer([.007,.027,.011],Z)])
                tex = np.broadcast_to(uv[5,[c-sign,c,c+sign]],scale.shape[:2]+(2,)).copy()
                tex[...,1] -= np.array([0,.004,.006])[:,None]
                m.grid(TRIM,scale,tex,np.broadcast_to(np.array([1.06,1.46,.5])[:,None],scale.shape[:2]),
                       False,back=sign<0)
            # Run the torn lip along actual masonry vertices. Taper to
            # nothing at both ends, in contrast to a straight bed joint.
            cols = len(g)//2+sign*np.arange(3,20)
            t = np.linspace(0,1,len(cols))
            ridge = p[5,cols]
            n = unit(np.cross(Z,np.gradient(ridge,axis=0)))*sign
            n[:,2] = 0.
            width = (.00037+.0074*np.sin(math.pi*t)**2)*rng.uniform(.66,1.26,len(cols))
            foot = ridge+.0005*n
            lip = np.stack([foot-.89*width[:,None]*Z,
                            foot+width[:,None]*n,
                            foot+width[:,None]*Z])
            tex = np.broadcast_to(uv[5,cols],lip.shape[:2]+(2,)).copy()
            tex[:,:,1] += np.array([-.002,0,.002])[:,None]
            m.grid(TRIM,lip,tex,np.broadcast_to(np.array([.37,1.15,.77])[:,None],
                                                lip.shape[:2]),False,back=sign>0)
            # A fork climbs the grain on the face. Its root meets the
            # fracture exactly, then the split narrows as it climbs.
            k = len(g)//2+sign*rng.integers(6,10)
            line = p[5:10,k]
            width = np.array([.003,.003,.0025,.0014,.0003])[:,None]
            cut = line[:,None,:]+width[...,None]*np.array([[-1.,.1,0.],[0.,.45,0.],[1.,.1,0.]])
            tex = np.broadcast_to(uv[5:10,k,None],cut.shape[:2]+(2,)).copy()
            tex[:,:,0] += width*[-.47,0,.47]
            m.grid(TRIM,cut,tex,np.broadcast_to([1.,.29,.66],cut.shape[:2]),False,back=True)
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
            length = np.linalg.norm(q-p)
            craft.turned(m,p+o,v,[(0,.021),(.011,.023),(.02,.019),
                         (length-.02,.019),(length-.011,.023),(length,.021)],
                         BRZ,"bar",12,1.32)
        # A weathered half-round bead down the centre of each length,
        # closed behind the studs and rebated to leave a dark quirk.
        o=np.array([0,-.058,0])
        craft.turned(m,p+o,v,[(0,.048),(.009,.051),(.024,.046),
                     (length-.024,.046),(length-.009,.051),(length,.048)],STONE,"a",14,1.08)
    for i in range(n):
        base=a+np.array([run*(i+.5)/n,-.099,h*(i+.5)/n])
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


def driver_lamp():
    """Ruby glass for the driver's table. Each pane shades from a dark leaded edge to a honey-coloured streak."""
    from vs_made import lamp
    from vs_stock import LAMP, Z
    drop = 1.5
    m = lamp("cage",drop)
    c = np.array([0,0,-drop-.02])
    m.parts[LAMP] = []
    levels = [(.062,.008),(.164,.168),(.147,.288),(.071,.378)]
    rng = np.random.default_rng(74)
    u,v = np.meshgrid(np.linspace(0,1,8),np.linspace(0,1,6))
    for i in range(6):
        a = np.arange(i,i+2)*math.pi/3
        edge = np.stack([np.cos(a),np.sin(a),a*0],1)
        ray = edge[0]+u[...,None]*(edge[1]-edge[0])
        phase = rng.uniform(0,math.tau)
        for j,((r,z),(r1,z1)) in enumerate(zip(levels,levels[1:])):
            p = c+ray*(r+(r1-r)*v[...,None])+Z*(z+(z1-z)*v[...,None])
            wave = np.exp(-((u-.44-.212*np.sin(phase+v*.92+j*.92))/.158)**2)
            shoulder = .32+.68*np.sin(v*math.pi)*np.sin(u*math.pi)
            mottled = shoulder*(.84+rng.uniform(-.23,.17,u.shape))
            col = mottled[...,None]*([.51,.058,.067]+wave[...,None]*[.37,.14,.068])
            uv = np.stack((.17*i+.126*u+.015*np.sin(5*v+phase),.25*j+.25*v),2)
            m.grid(LAMP,p,uv,col,True)
        # Six hammered bronze eyes, bowed across the widest belt.
        # Lay them proud of the diagonals and seat each end in a stile.
        t=np.linspace(0.,1.,13)
        for side in (-1,1):
            z=.22+side*.041*np.sin(math.pi*t)
            width=.17-(z-.168)*(.017/.12)
            line=c+(edge[0]+t[:,None]*(edge[1]-edge[0]))*(width+.011)[:,None]+z[:,None]*Z
            tube(m,METAL,line,.0056,5,1.42)
        normal=unit(edge.sum(axis=0))
        craft.turned(m,c+Z*.22+.139*normal,normal,
                     [(0,.022),(.015,.023),(.019,.014),(.025,.005)],BRZ,"plate",10,1.34)
    # Opaque return lips behind both ends of the cut glass.
    for z,r in ((.006,.073),(.379,.089)):
        craft.turned(m,c+Z*z,Z,[(-.01,.005),(-.008,r),(.004,r),(.007,.005)],BRZ,"plate",12)
    # Turned lip, pierced points of the cap and three rings at the last link.
    craft.turned(m,c,Z,[(.404,.113),(.408,.131),(.414,.131),(.421,.11),
                        (.428,.104),(.431,.115),(.437,.114),(.446,.09)],BRZ,"strap",18,1.46)
    for i in range(12):
        a = i*math.pi/6
        d = np.array([math.cos(a),math.sin(a),0])
        craft.pin(m,c+Z*.411,c+Z*.411+d*.131,.006,BRZ,"plate",heads=(False,True),sides=8,col=1.41)
    craft.turned(m,c,Z,[(.49,.062),(.503,.053),(.51,.056),(.519,.056),(.53,.037),
                        (.541,.046),(.549,.046),(.556,.031)],BRZ,"plate",14,1.29)
    craft.turned(m,(0,0,0),-Z,[(0,.112),(.025,.103),(.046,.058),(.066,.039)],BRZ,"plate",14)
    return m
