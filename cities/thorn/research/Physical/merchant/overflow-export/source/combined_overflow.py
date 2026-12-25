"""Integrate the dry overflow in the EXACT latest opt-in combined roof/stair trial.
No equivalent unchanged feature is rendered again. Recompute physical route,
joint, box and sight evidence. No packing/runtime claim.
"""
import argparse,functools,json,hashlib
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from math import pi
import numpy as np
import roomkit,roomcheck,house,civic_stair,market_overflow as o
import widen_build as w
import sheltered_review as s
import link_cap_review as cap
from probe_overflow import measure,triangles
from nif_overflow import jointfit,all_clear,error,sha

def run(out):
    parent=Path('cities/thorn/research/Physical/merchant/combined-mid/combined.json')
    j=json.loads(parent.read_text())
    with TemporaryDirectory() as tmp:
        root=Path(tmp);factor=s.load(Path('kits/thornmarsh/dres_bay.py'));link=cap.load_link(Path('kits/thornmarsh/factor_link.py'))
        with patch.object(house,'_roof',functools.partial(house._roof,mid_roll=True)):
            lib,rows,ends,recipe,_=cap.build(factor,link,capped=True)
        # Rebuild original combination and reconcile exact latest receipt,
        # preventing accidental substitutions. Same invocation, unchanged rows.
        import market_cistern as mc
        lib['TsonacCistern']=mc.cistern_carved
        before=root/'before';before.mkdir()
        B,counts=roomkit.bake(before,lib,rows,roomkit.read(w.MATS/'index.json'),interior=False)
        atlas=before/'atlas'
        hashes={k:sha(atlas/k) for k in ('city.json','city0.bin','city1.bin')}
        assert hashes==j['atlasHashes'],(counts,j['counts'],hashes,j['atlasHashes'])
        p=o.Plan();r=next(k for k in rows if k[0]=='TsonacCistern');assert np.allclose(r[1:5],[p.x,p.y,0,p.a])
        lib.update(TsonacCistern=o.fixture,Runoff=functools.partial(o.court,plan=p))
        after=root/'after';after.mkdir()
        A,afterCounts=roomkit.bake(after,lib,rows,roomkit.read(w.MATS/'index.json'),interior=False)
        a=after/'atlas';b=before/'atlas'
        assert A['layout']==B['layout']
        assert np.subtract(afterCounts,counts).tolist()==[1778,698],(afterCounts,counts)
        untouched={}
        for k in B['pieces']:
            if k in ('Runoff','TsonacCistern'):continue
            P,Q=B['pieces'][k],A['pieces'][k];assert P['hulls']==Q['hulls'] and P['sockets']==Q['sockets']
            untouched[k]={}
            for lod in (0,1):
                with (b/f'city{lod}.bin').open('rb') as f,(a/f'city{lod}.bin').open('rb') as g:
                    for (m,i,n),(mm,jj,nn) in zip(P[str(lod)],Q[str(lod)],strict=True):
                        assert m==mm and n==nn
                        f.seek(i);g.seek(jj);assert f.read(n*32)==g.read(nn*32),(k,lod,m)
                untouched[k][str(lod)]=sum(n//3 for _,_,n in P[str(lod)])
        original=w.landing.fit_actual
        with patch.object(w.landing,'fit_actual',lambda a,b:s.fit_variants(a,b,original)):
            checks=w.checks(after,A,recipe)
        for m,v in checks['streams'].items():
            assert not any(v['userBoxHits'].values())
            for kind,n in [('unoccupied',17),('occupied',13)]:assert v[kind]['ok'] and v[kind]['routeCount']==n
            assert not any(q['blocked'] for q in v['finiteSight'].values())
            assert all(q['clear'] and q['supported'] for q in v['entranceTwinTracks'].values())
        result=dict(scope='Dry overflow in latest actual combined roof/stair market. No new render or packing. No terrain/runtime claim.',
                    sourceParent=sha(parent),beforeAtlas=hashes,afterAtlas={k:sha(a/k) for k in hashes},beforeCounts=counts,afterCounts=afterCounts,unchangedKeys=untouched,checks=checks,streams={})
        for label,tri in [('near',triangles(a,A,0)),('mid',triangles(a,A,1)),('collision',roomcheck.geometry(a,A,'collision'))]:
            h=measure(tri,p,label);k=jointfit(tri,p)
            result['streams'][label]=dict(hydraulic=h,jointFit=k,hydraulicPass=not error(h),jointFitPass=all_clear(k))
        result['pass']=all(v['hydraulicPass'] and v['jointFitPass'] for v in result['streams'].values())
        out.write_text(json.dumps(result,indent=1,allow_nan=False)+'\n')
        print('Combined all non-overflow keys byte-identical',len(untouched),counts,'→',afterCounts,'Pass:',result['pass'])
        if not result['pass']:raise RuntimeError('Combined dry route or fitting failed')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);args=p.parse_args();run(args.out)
