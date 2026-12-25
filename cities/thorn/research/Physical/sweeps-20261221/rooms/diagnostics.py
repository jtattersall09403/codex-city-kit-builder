"""Compare only camera-identical legacy views, after verifying the render receipts."""
import inventory as data
from pathlib import Path
from itertools import combinations
from collections import defaultdict,Counter
from PIL import Image
import numpy as np
groups=defaultdict(list)
rows={r['shell']:r for r in data.rows}
samples={}
missing=Counter()
for i,r in enumerate(data.rows):
    key=r['shell']
    names=list(Path('stills').glob(key+'-*-320-0.json'))
    if not names:continue
    assert len(names)==1
    p=names[0]
    report=data.read(p)
    image=p.with_suffix('.jpg')
    atlas=data.root/key/'atlas'
    assert report['jpegSha']==data.single(image)
    assert report['roomRevision']==r['revision']
    assert report['viewsSha']==r['viewSha']
    assert report['atlas']==data.single(atlas/'city.json')
    assert report['mesh']==data.single(atlas/'city0.bin')
    assert report['triangles']==r['near']
    assert report['view']==data.read(atlas/'views.json')[report['viewName']]
    groups[str(report['view'])].append(key)
    with Image.open(image) as im:
        raw=np.asarray(im,dtype='f')
    samples[key]=dict(archetype=r['archetype'],file=str(image),camera=report['viewName'],
                      materials=len(report['materials']),missing=report['missing'],
                      coverage=report['covered']/(report['width']*report['height']),
                      reversed=report['reverse']/report['covered'],
                      meanLuminance=float((raw@[.2126,.7152,.0722]).mean()))
    missing.update(report['missing'])
pairs=[]
for keys in groups.values():
    for a,b in combinations(keys,2):
        def pixels(k):
            with Image.open(samples[k]['file']) as im:return np.asarray(im,dtype='f')
        delta=pixels(a)-pixels(b)
        pairs.append(dict(first=a,second=b,rmse=float(np.sqrt((delta**2).mean())),meanAbsoluteError=float(abs(delta).mean())))
pairs.sort(key=lambda p:p['rmse'])
data.save('diagnostics.json',dict(samples=samples,missing=dict(missing),distinctCameras=len(groups),
                                pairScope='Same eye, aim, lens, dimensions, profile, AO. JPEG RGB errors in 0–255 levels. Texture or lighting similarity alone earns no credit.',
                                matchedPairs=pairs))
print('renders',len(samples),'camera poses',len(groups),'matched pairs',len(pairs),'missing',missing)
print('room variants',sorted((r['area'],r['host'],r['near'],r['mid']) for r in data.rows))
print('closest',pairs[:3])
