"""Reproduce the widened baked sample, then test one bounded mid-grid option.

The normal packing policy is untouched. The prior failure is an immutable
input. No changed material, mesh, lamp reach, light cap or shadow cap is
permitted. Run with the widen_build environment after its full captures.
"""
import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import numpy as np
import pack
import corner_cost
import roomkit

import widen_build as w


def run(root, evidence, output):
    r = roomkit.read(evidence/'report.json')
    failed = roomkit.read(evidence/'packed.json')
    assert 'mid shapes exceed the light limit' in str(failed['plan']),failed['error']
    assert r['packed']['sha256']==w.digest(evidence/'packed.json')
    lib,rows,*_=w.construction(weathered=True)
    city,_=roomkit.bake(root,lib,rows,roomkit.read(w.MATS/'index.json'),interior=False)
    hashes={k:w.digest(root/'atlas'/k) for k in r['atlasHashes']}
    assert hashes==r['atlasHashes'],(hashes,r['atlasHashes'])
    assert all(w.digest(evidence/name)==meta['image'] for name,meta in r['views']['files'].items())
    site=pack.Site(root)
    rules=corner_cost.fitted_rules(pack.policy(w.landing.HERE.parents[3]/'pack.json'))
    groups,trace=pack.plan(site,rules,r['views']['cameras'])
    pts,radii=trace['points'],trace['radius']
    cap=rules['lights']['limit']
    crowded=[(g,key,count) for g,key,count in pack.lit(site,groups,pts,radii,1) if count>cap]
    assert len(crowded)==1,crowded
    g,(m,c),count=crowded[0]
    i,=groups[g]
    k=site.rows[i][0]
    assert (i,k,m,c,count)==(36,'Runoff','flags',6,8)
    grid_reaches={}
    for n in range(2,21):
        counts=[len(pack.reach(pts,*site.world(i,a,b),radii)) for a,b,_ in site.runs(k,c,n,1)]
        grid_reaches[n]=dict(max=max(counts),cells=len(counts),over=sum(x>cap for x in counts))
    _,start,n=site.lib[k]['1'][c]
    tris=np.asarray(site.stock.geo[1][start//32:start//32+n,:3]).reshape(-1,3,3)
    indiv=max(len(pack.reach(pts,*site.world(i,t.min(0),t.max(0)),radii)) for t in tris)
    chosen=min(n for n,d in grid_reaches.items() if not d['over'])
    assert chosen==6 and indiv<=cap
    original=corner_cost.fitted_rules
    def expanded(rules):
        result=original(rules)
        result['lights']['midCut']=sorted(set(result['lights']['midCut'])|{chosen})
        return result
    proposal=expanded(pack.policy(w.landing.HERE.parents[3]/'pack.json'))
    groups2,trace2=pack.plan(site,proposal,r['views']['cameras'])
    np.testing.assert_array_equal(trace2['points'],pts)
    np.testing.assert_array_equal(trace2['radius'],radii)
    assert site.mid_cuts[k][m]==chosen
    assert not any(n>cap for _,_,n in pack.lit(site,groups2,pts,radii,1))
    assert not pack.gates(pack.measure(site,groups2,proposal,r['views']['cameras'],trace2),proposal,site,groups2)
    report=dict(scope='Bounded packing trial, unchanged atlas. Offline only.',
                priorFailureSHA=w.digest(evidence/'packed.json'),atlas=hashes,
                diagnosis=dict(row=i,stock=k,material=m,chunk=c,reached=count,gridReaches=grid_reaches,individualTriangleMax=indiv),
                addition=dict(midGrid=chosen,old=rules['lights'],trial=proposal['lights']))
    output.write_text(json.dumps(report,indent=1)+'\n')
    with patch.object(corner_cost,'fitted_rules',expanded):
        report['verified']=w.landing.pack_sample(root,city,r['views']['cameras'],r['views']['files'])
    output.write_text(json.dumps(report,indent=1)+'\n')
    if report['verified'].get('error'):raise ValueError(report['verified']['error'])


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('evidence',type=Path);p.add_argument('output',type=Path)
    a=p.parse_args()
    with TemporaryDirectory() as t:run(Path(t),a.evidence,a.output)
