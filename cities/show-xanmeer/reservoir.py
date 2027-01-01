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
