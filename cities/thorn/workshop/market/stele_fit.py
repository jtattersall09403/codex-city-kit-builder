"""Prove planned ring fit from packed near/mid actual meshes; no placement."""
from pathlib import Path
import json,hashlib,argparse
from shapely import geometry
from shapely.affinity import rotate,translate
import numpy as np
def fit(dfile,a,out):
    d=json.loads(dfile.read_text());m=d['composition']['marketStele'];centre=m['centre']
    reservation=geometry.shape(m['footprint']);market=geometry.shape(d['spaces']['Market']['footprint'])
    model=json.load(open(a/'city.json'));p=model['pieces']['MarketStele'];result={}
    for lod in (0,1):
        v=np.memmap(a/f'city{lod}.bin','<f4','r').reshape(-1,8)
        coords=np.concatenate([v[i//32:i//32+n,:2] for mat,i,n in p[str(lod)]])
        base=geometry.MultiPoint(coords).convex_hull;result[str(lod)]={}
        for angle in (0,18.22,45,90):
            h=translate(rotate(base,angle,origin=(0,0)),*centre)
            result[str(lod)][str(angle)]=dict(contains=bool(reservation.covers(h)),distanceToMarketEdge=float(market.boundary.distance(h)),area_m2=h.area,clearRing1_2m=bool(market.covers(h.buffer(1.2))))
            assert reservation.covers(h) and market.covers(h.buffer(1.2))
    data=dict(districtSha256=hashlib.sha256(dfile.read_bytes()).hexdigest(),cityCentre=centre,marketFloor=d['spaces']['Market']['z'],reservationRadius=m['radius'],measuredClearances=result,scope='Current measured district polygon; other placed furniture, surface grades and complete market aisle remain unproved.')
    out.write_text(json.dumps(data,indent=1)+'\n')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--district',type=Path,default=Path('cities/thorn/blocks/district.json'));p.add_argument('--atlas',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();fit(a.district,a.atlas,a.out)
