"""Which planned frontages currently share massing roof logic? No grade or geometry."""
from collections import Counter
from pathlib import Path
import hashlib,json
from shapely.geometry import shape

base=Path(__file__).resolve().parents[3]
district=base/'blocks/district.json'
data=json.loads(district.read_bytes())
plots=data['plots']
def label(p):
    return p['style']
def hip(p):
    return label(p) in ('tile','timber','reed','imperial')
assert all(hip(plots[k]) for k in ('OldKeep','MerchantHall'))
setbacks=data['composition']['merchantTrial']['setbackRectangles']
result={}
foot={k:shape(p['footprint']) for k,p in plots.items()}
for key,p in plots.items():
    neighbours={}
    for k,q in plots.items():
        if key==k or label(p)==label(q):
            continue
        seam=shape(p['footprint']).boundary.intersection(shape(q['footprint']).boundary).length
        if seam>.001:
            neighbours[k]=round(seam,3)
    result[key]=dict(style=label(p),block=p.get('block'),sharedHipRule=hip(p) and key not in setbacks,
                     nearestOther=min((round(foot[key].distance(foot[q]),3),q) for q in foot if label(plots[q])!=label(p)),
                     footprintM2=round(shape(p['footprint']).area,3),otherTraditionsM=neighbours)
print(json.dumps(dict(district=hashlib.sha256(district.read_bytes()).hexdigest(),
                      massing=hashlib.sha256((base/'blocks/massing.py').read_bytes()).hexdigest(),
                      styles=Counter(map(label,plots.values())),hipRule=sum(x["sharedHipRule"] for x in result.values()),
                      sharedEdges=sum(len(x['otherTraditionsM']) for x in result.values())//2,
                      plots=result),indent=1))
