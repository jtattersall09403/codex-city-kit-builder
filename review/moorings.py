"""Installed mooring lines and boarding gaps, measured on the packed city against catalogue sockets."""
import argparse,json,math
from pathlib import Path
import numpy as np
from embreex.rtcore_scene import EmbreeScene
from embreex.mesh_construction import TriangleMesh
def turn(a):
 c,s=math.cos(a),math.sin(a);return np.array([[c,-s,0],[s,c,0],[0,0,1.]])
def audit(atlas,survey,level=0,reach=14.):
 atlas,survey=Path(atlas),Path(survey)
 city=json.loads((atlas/'city.json').read_text());parts=json.loads((survey/'catalogue.json').read_text())
 fleet=json.loads((survey/'fleet.json').read_text())
 data=np.memmap(atlas/f'city{level}.bin',mode='r',dtype='<f4').reshape(-1,8)
 rows=city['layout']
 def mesh(row,local=False):
  k,x,y,z,a,_,*s=row
  v=np.concatenate([data[o//32:o//32+n,:3] for _,o,n in city['pieces'][k][str(level)] if n]).astype(float)
  return v if local else (v*s)@turn(a).T+[x,y,z]
 def place(row,p):return turn(row[4])@(np.array(p[:3])*row[6:])+row[1:4]
 # A mooring line carries two eye sockets. The scaled legacy painter has none and keeps its name.
 def line(k):return k.startswith('Painter') or sum(q[0]=='eye' for q in parts.get(k,{}).get('sockets',()))==2
 report={}
 for boat in fleet:
  name=boat['name'];c=np.array(boat['centre'][:2])
  own=[r for r in rows if r[5]==name]
  near=[r for r in rows if r[0] not in ('Land','Water') and not line(r[0]) and math.dist(r[1:3],c)<reach]
  bitts=np.array([place(r,q[1:4]) for r in near for q in parts.get(r[0],{}).get('sockets',()) if q[0].startswith('bitt')])
  solid=np.concatenate([mesh(r) for r in near]).astype('f')
  scene=EmbreeScene();TriangleMesh(scene,np.ascontiguousarray(solid.reshape(-1,3,3)))
  lines=[]
  for r in own:
   if not line(r[0]):continue
   eyes=[q[1:4] for q in parts.get(r[0],{}).get('sockets',()) if q[0]=='eye'] or [(0,0,0),(4,0,-.713)]
   p,q=[place(r,e) for e in eyes];t=mesh(r).reshape(-1,3,3);axis=(q-p)/np.linalg.norm(q-p);L=np.linalg.norm(q-p)
   # Section taken across the lead at mid run. A scaled legacy line is no longer round.
   w=t.reshape(-1,3);u=(w-p)@axis;m=w[abs(u-u[abs(u-L/2).argmin()])<.004]
   h=np.cross(axis,[0,0,1.]);h/=np.linalg.norm(h);n=np.cross(axis,h)
   wide,deep=np.ptp(m@h),np.ptp(m@n)
   cut=0
   for side in (-1,1):
    a=t.reshape(-1,3);d=(np.roll(t,side,axis=1)-t).reshape(-1,3)
    hit=scene.run(a.astype('f'),d.astype('f'),output=1);take=(hit['geomID']>=0)&(hit['tfar']<=1.)
    u=(a[take]+d[take]*hit['tfar'][take,None]-p)@axis
    cut+=int(((u>.17)&(u<L-.17)).sum())
   gaps=[float(np.linalg.norm(bitts-e,axis=1).min()) for e in (p,q)] if len(bitts) else [None,None]
   lines.append(dict(key=r[0],runM=round(float(math.dist(q[:2],p[:2])),3),fallM=round(float(abs(q[2]-p[2])),3),
    sectionMm=[round(wide*1000,1),round(deep*1000,1)],round=round(float(min(wide,deep)/max(wide,deep)),3),
    endToBittMm=[round(g*1000,2) for g in gaps],lowestM=round(float(t[:,:,2].min()),3),crossings=cut))
  row=dict(type=boat['type'],lines=lines)
  # A craft boarded from a stage or landing is recorded under its own piece key. Its shoe carries a step socket.
  hull=next((r for r in own if r[0]==boat['type']),None) if 'stage' in boat or 'landing' in boat else None
  shoes=[r for r in own if any(q[0]=='step' for q in parts.get(r[0],{}).get('sockets',()))]
  if hull:
   # Walked profile from the last supported tread to the hull centre line, 10 mm apart.
   a=hull[4];start=np.array(boat.get('stage') or boat['landing'])[:2]
   # The boarding station along the keel is where the shoe sits. Amidships without one.
   off=float((turn(-a)@np.subtract([*shoes[0][1:3],0],[*hull[1:3],0]))[0]) if shoes else 0.
   if 'stage' in boat:start=start+(turn(a)@[off,0,0])[:2]
   end=np.array(hull[1:3])+(turn(a)@[off,0,0])[:2];n=int(math.dist(start,end)/.01)+1
   xy=np.linspace(start,end,n);o=np.column_stack([xy,np.full(n,2.2)]).astype('f');d=np.tile(np.array([[0,0,-1]],'f'),(n,1))
   hit=scene.run(o,d,output=1);z=np.where(hit['geomID']>=0,2.2-hit['tfar'],-9.)
   wet=z<.05;run=best=0
   for w in wet:
    run=run+1 if w else 0;best=max(best,run)
   dry=z[~wet];step=float(np.abs(np.diff(dry)).max()) if len(dry)>1 else None
   row['boarding']=dict(shoe=bool(shoes),samples=n,openWaterMm=best*10,
    largestStepMm=round(step*1000) if step is not None else None,lowestTreadM=round(float(dry.min()),3) if len(dry) else None)
  report[name]=row
 return report
def failures(report,show=False):
 """Two round lines per vessel, both ends on a bitt, clear of every surface and the water, and a closed boarding gap."""
 bad=[]
 for name,row in report.items():
  for l in row['lines']:
   if show:print(name,l['key'],l['runM'],l['fallM'],l['sectionMm'],l['endToBittMm'],l['lowestM'],l['crossings'])
   if l['round']<.9 or max(g if g is not None else 9e9 for g in l['endToBittMm'])>1 or l['crossings'] or l['lowestM']<.1:bad.append((name,l['key']))
  if len(row['lines'])!=2:bad.append((name,'lines'))
  if 'boarding' in row:
   if show:print(name,row['boarding'])
   if row['boarding']['openWaterMm']>120:bad.append((name,'boarding'))
 return bad
if __name__=='__main__':
 cli=argparse.ArgumentParser(description=__doc__)
 cli.add_argument('--atlas',default='atlas');cli.add_argument('--survey',default='survey');cli.add_argument('--out',default='Review/moorings.json')
 cli.add_argument('--strict',action='store_true')
 args=cli.parse_args();report=audit(args.atlas,args.survey);bad=failures(report,True)
 Path(args.out).write_text(json.dumps(dict(vessels=len(report),failures=len(bad),failed=bad,berths=report),indent=1))
 print(len(report),'vessels',len(bad),'failures')
 if args.strict and bad:raise SystemExit(1)
