"""Rooms built beneath a causeway and on the road above. Front is local -Y."""
import math
import numpy as np
from shapely.geometry import Polygon, LineString

import bays
from lite import craft, cover, parts
from lite.mesh import Mesh, Face
from stock import BRICK, BRONZE, CLOTH, SILVER, PAVE, PLASTER, TRIM, WHITE, W, slab, sweep


def timber(m,a,b,w=.13,d=.11,row="beam0",tone=.79,up=(0,1,0)):
    craft.member(m,a,b,w,d,W,row,col=tone,up=up,arris=.009,seed=int(100*abs(sum(a))))


def point(x,w,t,spring=1.74,base=0.):
    side=[(x+w/2*(1-u**1.85),spring+(t-spring)*u) for u in np.linspace(0,1,11)]
    return np.array([(x-w/2,base),(x+w/2,base),*side,*[(2*x-a,b) for a,b in side[-2::-1]]])


def rim(m,f,o,wide=.23,deep=.062):
    path=np.roll(o,-1,axis=0)
    parts.band(m,f,o,wide,deep,TRIM,bays.band("knots"))
    for width,depth in ((.03,deep+.023),(wide-.032,deep+.014)):
        a=np.gradient(path,axis=0)
        normals=a[:,::-1]*[1,-1]/np.linalg.norm(a,axis=1)[:,None]
        q=path+width*normals
        sweep(m,WHITE,f.at(q[:,0],q[:,1],depth),
              [(-.023,-.02),(.023,-.02),(.024,.005),(.015,.021),(-.015,.021),(-.023,.005)],up=f.out,col=.94)


def lightscreen(m,f,s,base=.96,w=1.1,h=1.64):
    o=point(s,w,h+base,h+base-.48,base)
    parts.opening(m,f,o,.255,WHITE,back=False,inner=.43)
    # Polished blue-grey diamonds seen from the room. The warm lamp panes
    # belong to the lanterns and to the view from across the creek.
    u,v=o.T
    m.poly(SILVER.mat,f.at(u,v,-.255),
           np.column_stack((u*.66,SILVER.v("worn",.1+.8*(v-base)/h))),
           np.column_stack((v*.036,v*.157,v*.386)))
    rim(m,f,o,.113,.045)
    timber(m,f.at(s-w*.65,base-.06,.045),f.at(s+w*.65,base-.06,.045),.115,.29,"edge")
    timber(m,f.at(s,base,-.20),f.at(s,base+h,-.20),.052,.055,"edge")
    for d in [-1,1]:
        for z in np.arange(base-1,base+h+1,.38):
            ln=LineString([(s-w,z-d*w*1.54),(s+w,z+d*w*1.54)]).intersection(Polygon(o))
            if ln.length>.045:
                a,b=ln.coords[0],ln.coords[-1]
                craft.member(m,f.at(*a,-.218),f.at(*b,-.218),.018,.016,BRONZE,"bar",up=f.out,arris=0.,col=.55)
    return o


def panel(w=6.3,t=3.65,windows=(),door=None,arch=None,weather=1,loft=False):
    m=Mesh()
    f=Face((-w/2,0,0),(w/2,0,0),(-w/2,0,t),(w/2,0,t))
    holes=[lightscreen(m,f,x+w/2,.87 if loft else 1.03,.95 if loft else 1.12,1.18 if loft else 1.6) for x in windows]
    gaps=[]
    if door is not None:
        s=w/2+door
        holes.append(parts.outline("rect",s,0,1.2,2.22))
        for q in [-.68,.68]:
            timber(m,(door+q,-.025,0),(door+q,-.025,2.28),.165,.20)
        timber(m,(door-.84,-.045,2.31),(door+.84,-.045,2.31),.18,.21)
        gaps.append((door-.6,door+.6,2.22))
    if arch is not None:
        o=point(w/2+arch,1.69,2.97,1.8)
        holes.append(o)
        rim(m,f,o)
        gaps.append((arch-.84,arch+.84,2.49))
    g=bays.rng(weather)
    bare=[]
    for x,z,r in ((.59,.42,.37),(w-.34,.29,.39),(w*.32,2.28,.46),(w*.78,t-.24,.36)):
        x=np.clip(x+g.uniform(-.71,.58),.25,w-.25)
        r*=g.uniform(.43,1.31)
        z+=g.uniform(-.21,.17)
        bare.append([(x+math.cos(a)*g.uniform(.61,1.18)*r,z+math.sin(a)*g.uniform(.62,1.)*r)
                     for a in np.arange(0,6.27,.37)])
    parts.walled(m,f,PLASTER,holes,cuts=(.24,.88,1.97,t-.27),bare=bare,under=BRICK,
                 tint=lambda p: np.interp(p[:,2],[0,.55,t-.55,t],[.49,.91,.98,.65])[:,None]*[1.,.98,.90])
    # Adjacent infills were patched in different winters. Offset the
    # lime wash within the tile without disturbing the brick courses.
    patch=g.random(2)
    for _,uv,_,_ in m.parts[PLASTER]:
        uv+=patch
    for x in (-w/2+.115,w/2-.115):
        timber(m,(x,-.05,0),(x,-.05,t),.18,.18)
        if not loft:
            timber(m,(x,-.06,t-1.14),(x-math.copysign(.9,x),-.06,t-.1),.15,.14,"beam1")
    timber(m,(-w/2,-.05,t-.09),(w/2,-.05,t-.09),.17,.18)
    a=-w/2
    for b,c,z in gaps+[(w/2,w/2,t)]:
        # Bridge the foot of the exposed brick reveals. Return the
        # skirting into the posts without crossing a door or arch.
        left=a+(.227 if arch is not None and a>-w/2 else 0.)
        right=b-(.227 if arch is not None and b<w/2 else 0.)
        if right-left>.08:
            timber(m,(left,-.026,.064),(right,-.026,.064),.152,.082,"edge",.58)
        m.solid(((a+b)/2,.075,t/2),(b-a,.15,t))
        if c>b:
            m.solid(((c+b)/2,.075,(t+z)/2),(c-b,.15,t-z))
        a=c
    return m


def pier(w=5.1,t=3.65,depth=.2):
    m=Mesh()
    for q in (-1,1):
        f=Face((-w/2*q,-q*depth/2,0),(w/2*q,-q*depth/2,0),(-w/2*q,-q*depth/2,t),(w/2*q,-q*depth/2,t))
        o=point(w/2,1.98,3.2,1.68)
        parts.walled(m,f,WHITE,[o],cuts=(.31,1.6),tint=bays.tone)
        rim(m,f,o,.29,.065)
        if q==1:
            parts.opening(m,f,o,depth,WHITE,back=False,inner=.85)
    for x in (-1.19,1.19):
        slab(m,TRIM,x-.20,-.19,x+.20,.19,0,.18,.025,row=bays.band("mould"))
    for s in (-1,1):
        m.solid((s*(w/4+.49),0,t/2),(w/2-.98,depth,t))
    m.solid((0,0,(t+2.62)/2),(1.96,depth,t-2.62))
    return m


def floor(w=6.3,d=5.1,seed=0):
    m=Mesh()
    g=bays.rng(seed)
    m.box(PAVE,(0,0,-.24),(w,d,.207),col=.36)
    for i in range(9):
        for j in range(9):
            x,y=-w/2+i*w/9,-d/2+j*d/9
            slab(m,PAVE,x+.003,y+.003,x+w/9-.003,y+d/9-.003,-.039,0,.009,g.uniform(.76,.96))
    m.solid((0,0,-.12),(w,d,.24))
    return m


def joists(w=6.3,d=5.1):
    m=Mesh()
    m.box(W.mat,(0,0,0),(w,d,.12),col=.47)
    m.solid((0,0,.06),(w,d,.12))
    cover.boards(m,(-w/2,-d/2),(1,0),(0,1),w,d,.015,W,wide=.21,col=.88,over=0.)
    for x in np.linspace(-w/2+.12,w/2-.12,11):
        timber(m,(x,-d/2,-.126),(x,d/2,-.126),.205,.245,up=(0,0,1))
    return m


def _newel(m,x,y,z):
    timber(m,(x,y,z-.118),(x,y,z+.142),.127,.13,"edge")
    m.lathe(BRONZE.mat,(x,y,z),[(.093,.131),(.091,.16),(.062,.17),
             (.043,.197),(.064,.228),(.057,.263),(.013,.302),(0.,.304)],10,.82)


def flight(rise=2.775,run=2.56,w=1.22,n=15):
    m=Mesh()
    a,b=run/n,rise/n
    for i in range(n):
        z=(i+1)*b
        timber(m,(-w/2,(i+.5)*a,z-.033),(w/2,(i+.5)*a,z-.033),a+.018,.066,f"board{i%4}",.9,(0,0,1))
        timber(m,(-w/2,i*a+.014,z-b/2),(w/2,i*a+.014,z-b/2),b,.045,"board0",.64)
        m.solid((0,(i+.5)*a,z-.114),(w,a,.228))
    for s in (-1,1):
        x=s*(w/2+.026)
        timber(m,(x,0,0),(x,run,rise),.09,.24,up=(0,0,1))
        for i in range(0,n+1,3):
            timber(m,(x,i*a,i*b),(x,i*a,i*b+1.),.085,.09)
        _newel(m,x,run,rise+.973)
        timber(m,(x,0,1.),(x,run,rise+1.),.11,.1,"edge",up=(0,0,1))
    return m


def boards(w,d):
    m=Mesh()
    cover.boards(m,(-w/2,-d/2),(0,1),(1,0),d,w,0,W,over=0.,gap=.005)
    m.box(W.mat,(0,0,-.17),(w,d,.136),col=.43)
    m.solid((0,0,-.085),(w,d,.17))
    return m


def baluster(length):
    m=Mesh()
    # House the post ends in a continuous lower rail over the stairwell.
    timber(m,(0,0,.072),(length,0,.072),.133,.122,"edge")
    for x in np.linspace(.055,length-.055,round(length/.34)+1):
        timber(m,(x,0,.093),(x,0,.96),.085,.085)
        for z in (.24,.81):
            timber(m,(x,0,z-.043),(x,0,z+.043),.113,.105,"edge",.62)
        craft.pin(m,(x,-.071,.963),(x,.071,.963),.016,BRONZE,"bar")
    for x in (.055,length-.055):
        _newel(m,x,0,.916)
    timber(m,(0,0,.96),(length,0,.96),.11,.14,"edge")
    m.solid((length/2,0,.5),(length,.1,1.))
    return m


def roof(w=18.76,d=5.06,t=2.35):
    m=Mesh()
    peak=t+d*.51
    for s in (-1,1):
        y=s*d/2
        bays.toward(m,W.mat,[(-w/2,y,t),(w/2,y,t),(w/2,0,peak),(-w/2,0,peak)],(0,0,0),.52)
        m.hull([(x,j,z+a) for x in (-w/2,w/2) for j,z in ((y,t),(0,peak)) for a in (0,.22)])
        bays.toward(m,PLASTER,[(s*w/2,-d/2,t),(s*w/2,d/2,t),(s*w/2,0,peak)],(0,0,t),.76)
        for x in np.linspace(-w/2+.1,w/2-.1,25):
            timber(m,(x,y,t-.06),(x,0,peak-.06),.14,.12,"beam1",.78,(1,0,0))
        timber(m,(-w/2,y*.5,(t+peak)/2-.19),(w/2,y*.5,(t+peak)/2-.19),.16,.15)
    for x in np.linspace(-w/2+.1,w/2-.1,7):
        timber(m,(x,-d/2,t-.082),(x,d/2,t-.082),.19,.22,up=(0,0,1))
        timber(m,(x,0,t),(x,0,peak),.16,.16)
        for s in (-1,1):
            timber(m,(x,0,t+.16),(x,s*1.46,t+1.03),.12,.11,up=(1,0,0))
    return m


def loft(h,z=5.55):
    p=math.pi
    h.put("AyHomeTrusses",roof,0,0,z)
    for i,(x,y,t,w,windows,door) in enumerate((
        (-6.25,-2.53,p,6.26,(.95,-2.25),None),(0,-2.53,p,6.24,(0,),None),(6.25,-2.53,p,6.26,(-.95,2.45),None),
        (-6.25,2.53,0,6.26,(2.05,),None),(0,2.53,0,6.24,(2.2,),None),(6.25,2.53,0,6.26,(-.05,),None),
        (-9.38,0,p/2,5.06,(0,),None),(9.38,0,-p/2,5.06,(),0))):
        h.put(f"AyHomeGable{i}",lambda:panel(w,2.35,windows,door,weather=113+i,loft=True),x,y,z,t)
    for i,(a,b,c,d) in enumerate(((-9.38,-3.12,-2.53,2.53),(-3.12,4.27,-2.53,2.53),
                                   (4.27,7.17,-2.53,-1.21),(7.17,9.38,-2.53,2.53))):
        h.put(f"AyHomeDeck{i}",lambda:boards(b-a,d-c),(a+b)/2,(c+d)/2,z)
    for x in (4.27,7.17):
        h.put("AyStairRail",lambda:baluster(3.74),x,-1.21,z,p/2)
    h.put("AyStairHead",lambda:baluster(1.43),4.27,-1.21,z)


def rooms(h):
    p=math.pi
    for x in (-6.3,0,6.3):
        h.put("AyHomePaving",floor,x,0)
        if x<6:
            h.put("AyHomeJoists",joists,x,0,3.65)
    h.put("AyHomePier",pier,-3.15,0,0,p/2)
    h.put("AyHomeTallPier",lambda:pier(t=5.55),3.15,0,0,p/2)
    for i,(x,y,t,w,height,windows,door,arch) in enumerate((
        (-6.3,-2.55,p,6.3,3.65,(0,),None,None),(-6.3,2.55,0,6.3,3.65,(0,),None,None),
        (-9.45,0,p/2,5.1,3.65,(0,),None,None),(0,-2.55,p,6.3,3.65,(),0,None),
        (0,2.55,0,6.3,3.65,(2.,),None,None),(6.3,-2.55,p,6.3,5.55,(0,),None,None),
        (6.3,2.55,0,6.3,5.55,(),None,1.75),(9.45,0,-p/2,5.1,5.55,(),None,None))):
        h.put(f"AyHomeInfill{i}",lambda:panel(w,height,windows,door,arch,i),x,y,0,t)
    h.put("AyBoardStair",flight,5.08,-1.21)
    h.put("AyBoardTurn",lambda:boards(2.9,1.2),5.72,1.95,2.775)
    h.put("AyBoardStair",flight,6.44,1.35,2.775,p)
    loft(h)


def _smoke(m,material,passes=2):
    """Split broad masonry faces so soot can gather over the centre of the fire."""
    for i,(p,uv,c,n) in enumerate(m.parts[material]):
        for _ in range(passes):
            long=np.ptp(p[:,:,0],axis=1)>.36
            if not long.any():
                break
            def refine(a):
                v=a[long]
                mid=(v+np.roll(v,-1,axis=1))*.5
                return np.concatenate([a[~long],mid]+[
                    np.stack([v[:,j],mid[:,j],mid[:,j-1]],1) for j in range(3)])
            p,uv,c,n=map(refine,(p,uv,c,n))
        x,y,z=p.transpose(2,0,1)
        plume=x+.12*np.cos(7*z)+.032*np.sin(37*x-11*z)
        fire=np.exp(-(plume/.64)**2-((z-1.42)/.94)**2)
        ash=np.clip((1.76*fire+.35)*(1.+.18*np.sin(x*18+z*6)),0.,.962)
        c*=1.-ash[...,None]*[.984,.991,1.]
        m.parts[material][i]=(p,uv,c,n)


def hearth(flames=None):
    """A pointed hood over a shallow brick firebox with hanging trammel."""
    m=Mesh()
    f=Face((-1.16,-.81,.32),(1.16,-.81,.32),(-1.16,-.81,3.65),(1.16,-.81,3.65))
    # The pointed surround and the flatter, inner fire opening share the same spring blocks.
    outer=point(1.16,1.82,2.9,1.22)
    fire=parts.outline("four",1.16,0,1.4,1.58,5)
    parts.walled(m,f,WHITE,[outer],tint=bays.tone)
    rim(m,f,outer,.23,.108)
    q=Face((-1.16,-.76,.32),(1.16,-.76,.32),(-1.16,-.76,3.65),(1.16,-.76,3.65))
    parts.walled(m,q,PLASTER,[fire],tint=lambda p: np.interp(p[:,2],[.32,1.5,2.1,3.65],[.41,.42,.28,.76])[:,None])
    parts.opening(m,f,outer,.05,WHITE,back=False)
    parts.opening(m,q,fire,.70,BRICK,backmat=BRICK,inner=.38)
    rim(m,q,fire,.14,.05)
    for s in (-1,1):
        x=s*1.16
        bays.toward(m,WHITE,[(x,0,.31),(x,-.81,.31),(x,-.81,3.65),(x,0,3.65)],(x*2,0,1))
        slab(m,TRIM,s*.94-.245,-1.,s*.94+.245,-.76,.29,.95,.044,row=bays.band("flutes"))
        m.solid((s*.94,-.43,1.06),(.47,.86,1.5))
    # Replaceable fire stones bedded on the old, keyed plinth.
    from stock import FLOOD
    slab(m,FLOOD,-1.2,-1.02,1.2,0,0,.214,.017,.52)
    for j in range(7):
        x=(j-3)*.344
        slab(m,WHITE,x-.171,-1.037+.01*math.sin(j),x+.171,0,.199,.32,.011,
             .15+.47*(abs(j-3)/3)**1.65)
        slab(m,TRIM,x-.168,-1.034,x+.168,-.94,.045,.18,.009,.64,row=bays.band("knots"))
    m.solid((0,-.51,.16),(2.4,1.02,.32))
    m.solid((0,-.4,2.7),(2.32,.8,1.86))
    craft.member(m,(-.75,-.39,1.41),(.75,-.39,1.41),.045,.041,BRONZE,"bar",arris=0.)
    for s in (-1,1):
        craft.chain(m,[(s*.43,-.39,1.41),(s*.43,-.39,.88)],BRONZE,"bar",.082,.012)
        craft.pin(m,(s*.43,-.39,.88),(s*.43,-.29,.88),.022,BRONZE,"bar")
    for i in range(7):
        craft.member(m,(-.42+i*.14,-.81,.33),(-.42+i*.14,-.81,.50),.028,.031,BRONZE,"bar",up=(0,1,0),arris=0.)
    craft.member(m,(-.46,-.81,.464),(.46,-.81,.464),.033,.034,BRONZE,"bar",arris=0.)
    # A shallow bed fits inside the brick throat. Its rear log stops
    # short of the back of the box and the front irons contain the coals.
    from lite import hearth
    from sheets import embers
    from stock import EMBER
    row=hearth.fire(m,(0,-.45,.32),.20,embers.stock(EMBER),W,seed=4,
                    kind="hearth",fixture="AyHomeHearth",id="road-fire")
    hearth.trivet(m,(.39,-.49,.312),BRONZE,r=.132,high=.21)
    # Short, darkened courses catch the rising soot under the pointed hood.
    for sign in (-1,1):
        x=sign*.943
        for i in range(3):
            z=.339+.204*i
            slab(m,FLOOD,x-.258,-1.024,x+.258,-.963,z,z+.198,.013,.48+.11*i)
        slab(m,WHITE,x-.277,-1.03,x+.277,-.735,.924,1.016,.019,.73)
    for i in range(3):
        z=3.22+i*.126
        slab(m,FLOOD,-1.165,-.872,1.165,-.783,z,z+.123,.018,.51+.12*i)
    _smoke(m,BRICK,3)
    _smoke(m,PLASTER)
    for mat in (PLASTER,BRICK,WHITE,TRIM,FLOOD):
        for pts,_,c,_ in m.parts.get(mat,()):
            x,y,h=pts.transpose(2,0,1)
            stain=np.exp(-((x+.084*np.cos(7*h))/.77)**2-((h-1.48)/1.07)**2)
            ash=np.clip(stain*(.92+.073*np.sin(15*x-3*h)),0.,.93)
            c*=1.-ash[...,None]*[.92,.98,1.]
    if flames is not None:
        row.update(width=1.14,at=[0.,2.10,.38],light_at=[0.,1.51,.99],shadow=True)
        flames.append(row)
    return m


def settle(w=1.22, side=1):
    """A worn seat bridged between two feet cut from the road coping."""
    m=Mesh()
    for x in (w/2-.12,.12-w/2):
        slab(m,TRIM,x-.104,-.245,x+.104,.245,0,.38,.02,row=bays.band("flutes"))
        for z,span in ((.008,.131),(.273,.119),(.32,.141)):
            slab(m,WHITE,x-span,-.263,x+span,.263,z,z+.058,.011,.61+z*.78)
        for hand in (-1,1):
            craft.pin(m,(x,hand*.237,.176),(x,hand*.269,.176),.035,BRONZE,"bar")
    slab(m,WHITE,-w/2,-.29,w/2,.29,.35,.46,.028,.74,under=True)
    # The two end blocks pin a padded strip over the slab.
    for x in (-w/2+.063,w/2-.063):
        slab(m,TRIM,x-.052,-.24,x+.052,.24,.46,.55,.014,row=bays.band("plain"))
    X,Y=np.meshgrid(np.linspace(-w/2+.103,w/2-.103,41),np.linspace(-.22,.22,19))
    Z=.466+.09*(1-(X/(w/2-.103))**6)*(1-(Y/.22)**4)+.004*np.cos(39*X+side)
    buttons=np.zeros_like(Z)
    for x in (-.292,0.,.292):
        for y in (-.096,.096):
            r=(X-x)**2+(Y-y)**2
            buttons+=np.exp(-r/.0018)
            craft.pin(m,(x,y,.494),(x,y,.536+.004*math.cos(39*x+side)),.016,BRONZE,"bar")
    Z-=.029*buttons
    Z+=.006*np.sin(65*X+12*Y+side)*np.sin(36*Y+2*X)
    shade = (.95,.71,.54) if side<0 else (.48,.67,.82)
    m.grid(CLOTH,np.stack([X,Y,Z],-1),np.stack([X/2+.45,.877+Y*.39],-1),
           np.array(shade)*(.91+.062*np.cos(X*16+Y*11)-.47*buttons)[...,None],True)
    for j in (0,-1):
        # Piped hems and leather ties under the end stones.
        craft.bent(m,np.stack([X[j],Y[j],Z[j]],-1),.027,.027,W,"board1",arris=.005,col=.57)
        for i in (1,-2):
            craft.member(m,(X[j,i],Y[j,i],.407),(X[j,i],Y[j,i],.484),.049,.031,
                         BRONZE,"strap",up=(0,1,0),arris=.004)
    m.solid((0,0,.248),(w,.56,.496))
    return m


def board(w=1.54,d=.74,z=.79,seats=True):
    """A rebated worktop with a mortised stretcher. The long side runs along Y."""
    m=Mesh()
    for s in (-1,1):
        y=(w/2-.20)*s
        timber(m,(-d*.48,y,z-.118),(d*.48,y,z-.118),.107,.105)
        for a in (-1,1):
            timber(m,(d*.49*a,y,.012),(d*.31*a,y,z-.10),.115,.117,"beam1")
            craft.pin(m,(d*.4*a,y-.065,.27),(d*.4*a,y+.065,.27),.015,BRONZE,"bar")
        edge=d/2+(.35 if seats else .0)
        timber(m,(-edge,y,.27),(edge,y,.27),.112,.105)
    timber(m,(0,-w/2+.104,.27),(0,w/2-.104,.27),.11,.14,up=(0,0,1))
    m.box(W.mat,(0,0,z-.063),(d-.02,w-.02,.055),col=.57)
    for i in range(4):
        x=(i-1.5)*d/4
        timber(m,(x,-w/2,z-.034),(x,w/2,z-.034),d/4-.003,.068,f"board{i}",.94,(0,0,1))
    m.solid((0,0,z/2),(d,w,z))
    if seats:
        # Reed binding nailed through the trestle feet keeps the whole
        # frame from scraping over the paving.
        from stock import F
        cover.mat_over(m,[(-.839,.862,.014),(.839,.862,.014),(.839,-.862,.014),(-.839,-.862,.014)],
                       F,fringe=.078,thick=.014,col=.76)
        for a in (-1,1):
            x=(d/2+.222)*a
            timber(m,(x,-w/2,.414),(x,w/2,.414),.305,.08,"board1",.91,(0,0,1))
            for y in (-w/2+.2,w/2-.2):
                timber(m,(x,y,0),(x,y,.39),.11,.103)
            m.solid((x,0,.226),(.305,w,.452))
        ys=np.array([-w/2-.027,-w/2-.025,-w/2-.019,-w/2+.009,w/2-.009,w/2+.019,w/2+.025,w/2+.027])
        zs=z+np.array([-.142,-.074,-.011,.008,.008,-.011,-.074,-.142])
        xs=np.linspace(-.17,.17,15)
        X,Y=np.meshgrid(xs,ys)
        Z=zs[:,None]+.004*np.sin(X*72)
        m.grid(CLOTH,np.stack([X,Y,Z],-1),np.stack([Y/3+.4,.889+X*.491],-1),1.,True)
    return m


def lights(h,glass):
    import reach_ay
    from lite import wares
    from stock import F
    # Place caches repeat models. Make the fire record on every assembly.
    firebox=hearth(h.fires)
    h.put("AyHomeHearth",lambda:firebox,0,2.55)
    for i,(x,y,z,drop) in enumerate(((-6.3,1.69,3.43,.81),(8.08,-.42,5.39,1.18),(-6.19,1.64,7.72,.38),
                                     (0.,1.64,7.72,.38))):
        lamp,f=wares.lantern("cage","rope",BRONZE,glass,F,W,drop=drop)
        key=f"AyHomeLamp{round(drop*100)}"
        h.put(key,lambda:lamp,x,y,z)
        h.fires+=wares.burn(f,f"road-{i}",(x,y,z),fixture=key)
    lamp,f=wares.lantern("bowl","bracket",BRONZE,glass,F,W,s=.64,reach=.516)
    h.put("AyTableSconce",lambda:lamp,-2.26,-2.55,1.76,math.pi)
    h.fires+=wares.burn(f,"table-wick",(-2.26,-2.55,1.76),math.pi,fixture="AyTableSconce")
    for i,(x,y,z) in enumerate(((-6.3,2.21,1.88),(2.,2.15,1.67),(6.3,-2.19,1.68),
                                (7.2,-2.18,7.04))):
        h.light((x,y,z),(.32,.56,1.),32,3.8,"dusk daylight",id=f"pane-{i}")
    return reach_ay.fit(h)


def cellar_flags(w,d,offset=0):
    """One uninterrupted tile grid, including across the arch to the landing."""
    m=Mesh()
    x,y=np.meshgrid(np.linspace(-w/2,w/2,round(w/1.5)+1),
                    np.linspace(-d/2,d/2,round(d/1.5)+1))
    pts=np.stack((x,y,0*x),axis=-1)
    m.grid(PAVE,pts,(pts[...,:2]+[0,offset])/bays.TILE[PAVE],.78+.16*np.cos(x*.35)*np.cos(y*.4))
    m.solid((0,0,-.25),(w,d,.5))
    return m


def cellar_portal():
    """Dressed voussoirs line the passage. The older plain return fills their joints."""
    m=bays.wall("wide",segments=14)
    for _,uv,_,_ in m.parts[TRIM]:
        if np.allclose([uv[...,1].min(),uv[...,1].max()],bays.band("script")):
            uv[...,1]=np.interp(uv[...,1],bays.band("script"),bays.band("knots"))
    p=np.roll(bays.bone(2.42,3.55,14),-1,axis=0)
    path=np.column_stack((p[:,0],np.full(len(p),-bays.T/2),p[:,1]))
    g=bays.rng("cellar voussoirs")
    for a,b in zip(path,path[1:]):
        v=(b-a)/np.linalg.norm(b-a)
        depth=g.uniform(.324,.339)
        wear=g.uniform(.016,.034)
        ring=[(-.032,-depth+wear),(-.032+wear,-depth),(.093,-depth),
              (.12,-.29),(.12,.29),(.093,depth),(-.012,depth),(-.032,depth-.02)]
        sweep(m,WHITE,[a+.006*v,b-.006*v],ring,up=(0,-1,0),
              uv0=g.uniform(0,4),col=g.uniform(.77,1.),caps=(True,True))
    return m


def lay_cellar(c):
    """Keep the generated wall and lamp choices. Rebed only the occupied floor."""
    c.refs=[r for r in c.refs if not r[0].startswith("AyFloor")]
    for key,x,y,z,t in list(c.refs):
        if key=="AyWallWide":
            c.refs.remove((key,x,y,z,t))
            c.put("AyCellarPortal",cellar_portal,x,y,z,t)
        if key=="AyStair":
            c.refs.remove((key,x,y,z,t))
            c.put("AyStairWorn",lambda:bays.stair(worn=True),x,y,z,t)
    c.put("AyCellarFlags",lambda:cellar_flags(9,9),0,12,-3)
    c.put("AyCellarLanding",lambda:cellar_flags(3,3,-6),0,6,-3)
    return c


def cheese_press():
    """Removable oak boards laid over the four stone beds of the old press."""
    import works_ay
    m=works_ay.cabinet(h=2.4,d=.74)
    m.parts[WHITE].extend(m.parts.pop(PAVE))
    for i in range(4):
        z=.16+.51*i
        for j in range(3):
            y=.143+.22*j
            timber(m,(-.76,y,z+.015),(.76,y,z+.015),.218,.03,
                   "board"+str((i+j)%2),.86,(0,0,1))
        m.solid((0,.363,z+.015),(1.52,.66,.03))
    return m


def furnish(h,room,x,y,z=0,*,seed=None):
    """One domestic group, centred on its room. Cellar uses the hall builder's named zone."""
    import sets as S
    p=math.pi
    first = len(h.loose)
    owner="the family"
    dims={"common":(6.,4.96),"kitchen":(5.92,4.96),"store":(1.96,4.67),
          "family":(6.08,4.8),"landing":(3.99,4.8),"lodgers":(3.,4.8)}
    if room in dims:
        a,b=dims[room]
        h.zones.append(dict(zone=room,lo=[x-a/2,y-b/2,z],hi=[x+a/2,y+b/2,z+2.27]))
    def along(name,word,role,side,f,why,**options):
        h.held(name,word,role,{"against":side,"along":f,"in":"zone:"+room},why,owner=options.pop("owner",owner),**options)
    def goods(name,items,why,kind="kitchen",whose=owner):
        h.goods(name,items,why,kind,"some",whose)
    def hang(name,word,side,along,why,height=1.57):
        h.held(name,word,"dressing",{"hung":side,"in":"zone:"+room,"along":along,"height":height},why)
    def run(side,f,w,ids,why,role="stores",height=None):
        wall={"in":"zone:"+room,"along":f}
        if height:
            wall.update(hung=side,height=height)
        else:
            wall.update(against=side)
        h.goods(wall,ids,why,role,"some",owner,wide=w)
    strips=[S.STRAPS,"Skyrim.esm:0DB5D2",S.STRAPS,"Dragonborn.esm:01CD7C"]
    tools=["Skyrim.esm:02F2F4","Skyrim.esm:05CAE1","Skyrim.esm:0F5D0A",S.CHISEL]
    if room=="common":
        hang("cloak","cloak pegs","s",.16,"Capes left to dry.")
        hang("tokens","narrow rail for tokens and cords","w",.81,"Tokens for the two beds.")
        hang("map","small wall map","e",.09,"A sketch of the remaining road.")

        h.thing("table","AyTrestleSet",board,x-1.77,y-1.48,z,0,role="table",
                top=(.68,1.48,.79),size=(1.49,1.54,.799),owner=owner,why="Breakfast with the lodgers.",
                tried="Held benches are separate. Here the bench feet are through-tenoned to the table stretcher.")
        goods("table",[S.DISH,S.BEAKER,S.CUP,"King of the Murkmire.esp:005C43","King of the Murkmire.esp:1C1C86"],
              "Saltrice flatbread, stew, two cups and a serving plate.")
        for side in (-1,1):
            h.thing("inglenook"+str(side),"AyIngleSeat"+("Rust" if side<0 else ""),lambda side=side:settle(side=side),x+2.04*side,y+2.08,z,p,role="seat",
                    size=(1.22,.58,.56),why="Dry out on the warm stone beside the hearth.",
                    tried="The padded hearth seats reuse broken pieces of the road coping.")
        h.held("pegs","short cloak pegs","dressing",{"hung":"s","in":"zone:common","along":.8,"height":1.7},"Wet coats by the door.")
        along("water","wide jar","store","s",.22,"The last of the settled water.")
        along("wood","short firewood","store","e",.82,"Split wood kept away from sparks.")
    elif room=="kitchen":
        hang("cups","cup rack","s",.25,"Clay cups.")
        hang("plates","plate rail","s",.78,"Dry dishes.")
        goods("cups",[S.CUP,S.BEAKER,S.CUP],"Fresh cups on the upper board.")
        goods("plates",[S.CUP,S.CUP,S.CUP],"Spare cups drying on the narrow boards.")
        hang("twine","spools of twine on a rail","n",.18,"Lengths for bundling roots.")
        hang("pan","short cloak pegs","s",.93,"A pair of hooks for aprons.")
        along("herbs","flat basket","store","n",.15,"Herbs awaiting sorting.")
        hang("drying","short cloak pegs","n",.83,"For the cook’s wet apron.")
        hang("cord","rope coils on a rail","e",.024,"Ties for smoked meat.")
        hang("hooks","net and snare rail","e",.976,"The creek nets.")
        along("butter","small lidded basket","store","s",.12,"Cool butter.")
        along("scoop","wide basket","store","s",.96,"For carrying water jars.")

        h.thing("cooktable","AyCookBoard",lambda:board(2.42,.92,.884,False),x,y+1.89,z,p/2,
                role="table",top=(.88,2.36,.884),size=(.92,2.42,.884),owner=owner,
                why="Knead dough in the light of the window.",
                tried="A narrow held table will not take a whole cut of crocodile. Two pairs of oak boards are pegged into a deep block.")
        goods("cooktable",["HearthFires.esm:003538","Here There Be Monsters - Curse of Cipactli.esp:0BDB9E",
                           "Journey to Baan Malur.esp:0A91A4","HearthFires.esm:003534"],"Dough, crocodile, mortar and milk.")
        along("cupboard","saxhleel low cupboard","store","s",.43,"Dishes from the mother's home.")
        goods("cupboard",[S.BOWL,S.DISH,"HearthFires.esm:00353C"],"The bowls, serving plate and butter.")
        goods("baking",["Skyrim.esm:074A19","King of the Murkmire.esp:005C40"],"Salt and saltrice noodles.")
        along("water-jar","tall jar","store","n",.88,"Unsettled creek water.")
        along("baking","open sack stand","store","s",.83,"Saltrice flour.")
        along("spice","stack of jars","store","w",.36,"Keep the spice sealed.")
        along("brooms","broom, bucket and basket on a board","store","w",.93,"Washing at the back.")
    elif room=="store":
        run("e",.5,3.55,tools+strips,"Tools for repairing the landing and scraps for binding.","tools",1.69)
        along("spare","small crate","store","e",.94,"Spare metal fittings.")
        along("keg","wide jar","store","e",.08,"Water on the cellar step.")

        along("casks","stack of small casks","store","e",.68,"Beer for travellers.")
        along("crates","stack of crates","store","e",.32,"Packed stone chips for the mason in Gideon.")
    elif room=="family":
        hang("heirloom","woven star","s",.45,"The mother's wedding star.")
        hang("cloth","shelf of folded cloth","s",.87,"Clothes beside the window.")
        hang("mirror","mirror","n",.54,"Looking glass by the cradle.")
        hang("tokens-2","narrow rail for tokens and cords","n",.86,"Keys and charms.")
        along("work","unfinished basket","store","s",.76,"Reeds for weaving.")
        along("linen","flat basket","store","n",.15,"Dry reeds.")

        h.zones.append(dict(zone="sleeping alcove",lo=[x-2.98,y-1.6,z],hi=[x-.42,y+1.6,z+2.3]))
        h.held("bed-1","wide bed","bed",{"middle":"zone:sleeping alcove","faces":"e"},
               "The parents sleep below the west window.",user="the father",owner=owner)
        along("cradle","cradle","bed","n",.5,"The last egg to hatch slept here.",user="the child")
        along("chest","household chest","container","s",.41,"Clothes and savings.",contents="household",lock=1)
        along("drawers","narrow chest of drawers","store","n",.97,"Bed linen.")
        goods("drawers",["HearthFires.esm:00C1DE",S.CANDLE],"A doll beside the candle.","household")
        along("basket","lidded basket","store","s",.28,"Rushes for mending.")
    elif room=="landing":
        hang("price-list","narrow rail for tokens and cords","n",.82,"Twine for tags.")
        along("packing","flat basket","store","s",.34,"A basket for packing small stones.")
        hang("washing","clothes line with washing","s",.62,"Washing above the blanket chest.")
        hang("trades","small wall map","n",.44,"Paths to the creek.")

        along("thread","deep basket","store","s",.89,"Long fibres.")

        h.held("rug","rush rug","dressing",{"middle":"zone:landing","faces":"n"},"The grandmother's work.")
        along("bench","short street bench","seat","n",.7,"A seat while waiting for a bed.")
        along("shelf","narrow tall book shelves","store","n",.16,"Things dug out of the bank.")
        goods("shelf",[S.MOON,S.GARNET,S.BOOK,S.BEAKER],"Moonstone, garnet, a book and a beaker for sale.","for sale")
        along("blankets","small chest","container","s",.57,"Spare bedding.",contents="household",lock=0)
    elif room=="lodgers":
        hang("traveller","short cloak pegs","s",.18,"For a guest's coat.")
        hang("sleep","feather hanging","n",.16,"A charm for light sleep.")
        hang("guest-star","woven star","s",.68,"Woven by a lodger.")

        for i in range(2):
            along(f"cot-{i+1}","cot","bed",("n","s")[i],(.96,.04)[i],"A bed to let on the old road.",user="a traveller",owner="free")
        # The example house shares the landing. An isolated lodging needs
        # its own night table, between the cot ends on the south wall.
        shared = any(q["zone"] == "landing" for q in h.zones)
        where = {"in":"zone:landing","against":"s","along":.18} if shared else {"in":"zone:lodgers","against":"s","along":.74}
        h.held("night","narrow night table","table",where,"For the lodgers.",owner="free")
        goods("night",[S.CANDLE,S.CUP],"A candle and a cup.","household","free")
    elif room=="cellar":
        hang("chisel-board","mason's tool board","e",.84,"Chisels above the stone offcuts.",2.19)
        h.thing("sorting","AyCellarBench",lambda:board(1.74,.78,.82,False),x+3.7,y,z,0,
                role="table",top=(.72,1.66,.82),size=(.78,1.74,.82),owner=owner,
                why="Sort roots under the east niche.",
                tried="The kitchen board is too long for the space between the piers.")
        goods("sorting",["Skyrim.esm:034D22","Skyrim.esm:064B40","Skyrim.esm:064B41",
                         "Skyrim.esm:03199A","Skyrim.esm:064B3F"],"Garlic, roots and cabbage for pickling.")
        run("n",.18,.91,tools,"The stoneworker's tools.","tools",1.66)
        along("cool","stack of small casks","store","s",.81,"The hogsheads last tapped.")
        along("pail","store barrel","store","w",.17,"Water drawn for washing the jars.")
        along("bucket","lidded basket","store","n",.25,"Wet cloths for the cheese.")
        along("crok","wide jar","store","s",.24,"Brine for the roots.")
        along("chips","small crate","store","e",.84,"Offcuts for the mason.")
        along("carton","small crate","store","e",.77,"Tied parcels ready for the next boat.")
        along("reserve","stack of crates","store","n",.8,"Sealed rations.")

        # Each board has a separate bearing and headroom for the loose stock.
        h.put("AyCellarPress",cheese_press,x-3.95,y-.1,z,-p/2)
        if not hasattr(h,"shelf_tops"):
            h.shelf_tops=[]
        for i,(items,why) in enumerate((
            (["Skyrim.esm:064B3F","Skyrim.esm:064B41","Skyrim.esm:034D22"],"The last winter vegetables."),
            (["Skyrim.esm:064B33","Skyrim.esm:064B31","HearthFires.esm:00353C","Skyrim.esm:074A19"],"Cheese, butter and salt."),
            (["Skyrim.esm:03133B","Skyrim.esm:02C35A",S.CUP,S.BEAKER],"Wine and mead with cups for tasting."),
            (["Skyrim.esm:03199A","Skyrim.esm:064B2E","Skyrim.esm:064B2F"],"Apples and the small serving bowl."))):
            key=f"shelf-press-{i}"
            height=.19+i*.51
            h.shelf_tops.append(dict(id=key,role="top",position=[x-3.95+.363,y-.1,z,-p/2],
                                     extent=[1.46,.61,height],top=height,head=.43,built=True))
            h.goods(key,items,why,"stores","full",owner)
        along("barrels","narrow barrel stand","store","e",.18,"Beer kept cool against the stone.")
        along("roots","stack of jars","store","s",.12,"Pickled roots.")
        along("sacks","tied sack","store","n",.18,"Dry saltrice.")
        along("cloths","deep basket","store","w",.84,"Cheesecloth for the next batch.")
    else:
        raise KeyError(room)
    if seed is not None:
        # Vary the arrangement without changing the load each shelf must take.
        import random
        rng = random.Random(f"{seed}/{room}")
        for group in h.loose[first:]:
            rng.shuffle(group["items"])
    return h
