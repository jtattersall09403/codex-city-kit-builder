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
import mural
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


def painter(L=1.57):
    m = Mesh()
    path = [(.186*math.cos(a),.186*math.sin(a),.017+.009*a)
            for a in np.linspace(-6*PI-.88,-.88,74)]
    for v in np.linspace(.03,1,20):
        path.append((.12+(L-.19)*v,-.143+1.098*v,-.525*v-.22*math.sin(math.pi*v)))
    for a in np.linspace(-2.38,3*PI,50):
        path.append((L+.084*math.cos(a),1.01+.076*math.sin(a),-.568+.006*a))
    path.extend([(L-.154,.98,-.47),(L-.19,.91,-.53),(L-.24,.94,-.61)])
    craft.rope(m,path,.03,look.REED,sides=10,tail=True)
    craft.bind(m,(L-.189,.874,-.535),(.84,.53,-.08),.06,4,look.REED,.014)
    return m


def outdoors():
    P = Place('Reservoir',water=0.)
    P.land = land
    P.ground = ground(land,(-56,-52),(56,54))
    jungle(P,land,(-51,-34),(51,51),lambda x,y:max(abs(x)-18,y-17),tries=1700,trees=.56,seed=26)
    pyramid(P,[(23,14),(20,11),(17,8)],-1.33,2.55,at=(0.,2.),band=('keys','glyph','wave'))
    # The gate face stands out beyond the tiers. The tall leaves are shut.
    P.put(apron,(0,-16.4,1.19),w=11.8,h=4.,d=5.64)
    P.put(wells.deck,(-5.9,-16.4,1.22),w=11.8,d=5.64)
    P.put(outside.flight,(0,-16.41,0),w=7.36,h=1.22,down=1.84,dish=.026,cracked=True)
    for s in (-1,1):
        P.put(engines.gate_leaf,(1.88*s,-13.73,1.22),w=1.88,h=3.16,right=s>0)
        P.put(outside.pier,(s*2.91,-13.35,1.22),h=3.25,w=1.32,core=True)
        P.put(outside.pier,(s*4.31,-12.12,1.22),h=3.68,w=1.05,core=True)
        P.put(outside.newel,(s*4.29,-16.06,1.22),panel='serpent')
        P.put(outside.wall_creeper,(s*8.7-1.65,-10.74,.12),L=3.3,h=1.16,seed=4+s)
        for j in range(2):
            P.put(outside.wall_creeper,(s*(8.2-1.5*j)-1.81,-8.02+2.74*j,1.72+2.55*j),
                  L=3.64,h=2.05,full=.83,seed=34+j+s)
    P.put(apron,(0,-13.56,4.39),w=7.66,h=3.19,d=2.73)
    P.put(wells.lining,(0,-13.74,6.46))
    P.put(wells.iris,(0,-13.74,6.46))
    P.put(wells.deck,(-4.09,-14.18,8.86),w=8.18,d=3.66,thick=.39)
    P.put(outside.frieze,(-4.07,-14.14,8.43),L=8.14,H=.48)
    P.put(outside.frieze,(-3.96,-15.44,4.39),L=5.42,H=.48,seed=2)
    for s in (-1,1):
        P.put(outside.pier,(s*4.15,-12.55,4.85),w=.71,h=3.64,core=True,seed=2)
        P.put(outside.wall_creeper,(s*3.1-.78,-13.99,7.69),L=1.49,h=1.2,seed=41+s,full=.9)
        for j in range(3):
            P.put(outside.wall_creeper,(s*(12.-2*j)-1.79,-10.72+j*2.74,(.065 if j==0 else 1.66+2.55*(j-1))),
                  L=3.62,h=1.18 if j==0 else 2.11,seed=51+3*s+j,full=1.0)
        for j in range(2):
            P.put(outside.newel,(s*(12.7-1.9*j),-9.8+j*2.74,1.22+2.55*j),w=.65,h=.8,panel='maze')
        for j in range(2):
            x = s*(15.8-j*2.46)
            P.put(outside.pier,(x,-10.14+2.74*j,1.22+j*2.55),w=1.17,h=2.55,core=True)
            P.put(outside.wall_creeper,(x-1.02,-10.98+2.74*j,2.12+j*2.55),L=2.15,h=1.62,seed=10+s+j)
            P.put(wells.ribbon,(x-.63,-10.77+2.74*j,3.09+j*2.55),L=1.26)
        P.put(outside.pier,(s*5.16,-10.99,1.22),w=1.74,h=6.42,core=True)
        P.put(wells.deck,(s*5.08-1.24,-12.36,8.15),w=2.48,d=3.42,thick=.58)
        P.put(wells.ribbon,(s*5.08-1.24,-12.36,7.63),L=2.48)
        P.put(wells.ribbon,(s*2.91-.67,-14.03,3.78),L=1.34)
        P.put(outside.wall_creeper,(s*5.-1.13,-12.33,6.61),L=2.31,h=1.58,seed=17+s)
    P.put(wells.ribbon,(-4.03,-14.33,8.46),L=8.06)
    for x,L in ((-11.58,5.21),(-3.94,.35),(3.68,2.22)):
        P.put(wells.revetment,(x,-16.41,-.71),L=L,h=1.48)
    for s in (-1,1):
        P.put(wells.revetment,(-5.16+s*1.2,-18.96-s*2.58,-.94),s*PI/2,L=5.16,h=2.16)
        for j in range(2):
            P.put(outside.wall_creeper,(s*(11.5+j*5.24)-1.99,-10.81,-.27),L=4.,h=1.54,full=1.,long=True,stems=True,seed=140+s*2+j)
    P.put(water.collector,(0,-12.4,8.86),r=1.74)
    # From a stone walk beside the stairs, turn onto the upper shelf.
    P.put(apron,(-5.16,-21.54,1.22),w=2.4,h=4.,d=5.16)
    P.put(outside.flight,(-5.16,-21.53,0),w=1.65,h=1.22,down=1.8,cheeks=.32)
    P.put(apron,(-8.75,-16.4,1.19),w=5.71,h=4.,d=5.64)
    P.put(wells.deck,(-11.6,-16.4,1.22),w=5.7,d=5.64)
    P.put(wells.stair,(-9.41,-13.34,1.22),-PI/2,w=2.19)
    P.put(wells.deck,(-4.02,-15.42,4.88),w=5.56,d=1.79)
    P.put(wells.deck,(-4.02,-13.65,4.88),w=2.1,d=1.52)
    P.put(wells.rail,(-9.41,-14.46,1.22),L=5.4,rise=H)
    for x in (-3.62,):
        P.put(outside.pier,(x,-14.75,1.22),w=.65,h=3.22)
    P.put(wells.deck,(-.95,-13.76,4.98),w=1.9,d=2.94,thick=.55)
    P.wall((-3.84,-11.52),(3.84,-11.52),4.98,3.54,doors=((3.84,),))
    P.door('well',(0,-11.52,4.98),0.,'into the well stair',leaf=engines.leaf_bossed)
    P.put(outside.flags,(-.92,-13.81,5.004),w=1.84,d=2.22,seed=19)
    for s in (-1,1):
        P.put(outside.pier,(s*1.05,-11.97,4.98),w=.51,h=2.87,core=True)
        P.put(wells.ribbon,(s*1.05-.26,-12.24,7.16),L=.52)
        x = s*2.38
        P.put(apron,(x,-12.66,8.48),w=2.87,h=4.12,d=1.24)
        P.put(fittings.firebowl,(s*4.62,-15.58,1.22))
    # A separate landing and submerged causeway lead up to the island.
    P.put(apron,(-5.8,-35,.56),w=7.,d=6.,h=5.)
    P.put(wells.deck,(-9.3,-35,.56),w=7.,d=6.)
    for j in range(2):
        P.put(outside.flags,(-9.3+3.5*j,-35,.61),w=3.5,d=6.,worn=1.52,seed=18+j,size=.91)
    P.put(outside.weeds,(-3.16,-30.17,.605),w=1.38,d=.68,n=13,broad=True,seed=23)
    P.put(ruins.moss_skin,(-2.32,-29.02,.604),PI,L=1.82,way=((.54,0),(.04,0),(0,-.45)),much=.49,ragged=True)
    P.put(ruins.grit,(-3.49,-30.16,.607),w=1.91,d=.87,n=26)
    P.put(outside.flight,(-5.2,-29.01,-.61),PI,w=2.05,h=1.2,down=.63,cheeks=0)
    P.put(wells.mooring_plinth,(-6.94,-29.74,.565),w=1.16,h=1.21)
    P.put(wells.mooring_plinth,(-3.84,-29.45,.565),w=.56,h=.69,seed=4)
    P.put(ruins.coping_roots,(-6.58,-29.51,1.59),width=1.09,height=.19,spread=.75,drop=.99,seed=4)
    P.put(outside.wall_creeper,(-7.74,-30.27,.64),L=1.01,h=1.15,face=.1,full=1.,seed=9)
    P.put(outside.weeds,(-6.99,-30.69,.604),w=1.55,d=.76,n=21,broad=True,seed=21)
    P.put(ruins.grit,(-6.93,-30.83,.617),w=1.35,d=.48,n=34,seed=8)
    for x in (-7.58,-6.94,-6.34):
        P.put(ruins.moss_skin,(x-.31,-30.39,.594),L=.63,way=((.19,0),(0,0),(-.44,0)),ragged=True,much=.49)

    P.put(water.ridge,(-5.2,-27.24,-.54),L=4.02)
    for x in (-8.48,-3.03):
        P.put(wells.bollard,(x,-29.44,.59))
    P.put(boat,(1.12,-28.12,-.05),.12,dry=True)
    P.put(painter,(-3.03,-29.44,1.1),0.,L=1.57)
    P.put(outside.kerb,(-8.97,-34.69,.59),PI/2,L=5.07,h=.45)
    P.put(ruins.roots,(-9.,-32.,-1.43),PI/2,h=2.46,wide=2.5,trunk=True)
    P.plants.append(dict(id='jetty-tree',at=[-8.37,-32.,.68],kind='tree',tall=10.2))
    P.put(outside.wall_creeper,(-6.98,-30.41,.55),L=.93,h=1.29,face=.11,full=1.,seed=31)
    P.put(outside.weeds,(-6.43,-29.97,1.757),w=.61,d=.53,n=11,broad=True,seed=37)
    P.put(outside.weeds,(-6.22,-30.69,.61),w=.73,d=.48,n=10,seed=24)
    P.put(ruins.grit,(-6.09,-30.83,.617),w=.86,d=.62,n=15,seed=14)
    for x,y,z,L in ((-7.47,-30.43,1.785,1.19),(-4.12,-29.79,1.268,.62)):
        P.put(ruins.moss_skin,(x,y,z),L=L,way=((.51,0),(.01,0),(-.02,-.28)),much=.58,ragged=True)
    for j in range(2):
        P.put(wells.revetment,(-2.27,-35.+3*j,-.62),PI/2,L=3.,h=1.18,seed=31+j,tide=.97)
        P.put(ruins.moss_skin,(-2.134,-34.89+3*j,.578),PI/2,L=2.69,
              way=((.31,0),(.01,0),(-.05,-.57)),much=.41,ragged=True)
    # Break the long beds along the shore into alternating niches.
    for s in (-1,1):
        for j in range(2):
            x = s*(10.4-j*2.47)
            y,z = -10.22+2.74*j,1.22+2.55*j
            for k in (-1,1):
                P.put(outside.pier,(x+k*1.26,y,z),w=.58,h=2.43,core=True,seed=4+j+k)
            P.put(halls.architrave,(x-1.68,y-.38,z+2.08),L=3.36,h=.42)
            P.put(apron,(x,y,z+2.32),w=2.47,h=2.32,d=2.29)
            P.put(pictures.tablet,(x,y-.05,z+.12),w=1.79,h=1.99,
                  subject=('bird','fish','hand','sprout')[j+(2 if s>0 else 0)],wet=False)
            P.put(ruins.coping_roots,(x+s*.95,y+.04,z+2.48),
                  width=.82,height=.18,spread=.71,drop=1.41+j*.63,seed=14+j+s)
    P.views = {'by the boat':((-4.93,-33.96,2.19),(-.2,-12.,3.48),21),
               'up the steps':((-.96,-19.5,1.63),(0,-13.36,4.72),16),
               'through the eye':((-.73,-15.15,6.51),(.15,-11.86,6.22),15)}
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
    for j in range(4):
        P.put(outside.flags,(-8+j*4,10.4,H+.024),w=4.,d=5.,seed=12+j,worn=1.4,size=.83+.09*j)
    for x in (-3.19,1.73):
        P.put(ruins.grit,(x,14.72,H+.029),n=31,w=1.46,d=.55)
    P.put(ruins.moss_skin,(-2.96,10.43,H+.019),L=2.4,way=((.64,0),(.02,0),(0,-.43)),ragged=True)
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
        P.put(mural.backing,(0,15.19,H+.12+i*6.83/4),t=.25)
        for j in range(8):
            P.put(mural.panel,(0,15.19,H+.12),row=2*i+j//4,column=j%4)
    for s in (-1,1):
        P.put(outside.pier,(s*3.62,15.08,H),h=2*H-.4,w=.51,core=True)
    P.put(halls.architrave,(-3.95,15.,3*H-.48),L=7.9,h=.46)
    for s in (-1,1):
        for z in (1.04,H+1.46,2*H+1.05):
            P.put(wells.ribbon,(-7.98 if s<0 else 3.4,15.32,z),L=4.58)
            P.put(wells.ribbon,(s*7.92,0. if s<0 else 15.4,z),-s*PI/2,L=15.4)
        P.put(ruins.lianas,(s*2.5-1.24,11.04,3*H-.21),L=2.48,drop=2.49,n=6,seed=18+s,curling=True)
        P.put(wells.ribbon,(s*3.7-.44,10.48,H-.88),L=.88)
        P.put(wells.ribbon,(s*3.7+.44,4.96,2*H-.88),PI,L=.88)
    for z,y in ((H-.41,10.35),(2*H-.41,5.06)):
        P.put(wells.ribbon,(-3.28 if y>6 else 3.28,y,z),0 if y>6 else PI,L=6.56)
    for j in range(3):
        P.put(pictures.tablet,((j-1)*2.14,15.08,.12),subject=('fish','sprout','fish')[j],
              mirror=j==0,w=2.06,h=2.66,t=.33,wet=False)
    P.put(halls.architrave,(-3.55,15.05,2.74),L=7.1,h=.48)
    for s in (-1,1):
        P.put(outside.pier,(s*3.52,14.91,-1.84),h=5.06,w=.58,core=True)
    # A return at low water. Stop the lip at the stair, leaving a dry walk
    # behind its two shoulders and recesses for the offerings.
    landing(P,-3.67,10.32,-.055,7.34,5.08)
    P.put(apron,(0,10.4,-.48),w=7.31,d=5.,h=1.4)
    P.put(outside.flight,(-1.71,10.32,-1.84),w=1.72,h=1.785,going=.245,
          cheeks=.26,dish=.025,cracked=True)
    for s in (-1,1):
        P.put(outside.pier,(s*1.12,14.28,-.055),w=.45,h=3.24,core=True)
        P.put(wells.collar_course,(s*1.12,14.28,2.36),w=.48)
        P.put(fittings.firebowl,(s*2.62,13.67,-.055),r=.37,h=1.07)
        P.put(outside.flags,(-3.53 if s<0 else 0,10.36,-.033),w=3.53,d=4.52,seed=17+s)
    P.put(halls.architrave,(-3.52,14.22,2.69),L=7.04,h=.48)
    P.put(outside.kerb,(-.52,10.3,-.085),L=3.97,h=.31)
    P.put(outside.newel,(-.48,10.46,-.055),w=.45,h=.62,panel='maze')
    P.put(outside.newel,(-2.99,10.46,-.055),w=.45,h=.62,panel='maze')
    # The two stair flights do not share the same projection.
    for x,y,z,yaw in ((-6.,5.,0.,0.),(6.,10.4,H,PI)):
        P.put(wells.stair,(x,y,z),yaw,w=2.76,h=H,seed=2 if x>0 else 7)
        for side in (-1,1):
            P.put(wells.rail,(x+side*1.32,y,z),PI/2+yaw,L=5.4,rise=H)
    # Close the two wedges. The lower flight is bedded on the pool floor.
    P.put(apron,(-6,5.,.01),w=2.76,d=5.4,h=1.86)
    P.put(wells.deck,(4.62,5.,H+.01),w=2.76,d=5.4)
    # Four eyes, each led directly to the underside of the stair.
    P.put(engines.load,(6,7.7,.51),paired=False,w=1.84,d=1.84,h=1.12)
    for x in (-.7544,.7544):
        for y in (-.7544,.7544):
            P.put(engines.chain_run,(6+x,7.7+y,H-.45),length=1.51)
    for x in (-3.7,3.7):
        for y in (4.5,10.95):
            low = 0 if y<6 else -1.84
            n = 2 if y<6 else 1
            for j in range(n):
                z = low if j==0 else H
                P.put(outside.pier,(x,y,z),h=(j+1)*H-z,w=.86,core=True,seed=j+1)
            P.put(outside.pier,(x,y,n*H),h=(3-n)*H,w=.85,core=True)
            for z in (H-.87,2*H-.86,3*H-1.01):
                P.put(wells.collar_course,(x,y,z),w=.88,seed=round(z))
            if y>6:
                P.put(wells.collar_course,(x,y,H+.65),w=.8,seed=11)
                P.put(wells.collar_course,(x,15.08,2*H+.12),w=.62)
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
        # Two independently sliding lids, parked on the roof.
        P.put(engines.plate,(s*8,7.7,3*H+.28),s*PI/2,w=6.58,d=4.,h=.28,subject=None)
    # A dry route across the top of a short service shaft. Beneath the
    # counterweight, an inside lever releases the barred passage.
    P.put(water.grille,(0,.095,2.42),w=1.48,h=1.54)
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
    for i in range(8):
        P.put(mural.foliage,(0,15.19,H+.12),group=i)
    for side in (-1,1):
        P.put(water.guide,(side*.784,.124,0),h=4.09)
        P.put(engines.chain_run,(side*.48,.135,4.91),length=1.02)
    for i in (0,3,4,7,11,14,16):
        x = 4.89 if i%2 else 7.04
        P.put(ruins.grit,(x,5.15+.3*i,2*H-H*i/18+.002),w=.36,d=.24,n=9,seed=12+i)
    P.lights = [light((0,8,11.6),'the opening at the head of the well',3300,17),
                light((0,8,4.5),'light returned from the pool',670,13),
                light((0,6,1.5),'the flooded foot',210,9)]
    P.views = {'the lower gallery':((1.26,5.02,1.56),(-.51,12.9,1.33),19),
               'at the stairhead':((6.08,5.04,8.93),(-1.,12.31,5.09),16),
               'from the upper rail':((1.75,4.63,9.01),(-1.69,10.67,3.92),15),
               'from the foot':((.7,4.26,1.65),(-1.,12.2,5.26),16),
               'from the middle landing':((-1.9,11.95,H+1.64),(.6,1.4,4.35),16)}
    return P


def vessels(P,bays):
    for i,at in enumerate(bays):
        P.reserve('jar-'+str(i+1),at,0.,role='urn',extent=[1.2,1.2,1.7])


def gate():
    import inside
    P = Place('GateRoom',water=-.42)
    depth = 3.25
    P.wall((7,0),(-7,0),0,8.,doors=((7.,),))
    P.door('well-in',(0,0,0),PI,'to the well stair')
    P.wall((-7,14),(7,14),0,8.,seed=6,doors=((2.84,1.65,2.45),))
    # Side reservoir with an open outlet at the upper mark.
    cx,cy,r = -4.16,17.04,2.32
    for i in range(8):
        P.put(water.cistern,(cx,cy,-depth),i*PI/4,r=r,h=depth,n=8,i=i)
        P.put(water.cistern,(cx,cy,0.),i*PI/4,r=r,h=4.38,n=8,i=i,gap=2.54 if i==4 else 0.)
    P.put(inside.ceiling,(cx-2.64,cy-2.64,4.37),w=5.28,d=5.28)
    P.put(outside.flags,(cx-2.61,cy-2.61,-depth),w=5.22,d=5.22)
    P.put(wells.deck,(cx-.94,13.96,0),w=1.88,d=1.62)
    P.put(outside.flight,(cx,15.58,-depth),PI,w=1.49,h=depth,going=.207,cheeks=.16)
    P.put(water.grille,(cx,cy+r-.14,-depth),w=1.24,h=1.86)
    P.put(engines.gauge,(cx,cy+r-.24,.05),h=3.88,marks=6)
    P.put(engines.chain_run,(cx+1.39,cy,4.36),length=3.95)
    P.put(engines.port,(cx+1.39,cy+.05,.41),r=.18)
    for s in (-1,1):
        P.put(outside.pier,(cx+s*.92,cy+r-.16,0),w=.39,h=4.38,core=True)
    P.put(ruins.lianas,(cx-1.09,cy+1.53,4.35),L=2.14,drop=1.43,seed=9,n=6)
    P.put(water.gutter,(cx-1.65,cy,4.39),L=4.6,braced=True)
    P.put(engines.port,(cx,cy+r-.21,-2.27),r=.41)
    for s in (-1,1):
        P.put(outside.pier,(cx+s*1.33,13.89,0.),h=2.9,w=.6,core=True)
    P.put(outside.frieze,(cx-1.65,13.6,2.84),L=3.30,H=.44)
    for x,a,b in ((-7,0,14),(7,14,0)):
        P.wall((x,a),(x,b),0,8.,seed=11,band='wave')
    P.put(inside.ceiling,(-7,0,8.),w=14.,d=14.,beams=4)
    landing(P,-7,0,0,14.,3.2)
    for s in (-1,1):
        for j in range(2):
            x = -7 if s<0 else 1.55
            landing(P,x,3.2+j*5.4,0,5.45,5.4)
        P.wall((s*1.55,3.2 if s<0 else 14),(s*1.55,14 if s<0 else 3.2),-depth,depth,band=None)
    P.put(outside.flight,(0,3.2,-depth),PI,h=depth,w=2.58,cheeks=.24,dish=.024)
    P.put(outside.flags,(-1.55,3.2,-depth),w=3.1,d=10.8)
    # Service gallery reached at the third mark. Five tests of the door die.
    landing(P,-7,0,3.31,14.,2.1)
    from lamp import works_ladder
    P.put(works_ladder,(2.,2.22,0.),PI,h=3.31)
    for x in (-5.73,-2.77,2.77,5.73):
        P.put(outside.pier,(x,1.8,0),h=2.89,w=.53,core=True)
    for j in range(5):
        x = -5.6+2.8*j
        P.put(engines.gate_leaf,(x+.93,.19,3.31),PI,w=1.86,h=2.85,
              subject=pictures.SUBJECTS[j],ports=(j==1))
    # A swimmer can go below the gate even when the upper path is shut.
    P.put(apron,(0,13.94,.04),w=3.28,h=.89,d=.69)
    P.put(halls.passage,(0,14.,-depth),L=5.,w=3.1,h=2.46,worn=True,reveal=(2.37,.48))
    for y in (13.95,16.5,18.98):
        P.put(halls.architrave,(-1.62,y,-1.14),L=3.24,w=.46,h=.48)
        for s in (-1,1):
            P.put(outside.pier,(s*1.4,y,-depth),h=2.18,w=.42,core=True)
    P.put(outside.flags,(-1.53,14,-depth+.024),w=3.06,d=5.,worn=1.34)
    for s in (-1,1):
        for y in (15.26,17.73):
            P.put(pictures.tablet,(s*1.49,y,-2.83),-s*PI/2,w=1.61,h=.96,subject='fish',wet=False,mirror=s<0,t=.09)
    P.chamber('Bell',4.26,6.,5.72,at=(-2.13,19),z=-depth,s=dict(doors=((2.13,2.62,2.45),)))
    P.put(outside.flight,(0,24.25,-depth),h=2.98,w=2.08,cheeks=.28,going=.27,dish=.023,cracked=True)
    P.put(wells.deck,(-2.11,24.25,-.27),w=4.22,d=.75)
    P.put(pictures.tablet,(0,24.77,-.22),w=2.67,h=2.43,subject='bird',invert=True,carving=.15)
    for s in (-1,1):
        P.put(outside.pier,(s*1.66,24.57,-depth),w=.45,h=5.71,core=True)
        P.put(wells.ribbon,(s*2.05,21.01 if s<0 else 24.99,.64),-s*PI/2,L=3.98)
        P.put(ruins.coping_roots,(s*1.17,24.74,2.065),width=.53,height=.37,drop=1.55,spread=1.04,seed=5+s)
        P.put(ruins.moss_skin,(s*1.29-.78,24.37,2.44),L=1.56,
              way=((.36,0),(0,0),(-.04,-.49),(.16,-.52)),much=.38,seed=7+s,ragged=True)
        for y in (21.26,23.42):
            P.put(outside.pier,(s*2.03,y,-depth),w=.42,h=5.72,core=True,seed=3)
        P.put(halls.architrave,(s*2.,21.03 if s<0 else 24.91,1.92),-s*PI/2,L=3.88,h=.49,w=.57)
        P.put(pictures.tablet,(s*1.98,22.34,-.29),-s*PI/2,w=1.52,h=2.08,
              subject='serpent',mirror=s<0,wet=False)
        P.put(engines.gauge,(s*1.69,24.26,-.28),h=1.85,marks=5)
    P.put(halls.architrave,(-2.13,24.6,2.06),L=4.26,h=.42)
    P.put(outside.frieze,(-1.39,24.63,-.48),L=2.78,H=.41)
    P.put(water.grille,(1.96,21.7,-depth),-PI/2,w=1.35,h=2.)
    # Height signs, gate, answer wheel and a choice of two weights.
    P.put(water.sluice,(0,12.82,-.58),w=3.18,h=3.55)
    P.put(halls.architrave,(-2.3,12.28,3.),L=4.6,w=.4,h=.59)
    P.put(engines.bearing,(0,11.93,3.28),reach=.35)
    P.put(engines.wheel,(0,11.93,3.28),r=1.62)
    P.put(pictures.tablet,(0,13.76,4.48),w=6.94,h=3.22,subject='river')
    for i,s in enumerate((-1,1)):
        P.put(outside.pier,(s*1.95,12.79,0),h=3.42,w=.75,core=True)
        P.put(outside.newel,(s*1.95,12.79,3.42),w=.47,h=.7)
        P.put(engines.gauge,(s*5.99,13.76,0),h=5.8,marks=10,seed=2*i)
        x = 4.16*s
        P.put(engines.bearing,(x,12.79,6.39),reach=1.23)
        P.put(engines.pulley,(x,12.79,6.39))
        P.put(engines.tackle,(x,12.79,6.39),length=1.61+i*2.15)
        P.put(engines.load,(x,12.79,3.36-i*2.15))
        P.put(fittings.firebowl,(s*3.15,9.22,0),r=.51,h=1.35)
        for y in (3.01,7.59,11.25):
            P.put(outside.pier,(s*6.17,y,0),w=.85,h=7.93,core=True)
        P.put(halls.architrave,(s*6.17,0,7.37),PI/2,L=14.,h=.66)
        P.put(outside.wall_creeper,(s*3.54-1.6,13.99,5.88),L=3.2,h=2.16,seed=14+s)
        for z in (1.03,5.81):
            P.put(wells.ribbon,(s*6.92,0 if s<0 else 14,z),-s*PI/2,L=14.)
            if s>0 or z>3:
                P.put(wells.ribbon,(-6.95 if s<0 else 3.48,13.91,z),L=3.47)
            else:
                P.put(wells.ribbon,(-6.95,13.91,z),L=1.38)
    P.put(halls.architrave,(-7.,.44,6.19),L=14.,h=.58)
    P.put(wells.ribbon,(-6.97,2.18,2.99),L=13.94)
    for j in range(6):
        P.put(outside.pier,(-6.82+j*2.728,.38,3.31),h=2.89,w=.38,core=True)
    # The tipping trough can be reset from the dry control ledge.
    P.put(water.trough,(-5.84,5.32,1.34),PI/2,L=2.)
    for y in (4.14,6.5):
        P.put(apron,(-5.84,y-.15,1.39),w=.64,h=1.39,d=.3)
    for j in range(3): P.put(water.gutter,(-6.,5.32,8.-2*j),L=2.)
    P.put(engines.socket,(-4.52,5.42,.68))
    P.put(engines.lever,(-4.52,5.42,.68))
    for x in (-1.52,1.52):
        P.put(apron,(x,8.05,-.027),w=.17,d=2.65,h=.27)
    for i in range(3):
        y = 8.1+i*.83
        P.put(engines.plate,(0,y,.011),w=2.86,d=.823,h=.2,subject=pictures.SUBJECTS[i])
    for j,y in enumerate((10.03,8.79,6.23,4.89,3.91)):
        P.put(pictures.tablet,(6.81,y,1.25),-PI/2,subject=pictures.SUBJECTS[j],w=1.08 if j<3 else .86,h=1.48)
    for i,s in enumerate((-1,1)):
        P.put(fittings.low_table,(s*4.2,.82,0),PI,L=2.22,w=.77,h=.66,as_='gifts-'+str(i+1))
    vessels(P,[(s*x,y,0.) for s in (-1,1) for x,y in
               ((6.23,.89),(2.18,.92),(5.4,8.88),(6.37,12.53),(4.74,1.93),(3.85,7.47))])
    P.zone('entry',(-6.96,.04,0),(6.96,3.18),7.85)
    P.zone('east',(1.55,3.2,0),(6.95,13.94),7.85)
    P.zone('west',(-6.95,3.2,0),(-1.55,13.94),7.85)
    P.use('start',(0,1.98,0),(2.,1.),'the return stair')
    P.use('set',(-3.56,5.6,0),(1.,1.),'the lever')
    P.use('see',(3.81,11.23,0),(1.,1.),'read the weight')
    P.use('air',(0,19.98,-depth),(1.,1.),'air above the pool')
    P.info = info('The measuring gate','A wheel and marked weights control the flow. A channel passes under the gate to a breathing well.',
                  [[0,1.85,0],[3.82,2,0],[3.82,7.86,0],[4.35,10.62,0]])
    P.lights = [light((0,6.82,7.36),'a slit in the ceiling',2050,15.),
                light((0,10.4,4.71),'light from the gate',630,10.,True),
                light((0,14,-1.8),'light through the tunnel',110,8.),
                light((cx,cy,3.47),'the cistern inlet',420,7.,True),
                light((0,22,1.8),'the breathing well',380,7.)]
    P.views = {'the measuring gate':((.78,5.29,1.61),(0,12.9,3.28),18),
               'from the scales':((-3.43,11.53,1.63),(.8,4.39,1.25),17),
               'the cistern':((cx,14.47,1.67),(cx,18.67,.83),16),
               'the throat':((0,11.,-1.64),(0,19.9,-2.05),18),
               'at the air well':((.58,20.06,.46),(-.19,24.29,.26),16)}
    return P
