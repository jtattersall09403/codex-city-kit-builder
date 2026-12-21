"""Native 4x3 planning correspondence. Not the physical workshop grade."""
from pathlib import Path
from PIL import Image,ImageDraw
import hashlib,json
HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
a,b=(Image.open(ROOT/k).convert('RGB') for k in ('eastern-study.jpg','eastern.png'))
cells=[]
for r in range(3):
    crops=[]
    for c in range(4):
        boxes=[]
        for im in (a,b):
            W,H=im.size
            boxes.append([round(c*W/4),round(r*H/3),round((c+1)*W/4),round((r+1)*H/3)])
        cells.append(dict(cell=r*4+c+1,studyCrop=boxes[0],proxyCrop=boxes[1],sheet=f'row{r+1}.jpg',withinSheet=c+1))
        crops.append((a.crop(boxes[0]),b.crop(boxes[1])))
    W=max(x.width+y.width for x,y in crops)+12
    H=sum(max(x.height,y.height)+28 for x,y in crops)+8
    im=Image.new('RGB',(W,H),'#202723');draw=ImageDraw.Draw(im)
    Y=4
    for c,(x,y) in enumerate(crops):
        draw.text((5,Y),f'Cell {r*4+c+1} / generated study',fill='white')
        draw.text((x.width+10,Y),'Actual proxy',fill='white')
        im.paste(x,(4,Y+22));im.paste(y,(x.width+8,Y+22))
        Y+=max(x.height,y.height)+28
    im.save(HERE/f'row{r+1}.jpg',quality=95,subsampling=0)
rec=dict(scope='Same-lens native planning comparison. No grey/textured geometry grade, physical mesh, correspondence archive score or LOD claims.',
 study_s256=hashlib.sha256((ROOT/'eastern-study.jpg').read_bytes()).hexdigest(),
 proxy_s256=hashlib.sha256((ROOT/'eastern.png').read_bytes()).hexdigest(),
 study_size=list(a.size),proxy_size=list(b.size),cells=cells)
path=HERE/'matches.json'
if path.exists():
    saved=json.loads(path.read_text())
    # Never silently replace inspection receipts on changed study/proxy.
    assert (saved['study_s256'],saved['proxy_s256'])==(rec['study_s256'],rec['proxy_s256']), 'scope changed: open a new planning review'
    for a,b in zip(saved['cells'],rec['cells']):
        assert all(a[k]==v for k,v in b.items())
else:
    path.write_text(json.dumps(rec,indent=2)+'\n')
