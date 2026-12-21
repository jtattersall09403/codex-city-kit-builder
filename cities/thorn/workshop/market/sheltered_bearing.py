"""Recheck the eastern and western link bearing using both honest host masks.

This supplements the immutable initial sheltered trial report. The first
baseline bearing audit selected only FactorShelter hosts, which do not exist
in the prior atlas. This tool rechecks both exact bakes including Factor.
"""
import argparse
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import numpy as np
from fabric import frame
import roomkit
import widen_build as w
import sheltered_review as s

def sample(city,ends,thickness):
    link=next(r for r in city['layout'] if r[0]=='FactorLink')
    half=float(np.linalg.norm(np.subtract(*ends)))/2
    h=np.array([.2,.55,1.1,1.7,2.25,2.5,3.,3.5,4.1,5.,5.9,6.8,7.12])
    y=np.linspace(-thickness*.4,thickness*.4,5)
    ts=np.linspace(.005,.35,70)
    output={}
    for sign,key in [(-1,'TilePass'),(1,'Factor')]:
        hosts=[r for r in city['layout'] if r[0].startswith(key) and
               r[0] not in ('FactorLink','FactorLanding') and not r[0].startswith('FactorBack')]
        local=np.array([[sign*(half-t),v,z] for t in ts for z in h for v in y])
        pts=local@frame(link[4]).T+link[1:4]
        ok=s.inside_points(city,hosts,pts).reshape(len(ts),len(h),len(y))
        depth=np.cumprod(ok,axis=0).sum(0)*.005
        output[key]=dict(hosts=[x[0] for x in hosts],atEnd=int(ok[0].sum()),endTotal=int(ok[0].size),
                         minEmbedByHeight_m=depth.min(1).tolist(),heights_m=h.tolist(),median_m=float(np.median(depth)))
    return output
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--factor-source',type=Path,default=Path('kits/thornmarsh/dres_bay.py'))
    p.add_argument('--report',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    factor=s.load(a.factor_source);report=json.loads(a.report.read_text());summary={}
    for kind,builder,thick,hashes in [('prior',lambda:w.construction(weathered=True),.70,report['priorAtlas']),
                                     ('candidate',lambda:s.construction(factor),s.THICKNESS,report['atlasHashes'])]:
        with TemporaryDirectory() as tmp:
            root=Path(tmp);lib,rows,ends,_,_=builder()
            city,_=roomkit.bake(root,lib,rows,roomkit.read(w.MATS/'index.json'),interior=False)
            actual={k:s.digest(root/'atlas'/k) for k in hashes};assert actual==hashes
            summary[kind]=dict(hashes=actual,ends=ends,thickness_m=thick,bearing=sample(city,ends,thick))
    result=dict(scope=__doc__,report=s.digest(a.report),source=s.digest(__file__),results=summary)
    a.out.write_text(json.dumps(result,indent=1)+'\n')
if __name__=='__main__':main()
