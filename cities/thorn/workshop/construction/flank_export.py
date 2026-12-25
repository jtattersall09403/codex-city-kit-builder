"""Existing workshop modular readback, optional flank stock variant."""
from pathlib import Path
import argparse,json
import velothi_export
from velothi_flank import pavilion
def prove(materials,writer,out):
    velothi_export.pavilion=pavilion
    data=velothi_export.proof(materials,writer,out/'meshes')
    (out/'readback.json').write_text(json.dumps(data,indent=1)+'\n')
    return data
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--materials',type=Path,required=True);p.add_argument('--writer',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    a.out.mkdir(parents=True,exist_ok=True);prove(a.materials,a.writer,a.out)
