"""Archive normalized correspondence from a 724 px generated left panel to real cameras."""
from pathlib import Path
from PIL import Image,ImageOps
import json,sys,hashlib
hashfile=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
batch,source,review=map(Path,sys.argv[1:])
review.mkdir(exist_ok=True)
study=Image.open(source).convert('RGB')
assert study.size==(2172,724)
panel=study.crop((0,0,724,724))
panel.save(review/'panel.png')
record=dict(study=hashfile(source),box=[0,0,724,724],frames={},panels={})
for rig in ['Standard','Narrow34']:
    for view in ['Line-0','Line-1','Back-0']:
        p=batch/rig
        name=rig+'-'+view
        if not (p/(view+'.jpg')).exists():continue
        pairs=[]
        for mode in ('-grey',''):
            file=p/(view+mode+'.jpg')
            meta=json.loads(file.with_suffix('.json').read_bytes())
            assert meta['image']==hashfile(file) and meta['grey']==bool(mode) and meta['level']==int(view[-1])
            assert meta['atlas']==hashfile(p/'atlas/city.json') and meta['mesh']==hashfile(p/'atlas'/('city'+view[-1]+'.bin'))
            assert meta['reverse']==0 and not meta['missing']
            frame=Image.open(file).convert('RGB')
            assert frame.size==(meta['width'],meta['height'])
            if mode:grey=meta
            else:assert all(meta[k]==grey[k] for k in ('view','sunDirection','renderer','covered','atlas','mesh','level'))
            if view.startswith('Line'):
                xs=[45,128,197,263,342] if rig=='Standard' else [124,184,245,305,367]
                ys=[226,333,433,540]
            else:
                xs=[718,659,630,597,528] if rig=='Standard' else [685,634,602,567,516]
                ys=[221,290,352,426]
            record['frames'][name+mode]=dict(receipt=hashfile(file.with_suffix('.json')),image=hashfile(file),view=meta['view'],sun=meta['sunDirection'],atlas=meta['atlas'],mesh=meta['mesh'])
            pairs.append(frame)
        # Overlap the actual rectangles to follow the continuous edges.
        for j in range(3):
            for i,col in enumerate('ABCD'):
                cell=col+str(j+1)
                x,r=sorted(xs[i:i+2])
                box=[x-10,ys[j]-10,r+10,ys[j+1]+10]
                ref=[i*181,j*724//3,(i+1)*181,(j+1)*724//3]
                tiles=[panel.crop(ref)]+[frame.crop(box) for frame in pairs]
                # Native 1:1 pixels, alongside 2x replicas of the two actual tiles.
                tiles+= [t.resize((2*t.width,2*t.height),Image.Resampling.NEAREST) for t in tiles[1:]]
                out=Image.new('RGB',(sum(t.width+4 for t in tiles),max(t.height for t in tiles)),(21,26,34))
                left=0
                for img in tiles:
                    out.paste(img,(left,0));left+=img.width+4
                key=name+'-'+cell
                output=review/(key+'.png')
                out.save(output,compress_level=1)
                record['panels'][key]=dict(reference=ref,actual=box,sha256=hashfile(output))
(review/'opened.json').write_text(json.dumps(record,indent=1)+'\n')
