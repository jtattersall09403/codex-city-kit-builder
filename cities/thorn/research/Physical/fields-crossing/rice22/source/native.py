"""Independent decoded native readback plus exact compressed alpha test.
The proof uses a temporary, single-sheet isolated leafcards registry.
No altered global map in game project; no runtime or coexistence claim.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
from contextlib import chdir
import json,hashlib,argparse
import surface_bake,leaf_transfer
from rice_native import proof
from saltrice_stock import Patch

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def run(root,stage,writer):
    p=Patch();q=Patch(nx=6,ny=5,reserves=((0.,0.,.48),(.82,-.54,.48)))
    report=dict(scope='Isolated rice-only leafcards material key; coexistence not implemented. No game project changes.',writer=sha(writer),physical=sha(root/'physical.json'),variants={})
    with TemporaryDirectory(dir=stage) as tmp:
        tmp=Path(tmp)
        for tag,key,P in (('primary','Saltrice',p),('alternate','ThornSaltrice',q)):
            report['variants'][tag]=proof(root/tag,key,P,key,writer,tmp/tag,True)
    (stage/'results/native.json').write_text(json.dumps(report,indent=1)+'\n')
    with chdir(stage),leaf_transfer.bindings(True):
        d=surface_bake.ensure('leafcards',audit=True)
        leaf_transfer.validate_dds(Path('Data/textures/Argonia/Gideon'))
    (stage/'results/dds.json').write_text(json.dumps(d,indent=1)+'\n')
    print('Native and DDS verified',flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);p.add_argument('--stage',type=Path,required=True);p.add_argument('--writer',type=Path,required=True);a=p.parse_args();run(a.root,a.stage,a.writer)
