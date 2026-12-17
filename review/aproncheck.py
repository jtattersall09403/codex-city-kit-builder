"""Survey the return of a pavement from packed render triangles, proxy solids and terrain."""
import argparse,json
from pathlib import Path
from itertools import product
import numpy as np
import shapely as sh
from scipy.spatial import ConvexHull
from embreex.rtcore_scene import EmbreeScene
from embreex.mesh_construction import TriangleMesh
from fabric import frame

def evaluate(root,spec):
 city=json.loads((root/'city.json').read_bytes())
 buf=np.memmap(root/'city0.bin',mode='r',dtype='<f4').reshape(-1,8)
 names=set(spec['pieces'])
 if not names or names-set(city['pieces']):raise ValueError('Missing or unknown ground selector')
 scenes={k:EmbreeScene() for k in ('visible','kit','terrain')}
 meshes=[]
 x0,y0,x1,y1=spec['bounds']
 dx,dy=spec['pitch']
 if min(x1-x0,y1-y0,dx,dy)<=0 or (x1-x0)*(y1-y0)>2000000*dx*dy:raise ValueError('Invalid survey grid')
 x,y=np.meshgrid(np.arange(x0,x1,dx),np.arange(y0,y1,dy))
 area=sh.contains_xy(sh.Polygon(spec['walk']),x,y)
 if not area.any():raise ValueError('Survey has no walking samples')
 xyz=np.stack([x,y,np.full_like(x,spec['ceiling'])],-1).reshape(-1,3).astype('f')
 down=np.zeros_like(xyz);down[:,2]=-1
 def add(key,tri):
  keep=(tri[:,:,0].min(1)<=x1)&(tri[:,:,0].max(1)>=x0)&(tri[:,:,1].max(1)>=y0)&(tri[:,:,1].min(1)<=y1)
  if keep.any():meshes.append(TriangleMesh(scenes[key],np.ascontiguousarray(tri[keep],dtype='f')))
 for k,X,Y,Z,a,host,*size in city['layout']:
  if k not in names:continue
  obj=city['pieces'][k]
  R=frame(a).T
  for m,off,n in obj['0']:
   v=buf[off//32:off//32+n,:3]
   tri=((v*size)@R+[X,Y,Z]).reshape(-1,3,3)
   add('visible',tri)
   if k in spec['terrain']:add('terrain',tri)
  for hull in obj['hulls']:
   q=(np.array(list(product([-.5,.5],repeat=3)))*hull[3:6])@np.array(hull[6:]).reshape(3,3).T+hull[:3]
   v=(q*size)@R+[X,Y,Z]
   if v[:,0].min()>x1 or v[:,0].max()<x0 or v[:,1].max()<y0 or v[:,1].min()>y1:continue
   add('kit',v[ConvexHull(v).simplices])
 heights={}
 for key,rtc in scenes.items():
  ray=rtc.run(xyz,down,output=1)
  heights[key]=np.where(ray['geomID']>=0,xyz[:,2]-ray['tfar'],np.nan).reshape(x.shape)
 heights['collision']=np.fmax(heights['kit'],heights['terrain'])
 result=dict(samples=int(area.sum()),pitchMM=[round(dx*1000,3),round(dy*1000,3)])
 def peak(values,mask):
  arr=np.where(mask,np.abs(values),np.nan)
  if np.isnan(arr).all():return None
  i,j=np.unravel_index(np.nanargmax(arr),arr.shape)
  return dict(mm=round(1000*float(values[i,j]),3),start=[round(x[i,j],4),round(y[i,j],4)])
 for key,v in heights.items():
  result[key]=dict(misses=int(np.sum(area&~np.isfinite(v))),
                   across=peak(np.diff(v,axis=1),area[:,:-1]&area[:,1:]),
                   along=peak(np.diff(v,axis=0),area[:-1]&area[1:]))
 delta=heights['visible']-heights['collision']
 result['surfaceMinusCollision']=peak(delta,area)
 result['absolute95MM']=round(float(np.nanpercentile(np.abs(delta[area]),95))*1000,3) if np.isfinite(delta[area]).any() else None
 return result

def check(report,limits):
 for key in ('visible','kit','collision'):
  entry=report[key]
  if entry['misses']:raise ValueError(('Missing support',key,entry['misses']))
  for direction in ('along','across'):
   peak=entry[direction]
   if not peak or abs(peak['mm'])>limits[direction]:raise ValueError((key,direction,peak))
 if report['absolute95MM']>limits['p95'] or abs(report['surfaceMinusCollision']['mm'])>limits['maximum']:
  raise ValueError(('Surface fit',report['surfaceMinusCollision']))

if __name__=='__main__':
 cli=argparse.ArgumentParser(description=__doc__)
 cli.add_argument('spec',type=Path)
 cli.add_argument('--atlas',type=Path,default=Path('atlas'))
 args=cli.parse_args()
 spec=json.loads(args.spec.read_bytes())
 report=evaluate(args.atlas,spec)
 print(json.dumps(report,indent=2))
 if 'limitsMM' in spec:check(report,spec['limitsMM'])
