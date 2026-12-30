"""Salt graves. The big bronze lidded shrines are riveted into the shelves.
The small family ash urns and tribute beneath them are held things.
"""
import math
import numpy as np
import vs_hall as H
import vs_made as M
import vs_green as G
from vs_stock import (Mesh, Face, WALL, FLOOR, TRIM, METAL, ASH, LAMP, Z,
                      FE, BRZ, craft, rand, tube, egg, parts, row, faced, sweep, unit)


def crust(m, line, out, R, reach=.14, hanging=False):
    """Lime teeth, grown on projecting edges. A damp green bed behind them."""
    n = len(line)
    u = np.linspace(0,1,n)[:,None]
    bed = .5+.5*np.sin(14*u+R.random()*6)*np.cos(7*u+R.random()*4)
    q = (.12+bed**2)*np.array([R.uniform(.57,1.28) for _ in line])[:,None]
    s = -1 if hanging else 1
    D = np.broadcast_to(out, line.shape)
    root = line-D*.02
    ridge = line+D*(.003+q*.028)
    tip = root+s*Z*q*reach
    u = np.r_[0, np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))]
    p = np.stack([root-s*Z*(.024+q*.027), ridge, tip],1)
    uv = np.stack(np.broadcast_arrays(u[:,None], [0,.065,reach+.065]),2)/2.5
    c = np.array([[.24,.41,.29],[.61,.66,.54],[.26,.34,.25]])*(.67+.38*q[:,None])
    turn = np.dot(np.cross(p[0,1]-p[0,0],p[1,0]-p[0,0]),D[0]) < 0
    m.grid(ASH,p,uv,c,back=turn)


def bloom(m, paths, out, seed, depth=.048):
    """Irregular salt crust with secondary beads around the older colonies."""
    rng=np.random.default_rng(seed)
    D=np.broadcast_to(out,paths.shape)
    for j,(base,n) in enumerate(zip(paths,D)):
        if rng.random()<.29:
            continue
        tangent=np.cross(Z,n)
        age=rng.uniform(.16,1.24)
        for k in range(3):
            r=depth*age*(1.-.31*k)
            c=base+tangent*rng.uniform(-depth,depth)+Z*rng.uniform(-depth,depth)
            a=np.arange(7)*math.tau/7+rng.random()
            lip=r*rng.uniform(.69,1.19,(7,1))
            edge=c+lip*(np.cos(a)[:,None]*tangent+np.sin(a)[:,None]*Z)-n*.016
            rim=c+.63*(edge-c)+n*(.012+r*.25)
            centre=c+r*n*.52
            q=np.array([[edge[i-1],edge[i],rim[i],rim[i-1]] for i in range(7)])
            p=np.concatenate([q[:,[0,1,2]],q[:,[0,2,3]],np.array([[rim[i-1],rim[i],centre] for i in range(7)])])
            colour=rng.uniform(.72,1.32)*np.array([.96,1.09,.82])
            m.tris(ASH,p,np.stack([p@tangent,p[...,2]],2)*.84,colour)


def coping(m, mid, r, lip, R, count=24):
    """Two projecting ledges behind worn fan stones. The entry side has settled."""
    a = np.linspace(0,math.tau,count*3+1)
    D = np.c_[np.cos(a),np.sin(a),np.zeros(len(a))]
    # Run from the shaft out across the tread, then down to the paving.
    for dz, inner, outer in ((.546,-.082,.21),(.673,-.127,.228)):
        z = lip*dz
        section = [(inner+.025,z-.19),(inner,z-.15),(inner,z),
                   (inner+.026,z+.024),(outer,z+.024),(outer,z-.19)]
        A = np.stack([mid+D*(r+x)+Z*y for x,y in section],1)
        uv = np.stack(np.broadcast_arrays((a/math.pi)[:,None],np.arange(len(section))*.036),2)
        m.grid(WALL,A,uv,.49 if dz<.4 else .68,smooth=False)
    # An irregular salt rim along the sheltered return, below the overflow.
    rim=mid+D*(r-.128)+Z*(lip*.673+.019)
    crust(m,rim,-D,R,.064)
    bloom(m,rim[::2],-D[::2],419,.036)
    # The inner face steps in twice above the water-dark shaft.
    for i in range(count):
        angles = (i+np.linspace(.0004,.9996,11))*math.tau/count
        d = np.c_[np.cos(angles),np.sin(angles),np.zeros(len(angles))]
        slump = np.clip(.54+.65*d[:,1],0,1)
        peak = (.842+.154*slump+R.uniform(-.025,.015))*lip
        top = peak-np.abs(np.linspace(-1,1,11))**2.23*(.034+.039*slump)
        dr = R.uniform(-.003,.004)
        section = [(-.012,top*0-.04),(-.012,top-.067),(.008,top-.024),
                   (.046,top),(.205,top-.008),(.225,top-.031),(.251,top-.067),(.269,top*0+.48),(.27,top*0-.04)]
        P = np.stack([mid+d*(r+x+dr)+Z*y[:,None] for x,y in section],1)
        for k in (1,2,3,4,5,6,7):
            for l in range(1,len(P)-1):
                chip = R.uniform(.002,.009) if R.random()>.083 else R.uniform(.012,.029)
                P[l,k] += chip*(d[l]*(3-k)*.27-Z*.69)
        u = angles*r/2
        v = np.cumsum(np.linalg.norm(np.diff(P[5],axis=0),axis=1))/2
        uv = np.stack(np.broadcast_arrays(u[:,None],np.r_[0,v]+R.random()),2)
        tone = np.array([.54,.91,1.07,1.22,1.18,1.12,.99,.85,.37])[None,:,None]*np.ones((11,1,3))
        tone *= R.uniform(.78,1.08)
        uv[...,1] = np.cumsum(np.linalg.norm(np.diff(P,axis=1,prepend=P[:,:1]),axis=2),axis=1)*.72+R.random()
        m.grid(FLOOR,P,uv,tone*1.43,smooth=False)
        # At zero azimuth the starting end faces -y.
        m.poly(WALL,P[0,::-1],None,.57)
        m.poly(WALL,P[-1],None,.57)
        m.hull(np.vstack([P[0],P[5],P[-1]]))
        # Salt follows the joints. Its upper edge feathers into hairline
        # streaks up the face, with the thickest accretion just above water.
        top=P[:,6]
        wet=P[:,7]+(R.uniform(-.022,.011)+.009*np.sin(angles*33))[:,None]*Z
        foot=wet-.052*Z
        wt=np.array([R.uniform(.13,.84) for _ in angles])[:,None]
        wt[0]=wt[-1]=1.
        edge=wet+(top-wet)*wt
        q=np.stack([edge,wet,foot],1)+d[:,None]*.009
        uv=np.stack(np.broadcast_arrays(u[:,None]*2,q[:,:,2]),2)
        m.grid(ASH,q,uv,np.stack([np.broadcast_to([.44,.52,.45],wet.shape),
               wt*[.85,.82,.73]+.74,np.broadcast_to([.5,.53,.38],wet.shape)],1))
        bloom(m,wet[::2],d[::2],111+i,.052)
        if R.random()>.46:
            bloom(m,edge[::4],d[::4],381+i,.028)


def _shrine(m, base, r, height, seed):
    # A cast lid, bronze ribs, beaten leafwork, foot let into the sill.
    profile = [(0,.66),(.05,.71),(.08,.56),(.12,.53),(.25,.72),(.55,1),
               (.64,.99),(.69,.89),(.72,.77),(.75,.81),(.78,.68),
               (.81,.83),(.85,.74),(.90,.33),(.91,.11),(.95,.22),(.99,.1)]
    p = [(h*height,w*r) for h,w in profile]
    start=len(m.parts.get(METAL,[]))
    craft.turned(m,base,Z,p,BRZ,"plate",28,col=(.52,.84,.72))
    # Verdigris follows the underside of the lip and the base of the vessel.
    for k,(p0,uv,colour,norm) in enumerate(m.parts[METAL][start:],start):
        d=p0-base
        z=d[...,2]/height
        a=np.arctan2(d[...,1],d[...,0])
        tide=np.sin(a*12+z*32)+.7*np.cos(a*9-z*21)
        green=np.clip(.37+.24*tide+.6*np.cos(z*math.tau*5),0,1)
        tint=1-green[...,None]*[.81,.15,.08]
        m.parts[METAL][k]=(p0,uv,colour*tint,norm)
    def radius(z):
        return r*np.interp(z,*np.array(profile).T)
    for z in (.054,.694,.765,.81):
        h = height*z
        craft.turned(m,base+h*Z,Z,[(-.023,radius(z)),(0,radius(z)+.028),
                                  (.023,radius(z+.01))],BRZ,"bar",16,col=1.38,cap=False)
    for i in range(8):
        a = i*math.tau/8+seed*.47
        def point(z, da):
            return base+np.array([math.cos(a+da),math.sin(a+da),0])*(radius(z)+.014)+Z*(z*height)
        stem = [point(z,t) for z,t in [(.12,0),(.25,-.14),(.41,.06),(.55,.11),(.67,0)]]
        from vs_stock import curve
        tube(m,METAL,curve(stem,3),.017,6,col=(1.61,1.34,.71))
        # Engraved spiral at the fork. These faces are beaten thinner
        # towards the curled end than at the root of the stem.
        phi=np.linspace(0,math.pi*1.74,13)
        spiral=[point(.608+.059*d*math.cos(t),.12+.165*d*math.sin(t))
                for t,d in zip(phi,np.linspace(1,.19,len(phi)))]
        tube(m,METAL,spiral,np.linspace(.013,.005,len(phi)),5,(1.36,1.47,.99))
        for sign in (-1,1):
            for j in range(3):
                z=.22+j*.105
                branch=[point(z+.1*t,sign*(.018+.26*t)) for t in (0,.3,.61,1.)]
                tube(m,METAL,branch,[.015,.016,.012,.008],5,(.87,1.37,1.02))
            leaf = [point(z,sign*t) for z,t in [(.33,0),(.49,.21),(.62,.27),(.51,.09)]]
            c = point(.50,sign*.16)
            c += unit(c-base-Z*(height*.50))*.049
            for j in range(4):
                tri = [leaf[j-1],leaf[j],c]
                if sign<0:
                    tri.reverse()
                m.tris(METAL,tri,[(.12,.12),(.2,.15),(.17,.13)],(1.48,1.24,.83))


def _side(m,w,side,seed,split):
    R = rand(("tide",seed,side))
    x = side*w/2
    a,b = (0,3) if side<0 else (3,0)
    f = Face((x,a,0),(x,b,0),(x,a,H.SPRING),(x,b,H.SPRING))
    o = egg(1.5,.08,2.41,3.06,foot=.93,n=6)
    holes = [o]
    if split:
        # The spring has split away along the north edge of this opening.
        z = np.linspace(.22,3.375,19)
        y = np.array([R.uniform(.076,.158) for v in z])
        q = np.vstack([np.c_[y,z][::-1],np.c_[y+R.uniform(.092,.13),z]])
        holes.append(q)
        parts.opening(m,f,q,.64,WALL,backmat=LAMP,inner=.73)
    faced(m,f,WALL,holes=holes,cuts=(.45,1.28,2.74),tint=H.low)
    parts.opening(m,f,o,1.18,WALL,back=False,col=.79,inner=.36)
    m.poly(WALL,f.at(*o.T,-1.18),None,.37)
    H.T.surround(m,f,o,.109,.05,"rib",notch=False)
    # Worn outer voussoirs seated around the opening.
    for j in range(1,len(o)):
        v = o[[j,(j+1)%len(o)]]
        centre = v.mean(0)
        A,B = centre+(v-centre)*.978
        dx,dz = unit(B-A)
        d = np.array([dz,-dx])
        depth = R.uniform(.071,.133)
        craft.member(m,f.at(*(A+d*.066),depth*.49),f.at(*(B+d*.066),depth*.49),
                     .148,depth,M.STONE,"a",up=f.out,arris=R.uniform(.012,.029),col=R.uniform(.69,1.04))
    for u in (.14,2.86):
        m.solid(f.at(u,1.7,-.4),(.28,.8,3.4),f.yaw())
    m.solid(f.at(1.5,1.7,-1.31),(2.46,.26,3.4),f.yaw())
    m.solid(f.at(1.5,.01,-.59),(2.24,1.18,.14),f.yaw())
    c = f.at(1.5,1.34,-.28)
    m.box(WALL,c-.12*Z,(2.35,1.76,.24),f.yaw())
    m.solid(c,(2.35,1.76,.24),f.yaw())
    def beam(z,depth,w,h,band):
        craft.member(m,f.at(.30,z,depth),f.at(2.7,z,depth),w,h,M.STONE,band,arris=.022)
    beam(1.33,.603,.121,.22,"names")
    beam(.416,.036,.146,.21,"rib")
    for u in (.53,2.47):
        for i in range(3):
            craft.member(m,f.at(u,1.12-i*.195,-.11),f.at(u,1.12-i*.195,.54-.161*i),
                         .298-.06*i,.214,M.STONE,"rib" if i==0 else "a",arris=.031)
    for d,h,drip in ((.663,1.36,True),(.105,.45,False)):
        crust(m,f.at(np.linspace(.31,2.69,50),h,d),f.out,R,.127 if drip else .093,drip)
    bloom(m,f.at(np.linspace(.31,2.69,22),1.275,.66),f.out,seed+side,.045)
    if (seed+side)%3:
        m.add(G.fringe(.39,.54,seed+side+3),f.at(R.choice([.59,2.34]),1.388,.63),f.yaw())
    base = np.array([side*(w/2-.061),1.26,1.46])
    _shrine(m,base,.457,1.35+R.uniform(-.085,.047),seed)
    m.solid(base+.58*Z,(.72,.68,1.16))
    # Fixed footed libation table. All the fruit, coins and flowers are goods.
    seat = np.array([side*(w/2-.234),2.105,1.46])
    craft.turned(m,seat,Z,[(0,.22),(.045,.237),(.09,.131),(.169,.11),
                         (.192,.226),(.284,.336),(.312,.346)],BRZ,"plate",14,col=1.16)
    for k in range(16):
        a=k*math.pi/8
        outward=np.array([math.cos(a),math.sin(a),0.])
        craft.turned(m,seat+.329*outward+Z*.286,outward,
                     [(-.017,.014),(.012,.016),(.026,.008)],BRZ,"plate",6,col=1.29)
    m.solid(seat+.156*Z,(.41,.41,.312))


def bay(w=7.4,seed=1,floor=True,split=False):
    """A matched pair of lord's vaults. Break the east spring on the sea side."""
    m = Mesh()
    for side in (-1,1):
        _side(m,w,side,seed,split and side>0)
    h = H.SECTION[w]
    p = H.profile(w,h)
    # Keep the masonry strip at the crown. Short cold shafts on the east
    # have real returns to a deeper light face, cut between the ribs.
    for i,(a,b) in enumerate(zip(p,p[1:])):
        A,B = [np.array([x,0,z]) for x,z in (a,b)]
        Y = np.array([0.,1.,0.])
        hole = i in (len(p)-4,len(p)-5) and split
        for lo,hi in ([(0,1.84),(2.46,3.)] if hole else [(0,3.)]):
            m.quad(WALL,A+lo*Y,A+hi*Y,B+hi*Y,B+lo*Y,col=.78)
        if hole:
            edge = [A+1.84*Y,A+2.46*Y,B+2.46*Y,B+1.84*Y]
            back = edge+np.array([.51,0,.4])
            for j in range(4):
                if (j==0 and i==len(p)-5) or (j==2 and i==len(p)-4):
                    continue
                m.quad(WALL,edge[j-1],edge[j],back[j],back[j-1])
            m.quad(LAMP,*back,col=(.41,.81,1.))
    for y in (0.,1.5):
        # Follow the smooth intrados across the central channel.
        t = np.linspace(0,math.pi,21)
        q = np.c_[-w*.5*np.cos(t),0*t+y,H.SPRING+(h-H.SPRING)*np.sin(t)]
        vectors = np.c_[np.cos(t),0*t,-np.sin(t)]
        for dy,wide,d,band in ((0,.23,.192,"scallop"),(-.137,.085,.119,"rib"),(.137,.085,.119,"rib")):
            sweep(m,TRIM,q+[0,dy,0]-vectors*.075,wide,d+.075,vectors,band=band)
        if not y:
            for side in (-1,1):
                x = side*(w/2-.065)
                craft.member(m,(x,y,0),(x,y,H.SPRING+.04),.22,.206,M.STONE,"rib",up=(side,0,0))
                m.solid((x,y,1.7),(.21,.22,3.4))
                for z in (.37,3.255):
                    m.box(WALL,(x,y,z-.14),(.31,.41,.29))
                crust(m,np.c_[x-side*.152+np.zeros(12),np.linspace(-.19,.19,12),.46+np.zeros(12)],
                      np.array([-side,0,0]),rand((seed,side)))
                # The white-green line climbs the foot of the pier unevenly.
                for j in range(5):
                    R=rand((seed,side,j))
                    a=np.linspace(0,1,8)
                    z=.435+a*R.uniform(.24,.86)
                    q=np.c_[x-.108*side+.002*np.sin(a*6), (j-2)*.029+.014*np.sin(a*14+j),z]
                    tube(m,ASH,q,.018*(1-.92*a),5,(.26,.41,.32))
    if floor:
        m.box(FLOOR,(0,1.5,-.35),(w,3,.35))
        m.solid((0,1.5,-.175),(w,3,.35))
    m.solid((0,1.5,h+.8),(w,3,.3))
    return m


def grate(w=7.4):
    """Bronze frame dowelled into stone across the whole nave, small wicket."""
    m = Mesh()
    profile = H.profile(w,H.SECTION[w])
    def bar(a,b,t,h,metal=BRZ):
        craft.member(m,a,b,t,h,metal,"bar",up=(0,-1,0),arris=.006)
    def stud(x,z):
        craft.turned(m,(x,-.129,z),(0,-1,0),[(0,.056),(.055,.048),(.072,.023)],
                     BRZ,"plate",6,col=1.4)
    for x in np.linspace(-w/2+.1,w/2-.1,21):
        top = np.interp(x,*profile.T)+.048
        lo = 2.53 if abs(x)<.64 else -.04
        bar((x,0,lo),(x,0,top),.085,.106,FE)
        for z in (.59,3.34,4.17):
            if z>lo and z<top:
                stud(x,z)
    for z,span in ((3.34,w/2),(4.17,w/2-.217)):
        bar((-span,-.083,z),(span,-.083,z),.157,.116)
    for side in (-1,1):
        bar((side*.62,-.083,.59),(side*w*.5,-.083,.59),.157,.116)
        bar((side*.685,-.076,0),(side*.685,-.076,2.65),.16,.176)
        for z in (.59,1.86,2.55):
            stud(side*.685,z)
    bar((-.775,-.076,2.55),(.775,-.076,2.55),.21,.18)
    for x in np.linspace(-.5,.5,6):
        bar((x,0,0),(x,0,2.57),.059,.081,FE)
    for z in (.55,1.52,2.29):
        bar((-.63,-.07,z),(.63,-.07,z),.095,.095)
    m.solid((0,0,1.83),(w,.25,3.66))
    return m


def pendant(drop=2.,r=.24):
    """Ruby lobes held between two turned bronze crowns on alternating links."""
    m = Mesh()
    craft.chain(m,[(0,0,.032),(0,0,-drop+r*1.48)],BRZ,"bar",link=.153,bar=.016)
    c = -drop*Z
    a = np.linspace(0,math.tau,25)
    z = np.linspace(-1.15,1.15,8)[:,None]
    radial = np.c_[np.cos(a),np.sin(a),0*a]
    shape = np.cos(z)*r*(.98-.082*np.cos(8*a))
    P = c+radial*shape[...,None]+Z*(r*np.sin(z))[...,None]
    uv = np.stack(np.broadcast_arrays(a[None,:]*.26,z*.24),2)
    m.grid(LAMP,P,uv,(1.,.058,.043),smooth=True)
    for j in range(0,24,3):
        tube(m,METAL,P[:,j],.013,4)
    for side in (-1,1):
        craft.turned(m,c,side*Z,[(.84*r,.63*r),(.95*r,.74*r),(1.035*r,.57*r),
                                  (1.23*r,.27*r),(1.42*r,.185*r),(1.54*r,.12*r)],BRZ,"plate",12)
    craft.chain(m,[c-Z*r*1.49,c-Z*(r*1.49+.13)],BRZ,"bar",link=.13,bar=.014)
    return m


def broken_spring(w=7.4,seed=701):
    """The light shaft on the high east haunch, with the exposed ends of the courses."""
    from vs_stock import block
    m,R=Mesh(),rand(seed)
    h=H.SECTION[w]
    points=H.profile(w,h)[-5:-1]
    for i,(a,b) in enumerate(zip(points,points[1:])):
        v=b-a
        for j in range(6):
            x,z=a+(j+.5)*v/6
            for side in (-1,1):
                y=2.15+side*R.uniform(.254,.361)
                block(m,(x-.017,y,z-.105),(.196,.184,.258),R,mat=WALL,
                      yaw=R.uniform(-.41,.32),tilt=R.uniform(-.37,.26),solid=False)
                for q in range(3):
                    block(m,(x-.084,y+.076*side,z+R.uniform(-.096,.087)),
                          (.12,.122,R.uniform(.042,.13)),R,mat=FLOOR,yaw=q*.62,solid=False)
    for j in range(12):
        x,z=points[R.randrange(3)]
        t=np.linspace(0,1,14)
        p=np.stack([x+.09-.19*t+.024*np.cos(t*8+j),2.43+.094*np.cos(t*5+j),
                    z+.08-t*R.uniform(.21,.61)],1)
        tube(m,TRIM,p,.023-.018*t,5,(.37,.54,.28))
    return m
