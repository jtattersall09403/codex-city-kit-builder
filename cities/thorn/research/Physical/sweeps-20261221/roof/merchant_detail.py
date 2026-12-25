"""Isolate MerchantHall roof silhouette for a second look. Run as for roofs_v2.py."""
import argparse
from pathlib import Path
import sys
import json
from hashlib import sha256

import numpy as np
import shapely as sh
from shapely.geometry import shape
from PIL import Image

from roofs_v2 import roof, digest
from rooftrial import roof as first


def run():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--blocks',type=Path,required=True)
    parser.add_argument('--out',type=Path,required=True)
    args=parser.parse_args()
    path=args.blocks.resolve()
    out=args.out.resolve()
    assert path!=out
    out.mkdir(exist_ok=True,parents=True)
    sys.path.insert(0,str(path))
    import massing as m
    plan=json.loads((path/'district.json').read_bytes())
    name='MerchantHall'
    data=plan['plots'][name]
    p=shape(data['footprint'])
    wall=data['z']+data['height']
    indices=[]
    highs=[]
    bulk=m.bulk
    def record(poly,z,t,c,inset=0):
        if z==wall and t==wall+.24 and c==m.DARK:
            indices.append(len(m.faces))
        if indices and inset==.87:
            highs.append(t)
        if z==wall-.72 and t==wall-.54 and c==m.DARK:
            indices.append(len(m.faces))
        bulk(poly,z,t,c,inset)
    m.rect(0,0,-2,1200,1200,data['z']+2,'aea08a')
    m.bulk=record
    try:
        m.house(name,data,plan)
    finally:
        m.bulk=bulk
    start,end=indices
    faces=np.asarray(m.faces)
    colours=m.colours
    cap=faces[start:end,:,2].max()
    view=(1000,625,31,(-74.4,-98.55,10.6),(-.37,1.,-.395))
    report=dict(input=sha256((path/'district.json').read_bytes()).hexdigest(),
                script=sha256(Path(__file__).read_bytes()).hexdigest(),
                camera=view,host=name,base=data['z'],wall=wall,
                originalRoof=max(highs),originalCap=cap,
                fixed=digest(np.concatenate([faces[:start],faces[end:]]),
                             colours[:start]+colours[end:]),sha256={})
    for label,fn in [('first',first),('second',roof)]:
        fnargs=(cap,) if label=='first' else (max(highs),cap)
        triangles,tones,_,_=fn(name,data['style'],p,wall,*fnargs)
        expected=json.loads((Path(__file__).parent/('ordinary' if label=='first' else 'second')/'report.json').read_bytes())['roofData'][name]
        assert len(triangles)==expected['trialFaces']
        assert sh.covers(p.buffer(1.e-6),sh.points(triangles[:,:,:2].reshape(-1,2))).all()
        m.faces=np.concatenate([faces[:start],triangles,faces[end:]])
        m.colours=colours[:start]+tones+colours[end:]
        img=m.trace(*view)
        dest=out/(label+'.png')
        img.resize((800,500),Image.Resampling.LANCZOS).save(dest)
        report['sha256'][label]=sha256(dest.read_bytes()).hexdigest()
        print(dest,flush=True)
    (out/'report.json').write_text(json.dumps(report,indent=2)+'\n')


if __name__=='__main__':
    run()
