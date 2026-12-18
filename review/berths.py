"""Water clearance of the whole nominal footprint, location of nearest access and head space."""
from land import *
from district import rect
from shapely.ops import nearest_points
city=json.load(open('atlas/city.json'))
fleet=json.load(open('survey/fleet.json'))
bed=np.load('survey/height.npy')
wharf=[]
for k,x,y,z,a,who,u,v,w in city['layout']:
 if k=='Slip':wharf.append((rect(x-5.762*sin(a),y+5.762*cos(a),2.388,1.488,a),k,x,y,z-2.16,a))
 if k=="LowStage":wharf.append((rect(x-1.476*sin(a),y+1.476*cos(a),2.652,1.386,a),k,x,y,z-.552,a))
 if k in ('Ropewalk','Turn','Walk','Bank','Trestle'):
  dx,dy={'Turn':(3.32,3.32),'Bank':(4.8,6.8),'Trestle':(7.38,7.94)}.get(k,(3.2,4))
  wharf.append((rect(x,y,u*dx,v*dy,a),k,x,y,z,a))
report={}
for b in fleet:
 x,y,z=b['centre'];a=b.get('yaw',0);W=b['length'];D=b['beam']
 poly=rect(x,y,W,D,a)
 m=min(wharf,key=lambda p:poly.distance(p[0]))
 p,q=nearest_points(poly,m[0])
 u,v=np.mgrid[-W/2:W/2:complex(0,ceil(W/.079)),-D/2:D/2:complex(0,ceil(D/.079))]
 X=x+u*cos(a)-v*sin(a);Y=y+u*sin(a)+v*cos(a)
 depth=-map_coordinates(bed,[(y1-Y)*2,(X-x0)*2],order=1,mode='nearest')
 moorings=[i for i in city['layout'] if i[0].startswith('Painter') and i[5]==b['name']]
 conflicts=[other['name'] for other in fleet if other['name']!=b['name'] and poly.intersects(rect(*other['centre'][:2],other['length'],other['beam'],other.get('yaw',0)))]
 r=dict(minDepth=round(float(depth.min()),3),underKeel=round(float(depth.min()-b['draft']),3),samples=int(depth.size),access=m[1],separation=round(float(p.distance(q)),3),intersect=round(float(poly.intersection(m[0]).area),3),pierPoint=[q.x,q.y,m[4]],hullPoint=[p.x,p.y],moorings=len(moorings),otherHulls=conflicts)
 report[b['name']]=r
 print(b['name'],r['underKeel'],r['separation'],r['intersect'],np.round([q.x,q.y,p.x,p.y],1),r['moorings'],r['otherHulls'])
Path('Review/berths.json').write_text(json.dumps(report,indent=2))
