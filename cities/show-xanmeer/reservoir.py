"""A lake-fed reservoir. Two cells share a well and a flood gate."""
import math
import numpy as np

from place import Place, ground, jungle, pyramid
import engines
import fittings
import halls
import hydraulics as water
import outside
import pictures
import ruins
import wells
from lite import craft
from lite.mesh import Mesh
import xanlook as look
from stones import block, noise
from street import boat

PI = math.pi
H = 3.66


def land(x,y):
    n = noise(np.stack([x,y,x*0],-1),.21,7).reshape(np.shape(x))
    d = np.hypot(.8*x,y-3)
    return np.interp(d,[0,13,17,21,30,40,52],[-1.6,-1.6,.45,.09,-2.,.5,5.])+n*.5-3*np.clip((-y-9)/4,0,1)


def apron(w=8.,h=2.,d=3.):
    m = Mesh()
    block(m,(0,d/2,-h),(w,d,h),ch=.041)
    m.solid((0,d/2,-h/2),(w,d,h))
    return m


def painter(L=2.3):
    m = Mesh()
    craft.rope(m,[(0,0,0),(.32,.18,-.44),(.37,L*.54,-.69),(.37,L,-.79)],
               .028,look.REED,tail=False)
    return m


def outdoors():
    P = Place('Reservoir',water=0.)
    P.land = land
    P.ground = ground(land,(-56,-52),(56,54))
    jungle(P,land,(-51,-34),(51,51),lambda x,y:max(abs(x)-18,y-17),tries=1700,trees=.56,seed=26)
    pyramid(P,[(18,14),(15,11),(12,8)],-.88,2.1,at=(0.,2.),band=('keys','glyph','wave'))
    # The gate face stands out beyond the tiers. The tall leaves are shut.
    P.put(apron,(0,-16.4,1.19),w=11.8,h=4.,d=5.64)
    P.put(wells.deck,(-5.9,-16.4,1.22),w=11.8,d=5.64)
    P.put(outside.flight,(0,-16.41,0),w=7.36,h=1.22,down=1.84,dish=.026,cracked=True)
    for s in (-1,1):
        P.put(engines.gate_leaf,(1.88*s,-13.73,1.22),w=1.88,h=3.16,right=s>0)
        P.put(outside.pier,(s*2.91,-13.35,1.22),h=3.25,w=1.32,core=True)
        P.put(outside.pier,(s*4.31,-12.52,1.22),h=7.18,w=1.05,core=True)
        P.put(outside.newel,(s*4.29,-16.06,1.22),panel='serpent')
        P.put(outside.wall_creeper,(s*8.7-1.65,-10.74,.12),L=3.3,h=1.16,seed=4+s)
        for j in range(2):
            P.put(outside.wall_creeper,(s*(8.2-1.5*j)-1.81,-8.02+2.74*j,1.31+2.1*j),
                  L=3.64,h=2.05,full=.83,seed=34+j+s)
    P.put(apron,(0,-13.56,4.39),w=7.66,h=3.19,d=2.73)
    P.put(wells.iris,(0,-13.74,6.46))
    P.put(wells.deck,(-4.09,-14.18,8.86),w=8.18,d=3.66,thick=.39)
    P.put(water.collector,(0,-12.4,8.86),r=1.74)
    # From a stone walk beside the stairs, turn onto the upper shelf.
    P.put(apron,(-5.16,-21.54,1.22),w=2.4,h=4.,d=5.16)
    P.put(outside.flight,(-5.16,-21.53,0),w=1.65,h=1.22,down=1.8,cheeks=.32)
    P.put(wells.stair,(-5.16,-20.72,1.22),w=2.28)
    P.put(wells.deck,(-6.34,-15.32,4.88),w=7.59,d=1.68)
    P.put(wells.rail,(-6.23,-20.72,1.22),PI/2,L=5.4,rise=H)
    for x in (-5.76,-3.5):
        P.put(outside.pier,(x,-14.75,1.22),w=.65,h=3.22)
    P.put(wells.deck,(-.95,-13.76,4.98),w=1.9,d=2.94,thick=.55)
    P.wall((-3.84,-11.52),(3.84,-11.52),4.98,3.54,doors=((3.84,),))
    P.door('well',(0,-11.52,4.98),0.,'into the well stair')
    for s in (-1,1):
        x = s*2.38
        P.put(apron,(x,-12.66,8.48),w=2.87,h=4.12,d=1.24)
        P.put(fittings.firebowl,(s*1.7,-15.58,1.22))
    # A separate landing and submerged causeway lead up to the island.
    P.put(apron,(-5.8,-35,.56),w=7.,d=6.,h=5.)
    P.put(wells.deck,(-9.3,-35,.59),w=7.,d=6.)
    P.put(outside.flight,(-5.2,-29.01,-.61),PI,w=2.05,h=1.2,down=.63)
    P.put(water.ridge,(-5.2,-27.24,-.54),L=4.02)
    for x in (-8.48,-3.03):
        P.put(outside.mooring,(x,-29.44,.59))
    P.put(boat,(-.17,-28.12,-.05),.12,dry=True)
    P.put(painter,(-3.03,-29.44,1.1),0.,L=1.01)
    P.put(outside.kerb,(-8.97,-34.69,.59),PI/2,L=5.07,h=.45)
    P.put(ruins.roots,(-9.,-32.,-1.43),PI/2,h=2.46,wide=2.5,trunk=True)
    P.plants.append(dict(id='jetty-tree',at=[-8.37,-32.,.68],kind='tree',tall=10.2))
    P.views = {'by the boat':((-5.45,-32.85,2.25),(0,-12.,2.92),19),
               'up the steps':((-.96,-19.5,1.63),(0,-13.36,4.72),16),
               'through the eye':((-2.86,-14.66,6.5),(.3,-12.7,6.02),16)}
    return P


def light(at,why,watts=400,radius=10,warm=False):
    return dict(kind='spill' if warm else 'well',at=list(at),radius=radius,strength=1.8,
                colour=[1.,.68,.38] if warm else [.72,.91,.95],fixture=why,
                shadow=watts>600,watts=watts,size=1.1)


def info(title,about,way):
    return dict(title=title,about=about,kind='temple',holder='nobody',
                by='the Argonians before the Duskfall',who='nobody',
                dark='The tops are lit from the sky and lamps mark the landings.',
                gives=[dict(kind='treasure',what='oil and ornaments left in the jars',new=True,at=['urn-1'])],
                routes={'crossing':way})


def landing(P,x,y,z,w,d):
    """Break long platforms on their centre joints."""
    n = math.ceil(w/6)
    for i in range(n):
        P.put(wells.deck,(x+i*w/n,y,z),w=round(w/n,4),d=d,seed=1+i)


def well():
    P = Place('WellStair',water=-.35)
    # South landing at top and foot, north landing at half height.
    for z in (0.,2*H): landing(P,-8,0,z,16,5.)
    landing(P,-8,10.4,H,16,5.)
    landing(P,-8,5.,-1.84,16.,10.4)
    P.wall((8,5),(-8,5),-1.84,1.85,band=None,plinth=False)
    for i in range(3):
        z = i*H
        P.wall((8,0),(-8,0),z,H,doors=((8.,),) if i!=1 else (),seed=1+i)
        P.wall((-8,15.4),(8,15.4),z,H,seed=2+i)
        for s in (-1,1):
            a,b = (0,15.4) if s<0 else (15.4,0)
            P.wall((8*s,a),(8*s,b),z,H,seed=i+2,band='wave')
    for a,b in (((-8,5),(-8,15.4)),((-8,15.4),(8,15.4)),((8,15.4),(8,5))):
        P.wall(a,b,-1.84,1.86,band=None,plinth=False)
    P.door('sky',(0,0,2*H),PI,'to the mooring')
    P.door('tank',(0,0,0.),PI,'to the sluice')
    for i in range(4):
        P.put(pictures.tablet,(0,15.19,.24+i*2.62),subject='tree',w=6.7,h=10.48,
              count=4,course=i,wet=False,seed=21)
    # The two stair flights do not share the same projection.
    for x,y,z,yaw in ((-6.,5.,0.,0.),(6.,10.4,H,PI)):
        P.put(wells.stair,(x,y,z),yaw,w=2.76,h=H)
        for side in (-1,1):
            P.put(wells.rail,(x+side*1.32,y,z),PI/2+yaw,L=5.4,rise=H)
    for x in (-3.7,3.7):
        for y in (4.5,10.95):
            low = 0 if y<6 else -1.84
            n = 2 if y<6 else 1
            for j in range(n):
                z = low if j==0 else H
                P.put(outside.pier,(x,y,z),h=(j+1)*H-z,w=.86,core=True,seed=j+1)
            P.put(outside.pier,(x,y,n*H),h=(3-n)*H,w=.85,core=True)
    for z,y in ((2*H,4.84),(H,10.57)):
        P.put(wells.rail,(-3.5,y,z),L=7.)
    P.put(wells.rail,(-7.76,4.82,2*H),L=3.7)
    # Safety steps out of the pool, between the front posts.
    P.put(outside.flight,(0,5.,-1.84),PI,h=1.84,w=2.6,cheeks=.28)
    for j in range(4):
        P.put(wells.deck,(-8+j*4,0,3*H),w=4.,d=4.4)
        P.put(wells.deck,(-8+j*4,11.,3*H),w=4.,d=4.4)
    for s in (-1,1):
        P.put(wells.deck,(-8 if s<0 else 4,4.4,3*H),w=4.,d=6.6)
        P.put(outside.wall_creeper,(s*2.55-1.23,11.12,3*H-2.16),L=2.46,h=2.38,full=.83,seed=5+s)
        P.put(fittings.firebowl,(s*4.41,14.07,H),seed=6+s)
        P.put(fittings.firebowl,(s*2.7,.8,0),seed=3+s)
        P.put(fittings.bench,(s*5.21,.17,2*H),PI,L=2.24,who='old')
        P.put(engines.gate_leaf,(s*1.57,15.02,H),w=1.57,h=2.95,
              subject='tree',right=s>0,wet=False)
    # A dry route across the top of a short service shaft. Beneath the
    # counterweight, an inside lever releases the barred passage.
    P.put(water.grille,(0,.095,1.99),w=1.48,h=1.54)
    P.put(engines.socket,(1.43,.62,.68))
    P.put(engines.lever,(1.43,.62,.68))
    for j,x in enumerate((-6.,6.)):
        P.put(engines.socket,(x,14.46,H+.68))
        P.put(engines.marker,(x,14.46,H+.8),signs=('fish','foot','bird','hand')[j:]+('fish','foot','bird','hand')[:j])
        P.put(fittings.bench,(x,15.38,H),L=1.52,who='old')
    for i in range(5):
        P.put(pictures.tablet,(-5.6+i*2.8,.20,H+.29),PI,w=2.39,h=2.93,
              subject=('hand','bird','fish','sprout','foot')[i],seed=i)
    for z,name in ((2*H,'upper'),(0,'lower')):
        P.zone(name,(-7.96,.04,z),(7.96,4.97),3.14)
        P.use(name,(0,1.83,z),(2.,1.),'the landing')
    P.zone('turn',(-7.97,10.47,H),(7.97,15.13),3.2)
    P.use('turn',(0,12.32,H),(2.,1.),'the two stairs')
    bays = [(s*7.31,y,z) for s in (-1,1) for y in (1.,2.36,3.72) for z in (0.,2*H)]
    bays += [(s*7.34,y,H) for s in (-1,1) for y in (11.62,12.91,14.21)]
    vessels(P,bays)
    for i,s in enumerate((-1,1)):
        P.put(fittings.low_table,(s*5.27,.83,0.),PI,L=2.18,w=.76,h=.61,as_='gifts-'+str(i+1))
    P.info = info('The well stair','A tree cut over four courses links the landings above the cistern.',
                  [[0,2,2*H],[6,2,2*H],[6,5,2*H],[6,10.4,H],[6,12,H],
                   [-6,12,H],[-6,10.4,H],[-6,5,0],[-6,2,0],[0,2,0]])
    P.lights = [light((0,8,11.6),'the opening at the head of the well',3300,17),
                light((0,8,4.5),'light returned from the pool',670,13),
                light((0,6,1.5),'the flooded foot',210,9)]
    P.views = {'from the upper rail':((3.16,4.13,8.99),(-1.8,11.7,4.71),16),
               'from the foot':((.7,4.26,1.65),(-1.,12.2,5.26),16),
               'from the middle landing':((-1.9,11.95,H+1.64),(.6,1.4,4.35),16)}
    return P


def vessels(P,bays):
    for i,at in enumerate(bays):
        P.reserve('jar-'+str(i+1),at,0.,role='urn',extent=[1.2,1.2,1.7])
