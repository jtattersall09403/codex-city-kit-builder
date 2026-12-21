"""Reproduce end and oblique cameras for actual fort source and alternative NIF trial."""
from pathlib import Path
import argparse,json,os,numpy as np
from fort_world_trial import atlas,stream,actual_nif,objectlod,thorn_lens

def run(proof,old,out,level=4):
 root=Path.cwd();p=proof/'base/atlas';os.environ['SOIL_PLAN']=str((root/'cities/thorn/soil.json').resolve())
 m=json.loads((p/'city.json').read_text());g=[stream(p/f'city{i}.bin') for i in (0,1)];stock=objectlod.Stock(m,g)
 keys=['MothTower','MothWatch','MothBay'];m['layout']=[[k,0,y,0,0,'display',1,1,1] for k,y in zip(keys,[-8,0,8])]
 materials=root/'work/Thorn/materials';out.mkdir(exist_ok=True)
 runs=[('actual-mid',{k:stock.parts(k,(1.,1.,1.)) for k in keys}),(f'candidate-lod{level}',{k:actual_nif(proof/f'nifs/{k}-lod{level}.nif') for k in keys})]
 if old:runs.append(('prior-lod4',{k:actual_nif(old/f'nifs/{k}-lod{level}.nif') for k in keys}))
 records={}
 for label,ds in runs:
  at=atlas(out/label,m,ds)
  for cam,v in [('end',[[58,0,9.5],[0,0,3.2],52.]),('oblique',[[46,-43,17],[0,0,3],43.])]:
   for grey in (False,True):
    im,rec=thorn_lens.render(at,v,1600,0,grey,materials,3,9.,soiled=not grey,sun_direction=(.39,-.74,.88))
    name=f'{label}-{cam}'+('-grey.jpg' if grey else '.jpg');im.save(out/name,quality=94,subsampling=0)
    records[name]=rec
 (out/'camera-receipt.json').write_text(json.dumps(records,indent=2)+'\n')

if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument('--proof',type=Path,required=True);p.add_argument('--old',type=Path);p.add_argument('--out',type=Path,required=True)
 p.add_argument('--level',type=int,choices=(4,8),default=4);a=p.parse_args();run(a.proof.resolve(),a.old.resolve() if a.old else None,a.out.resolve(),a.level)
