from math import *
import json
from pathlib import Path
d=json.load(open('survey/district.json'))
v=json.load(open('survey/views.json'))
for i,home in enumerate(d['homes']):
 if home['name'].startswith('Giovesse hut'):
  n=home['name'][-1];x,y,z=home['centre'];a=home['yaw']
  def p(r,u,h):return [x+r*sin(a)+u*cos(a),y-r*cos(a)+u*sin(a),z+h]
  v['Hut'+n]=[p(11.77,-6.51,2.143),p(1.02,0,3.081),28.5]
  v['Porch'+n]=[p(5.427,.677,1.654),p(1.778,0,1.732),25]
 if home['name'].startswith('Reed'):
  n=home['name'].split()[-1]
  x,y,z,a=home['doors'][0]
  def p(r,u,h):return [x+r*sin(a)+u*cos(a),y-r*cos(a)+u*sin(a),z+h]
  v['Lodge'+n]=[p(8,.053,1.65),p(-2,0,3.042),27.3]
  v['Reed'+n]=[p(2.1,.63,1.61),p(-.21,-.34,1.36),27]
v.update(Turn=[[-132.75,39.5,4.26],[-123,35,3.27],26],Bollard=[[-87.46,-20.98,4.27],[-88.1,-16,3.002],29],Jetty=[[-111.3,.13,2.67],[-89,0,6.031],26],Piles=[[-105,-11,1.22],[-111,0,.88],25],Under=[[-151,32,.771],[-159,39,1.743],28])
Path('survey/views.json').write_text(json.dumps(v,indent=1))
