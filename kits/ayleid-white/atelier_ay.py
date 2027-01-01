"""Fittings for the stone worker's rooms and his burial chamber at Aransel."""
from math import pi, tau, sin, cos

import numpy as np

import bays
import bloom_ay as B
import court_ay as C
import works_ay as W
from lite import craft
from lite.mesh import Mesh
from processional_ay import _chips
from stock import BRONZE, CLOTH, SILVER, TRIM, WHITE, WORN, slab

UP = (0, 0, 1)
FRONT = (0, 1, 0)
M = BRONZE.mat


def pendant(drop):
    """Six hooked bronze leaves cradle a cluster of crystal below a ceiling rose."""
    m = Mesh()
    bays.spun(m, (0,0,0), [(.015,0,WHITE),(.10,.09,WHITE),(.23,.18,"mould"),
              (.20,.25,"script"),(.14,.26,WHITE)], 20)
    W.crystal(m,(0,0,.18),.64,.147)
    bays.spun(m,(0,0,drop),[(.04,-.35,WHITE),(.18,-.15,"mould"),(.38,-.09,"wells"),
              (.56,.01,"mould"),(.55,.28,WHITE)],20)
    for a in np.arange(6)*tau/6:
        v = np.array([cos(a),sin(a),0])
        W.crystal(m,v*.12+[0,0,.21],.30+.06*cos(3*a),.073,v[:2]*.34)
        B.folio(m,v*.04+[0,0,.04],v*.27+[0,0,.53],v,.088,.092,.035,M,1.6)
        B.folio(m,v*.083+[0,0,drop-.26],v*.81+[0,0,drop],v+[0,0,-1],.17,.09,0,WHITE,1.)
        if cos(3*a) > 0:
            path = [v*q+[0,0,z] for q,z in ((.18,.21),(.33,.43),(.34,.56),(.28,.74),
                    (.10,1.04),(.05,1.16),(.07,drop-.28))]
            B.bead(m,path,.023,M,normal=np.cross(v,UP),tone=1.5)
    for z in (1.05,1.14,drop-.34):
        C._cuff(m,(0,0,z),.068,10)
    return m


def surround():
    m = Mesh()
    B.lancet(m,1.7,3.24,.025,.34,.095)
    for q in (-1,1):
        for j in range(3):
            x = q*(.86+.13*j)
            B.folio(m,(q*.91,.07,2.26),(x,.02,3.19+.28*j),
                    FRONT,.106,.12,.02,WHITE,.96,6)
        B.folio(m,(q*.86,.08,2.56),(q*.18,.035,3.76),FRONT,.12,.14,.02)
        B.bead(m,[(q*.93,.175,.32),(q*.93,.175,2.46)],.017,M,tone=1.6)
    return m


def vise():
    """A jaw on each end, screw adjusters, and the silver cradle bolted to the back edge."""
    m = Mesh()
    slab(m,WHITE,-1.28,-.49,1.28,.49,.697,.79,.031,under=True)
    for q in (-1,1):
        x = q*1.265
        for j in range(-2,3):
            B.folio(m,(q*.858,.19,.12),(q*.858+.198*j,.39,.78),FRONT,.082,.064,.02)
        for f in (-1,1):
            B.bead(m,[(-1.27,.503*f,.81),(1.27,.503*f,.81)],.014,M,tone=1.6)
        # A static screw and spindle on the end face, outboard of the tool surface.
        craft.member(m,(x,0,.70),(x,0,.994),.078,.36,BRONZE,"strap",arris=.01)
        craft.member(m,(x,0,.794),(q*1.51,0,.794),.069,.07,SILVER,"bar",arris=.008)
        craft.member(m,(q*1.47,-.06,.60),(q*1.47,.06,.98),.027,.027,BRONZE,"bar",arris=.005)
        for a in (0,.12,.24):
            C._cuff(m,(q*.94,-.466,1.04+a),.034,9)
        C._silver(m,(q*.94,-.466,0),[(.077,.89,.67),(.04,.99,1.),(.032,1.35,.8),
                  (.056,1.39,.76),(.015,1.44,1.),(.001,1.44,.55)])
    for z in (1.04,1.28):
        craft.member(m,(-.94,-.47,z),(.94,-.47,z),.031,.032,SILVER,"strap",arris=.005)
    for x in np.linspace(-.83,.83,12):
        B.bead(m,[(x,-.47,1.04),(x,-.49,1.1),(x,-.50,1.23),(x,-.47,1.28)],.012,M,tone=1.6,n=5)
    return m


def drawers(side):
    """Rows of labelled stone drawers, some pulled out. Leave the goods shelf clear."""
    m = Mesh()
    g = bays.rng("boxes"+str(side))
    for q in (-1,1):
        x = q*.83
        bays.spun(m,(x,.50,.15),[(.102,0,WHITE),(.076,.11,"mould"),(.05,.25,"mould"),
            (.063,1.6,"flutes"),(.117,1.78,"wells")],9)
        for j in (-1,0,1):
            B.folio(m,(x,.56,1.52),(x+.12*j,.58,1.93),FRONT,.052,.042,.0,M,1.5,5)
    for row,z in enumerate((.16,1.03,1.465)):
        for i in range(3):
            x = .494*(i-1)
            if row == 2 and i == side:
                continue
            y = g.uniform(.391,.47) + (.112 if i == side else 0)
            slab(m,WORN,x-.238,.045,x+.238,y,z,z+.353,.03,g.uniform(.57,.99))
            slab(m,TRIM,x-.228,y-.02,x+.228,y+.024,z+.05,z+.301,.01,row=bays.band("script"))
            a = np.linspace(0,tau,11)
            B.bead(m,np.stack((x+.055*np.sin(a),y+.074-.022*np.cos(a),
                   z+.175+.062*np.cos(a)),1),.012,M,tone=1.8,n=5)
            craft.member(m,(x,y,z+.23),(x,y+.084,z+.23),.047,.04,BRONZE,"bar",arris=.004)
    return m


def hanging(seed):
    """The hunters tie canvas to the two piers above their sleeping pallets."""
    m = Mesh()
    x = np.linspace(-1,1,55)[None]
    t = np.linspace(0,1,17)[:,None]
    folds = np.sin(34*x+seed+1.7*t)+.39*np.cos(58*x+4*t)
    X = 1.42*x*(1-.12*np.sin(t*pi)**2)+.023*t*folds
    Y = .345+.092*folds+.14*np.sin(t*pi)*(1-x*x)
    Z = 3.57-.54*(1-x*x)-t*(1.66+.39*x+.23*np.sin(3*x+seed))+.033*folds*t
    uv = np.stack(np.broadcast_arrays(.5+.42*x,.763-.255*t),2)
    m.grid(CLOTH,np.stack((X,Y,Z),2),uv,.87+.12*folds)
    B.bead(m,np.stack((X[0],Y[0],Z[0]),1),.021,M,n=5)
    for q in (-1,1):
        B.bead(m,[(q*1.39,.13,3.53),(q*1.42,.36,3.57),(q*1.42,Y[0,0 if q<0 else -1],3.57)],.033,M)
    return m


def chips(seed):
    m = Mesh()
    g = bays.rng('cut'+str(seed))
    for i in range(96):
        x,y = np.clip(g.normal(size=2),-2,2)*(.36,.24)
        r = .009+.102*g.random()**5
        _chips(m,g,np.array([x,y,.001]),(r,.65*r,.79*r),g.uniform(.59,.92),6)
    return m


def sarcophagus(old):
    """Retain the fallen halves and footing, excavate the stone below the rim."""
    m = Mesh()
    m.boxes, m.hulls = old.boxes.copy(), old.hulls.copy()
    for mat,rows in old.parts.items():
        for p,uv,c,n in rows:
            # Keep only low pieces, including breakage on the flags.
            keep = p[:,:,2].max(1) < .60
            if keep.any():
                m.tris(mat,p[keep],uv[keep],c[keep],n[keep])
    for q in (-1,1):
        y = .51*q
        x = 1.18*q
        slab(m,WHITE,-1.25,y-.065,1.25,y+.065,.199,.95,.019)
        slab(m,WHITE,x-.07,-.445,x+.07,.445,.199,.95,.019)
        for z,d,h,row in ((.213,.11,.09,'mould'),(.818,.107,.117,'script')):
            slab(m,TRIM,-1.28,y-d,1.28,y+d,z,z+h,.014,row=bays.band(row))
            slab(m,TRIM,x-d,-.41,x+d,.41,z,z+h,.014,row=bays.band(row))
        for j in range(-3,4):
            for f in (-1,1):
                B.folio(m,(j*.34,.59*q,.28),(j*.34+.155*f,.58*q,.832),
                        (0,q,0),.079,.052,.035,WHITE,1.,5)
            B.folio(m,(j*.34,.59*q,.26),(j*.34,.628*q,.71),
                    (0,q,0),.073,.077,0,M,1.6,5)
    slab(m,WORN,-1.11,-.447,1.11,.447,.2,.24,.005,.36)
    return m


def lockplate():
    m = Mesh()
    for q in (-1,1):
        for z in (.122,.484):
            B.bead(m,[(-.58,q*.313,z),(.58,q*.313,z)],.016,M,tone=1.6)
        for x in (-.43,.43):
            for j in (-1,0,1):
                B.folio(m,(x,q*.323,.092),(x+.109*j,q*.328,.51),(0,q,0),
                        .046,.041,.008,WHITE,.97,6)
            craft.member(m,(x,0,.72),(x,q*.24,.72),.063,.034,BRONZE,"strap",arris=.005)
            craft.member(m,(x,q*.24,.72),(x,q*.35,.58),.061,.034,BRONZE,"strap",arris=.005)
    for j in range(14):
        a = j*tau/14
        B.folio(m,(0,.348,.354),(.235*cos(a),.312,.36+.23*sin(a)),FRONT,.041,.042,
                .022,M if j%2 else WHITE,1.4,6)
    # Three knuckles on a transverse hinge, the middle one belonging
    # to the drop plate. The draw ring bears on a second bronze eye.
    craft.member(m,(0,.379,.328),(0,.379,.552),.098,.051,SILVER,"strap",arris=.012)
    craft.member(m,(0,.235,.588),(0,.394,.588),.128,.049,SILVER,"strap",arris=.009)
    for x0,x1 in ((-.079,-.037),(-.033,.033),(.037,.079)):
        craft.turned(m,(x0,.411,.56),(1,0,0),[(0.,.022),(.004,.029),
                   (x1-x0-.004,.029),(x1-x0,.022)],BRONZE,"bar",sides=12)
    craft.pin(m,(-.082,.411,.56),(.082,.411,.56),.012,SILVER,"worn")
    for z in (.49,.452,.348):
        craft.pin(m,(0,.377,z),(0,.408,z),.008,BRONZE,"bar",heads=(False,True))
    # The staple bends back into the plate on either side of the grip.
    t=np.linspace(0.,pi,13)
    B.bead(m,np.stack([0*t,.393+.079*np.sin(t),.409+.041*np.cos(t)],1),
           .012,M,normal=(1,0,0),tone=1.49,n=8)
    a = np.linspace(0,tau,29)
    B.bead(m,np.stack((.082*np.sin(a),.469-.031*np.cos(a),.343+.087*np.cos(a)),1),
           .014,M,tone=1.61,taper=1.-.22*np.cos(a),n=8)
    return m


def veil():
    m = Mesh()
    for q in (-1,1):
        for j in range(3):
            p = [(q*.05,.117,2.49),(q*(.14+.021*j),.157,2.36),
                 (q*(.155+.02*j),.149,2.18),(q*(.21+.04*j),.174,2.04),
                 (q*(.24+.06*j),.182,1.84),(q*(.23+.056*j),.214,1.56),
                 (q*.20,.36,1.25)]
            B.bead(m,p,.034,WHITE,taper=[.27,.86,1.,1.43,1.62,1.13,.35],n=7)
        for j in range(4):
            x = q*(.056+.094*j)
            B.bead(m,[(x,.305-.34*abs(x),.32),(.93*x,.29-.29*abs(x),.63),
                    (.8*x,.236-.15*abs(x),1.),(.39*x,.28,1.26)],.041,WHITE,n=6)
        B.folio(m,(q*.21,.33,1.275),(q*.044,.45,1.18),FRONT,.052,.046,0,M,1.3,5)
    for j in range(3):
        x = np.linspace(-1,1,11)
        B.bead(m,np.stack((x*.213,.25-.065*x*x,1.68+j*.083+.2*x*x),1),
               .021 if j else .014,WHITE if j else M,tone=1.15,n=5)
    return m


def dress(h):
    for i,(key,x,y,z,t) in enumerate(h.refs.copy()):
        if y >= 26 or x >= 23.4:
            if key.startswith('AyFloorSlab') and (y>=30 or x>=27):
                seed = int(key[-1])+62
                name = f"AyCutFloor{seed}"
                if name not in h.PIECES:
                    h.PIECES[name] = W.choir_paving(seed)
                h.refs[i] = name,x,y,z,0.
            if key == 'AyBearer':
                h.put("AyBearerVeil",veil,x,y,z,t)
            if key == 'AyTombOpen':
                name = "AyCarvedTomb"
                if name not in h.PIECES:
                    h.PIECES[name] = sarcophagus(h.PIECES[key])
                h.refs[i] = name,x,y,z,t
                next(r for r in h.things if r['id']=='tomb')['key'] = name
    fixed = {"AyCoffer":"AyChestLock","AyBearer":"AyBearerVeil",
             "AyTable26":"AyRodVice","AyCabinet":"AyRodDrawers"}
    for t in h.things:
        if t['key'] in fixed and (t['at'][0]>=23.4 or t['at'][1]>=26):
            t.setdefault("fittings",[]).append(fixed[t["key"]])
    h.put("AyChestLock",lockplate,30.5,18.6,-1.5,pi/2)
    h.put("AyRodVice",vise,6,32.2,0,pi)
    for x in (3.08,8.91):
        h.put("AyRodDrawers",lambda:drawers(1),x,34.1,0,pi)
    for seed,x,a in ((0,1.5,-pi/2),(1,10.5,pi/2)):
        h.put(f"AyHuntersCanvas{seed}",lambda:hanging(seed),x,30,0,a)
    for x,y,z,t in [(6,34.5,0,pi),(1.5,33,0,-pi/2),
                    (27,19.5,-1.5,pi),(30,19.5,-1.5,pi),
                    (31.5,18,-1.5,pi/2),(31.5,15,-1.5,pi/2),
                    (31.5,12,-1.5,pi/2),(27,10.5,-1.5,0)]:
        h.put("AyCarvedSurround",surround,x,y,z,t)
    h.put("AyWorkshopFiligree",lambda:B.tree(2.27,4.05),6,34.25,.36,pi)
    for i,(x,y,z) in enumerate([(4.52,31.41,0),(6.54,33.42,0),(9.48,33.03,0),
                                (26.94,15.14,-1.5),(28.91,16.52,-1.5),(29.48,18.88,-1.5)]):
        h.put(f"AyOffcuts{i%3}",lambda:chips(i%3),x,y,z,i*.7)
    h.put("AyWestInlay",lambda:C.inlay(2.29,.67,6),28.2,15,-1.5)
    h.put("AyShopInlay",lambda:C.inlay(1.77,.27,6),6,30.82)
    for i,(x,y,a,d) in enumerate(((9.02,34.19,pi,2.08),(10.18,32.91,pi/2,2.59),
                                  (27.,16.19,pi,1.44),(24.73,12.64,pi/2,2.07))):
        h.put(f"AyRootVeil{i}",lambda:B.hanging(i,1.91,d),x,y,4.53,a)
    for name,x,y,z,power in [('Bench',6,32.1,2.30,144),('Tomb',28.4,15,1.26,150)]:
        h.put("Ay"+name+"Pendant",lambda:pendant(4.5-z),x,y,z)
        h.light((x-.07,y-.07,z-.15),(.89,.95,1.),power,7.5,"the suspended crystal above the "+name.lower())
    for l in h.lights:
        x,y,z = l['at']
        if y>=26 or x>=23.4:
            if l['fixture']=="the bearer's crystal":
                a = next(t for k,u,v,_,t in h.refs if k=='AyBearer' and abs(u-.41*sin(t)-x)<.01 and abs(v+.41*cos(t)-y)<.01)
                l.update(at=[x-.21*sin(a),y+.21*cos(a),z+.08],watts=11,colour=[.54,.79,1.])
            elif l['fixture']=="welkynd lamp":
                l.update(at=[x,y+(.25 if y<11 else -.25),z+.12],watts=29)
