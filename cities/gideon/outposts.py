"""Masonry adapted to the two satellite sites."""
from streets import *
import register

import southwatch
from southwatch import drum

from outpost_parts import fragments, register_parts
def rebuild(lib,house,at,put):
 register_parts(lib)
 A=at(*register.place(139.21875,-171.5647,'Watch'),0,'Watch',7.16)
 # The place record has a rotted pier running out into the channel. Four
 # bays stand and the outer two are lost to the current.
 southwatch.article(A,bays=4,wreck=True)
 B=at(*register.place(104,34,'Giovesse'),0,'Giovesse',18.0)
 for x,y,a in ((-7.2,-8.774,.116),(12.722,-8.885,-.089),(6.728,8.99,3.39),(-8.175,8.119,1.525)):
  B('RuinScree',x,y,-.099,a)
 for i in (-1,1):
  B('Ivy',i*5.058,-10.79,5.278,0,1,1,2.14)
  B('Ivy',i*2.787,-10.95,4.788,0,.81,1,1.56)
  B('Ruin',i*5.125,5.681,-.111,.095*i,.711,.783,.754)
 B('Plinth',-5.09,-1.886,-.041)
 B('Hatch',-5.09,-1.886,-.041)
