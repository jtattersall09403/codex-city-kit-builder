"""Recheck the built widened sample against revised district without editing it.

Only the exact prior sample transforms are used. Planned architectural boxes
and sight bands stay conservative; final physical district geometry is owed.
"""
import argparse
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import numpy as np
import shapely as sh
from shapely.affinity import affine_transform
from shapely.geometry import shape
import roomcheck
import roomkit
import widen_build as w
import fold_fit as fold
import setback_fit as fit
import setback_widen as widen


def check(root,evidence):
    r=roomkit.read(evidence/'report.json')
    lib,rows,_,recipe,_=w.construction(weathered=True)
    city,_=roomkit.bake(root,lib,rows,roomkit.read(w.MATS/'index.json'),interior=False)
    atlas=root/'atlas'
    hashes={k:w.digest(atlas/k) for k in r['atlasHashes']}
    assert hashes==r['atlasHashes']
    actual=w.landing.fit_actual(atlas,city)
    _,M,p,_=fold.frame(w.landing.EAST['eye'])
    physical=sh.union_all([widen.mask(roomcheck.geometry(atlas,dict(city,layout=[row for row in rows if row[0] not in widen.SAMPLE_ONLY]),mode),-1e6,1e6) for mode in widen.MODES])
    world=affine_transform(physical,[*M.T.ravel(),*p(0,0)])
    historic=roomkit.read(widen.OUT/'setback.json')
    combined=world.union(shape(historic['activeMass']))
    previous=shape(recipe['planMass'])
    def tests(poly):
        return dict(bounds=fit.fold.xy(poly.bounds),area_m2=fit.rounded(poly.area),
                    insideCity=bool(fold.CITY.covers(poly)),insideLand=bool(fold.terrain.land.covers(poly)),hardDisjoint=bool(fold.hard.disjoint(poly)),
                    gaps={k:fit.rounded(g.distance(poly)) for k,g in fold.protect.items()},
                    plots=fold.overlaps(poly,fold.lots),spaces=fold.overlaps(poly,fold.spaces))
    c=fold.plan['composition']; b=c['merchantTrial']
    rs,*_=widen.rays()
    lo,hi=recipe['selected']['endpoints_m']
    ids=np.flatnonzero((widen.OFFSETS>=lo-1e-8)&(widen.OFFSETS<=hi+1e-8))
    chosen=np.concatenate([np.arange(i*len(widen.HEIGHTS),(i+1)*len(widen.HEIGHTS)) for i in ids])
    assert len(ids)==recipe['selected']['samples']
    st,tow=rs['stair'],rs['tower']
    assert tow['targetXYZ'][0][:2]==[b['targetPylon'][0]-1.5,b['targetPylon'][1]]
    assert tow['targetXYZ'][1]==[b['targetPylon'][0]+1.5,b['targetPylon'][1],b['targetPylon'][2]]
    assert st['targetXYZ']==b['stairTarget']
    bands={}
    for key in ('stair','tower'):
        a=rs[key]
        bands[key]=dict(target=a['targetXYZ'],old=recipe['views'][key]['targetWorldXYZ'],
                        samples=int(a['terrain'][ids].size),minimumTerrainGap_m=fit.rounded(a['terrain'][ids].min()),
                        terrainViolations=int((a['terrain'][ids]<=0).sum()))
        assert bands[key]['target']==bands[key]['old']
    low=fit.envelope(st['eyes'][chosen],st['ends'],0.)
    setbacks=widen.measure_setbacks(historic,combined,low,tow,chosen)
    rects={}
    for k,v in b['setbackRectangles'].items():
        lower,upper=shape(v['lowerFootprint']),shape(v['upperFootprint'])
        rects[k]=dict(lowerInsidePlot=bool(fold.lots[k].covers(lower)),upperInsideLower=bool(lower.covers(upper)),
                      lowerGap_m=fit.rounded(lower.distance(combined)),upperGap_m=fit.rounded(upper.distance(combined)),
                      stairGap_m=fit.rounded(lower.distance(low)),
                      lower=fit.clear_rays(lower,v['lowerRoofCap'],tow['eyes'][chosen],tow['ends'],bottom=v['floor']),
                      upper=fit.clear_rays(upper,v['upperRoofCap'],tow['eyes'][chosen],tow['ends'],bottom=v['lowerRoofCap']))
    massif={}
    for mass in [*c['palace']['tiers'],*c['palace']['pylons'],*c['shrine']['crowns']]:
        if mass.get('view_target'):continue
        if not all(k in mass for k in ('footprint','top','floor')):continue
        q=shape(mass['footprint'])
        massif[mass['name']]=fit.clear_rays(q,mass['top'],tow['eyes'][chosen],tow['ends'],bottom=mass['floor'])
    led={}
    for name,v in recipe['uses'].items():
        q=fold.lots[name] if name in fold.lots else fold.spaces[name]
        current=fit.plot_receipt(q,combined)
        led[name]=dict(current=current,deltaArea_m2=fit.rounded(current['used_m2']-v['used_m2']),retained=name in b['retainedDisplacedUses'],
                       verifiedPlacement=False)
    return dict(scope='Revised plan contacts and finite rays; actual sample atlas hash identical. Long-range bands use planned mass envelopes and sampled terrain only. No district placement approval.',
                districtSha256=w.digest(Path('cities/thorn/blocks/district.json')),atlas=hashes,shop=actual,
                shopUnchanged=(actual==r['checks']['eastFit']),exactPhysical=tests(world),combined=tests(combined),
                oldCombinedDelta_m2=fit.rounded(combined.symmetric_difference(previous).area),
                planReservationDelta_m2=fit.rounded(combined.symmetric_difference(shape(b['footprint'])).area),
                bands=bands,setbacks=setbacks,recordedRectangles=rects,otherPlannedMassing=massif,useLedger=led)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('evidence',type=Path);p.add_argument('output',type=Path);a=p.parse_args()
    with TemporaryDirectory() as t:
        result=check(Path(t),a.evidence)
    a.output.write_text(json.dumps(result,indent=1,allow_nan=False)+'\n')
