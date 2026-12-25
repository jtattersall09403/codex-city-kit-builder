"""Compare two actual SSE exports. Run at the original city root after consolidate.py --export.

pack.py runs this for every transfer. --meshes names the modular mesh folder
when export.py wrote it outside Data, as the transfer staging does.
"""
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path
from tempfile import TemporaryDirectory
import finish
import argparse, csv, json, struct, subprocess, sys
import numpy as np
from tools.navmesh.nif import Nif, collision, _Reader
from consolidate import LAND, KEEP, cell, rotation, costs

def load(path):
 return json.loads(path.read_text())

class Site:
 def __init__(self,path,root=None):
  self.path=path
  src=load(path/'atlas/city.json')
  self.lib=src['pieces'];self.rows=src['layout']
  refs=load(path/'survey/placements.json')
  self.refs={i:r for i,r in zip((j for j,t in enumerate(self.rows) if t[0] not in LAND),refs,strict=True)}
  self.root=Path(root) if root else path/'Data/meshes/Argonia/Gideon'
  with (path/'Review/readback.csv').open() as f:self.csv={r['mesh']:r for r in csv.DictReader(f)}
  for i,r in self.refs.items():
   k,x,y,z,a,g,*s=self.rows[i]
   assert [r['position'],r['yaw'],r['section']]==[[x*70,y*70,z*70],-a,g],(path,i,'stale placement')
   assert r['mesh']=='ARGGid'+k or r['mesh'].startswith('ARGGid'+k+'_')
 def report(self):
  result=costs(self.rows,self.lib)
  for d,suffix in enumerate(['','_lod_0']):
   meshes=Counter(
    r['mesh']+suffix for i,r in self.refs.items() if self.lib[self.rows[i][0]][str(d)])
   assert result[f'triangles{d}']==sum(int(self.csv[m]['tris'])*n for m,n in meshes.items())
   assert result[f'shapes{d}']==sum(int(self.csv[m]['shapes'])*n for m,n in meshes.items())
   for m in meshes:
    assert float(self.csv[m]['minHalfUVArea2'])>0
    assert int(self.csv[m]['bytes'])==(self.root/(m+'.nif')).stat().st_size
   result[f'referencedMiB{d}']=sum(int(self.csv[m]['bytes']) for m in meshes)/2**20
   result[f'bases{d}']=len(meshes)
  return result
 def sockets(self,i):
  k,x,y,z,a,_,u,v,w=self.rows[i]
  for role,X,Y,Z,b in self.lib[k]['sockets']:
   yield role,np.r_[rotation(a)@[X*u,Y*v,Z*w]+[x,y,z],np.cos(a+b),np.sin(a+b)]

# This is the specific unskinned SSE BSTriShape layout written by writer.cpp.
VERTEX=np.dtype([('xyz','<f4',3),('bx','<f4'),('uv','<f2',2),('normal','u1',3),('by','u1'),('tangent','u1',3),('bz','u1')])

PAINTED=np.dtype(VERTEX.descr+[('rgba','u1',4)])

def check_surface(n,raw,offset,mat,painted):
 """Only masked vegetation has double-sided shading and an alpha test."""
 shader=n.i32(offset+92)
 if not 0<=shader<len(n.types) or n.types[shader]!='BSLightingShaderProperty':
  raise ValueError((mat,'invalid lighting shader'))
 card=mat in finish.CUTOUTS
 flags=struct.unpack_from('<II',raw,n.offsets[shader]+16)
 expected=0x8001 | (0x20 if painted else 0) | (0x10 if card else 0)
 if flags!=(0x80000301,expected):raise ValueError((mat,'unexpected shader flags',flags))
 alpha=n.i32(offset+96)
 if card:
  if not 0<=alpha<len(n.types) or n.types[alpha]!='NiAlphaProperty':
   raise ValueError((mat,'missing cutout property'))
  if struct.unpack_from('<HB',raw,n.offsets[alpha]+12)!=(4844,127):
   raise ValueError((mat,'wrong cutout threshold or flags'))
 elif alpha!=-1:raise ValueError((mat,'unexpected alpha property'))
 return shader

@lru_cache(maxsize=40)
def decode(path):
 raw=path.read_bytes();n=Nif(raw);reader=_Reader(n)
 assert n.bsver==100 and n.user==12 and n.types[0]=='BSFadeNode'
 parts=defaultdict(list);shape=0
 for i,kind in enumerate(n.types):
  if kind not in n.GEOMETRY and i!=0:continue
  assert np.array_equal(reader.av_object(i)[0],np.eye(4))
  if not i:continue
  o=n.offsets[i];desc,nt,nv,size=struct.unpack_from('<QHHI',raw,o+100)
  painted=desc==0x3b00007650408
  dtype=PAINTED if painted else VERTEX
  assert kind=='BSTriShape' and n.u32(o+4)==0 and (painted or desc==0x1b00000650407)
  assert nt and nv and size==nv*dtype.itemsize+nt*6
  name=n.strings[n.i32(o)]
  assert name.endswith(str(shape))
  mat=name[:-len(str(shape))];shape+=1
  shader=check_surface(n,raw,o,mat,painted)
  tex=n.i32(n.offsets[shader]+40)
  assert 0<=tex<len(n.types) and n.types[tex]=='BSShaderTextureSet'
  offset=n.offsets[tex]+4
  for suffix in ['.dds','_n.dds']:
   length=n.u32(offset);offset+=4
   assert raw[offset:offset+length]==('textures\\Argonia\\Gideon\\'+finish.substrate(mat)+suffix).encode()
   offset+=length
  v=np.frombuffer(raw,dtype,nv,o+116)
  if mat in finish.STAINS and not painted:raise ValueError((mat,'missing pigment'))
  if painted:assert np.all(v['rgba'][:,3]==255)
  index=np.frombuffer(raw,'<u2',nt*3,o+116+nv*dtype.itemsize)
  assert np.isfinite(v['bx']).all() and np.isfinite(v['uv']).all()
  if mat in finish.CUTOUTS:
   # Atlas quarters cannot be translated through a repeat like tiled stock.
   if (v['uv']<0).any() or (v['uv']>1).any():
    raise ValueError((mat,'atlas coordinates outside the sheet'))
  parts[mat].append(v[index])
 c=collision(raw)
 assert not c.skipped
 return {m:np.concatenate(p) for m,p in parts.items()},c.tris,c.layers

def same_order(corners):
 """Triangles sorted by their corner positions, UVs and normals, so two orders of one set compare equal."""
 t=corners.reshape(-1,3)
 key=np.column_stack([np.ascontiguousarray(t[f]).view(np.uint8).reshape(len(t),-1) for f in ('xyz','uv','normal')])
 order=np.lexsort(key.reshape(len(t),-1).T[::-1])
 return t[order].reshape(-1)

def verify(a,b,groups,anchor):
 errors=Counter();unchanged={}
 def check(label,delta,tolerance):
  peak=float(np.max(abs(delta),initial=0))
  assert peak<=tolerance,(label,peak,j,group)
  errors[label]=max(errors[label],peak)
 assert len(groups)==len(b.rows)
 assert sorted(i for g in groups for i in g)==list(range(len(a.rows)))
 for j,group in enumerate(groups):
  t=b.rows[j]
  if len(group)==1:
   i=group[0]
   assert a.rows[i]==t
   if j in b.refs:
    assert a.refs[i]==b.refs[j]
    unchanged[b.refs[j]['mesh']]=t[0]
   continue
  assert t[6:]==[1,1,1] and b.refs[j]['type']=='STAT' and b.refs[j]['scale']==1
  assert all(a.refs[i]['type']=='STAT' and a.rows[i][0] not in KEEP and not a.rows[i][0].startswith('Mark')
             and a.rows[i][5]==t[5] and cell(a.rows[i],anchor)==cell(t,anchor) for i in group)
  for (role,p),(other,q) in zip((s for i in group for s in a.sockets(i)),b.sockets(j),strict=True):
   assert role==other
   check('socketMaxMetresOrDirection',p-q,1e-6)
  for lod,suffix in enumerate(['','_lod_0']):
   if not b.lib[t[0]][str(lod)]:
    assert not any(a.lib[a.rows[i][0]][str(lod)] for i in group)
    continue
   data,boxes,layers=decode(b.root/(b.refs[j]['mesh']+suffix+'.nif'))
   cursor=Counter();idx=0
   for i in group:
    if not a.lib[a.rows[i][0]][str(lod)]:continue
    ref=a.refs[i];parts,hulls,sides=decode(a.root/(ref['mesh']+suffix+'.nif'))
    rot=rotation(-ref['yaw']-t[4]);offset=rotation(-t[4])@np.subtract(ref['position'],b.refs[j]['position'])
    def move(points):return (points@rot.T)*ref['scale']+offset
    check('collisionMaxUnits',move(hulls)-boxes[idx:idx+len(hulls)],.002)
    assert np.array_equal(sides,layers[idx:idx+len(hulls)])
    idx+=len(hulls)
    for mat,old in parts.items():
     new=data[mat][cursor[mat]:cursor[mat]+len(old)];cursor[mat]+=len(old)
     assert np.array_equal(new['uv'],old['uv']),(mat,j,i,'half UV mismatch')
     check('positionMaxUnits',move(old['xyz'])-new['xyz'],.002)
     # Packed 8-bit directions are rounded again in the new local frame.
     check('normalMaxComponent',(old['normal']/127.5-1)@rot.T-(new['normal']/127.5-1),.014)
     # The writer averages tangents over each vertex. Where faces meet at an apex the sum
     # nearly cancels and rounding is amplified: on Gideon 10 of 45 million corners, all at
     # one pinnacle tip, reach .06. Those are counted. Anything past .08 is a real change.
     def bitangent(v):return np.column_stack((v['bx'],v['by']/127.5-1,v['bz']/127.5-1))
     for field,delta in [('tangent',(old['tangent']/127.5-1)@rot.T-(new['tangent']/127.5-1)),
                         ('bitangent',bitangent(old)@rot.T-bitangent(new))]:
      check(field+'MaxComponent',delta,.08)
      errors[field+'CornersOver04']+=int((abs(delta).max(1,initial=0)>.04).sum())
     errors['groupedCorners']+=len(old)
   assert idx==len(boxes) and cursor=={k:len(v) for k,v in data.items()}
 for key,kind in unchanged.items():
  for suffix in ['','_lod_0']:
   name=key+suffix
   if name not in a.csv:continue
   if b.lib[kind].get('cut'):
    # A cut piece holds the same triangles in another order and more shapes. Compare them as sets.
    old,oldboxes,oldlayers=decode(a.root/(name+'.nif'));new,boxes,layers=decode(b.root/(name+'.nif'))
    assert np.array_equal(oldboxes,boxes) and np.array_equal(oldlayers,layers) and old.keys()==new.keys(),name
    for mat in old:
     x,y=same_order(old[mat]),same_order(new[mat])
     assert len(x)==len(y),(name,mat)
     for field in ('xyz','uv','normal'):assert np.array_equal(x[field],y[field]),(name,mat,field)
     def frame(v):return np.column_stack(((v['tangent']/127.5-1),v['bx'],v['by']/127.5-1,v['bz']/127.5-1))
     delta=frame(x)-frame(y)
     check('cutTangentMaxComponent',delta,.08)
     errors['cutCorners']+=len(x);errors['cutCornersOver04']+=int((abs(delta).max(1,initial=0)>.04).sum())
   else:
    assert (a.root/(name+'.nif')).read_bytes()==(b.root/(name+'.nif')).read_bytes(),name
 assert [r for r in a.refs.values() if r['slot']]==[r for r in b.refs.values() if r['slot']]
 return errors

def views(path,cameras,origin):
 # Use the same budget model, with a temporary Review so neither site's
 # existing inspection outputs are overwritten or mistaken for this run.
 with TemporaryDirectory() as tmp:
  root=Path(tmp);(root/'Review').mkdir()
  (root/'atlas').symlink_to((path/'atlas').resolve(),target_is_directory=True)
  (root/'survey').symlink_to(cameras.resolve(),target_is_directory=True)
  script=Path(__file__).with_name('budget.py').resolve()
  subprocess.run([sys.executable,str(script),'--anchor',*map(str,origin)],cwd=root,check=True,stdout=subprocess.DEVNULL)
  with (root/'Review/views-cost.csv').open() as f:
   return {r['view']:(int(r['combinedTris']),int(r['combinedShapes'])) for r in csv.DictReader(f)}

def compare(a,b,cameras,origin):
 before,after=[views(s.path,cameras,origin) for s in [a,b]]
 assert before.keys()==after.keys() and before
 rows=[[k,*before[k],*after[k],*(q-p for p,q in zip(before[k],after[k]))] for k in before]
 with (b.path/'Review/packing-views.csv').open('w') as f:
  w=csv.writer(f);w.writerow('view originalTris originalShapes packedTris packedShapes deltaTris deltaShapes'.split())
  w.writerows(rows)
 def metrics(table):
  values=np.asarray(list(table.values()))
  tri,shapes=np.percentile(values,[50,95,100],axis=0).T
  return dict(triangles=tri.tolist(),shapes=shapes.tolist())
 return dict(views=len(rows),percentiles=[50,95,100],before=metrics(before),after=metrics(after),
             fewerShapes=sum(r[-1]<0 for r in rows),moreShapes=sum(r[-1]>0 for r in rows),
             moreTriangles=sum(r[-2]>0 for r in rows),
             scope='Conservative 4:3 frustum, 5x5 cells touching bounds and all distant source geometry. Excludes occlusion, fade, batching, actors, terrain, shadows, shader passes and engine timing.')

def run(out,cameras,root=None):
 a=Site(Path('.'),root);b=Site(out)
 settings=load(out/'Review/packing.json')
 before,after=a.report(),b.report()
 for key in ('boxes','sockets','triangles0','triangles1'):assert before[key]==after[key]
 for site,report in [('before',before),('after',after)]:
  assert all(report[k]==v for k,v in settings[site].items())
 anchor=settings['origin']
 result=dict(origin=anchor,limit=settings['limit'],span=settings['span'],before=before,after=after,
             units='MiB of unique referenced NIFs on disk. Level 0 is near and 1 is distant source.',
             verified=verify(a,b,load(out/'survey/groups.json'),anchor))
 if cameras is not None:result['frustum']=compare(a,b,cameras,anchor)
 (out/'Review/packcheck.json').write_text(json.dumps(result,indent=2))
 print(json.dumps(result,indent=2))
 return result

if __name__=='__main__':
 cli=argparse.ArgumentParser(description=__doc__)
 cli.add_argument('output',type=Path)
 cli.add_argument('--camera-dir',type=Path,help='directory with views.json and optional checks.json (defaults to packed survey)')
 cli.add_argument('--no-views',action='store_true',help='verify SSE output only')
 cli.add_argument('--meshes',type=Path,help='modular mesh folder, when not Data/meshes/Argonia/Gideon')
 args=cli.parse_args()
 if not __debug__:raise RuntimeError('verification requires Python assertions')
 run(args.output,None if args.no_views else args.camera_dir or args.output/'survey',args.meshes)
