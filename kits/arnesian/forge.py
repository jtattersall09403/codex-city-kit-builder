"""Stone fire surround. Metres, -Y toward the smith, Z=0 at paving.

Seat the back in a fire wall and meet the hollow flue above. The game owns
the forge, anvil, moving parts, fire and interaction. Keep their bay empty.
"""
from math import cos, isfinite, pi, sin
import random

from types import SimpleNamespace
from tsonac_bay import hook

import lining
from metalstock import strap
from polish import stud
from weathering import block


def _drain(f, x):
    """Removable bars over a sunken slot. Narrow rails sit in the side rebates."""
    for s in (-1, 1):
        strap(f, 'iron', x+s*.108, -1.952, -.045, .031, .903, .072, .006)
        if not f.lod:
            for y in (-1.54, -2.364):
                stud(f, 'bronze', (x+s*.108,y,-.022), (x+s*.108,y,-.005), .022, compact=True)
    for k in range(11):
        strap(f, 'iron', x, -1.952+(k-5)*.072, -.032, .198, .034, .047, .005, face=3)
    f.socket('drain', x, -1.952, -.106)


def _pad(f, half):
    # A single bearing across the entire appliance footprint. Keep the side
    # grates outboard of the stone. The sump sits below the grate slots.
    width=2*half+1.26
    f.box('basalt', 0,-1.129,-.188, width,2.712,.165,.02)
    f.box('basalt', 0,-1.129,-.0575, 2*half+.117,2.701,.115,.012)
    for s in (-1,1):
        x=s*(half+.345)
        f.box('basalt',x,-.614,-.058,.567,1.683,.116,.007)
        for k in (-1,1):
            f.box('basalt',x+k*.2,-1.965,-.058,.164,1.014,.116,.012)
            f.box('basalt',x,-1.965+k*.478,-.058,.246,.056,.116,.007)
        _drain(f,x)
    f.hit(0,-1.129,-.135,width,2.712,.27)


def _jamb(f, s, half, rng, painted):
    x=s*(half+.267)
    # All steps widen outward. The inner arris is the clearance datum.
    block(f,'basalt',x,-.789,.221,.494,1.072,.466,.026,(-s,-1),
          pitch=.094,batter=(.018,0))
    base=.444
    for k in range(4):
        top=.444+(k+1)*.384+(rng.uniform(-.026,.026) if k<3 else 0.)
        depth=1.035+rng.uniform(-.009,.024)
        block(f,'freestone',x,-.275-depth/2,(base+top)/2,
              .449,depth,top-base+.008,.026,(-s,-1),pitch=.095)
        base=top
    # Use the stepped hook from the merchant porch on a dressed stone.
    # It occupies only the middle of the shaft, clear of the corner beds.
    # Resize the stone before fabrication so the grain stays in metres.
    def sized(m,u,v,z,w,d,h,b):
        f.box('bronze' if m=='patina' else 'iron',x+.395*u,-1.356+.162*v,
              1.15+.44*z,w*.395,d*.162,h*.44,b*.4)
    strap(f,'iron',x,-1.329,1.15,.404,.076,.432,.011,face=-2,collar=True)
    hook(SimpleNamespace(box=sized),0,0,-s)
    for z in (.973,1.327):
        for dx in (-.164,.164):
            stud(f,'bronze',(x+dx,-1.358,z),(x+dx,-1.393,z),.037,compact=True)
    f.box('freestone',x,-.818,2.034,.537,1.236,.137,.017)
    ground='malachite' if painted else 'basalt'
    f.box('basalt',x,-.804,2.204,.498,1.20,.221,.011)
    if f.lod:
        f.box(ground,x,-.81,2.176,.507,1.232,.154)
    else:
        for row in range(2):
            for k in range(7):
                m='freestone' if (k+2*row+s)%6==0 else ground
                f.box(m,x+(k-3)*.072,-1.406,2.136+.077*row,.068,.052,.072)
        for side in (-1,1):
            f.box(ground,x+side*.244,-.81,2.176,.022,1.2,.154)
    f.box('ironred' if painted else 'freestone',x,-.81,2.285,.514,1.238,.069,.008)
    f.box('freestone',x,-.818,2.372,.527,1.236,.121,.015)
    f.box('freestone',x,-.821,2.507,.583,1.281,.167,.021)
    for z0,z1,w,d in ((0,.45,.534,1.097),(.45,1.535,.45,1.076),(1.535,1.985,.451,1.078)):
        f.hit(x,-.275-d/2,(z0+z1)/2,w,d,z1-z0)


def _mouth(f, half, painted):
    r=half+.041
    # Segmental ring set in a continuous smoke-darkened bed. Fill the
    # spandrels along the same intrados. Maintain a clear smoke channel.
    spring=1.975
    rise=.428
    f.arch('freestone',0,-1.256,spring,r,.209,.378,13,rise)
    # Crownstone holds a stepped mineral boss below the hood seam.
    for dx,dz in [(.052,0),(-.052,0),(0,.052),(0,-.052)]:
        u=.048
        z=2.534+dz
        f.slab('ironred' if painted else 'basalt',
               [(dx,z-u),(dx+u,z),(dx,z+u),(dx-u,z)],-1.451,.048)
    with f.at(0,-1.213,0):
        lining.barrel(f,0,spring,r+.026,rise+.019,.133,.237,['basalt']*16)
    for s in (-1,1):
        for i in range(6):
            def station(j):
                a=pi*j/12
                return (s*(r+.011)*cos(a),spring+(rise+.022)*sin(a))
            a,b=station(i),station(i+1)
            f.slab('basalt',[a,b,(b[0],2.581),(a[0],2.581)][::-s],-1.188,.229)
        f.hit(s*(half+.267),-.81,2.277,.534,1.23,.607)
    # Step the overhead collision to follow the segmental opening.
    f.hit(0,-1.253,2.48,2*half,.38,.28)
    for s in (-1,1):
        f.hit(s*half*.871,-1.253,2.243,.26*half,.38,.232)


def _hood(f, half):
    # Return through the throat and join the outer ring at the skirt.
    # The inner sheet shields the upright flue from the outer folds.
    def ring(w,front,rear,z):
        return [(-w,front,z),(w,front,z),(w,rear,z),(-w,rear,z)]
    w=half+.518
    rim=ring(w,-1.39,.211,2.565)
    f.loft('iron',[rim,ring(w,-1.39,.211,2.689),
            ring(.395,-.546,.211,3.261),ring(.395,-.546,.211,3.527),
            ring(.328,-.479,.144,3.527),ring(.328,-.479,.144,3.218),
            ring(w-.09,-1.3,.121,2.651),ring(w-.09,-1.3,.121,2.565),rim],
            cap=False,wrap=False)
    for z,length,d,y in ((2.657,2*w+.047,1.638,-.59),(3.262,.838,.799,-.167),
                         (3.492,.883,.848,-.167)):
        # Four separate bands leave the centre open.
        for s in (-1,1):
            strap(f,'iron',0,y+s*(d/2-.024),z,length,.048,.071,.009,face=2*s)
            strap(f,'iron',s*(length/2-.024),y,z,.048,d-.091,.071,.009,face=s)
    for s in (-1,1):
        for i in range(1,6):
            if f.lod and i%2==0:
                continue
            x=s*i*(w-.049)/5
            stud(f,'bronze',(x,-1.39,2.655),(x,-1.434,2.655),.039,compact=True)
        for a,b in ((.47,.266),(w-.05,.357)):
            f.beam('iron',(s*a,-1.394,2.684),(s*b,-.55,3.262),.041,.036,.006)
            if not f.lod:
                for t in (.125,.375,.625,.875):
                    x=s*(a+t*(b-a))
                    y=-1.39+.844*t
                    z=2.689+.572*t
                    f.beam('bronze',(x,y+.007,z-.01),(x,y-.021,z+.031),.029,rounds=7)
        for z in (3.307,3.446):
            stud(f,'bronze',(s*.346,-.537,z),(s*.346,-.559,z),.033,compact=True)
    f.hit(0,-.59,2.716,2*w,1.62,.281)
    f.hit(0,-.168,3.18,.825,.79,.696)
    f.socket('flue',0,-.1675,3.527)


def surround(f, clear=2.12, *, seed=17, painted=True):
    """Width is the clear distance between the lowest shoes, in metres."""
    if not isfinite(clear) or not 2.06<=clear<=2.46:
        raise ValueError('Clear width must be 2.06 to 2.46 metres')
    half=clear/2
    rng=random.Random(seed)
    _pad(f,half)
    f.box('basalt',0,-.056,1.279,clear+1.036,.515,2.62,.012)
    # Stagger the heat tiles and bed their backs in the continuous firewall.
    for j in range(14):
        edges=[-half-.073]+[half*(i+.5*(j%2))/3 for i in range(-2-j%2,3)]+[half+.073]
        for a,b in zip(edges,edges[1:]):
            y=-.375+rng.uniform(-.007,.007)
            m='basalt' if j<2 or j>8 and abs(a+b)<(j-7)*.27 else 'smoked'
            lo=.006+j*.184
            def face(v,k):
                return [(a+k,v,lo+k),(b-k,v,lo+k),(b-k,v,lo+.182-k),(a+k,v,lo+.182-k)]
            if f.lod:
                # Backing closes the bed behind the fronts.
                f.face(m,face(y,.004))
            else:
                # Each face turns into the wall by 22 mm. The buried rear
                # opening stays behind the backing even at maximum relief.
                rim=face(y,.007)
                f.loft(m,[face(-.291,.001),rim],cap=False)
                f.face(m,rim)
    f.hit(0,-.088,1.29,clear+1.036,.589,2.6)
    for s in (-1,1):
        _jamb(f,s,half,rng,painted)
    _mouth(f,half,painted)
    _hood(f,half)
    f.socket('forge',0,-1.623,0)
