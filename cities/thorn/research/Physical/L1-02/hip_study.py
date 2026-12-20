"""Run from work/Thorn with KIT_PROFILE=game PYTHONPATH=src python hip_study.py OUTPUT."""
import json
from pathlib import Path
import sys
import numpy as np
from PIL import Image, ImageDraw
import house, roofing, roomkit, thorn_lens as lens

out=Path(sys.argv[1])
out.mkdir(exist_ok=False,parents=True)
scales=Path('../../kits/materials/scales.json')
book=dict(scales=lens.digest(scales),roofing=lens.digest(Path(roofing.__file__)),
          generator=lens.digest(Path(house.__file__)),script=lens.digest(Path(__file__)),
          profile='game',ambientRays=4,stats={})
sheet=Image.new('RGB',(4*512,5*410),(20,34,42))
draw=ImageDraw.Draw(sheet)
for w,d in [(3,2),(5,3)]:
    key=f'TmHip{w}{d}'
    lib={}
    house.assemble(lib,lambda *r:None,'imperial',w,d,2)
    cases=[('current',lib[key],[(0,False,0,'near'),(0,True,1,'near grey'),(1,False,3,'far')]),
           ('control',lambda f:house._hip(f,w,d),[(1,False,2,'former clay')])]
    views=[[[13.2,-23,3.7],[0,0,-1.66],38],[[10,-18,11],[0,0,1.5],38],
           [[-8,12,12],[0,0,1.5],38]] if w==3 else [
           [[16,-30,18],[0,0,2],38],[[-12,21,-7],[0,0,.4],38]]
    for suffix,build,cuts in cases:
        folder=out/(key+'-'+suffix)
        model,cost=roomkit.bake(folder,{key:build},[[key,0,0,0,0,'roof',1,1,1]],
                                json.loads(scales.read_text()),interior=False)
        for cut,grey,col,title in cuts:
            for i,v in enumerate(views):
                im,stats=lens.render(folder/'atlas',v,512,cut,grey,Path('materials'),4,10)
                if stats['missing']:raise ValueError(stats['missing'])
                rgb=np.asarray(im)
                mask=np.any(rgb!=rgb[0,0],axis=2)
                assert mask.sum()==stats['covered']
                stats['meanRGB']=np.round(rgb[mask].mean(0),3).tolist()
                label=f'{key} / {i+1} / {title}'
                book['stats'][label]=stats
                x,y=col*512,(i+(3 if w==5 else 0))*410
                sheet.paste(im,(x,y+26))
                draw.text((x+8,y+5),label,fill='white')
                print(label,stats['meanRGB'],stats['reverse'],flush=True)
sheet.save(out/'hips.jpg',quality=94,subsampling=0)
book['sheet']=lens.digest(out/'hips.jpg')
(out/'hips.json').write_text(json.dumps(book,indent=1)+'\n')
