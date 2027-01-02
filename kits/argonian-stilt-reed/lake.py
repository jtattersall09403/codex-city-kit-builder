"""The timber table. Local water at zero, floor sections at their walking plane."""
import math
import numpy as np

import frame
import weave
from stock import BARK, COAST, DARK, WOOD, Mesh, V, Z, craft, works
from lite import cover, grown


def trunk(top=5.4, foot=-3., r=.52, state="sound", seed=0, buttressed=False):
    """A standing tree with its roots in the mud, or a snapped length along +X."""
    if state not in ("sound", "wormed", "fallen") or not foot < 0 < top or r <= 0:
        raise ValueError((state, foot, top, r))
    m = Mesh()
    g = np.random.default_rng(seed)
    down = state == "fallen"
    # Irregular flutes widen into buttresses at the water. Borer galleries
    # depress the surface itself, keeping the shadow and the rim together.
    sides = 32
    # Concentrate rings around the wet flare and the binding instead of
    # splitting the buried part at the same interval as the visible bark.
    levels = np.unique(np.clip(np.r_[foot,-.53,-.18,.14,.47,.87,1.3,
                    np.linspace(1.78,top-.87,5),top-.64,top-.17,top],foot,top))
    a,t = np.meshgrid(np.linspace(0,math.tau,sides+1),(levels-foot)/(top-foot))
    z = foot+(top-foot)*t
    b = a+.052*np.sin(z*1.3+seed)
    ridge = np.cos(7*b+seed)*.075 + np.sin(13*b)*.04 + np.sin(21*b+.3*z)*.032
    root = np.exp(-((z-.12)/1.24)**2)
    radius = r*(1.14-.25*t+ridge+root*(.24+.18*np.cos(7*b+seed)))
    if buttressed and not down:
        # Each fin is continuous with the bark from the water to its
        # shoulder. Vary the twist, the high-water stain and the lengths
        # of the flutes independently of the dressed bearing.
        count = (6,5,7,6)[seed%4]
        phase = count*a+.74*seed+.48*np.sin(3*a+seed)
        # Roll a broad shoulder over each
        # projecting rib, pinching the hollow between neighbouring toes.
        flutes = (.5+.5*np.cos(phase))**.64
        height = 1.84+.36*np.sin(3*a+seed)+.21*np.cos(2*a-seed)
        knee = np.clip(1-(z+.17)/height,0.,1.)
        knee = knee*knee*(3-2*knee)*np.clip((z-foot)/1.8,0,1)
        reach = 1.55+.39*np.sin(2*a+seed)+.23*np.cos(3*a-2*seed)
        radius += r*knee*(reach*flutes-.43)
        # Twist the whole section, so no bark strip ends on a root.
        orient = a+knee*(.19*np.sin(2*a+seed)+.059*np.sin(phase)) + .12*np.sin(knee*4+seed)*knee
        stain = np.exp(-((z-.38-.26*np.sin(4*a+seed)-.18*np.cos(7*a))/.64)**2)
    bore = np.zeros_like(t)
    if state != "sound":
        for _ in range(25):
            u,v = g.integers(0,sides),g.integers(10,24)
            bore = np.maximum(bore,np.exp(-65*(1-np.cos(a-u*math.tau/sides))-((t*32-v)/.71)**2))
        radius *= 1-.39*bore
    if not down:
        # The bark is dressed to a round seat where the binding fits.
        blend = np.clip((top-z-.82)/.39,0,1)
        radius = radius*blend+r*.93*(1-blend)
    if down:
        z += (t**14-(1-t)**14)*(.28*np.sin(11*a)+.13*np.cos(19*a))
    angle = orient if buttressed and not down else a
    x,y = radius*np.cos(angle),radius*np.sin(angle)
    P = np.stack((z-foot,y,-x) if down else (x,y,z),-1)
    row = a/math.pi+.113*seed
    uv = np.stack((z/BARK.metres+.21*seed,row),-1)
    col = (1+ridge*2)*(1.17-.9*bore)*np.clip(.86+.22*z,.5,1.)
    colour = col[...,None]*(1-root[...,None]*np.array([.31,.04,.37]))
    if buttressed and not down:
        colour *= 1-stain[...,None]*np.array([.25,-.23,.56])
        colour *= 1-(knee*(1-flutes))[...,None]*.53
        colour += (flutes*stain*(.5+.5*np.sin(18*a+z*17)))[...,None]*np.array([.19,.21,.025])
    if buttressed and not down:
        # Split one ring into sectors. At the crotch neighbouring roots
        # share the radial seam all the way to the centre of the trunk.
        cut = int(np.argmin(abs(levels-1.30)))
        m.grid(BARK.mat,P[cut:],uv[cut:],colour[cut:])
        edges = np.rint(np.linspace(0,sides,count+1)).astype(int)
        hub = V(0,0,levels[cut])
        for i,(lo,hi) in enumerate(zip(edges,edges[1:])):
            rim = P[cut,lo:hi+1]
            cap = np.vstack([rim,(rim[-1]+hub)/2,hub,(rim[0]+hub)/2,rim[0]])
            n = len(cap)
            theta = (lo+hi)*math.pi/sides
            u = V(math.cos(theta),math.sin(theta),0)
            v = np.cross(Z,u)
            phi = (np.arange(n)-(hi-lo)/2)*math.tau/(n-1)
            reach = g.uniform(1.46,2.78)
            bend = g.uniform(-.62,.62)
            knee = g.uniform(-.14,.27)
            width = g.uniform(.41,.61)
            skin,tex,tone = [],[],[]
            for f in np.linspace(1,0,12):
                # Keep the outside facing the same way as the bark above.
                h = levels[cut]*(1-f)-.38*f**4
                C = u*r*(.68+(reach-.68)*f**1.46)+v*r*bend*np.sin(4*f)+Z*h
                lobe = 1+.09*np.cos(3*phi+6*f)+.08*np.sin(2*phi-5*f)
                size = r*width*(1-.43*f+.12*np.sin(7*f+i))*lobe
                q = C+size[:,None]*(1.14*np.cos(phi)[:,None]*u+.87*np.sin(phi)[:,None]*v)
                q[:,2] += (knee+.088*np.cos(phi))*math.sin(math.pi*f)
                mix = min(1.,f*2.75)
                mix = mix*mix*(3-2*mix)
                skin.append(q*mix+(cap-Z*(levels[cut]-h))*(1-mix))
                tex.append(np.stack([q[:,2]/BARK.metres+.21*seed,
                              (np.arange(n)+lo)*2/sides+.113*seed],-1))
                wet = np.exp(-((q[:,2]-.24+.17*np.cos(3*phi+seed))/.55)**2)
                c = (.83+.24*np.cos(phi)+.13*np.sin(phi*4+f*3))[:,None]
                tone.append(c*(1-wet[:,None]*np.array([.37,.03,.61])))
            tex[-1][:len(rim)] = uv[cut,lo:hi+1]
            tone[-1][:len(rim)] = colour[cut,lo:hi+1]
            skin.insert(0,skin[0]+Z*(foot+.38))
            tex.insert(0,tex[0]+np.array([(foot+.38)/BARK.metres,0]))
            tone.insert(0,tone[0]*.46)
            m.grid(BARK.mat,skin,tex,tone)
    else:
        m.grid(BARK.mat,P,uv,colour)
    for j in ((-1,) if buttressed and not down else (0,-1)):
        hub = P[j,:-1].mean(0)
        for p,q in zip(P[j],P[j,1:]):
            m.tris(WOOD.mat,[hub,p,q] if j else [hub,q,p],
                   [[0,WOOD.v("end",.5)],[.18,WOOD.v("end",.15)],[.18,WOOD.v("end",.85)]],.69)
    m.hull(P[[0,-1],:-1:4].reshape(-1,3)*( (1.,.94,.94) if down else (.94,.94,1.)))
    if not down:
        for i in range(0 if buttressed else 7):
            theta = (i*math.tau-seed)/7+g.uniform(-.1,.1)
            u = V(math.cos(theta),math.sin(theta),0)
            splay = g.uniform(.74,1.28)*(.86+.10*(seed%4))
            knee = g.uniform(.60,1.22)*(.71+.20*(seed%4))
            sweep = np.cross(Z,u)*g.uniform(-.28,.28)
            path = [u*r*d*(splay if d>1.2 else 1)+sweep*max(0,d-1)+Z*(h*knee if 0<h<1.5 else h) for d,h in ((.22,min(2.24,top*.9)),(.72,1.45),(1.04,1.09),(1.37,.62),(1.73,.32),(1.97,.13),(2.24,-.37),(2.6,foot))]
            grown.root(m,path,r*g.uniform(.28,.46),.055,BARK,row="bark",
                       moss=.95,sides=6,col=(.72,.85,.56),seed=seed+i)
            if (i+seed)%2==0:
                fork=[path[2]*.83,path[3],path[4]+np.cross(Z,u)*.17,
                      path[5]+np.cross(Z,u)*.36,path[6]+np.cross(Z,u)*.48]
                grown.root(m,fork,r*.19,.028,BARK,row="bark",moss=.9,seed=i+31,sides=4)
        # The five-sided distant wrap cuts inside a half-metre post.
        with weave.seen(True):
            weave.lash(m,(0,0,top-.39),Z,r*.93,n=4,rope=.028,per=20,sides=3,across=0)
    return m


def bay(span=4.8, depth=4.8, opening=None, seed=0, edges=""):
    """Tenoned bearers across the two ends. A hatch stays clear through the joists."""
    w,d = span/2,depth/2
    if opening:
        x,y,X,Y = opening
        if not (-w+.25 < x < X < w-.25 and -d+.25 < y < Y < d-.25):
            raise ValueError("opening crosses a bearer")
    m = frame.deck(span,depth,hole=opening,who=COAST,edges=edges,seed=seed)
    for j in (-1,1):
        v = j*(d-.13)
        craft.member(m,(-w,v,-.39),(w,v,-.39),.245,.39,WOOD,"beam1",seed=seed+j)
        m.solid((0,v,-.39),(span,.245,.39))
        for side in (-1,1):
            a,b = (side*(w-.18),v,-1.54),(side*(w-1.34),v,-.47)
            craft.member(m,a,b,.2,.22,WOOD,"beam0",seed=seed)
            for f in (.18,.87):
                x,y,z = np.array(a)*f+np.array(b)*(1-f)
                works.pole(m,(x,y-.13,z),(x,y+.13,z),.042,DARK,sides=8)
    return m


def narrow(front, w=4.2, depth=5.4, seed=0):
    """Five shopfronts on one stair and joist layout, with room for a rear bed."""
    from house import House, square, Win, Door
    if not 0 <= front < 5 or w < 4.2 or depth < 5.4:
        raise ValueError((front,w,depth))
    left = front in (0,2,4)
    door = 1.3 if left else w-1.3
    wins = [Win(0,w-door,wide=(.8,1.04,.94,1.12,.85)[front]),
            Win(2,w/2,1),Win(2,w/2,0)]
    if front in (1,4):
        wins.extend(Win(0,x,1,.76,1.12,.81) for x in (1.18,w-1.18))
    else:
        wins.append(Win(0,w/2+(.0,.0,-.26,.28,.0)[front],1,1.5+.09*front,1.06,.88))
    return House(COAST,square(w,depth),[Door(0,door),*wins],high=2.6,floors=2,
                 roof="tile",over=.18,pitch=(.76,1.19,.90,1.33,.82)[front],
                 wall="lime" if front in (1,2,4) else "plaster",seed=seed,
                 recessed=True,continuous=True,drawn=front in (1,3),up=(w/2-1.2,-.12,w/2-.15,1.94))


def tile_height(h,x,y):
    w,d = np.ptp(h.plan,axis=0)/2+h.over
    u = min(w-abs(x),d-abs(y))
    return h.high*h.floors+.06+h.pitch*u*(.38+.46*u/min(w,d))


def tiles(m,h,z,inside=False):
    """A flared hip on a rectangular plan. The two skins use the same rafter lines."""
    from stock import TILE
    w,d = np.ptp(h.plan,axis=0)/2+h.over
    r = min(w,d)
    peak = tile_height(h,0,0)
    loops = np.linspace(0,r,max(5,round(r/.24))+1)
    def corners(t):
        return [V(a*(w-t),b*(d-t),tile_height(h,w-t,d-t)) for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))]
    for k in range(4):
        def surface(u,t):
            points = corners(t)
            return (1-u)*points[k]+u*points[(k+1)%4]-Z*.08

        def normal(u,t):
            along = surface(1,t)-surface(0,t)
            n = np.cross(along,surface(u,t+.001)-surface(u,t))
            return n/np.linalg.norm(n)

        # sarking samples a new board at each corner. Supply a single
        # timber course per roof face so no UV sweeps across atlas rows.
        from dataclasses import replace
        grain = WOOD.rows[WOOD.pole[(h.seed+k)%len(WOOD.pole)]]
        stock = replace(WOOD,rows={**WOOD.rows,**dict.fromkeys(WOOD.pole,grain)})
        cover.sarking(m,surface,normal,stock,loops,seed=h.seed+k,col=.83)
        n = round((w if k%2==0 else d)*3)
        for i,(t,T) in enumerate(zip(loops,loops[1:])):
            a,b = corners(t)[k],corners(t)[(k+1)%4]
            c,e = corners(T)[k],corners(T)[(k+1)%4]
            for j in range(n):
                p,q = j/n,(j+1)/n
                A,B,C,D = a+(b-a)*p,a+(b-a)*q,c+(e-c)*q,c+(e-c)*p
                pale = h.roof=="striped" and j%2
                mat = "SrLime" if pale else TILE
                low = Z*(.09 if i==0 else .026)
                if not inside:
                    uv = [(v[k%2]*(-1 if k>1 else 1)/3,u/3) for v,u in ((A,t),(B,t),(C,T),(D,T))]
                    m.quad(mat,A,B,C-Z*.026,D-Z*.026,uv,.87+.04*((j+i)%4))
                    m.quad(mat,A-low,B-low,B,A,col=.68)
            for f in (0,.25,.5,.75):
                x,y = a+(b-a)*f,c+(e-c)*f
                if not f and not inside:
                    works.pole(m,x,y,.095,WOOD,sides=9,seed=i)
                craft.member(m,x-Z*.13,y-Z*.13,.105,.12,WOOD,"beam0",seed=i)
        a,b = corners(0)[k],corners(0)[(k+1)%4]
        craft.member(m,a-Z*.09,b-Z*.09,.14,.17,DARK,"beam1",seed=k)
        if not inside:
            c,e=corners(.34)[k],corners(.34)[(k+1)%4]
            for f in np.linspace(.045,.955,max(7,int(np.linalg.norm(b-a)/.39))):
                tip=a+(b-a)*f-Z*.15
                seat=c+(e-c)*f-Z*.16
                craft.member(m,tip+(tip-seat)*.25,seat,.109,.12,WOOD,"beam1",
                             seed=int(f*123)+k,arris=0,col=.8+.3*f)
    A,B = corners(r)[0],corners(r)[2]
    if np.linalg.norm(B-A)>.01:
        works.pole(m,A,B,.13,WOOD,sides=10)
    if not inside:
        for s in ((-1,1) if h.seed not in (84,86,88) else ()):
            p = (A+B)/2
            grown.root(m,[p+V(s*x,0,h_) for x,h_ in ((0,0),(.23,.07),(.4,.19),(.49,.4),(.45,.55),(.39,.58))],
                       .113,.022,WOOD,row="board2",seed=h.seed)
    return peak


def fan(width=2.6,seed=0):
    """Carved shell with two streams. Origin at the lower centre of its rail."""
    m = Mesh()
    craft.member(m,(-width/2,0,.18),(width/2,0,.18),.072,.39,WOOD,"board1",col=1.14,seed=seed)
    # Fan counts and dye distinguish the guilds even at a distance.
    count = (5,11,7,9,13)[seed%5]
    dye = ((1.4,1.3,.9),(.24,.51,1.3),(1.4,.41,.22),(.43,1.2,.49),(1.36,.91,.36))[seed%5]
    for a in np.linspace(-1.18,1.18,count):
        craft.member(m,(.09*math.sin(a),-.049,.015+.07*math.cos(a)),
                     (.44*math.sin(a),-.051,.02+.33*math.cos(a)),.081,.038,
                     WOOD,"board2",up=(0,-1,0),col=dye,taper=1.21)
    for s in (-1,1):
        for t in (0,.098):
            P = [V(s*x,-.055,.14+t-.071*math.cos((x-.32)*8)) for x in np.linspace(.32,width/2-.04,21)]
            grown.root(m,P,.045,.016,WOOD,row="board0",col=(.26,.91,1.11),seed=seed)
    return m


def jib(reach=3.2, high=3.8, drop=3., seed=0):
    """Braced lifting arm, out along X. Return line is belayed at the foot."""
    from stock import REED
    import riverside
    m = Mesh()
    for a,b,r in [((0,0,0),(0,0,high-.9),.18),((-.24,0,high-1.2),(reach+.15,0,high),.14),
                  ((0,0,.55),(reach*.68,0,high-.42),.114)]:
        works.pole(m,a,b,r,WOOD,sides=11,seed=seed)
    m.solid((0,0,(high-.9)/2),(.33,.33,high-.9))
    with weave.seen(True):
        for z in (.57,high-1.19):
            weave.lash(m,(0,0,z),Z,.181,n=5,rope=.017,per=15,sides=4,across=1)
    for side in (-1,1):
        foot=V(-.57,side*.23,.02)
        shoulder=V(0,side*.096,1.32)
        craft.member(m,foot,shoulder,.145,.16,DARK,"beam1",seed=seed)
        works.pole(m,(-.62,side*.23,.025),(.16,side*.23,.025),.08,WOOD,sides=8)
    works.pole(m,(-.01,-.25,1.28),(-.01,.25,1.28),.034,DARK,sides=7)
    m.add(riverside.pulley(.19,seed),(reach,0,high-.09))
    with weave.seen(True):
        weave.lash(m,(reach,0,high-.05),(1,0,.35),.139,n=4,rope=.015,per=13,across=1)
    p = V(reach,0,high-.48)
    line = [V(0,-.16,.6),V(.15,-.12,high-1.52),p+V(-.16,0,0)]
    line += [p+V(.16*math.cos(a),0,.16*math.sin(a)) for a in np.linspace(math.pi,0,12)]
    tip = p+V(.16,0,-drop)
    line += [tip+V(.12*math.sin(a),0,.17*(math.cos(a)-1)) for a in np.linspace(0,math.tau,18)]
    craft.rope(m,line,.025,REED)
    weave.lash(m,tip,Z,.037,n=4,rope=.012)
    return m


def crane_house(w=4.2, depth=4.2, seed=100, hatch=(-.78,-.18,.78,1.44)):
    """The hoist well sits behind the entry. Cut the supporting deck to the same hatch."""
    from house import House, Door, Win, square
    x,y,X,Y = hatch
    if not (-w/2+.6 < x < X < w/2-.6 and -depth/2+1.7 < y < Y < depth/2-.3):
        raise ValueError("leave a working ledge and a clear entry")
    return House(COAST,square(w,depth),[Door(0,w/2),Win(1,depth/4.2),
                 Win(2,w/2,wide=1.6),Win(3,depth*2/4.2)], high=2.85,roof="striped",
                 wall="plank",recessed=True,over=.42,hatch=hatch,seed=seed)


def taproom(w=7.2, depth=5.4, seed=102):
    """Two wide lights over the water and a side entry from a landing."""
    from house import House, Door, Win, square
    return House(COAST,square(w,depth),[Door(1,depth/2),Win(0,w/4,wide=w*2.1/7.2,high=1.1),
                 Win(0,3*w/4,wide=w*2.1/7.2,high=1.1),Win(3,depth/2,wide=1.4),Win(2,w*1.6/7.2)],
                 roof="tile",pitch=.58,high=2.75,recessed=True,over=.48,wall="plaster",seed=seed)


def bearer(length, seed=0):
    """Under a projecting deck. The two end knees land inside the pile heads."""
    m = Mesh()
    a = length/2
    craft.member(m,(-a-.24,0,-.39),(a+.24,0,-.39),.32,.39,WOOD,"beam1",seed=seed)
    m.solid((0,0,-.39),(length+.48,.32,.39))
    for sign in (-1,1):
        end = V(sign*a,0,-1.57)
        seat = V(sign*(a-1.28),0,-.42)
        craft.member(m,end,seat,.23,.24,WOOD,"beam0",seed=seed)
        for f in (.36,.88):
            p = end+(seat-end)*f
            works.pole(m,p-V(0,.14,0),p+V(0,.14,0),.045,DARK,sides=8)
        weave.lash(m,(sign*(a-.36),0,-.39),(1,0,0),.237,n=4,rope=.02,per=12)
    return m


def shutters(w=1.5, high=1.05, angle=.4, seed=0):
    """Louvred leaves hinged to the two sides of an opening on the south wall."""
    m = Mesh()
    for sign in (-1,1):
        panel = Mesh()
        width = min(.53, w*.42)
        for x in (0,width):
            craft.member(panel,(x,0,0),(x,0,high),.053,.069,DARK,"beam0",seed=seed)
        for z in (0,high):
            craft.member(panel,(0,0,z),(width,0,z),.062,.064,WOOD,"beam1",seed=seed)
        for j,z in enumerate(np.linspace(.07,high-.07,round(high/.094))):
            craft.member(panel,(0,0,z),(width,0,z),.025,.081,WOOD,"board0",
                         up=(0,sign*.54,1),seed=seed+j,col=.84+.03*(j%3))
        m.add(panel,(sign*(w/2+.036),-.097,0),-angle if sign>0 else math.pi+angle)
    return m


def lintels(h):
    """The upper wall plate, with pegged ties and carved knees at the two bearings."""
    w,d = np.ptp(h.plan,axis=0)/2
    m = Mesh()
    for floor in range(h.floors):
        level = (floor+1)*h.high
        for a,b in zip(h.plan,h.plan[1:]+h.plan[:1]):
            craft.member(m,V(*a,level-.08),V(*b,level-.08),.33,.27,DARK,"beam1",seed=floor)
        # Carry the cut tie on a trimmer just west of the open stair.
        opening = h.up if floor==0 and h.floors>1 else None
        if opening:
            west,lo,east,hi = opening
            craft.member(m,(west-.19,-d,level-.12),(west-.19,d,level-.12),.16,.23,DARK,"beam0")
        for y in (-d*.46,d*.46):
            cut = opening and lo-.1 < y < hi+.1
            stop = west-.19 if cut else w
            craft.member(m,(-w,y,level-.12),(stop,y,level-.12),.17,.21,WOOD,"beam0",seed=floor)
            if cut:
                weave.lash(m,(stop,y,level-.12),(0,1,0),.143,n=4,rope=.011)
            for sign in ((-1,) if cut else (-1,1)):
                p = V(sign*(w-.07),y,level-.83)
                q = V(sign*(w-.76),y,level-.12)
                craft.member(m,p,q,.14,.16,WOOD,"beam1",seed=floor)
                weave.lash(m,(sign*(w-.56),y,level-.12),(1,0,0),.136,n=5,rope=.012)
                for t in (.19,.82):
                    mid = p+(q-p)*t
                    works.pole(m,mid-V(0,.096,0),mid+V(0,.096,0),.028,DARK,sides=7)
    return m


def panel(seed=84):
    """A rope pull through a bolted iron ring, reachable from either side."""
    import finery
    from stock import IRON
    from house import leaf
    m = leaf(COAST,1.1,2.05,"plank",seed)
    for s in (-1,1):
        craft.member(m,(.40,s*.034,.83),(.40,s*.034,1.2),.105,.027,IRON,"plate",up=(0,1,0))
        for z in (.86,1.10,1.17):
            craft.turned(m,(.40,s*.04,z),(0,s,0),[(0,.024),(.022,.021),(.029,.012)],IRON,"worn",9)
        finery.ring(m,(.40,s*.093,.99),.087,.014)
        for z in (.32,1.64):
            craft.member(m,(-.54,s*.06,z),(-.16,s*.06,z),.024,.086,IRON,"strap",taper=.41)
            for x in (-.47,-.21):
                craft.turned(m,(x,s*.07,z),(0,s,0),[(0,.02),(.015,.018),(.020,.012)],IRON,"worn",8)
    return m


def hatch_frame(hole):
    """Wrapped trimmers to lean a load against, with tackle guides beneath."""
    m = Mesh()
    x,y,X,Y = hole
    for i,(a,b) in enumerate([((x,y),(X,y)),((X,y),(X,Y)),((X,Y),(x,Y)),((x,Y),(x,y))]):
        craft.member(m,(*a,-.14),(*b,-.14),.113,.35,WOOD,"beam0",seed=i)
        for t in (.16,.84):
            p = np.array(a)*(1-t)+np.array(b)*t
            craft.member(m,(*p,-.19),(*p,-1.63),.085,.096,DARK,"beam1",seed=i)
            craft.member(m,(*p,.045),(*p,-.34),.082,.14,WOOD,"beam1",seed=i)
            weave.lash(m,(*p,-.46),Z,.069,n=5,rope=.013)
    return m


def shop_stair():
    """Pin the treads to the strings. One handhold on the open side of the stair."""
    run,rise=2.06,2.6
    m = frame.stair(rise,run,.9,COAST,"",seed=9,nosing=True)
    rake=V(run,0,rise)
    frame.rail(m,[(-.064,.59),(1.56,.59)],COAST,high=.91,base=rise,every=.77,seed=40)
    for i,t in enumerate((.05,.34,.64,.94)):
        p = rake*t+V(0,.469,0)
        works.pole(m,p-Z*.18,p+Z*.96,.054,WOOD,seed=i,sides=8)
        for z in (.44,.884):
            weave.lash(m,p+Z*z,Z,.055,n=3,rope=.008,per=10,across=1)
    for z,r in ((.48,.027),(.95,.047)):
        p=V(0,.469,z)
        works.pole(m,p+rake*.018,p+rake*.97,r,DARK,sides=9,taper=1.)
    n=round(rise/.24)
    for i in range(1,n):
        x,z=run*(i-.5)/n+.04,rise*i/n
        for y in (-.4,.4):
            works.pole(m,(x,y,z-.085),(x,y,z+.012),.018,DARK,sides=7)
    return m


def shop_counter(i):
    """A split timber frame holding the panels, a rail across the skin join and stock on the inside."""
    import gear, hang
    m = gear.counter(1.7,.62,COAST,i,("mat","shell","plank")[i%3])
    for x in (-.826,.826):
        craft.member(m,(x,-.33,.012),(x,-.33,.91),.068,.074,DARK,"beam1",seed=i)
    for z in (.072,.455,.858):
        # Follow the bow of two sewn skins under the middle binding.
        for a,b in zip((-.84,-.42,0,.42),(-.42,0,.42,.84)):
            def edge(x):
                return V(x,-.332-(.032*(1-(x/.85)**2) if i%3==1 and z==.455 else 0),z)
            craft.member(m,edge(a),edge(b),.06,.061,WOOD,"beam1",seed=i)
        for x in (-.827,.827):
            works.pole(m,(x,-.34,z),(x,-.375,z),.016,DARK,sides=7)
        if i%3==1:
            for side in (-1,1):
                craft.member(m,(side*.879,-.33,z),(side*.879,.31,z),.071,.061,WOOD,"beam0",seed=i)
    for j,k in enumerate(("stack","cup","jar","gourd")):
        m.add(hang.pot(k,.073,i*11+j),(-.57+.225*j,.12,.472))
    return m


def lifting_room_trim(w=4.2,d=4.2):
    """Sacrificial rubbing boards at the height of a crate, and brackets for the blind."""
    m=Mesh()
    for x in (-.93,.93):
        craft.member(m,(x,d/2,2.08),(x,d/2-.34,2.08),.048,.045,DARK,"beam1")
    for i,(a,b) in enumerate([((-w/2,-d/2+.06),(-.61,-d/2+.06)),((.61,-d/2+.06),(w/2,-d/2+.06)),
            ((w/2-.06,-d/2),(w/2-.06,d/2)),((w/2,d/2-.06),(-w/2,d/2-.06)),
            ((-w/2+.06,d/2),(-w/2+.06,-d/2))]):
        for j,z in enumerate((.17,.38,.59)):
            craft.member(m,(*a,z),(*b,z),.071,.204,DARK,"board"+str((i+j)%2),seed=i+5*j,col=.73+.11*j)
        for t in (.08,.53,.92):
            x,y=np.array(a)*(1-t)+np.array(b)*t
            craft.member(m,(x,y,.03),(x,y,.73),.106,.135,WOOD,"beam1",seed=i)
    return m


def reveal(m,p,u,n,w,t,serving,seed):
    """Exterior window recess. A serving sill or paired transoms in front of a dark room."""
    import hang
    g=np.random.default_rng(seed)
    at=lambda x,y,z:p+u*x-n*y+Z*z
    for side in (-1,1):
        for j in range(3):
            a=side*(w/2+.016)
            craft.member(m,at(a,.096+.19*j,0),at(a,.096+.19*j,t),.196,.043,
                         DARK,"board1",up=u,seed=j,col=.53)
    for z in (-.025,t+.022):
        for j in range(3):
            craft.member(m,at(-w/2,.088+.195*j,z),at(w/2,.088+.195*j,z),
                         .202,.05,WOOD,"board0",seed=seed+j,col=.76)
    if serving:
        # Stacked bowls and glazed jugs on the serving ledge.
        for i,k in enumerate(("jar","cup","stack","dish","gourd")):
            x=(-.78,-.47,-.24,.51,.76)[i]
            m.add(hang.pot(k,.088,seed+i),at(x,.17,.001))
        for x in (-.66,.66):
            craft.member(m,at(x,.42,0),at(x,.42,t),.045,.058,DARK,"beam0",seed=seed)
    else:
        for i in range(1,3 if w>1.1 else 2):
            x=-w/2+i*w/(3 if w>1.1 else 2)
            craft.member(m,at(x,.28,0),at(x,.28,t),.038,.049,WOOD,"beam1",seed=i)
        for z in (.19*t,.77*t):
            craft.member(m,at(-w/2,.255,z),at(w/2,.255,z),.05,.056,WOOD,"beam1",seed=seed)
        for j in range(g.integers(2,6)):
            z=t-.038-.069*j
            craft.member(m,at(-w/2,.11,z),at(w/2,.11,z),.026,.07,WOOD,"board1",
                         up=Z+n*.48,seed=seed+j,col=.83+.05*j)


def stair_iron(seed=0):
    """Riveted wear strips, carved caps and seized corners for the narrow stair."""
    from stock import IRON
    m=Mesh()
    g=np.random.default_rng(seed)
    for i in range(1,11):
        x=2.06*(i-1)/11+.015
        z=2.6*i/11-.035
        l,r=g.uniform(.346,.431,2)
        craft.member(m,(x,-l,z),(x,r,z),.016,.053,IRON,"worn",arris=.004,
                     seed=i+seed,col=g.uniform(.65,1.05))
        for y in (-l+.06,r-.06):
            craft.turned(m,(x-.006,y,z),(-1,0,0),[(0,.015),(.008,.015),(.015,.006)],
                         IRON,"worn",6,.78)
    for j,x in enumerate((-.064,.748,1.56)):
        p=V(x,.59,2.6)
        for z in (.47,.88):
            weave.lash(m,p+Z*z,Z,.054,n=3,rope=.009,per=10,across=1)
        craft.turned(m,p+Z*.92,Z,[(0,.057),(.078,.063),(.096,.078),(.119,.055),
                     (.161,.063),(.233,.005)],DARK,"beam1",sides=9,col=.84)
        craft.turned(m,p+Z*1.002,Z,[(0,.075),(.024,.084),(.035,.071)],IRON,"worn",sides=9,col=.78)
    return m


def loft_pins(plant):
    """Through wall pegs for the two rods. The outer heads keep the ends from slipping."""
    m=Mesh()
    for y,z in ((.12,4.18),(1.03,4.18),(-1.51,4.09 if plant else 4.11),(-.47,4.09 if plant else 4.11)):
        craft.turned(m,V(2.065,y,z-.012),(-1,0,0),[(0,.022),(.12,.018),(.13,.031),(.14,.022)],DARK,"beam1",sides=7)
    return m


def hatch_guard(hole):
    """Catch a forward step from the threshold without closing the loading sides."""
    x,y,X,_ = hole
    m=Mesh()
    frame.rail(m,[(x,y-.068),(X,y-.068)],COAST,high=.96,seed=46)
    for u in (x,X):
        weave.lash(m,(u,y-.068,.92),Z,.062,n=4,rope=.011,per=12)
        craft.turned(m,(u,y-.068,1.02),Z,[(0,.057),(.058,.063),(.12,.015)],DARK,"beam0",sides=8)
    return m
