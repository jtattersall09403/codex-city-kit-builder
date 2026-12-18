"""Arcaded retaining wall, grade-fitted ceremonial flights, vented two-pitch roofs."""
from fabric import *
import backing,json
from pathlib import Path
from terrace_parts import retain, guard, parapet, tread, flight, cheek, pitched, register, plain
def place(lib,put,at,roads):
 trace=[]
 register(lib)
 A=at(0,0,0,'Upper terraces',0)
 # The platform pavement follows the ring road and leaves the bowed west and
 # east runs with an open ditch up to 1.2 m wide behind the rail. Flag those bays.
 parapet(A,[(-32.82,24,11.3),(-33.63,14,11.3),(-32.96,-6.5,11.3),(-31.77,-13.81,11.3),(-26,-18.332,11.3),(-14.3,-18.331,11.3),(-2.181,-18.476,11.3)],(),trace=trace,cap=True,walk=range(4))
 parapet(A,[(5.228,-18.45,11.3),(19.327,-18.101,11.3),(25.54,-17.764,11.3),(30.71,-15.73,11.3),(34.642,-9.531,11.3),(35.56,6.785,11.3)],(),trace=trace,cap=True,walk=range(30,35))
 parapet(A,[(12,34.97,11.3),(-2,33.82,11.3),(-17.91,32.93,11.3),(-25.493,31.14,11.3),(-31.726,27.988,11.3)],(),trace=trace)
 points=list(map(np.asarray,roads['Triumph']))
 import processional
 processional.build(lib,A,points)
 # The skew flight passes the retaining line 2.05 m below its west lantern
 # and 0.89 m beyond its east one. Both rail ends keep their surveyed bays.
 # 1.86 m is the stair cut in the platform lane beyond the cheek centre.
 seats=processional.returns(lib,A,points,{-1:((-14.3,-18.331),(-2.181,-18.476)),1:((19.327,-18.101),(5.228,-18.45))},plain,1.86)
 # Both flank yards read empty from the town. Seat the blind arches and give
 # the Pilgrim court side a font on the cheek below its first arch.
 def flank(k,i,station,sign,out,turn=0):
  v=(points[i+1]-points[i])[:2];v=v/hypot(*v)
  x,y=points[i][:2]+v*station+sign*out*np.array([v[1],-v[0]])
  A(k,x,y,2.5,atan2(v[1],v[0])-pi/2+sign*pi/2+turn)
 for i,station,sign in [(4,4.786,-1),(4,4.786,1),(4,8.519,1),(1,6.186,-1),(1,6.186,1)]:flank('StoneSeat',i,station,sign,2.77)
 flank('WallFont',4,1.75,-1,2.64);flank('Grate',4,1.75,-1,4.407,pi/2)
 parapet(A,[(28.5,32.04,11.3),(23,34.97,11.3),(12,34.97,11.3)],(),trace=trace)
 # The bath return stands against the hill between the north and west runs.
 # Its blind bay is the last chord, so the settled roofs keep their seats.
 parapet(A,[(-31.726,27.988,11.3),(-32.82,24,11.3)],(),ivy=False,trace=trace,solid=True,lib=lib,walk=[54])
 chords=list(trace)
 # Excavate and mesh in front of both stair-head bays after every surveyed chord.
 trace.extend(seats)
 # Chord strips leave the hill standing outside a convex joint: 2 m of paved
 # mound behind Tenement 29 and the wedges at the Justice stair foot. Fan narrow
 # cuts round those joints, after the surveyed chords so roof seats keep their
 # indices. The lower North Rise flank beside the east joints stands on its own cheek wall.
 joints=[(-31.77,-13.81),(25.54,-17.764),(30.71,-15.73),(34.642,-9.531)]
 for x,y,z,a,d in chords:
  q=np.array([x,y])+[cos(a)*d/2,sin(a)*d/2]
  for u,v,w,b,e in chords:
   turn=atan2(sin(b-a),cos(b-a))
   if hypot(*(q-[u-cos(b)*e/2,v-sin(b)*e/2]))<.05 and turn>.05 and min(hypot(*(q-j)) for j in joints)<.05:
    n=int(np.ceil(turn/.14))
    trace.extend((*q,z,a+turn*k/n,0.) for k in range(1,n))
 return trace
def service(at):
 """Fixed fittings of the working back alleys under the service roofs.

 Each fit is a stock key and its distance along the house wall from the left
 verge. A rain butt stands on the house wall beside the gutter shoe. A rack of
 shelves, rail and hooks backs onto the retaining wall. A grated channel runs
 0.3 m off its foot. face is the measured wall face inside the roof seam.
 """
 for r in json.loads(Path('survey/backing.json').read_text()):
  W=r['front'];d0,d1=r['depths'];b=atan2(d1-d0,W);gap=r.get('face',.55)
  A=at(*r['origin'][:2],r['yaw'],r['house'],r['origin'][2])
  for k,X in r.get('fit',()):
   d=d0+(d1-d0)*X/W-gap
   if not .9<X<W-.75:raise ValueError((r['house'],k,'beyond the roof'))
   if k.startswith('Cistern'):
    # It stands 0.87 m proud. Keep 1.4 m clear for a body under the eaves.
    if d<2.4:raise ValueError((r['house'],k,'blocks the walk'))
    A(k,X,0,-.426,pi)
   elif k=='RimRack':
    # It takes 1.26 m off the wall face. Leave 2 m to walk past it.
    if d<3.2:raise ValueError((r['house'],k,'blocks the walk'))
    A(k,X+2.72*sin(b),d-2.72*cos(b),-.755,b)
   elif k.startswith('Catch'):A(k,X,d-.3,-.46,pi/2+b)
   else:raise ValueError((r['house'],k,'not a service fitting'))
