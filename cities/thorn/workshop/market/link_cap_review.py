"""Reproducible trial for a locally lowered west stone shoulder.

Use only on a measured junction. The default link and Factor remain stock.
Run from repo root with the sheltered trial workshop environment.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from functools import partial
from hashlib import sha256
import argparse
import importlib.util
import json
import os
import numpy as np
from fabric import frame
import roomkit
from embreex.rtcore_scene import EmbreeScene
from embreex.mesh_construction import TriangleMesh
import widen_build as w
import sheltered_review as s
import corner_cost

SHOULDER=(6.65,.95,.85)
SOURCES=('kits/thornmarsh/dres_bay.py','kits/thornmarsh/factor_link.py',
         'kits/thornmarsh/court_arch.py','kits/thornmarsh/house.py',
         'cities/thorn/workshop/market/sheltered_review.py',
         'cities/thorn/workshop/market/widen_build.py',
         'cities/thorn/workshop/market/triangle_gap.py')

def digest(path):return sha256(Path(path).read_bytes()).hexdigest()

def load_link(path):
    spec=importlib.util.spec_from_file_location('capped_link',path);module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module);return module.link

def build(factor,link,*,capped):
    lib,rows,ends,recipe,changed=s.construction(factor)
    if capped:
        length=float(np.linalg.norm(np.subtract(*ends)))
        lib['FactorLink']=partial(link,length=length,thickness=s.THICKNESS,west_shoulder=SHOULDER)
    return lib,rows,ends,recipe,changed

def roof_contact(root,city):
    row=next(r for r in city['layout'] if r[0]=='FactorLink')
    result={}
    for level in (0,1):
        for mode in ('render','collision'):
            t,_=s.triangles(root,city,row,level,mode)
            roof=np.concatenate([s.triangles(root,city,r,level,mode)[0] for r in city['layout'] if r[0] in ('ArchRun','ArchStop')])
            result[f'{level}/{mode}']=s.clearance(t,roof)
    return result

def bearing(city,ends,*,capped):
    """Probe exact host and link overlap only where the collision link exists.

    Structural core (98% width and old 80% samples) and the projecting cap
    lip are distinct. A lip overhang bears on the masonry body; it need not
    fully embed in the neighbour. Include top and bottom of each collision
    section and original failing heights in the diagnostic.
    """
    link=next(r for r in city['layout'] if r[0]=='FactorLink')
    half=float(np.linalg.norm(np.subtract(*ends)))/2
    h=np.array([.2,.55,1.1,1.7,2.25,2.5,3.,3.5,4.1,5.,5.9,6.35,6.60,6.63,6.8,7.12,7.37])
    ts=np.linspace(.005,.35,70)
    out={}
    for sign,key in [(-1,'TilePass'),(1,'Factor')]:
        hosts=[r for r in city['layout'] if r[0].startswith(key) and
               r[0] not in ('FactorLink','FactorLanding') and not r[0].startswith('FactorBack')]
        for scale in (.4,.49):
            y=np.linspace(-s.THICKNESS*scale,s.THICKNESS*scale,9)
            local=np.array([[sign*(half-t),v,z] for t in ts for z in h for v in y])
            pts=local@frame(link[4]).T+link[1:4]
            body=s.inside_points(city,[link],pts).reshape(len(ts),len(h),len(y))
            host=s.inside_points(city,hosts,pts).reshape(len(ts),len(h),len(y))
            depth=np.cumprod(body&host,axis=0).sum(0)*.005
            # A height beyond the actual lowered cap must not be counted as
            # a missing masonry bearing or silently filled.
            active=body[0];seated=active&host[0]
            sampled=[dict(height_m=float(z),linkSamples=int(q.sum()),seatedSamples=int(g.sum()),
                          minOverlap_m=round(float(v[q].min()),6) if q.any() else None)
                     for z,q,g,v in zip(h,active,seated,depth)]
            out[f'{key}/{scale}']=dict(active=int(active.sum()),seated=int(seated.sum()),
                  minimumOverlap_m=round(float(depth[active].min()),6),byHeight=sampled)
    return out

def cap_bed(root,city,ends,rawRoot,rawCity):
    """Measure the real visual overlap through body, drip strip and coping.

    The collision cap's lip lies outside structural host overlap at the
    unchanged east end, but the body and underlying trim bear continuously.
    Measure both actual visual cuts with vertical rays across the core.
    """
    link=next(r for r in city['layout'] if r[0]=='FactorLink')
    length=float(np.linalg.norm(np.subtract(*ends)));half=length/2
    low,flat,taper=SHOULDER
    def height(x):return low+(7.4-low)*np.clip((x+half-flat)/taper,0,1)
    xx=np.linspace(-half+.025,half-.025,81)
    xx=xx[(abs(xx+half-flat)>.026)&(abs(xx+half-flat-taper)>.026)]
    xy=np.array([(x,y) for x in xx for y in np.linspace(-s.THICKNESS*.47,s.THICKNESS*.47,9)])
    top=height(xy[:,0])
    below=np.column_stack((xy,top-.48));above=np.column_stack((xy,top+.15))
    def rays(t,o,direction):
        scene=EmbreeScene();mesh=TriangleMesh(scene,np.ascontiguousarray(t,'f'))
        h=scene.run(o.astype('f'),np.repeat([[0,0,direction]],len(o),axis=0).astype('f'),output=1)
        return np.where(h['geomID']>=0,o[:,2]+direction*h['tfar'],np.nan)
    out={}
    for level in (0,1):
        # Near export intentionally buries fully covered interior faces.
        # Read the exact same game-profile stock with culling disabled only
        # for this one-piece audit; mid uses the normal assembled cut.
        world,mat=s.triangles(rawRoot if level==0 else root,rawCity if level==0 else city,link,level,'render')
        t=(world-link[1:4])@frame(link[4])
        rel=t[:,:,2]-height(t[:,:,0])
        bands={'ochre':t[mat=='ochre'],
               'patina':t[(mat=='patina')&(rel.min(1)>-.42)&(rel.max(1)<-.11)],
               'oldstone':t[(mat=='oldstone')&(rel.min(1)>-.27)&(rel.max(1)<.025)]}
        a=rays(bands['ochre'],above,-1)
        lo=rays(bands['patina'],below,1);hi=rays(bands['patina'],above,-1)
        caplo=rays(bands['oldstone'],below,1);caphi=rays(bands['oldstone'],above,-1)
        data=[a,lo,hi,caplo,caphi];assert all(np.isfinite(x).all() for x in data),[(k,int(np.isfinite(x).sum())) for k,x in zip(['body','drip lower','drip upper','cap lower','cap upper'],data)]
        actual,am=s.triangles(root,city,link,level,'render')
        local=(actual-link[1:4])@frame(link[4])
        realTop=rays(local[am=='oldstone'],above,-1)
        assert np.isfinite(realTop).all() and abs(realTop-caphi).max()<.001
        out[str(level)]=dict(samples=len(a),source='game-profile before covered face reduction' if level==0 else 'actual assembled mid',
                              exposedTopSameAsNormalExport=True,minimumBodyDripOverlap_m=round(float((a-lo).min()),6),
                              minimumDripCapOverlap_m=round(float((hi-caplo).min()),6),
                              capTopRange_m=[round(float(caphi.min()),6),round(float(caphi.max()),6)],
                              maximumCapTopError_m=round(float(abs(caphi-(top-.02)).max()),6))
    return out

def static(old,new,former,proposed):
    assert former['layout']==proposed['layout']
    for key,piece in former['pieces'].items():
        target=proposed['pieces'][key]
        assert piece['sockets']==target['sockets'],key
        if key=='FactorLink':continue
        assert piece['hulls']==target['hulls'],key
        for level in (0,1):
            a,b=piece[str(level)],target[str(level)]
            assert len(a)==len(b),key
            with (old/'atlas'/f'city{level}.bin').open('rb') as f,(new/'atlas'/f'city{level}.bin').open('rb') as g:
                for (m,i,n),(mm,j,nn) in zip(a,b):
                    assert (m,n)==(mm,nn),key
                    f.seek(i);g.seek(j);assert f.read(n*32)==g.read(nn*32),key
    return True

def views(ends):
    a,b=np.asarray(ends);u=(b-a)/np.linalg.norm(b-a);v=np.array([-u[1],u[0]])
    p=lambda along,cross,z:[*(a+along*u+cross*v),z]
    return dict(upper=[p(3.5,-5,10.3),p(.0,0,6.9),31],
                reverse=[p(3.5,4.5,10.8),p(.0,-.1,7.05),34],
                side=[p(2,-4,7.5),p(.15,0,6.85),34],
                street=w.VIEWS['corner'])

def capture(root,out,views,prior=False):
    result={}
    for name,view in views.items():
        if prior:
            if name not in ('upper','reverse'):continue
            variants=[(0,False)]
        else:
            variants=[(0,True),(0,False)]+([(1,False)] if name in ('upper','street') else [])
        for level,grey in variants:
            dst=out/(('before-' if prior else '')+name+('-mid' if level else '-grey' if grey else '')+'.jpg')
            pic,meta=w.thorn_lens.render(root/'atlas',view,1120,level,grey,w.MATS,6,26.,soiled=True,sun_direction=(.39,-.74,.88))
            assert not meta['missing'];pic.save(dst,quality=89,optimize=True)
            result[dst.name]=dict(meta,image=digest(dst));print(dst.name,flush=True)
    return result

def run(out,link_source,prior):
    factor=s.load(Path('kits/thornmarsh/dres_bay.py'));link=load_link(link_source)
    paths=[*SOURCES,link_source,Path(__file__)];source_hash=lambda:{str(p):digest(p) for p in paths}
    hashes=source_hash();out.mkdir(exist_ok=True,parents=True)
    with TemporaryDirectory() as a,TemporaryDirectory() as b:
        old,new=Path(a),Path(b)
        lib,rows,ends,recipe,_=build(factor,link,capped=False)
        before,bc=roomkit.bake(old,lib,rows,roomkit.read(w.MATS/'index.json'),interior=False)
        original=json.loads((prior/'report.json').read_text())
        assert {k:digest(old/'atlas'/k) for k in original['atlasHashes']}==original['atlasHashes']
        lib,rows,ends,recipe,_=build(factor,link,capped=True)
        after,counts=roomkit.bake(new,lib,rows,roomkit.read(w.MATS/'index.json'),interior=False)
        assert static(old,new,before,after)
        before_roof=roof_contact(old,before);after_roof=roof_contact(new,after)
        openings=s.contacts(new,after)
        b1,b2=bearing(before,ends,capped=False),bearing(after,ends,capped=True)
        baselineFit=w.landing.fit_actual
        with patch.object(w.landing,'fit_actual',lambda atlas,city:s.fit_variants(atlas,city,baselineFit)):
            passes=w.checks(new,after,recipe)
        with TemporaryDirectory() as raw:
            rawRoot=Path(raw)
            linkrow=next(r for r in rows if r[0]=='FactorLink')
            with patch.dict(os.environ,{'KEEP_BURIED':'1'}):
                rawCity,_=roomkit.bake(rawRoot,{'FactorLink':lib['FactorLink']},[linkrow],roomkit.read(w.MATS/'index.json'),interior=False)
            capReport=cap_bed(new,after,ends,rawRoot,rawCity)
            capReport['culledSource']=roomkit.read(new/'burial.json').get('FactorLink')
            capReport['unculledSourceHashes']={k:digest(rawRoot/'atlas'/k) for k in original['atlasHashes']}
        report=dict(scope='Optional FactorLink west shoulder; actual near/mid and collision scope, no district or runtime approval.',
                    sourceHashes=hashes,priorAtlas=original['atlasHashes'],atlasHashes={k:digest(new/'atlas'/k) for k in original['atlasHashes']},
                    shoulder=SHOULDER,priorCounts=bc,counts=counts,roofBefore=before_roof,roofAfter=after_roof,
                    bearingBefore=b1,bearingAfter=b2,capVisualBed=capReport,windowsAndShadeAfter=openings,unchangedNonLink=True,checks=passes)
        save=lambda:(out/'report.json').write_text(json.dumps(report,indent=1,allow_nan=False)+'\n')
        save()
        for key,value in after_roof.items():
            assert not value['forward'] and not value['reverse'],(key,value)
            assert value.get('min_m',.2)>=.05,(key,value)
        for key,value in openings.items():
            for mode in ('render','collision'):
                v=value[mode];assert not v['forward'] and not v['reverse'],(key,mode,v)
                assert v['min_m'] is None or v['min_m']>=.05,(key,mode,v)
        for k,v in b2.items():
            if k.startswith('TilePass'):
                assert v['active']==v['seated'] and v['minimumOverlap_m']>=.1,(k,v)
            else:
                # East cap above the host is an existing decorative coping
                # overhang. Its vertical bed is tested explicitly; compare all
                # targeted horizontal bearing samples with the old atlas.
                assert v['byHeight']==b1[k]['byHeight'],(k,v)
                assert all(q['linkSamples']==q['seatedSamples'] and q['minOverlap_m']>=.1
                           for q in v['byHeight'] if q['height_m']<=7.12),(k,v)
        for k in ('0','1'):
            v=report['capVisualBed'][k]
            assert min(v['minimumBodyDripOverlap_m'],v['minimumDripCapOverlap_m'])>.05,(k,v)
        cams=views(ends);report['beforeViews']=capture(old,out,cams,prior=True)
        report['views']=dict(cameras=cams,files=capture(new,out,cams));save()
        originalRules=corner_cost.fitted_rules
        def trial(rules):
            p=originalRules(rules);p['lights']['midCut']=sorted(set(p['lights']['midCut'])|{6});return p
        with patch.object(corner_cost,'fitted_rules',trial):
            packed=w.landing.pack_sample(new,after,cams,report['views']['files'])
        (out/'packed.json').write_text(json.dumps(packed,indent=1,allow_nan=False)+'\n')
        report['pack']=dict(hash=digest(out/'packed.json'),failure=packed.get('error'));report['sourceStable']=hashes==source_hash();save()
        assert report['sourceStable']
        assert 'error' not in packed,packed

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--link-source',type=Path,default=Path('kits/thornmarsh/factor_link.py'))
    p.add_argument('--prior',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    run(a.out,a.link_source,a.prior)
