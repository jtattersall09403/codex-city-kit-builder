"""Run as python audit.py [batch] [review_dir]. Bind the opened frames and tiles."""
from pathlib import Path
from PIL import Image
from hashlib import sha256
import json,sys
def digest(p):return sha256(p.read_bytes()).hexdigest()
batch,review=map(Path,sys.argv[1:])
frames={}
inputs={}
angles={}
pairs=[]
for ver in ['v1','v3']:
    inputs[ver]=json.loads((review/ver/'inputs.json').read_bytes())
    assert digest(review/ver/'study.png')==inputs[ver]['study']
    views=['Walls-0','Walls-1','Side-0']
    for view in views:
        latest=None
        for mode in ['-grey','']:
            name=Path(ver,view+mode)
            p=batch/name.with_suffix('.jpg')
            receipt=p.with_suffix('.json')
            meta=json.loads(receipt.read_bytes())
            assert meta['grey']==bool(mode) and digest(p)==meta['image'] and not meta['missing']
            angle=view.split('-')[0]
            assert meta['level']==int(view[-1]) and meta['view']==angles.setdefault(angle,meta['view'])
            sig=[meta[key] for key in ('atlas','mesh','view','width','height','level','sunDirection','renderer','triangles','placed','covered','reverse')]
            if latest is not None:assert latest==sig
            latest=sig
            frames[str(name)]={'receipt':digest(receipt),'camera':meta}
            if view=='Walls-0':
                dest=review/ver/('Grey' if mode else 'Finished')
                frame=Image.open(p)
                reference=Image.open(review/ver/'study.png')
                manifest=json.loads((dest/'manifest.json').read_bytes())
                assert manifest['study']['size']==[1536,1024] and manifest['study']['sha256']==inputs[ver]['study']
                assert manifest['matches']['sha256']==digest(dest/'matches.json')
                assert digest(review/ver/p.name)==digest(p)
                assert digest(review/ver/receipt.name)==digest(receipt)
                matches=json.loads((dest/'matches.json').read_bytes())
                for i,cell in enumerate([c+r for r in '123' for c in 'ABCD']):
                    x,y,w,h=matches[cell]['rect']
                    rect=[round(v*d) for v,d in zip([x,y,x+w,y+h],[896,672]*2)]
                    row,col=divmod(i,4)
                    refrect=[col*384,row*1024//3,(col+1)*384,(row+1)*1024//3]
                    hashes={}
                    for kind,img,box in [('actual',frame,rect),('reference',reference,refrect)]:
                        tile=dest/kind/(cell+'.png')
                        assert Image.open(tile).convert('RGB').tobytes()==img.crop(box).convert('RGB').tobytes()
                        hashes[kind]=digest(tile)
                    pairs.append(dict(frame=str(name),cell=cell,studyBox=refrect,actualBox=rect,hashes=hashes,zoom=digest(dest/'grid'/(cell+'.jpg'))))
assert len(pairs)==48 and inputs['v1']['study']==inputs['v3']['study']
print(json.dumps(dict(inputs=inputs,frames=frames,pairs=pairs),indent=2))
