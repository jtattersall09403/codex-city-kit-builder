"""Gandranen's archive. X across a shelf, +Y towards the reader.
A flight runs along +Y from its top landing. Distances are metres.
"""
import math

import numpy as np

import bays
import works_ay as W
from deposits_ay import SPRING
from lite.mesh import Mesh
from stock import CODEX, BRONZE, PAVE, TRIM, WHITE, slab, sweep


def volume(m, g, at, thick=.078, depth=.23, height=.31, lean=0., yaw=0., pages=False):
    """One damaged binding, foot centred on at. Tilt towards +X before yaw.
    A quarter turn lays it flat, projecting from at out to +height in X.
    One row of AyCodex supplies the boards, joints and fore-edge.
    """
    w, d, h = thick/2, depth/2, height
    c, s = math.cos(lean), math.sin(lean)
    u, v = math.cos(yaw), math.sin(yaw)
    sign = -1 if pages else 1
    # Rotate the bound edge to the back on reversed books. Both orientations
    # share the same bearing at any angle between upright and flat.
    T = np.array([[u*c, v*c, -s], [-v, u, 0], [u*s, v*s, c]])
    a = np.array([[-w,-d,0], [w,-d,0], [w,d,0], [0,d+.012,0], [-w,d,0]])
    p = np.vstack((a, a+[0,0,h]))*[sign,sign,1] @ T + at
    p[:,2] += abs(w*s)
    row=g.integers(4)
    cover=2+g.integers(2)
    hue=np.array(((1.,.84,.62),(.49,.8,.93),(1.,.5,.34),(.55,.84,.56),
                  (.74,.59,.62),(1.,.92,.81))[g.integers(6)])*g.uniform(.87,1.19)
    paper=np.array((1.,.92,.74))*g.uniform(.82,1.23)
    faces,maps,tones=[],[],[]
    def panel(ids,col,tint,left=.022,right=.978):
        faces.append(p[list(ids)])
        maps.append([((col+u)/4,(row+v)/4) for u,v in
                     ((left,.022),(right,.022),(right,.978),(left,.978))])
        tones.append(tint)
    panel((2,3,8,7),0,hue,.022,.5)
    panel((3,4,9,8),0,hue,.5,.978)
    panel((0,1,6,5),1,paper)
    panel((5,6,7,9),1,paper)
    panel((4,2,1,0),1,.68*paper)
    panel((7,8,9,9),0,hue)
    panel((4,3,2,2),0,.69*hue)
    for i,j in ((1,2),(4,0)):
        panel((i,j,j+5,i+5),cover,hue)
    # Shallow raised cords. The small return keeps the ridge from looking
    # painted on, especially where the spine is turned into the aisle.
    if g.random()<.52:
        for z in (.128,.85):
            for k in (2,3):
                a,b=p[k:k+2]+T[1]*sign*.0014
                t=T[2]*h
                faces.append([a+t*z,b+t*z,b+t*(z+.025),a+t*(z+.025)])
                maps.append(((.336,.07),(.365,.07),(.365,.077),(.336,.077)))
                tones.append((1.,.71,.31))
    ix = [0,1,2,0,2,3]
    m.tris(CODEX,np.asarray(faces)[:,ix],np.asarray(maps)[:,ix],np.repeat(np.asarray(tones)[:,None,:],6,1))
    return m


def _roll(m,g,x,z,r,depth):
    """A wound sheet seen end on. Its ragged lip curls into a dark bore."""
    a = np.linspace(0.,math.tau,15)+g.uniform(0.,math.tau)
    cs,sn = np.cos(a),np.sin(a)
    out = g.uniform(.78,1.06)*depth
    torn = g.uniform(-.004,.004,len(a))
    torn[-1]=torn[0]
    edge = out+torn
    # The last folded turn stops a little inside the bore.
    # The inside turn is eccentric. Ease the sheet inside the lip at the seam.
    bore=.53+.098*np.sin(a)+.033*np.cos(2*a)
    rings = np.stack([np.ones_like(a),np.ones_like(a),bore,bore*.79])*r
    y = np.array([np.full_like(a,.04),edge,edge-.008,edge-.09])
    P = np.stack((x+rings*cs,y,z+rings*sn),2)
    UV = np.stack(np.broadcast_arrays(a*r/4, np.array([0.,.09,.1,.13])[:,None]),2)
    col = np.array([1.,g.uniform(.66,.88),g.uniform(.34,.55)])*g.uniform(.52,1.)
    tones = np.array([.36,1.,.68,.094])[:,None,None]*col
    tones = tones*(.87+.13*np.cos(a*3))[None,:,None]
    m.grid(WHITE,P,UV,np.broadcast_to(tones,P.shape),smooth=True,back=True)
    m.poly(WHITE,P[-1,-2::-1],col=.045)
    # Trace the exposed turn of the sheet across the lip. The last turn
    # disappears under the first instead of closing in a concentric ring.
    t=np.linspace(.05,.97,len(a))
    q=P[1]+(P[2]-P[1])*t[:,None]
    q[:,1]+=.0029
    v=.0027*np.stack([cs,0*cs,sn],1)
    fold=np.stack([q-v,q+v])
    m.grid(WHITE,fold,UV[1:3],col=.084,back=True)


def _tablet(m,g,x,z,w,depth):
    """Thumb-smoothed clay, impressed with a branching reed."""
    h = g.uniform(.26,.37)
    y = g.uniform(.59,.86)*depth
    c = np.array([.95,.39,.18])*g.uniform(.56,1.)
    corners = np.array([[1,0],[-1,0],[-1,1],[1,1]])
    P = []
    for d,s in ((-.14,.94),(-.026,1.),(0.,.86)):
        P.append([(x+i*w*s/2,y+d,z+h*(.5+(j-.5)*s)) for i,j in corners])
    for k in range(2):
        for i in range(4):
            a,b = i-1,i
            m.quad(WHITE,P[k][a],P[k][b],P[k+1][b],P[k+1][a],col=c*(.72+.2*k))
    m.quad(WHITE,*P[2],col=c)
    # Seal and short columns of impressions vary with the tablet.
    marks=g.integers(2,5)
    slope=g.uniform(-.16,.16)
    for i in range(marks):
        for s in (-1,1):
            if i and g.random()<.21:
                continue
            v = z+h*(.14+.57*i/marks)+slope*w*s*.18
            bays.toward(m,WHITE,[(x,y+.002,v),(x+s*w*.29,y+.002,v+h*.20),
                               (x+s*w*.09,y+.018,v+h*.13)],(x,2,z+h),c*1.25)
            bays.toward(m,WHITE,[(x,y+.002,v),(x+s*w*.29,y+.002,v+h*.20),
                               (x+s*w*.115,y+.002,v+h*.04)],(x,2,z+h),c*.39)


def _stock(m,g,layer,left,right,z,depth,full):
    x = left
    if layer=="rolls":
        # Rows sit in the hollows of those below, never over an empty slot.
        step = .185
        n = int((right-left)/step)
        count = min(n,round(n*full*g.uniform(.85,1.25)))
        x += g.uniform(0.,right-left-count*step)
        for j in range(count):
            _roll(m,g,x+(j+.5)*step,z+.09,.091,depth)
            if j and g.random()<.82:
                _roll(m,g,x+j*step,z+.244,.09,depth)
        return
    while x < right-.085:
        if g.random()>full:
            x+=g.uniform(.12,.31)
        elif layer=="clay":
            w = g.uniform(.20,.32)
            if x+w>right:
                break
            _tablet(m,g,x+w/2,z,w,depth)
            x+=w+.014
        elif g.random()<.17 and x+.36<right:
            for j in range(g.integers(2,5)):
                volume(m,g,(x+.023,g.uniform(.19,.28),z+.08*j),.08,.237,g.uniform(.265,.308),
                       math.pi/2,g.uniform(-.047,.047),g.random()<.45)
            x+=.36
        else:
            thick,h = g.uniform(.063,.112),g.uniform(.247,.371)
            tilt = g.uniform(.16,.62) if g.random()<.18 else g.uniform(-.032,.035)
            span = thick+abs(math.sin(tilt))*h+.017
            if x+span>right:
                break
            volume(m,g,(x+thick/2,g.uniform(.20,.29),z),thick,g.uniform(.19,.255),h,
                   tilt,g.uniform(-.028,.028),g.random()<.29)
            x+=span+.004


def press(width,layer,seed,full=.91,broken=False,clear=None,depth=.46,rows=4):
    """A stack with its back against the wall. Leave one whole course dry
    for titled books, or lose the middle shelves into a drift of bindings.
    """
    m = Mesh()
    g = bays.rng(f"press-{seed}-{layer}")
    b = width/2
    for s in (-1,1):
        x = s*(b-.057)
        slab(m,TRIM,x-.055,.012,x+.055,depth-.056,.02,.23+.45*rows,.012,row=bays.band("flutes"))
        bays.spun(m,(x,depth-.05,0),bays.shaft(.23+.45*rows,.066),6,0,math.pi)
    for i in range(rows+1):
        z = .19+.45*i
        if broken and i in (1,2):
            continue
        slab(m,TRIM,.117-b,.01,b-.117,depth,z-(.19 if i==0 else .072),z,.009,
             .96,True,bays.band("knots" if i in (0,rows) else "mould"))
        if i!=rows and i!=clear and not (broken and i==0):
            _stock(m,g,layer,.124-b,b-.124,z,depth,full)
    m.solid((0,depth/2,.1+.225*rows),(width,depth,.2+.45*rows))
    if broken:
        # Split shelf stone gripped at one end, split across the centre above the spill.
        for s in (-1,1):
            x = s*(b-.07)
            m.beam(TRIM,(x,.24,1.077),(x*.31,.246,.841),.405,.068,uvrow=bays.band("mould"),ends=True)
        for x in np.arange(.303-b,b-.268,.343):
            start = g.uniform(.207,.241)
            for j in range(2):
                y = start+j*.42
                for k in range(g.integers(2,8-j*3)):
                    turn=g.uniform(-.19,.19)
                    foot=(x-.141*math.cos(turn),y-.141*math.sin(turn),.077*k+(.19 if not j else 0))
                    volume(m,g,foot,.077,.222,.282,math.pi/2,turn,g.random()<.42)
        m.solid((0,.52,.13),(width-.18,.49,.26))
    return m


def lectern(w=.82,d=.625,h=1.04):
    """A level reading desk, clasped by two bronze sprays."""
    import bloom_ay as B
    m = Mesh()
    slab(m,TRIM,-w*.42,-d*.42,w*.42,d*.42,0,.12,.025,row=bays.band("knots"))
    bays.spun(m,(0,0,.12),[(.245,0,"plain"),(.19,.079,"mould"),(.095,.27,"flutes"),
                          (.118,h-.46,"flutes"),(.253,h-.24,"wells")],12)
    for i in range(10):
        a = i*math.pi/5
        f = np.array([math.cos(a),math.sin(a),0])
        B.folio(m,.098*f+(0,0,h-.35),.26*f+(0,0,h-.093),f,.061,.047,.018)
    slab(m,TRIM,-w/2,-d/2,w/2,d/2,h-.12,h,.021,under=True,row=bays.band("script"))
    for s in (-1,1):
        B.bead(m,[(s*w*.29,0,.08),(s*w*.28,0,.22),(s*w*.175,0,.54),
                  (s*w*.33,0,.83),(s*w*.45,0,h-.09)],.026,BRONZE.mat)
        B.folio(m,(s*w*.17,0,.55),(s*w*.39,0,.86),(0,1,0),.049,.027,.025,BRONZE.mat)
        W.crystal(m,(s*w*.42,-.224,h-.02),.165,.047)
    m.solid((0,0,h/2),(w*.8,d*.81,h))
    m.solid((0,0,h-.06),(w,d,.12))
    return m


def wall(width=3.,high=3.6,seed=0):
    """A solid wall for the ends of the side aisles, front along +Y."""
    import bloom_ay as B
    m = Mesh()
    slab(m,WHITE,0,-.22,width,0,-.12,high,.012,.91)
    m.solid((width/2,-.105,high/2),(width,.21,high))
    bays.run(m,bays.PLINTH,0,width,0,bays.band("mould"))
    bays.run(m,[(0.,0),(.04,.03),(.04,.37),(.14,.42),(.18,.56)],
             0,width,high-.56,bays.band("script"))
    # Carve a flowering branch into the arch above the furniture.
    for i in range(-3,4):
        a = i*.37
        B.folio(m,(width*.5,0,2.31),(width*(.5+.375*math.sin(a)),.012,2.38+.682*math.cos(a)),
                (0,1,0),width*.049,.072,.02,n=5)
    arch = Mesh()
    B.lancet(arch,width*.86,2.94,.029,r=.059)
    m.add(arch,(width/2,0,0))
    return m


def gateway(width=2.8):
    """A stone tympanum over a lateral exit, visible from either aisle."""
    import bloom_ay as B
    m = Mesh()
    slab(m,WHITE,0,-.065,width,.065,0.,1.51,.009,under=True)
    m.solid((width/2,0,.75),(width,.13,1.5))
    for s in (-1,1):
        for i in range(-3,4):
            a = i*.356
            B.folio(m,(width*.5,s*.07,-.082),(width*(.5+.32*math.sin(a)),s*.068,.66*math.cos(a)),
                    (0,s,0),.094,.037,.015,n=5)
    return m


def flight(length,drop,radius,seed):
    """Flat flags and nosed treads have exactly the same bearing at each seam."""
    m = Mesh()
    g = bays.rng(f"riser-{seed}")
    n = max(1,round(drop/.15) if drop else round(length/.65))
    pitch = length/n
    for i in range(n):
        y,z = pitch*i,-drop*(i+1)/n
        x = g.uniform(-.4,.4)
        for lo,hi in ((-radius,x),(x,radius)):
            slab(m,WHITE,lo,y,hi,y+pitch,z-.26,z,.017,g.uniform(.57,.78))
        m.solid((0,y+pitch/2,z-.13),(2*radius,pitch,.26))
        if not drop:
            for s in (-1,1):
                a = np.linspace(0.,math.pi,8)
                path = np.column_stack((s*(.63+.073*np.sin(a)),y+pitch*a/math.pi,z+0*a-.007))
                import bloom_ay as B
                B.bead(m,path,.014,BRONZE.mat,normal=(0,0,1))
    return m


def vault(length,drop,radius,stone=WHITE):
    """Continue a fan vault along a descending flight, including both ribs
    and web. Shear each vertex from its station, so adjacent mouths coincide.
    """
    import bloom_ay as B
    fan = B.vault(2*radius,length,1.4,stone)
    m = Mesh()
    for k,(p,u,c,_) in fan.merged().items():
        p[...,1]+=length/2
        p[...,2]+=SPRING-drop*p[...,1]/length
        m.tris(k,p,u,c)
    n = max(1,round(drop/.28))
    for i in range(n):
        m.solid((0,length*(i+.5)/n,SPRING+1.41-drop*(i+.5)/n),(radius*2,length/n,.26))
    return m


def cheek(length,drop,side,radius):
    """The outer wall remains continuous, even where a shelf has failed."""
    m = Mesh()
    x = side*radius
    for z,h,t in ((-.28,2.4,.64),(2.12,1.16,.93)):
        bays.toward(m,WHITE,[(x,0,z),(x,length,z-drop),(x,length,z+h-drop),(x,0,z+h)],(0,0,0),t)
    # Moulded impost under the web. The wall above is visible between ribs.
    path = [(x,0,2.08),(x,length,2.08-drop)]
    sweep(m,TRIM,path,[(-.13,-.068),(.065,-.068),(.086,.055),(-.13,.055)],
          row=bays.band("knots"),caps=(True,True))
    n=max(1,round(drop/.28))
    for i in range(n):
        m.solid((x+side*.08,length*(i+.5)/n,1.35-drop*(i+.5)/n),(.18,length/n,3.14))
    return m


def _curve(m,length,bend):
    """Carry the two radial end planes and collision around a turn."""
    radius=length/bend
    def warp(p):
        a=p[...,1]/radius
        r=radius+p[...,0]
        return np.stack((r*np.cos(a)-radius,r*np.sin(a),p[...,2]),-1)
    out=Mesh()
    for mat,(p,u,c,_) in m.merged().items():
        out.tris(mat,warp(p),u,c)
    corners=np.array(np.meshgrid(*[[-.5,.5]]*3)).reshape(3,-1).T
    for x,y,z,w,d,h,_ in m.boxes:
        out.hull(warp(corners*[w,d,h]+[x,y,z]))
    return out


def members(length=2.8,drop=0.,layer="books",seed=0,fork=0,radius=1.4,bend=0.,
            fullness=(.94,.67),failed=(),clear=None):
    """Straight, forked or turning. +1 opens right. Left then right fullness.
    On turns, the next origin is R*(cos(bend)-1), R*sin(bend), -drop,
    with yaw bend and R = length / bend. Use straight landings for pickups.
    """
    if fork and (bend or drop):
        raise ValueError("a branch needs a level landing")
    if bend and (abs(length/bend)<radius*2 or clear):
        raise ValueError("tight bend or goods on curved shelving")
    pieces={"Flight":flight(length,drop,radius,seed),"Fan":vault(length,drop,radius)}
    for s,key,f in zip((-1,1),("L","R"),fullness):
        if s==fork:
            continue
        pieces[key+"Wall"]=cheek(length,drop,s,radius)
        n = 2 if drop or bend else 1
        for j in range(n):
            # Each short press hangs from the upper tread, so it neither
            # disappears into the stairs nor projects above the vault.
            y = (j+.5)*length/n
            z = -drop*j/n
            trays = 3 if drop else 4
            bank=press(length/n-.115,layer,seed*11+s+3*j,f,s in failed,
                       clear.get(s) if clear else None,rows=trays)
            piece=Mesh().add(bank,(s*radius,y,z),s*math.pi/2)
            if drop:
                a,b=j*length/n,(j+1)*length/n
                lo,hi=sorted([s*radius,s*(radius-.398)])
                slab(piece,TRIM,lo,a,hi,b,z-drop/n-.1,z+.015,.008,row=bays.band("flutes"))
                piece.solid(((lo+hi)/2,y,z-drop/(2*n)),(hi-lo,b-a,drop/n+.04))
            if piece.count>5500:
                # Keep the stone and collision together, partition the rolled
                # paper into batches with the same local origin.
                for mat,parts in list(piece.parts.items()):
                    if mat!=WHITE:
                        continue
                    batch=Mesh()
                    for i,part in enumerate(parts):
                        if batch.count+len(part[0])>5100:
                            pieces[f"{key}Sheets{j}p{i}"]=batch
                            batch=Mesh()
                        batch.parts.setdefault(mat,[]).append(part)
                    piece.parts[mat]=batch.parts.get(mat,[])
            pieces[key+"Press"+str(j)]=piece
    return {key:_curve(m,length,bend) for key,m in pieces.items()} if bend else pieces


def cabinet(width,seed):
    """A reader's freestanding press, origin under the dry board."""
    return Mesh().add(press(width,"books",seed,.95,clear=1),(0.,-.23,0.))


def bracket():
    """Join the projecting crystal cups to the wall between the niches."""
    m = Mesh()
    slab(m,TRIM,-.077,-.414,.077,.042,-.122,.111,.016,under=True,row=bays.band("knots"))
    return m


def reed_panel():
    """A bronze reed with branches in pairs, chased into the end niche of the library."""
    import bloom_ay as B
    m=Mesh()
    t=np.linspace(0.,1.,15)
    for hand in (-1,1):
        path=np.stack([hand*(.046+.27*(1.-t)**5),.045+.009*t,.36+1.98*t],1)
        B.bead(m,path,.043,BRONZE.mat,n=6)
        for j in range(4):
            base=np.array([.04*hand,.044,.53+.32*j])
            tip=np.array([(1.08-.049*j*j)*hand,.049,1.44+.293*j])
            p=base+np.stack([(tip[0]-base[0])*np.sin(t*math.pi/2)**1.6,.02*t,(tip[2]-base[2])*t],1)
            B.bead(m,p,.029,BRONZE.mat,n=6,taper=1.-.66*t)
            for n in (6,9):
                at=p[n]
                B.folio(m,at,at+[.31*hand,.012,.041],(0,1,0),.07,.048,.022,WHITE,n=6)
            B.folio(m,p[10],tip+[0,0,.15],(0,1,0),.084,.037,.026,BRONZE.mat,n=6)
    return m
