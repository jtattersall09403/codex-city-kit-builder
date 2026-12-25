"""Run from the diagnostic recipe folder. Expects two previous and two new 512 pairs."""
import hashlib, json, sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter

def load(path):
    with Image.open(path) as im:
        assert im.size==(512,512)
        return np.asarray(im.convert('RGB'),dtype='f')
def stats(im):
    out=[]
    for axis in [1,0]:
        d=(np.roll(im,-1,axis=axis)-im)**2
        rms=np.sqrt(np.mean(d,axis=(1-axis,2)))
        out.append(round(float(rms[-1]/np.median(rms[:-1])),3))
    return out

report={}
for key in ('plaster','dreslime','ochre','dresochre'):
    root=Path('materials') if key.startswith('dres') else Path(sys.argv[1])
    imgs=[root/(key+s+'.png') for s in ('','_n')]
    a,b=map(load,imgs)
    rgb=a.mean((0,1),dtype=float)
    y=a @ np.array([.2126,.7152,.0722])
    band=gaussian_filter(y, 12,mode='wrap')
    slope=np.degrees(np.arctan2(np.linalg.norm(b[:,:,:2]-127,axis=2),b[:,:,2]-127))
    report[key]=dict(sha256=[hashlib.sha256(im.read_bytes()).hexdigest() for im in imgs],
                 rgb=rgb.round(2).tolist(), lumaPercentiles5_50_95=np.percentile(y,[5,50,95]).round(2).tolist(),
                 darkUnder70PercentMedian=round(float((y<.7*np.median(y)).mean()*100),3),
                 blurredLumaSD=round(float(band.std()),3),
                 angleDegrees50_95_99=np.percentile(slope,[50,95,99]).round(2).tolist(),
                 albedoEdgeOverInterior=stats(a),normalEdgeOverInterior=stats(b))
print(json.dumps(report,indent=1))
