"""Run as python audit.py [batch] [review_dir]. Bind the opened frames and tiles."""
from pathlib import Path
from PIL import Image
from hashlib import sha256
import json,sys
def digest(p):return sha256(p.read_bytes()).hexdigest()
batch,review=map(Path,sys.argv[1:])
frames={}
pairs=[]
for ver,width,views in [('v1','Standard',['Line-0','Line-1']),('v2','Standard',['Line-0','Line-1','Back-0']),('v2','Narrow34',['Line-0','Line-1','Back-0'])]:
    for view in views:
        latest=None
        for mode in ['-grey','']:
            name=Path(ver,width,view+mode)
            p=batch/name.with_suffix('.jpg')
            receipt=p.with_suffix('.json')
            meta=json.loads(receipt.read_bytes())
            assert meta['grey']==bool(mode) and digest(p)==meta['image'] and not meta['missing']
            sig=[meta[key] for key in ('atlas','mesh','view','width','height','level','sunDirection','renderer','triangles','placed','covered','reverse')]
            if latest is not None:assert latest==sig
            latest=sig
            frames[str(name)]={'receipt':digest(receipt),'camera':meta}
            if width=='Standard' and view=='Line-0':
                dest=review/ver/('Grey' if mode else 'Finished')
                frame=Image.open(p)
                reference=Image.open(review/ver/'study.png')
                manifest=json.loads((dest/'manifest.json').read_bytes())
                assert digest(review/ver/p.name)==digest(p)
                assert digest(review/ver/receipt.name)==digest(receipt)
                matches=json.loads((dest/'matches.json').read_bytes())
                for i,cell in enumerate([c+r for r in '123' for c in 'ABCD']):
                    x,y,w,h=matches[cell]['rect']
                    rect=[round(v*d) for v,d in zip([x,y,x+w,y+h],[1024,768]*2)]
                    row,col=divmod(i,4)
                    refrect=[col*543,row*724//3,(col+1)*543,(row+1)*724//3]
                    hashes={}
                    for kind,img,box in [('actual',frame,rect),('reference',reference,refrect)]:
                        tile=dest/kind/(cell+'.png')
                        assert Image.open(tile).convert('RGB').tobytes()==img.crop(box).convert('RGB').tobytes()
                        hashes[kind]=digest(tile)
                    pairs.append(dict(frame=str(name),cell=cell,studyBox=refrect,actualBox=rect,hashes=hashes,zoom=digest(dest/'grid'/(cell+'.jpg'))))
print(json.dumps(dict(frames=frames,pairs=pairs),indent=2))
