"""Independent bounded varied stock proof for the lowered link shoulder."""
import argparse
from pathlib import Path
import json
from tempfile import TemporaryDirectory
from functools import partial
import numpy as np
import roomkit
from fabric import frame
import sheltered_review as s
import widen_build as w
from link_cap_review import load_link,digest

def run(source,out):
    f=load_link(source)
    size=[(4.8,.72,7.3,(6.5,.65,.7)),(6.1,.82,7.6,(6.65,1.12,.85))]
    result=[]
    for length,thickness,h,shoulder in size:
        # Rotate and relocate alternate stock to ensure dimensions and sockets
        # derive from local shape. This is a stock test, not a roof integration.
        row=['Variant',3.,4.,1.,.78,'Stock',1,1,1]
        with TemporaryDirectory() as tmp:
            root=Path(tmp)
            c,n=roomkit.bake(root,{'Variant':partial(f,length=length,thickness=thickness,height=h,west_shoulder=shoulder)},[row],roomkit.read(w.MATS/'index.json'),interior=False)
            v=c['pieces']['Variant']
            assert len(v['sockets'])==3
            assert [q[0] for q in v['sockets']]==['passage','bearing','bearing']
            assert v['sockets'][1][1]==-length/2 and v['sockets'][2][1]==length/2
            data={}
            for level in (0,1):
                for mode in ('render','collision'):
                    tr,_=s.triangles(root,c,row,level,mode)
                    local=(tr-row[1:4])@frame(row[4])
                    flat=np.abs(local[:,:,0]+length/2)<shoulder[1]*.4
                    # At the extreme west strip, no roofward vertex exceeds
                    # its authored envelope. Mesh relief allowed 1cm.
                    hi=float(local[:,:,2][flat].max())
                    assert hi<=shoulder[0]+.01,(level,mode,hi)
                    assert local[:,:,2].max()<=h+.01
                    data[f'{level}/{mode}']=dict(triangles=len(tr),westMax_m=hi,max_m=float(local[:,:,2].max()),
                      xBounds_m=[float(local[:,:,0].min()),float(local[:,:,0].max())])
            result.append(dict(length_m=length,thickness_m=thickness,height_m=h,shoulder=shoulder,sockets=v['sockets'],hulls=len(v['hulls']),cuts=data))
    out.write_text(json.dumps(dict(scope='Two rotated and translated alternate stock dimensions; no neighbour geometry or approval.',source=digest(source),results=result),indent=1)+'\n')
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--source',type=Path,default=Path('kits/thornmarsh/factor_link.py'));p.add_argument('--out',type=Path,required=True);a=p.parse_args();run(a.source,a.out)
