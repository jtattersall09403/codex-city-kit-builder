"""Salt graves. The big bronze lidded shrines are riveted into the shelves.
The small family ash urns and tribute beneath them are held things.
"""
import math
import numpy as np
import vs_hall as H
import vs_made as M
import vs_green as G
from vs_stock import (Mesh, Face, BRINE, WALL, FLOOR, TRIM, METAL, ASH, LAMP, Z,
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


def _seep(m,base,top,out,R):
    """The tide marks leave narrow fingers. Both ends run into the host face."""
    n=len(base)
    t=np.linspace(0,1,n)[:,None]
    # A low rind and a translucent-looking dark margin. Let the
    # occasional thicker patch run into the stone at both ends.
    phase=R.random()*math.tau
    strength=.21+.09*np.sin(t*18+phase)+.055*np.cos(t*37+phase)
    strength*=.25+.75*np.sin(t*math.pi)
    D=np.broadcast_to(out,base.shape)
    rise=(top-base)*strength
    p=np.stack([base-.008*D-.09*(top-base),base+.006*D,
                base+.004*D+rise*.63,base-.004*D+rise],1)
    c=np.array([[.23,.26,.19],[1.09,1.07,.82],[.64,.59,.42],[.28,.27,.20]])
    uv=np.stack(np.broadcast_arrays(t*math.dist(*base[[0,-1]]),[0,.025,.049,.067]),2)
    turn=np.dot(np.cross(top[0]-base[0],base[1]-base[0]),D[0])<0
    m.grid(ASH,p,uv,c[None]*(.81+.51*strength[:,None]),back=turn)
    for i in range(1,n-1,3):
        u=np.linspace(0.,1.,5)[:,None]
        side=unit(base[i+1]-base[i-1])
        height=R.uniform(.08,.43)
        B=base[i]+u*height*(top[i]-base[i])+.003*np.sin(math.pi*u)*D[i]
        B+=.004*np.sin(6*u+phase)*side
        B[-1]-=.007*D[i]
        tube(m,ASH,B,np.array([.003,.005,.0035,.002,.001]),4,(.87,.81,.64))


def _efflorescence(P, mid, tone, level):
    """Let lime, weed and the chiselled profile share a single surface.

    World-space waves continue through the joints. Close parallel grooves
    cross the wet line and follow the local slope over the saddle.
    """
    m=P-mid
    x,y,z=m.transpose(2,0,1)
    a=np.arctan2(y,x)
    phase=7*z+.55*np.sin(21*z+12*a)
    salt=np.sin(37*a+phase)+.64*np.cos(89*a+2*phase)+.39*np.sin(153*a-4*phase)
    pits=np.sin(351*x+42*z)*np.cos(241*y-168*z)+.42*np.sin(557*z-176*x)
    grain=np.cos(191*a-13*z)+np.sin(41*a+173*z)
    strand=np.clip((salt+.32*grain-.36)*.87,0,1)
    tide=level*(.572+.012*np.sin(63*a)+.009*np.cos(29*a))
    wash=np.exp(-((z-tide)/(.015+.012*strand))**2)
    wet=np.exp(-((z-tide+.037)/.043)**2)
    foam=np.clip((wash+.68*strand+.26*pits+.15*grain-.19)*1.24,0,1)
    foam*=np.clip(1.27-(z-tide)*2.63,.18,1.)
    # Keep the abutting ends of the blocks closed.
    across,along=np.gradient(P,axis=(0,1))
    normal=unit(np.cross(along,across))
    lift=.002*pits+.006*foam**2-.002*(grain>1.3)
    lift[[0,-1]]=0
    lift[:,[0,-1]]=0
    P+=normal*lift[...,None]
    c=tone[...,None]*(1+.096*pits[...,None])
    return c*(1-wet[...,None]*[.42,.19,.29])+foam[...,None]*[1.51,1.66,1.26]


def coping(m, mid, r, lip, R, count=24):
    """A continuous worn saddle across the two subsiding stones. Both
    neighbours use the same end section, including the bed of each joint.
    """
    step=math.tau/count
    for level,(dz,inner) in enumerate(((.546,-.087),(.673,-.138))):
        for j in range(count):
            # Concentrate cuts at the joints and at the outlet of the
            # staggered seam above. Keep the same twelve wear samples.
            t=np.r_[0.,.032,.071,np.linspace(.14,.86,6),.929,.968,1.]
            if level:
                t=np.sort(np.r_[t,.105,.50,.54,.895])
            angles=(j+t+.47*level)*step
            d=np.c_[np.cos(angles),np.sin(angles),0*t]
            hollow=np.exp(-((angles-1.5*math.pi)/.362)**4)
            z=lip*dz-.091*hollow*level
            wear=np.interp(t,np.linspace(0.,1.,12),[R.uniform(-.004,.004) for _ in range(12)])
            edge=.004*np.sin(41*angles)+.003*np.sin(18*angles)
            seam=np.exp(-(np.minimum(t,1-t)/.048)**2)
            edge+=np.sin(math.pi*t)*wear-.028*seam
            rad=inner-edge*.62
            section=[(inner+.016,z-.189),(rad,z-.155),(rad-.003,z-.075+edge),
                     (rad,z-.005+edge),(rad+.007,z+.011+edge),
                     (rad+.027,z+.022+edge)]
            if level:
                section.append((rad+.078,z+.026+edge))
            section.extend([(.113,z+.022+edge),(.113,z-.189)])
            P=np.stack([mid+d*(r+np.asarray(x)[...,None])+Z*np.asarray(y)[...,None]
                        for x,y in section],1)
            tone=np.full((len(t),len(section)),R.uniform(.92,1.21))
            col=_efflorescence(P,mid,tone,lip)
            # Water carries lime along one broken shoulder of a joint,
            # then over the arris. Shorter runs dry above the tide.
            run=np.zeros_like(tone)
            for k in ([2,-3,8] if level else [2,-3]):
                phase=angles[k]*17+level
                band=np.exp(-((t-t[k])/.029)**2)
                reach=.079+.066*math.sin(phase)
                stain=np.clip((P[:, :, 2]-mid[2]-z[:,None]+reach)/.055,0,1)
                run+=band[:,None]*stain*(.54+.44*math.cos(phase*3))
            run[:,[0,-2,-1]]=0
            run[[0,-1]]=0
            # Deposit on the same skin so the trails follow the turn.
            across,along=np.gradient(P,axis=(0,1))
            P+=unit(np.cross(along,across))*(.006*run[...,None])
            col=(col*.76+run[...,None]*[1.63,1.78,1.59])*(1-.91*seam[:,None,None])
            # Unroll the return and both steep sides of the joint.
            lengths=np.linalg.norm(np.diff(P,axis=1),axis=-1)
            along=np.linalg.norm(np.diff(P,axis=0),axis=-1)
            uv=np.empty((*P.shape[:2],2))
            uv[...,0]=angles[0]*3/math.tau+level*.17+.53*np.r_[0,np.median(along,axis=1).cumsum()][:,None]
            uv[:,0,1]=.25+(P[:,0,2]-.43)*.5
            uv[:,1:,1]=uv[:,:1,1]+np.cumsum(lengths,axis=1)*.53
            m.grid(BRINE,P,uv,col)

    # The joints share their low point. Vary the amount of surviving
    # shoulder behind each one without displacing its neighbour.
    for i in range(count):
        t=np.r_[0.,.018,np.linspace(.05,.95,23),.982,1.]
        angles=(i+t)*step
        d=np.c_[np.cos(angles),np.sin(angles),0*t]
        slump=np.clip(.54+.65*d[:,1],0,1)
        # Two front slabs have slipped into the quag. Keep their
        # shoulders while the broad centre settles almost to the tide.
        offset=angles-1.5*math.pi
        saddle=np.exp(-abs(offset/.358)**3)
        wing=np.exp(-((abs(offset)-.476)/.148)**2)
        bed=(.861+.077*slump-.202*saddle+.039*wing)*lip
        bed+=.009*np.sin(11*angles)+.006*np.sin(29*angles)
        arch=(1-np.abs(2*t-1)**R.uniform(2.,4.))*(1-.93*saddle)
        top=bed+arch*(R.uniform(.012,.042)+slump*R.uniform(.005,.024))
        seam=np.exp(-(np.minimum(t,1-t)/.046)**2)
        top-=.016*seam*(1-.76*saddle)
        top=np.clip(top,lip*.572+.034,lip+.021)
        dr=.004*np.sin(15*angles)+.007*np.cos(6*angles)-.014*seam
        low=lip*(.608-.074*saddle)
        section=[(-.012,0*t-.04),(-.012,top-.107),(-.013,top-.076),
                 (-.011,top-.054),(-.006,top-.041),(.013,top-.017),
                 (.046,top),(.097,top-.001),(.137,top-.002),(.205,top-.008),
                 (.23,top-.021),(.248,top-.043),(.258,np.maximum(low+.014,top-.072))]
        for q in np.linspace(.14,1.,6):
            section.append((.258+.012*q,(1-q)*section[12][1]+q*low))
        section.extend([(.271,low-lip*dz) for dz in (.018,.033,.047,.068,.098)])
        section.append((.264,0*t-.04))
        P=np.stack([mid+d*(r+x+dr)[:,None]+Z*y[:,None] for x,y in section],1)
        # The outer shoulder is abraded at the point where people
        # lower a bucket. Each edge rolls down separately to the joint.
        hollow=.047*saddle*(.75+.24*np.cos(21*offset))
        P[:,5:12,2]-=hollow[:,None]*[.19,.32,.41,.55,.68,.55,.21]
        for k in range(2,14):
            for l in range(1,len(P)-1):
                chip=R.uniform(.001,.003) if R.random()>.09 else R.uniform(.004,.009)
                P[l,k]+=chip*(d[l]*(6-k)*.1-Z*.68)
        # Scallop a broken arris back from its neighbour. The chisel
        # loss varies along and across each block and dies at the joint.
        damage=np.random.default_rng(983+i)
        for _ in range(3):
            centre=damage.uniform(.08,.92)
            band=damage.choice([4,5,9,10,11])
            fall=np.exp(-((t-centre)/damage.uniform(.048,.197))**2)
            fall[[0,-1]]=0
            depth=damage.uniform(.007,.023)*fall*damage.uniform(.85,1.07,len(t))*(1-.47*saddle)
            for k in range(max(band-2,2),min(band+3,13)):
                q=depth*np.exp(-((k-band)/1.58)**2)
                P[:,k]+=q[:,None]*((.83 if band<7 else -.81)*d-Z*.63)
        uv=np.zeros((*P.shape[:2],2))
        tone=np.interp(np.arange(len(section)),[0,2,6,9,13,17,22,24],
                       [.49,.97,1.18,1.14,.96,1.,.86,.41])
        tint=tone[None,:]*(1-.81*seam[:,None])
        col=_efflorescence(P,mid,tint*R.uniform(1.28,1.51),lip)
        col[:,4:11]*=np.array([.68,.85,1.11,.98,.85,1.01,.79])[None,:,None]
        col*=np.array([.87,.96,1.08])
        # Unroll the whole shoulder from the wet side, preserving
        # the water level along the outside. A common length for each
        # course avoids dragged grain where the stones have slumped.
        run=np.linalg.norm(np.diff(P,axis=1),axis=2)
        length=np.r_[0,np.median(run,axis=0).cumsum()]
        uv[...,0]=(.317*i)%1+.56*step*(t[:,None]-.5)
        uv[...,1]=.25+.5*(low[:,None]-.43+length[18]-length)
        uv[:,12:,1]=.25+.5*(P[:,12:,2]-.43)
        uv[:,:12,1]+=.5*(P[:,12,2]-low-length[18]+length[12])[:,None]
        piece=Mesh()
        piece.grid(BRINE,P,uv,col*.75)
        p,uv,c,n=piece.parts[BRINE][0]
        # If an exceptionally steep chip runs edge-on to the sheet,
        # hinge its patch about its centre on the broadest local plane.
        cross=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
        small=np.abs(np.linalg.det(uv[:,1:]-uv[:,:1]))<.1442*np.linalg.norm(cross,axis=1)
        plane=np.argmax(np.abs(cross),axis=1)
        for k in range(3):
            mask=small & (plane==k)
            if not mask.any():
                continue
            q=p[mask][:,:,[1 if k==0 else 0,1 if k==2 else 2]]
            uv[mask]=uv[mask].mean(axis=1,keepdims=True)+.5*(q-q.mean(axis=1,keepdims=True))
        m.tris(BRINE,p,uv,c,n)
        m.hull(np.vstack([P[0],P[len(t)//2],P[-1]]))


def _shrine(m, base, r, height, seed):
    # Cast in one piece. The foot, shoulder, collar and domed lid have
    # their own rolls and undercuts instead of thin separate rings.
    profile = [(0,.66),(.038,.73),(.061,.69),(.084,.56),(.12,.545),
               (.23,.687),(.363,.849),(.48,.956),(.555,1),(.617,.995),
               (.66,.945),(.681,.908),(.687,.95),(.704,.951),(.713,.898),
               (.719,.78),(.743,.804),(.759,.845),(.776,.83),(.781,.749),
               (.795,.736),(.799,.866),(.816,.891),(.834,.865),(.84,.766),
               (.872,.624),(.896,.39),(.91,.139),(.938,.21),(.969,.187),(.99,.079)]
    start=len(m.parts.get(METAL,[]))
    craft.turned(m,base,Z,[(h*height,w*r) for h,w in profile],BRZ,"plate",44)
    # Short, interleaved scales of green follow the rolled lips. Break up
    # the long vertical grain with the diagonal hammering of the copper.
    for k,(p0,uv,colour,norm) in enumerate(m.parts[METAL][start:],start):
        d=p0-base
        z=d[...,2]/height
        a=np.arctan2(d[...,1],d[...,0])
        tide=np.cos(7*a+68*z+seed)+.68*np.sin(10*a-91*z)+.39*np.cos(4*a-143*z)
        lip=np.exp(-((z[...,None]-[.061,.687,.759,.816])/.013)**2).max(-1)
        fleck=np.sin(17*a+seed+291*z)*np.cos(6*a-157*z)
        # Break even the edge of the lid into dark and rubbed spots.
        green=np.clip(.49+.37*tide+.47*fleck-.16*lip,0,1)
        tint=(1-green[...,None]*[.86,.19,.12])*(.75+.41*lip[...,None]+.28*fleck[...,None])
        uv[...,0]+=1.59*z+.039*tide
        uv[...,1]=BRZ.v("plate",.5-.48*np.cos(35*z+.18*tide))
        # The crown of each roll rubs bright. Keep each triangle on a
        # single band of the sheet, even at the join with the green body.
        polished=np.mean(lip,axis=1)>.48
        uv[polished,:,1]=BRZ.v("worn",.5+.39*np.sin(96*z[polished]))
        tint[polished]*=[1.42,1.23,.98]
        m.parts[METAL][k]=(p0,uv,colour*tint,norm)
    def radius(z):
        return r*np.interp(z,*np.array(profile).T)
    R=rand(("leaves",seed))
    # High relief on the exposed face. The rear is plain where it is
    # turned into the recess. Alternate the river fern and the lotus.
    lotus=(seed//2)%2
    count=4 if lotus else 5
    front=math.pi if base[0]>0 else 0.
    # The rolled lip bears clustered encrustations, each partly sunk in
    # the cast profile. They gather in hollows rather than on the high roll.
    corrosion=rand(("rim",seed))
    for j in range(9):
        root=front+corrosion.uniform(-1.76,1.76)
        row_z=corrosion.choice([.709,.750,.807,.829,.846])
        for k in range(corrosion.randrange(3,8)):
            a=root+corrosion.uniform(-.083,.083)
            z=row_z+corrosion.uniform(-.009,.009)
            normal=np.array([math.cos(a),math.sin(a),0.])
            p=base+Z*height*z+normal*radius(z)
            q=corrosion.uniform(.005,.019)
            craft.turned(m,p,normal,[(-q,q*.76),(q*.13,q),(q*.46,q*.43)],
                         BRZ,"plate",5,col=(.34,1.21,.88) if k else (1.24,.86,.48))
    def chasing(path,gauge,sides,tone):
        # The default tube spans both metals. Keep every raised wire in
        # the rubbed bronze strip and the file marks along its length.
        start=len(m.parts[METAL])
        tube(m,METAL,path,gauge,sides,col=tone)
        for _,uv,_,_ in m.parts[METAL][start:]:
            uv[...,1]=BRZ.v("worn",uv[...,1]*3.75)
    for i,theta in enumerate(np.linspace(-1.76,1.76,count)):
        a=front+theta+R.uniform(-.042,.042)
        def point(z, da, relief=.009):
            return base+np.array([math.cos(a+da),math.sin(a+da),0])*(radius(z)+relief)+Z*z*height
        bend=R.uniform(.087,.159)*(-1 if i%2 else 1)
        def sway(z):
            return bend*math.sin((z-.31)*10+seed)
        stem=[point(z,sway(z)) for z in np.linspace(.066,.682,21)]
        chasing(stem,np.linspace(.024,.014,len(stem)),4,(1.45,1.23,.87))
        pairs=2 if lotus else 3
        for j in range(pairs):
            for sign in (-1,1):
                root=.135+j*(.172 if lotus else .115)+R.uniform(-.011,.028)
                length=R.uniform(.158,.209) if lotus else R.uniform(.111,.167)
                spread=R.uniform(.29,.39) if lotus else R.uniform(.23,.315)
                width=R.uniform(.123,.157) if lotus else R.uniform(.076,.111)
                t=np.linspace(0,1,12)
                blades=[]
                for v in t:
                    q=math.sin(math.pi*v)
                    # A hooked, tapering tip spirals back towards the stem.
                    z=root+length*(v+.098*math.sin(math.pi*v)-.08*v**7)
                    da=sway(root)+sign*spread*(math.sin(v*1.74)+.16*v-.42*v**5)
                    wide=.003+width*q**.89*(.57+.67*v)
                    ridge=.002+.014*q
                    blades.append([point(z,da-wide,-.007),
                                   point(z,da-ridge,.006+q*.047),
                                   point(z,da+ridge,.007+q*.058),
                                   point(z,da+wide,-.007)])
                uv=np.stack(np.broadcast_arrays(t[:,None]*.42,
                            BRZ.v("strap",[.38,.02,.97,.63])),2)
                tint=np.array([[.42,.91,.74],[1.71,1.52,1.03],[2.29,1.93,1.27],[.53,1.31,.96]])
                m.grid(METAL,blades,uv,np.broadcast_to(tint,(len(t),4,3)))
                # Start each rib on the keel and arc it over the cast
                # face, returning its tapered tip into the bronze.
                for outer,inner in ((0,1),(3,2)):
                    for k in (2,5):
                        vein=[]
                        for step,f in enumerate((0.,.13,.44,.88)):
                            row=blades[k+step]
                            vein.append((1-f)*row[inner]+f*row[outer])
                        normal=unit((vein-base)*[1,1,0])
                        vein+=normal*np.array([-.002,.003,.003,-.002])[:,None]
                        chasing(vein,[.0045,.0061,.0041,.0013],3,(2.02,1.86,1.32))
        # Alternate the unfurled tips with a fan of three lobes.
        if lotus:
            for direction in (-1,0,1):
                t=np.linspace(0,1,8)
                blades=[]
                for v in t:
                    z=.481+v*(.183-.036*abs(direction))
                    da=sway(.481)+direction*.291*math.sin(v*2.02)+.042*v**3
                    width=.004+.114*math.sin(v*math.pi)
                    blades.append([point(z,da-width,-.005),point(z,da,.006+.038*math.sin(v*math.pi)),point(z,da+width,-.005)])
                uv=np.stack(np.broadcast_arrays(t[:,None]*.35,BRZ.v("strap",[.33,.065,.73])),2)
                m.grid(METAL,blades,uv,(1.21,1.49,1.02))
        else:
            phi=np.linspace(0,math.pi*1.84,14)
            spiral=[point(.59+.068*d*math.cos(t),sway(.658)+.173*d*math.sin(t))
                    for t,d in zip(phi,np.linspace(1,.17,len(phi)))]
            chasing(spiral,np.linspace(.015,.005,len(phi)),4,(1.49,1.57,1.01))


def _garland(m, seat, side, seed):
    """A trailing marsh flower grown around the outside of the bronze dish.
    Leave the plateau free for the loose fruit and shells."""
    rng=np.random.default_rng(seed)
    start=math.pi if side>0 else 0.
    reach=rng.uniform(.27,.54)
    for j in range(3):
        theta=start+side*(j-.9)*.56
        t=np.linspace(0,1,12)
        a=theta+.136*np.sin(6*t+j)+.31*t
        dist=.327+.087*np.sin(t*math.pi*.79)
        z=.287+(.39-.05*j)*t-min(.51,reach*(.9+.32*j))*t*t
        curve=seat+np.stack([np.cos(a)*dist,np.sin(a)*dist,z],1)
        tube(m,G.ROPE.mat,curve,.009-.006*t,5,col=(.57,1.14,.36))
        for k in range(1,11,2):
            turn=a[k]+math.pi*.5+(-1)**(k//2)*rng.uniform(.61,1.35)
            blade=G._leaf(m,curve[k],turn,rng.uniform(.134,.232),rng.uniform(.22,.39),rng)
            tube(m,G.ROPE.mat,blade[:,1],np.linspace(.0036,.0007,5),4,col=(1.27,1.52,.47))
            for h in (0,2):
                for u in (1,2):
                    tip=blade[u,h]*.36+blade[u+1,h]*.64
                    tube(m,G.ROPE.mat,[blade[u,1],tip],[.0021,.0006],3,col=(1.05,1.43,.53))
        # The bud has overlapping flared petals and a gold heart.
        p=curve[-1]
        out=np.array([math.cos(a[-1]),math.sin(a[-1]),0.])
        across=np.cross(Z,out)
        for i in range(6):
            angle=i*math.tau/6
            u=Z*math.cos(angle)+across*math.sin(angle)
            v=Z*math.sin(angle)-across*math.cos(angle)
            length=rng.uniform(.041,.076)
            axis=p+length*np.array([0,.44,.76,1.])[:,None]*u+np.array([0,.012,.033,.021])[:,None]*out
            width=length*np.array([.035,.32,.39,.17])[:,None]
            petal=np.stack([axis-v*width,axis+out*.43*width,axis+v*width],1)
            uv=np.stack(np.broadcast_arrays(np.linspace(.3,.45,4)[:,None],[.23,.28,.33]),2)
            for back in (False,True):
                m.grid(ASH,petal,uv,np.array([[1.15,.089,.047],[2.2,.36,.17],[1.56,.19,.12]])[None].repeat(4,0),back=back)
        craft.turned(m,p,out,[(0,.008),(.024,.019),(.039,.007)],BRZ,"plate",7,col=(2.01,1.59,.48))


def _salt_shelf(m,f,seed):
    """Broken fans of salt curl under the corbels and over the shelf lip."""
    rng=np.random.default_rng(seed)
    banks=[]
    grains=[]

    def patch(section,axis,width,cols,fold,flakes,limit=None):
        # Unroll the corner. Each wet pocket feeds several lobes of
        # unequal length. Low spots sink back through the host surface.
        path=np.asarray(section)
        step=np.diff(path,axis=0)
        span=np.linalg.norm(step,axis=1)
        normal=step[:,::-1]*[-1,1]/span[:,None]
        outer=np.vstack([normal[0],normal])+np.vstack([normal,normal[-1]])
        outer*=2/(outer*outer).sum(1)[:,None]
        n=len(path)
        y=np.arange(n)[:,None]-fold
        v=np.arange(cols)+rng.uniform(-.25,.25,(n,cols))
        v[:,0]=0
        v[:,-1]=cols-1
        t=2*v/(cols-1)-1
        u=axis+width*t
        if limit is not None:
            # The last 31 mm of the underside is chamfered at both sides.
            centre,half=limit
            safe=half-.004-np.clip(.031-(path[:,1]-path[fold,1]),0,.031)
            u=centre+(u-centre)*safe[:,None]/half
        drift=rng.uniform(-.08,.08)
        mass=.88*np.exp(-(.96*t)**2-(y/rng.uniform(1.3,2.6))**2)
        direction=np.sign(y.mean())
        for x in rng.uniform(-.76,.76,3):
            length=rng.uniform(1.6,6.7)
            arm=x+drift*y+.09*np.sin(y+rng.random()*6)
            mass+=rng.uniform(.61,1.23)*np.exp(-((t-arm)/rng.uniform(.16,.38))**2
                                             -((y-direction*length*.35)/length)**2)
        salt=np.clip((mass+rng.uniform(-.39,.38,t.shape)-.38)*.84,0,1)
        salt[[0,-1]]=0
        salt[:,[0,-1]]=0
        rise=-.002+salt*rng.uniform(.006,.015,t.shape)
        pos=path[:,None,:]+outer[:,None,:]*rise[:,:,None]
        # Break up straight rows on the face without moving the folds.
        straight=np.flatnonzero(np.all(normal[:-1]==normal[1:],axis=1))+1
        travel=np.minimum(span[straight-1],span[straight])
        jog=rng.uniform(-.17,.17,(len(straight),cols))*travel[:,None]
        pos[straight]+=jog[...,None]*(step[straight]/span[straight,None])[:,None,:]
        distance=np.broadcast_to(np.r_[0,np.cumsum(span)][:,None],u.shape).copy()
        distance[straight]+=jog
        uv=np.stack([u,-distance],2)*2.4
        colour=[.21,.24,.17]+(salt*rng.uniform(.39,1.08,t.shape))[...,None]*[.86,.89,.72]
        m.grid(ASH,f.at(u,pos[:,:,1],pos[:,:,0]),uv,colour,back=True)

        # Scatter small nodules on the exposed face beside the thicker
        # banks. Keep the skirts away from the cut corners.
        front=np.flatnonzero(path[:,0]==path[:,0].max())
        faces=front[(path[front,1]<path[front[0],1]-.028) &
                    (path[front,1]>path[front[-1],1]+.028)]
        for i in rng.choice(faces,flakes,replace=False):
            d,z=path[i]
            x=rng.choice(u[i,1:-1])
            if limit is not None:
                clearance=half-.059
                x=np.clip(x,centre-clearance,centre+clearance)
            r=rng.uniform(.008,.019)
            banks.append((x,z,d,r))
            for _ in range(2):
                grains.append((x+rng.uniform(-.018,.018),z+rng.uniform(-.009,.009),
                               d,rng.uniform(.003,.009)))

    for at in (.53,2.47):
        for i in range(3):
            d=.54-.161*i
            z=1.013-.195*i
            half=.149-.03*i
            section=[(d,z+h) for h in (.19,.155,.116,.083,.055,.031,.014,0)]
            section.extend([(d-.018,z),(d-.049,z),(d-.086,z)])
            # Shift the wettest part from one side to the other independently
            # on each block. Leave a dry shoulder on the opposite side.
            width=half*rng.uniform(.46,.83)
            axis=at+rng.choice([-1,1])*(half-width)*.88
            patch(section,axis,width,10,7,3,(at,half))

    lip=[(.595,1.44),(.62,1.44),(.6415,1.44),(.6635,1.418),
         (.6635,1.398),(.6635,1.373),(.6635,1.343),(.6635,1.302),
         (.6635,1.242),(.6415,1.22)]
    for at in rng.uniform(.57,2.43,6):
        patch(lip,at,rng.uniform(.027,.194),6,3,2)
    foot=[(.109,z) for z in (.499,.478,.451,.42,.39,.36,.34,.333)]
    for at in rng.uniform(.48,2.52,4):
        patch(foot,at,rng.uniform(.061,.147),6,5,1)

    # Sink the perimeter of every flake below its own plane. Irregular
    # shoulders retain the ochre of the stone under the chalky centre.
    for spots,large in ((banks,True),(grains,False)):
        x,z,d,r=np.array(spots).T[:,:,None]
        a=np.arange(5)*math.tau/5+rng.uniform(0,math.tau,r.shape)
        size=r*rng.uniform(.69,1.26,a.shape)
        u=size*np.cos(a)
        v=size*np.sin(a)*rng.uniform(.57,1.14,r.shape)
        outer=f.at(x+u,z+v,d-.0018)
        peak=f.at(x,z,d+r*rng.uniform(.19,.37,r.shape))
        peak=np.broadcast_to(peak,outer.shape)
        tint=rng.uniform(.54,1.15,r.shape)*np.array([.92,.93,.74])
        def facets(p,q,b,shade):
            pos=np.stack([p,q,b],2)
            uv=np.stack([pos@np.cross(Z,f.out),pos[...,2]],3)*1.8
            col=tint[:,None,None,:]*np.array(shade)[None,None,:,None]
            m.tris(ASH,pos,uv,np.broadcast_to(col,pos.shape))
        rim=outer
        if large:
            rim=f.at(x+.66*u,z+.66*v,d+r*rng.uniform(.07,.21,a.shape))
            end=np.roll(rim,-1,axis=1)
            facets(outer,np.roll(outer,-1,axis=1),end,[.27,.27,.72])
            facets(outer,end,rim,[.27,.72,.72])
        facets(rim,np.roll(rim,-1,axis=1),peak,[.72,.72,1.21])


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
        rise=np.clip((z-2.76)/.615,0.,1.)**1.87
        y+=rise*.52
        width=R.uniform(.092,.13)+rise*.274
        q = np.vstack([np.c_[y,z][::-1],np.c_[y+width,z]])
        holes.append(q)
        parts.opening(m,f,q,.64,WALL,backmat=LAMP,inner=.73)
    faced(m,f,WALL,holes=holes,cuts=(.45,1.28,2.74),tint=H.low)
    parts.opening(m,f,o,1.18,WALL,back=False,col=.79,inner=.36)
    m.poly(WALL,f.at(*o.T,-1.18),None,.37)
    # A single splayed lining with knocked joints. Both lips of each joint
    # meet at the same position all the way from the throat to the wall.
    arch=np.roll(o,-1,0)
    q=unit(np.gradient(arch,axis=0))
    outward=np.stack([q[:,1],-q[:,0]],1)
    distances=np.r_[0,np.cumsum(np.linalg.norm(np.diff(arch,axis=0),axis=1))]
    sections=[(.009,-.231),(-.011,-.18),(-.022,.073),(-.014,.138),
              (.012,.167),(.041,.177),(.144,.165),(.18,.143),(.191,.098),(.191,-.032)]
    across=np.cumsum([0]+[math.dist(a,b) for a,b in zip(sections,sections[1:])])
    rings=[]
    us=[]
    tones=[]
    for j in range(len(arch)-1):
        tone=R.uniform(.83,1.11)
        for t in (0.,.116,.886):
            p=arch[j]*(1-t)+arch[j+1]*t
            dr=outward[j]*(1-t)+outward[j+1]*t
            worn=R.uniform(.014,.029) if not t else R.uniform(-.008,.009)
            rings.append([f.at(*(p+dr*(v+R.uniform(-.004,.004))),d-worn) for v,d in sections])
            us.append(distances[j]*(1-t)+distances[j+1]*t)
            tones.append(tone*(.71 if not t else 1.))
    rings.append([f.at(*(arch[-1]+outward[-1]*v),d) for v,d in sections])
    us.append(distances[-1])
    tones.append(.7)
    uv=np.stack(np.broadcast_arrays(np.array(us)[:,None],across[None]),2)*.71
    colour=np.array(tones)[:,None]*np.array([.44,.63,.76,1.,1.16,1.23,1.08,.96,.78,.56])
    m.grid(BRINE,rings,uv,colour)
    # The arch dies into the flood sill at both spring points.
    m.poly(BRINE,rings[0][::-1],None,.68)
    m.poly(BRINE,rings[-1],None,.68)
    for u in (.14,2.86):
        m.solid(f.at(u,1.7,-.4),(.28,.8,3.4),f.yaw())
    m.solid(f.at(1.5,1.7,-1.31),(2.46,.26,3.4),f.yaw())
    m.solid(f.at(1.5,.01,-.59),(2.24,1.18,.14),f.yaw())
    c = f.at(1.5,1.34,-.28)
    # Roll the exposed corner back to the level top. Localised
    # spalling leaves the full bed under the bolted bronze shrine.
    rng=np.random.default_rng(1704+seed*2+side)
    u=np.linspace(.325,2.675,122)
    nick=np.zeros_like(u)
    for k in range(17):
        nick+=rng.uniform(.004,.031)*np.exp(-((u-rng.choice(u))/rng.uniform(.013,.073))**2)
    nick=np.minimum(.038,nick)*rng.uniform(.67,1.08,len(u))
    ledge=[]
    for z,d,rise,back in ((1.22,-1.16,0,0),(1.22,.6,0,0),(1.425,.6,0,0),
                          (1.44,.603,.67,.12),(1.456,.586,.48,.47),
                          (1.46,.567,.22,.61),(1.46,.517,0,.81),(1.46,-1.16,0,0)):
        ledge.append(f.at(u,z-nick*rise,d-nick*back))
    ledge=np.stack(ledge,1)
    uv=np.stack(np.broadcast_arrays(u[:,None]*.5,
                np.array([-.646,.225,.327,.335,.348,.359,.385,1.227])),2)
    tone=np.array([.45,.73,.78,1.15,1.44,1.29,.94,.65])
    m.grid(BRINE,ledge,uv,tone[None]*(1-8*nick[:,None]),back=True)
    m.poly(BRINE,ledge[0],None,.7)
    m.poly(BRINE,ledge[-1,::-1],None,.7)
    m.quad(BRINE,ledge[0,0],ledge[0,-1],ledge[-1,-1],ledge[-1,0],None,.5)
    m.solid(c,(2.35,1.76,.24),f.yaw())
    def beam(z,depth,w,h,band):
        craft.member(m,f.at(.30,z,depth),f.at(2.7,z,depth),w,h,M.STONE,band,arris=.022)
    beam(1.33,.603,.121,.22,"names")
    beam(.416,.036,.146,.21,"rib")
    for u in (.53,2.47):
        for i in range(3):
            craft.member(m,f.at(u,1.12-i*.195,-.11),f.at(u,1.12-i*.195,.54-.161*i),
                         .298-.06*i,.214,M.STONE,"rib" if i==0 else "a",arris=.031)
    crust(m,f.at(np.linspace(.31,2.69,50),.45,.105),f.out,R,.093)
    _salt_shelf(m,f,seed*2+side)
    # Carved, tipped-out apron beneath the shelf. The pitched surfaces
    # catch the chain light while the opening stays clear for the urn.
    for k in range(7):
        u=.846+.218*k
        path=f.at([u-.112,u-.076,u,u+.076,u+.112],
                  [1.221,1.125,1.063,1.125,1.221],[.534,.42,.331,.42,.534])
        sweep(m,TRIM,path,.086,.094,f.out,.96,band="rib")
        craft.turned(m,path[2]+Z*.069,f.out,[(0,.063),(.063,.053),(.089,.021)],
                     BRZ,"plate",9,col=1.52)
    beam(.55,.034,.148,.102,"names")
    if (seed+side)%3:
        m.add(G.fringe(.39,.54,seed+side+3),f.at(R.choice([.59,2.34]),1.388,.63),f.yaw())
    base = np.array([side*(w/2-.061),1.26,1.46])
    _shrine(m,base,.457,1.35+R.uniform(-.085,.047),seed*2+side)
    m.solid(base+.58*Z,(.72,.68,1.16))
    # Fixed footed libation table. All the fruit, coins and flowers are goods.
    seat = np.array([side*(w/2-.234),2.105,1.46])
    craft.turned(m,seat,Z,[(0,.22),(.045,.237),(.09,.131),(.169,.11),
                         (.192,.226),(.284,.336),(.312,.346)],BRZ,"plate",14,col=1.16)
    for k in range(12):
        a=k*math.pi/6
        outward=np.array([math.cos(a),math.sin(a),0.])
        craft.turned(m,seat+.329*outward+Z*.286,outward,
                     [(-.017,.014),(.012,.016),(.026,.008)],BRZ,"plate",6,col=1.29)
    _garland(m,seat,side,seed*2+side)
    m.solid(seat+.156*Z,(.41,.41,.312))


def bay(w=7.4,seed=1,floor=True,split=False,broken_pier=False):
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
        hole = i>=len(p)-5 and split
        for lo,hi in ([(0,1.84),(2.46,3.)] if hole else [(0,3.)]):
            m.quad(WALL,A+lo*Y,A+hi*Y,B+hi*Y,B+lo*Y,col=.78)
        if hole:
            edge = [A+1.84*Y,A+2.46*Y,B+2.46*Y,B+1.84*Y]
            back = edge+np.array([.51,0,.4])
            for j in range(4):
                if (j==3 and i<len(p)-2) or (j==1 and i>len(p)-5):
                    continue
                m.quad(BRINE,edge[j-1],edge[j],back[j],back[j-1],col=(.59,.73,.74))
            # Weathered bedrock at the end of the shaft. Keep its
            # edges on the returns and carry a rill along the centre.
            rng=np.random.default_rng(79*seed+i)
            u,t=np.meshgrid(np.linspace(0,1,8),np.linspace(0,1,7))
            rock=back[0]+u[...,None]*(back[1]-back[0])+t[...,None]*(back[3]-back[0])
            wash=np.sin(7*u+3*t+i)+np.sin(16*u-4*t)
            depth=np.sin(math.pi*u)*np.sin(math.pi*t)*(.124+.044*wash+rng.uniform(-.043,.064,u.shape))
            rock-=depth[...,None]*[1.,0.,.73]
            uv=np.stack([rock[...,1]*.48,.6+.21*t],2)
            m.grid(BRINE,rock,uv,(.79+.22*wash)[...,None]*[.49,.87,1.42],smooth=False)
    # The central rib takes its thrust on the keystone of the niche.
    # Step the capital out into the room until it cradles all three rolls.
    for side in (-1,1):
        for j,(z,span,depth) in enumerate(((3.285,.34,.34),(3.358,.49,.41),(3.424,.55,.444))):
            x=side*(w/2-.087)
            craft.member(m,(x,1.5-span/2,z),(x,1.5+span/2,z),depth,.092,
                         M.STONE,"rib" if j!=1 else "names",arris=.012)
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
                # The fracture crosses the joint between vault bays.
                # The following rib has lost its upper flutes. The
                # exposed backing stones carry it down to the stump.
                snapped=broken_pier and side>0
                tip=2.415 if snapped else H.SPRING+.04
                craft.member(m,(x,y,0),(x,y,tip),.22,.206,M.STONE,"rib",up=(side,0,0))
                if snapped:
                    from vs_stock import block
                    rng=rand(("broken pier",seed))
                    for k,(z,height) in enumerate(((2.375,.285),(2.625,.19),
                                                   (2.779,.361),(3.109,.316))):
                        width=rng.uniform(.276,.396)
                        block(m,(x+.071,rng.uniform(-.082,.011),z),
                              (width,.31+.058*k,height),rng,mat=BRINE,
                              tilt=rng.uniform(-.139,.139),yaw=rng.uniform(-.19,.19),
                              col=rng.uniform(.42,.67),solid=False)
                m.solid((x,y,1.7),(.21,.22,3.4))
                for z in ((.37,) if snapped else (.37,3.255)):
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
        craft.turned(m,(x,-.129,z),(0,-1,0),[(0,.066),(.021,.069),(.029,.048),
                      (.054,.044),(.067,.021)],BRZ,"plate",7,col=1.49)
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
    a = np.linspace(0,math.tau,49)
    z = np.linspace(-1.15,1.15,13)[:,None]
    radial = np.c_[np.cos(a),np.sin(a),0*a]
    shape = np.cos(z)*r*(.98-.082*np.cos(8*a))
    P = c+radial*shape[...,None]+Z*(r*np.sin(z))[...,None]
    uv = np.stack(np.broadcast_arrays(a[None,:]*.39,z*.37),2)
    # Rolled facets of glass, dark at the lead and amber near the wick.
    hot=np.exp(-((z+.13)/.58)**2)*(.62-.38*np.cos(8*a))
    colour=(.49+.45*hot)[...,None]*[.93,.063,.052]+hot[...,None]*[.045,.073,.019]
    m.grid(LAMP,P,uv,colour,smooth=True)
    for j in range(0,48,6):
        tube(m,METAL,P[:,j],.011,5,1.36)
        # The two clasps spring out from the crown and meet at the waist.
        k=np.arange(2,11)
        index=j+np.array([0,1,2,3,3,3,2,1,0])
        tube(m,METAL,P[k,index]+radial[index]*.004,.006,4,1.42)
    for side in (-1,1):
        craft.turned(m,c,side*Z,[(.84*r,.63*r),(.95*r,.74*r),(1.035*r,.57*r),
                                  (1.23*r,.27*r),(1.42*r,.185*r),(1.54*r,.12*r)],BRZ,"plate",24)
        for dz,width in ((.87,.68),(1.02,.61),(1.23,.28)):
            tube(m,METAL,c+side*Z*r*dz+radial[::2]*r*width,.009,5,1.63)
    craft.chain(m,[c-Z*r*1.49,c-Z*(r*1.49+.13)],BRZ,"bar",link=.13,bar=.014)
    return m


def broken_spring(w=7.4,seed=701):
    """The light shaft on the high east haunch, with the exposed ends of the courses."""
    m,R=Mesh(),rand(seed)
    h=H.SECTION[w]
    points=H.profile(w,h)[-6:]
    Y=np.array([0.,1.,0.])
    def spall(p,q,w,h):
        # Four irregular sections carried along the fracture. The broken
        # corners roll into the returns on both ends of the stone.
        axis=unit(q-p)
        x=unit(np.cross(Y,axis))
        y=np.cross(axis,x)
        a=np.linspace(0.,math.tau,9)
        plan=np.stack([np.cos(a),np.sin(a)],1)
        plan=np.sign(plan)*np.abs(plan)**.63
        rings=[]
        for t,scale in ((0.,.61),(.16,.96),(.75,1.),(1.,.72)):
            v=plan[:-1]*np.array([R.uniform(.78,1.17) for _ in a[:-1]])[:,None]
            v=np.concatenate([v,v[:1]])
            rings.append(p+(q-p)*t+.5*scale*(v[:,:1]*w*x+v[:,1:]*h*y))
        u=np.array([0.,.16,.75,1.])*math.dist(p,q)
        uv=np.stack(np.broadcast_arrays(u[:,None],a[None]*(w+h)*.25),2)
        m.grid(BRINE,rings,uv*.52,R.uniform(.75,1.18))
        for ring in (rings[0][-2::-1],rings[-1][:-1]):
            m.poly(BRINE,ring,None,R.uniform(.61,.99))

    # The staggered returns continue along the courses above and below
    # the breach. Each torn stone is closed on its underside as well.
    for i,(a,b) in enumerate(zip(points,points[1:])):
        v=b-a
        n=unit(np.array([v[1],0.,-v[0]]))
        side_count=R.choice([2,3])
        for side in (-1,1):
            splits=np.linspace(0.,1.,side_count+1)
            splits[1:-1]+=[R.uniform(-.115,.115) for _ in splits[1:-1]]
            for lo,hi in zip(splits,splits[1:]):
                def at(t):
                    x,z=a+t*v
                    return np.array([x,2.15,z])
                torn=i in (1,2)
                y=side*(R.uniform(.29,.406) if torn else R.uniform(.23,.45))
                d=R.uniform(.22,.35) if torn else R.uniform(.057,.126)
                p=at(lo-.01)+n*R.uniform(.003,.037)
                q=at(hi+.01)+n*R.uniform(.003,.047)
                spall(p+y*Y,q+(y+R.uniform(-.076,.066))*Y,d+.064,.35)
                if torn:
                    spall(p-.19*n+y*Y,q-.25*n+y*Y,.29,.28)
                    for k in range(R.randint(1,2)):
                        c=at(R.uniform(lo,hi))+n*d*.36+Y*(y-side*.112)
                        spall(c-.051*Y,c+.052*Y+R.uniform(-.043,.063)*n,
                              R.uniform(.074,.142),R.uniform(.062,.139))
    # Stagger the through stones over the torn backing. Expose one
    # end grain on the skew, then dress the next along the reveal.
    for k,(z,y,reach) in enumerate(((2.534,2.958,.19),(2.746,2.89,.241),
                                    (2.895,2.83,.152),(3.191,2.684,.288),
                                    (3.347,2.799,.215))):
        spall(np.array([w/2+.286,y+.123,z+.065]),
              np.array([w/2-reach,y-.069,z-.031]),R.uniform(.237,.377),R.uniform(.246,.446))
        for j in range(3):
            lip=np.array([w/2-reach+.047,y-.14,z+.086-.068*j])
            spall(lip+[.246,.118,.031],lip+[R.uniform(-.081,.012),-.04,.007],
                  R.uniform(.054,.134),R.uniform(.091,.193))
    # A fractured course returns into the wall above the broken arch.
    # Smaller pieces break up the exposed ends of the larger stones.
    for k in range(9):
        y=2.12+.114*k
        z=3.29-.051*math.cos(k*1.9)
        spall(np.array([w/2+.069,y,z]),np.array([w/2-R.uniform(.106,.235),y+.042,z-.071]),
              R.uniform(.138,.273),R.uniform(.143,.32))
    for a,b in zip(points[-3:],points[-2:]):
        for y in (1.82,2.52):
            spall(np.array([a[0]+.057,y,a[1]+.064]),
                  np.array([b[0]-.063,y+.04,b[1]-.074]),.31,.326)
    return m


def underside(seed,w=7.4):
    """Underhung deposits on the carved ledge and its two corbels."""
    m=Mesh()
    rng=np.random.default_rng(seed)
    for side in (-1,1):
        x=side*w/2
        a,b=(0,3) if side<0 else (3,0)
        f=Face((x,a,0),(x,b,0),(x,a,H.SPRING),(x,b,H.SPRING))
        # Narrow fangs, with broad, irregular skirts running into
        # the underside. Each colony has a single deep wet centre.
        def teeth(u,z,d,span,count,drop):
            v=np.linspace(-1.,1.,count)
            height=rng.uniform(.14,.54,count)+.57*np.exp(-((v-rng.uniform(-.5,.5))/.38)**2)
            centres=u+v*span+rng.uniform(-.33,.33,count)*span/count
            for k,length in zip(centres,height):
                r=rng.uniform(.58,1.71)*span/count
                low=length*drop
                a=rng.random()+np.linspace(0,math.tau,6)
                scale=np.array([1.21,.99,.61,.062])[:,None]*r
                depth=d+rng.uniform(-.016,.006)
                pos=f.at(k+scale*np.cos(a),z+np.array([.036,-.006,-.43*low,-low])[:,None]+0*a,
                         depth+scale*np.sin(a))
                uv=np.stack([.5*k+a[None,:]*r+0*pos[...,2],.51+pos[...,2]*.82],2)
                col=np.array([[.32,.34,.24],[.97,.95,.77],[.65,.75,.51],[.27,.42,.31]])
                m.grid(BRINE,pos,uv,np.broadcast_to(col[:,None],pos.shape)*rng.uniform(.68,1.47))
                m.poly(BRINE,pos[-1,:-1],None,col[-1])
        for at in (.53,2.47):
            for k in range(3):
                teeth(at,1.013-.195*k,.518-.161*k,.093-.025*k,5,rng.uniform(.031,.132))
        for u in rng.uniform(.54,2.46,4):
            teeth(u,1.22,.629,rng.uniform(.057,.174),10,rng.uniform(.032,.125))
        for u in rng.uniform(.59,2.41,4):
            v=np.linspace(-.193,.193,19)+u
            crust(m,f.at(v,.518,.105),f.out,rand((seed,side,u)),.112)
    return m
