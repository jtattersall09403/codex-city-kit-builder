"""Compare a saved rooms directory to Thorn after removing coincident buds."""
import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

import thorn_lens as lens


def batches(folder, level):
    model = json.loads((folder/'city.json').read_bytes())
    stream = (folder/f'city{level}.bin').read_bytes()
    rows = {}
    for name, piece in model['pieces'].items():
        for mat, start, n in piece[str(level)]:
            key = name,mat
            assert key not in rows and n%3==0
            rows[key] = stream[start:start+32*n]
    return rows


def compare(a,b):
    def structure(root):
        obj = json.loads((root/'city.json').read_bytes())
        for piece in obj['pieces'].values():
            del piece['0'],piece['1']
        return obj
    if structure(a)!=structure(b):
        raise ValueError(('layout, material, hull or socket change',b))
    far = lens.digest(a/'city1.bin')
    if far!=lens.digest(b/'city1.bin'):
        raise ValueError(('distant change',b))
    before,after = batches(a,0),batches(b,0)
    if before.keys()!=after.keys():
        raise ValueError(('batch change',b))
    changed = []
    for key,old in before.items():
        new = after[key]
        if old==new:
            continue
        # Include every float of position, normal and UV. Keep winding.
        x,y = [np.frombuffer(buf,'V96') for buf in (old,new)]
        u,c = np.unique(x,return_counts=True)
        if key[1]!='smoked' or not np.array_equal(u,np.sort(y)) or c.max()!=2:
            raise ValueError(('unexpected change',b,key,len(x),len(y),len(u)))
        changed.append(dict(piece=key[0],material=key[1],removed=len(x)-len(y)))
    return dict(changes=changed,far=far,near=[lens.digest(f/'city0.bin') for f in (a,b)],
                model=[lens.digest(f/'city.json') for f in (a,b)])


def trial(before,after,out):
    out.mkdir(parents=True,exist_ok=False)
    def keys(root):
        return {p.parent.parent.name for p in root.glob('*/atlas/city.json')}
    if not keys(before) or keys(before)!=keys(after):
        raise ValueError('Room list changed or empty')
    report = {k:compare(before/k/'atlas',after/k/'atlas') for k in sorted(keys(before))}
    frames = {}
    width = 432
    height = width*3//4
    sheet = Image.new('RGB',(4*width,2*(height+22)),'#20292e')
    draw = ImageDraw.Draw(sheet)
    for i,(name,x,y) in enumerate([('MothArms',3.2,-1.422),('Ulvarys',6.4,-3.022)]):
        k = 'HomeThorn_'+name
        if not report[k]['changes']:
            raise ValueError(('Missing positive control',k))
        view = [[x-.47,y+1.17,.77],[x,y+.22,.54],43]
        for j,(base,lod,clay,label) in enumerate([(before,0,False,'before'),(after,0,False,'after'),
                                                (after,0,True,'clay'),(after,1,False,'far')]):
            image,stats = lens.render(base/k/'atlas',view,width,lod,clay,Path('materials'),4,8.)
            if stats['missing']:
                raise ValueError(stats['missing'])
            frames[name+'-'+label] = stats
            if j==0:
                old = np.asarray(image)
            if j==1:
                delta = np.abs(old.astype(int)-np.asarray(image))
                report[k]['rgb'] = dict(changedPixels=int(np.any(delta,2).sum()),max=int(delta.max()))
            top = i*(height+22)
            draw.text((j*width+6,top+4),name+' / '+label)
            sheet.paste(image,(j*width,top+22))
    sheet.save(out/'counter.jpg',quality=92,subsampling=0)
    result = dict(script=lens.digest(Path(__file__)),rooms=report,frames=frames,
                  sheet=lens.digest(out/'counter.jpg'))
    (out/'counter.json').write_text(json.dumps(result,indent=1,sort_keys=True)+'\n')
    print({k:(v['changes'],v.get('rgb')) for k,v in report.items() if v['changes']})


if __name__=='__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('original',type=Path)
    cli.add_argument('out',type=Path)
    args = cli.parse_args()
    trial(args.original,Path('atlas/rooms'),args.out)
