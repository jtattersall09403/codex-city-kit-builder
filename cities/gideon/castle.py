"""A raised bailey on an older battered podium. Independent fabric at the reed eaves."""
from fabric import *
def base(f):
 for z,h,w,d,m in [(-4.797,1.988,6.396,1.149,'splash'),(-2.226,3.197,6.391,.875,'oldstone'),(-.376,.758,6.4,1.048,'patina')]:
  f.box(m,0,0,z,w,d,h,.021,True)
 for x in (-2.664,2.664):
  f.box('oldstone',x,-.393,-2.497,.871,.739,5.033,.024,True)
  for h in [-4.372,-3.996,-1.63,-.346]:f.box('patina',x,-.473,h,.983,.888,.214,.023)
 f.arch('patina',0,-.475,-2.861,1.839,.284,.29,17,1.838)
 for s in [-1,1]:f.box('patina',s*1.978,-.491,-4.07,.288,.283,2.456,.014)
def register_parts(lib):
 lib['Scarp']=base
 lib.update(StairWing=wing_wall,StairWingLeft=lambda f:wing_wall(f,-1))
def build(A,lib):
 register_parts(lib)
 for s in (-1,1):
  for i in (-1,0,1,2):
   for k in ('Ruin','Scarp'):A(k,s*19.2,i*6.4,0,s*pi/2)
  for i in (-10,16.4):
   x=s*19.2
   for a in [0,pi/2,pi,3*pi/2]:
    A('Scarp',x+2.964*sin(a),i-2.964*cos(a),0,a)
   A('Keep',x,i,0,0,1,1,1.41 if (s<0)==(i<0) else 1.58)
   A('Creeper',x,i-3.548,12.63,0,1.547,1,3.67)
   A('Ivy',x+s*3.381,i-.688,10.16,s*pi/2,1.25,1,3.09)
  for x in (6.4*s,12.8*s):
   A('Ruin',x,-10,0,0,1,1,1.17)
   A('Scarp',x,-10)
   A('Ivy',x-.967,-11.109,5.731,0,1.236,1,2.251)
  A('Twyllbek',s*4.6,3.47,0,pi/2)
 A('Twyllbek',0,-10,0,0,1.42,1.52,1.43)
 for i in range(-2,3):
  for k in ('Ruin','Scarp'):A(k,i*6.4,16.4,0,pi)
 for i in range(-3,4):A('Shard',i*4.8,16.34,5.14)
 for s in (-1,1):
  A('Ruin',s*9.6,10.04,0,s*pi/2,1,1,1.38)
  A('Keep',s*5.44,12.98,0,0,1,1,1.31 if s==-1 else .93)
  A('Creeper',s*5.44,9.618,9.772,0,.87,1,2.865)
 A('Stele',0,4.8)

def wing_wall(f,side=1):
 # Outside face of one 2.4 m length of batter. Tops rise 1 in 2.
 for j in range(4):
  x=-.9+.6*j
  top=x*.5
  f.slab('oldstone',[(x-.305,-1.9),(x+.305,-1.9),(x+.305,top+.15),(x-.305,top-.15)],0,.408)
  f.slab('patina',[(x-.294,top-.258),(x+.294,top+.036),(x+.294,top+.233),(x-.294,top-.061)],-.017*side,.527)
  if j%2==0:
   f.box('freestone',x,-.209*side,top-.678,.448,.26,.77,.021)
   f.box('basalt',x,-.253*side,top-.344,.552,.316,.139,.019)
 f.box('splash',0,.029*side,-3.031,2.404,.455,2.29,.013)
 f.socket('low',-1.2,0,-.6);f.socket('high',1.2,0,.6)
def flanks(A):
 for i in range(4):
  for s in [-1,1]:
   A('StairWing' if s==1 else 'StairWingLeft',2.541*s,1.2+2.4*i,.759+1.2*i,pi/2)
