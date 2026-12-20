"""Check every load door, hatch and gallery casement from both sides. Run from a prepared site.

python src/door_pairs.py atlas/rooms --out Review/door-pairs.json --strict
The street side sweeps an actor from 2.25 m outside to the leaf on the visible
exterior. The room side sweeps from the arrival back to the same leaf. A hatch
uses the deck or court beside its frame and the marker below it. Reports the
facing, sill step and scale of each pair. Does not test the load link itself.
"""
from pathlib import Path
import argparse,json,math
import numpy as np
from headroom import frame,RADIUS,STEP
import roomcheck

def read(p):return json.loads(Path(p).read_text())
def near(atlas,city,points,reach=3.5):
 """Visible triangles within reach of any door, both of its floors included."""
 v=np.memmap(atlas/'city0.bin',mode='r',dtype='<f4').reshape(-1,8)
 points=np.asarray(points,float);parts=[];size={}
 for key,x,y,z,a,g,u,t,w in city['layout']:
  if key not in size:
   box=np.array([[v[i//32:i//32+n,:3].min(0),v[i//32:i//32+n,:3].max(0)] for _,i,n in city['pieces'][key]['0']] or [[[0]*3]*2])
   size[key]=float(np.linalg.norm(np.abs([box[:,0].min(0),box[:,1].max(0)]).max(0)))
  if np.min(np.linalg.norm(points[:,:2]-[x,y],axis=1))>reach+size[key]*max(u,t,w):continue
  M=(np.diag([u,t,w])@frame(a).T).astype('f')
  for _,i,n in city['pieces'][key]['0']:
   tri=(v[i//32:i//32+n,:3]@M+np.array([x,y,z],'f')).reshape(-1,3,3)
   # A door can be over the corner of a long floor triangle. Use the
   # distance to its bounds, retaining the original face for the ray test.
   lo,hi=tri.min(1),tri.max(1)
   keep=np.zeros(len(tri),dtype=bool)
   for point in points:
    gap=np.maximum(np.maximum(lo-point[:3],point[:3]-hi),0)
    keep|=(np.square(gap[:,0])+np.square(gap[:,1])<=reach**2)&(gap[:,2]<=2.6)
   if keep.any():parts.append(tri[keep])
 return np.concatenate(parts)

def outside(kind,pose):
 x,y,z,a=pose
 if kind=='Hatch':
  # Stand beside the frame on any of four sides. One clear side is a usable return.
  return {f'side{j}':[[x+1.05*math.sin(a+j*math.pi/2),y-1.05*math.cos(a+j*math.pi/2),z]]*2 for j in range(4)}
 # A gallery is shallower than a street approach. Stand once at its casement.
 return {'approach':[[x+d*math.sin(a),y-d*math.cos(a),z] for d in ((.62,.62) if kind=='Casement' else (2.25,.62))]}

def ground(tri,lines,foot=.04):
 """Worst floor error along each line. A foot spans a board gap, so each
 station keeps the highest of three hits 40 mm apart along the walk."""
 scene=roomcheck.EmbreeScene();mesh=roomcheck.TriangleMesh(scene,np.asarray(tri,'f'));out={}
 for k,(p,q) in lines.items():
  p,q=np.array(p,float),np.array(q,float);n=max(2,int(np.linalg.norm(q-p)/.05)+1)
  v=(q-p)/max(np.linalg.norm(q-p),1e-9) if np.linalg.norm(q-p)>1e-6 else np.array([1.,0,0])
  s=(p+(q-p)*np.linspace(0,1,n)[:,None])[:,None,:]+v*np.array([-foot,0,foot])[None,:,None]+[0,0,STEP]
  t=scene.run(s.reshape(-1,3).astype('f'),np.tile([0,0,-1.],(n*3,1)).astype('f'),output=1)['tfar'].reshape(n,3).min(1)
  out[k]=None if not np.isfinite(t).all() or t.max()>50 else round(float((STEP-t)[abs(STEP-t).argmax()]),4)
 return out

def inside(r):
 """Room-side lines by slot. A room transform points in as its exterior pose points out."""
 x,y,z,a=r['transform'];u,v,w,b=r['arrival']
 lines={r['slot']:[[u,v,w],[x+.62*math.sin(a),y-.62*math.cos(a),w]] if r['door']=='Leaf' else [[u,v,w]]*2}
 for j,g in enumerate(r['galleries'],1):
  x,y,z,a=g['transform'];s=r['checks']['gallery' if j==1 else f'gallery{j}']
  lines[g['slot']]=[s,[x+.62*math.sin(a),y-.62*math.cos(a),s[2]]]
 return lines

def run(root,atlas,strict=False):
 rooms=read(root/'index.json');city=read(atlas/'city.json')
 doors=[]
 for name,r in rooms.items():
  doors.append((r['shell'],r['slot'],r['door'],r['exteriorPose'],r['transform'],r.get('doorScale')))
  for g in r['galleries']:doors.append((r['shell'],g['slot'],'Casement',g['exteriorPose'],g['transform'],g.get('scale')))
 tri=near(atlas,city,[d[3][:3] for d in doors])
 report=dict(agent=dict(radius=RADIUS,step=STEP),doors={},
   scope='Visible geometry only. Exterior sweep from 2.25 m to 0.62 m outside each leaf, one stand 0.62 m outside each gallery casement and 1.05 m beside each hatch. Interior sweep from the arrival or gallery station to 0.62 m inside the leaf. Excludes moving leaves, load links and game navigation.')
 inner={}
 for name,r in rooms.items():
  folder=root/r['shell'];local=read(folder/'atlas/city.json')
  inner.update(roomcheck.direct(roomcheck.geometry(folder/'atlas',local,'render'),inside(r)))
 outer=roomcheck.direct(tri,{slot+'|'+k:v for shell,slot,kind,pose,*_ in doors for k,v in outside(kind,pose).items()})
 floors=ground(tri,{slot+'|'+k:v for shell,slot,kind,pose,*_ in doors for k,v in outside(kind,pose).items()})
 for shell,slot,kind,pose,transform,scale in doors:
  r=next(v for v in rooms.values() if v['shell']==shell)
  ext={k:v for k,v in outer.items() if k.rsplit('|',1)[0]==slot}
  best=min(ext.values(),key=lambda v:(not v['clear'],v['floorError'] is None,abs(v['floorError'] or 9)))
  if kind!='Hatch':best=dict(best,floorError=floors[slot+'|approach'])
  side=inner[slot]
  arrival=r['arrival'] if kind!='Casement' else None
  row=dict(shell=shell,kind=kind,exteriorPose=pose,transform=transform,scale=scale,
    exterior=dict(clear=best['clear'],floorError=best['floorError'],contacts=best['contacts'][:1],sides=sum(v['clear'] and v['supported'] for v in ext.values()) if kind=='Hatch' else None),
    interior=dict(clear=side['clear'],floorError=side['floorError'],contacts=side['contacts'][:1]))
  if kind=='Leaf':
   row['arrivalGap']=round(math.dist(arrival[:2],transform[:2]),3)
   row['arrivalRise']=round(arrival[2]-transform[2],3)
   row['facing']=round(math.cos(arrival[3]-transform[3]),4)
  if kind=='Hatch':row['drop']=round(transform[2]-arrival[2],3)
  issues=[]
  if not best['clear']:issues.append('exterior body')
  # A threshold may sit one actor step above its street. A hatch needs level deck.
  if best['floorError'] is None or abs(best['floorError'])>(.24 if kind=='Hatch' else STEP):issues.append('exterior floor')
  if not side['clear']:issues.append('interior body')
  if side['floorError'] is None or abs(side['floorError'])>.24:issues.append('interior floor')
  if kind=='Leaf' and (row['facing']>-.999 or not .6<row['arrivalGap']<2.2 or abs(row['arrivalRise'])>.12):issues.append('arrival pose')
  if kind=='Casement' and abs(transform[2]-pose[2]-(r['transform'][2]-r['exteriorPose'][2]))>.05:issues.append('gallery level')
  row['issues']=issues;report['doors'][slot]=row
 report['totals']=dict(doors=len(doors),clear=sum(not d['issues'] for d in report['doors'].values()),
   kinds={k:sum(d['kind']==k for d in report['doors'].values()) for k in ('Leaf','Hatch','Casement')})
 return report

if __name__=='__main__':
 cli=argparse.ArgumentParser(description=__doc__)
 cli.add_argument('root',type=Path);cli.add_argument('--atlas',type=Path,default=Path('atlas'))
 cli.add_argument('--out',type=Path,default=Path('Review/door-pairs.json'));cli.add_argument('--strict',action='store_true')
 args=cli.parse_args()
 report=run(args.root,args.atlas)
 args.out.write_text(json.dumps(report,indent=1,allow_nan=False)+'\n')
 for slot,d in report['doors'].items():
  if d['issues']:print(slot,d['shell'],d['issues'],d['exterior']['floorError'],d['interior']['floorError'])
 print(report['totals'])
 if args.strict and report['totals']['clear']!=report['totals']['doors']:raise SystemExit(1)
