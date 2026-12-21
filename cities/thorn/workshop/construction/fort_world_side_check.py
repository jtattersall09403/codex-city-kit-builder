"""Read actual mid and NIF crown support at fixed interior merlon footprint points."""
from pathlib import Path
import argparse,json,sys,numpy as np
from shapely import contains_xy
from fort_world_trial import *
def ray(mesh,P,D):
 s=EmbreeScene();m=TriangleMesh(s,np.ascontiguousarray(mesh,'f'));h=s.run(np.ascontiguousarray(P,'f'),np.ascontiguousarray(D,'f'),output=1);z=h['tfar'];z[h['geomID']<0]=np.inf;return z

def check(out,policy):
 p=out/'base/atlas';m=json.loads((p/'city.json').read_text());g=[stream(p/f'city{i}.bin') for i in [0,1]]
 s=objectlod.Stock(m,g);pol=json.loads(policy.read_text())['lod']['profiles'];report={}
 for k,v in pol.items():
  source=tris(s.parts(k,(1.,1.,1.)));z=v['crown']
  # Actual crown plan, shrink inside cap overhang. Restrict to points with real support.
  top=source[source[:,:,2].mean(1)>z+.36]
  domain=projection(top,2).buffer(-.12)
  stations=[]
  for island in profilelod.polygons(domain):
   if island.area<.01:continue
   xmin,ymin,xmax,ymax=island.bounds
   X,Y=np.meshgrid(np.arange(xmin+.02,xmax,.06),np.arange(ymin+.02,ymax,.06))
   xy=np.c_[X.flatten(),Y.flatten()];xy=xy[contains_xy(island,xy[:,0],xy[:,1])]
   if not len(xy):xy=np.asarray(island.representative_point().coords)
   stations.extend(xy.tolist())
  pts=np.asarray(stations);D=np.tile([0.,0.,-1.],(len(pts),1))
  # Below individual top but above mating body/parapet surfaces. Near source control.
  P=np.c_[pts,np.full(len(pts),z+.19)];src=ray(source,P,D)
  srcGood=src<.34
  assert srcGood.any(),k
  info={}
  for l in ('4','8'):
   cand=tris(actual_nif(out/'nifs'/f'{k}-lod{l}.nif'));h=ray(cand,P,D)
   # Crown contacting parapet/shaft surfaces are expected near the authored datum.
   good=h<.34
   lost=srcGood & ~good
   miss=int(lost.sum());assert miss==0,(k,l,miss);info[l]={'measuredCrownPoints':len(pts),'sourceSupported':int(srcGood.sum()),'newUnsupported':miss,'maxDifferenceMetres':float(np.max(np.abs(h[srcGood&good]-src[srcGood&good]))),'note':'render-surface bearing at crown, not collision'} 
   print(k,l,info[l],flush=True)
  # High density continuity scan at wet-base joins, after excluding source silhouette boundaries.
  seam={}
  for axis in (0,1):
   original=projection(source,axis).buffer(-.07)
   X,Z=np.meshgrid(np.arange(original.bounds[0],original.bounds[2],.025),np.arange(.35,1.06,.0025))
   xy=np.c_[X.ravel(),Z.ravel()];keep=contains_xy(original,xy[:,0],xy[:,1]);xy=xy[keep]
   uv=[a for a in range(3) if a!=axis]
   P=np.zeros((len(xy),3));P[:,uv]=xy;P[:,axis]=source[:,:,axis].min()-1
   D=np.zeros_like(P);D[:,axis]=1
   h0=ray(source,P,D)
   for l in ('4','8'):
    h1=ray(tris(actual_nif(out/'nifs'/f'{k}-lod{l}.nif')),P,D)
    src=np.isfinite(h0);new=src&~np.isfinite(h1)
    assert not new.any(),(k,axis,l,int(new.sum()))
    seam[f'{axis}-{l}']={'rays':len(P),'sourceHits':int(src.sum()),'newMissing':int(new.sum()),'sourceMargin':.07,'heightBand':[.35,1.06],'sampleVerticalPitch':.0025}
  info['wetJoin']=seam;print(k,'continuity',seam,flush=True)
  report[k]=info
 (out/'crown-bearing.json').write_text(json.dumps(report,indent=2)+'\n')
if __name__=='__main__':
 parser=argparse.ArgumentParser(description=__doc__)
 parser.add_argument('--proof',type=Path,required=True)
 parser.add_argument('--policy',type=Path,required=True)
 args=parser.parse_args()
 check(args.proof.resolve(),args.policy.resolve())
