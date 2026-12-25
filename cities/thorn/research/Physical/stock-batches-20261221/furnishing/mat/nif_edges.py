"""Verify both outer edges of the isolated back against actual decoded cord."""
import argparse
from pathlib import Path
from collections import Counter
from hashlib import sha256
import json
import numpy as np
import packcheck


def chains(parts,side):
    result={}
    for key in ('lozenge','cord'):
        triangles=parts[key]['xyz'].astype(float).reshape(-1,3,3)/70
        edges=np.stack((triangles,np.roll(triangles,-1,axis=1)),axis=2).reshape(-1,2,3)
        keep=np.all((abs(edges[:,:,0]-side)<.007)&(abs(edges[:,:,1]-.042)<1.e-5),axis=1)
        result[key]=sorted(tuple(map(tuple,e)) for e in edges[keep])
    rear=result['lozenge']
    turn=sorted(e[::-1] for e in result['cord'])
    return dict(side=side,rear=len(rear),cord=len(turn),registered=(rear==turn),rearXYZ=rear)


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('native',type=Path)
    p.add_argument('out',type=Path)
    a=p.parse_args()
    result={}
    for level,row in json.loads((a.native/'native.json').read_bytes()).items():
        path=a.native/'meshes'/row['mesh']
        assert sha256(path.read_bytes()).hexdigest()==row['sha256']
        parts,_,_=packcheck.decode(path)
        checks=[chains(parts,side) for side in (-.45,.45)]
        result[level]=dict(sha256=row['sha256'],checks=checks)
        print(level,[(c['rear'],c['cord'],c['registered']) for c in checks])
    a.out.write_text(json.dumps(result,indent=1)+'\n')
    assert all(c['rear']==c['cord']==4 and c['registered'] for r in result.values() for c in r['checks'])
