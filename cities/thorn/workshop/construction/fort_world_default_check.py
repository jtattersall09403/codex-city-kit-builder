"""Measure identical previous/updated default world LODs on genuine Gideon stock."""
import argparse,json,hashlib,importlib.util,os
from pathlib import Path
import numpy as np
import base_stock,roomkit,objectlod
from roomkit import read
def compare(out,root,priorPath):
    out.mkdir(parents=True,exist_ok=True)
    spec=importlib.util.spec_from_file_location('pre_trial_objectlod',priorPath);prior=importlib.util.module_from_spec(spec);spec.loader.exec_module(prior)
    keys=['Curtain','Throat','Bastion','Belvedere','CurtainTrimL','Causeway']
    def gen(k):
        def build(f):base_stock.lib[k](f);base_stock.fit_defences(k,f)
        return build
    rows=[[k,50*i,0,0,0,'test',1,1,1] for i,k in enumerate(keys)]
    m,c=roomkit.bake(out/'actual',{k:gen(k) for k in keys},rows,read(root/'work/Thorn/materials/index.json'),interior=False)
    p=out/'actual'/'atlas';g=[np.memmap(p/f'city{i}.bin','<f4','r').reshape(-1,8) for i in (0,1)]
    a,b=prior.Stock(m,g),objectlod.Stock(m,g);assert prior.DEFAULT==objectlod.DEFAULT
    rep={}
    for k in keys:
        r=[]
        for op in sorted({tuple(x) for y in prior.DEFAULT['massing'] for x in y}):
            L=a.mass(k,(1.,1.,1.),list(op));R=b.mass(k,(1.,1.,1.),list(op))
            assert L.keys()==R.keys() and all(np.array_equal(L[m],R[m]) for m in L),(k,op)
            r.append({'op':op,'triangles':objectlod.count(R),'sameBytes':True,'sha256':hashlib.sha256(b''.join(R[m].tobytes() for m in sorted(R))).hexdigest()})
        rep[k]=r
    (out/'gideon-default.json').write_text(json.dumps({'actualGideonStock':rep,'gameProfile':True,'materials':'Thorn compatible material index; original stock constructors','scope':'Six stock keys plus all default massing options; full Gideon city not baked','sourceCounts':c},indent=2)+'\n')
    print('Gideon actual default identical',len(keys),sum(map(len,rep.values())),'massing variants')
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path,required=True)
    parser.add_argument('--prior',type=Path,required=True)
    args=parser.parse_args()
    os.environ['KIT_PROFILE']='game'
    compare(args.out.resolve(),Path.cwd(),args.prior.resolve())
