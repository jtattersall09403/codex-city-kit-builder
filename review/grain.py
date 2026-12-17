"""Audit real features across material splits. CSV witnesses are in piece-local metres at the listed scale."""
from pathlib import Path
import json,csv,struct,subprocess,sys,time,numpy as np
from collections import Counter
from tempfile import TemporaryFile
def run(level=0,folder=Path('atlas'),path=Path('Review/grain.csv'),only=()):
 src=Path(__file__).resolve().with_suffix('.cpp');exe=src.parents[2]/'scratch/grain'
 if not exe.exists() or exe.stat().st_mtime<src.stat().st_mtime:
  subprocess.run(['g++','-std=c++17','-O3',str(src),'-o',str(exe)],check=True)
 t=time.monotonic();city=json.loads((folder/'city.json').read_text())
 geo=np.memmap(folder/f'city{level}.bin',dtype='<f4',mode='r').reshape(-1,8)
 variants=Counter((k,*p[5:]) for k,*p in city['layout'])
 for k in city['pieces']:variants.setdefault((k,1.,1.,1.),0)
 names=[];keys='faces features longEdges straightTriples uniformTriples flatDiscs facetCandidates totalMetres longest diameter ax ay az bx by bz cx cy cz'.split()
 with TemporaryFile() as out:
  proc=subprocess.Popen([str(exe)],stdin=subprocess.PIPE,stdout=out)
  for (key,x,y,z),n in sorted(variants.items()):
   if key in ('Land','Water','Datum') or (only and not key.startswith(tuple(only))):continue
   items=city['pieces'][key][str(level)]
   proc.stdin.write(struct.pack('i',len(items)))
   for mat,i,N in items:
    v=geo[i//32:i//32+N]
    if (x,y,z)!=(1,1,1):
     v=v.copy();v[:,:3]*=[x,y,z];v[:,3:6]/=[x,y,z]
     v[:,3:6]/=np.linalg.norm(v[:,3:6],axis=1,keepdims=True)
    names.append([key,mat,x,y,z,n])
    proc.stdin.write(struct.pack('i',N//3));proc.stdin.write(v.tobytes())
  proc.stdin.close()
  if proc.wait():raise RuntimeError('feature measurement failed')
  out.seek(0);stats=[l.decode().split() for l in out]
 assert len(stats)==len(names)
 with path.open('w') as fp:
  w=csv.writer(fp);w.writerow(['piece','material','sx','sy','sz','copies',*keys])
  for name,values in zip(names,stats):w.writerow(name+values)
 a=np.asarray(stats,float);counts=np.array([p[-1] for p in names])
 print('Seconds',round(time.monotonic()-t,2),'groups',len(a),'unique pieces',len(set(r[0] for r in names)))
 for k,mask in [('all',counts),('signs',np.array([int(row[0].startswith(('Mark','ReedSign','GuildBoard','Medallion'))) and row[2:5]==[1,1,1] for row in names]))]:
  if np.any(mask):print(k,dict(zip(keys[:7],(a[:,:7].T@mask).astype(int).tolist())), 'max edge / flat disc',a[mask>0,8:10].max(0).tolist())
if __name__=='__main__':
 level=int('--far' in sys.argv)
 run(level,path=Path('Review/grain-far.csv' if level else 'Review/grain.csv'),only=[x for x in sys.argv[1:] if not x.startswith('--')])
