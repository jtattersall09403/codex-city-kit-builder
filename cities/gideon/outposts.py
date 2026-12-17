"""Masonry adapted to the two satellite sites."""
from streets import *
import register

def drum(f):
 B=f.box
 n=20
 for j in range(n):
  a=j*tau/n
  with f.at(a=a):
   if j not in [0,1,19]:
    B('splash',0,-4.01,-.565,1.388,1.387,2.382,.022,True)
    B('patina',0,-4.01,.731,1.386,1.331,.252,.013,True)
    B('oldstone',0,-4.01,3.991,1.317,1.085,6.366,.009,True)
    if j%3==1:
     B('shadow',0,-4.56,4.103,.173,.051,1.472)
     B('freestone',0,-4.582,3.358,.546,.283,.152,.021)
     for s in [-1,1]:B('patina',s*.171,-4.568,4.072,.162,.206,1.392,.014)
    if j%4==2:
     B('oldstone',0,-4.811,2.424,.818,.981,5.712,.027,True)
     B('patina',0,-4.803,5.321,.941,1.123,.192,.019)
   if j in [19,0,1]:B('oldstone',0,-4.01,5.684,1.334,1.07,3.081,.013)
   B('patina',0,-4.05,7.246,1.431,1.297,.251,.014)
   # a collapsed gallery with surviving floor sockets and corbels
   for s in [-1,1]:
    B('freestone',s*.335,-4.585,6.808,.268,.426,.633,.019)
    B('patina',s*.335,-4.715,7.029,.341,.437,.196,.015)
   if j not in (2,3,4,5,6):
    B('oldstone',0,-4.038,7.805,1.366,1.117,.911,.01)
    B('freestone',0,-4.12,8.286,1.432,1.259,.163,.019)
    if j%4!=3:
     h=2.184 if j in (8,9,10,12,13,14) else 1.13+1.913*(.5+.5*cos(a*3))
     B('oldstone',-.376,-4.071,8.31+h/2,.724,.897,h,.016)
     B('patina',-.376,-4.071,8.376+h,.768,.941,.154,.02)
     if j in (8,9,12,13):
      f.arch('freestone',.298,-4.06,10.387,.426,.19,.851,9,.586)
      B('oldstone',0,-4.03,11.217,1.327,.885,.481,.015)
   if j in (6,7,8,9,10,11,12,13,14,15):
    # helical stair remnants in the ruin
    for k in [0,1]:
     with f.at(a=k*pi/n):
      z=(j-6)*.326+k*.163
      B('patina',0,-2.718,z,.576,1.707,.178,.014,True)
     if j%2==0:B('oak',0,-2.72,(j-6)*.163-.078,.231,.262,(j-6)*.326+.11,.01)
 for s in (-1,1):
  B('oldstone',s*1.706,-3.874,2.421,.989,1.082,4.961,.018,True)
  for j in range(6):B('patina',s*1.396,-4.519,.249+.414*j,.448,.51,.408,.02)
 f.arch('patina',0,-4.095,2.526,1.19,.512,1.537,17,1.576)
 f.arch('ivory',0,-4.795,2.526,1.19,.124,.313,17,1.572)
 B('flags',0,-3.591,-.147,2.678,4.566,.278,.018,True)
 f.turn('flags',0,0,[(-.316,3.711),(.027,3.711)],20)
 f.hit(0,0,-.109,5.48,5.48,.241)

def fragments(f):
 for i in range(30):
  with f.at(f.r.uniform(-2,2),f.r.uniform(-1,1),f.r.uniform(-.086,.071),f.r.uniform(0,pi)):
   f.box(f.r.choice(['patina','oldstone','freestone']),0,0,.038,f.r.uniform(.18,.97),f.r.uniform(.14,.684),f.r.uniform(.145,.607),.027)

def register_parts(lib):
 lib.update(WatchDrum=drum,Rubble=fragments)
def rebuild(lib,house,at,put):
 register_parts(lib)
 A=at(*register.place(139.21875,-171.5647,'Watch'),0,'Watch',7.16)
 A('WatchDrum')
 for j in range(6):
  a=pi*.34*j+.17
  A('Ivy',4.601*sin(a),-4.601*cos(a),8.348 if j not in (1,2) else 7.311,a,.783,1,1.9 if j%2 else 1.26)
  if j not in (0,5):A('Rubble',5.967*sin(a),-5.967*cos(a),-.015,a)
 A('Ruin',-6.44,-5.949,-.169,-.54,.81,.83,.46)
 A('Shard',6.561,-4.502,-.142,.659,.72,.71,.76)
 B=at(*register.place(104,34,'Giovesse'),0,'Giovesse',18.0)
 for x,y,a in ((-7.2,-8.774,.116),(12.722,-8.885,-.089),(6.728,8.99,3.39),(-8.175,8.119,1.525)):
  B('RuinScree',x,y,-.099,a)
 for i in (-1,1):
  B('Ivy',i*5.058,-10.79,5.278,0,1,1,2.14)
  B('Ivy',i*2.787,-10.95,4.788,0,.81,1,1.56)
  B('Ruin',i*5.125,5.681,-.111,.095*i,.711,.783,.754)
 B('Stair',0,5.32,0,0,1.33,1,1)
 B('Plinth',-5.09,-1.886,-.041)
 B('Hatch',-5.09,-1.886,-.041)
