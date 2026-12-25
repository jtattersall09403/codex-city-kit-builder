"""Check the actual combined opt-in market improvements in one assembly.

Inputs are the frozen physical trials of sheltered bays, capped FactorLink
and carved cistern. The current district is used for clearance, not assumed.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from hashlib import sha256
import argparse,json
from functools import partial
import house,civic_stair
import numpy as np
import shapely as sh
from shapely.geometry import shape
from shapely.affinity import affine_transform
import roomkit,roomcheck
import market_cistern as mc
import widen_build as w
import sheltered_review as s
import link_cap_review as cap
import corner_cost
import setback_widen as widen
import fold_fit as fold
import setback_fit as fit

def digest(p): return sha256(Path(p).read_bytes()).hexdigest()

def trial(out,linkpath):
    out.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory() as temp:
        root=Path(temp)
        factor=s.load(Path('kits/thornmarsh/dres_bay.py'))
        link=cap.load_link(linkpath)
        with patch.object(house,'_roof',partial(house._roof,mid_roll=True)):
            lib,rows,ends,recipe,_=cap.build(factor,link,capped=True)
        lib['TsonacCistern']=mc.cistern_carved
        city,counts=roomkit.bake(root,lib,rows,roomkit.read(w.MATS/'index.json'),interior=False)
        parent=roomkit.read(Path('cities/thorn/research/Physical/merchant/combined/combined.json'))
        assert counts[0]==parent['counts'][0] and digest(root/'atlas/city0.bin')==parent['atlasHashes']['city0.bin'], (counts,parent['counts'])
        assert counts[1]==parent['counts'][1]+16928+1536,(counts,parent['counts'])
        atlas=root/'atlas'; original=w.landing.fit_actual
        with patch.object(w.landing,'fit_actual',lambda a,b:s.fit_variants(a,b,original)):
            checks=w.checks(root,city,recipe)
        assert all(not any(q['blocked'] for q in val['finiteSight'].values()) and not any(val['userBoxHits'].values()) and val['unoccupied']['ok'] and val['occupied']['ok'] and all(q['clear'] and q['supported'] for q in val['entranceTwinTracks'].values()) for val in checks['streams'].values())
        contact=s.contacts(root,city);roof=cap.roof_contact(root,city)
        for a in [*roof.values(),*(x for v in contact.values() for x in (v['render'],v['collision']))]:
            assert not a['forward'] and not a['reverse'] and (a['min_m'] is None or a['min_m']>=.05),a
        bearings=cap.bearing(city,ends,capped=True)
        for k,v in bearings.items():
            if k.startswith('TilePass'):
                assert v['active']==v['seated'] and v['minimumOverlap_m']>=.1,(k,v)
        # All meshes, excluding sample-only utility deck, actual projection.
        _,M,p,_=fold.frame(w.landing.EAST['eye'])
        physical=sh.union_all([widen.mask(roomcheck.geometry(atlas,dict(city,layout=[r for r in rows if r[0] not in widen.SAMPLE_ONLY]),mode),-1e6,1e6) for mode in widen.MODES])
        world=affine_transform(physical,[*M.T.ravel(),*p(0,0)])
        historic=roomkit.read(widen.OUT/'setback.json')
        combined=world.union(shape(historic['activeMass']))
        assert fold.CITY.covers(world) and fold.terrain.land.covers(world) and fold.hard.disjoint(world)
        reserved=shape(fold.plan['composition']['merchantTrial']['footprint'])
        assert fold.CITY.covers(combined) and fold.terrain.land.covers(combined) and fold.hard.disjoint(combined)
        reservation=dict(outsideReservation_m2=combined.difference(reserved).area,unusedReservation_m2=reserved.difference(combined).area,combinedArea_m2=combined.area,insideCity=True,insideLand=True,hardDisjoint=True)
        (out/'reservation.json').write_text(json.dumps(reservation,indent=2)+'\n')
        result=dict(scope='Combined roof and stair mid physical correction, actual mesh and planned protected ground; no site/new grade/runtime claim',
                sources={str(p):digest(p) for p in (Path(mc.__file__),Path(s.__file__),Path(house.__file__),Path(civic_stair.__file__),linkpath)},
                atlasHashes={k:digest(atlas/k) for k in ('city.json','city0.bin','city1.bin')},
                counts=counts,checks=checks,contact=contact,roof=roof,bearings=bearings,
                actualArea_m2=world.area,combinedArea_m2=combined.area,reservationDifference_m2=combined.symmetric_difference(reserved).area,
                protectedGaps={k:g.distance(world) for k,g in fold.protect.items()})
        (out/'combined.json').write_text(json.dumps(result,indent=1,allow_nan=False)+'\n')
        # Minimal representative composite matched cameras. Existing individual
        # studies and native comparison checks are retained separately.
        views={'street':w.VIEWS['corner'],'water':w.VIEWS['water'],'upper':cap.views(ends)['upper']}
        frames={}
        for name,view in views.items():
            for level,grey in [(0,False),(0,True),(1,False)]:
                file=name+('-mid' if level else '-grey' if grey else '')+'.jpg'
                pic,meta=w.thorn_lens.render(atlas,view,1120,level,grey,w.MATS,6,26.,soiled=True,sun_direction=(.39,-.74,.88))
                assert not meta['missing'];pic.save(out/file,quality=89,optimize=True)
                frames[file]=dict(meta,image=digest(out/file))
        originalRules=corner_cost.fitted_rules
        def trial_rules(rules):
            q=originalRules(rules);q['lights']['midCut']=sorted(set(q['lights']['midCut'])|{6});return q
        with patch.object(corner_cost,'fitted_rules',trial_rules):
            exported=w.landing.pack_sample(root,city,views,frames)
        (out/'packed.json').write_text(json.dumps(exported,indent=1,allow_nan=False)+'\n')
        result['views']=dict(cameras=views,files=frames);result['pack']=dict(hash=digest(out/'packed.json'),failure=exported.get('error'))
        (out/'combined.json').write_text(json.dumps(result,indent=1,allow_nan=False)+'\n')
        assert 'error' not in exported,exported

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);p.add_argument('--link',type=Path,required=True)
    a=p.parse_args();trial(a.out,a.link)
