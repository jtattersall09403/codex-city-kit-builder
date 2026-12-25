"""Run genuine downstream consolidation and packed world LOD export on detached fort."""
import argparse,json
from pathlib import Path
import sys,numpy as np
from fort_world_trial import *
import export
def run(proof,out,policy,writer):
 p=proof/'base/atlas';m=json.loads((p/'city.json').read_text());g=[stream(p/f'city{i}.bin') for i in [0,1]]
 stock=objectlod.Stock(m,g);pol=pack.policy(policy);rows=m['layout'];lib=m['pieces'];anchor=[8192,8192]
 groups=consolidate.assemble(rows,lib,anchor,pol['limit'],pol['span'],separate=pol['separate'],member=pol['member'],dense=pol['dense'],total=pol['total'])
 consolidate.run(out,anchor,pol['limit'],pol['span'],separate=pol['separate'],groups=groups,source=p.parent)
 packed=json.loads((out/'atlas/city.json').read_text());levels,use=objectlod.blocks(stock,rows,np.array(anchor),pol['lod'],groups)
 result=objectlod.stage(stock,rows,groups,packed,levels,pol['lod']['smallUnits'],out/'LOD',writer)
 variants,refs=export.plan(model=packed);idx=[i for i,r in enumerate(packed['layout']) if r[0] not in reservations.NO_MESH];byRow=dict(zip(idx,refs));bar=next(i for i,r in enumerate(rows) if r[0]=='MothBar');bidx=next(i for i,g in enumerate(groups) if bar in g)
 assert groups[bidx]==[bar];bm=byRow[bidx]['mesh'];assert all(x['mesh']!=bm for x in result['meshes']);assert bar not in use
 counts={}
 for entry in result['meshes']:
  for l in entry['levels']:
   f=out/'LOD'/l['file'];r=objectlod.read(f);assert r['triangles']==l['triangles'];r['sha256']=digest(f);r['bytes']=f.stat().st_size
   counts[l['file']]=r
 # Verify actual mesh usage triangles match measured conservative block costs.
 for level in levels:
  used=sum(x['references']*l['triangles'] for x in result['meshes'] for l in x['levels'] if l['level']==level['level'])
  assert used==level['worst'],(level['level'],used,level['worst'])
 report={'packedStock':json.loads((out/'Review/packing.json').read_text()),'lod':result,'decoded':counts,'bar':{'modularRow':bar,'packedRow':bidx,'mesh':bm,'group':groups[bidx],'noWorldReference':True},'levelBudgets':levels}
 (out/'packed-lod-receipt.json').write_text(json.dumps(report,indent=2)+'\n')
 print('packed actual',result['models'],result['files'],result['triangles'],'bar',bm)
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--proof',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--policy',type=Path,required=True);p.add_argument('--writer',type=Path,required=True);a=p.parse_args();run(a.proof.resolve(),a.out.resolve(),a.policy.resolve(),a.writer.resolve())
