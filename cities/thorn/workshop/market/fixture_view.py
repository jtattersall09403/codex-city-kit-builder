"""Daylight inspection of the physical wick case and the proposed east turn."""
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import numpy as np
from merchant_corner import section, roomkit, thorn_lens, MATS, OUT, VIEWS
from corner_detail import probe
from screenray import trace

HERE = OUT/'lamps'


def shot(atlas, key, pose, level, grey, width=960):
    path = HERE/(key+'.jpg')
    pic, meta = thorn_lens.render(atlas, pose, width, level, grey, MATS, 6, 26.,
                                soiled=True, sun_direction=(.39,-.74,.88))
    if meta['missing']:
        raise ValueError(meta['missing'])
    pic.save(path, quality=90, optimize=True)
    print(key, meta['covered'],meta['reverse'],flush=True)
    return dict(meta,image=thorn_lens.digest(path))


def shade_check(atlas):
    # Revisit both reverse samples from the first view at full resolution.
    hits=trace(atlas,VIEWS['corner'],[[1015,455],[966,378]],(1120,840))
    model=roomkit.read(atlas/'city.json')
    buf=np.memmap(atlas/'city0.bin',mode='r',dtype='<f4').reshape(-1,8)
    for row in hits:
        hit=row['hit']
        if not hit or (hit['piece'],hit['material'])!=('Factor','madder'):
            raise ValueError('Repeat the east shade inspection')
        start=hit['groupOffset']//32
        size=next(n for _,p,n in model['pieces']['Factor']['0'] if p//32==start)
        tris=buf[start:start+size,:3].reshape(-1,3,3)
        other=tris[hit['triangle'],::-1]
        paired=np.flatnonzero(np.logical_or.reduce([
            (tris==np.roll(other,i,axis=0)).all(axis=(1,2)) for i in range(3)]))
        if len(paired)!=1:
            raise ValueError(('Check both sides of the shade',hit))
        row['oppositeTriangle']=int(paired[0])
    return hits


def build(folder):
    lib, rows = section(folded=True)
    model, _ = roomkit.bake(folder,lib,rows,roomkit.read(MATS/'index.json'),interior=False)
    atlas = folder/'atlas'
    old = roomkit.read(OUT/'return'/'corner.json')['corner.jpg']
    if thorn_lens.digest(atlas/'city.json') != old['atlas'] or thorn_lens.digest(atlas/'city0.bin') != old['mesh']:
        raise ValueError('Recheck the merchant corner')
    # Sight the inward-facing lamp under the approach vault.
    pose=[[1.02,-16.52,1.62],[-.766,-15.47,1.975],39]
    report={'probe':probe(atlas,pose,0)}
    for key, level, grey in [('lamp-grey',0,True),('lamp',0,False),('lamp-mid',1,False)]:
        report[key+'.jpg']=shot(atlas,key,pose,level,grey,800)
    # A separate composition test using the local coordinates from the fit.
    east=roomkit.read(HERE/'east.json')
    angle=np.radians(east['turnDelta_deg'])
    c,s=np.cos(angle),np.sin(angle)
    for r in rows:
        if r[0] in ('Factor','Shutter'):
            r[1:3]=(np.subtract(r[1:3],[18.5,-9.6])@[[c,s],[-s,c]]+east['localMiddle']).tolist()
            r[4]+=float(angle)
    moved=folder/'east'
    moved.mkdir()
    roomkit.bake(moved,lib,rows,roomkit.read(MATS/'index.json'),interior=False)
    report['shadeSamples']=shade_check(moved/'atlas')
    report['eastProbe']=probe(moved/'atlas',VIEWS['corner'],0)
    for grey in (True,False):
        key='east-grey' if grey else 'east'
        report[key+'.jpg']=shot(moved/'atlas',key,VIEWS['corner'],0,grey,1120)
    (HERE/'views.json').write_text(json.dumps(report,indent=1)+'\n')


if __name__=='__main__':
    with TemporaryDirectory() as tmp:
        build(Path(tmp))
