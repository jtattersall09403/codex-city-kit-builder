"""Exact grid measures, parcel and road regression checks."""
from metrics import *
from district import rect
def footprints():
 parcels=[];problem=[]
 for item in site['homes']:
  x,y,z=item['centre'];n=item['name']
  if 'bays' in item:
   w,d=np.array(item['bays'])*3.2
   poly=rect(x,y,w,d,item['yaw'])
  else:poly=sh.Point(x,y).buffer(4.25)
  for name,q,neighbour in parcels:
   spec=item.get('party')
   if spec and neighbour and spec['run']==neighbour['run'] and abs(spec['slot']-neighbour['slot'])==1:
    gap=poly.distance(q);area=poly.intersection(q).area
    if gap>.00001 or area>.00001:problem.append((n,name,'incorrect party joint',gap,area))
    continue
   if name.startswith('Governor') and n.startswith('Governor'):continue
   if n.startswith('Cloister') and name=='Dibellaseum':continue
   if poly.distance(q)<1.16:problem.append((n,name,round(poly.distance(q),3),round(poly.intersection(q).area,3)))
  parcels.append((n,poly,item.get('party')))
 print('Envelope conflicts',problem)
 return problem
def coverage():
 results={}
 for name,line in site['roads'].items():
  samples=route(line);delta=np.diff(samples[:,:2],axis=0);d=np.linalg.norm(delta,axis=1)
  ok=d>.001;grades=abs(np.diff(samples[:,2])[ok]/d[ok])
  n=delta[ok]/d[ok,None]
  offsets={}
  for sign in [-1,0,1]:
   xy=samples[:-1][ok].copy()
   xy[:,:2]+=sign*.52*np.column_stack([-n[:,1],n[:,0]])
   offsets[sign]=conflicts(xy)
  results[name]=dict(length=round(d.sum(),2),maxSlope=round(degrees(atan(grades.max())),3),twoWay=offsets)
 print('Two-way issues',[(k,v['twoWay']) for k,v in results.items() if any(v['twoWay'].values())])
 return results
def areas():
 import finish
 from PIL import Image
 density_by_material={m: Image.open('materials/'+finish.substrate(m)+'.png').width for m in city['surfaces']}
 count=Counter(k for k,*_ in city['layout'])
 rows=[]
 for l in [0,1]:
  b=np.memmap('atlas/city%d.bin'%l,dtype='<f4',mode='r').reshape(-1,8)
  for k,info in city['pieces'].items():
   for m,i,n in info[str(l)]:
    v=b[i//32:i//32+n].reshape(-1,3,8).astype(float)
    d=v[:,1:]-v[:,:1]
    area=np.linalg.norm(np.cross(d[:,0,:3],d[:,1,:3]),axis=1)
    uv=abs(np.linalg.det(d[:,:,6:]));density=density_by_material[m]*np.sqrt(uv/np.maximum(area,1e-12))
    rows.append([k,l,m,n//3,count[k],int((area<1e-10).sum()),int((uv<1e-12).sum()),*np.round(np.quantile(density,[.05,.5,.95]),2)])
 with open('Review/texels.csv','w') as f:
  w=csv.writer(f);w.writerow(['key','lod','material','tris','copies','zeroArea','zeroUV','p05','p50','p95']);w.writerows(rows)
 print('collapsed',[v[:7] for v in rows if v[5] or v[6]][:20])
 return len(rows)
if __name__=='__main__':
 Path('Review/inspection.json').write_text(json.dumps(dict(conflicts=footprints(),routes=coverage(),groups=areas()),indent=1))
