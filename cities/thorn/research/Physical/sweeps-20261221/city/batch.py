from pathlib import Path
import json,sys,gc,time
from thorn_lens import render,digest
out=Path(__file__).parent
V=Path("survey/views.json")
views=json.loads(V.read_text())
job=sys.argv[1:] or ['South','Fort','Shipping','Market','Quay','Both','Court','Paddies','Inlet','Toll','GrainBridge']
for key in job:
    name=key.split('-')[0]
    grey='-grey' in key
    level=0 if '-near' in key else 1
    label=key+('-0' if level==0 else '-1')
    im=out/(label+'.jpg')
    receipt=im.with_suffix('.json')
    if receipt.exists():continue
    try:
        start=time.monotonic()
        print('start',label,flush=True)
        frame,r=render(Path('atlas'),views[name],960 if name in ('South','Both','Shipping') else 800,level,grey,Path('/workspace/baymaps'),2,20.,-1.5)
        frame.save(im,quality=95,subsampling=0)
        r.update(image=digest(im),surveyViews=digest(V),surveyKey=name,
            subject="Thorn legacy compact city and low fort, prior to revised terrain and district plan",
            atlasOrigin='freeze/work/Thorn/atlas',cameraOrigin='survey/views.json',
            passName='grey' if grey else 'diffuse + normal with fallbacks',
            cut='forced mid' if level==1 else 'near',gameCapture=False)
        receipt.write_text(json.dumps(r,indent=1)+'\n')
        print(im,r['triangles'],r['covered'],r['missing'],round(time.monotonic()-start,2),flush=True)
        del frame,r
        gc.collect()
    except Exception as exc:print(name,type(exc).__name__,exc,flush=True)
