"""Measure generated mesh geometry in metres. Run from the built city root.

python src/grain.py --rooms atlas/rooms --output Review/grain-all.csv
python src/grain.py --rooms atlas/rooms --rooms-only --output Review/rooms.csv
python src/grain.py Curtain WallLamp --output Review/new.csv --compare Review/old.csv
python src/grain.py --far
python src/grain.py --selftest

Optional positional arguments match piece or room ID prefixes. A CSV row
represents one material of one scaled variant. Its points are in scaled local
coordinates. The JSON companion separates unique variants and placed costs.
"""
from collections import Counter,defaultdict
from pathlib import Path
from tempfile import TemporaryDirectory,TemporaryFile
import argparse,csv,hashlib,json,math,os,struct,subprocess,time
import numpy as np

KEYS=('faces features longEdges straightTriples uniformTriples flatDiscs facetCandidates totalMetres longest diameter '
      'ax ay az bx by bz cx cy cz '
      'boundaryEdges creaseEdges nonManifoldEdges smoothInteriorEdges seamIncidences degenerateFaces '
      'planarRegions largeRegions joinedRegions largeJoinedRegions largeJoinedFaces chains straightRuns testedTriples '
      'area largeRegionArea largestRegionArea patchSpan longestRun longEdgeMetres straightRunMetres '
      'patchAx patchAy patchAz patchBx patchBy patchBz runAx runAy runAz runBx runBy runBz '
      'upTo40mm to80mm to160mm to320mm over320mm edgeP50 edgeP95 edgeP99').split()
BANDS=(31,82,221,690)
BINS=KEYS[-8:-3]
KEYS.extend(['largeJoinedArea','eligibleProfiles'])
COUNTS=KEYS[:7]+KEYS[19:33]+BINS+['eligibleProfiles']
for band in BANDS:
 fields=[f'profile{band}',f'quiet{band}',f'sumSagMM{band}']
 KEYS.extend(fields);COUNTS.extend(fields[:2])
SUMS=COUNTS+['totalMetres','longEdgeMetres','straightRunMetres','area','largeRegionArea','largeJoinedArea']+[f'sumSagMM{b}' for b in BANDS]
PEAKS=('longest','diameter','largestRegionArea','longestRun')
META=['piece','material','sx','sy','sz','copies']
EXTRA=['scope','class','level','geometrySHA256']
NOTES=[
 'Positions from packed atlas triangles. Yaw and placement translation preserve lengths. Each positive nonuniform scale is applied to positions and inverse applied to normals.',
 'Weld positions by 0.01 mm grid solely for adjacency. UV and normal splits do not make feature edges. The first position at a weld supplies its coordinate. Collapsed faces are counted separately.',
 'Features include open boundaries, nonmanifold edges and folds of at least 15 degrees. Smooth internal diagonals are excluded. On two-material seams the edge belongs to its first face. Both sides record seam incidences.',
 'The 40 mm reference is an inspection threshold. Edge bins use 40, 80, 160 and 320 mm. Quantiles are floor-ranked edge lengths in individual rows.',
 'Straight runs join consecutive same-material feature edges within 0.0513 degrees of the initial direction and 0.1 mm lateral drift. Ambiguous branches terminate a run. straightRuns counts multi-edge runs longer than 40 mm. longestRun also includes isolated edges.',
 'Tested triples follow best-aligned feature neighbours with forward cosine above 0.48 and combined length above 40 mm. Uniform triples compare successive circumcircle curvatures within 0.6 percent and turn-plane cosine above 0.9995. Counts overlap.',
 'Facet candidates have an edge over 8 mm, a face angle between about 5 and 62 degrees and at least one endpoint normal discontinuity over 5 degrees. Some intentional hard cuts qualify.',
 'A flat disc is inscribed in a single triangle. Connected same-material regions flood coplanar edges within 0.1 degree, constrained against the seed normal and a 0.1 mm seed plane tolerance. Large regions have area at least that of a 40 mm diameter disc. Joined regions contain multiple faces.',
 'Region witnesses are the most separated same-axis extrema of the largest region. They are a lower bound on span. Area alone does not imply clearance for a round disc. Seed ordering can affect near-planar grouping.',
 'Profiles use a unique forward continuation turning no more than 20 degrees per edge on the same material. At 31, 82, 221 and 690 mm, interpolate endpoints at half that arclength on either side of each weld. Reject edges longer than half the span, loops, branches, arms over 128 edges and chords shorter than half the span.',
 'Sag is distance in millimetres from the measured centre vertex to the midpoint of the profile chord. Quiet samples fall below 0.05 mm. Designed curvature also contributes. A missing profile is unmeasured. These are geometric diagnostics, not a frequency decomposition or pass criterion.',
 'Counts include hidden and structural faces. No visibility, use, reflectance, post-export deformation, exact silhouette, smooth highlight or artistic acceptance is inferred. Watertightness, tangent output and texture-only variation require separate checks.'
]

def binary():
 source=Path(__file__).resolve().with_suffix('.cpp')
 cache=Path(os.environ.get('KIT_BINARY_CACHE',source.parents[2]/'scratch'))
 cache.mkdir(exist_ok=True)
 key=hashlib.sha256(source.read_bytes()).hexdigest()[:20]
 exe=cache/('grain-'+key)
 if not exe.is_file():
  with TemporaryDirectory(dir=cache) as tmp:
   trial=Path(tmp)/'grain'
   subprocess.run(['g++','-std=c++17','-O3',source,'-o',trial],check=True)
   os.replace(trial,exe)
 return exe

def load(path):return json.loads(path.read_text())
def read_rows(path):
 with path.open() as f:return list(csv.DictReader(f))

def sets(folder,rooms,rooms_only):
 if not rooms_only:yield 'Exterior',folder,None
 if rooms:
  for room in load(rooms/'index.json').values():
   k=room['shell']
   if Path(k).name!=k or k in ('.','..'):raise ValueError('Invalid room ID')
   yield k,rooms/k/'atlas',room['revision']

def record(data):
 if len(data)!=len(KEYS):raise ValueError('Unexpected grain measurement schema')
 out={k:int(v) if k in COUNTS else float(v) for k,v in zip(KEYS,data)}
 if out['features']!=sum(out[k] for k in BINS):raise ValueError('Invalid length distribution')
 return out

def measure(level,folder,rooms,rooms_only,only):
 identities=[];seen={};sources={}
 with TemporaryFile() as output:
  with subprocess.Popen([binary()],stdin=subprocess.PIPE,stdout=output) as proc:
   for scope,atlas,expected in sets(folder,rooms,rooms_only):
    city=load(atlas/'city.json')
    variants=Counter((k,*p[5:]) for k,*p in city['layout'])
    for k in city['pieces']:variants.setdefault((k,1.,1.,1.),0)
    jobs=[(t,n) for t,n in sorted(variants.items()) if not only or scope.startswith(tuple(only)) or t[0].startswith(tuple(only))]
    if not jobs:continue
    if expected:
     digest=hashlib.sha256()
     for f in ('city.json','city0.bin','city1.bin'):
      with (atlas/f).open('rb') as stream:
       for block in iter(lambda:stream.read(1<<20),b''):digest.update(block)
     if digest.hexdigest()!=expected:raise ValueError('Stale room geometry '+scope)
    geo=np.memmap(atlas/f'city{level}.bin',dtype='<f4',mode='r').reshape(-1,8)
    if len(geo)!=sum(n for piece in city['pieces'].values() for _,_,n in piece[str(level)]):raise ValueError('Geometry stream size mismatch')
    sources[scope]=dict(atlas=str(atlas),revision=expected,level=level,layoutSHA256=hashlib.sha256((atlas/'city.json').read_bytes()).hexdigest(),streamSHA256=hashlib.sha256(geo).hexdigest(),emptyVariants=0,variants=len(jobs))
    for (key,x,y,z),n in jobs:
     scale=(x,y,z)
     if min(scale)<=0 or not all(map(math.isfinite,scale)):raise ValueError((key,scale))
     items=city['pieces'][key][str(level)]
     if not items:sources[scope]['emptyVariants']+=1;continue
     h=hashlib.sha256(struct.pack('<3d',*scale));arrays=[]
     for mat,i,N in items:
      if i%32 or N%3 or i<0 or N<0 or i//32+N>len(geo):raise ValueError((key,mat,'bad offset'))
      v=geo[i//32:i//32+N]
      if scale!=(1.,1.,1.):
       v=v.copy();v[:,:3]*=scale;v[:,3:6]/=scale
       v[:,3:6]/=np.linalg.norm(v[:,3:6],axis=1,keepdims=True)
      if not np.isfinite(v).all():raise ValueError((key,mat,'invalid mesh values'))
      h.update(mat.encode()+b'\0'+struct.pack('<Q',N));h.update(v);arrays.append(v)
     rev=h.hexdigest()
     if rev not in seen:
      seen[rev]=len(identities)
      proc.stdin.write(struct.pack('i',len(items)))
      for v in arrays:
       proc.stdin.write(struct.pack('i',len(v)//3));proc.stdin.write(memoryview(v).cast('B'))
     kind='environment' if key in ('Land','Water','Datum') else 'proxy' if key in ('StoneSeat','Strongbox') else 'model'
     for j,(mat,i,N) in enumerate(items):
      identities.append((seen[rev]+j,[key,mat,x,y,z,n],[scope,kind,level,rev]))
   proc.stdin.close()
   if proc.wait():raise RuntimeError('feature measurement failed')
  output.seek(0);rows=[];results={}
  for j,(index,meta,extra) in enumerate(identities):
   if index==j:results[j]=record(output.readline().split())
   rows.append({**dict(zip(META,meta)),**results[index],**dict(zip(EXTRA,extra))})
  if output.read():raise ValueError('Unexpected trailing features')
 return rows,sources

def summary(rows,placed=True):
 weights=[int(r['copies']) if placed else 1 for r in rows]
 totals={k:sum((int(r[k]) if k in COUNTS else float(r[k]))*w for r,w in zip(rows,weights)) for k in SUMS}
 use=[r for r,w in zip(rows,weights) if w]
 for k in PEAKS:totals[k]=max((float(r[k]) for r in use),default=0.)
 totals['rows']=len(use)
 for b in BANDS:
  n=totals[f'profile{b}']
  totals[f'meanSagMM{b}']=totals[f'sumSagMM{b}']/n if n else None
  totals[f'unmeasured{b}']=totals['eligibleProfiles']-n
 for name,num,den in [('joinedLargeAreaFraction','largeJoinedArea','area'),('largeAreaFraction','largeRegionArea','area'),('longLengthFraction','longEdgeMetres','totalMetres')]:
  totals[name]=totals[num]/totals[den] if totals[den] else None
 return totals

def grouped(rows,key):
 groups=defaultdict(list)
 for r in rows:groups[r[key]].append(r)
 return {k:summary(v) for k,v in sorted(groups.items())}

def compare(old,new):
 def identity(r):return (r['scope'],r['piece'],r['material'],*(float(r[k]) for k in ('sx','sy','sz')),int(r['level']))
 a={identity(r):r for r in old};b={identity(r):r for r in new}
 common=a.keys()&b.keys()
 def changes(one,two):return {k:two[k]-one[k] for k in SUMS+list(PEAKS)}
 return dict(added=len(b.keys()-a.keys()),removed=len(a.keys()-b.keys()),matched=len(common),
   changed=sum(a[k]['geometrySHA256']!=b[k]['geometrySHA256'] for k in common),
   placedDelta=changes(summary(old),summary(new)),
   matchedVariantDelta=changes(summary([a[k] for k in common],False),summary([b[k] for k in common],False)))

def run(level=0,folder=Path('atlas'),path=Path('Review/grain.csv'),only=(),rooms=None,rooms_only=False,previous=None):
 start=time.monotonic()
 path=Path(path)
 if path.suffix.lower()!='.csv':raise ValueError('Expected a CSV path')
 if previous and Path(previous).resolve()==path.resolve():raise ValueError('Choose a new output for comparison')
 rows,sources=measure(level,Path(folder),Path(rooms) if rooms else None,rooms_only,only)
 if not rows:raise ValueError('No matching material groups')
 models=[r for r in rows if r['class']=='model']
 doc=dict(level=level,sources=sources,measurements=NOTES,placed=summary(rows),modelled=summary(models),
          variants=summary(rows,False),byMaterial=grouped(rows,'material'),byScope=grouped(rows,'scope'),byClass=grouped(rows,'class'),
          seconds=round(time.monotonic()-start,3))
 if previous:doc['comparison']=compare(read_rows(Path(previous)),rows)
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open('w') as fp:
  writer=csv.DictWriter(fp,fieldnames=META+KEYS+EXTRA);writer.writeheader();writer.writerows(rows)
 path.with_suffix('.json').write_text(json.dumps(doc,indent=1,allow_nan=False)+'\n')
 print(path,len(rows),'rows',len(sources),'atlases',doc['seconds'],'seconds')
 print('Placed model features', {k:doc['modelled'][k] for k in KEYS[:7]+['straightRuns','largeJoinedRegions','largeAreaFraction']})
 return doc

def selftest():
 def run_mesh(*groups):
  data=[struct.pack('i',len(groups))]
  for mesh in groups:
   v=np.zeros((len(mesh),3,8),dtype='<f4');v[:,:,:3]=mesh
   p=v[:,:,:3]
   n=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
   n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-12)
   v[:,:,3:6]=n[:,None,:]
   data.extend([struct.pack('i',len(mesh)),v.tobytes()])
  return [record(line.split()) for line in subprocess.check_output([binary()],input=b''.join(data)).splitlines()]
 grid=[]
 for i in range(5):
  for j in range(5):
   a,b,c,d=[(.02*x,.02*y,0) for x,y in [(i,j),(i+1,j),(i+1,j+1),(i,j+1)]]
   grid.extend([[a,b,c],[a,c,d]])
 tile,=run_mesh(grid)
 assert tile['longEdges']==tile['flatDiscs']==0
 assert tile['features']==tile['boundaryEdges']==20 and tile['straightRuns']==4
 assert tile['joinedRegions']==tile['largeRegions']==1 and tile['largeJoinedFaces']==50
 assert abs(tile['largestRegionArea']-.01)<1e-7 and abs(tile['longestRun']-.1)<1e-7
 a,b,c,d=(0,0,0),(.1,0,0),(.1,.1,0),(0,.1,0)
 x,y=run_mesh([[a,b,c]],[[a,c,d]])
 assert x['features']+y['features']==4 and x['seamIncidences']==y['seamIncidences']==1
 fold,=run_mesh([[a,b,c],[a,c,(0,.1,.05)]])
 assert fold['creaseEdges']==fold['facetCandidates']==1 and fold['joinedRegions']==0
 circle=[]
 for j in range(32):
  def pt(i,z):
   t=math.pi*i/16
   return (.3*math.cos(t),.3*math.sin(t),z)
  a,b,c,d=pt(j,0),pt(j+1,0),pt(j+1,.04),pt(j,.04)
  circle.extend([[a,b,c],[a,c,d]])
 ring,=run_mesh(circle)
 assert ring['uniformTriples']==64 and ring['boundaryEdges']==64
 assert ring['profile31']==ring['profile82']==0 and ring['profile221']==64 and ring['quiet221']==0
 print('Joined planar sheet, segmented profile, material seam, fold and round rim passed')

if __name__=='__main__':
 cli=argparse.ArgumentParser(description=__doc__)
 cli.add_argument('only',nargs='*');cli.add_argument('--far',action='store_true')
 cli.add_argument('--atlas',type=Path,default=Path('atlas'));cli.add_argument('--rooms',type=Path)
 cli.add_argument('--rooms-only',action='store_true');cli.add_argument('--output',type=Path)
 cli.add_argument('--compare',type=Path);cli.add_argument('--selftest',action='store_true')
 args=cli.parse_args()
 if args.selftest:selftest()
 else:
  if args.rooms_only and not args.rooms:cli.error('--rooms-only requires --rooms')
  run(int(args.far),args.atlas,args.output or Path('Review/grain-far.csv' if args.far else 'Review/grain.csv'),
      args.only,args.rooms,args.rooms_only,args.compare)
