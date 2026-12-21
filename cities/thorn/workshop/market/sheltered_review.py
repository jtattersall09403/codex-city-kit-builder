"""Optional physical trial of adjacent factor bays sheltered by a link arch.

Run at repo root in widen_build environment. No plan changes. An optional
--factor-source allows validating a staged reusable operator prior to merging.
The selected link has the same west bearing, a 145mm shift along the east
party wall, and a 580mm masonry section. Both sheltered shop sides are explicit.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from functools import partial
from hashlib import sha256
import argparse
import importlib.util
import json
import numpy as np
from embreex.rtcore_scene import EmbreeScene
from embreex.mesh_construction import TriangleMesh
from fabric import frame
import roomkit
import roomcheck
import widen_build as w
import factor_link
import corner_cost
import pack
from triangle_gap import closest

BEARING_X=3.345
THICKNESS=.58
SIDE={49:1,51:-1}
SOURCES=['kits/thornmarsh/factor_link.py','kits/thornmarsh/dres_bay.py','cities/thorn/workshop/market/widen_build.py']

def digest(p):return sha256(Path(p).read_bytes()).hexdigest()

def load(path):
    spec=importlib.util.spec_from_file_location('sheltered_factor',path)
    m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
    return m.factor

def construction(factor):
    lib,rows,endpoints,recipe,changed=w.construction(weathered=True)
    for i,s in SIDE.items():
        assert rows[i][0]=='Factor'
        key='FactorShelterPlus' if s==1 else 'FactorShelterMinus'
        rows[i][0]=key;lib[key]=partial(factor,sheltered=(s,))
    a=np.asarray(endpoints[0]);b=w.landing.xy(BEARING_X,.83);d=b-a
    row=next(r for r in rows if r[0]=='FactorLink')
    row[1:3]=(a+b)/2;row[4]=np.arctan2(d[1],d[0])
    lib['FactorLink']=partial(factor_link.link,length=float(np.linalg.norm(d)),thickness=THICKNESS)
    return lib,rows,[a.tolist(),b.tolist()],recipe,changed

def triangles(root,city,row,level,mode):
    if mode=='collision':return roomcheck.geometry(root/'atlas',dict(city,layout=[row]),mode),None
    v=np.memmap(root/'atlas'/f'city{level}.bin',mode='r',dtype='<f4').reshape(-1,8)
    key,x,y,z,a,g,u,t,h=row
    chunks=[];names=[]
    for m,i,n in city['pieces'][key][str(level)]:
        data=v[i//32:i//32+n,:3]
        chunks.append((data@np.diag([u,t,h])@frame(a).T+[x,y,z]).reshape(-1,3,3).astype('f'))
        names.extend([m]*(n//3))
    return np.concatenate(chunks),np.array(names)

def edge_hits(a,b):
    if not len(a) or not len(b):return 0
    s=EmbreeScene();mesh=TriangleMesh(s,np.ascontiguousarray(b,'f'))
    vec=(np.roll(a,-1,axis=1)-a).reshape(-1,3)
    h=s.run(a.reshape(-1,3).astype('f'),vec.astype('f'),output=1)
    return int(((h['geomID']>=0)&(h['tfar']>1e-6)&(h['tfar']<1-1e-6)).sum())

def clearance(a,b):
    f=edge_hits(a,b);r=edge_hits(b,a)
    return dict(forward=f,reverse=r,**(closest(a,b) if not(f or r) else dict(min_m=0.)))

def window(local,mat,sign,floor):
    z=(3.359,6.234)[floor];base=(.92,3.95)[floor];height=(2.77,5.98)[floor]
    return np.isin(mat,['oldstone','shadow','bronze','oak','patina'])&(np.abs(local[:,:,0].mean(1)-sign*2.127)<.8)&(local[:,:,1].min(1)>-.04)&(local[:,:,1].max(1)<.95)&(local[:,:,2].min(1)>base-.1)&(local[:,:,2].max(1)<height)

def shade(local,mat,sign,floor):
    z=(3.359,6.234)[floor]
    return np.isin(mat,['oak','bronze','madder','endgrain'])&(np.abs(local[:,:,0].mean(1)-sign*2.127)<1.09)&(local[:,:,1].min(1)<.09*z+.18)&(local[:,:,2].min(1)>z-.82)&(local[:,:,2].max(1)<z+.14)

def contacts(root,city):
    rows=city['layout'];link=next(r for r in rows if r[0]=='FactorLink')
    out={}
    for level in [0,1]:
        L,Lm=triangles(root,city,link,level,'render');C,_=triangles(root,city,link,level,'collision')
        for i,row in enumerate(rows):
            if not row[0].startswith('Factor') or row[0] in ('FactorLanding','FactorLink') or row[0].startswith('FactorBack'):continue
            a,mat=triangles(root,city,row,level,'render');local=(a-row[1:4])@frame(row[4])
            for s in (-1,1):
                for f in (0,1):
                    for name,fn in [('window',window),('shade',shade)]:
                        sel=fn(local,mat,s,f);q=a[sel]
                        if not len(q): continue
                        out[f'{level}/{i}/{s}/{f}/{name}']=dict(triangles=int(len(q)),
                                render=clearance(q,L),collision=clearance(q,C))
    return out

def inside_points(city,hosts,pts):
    total=np.zeros(len(pts),bool)
    for row in hosts:
        k,x,y,z,a,g,*scale=row
        assert list(scale)==[1,1,1]
        local=(pts-np.array([x,y,z]))@frame(a)
        for h in city['pieces'][k]['hulls']:
            q=(local-np.array(h[:3]))@np.reshape(h[6:],(3,3))
            total|=(np.abs(q)<=np.array(h[3:6])/2+1e-6).all(1)
    return total

def bearings(city,endpoints):
    link=next(r for r in city['layout'] if r[0]=='FactorLink')
    length=float(np.linalg.norm(np.subtract(*endpoints)));half=length/2
    h=np.array([.2,.55,1.1,1.7,2.25,2.5,3.,3.5,4.1,5.,5.9,6.8,7.12])
    y=np.linspace(-THICKNESS*.4,THICKNESS*.4,5)
    ts=np.linspace(.005,.35,70)
    output={}
    for s,k in [(-1,'TilePass'),(1,'FactorShelter')]:
        hosts=[r for r in city['layout'] if r[0].startswith(k)]
        local=np.array([[s*(half-t),v,z] for t in ts for z in h for v in y])
        pts=local@frame(link[4]).T+link[1:4]
        ok=inside_points(city,hosts,pts).reshape(len(ts),len(h),len(y))
        depth=np.cumprod(ok,axis=0).sum(0)*.005
        output[k]=dict(samples=len(pts),atEnd=int(ok[0].sum()),endTotal=int(ok[0].size),depthMin_m=float(depth.min()),depthMedian_m=float(np.median(depth)),depthMax_m=float(depth.max()),heightStations=h.tolist(),sampleDepthByHeight_m=depth.min(1).tolist())
    return output

def compare_static(before,after):
    for k in ('FactorShelterPlus','FactorShelterMinus'):
        for field in ('hulls','sockets'):assert after['pieces'][k][field]==before['pieces']['Factor'][field],(k,field)
    for k,piece in before['pieces'].items():
        if k=='FactorLink':continue
        assert after['pieces'][k]['hulls']==piece['hulls']
        assert after['pieces'][k]['sockets']==piece['sockets']
    assert all(before['layout'][i][1:]==after['layout'][i][1:] for i in range(len(before['layout'])) if before['layout'][i][0]!='FactorLink')
    return True

def render(root,out):
    atlas=root/'atlas';landing=w.landing
    views={'apron':[landing.p(-4.8,-6.05,1.65-landing.RISE),landing.p(.5,-1.1,.85),34],
           'detail':[landing.p(-3.8,-4.1,1.65),landing.p(3.2,-.4,3.24),42],
           'other':[landing.p(6.0,-4.3,1.65),landing.p(3.2,-.1,3.12),40],
           'street':w.VIEWS['corner']}
    result={}
    for name,view in views.items():
        for level,grey in [(0,True),(0,False),(1,False)] if name in ('apron','street') else [(0,True),(0,False)]:
            dst=out/(name+('-mid' if level else '-grey' if grey else '')+'.jpg')
            pic,meta=w.thorn_lens.render(atlas,view,1120,level,grey,w.MATS,6,26.,soiled=True,sun_direction=(.39,-.74,.88))
            assert not meta['missing'];pic.save(dst,quality=89,optimize=True)
            result[dst.name]=dict(meta,image=digest(dst))
            print(dst.name,flush=True)
    return dict(files=result,cameras=views)

def run(out,source,prior):
    factor=load(source);out.mkdir(exist_ok=True,parents=True)
    with TemporaryDirectory() as a, TemporaryDirectory() as b:
        old,new=Path(a),Path(b)
        lib,rows,ends,recipe,_=w.construction(weathered=True)
        before,_=roomkit.bake(old,lib,rows,roomkit.read(w.MATS/'index.json'),interior=False)
        report0=json.loads((prior/'report.json').read_text())
        for k,v in report0['atlasHashes'].items():assert digest(old/'atlas'/k)==v
        original=contacts(old,before);originalBearings=bearings(before,ends)
        lib,rows,ends,recipe,_=construction(factor)
        after,counts=roomkit.bake(new,lib,rows,roomkit.read(w.MATS/'index.json'),interior=False)
        assert compare_static(before,after)
        # Reuse exact stock comparison; original non-sheltered bay retains byte-identical parts.
        for level in (0,1):
            pa=before['pieces']['Factor'][str(level)];pb=after['pieces']['Factor'][str(level)]
            with (old/'atlas'/f'city{level}.bin').open('rb') as p,(new/'atlas'/f'city{level}.bin').open('rb') as q:
                for (m,i,n),(mm,j,nn) in zip(pa,pb):
                    assert (m,n)==(mm,nn);p.seek(i);q.seek(j);assert p.read(n*32)==q.read(nn*32)
        proposed=contacts(new,after);newBearings=bearings(after,ends)
        baselineFit=w.landing.fit_actual
        with patch.object(w.landing,'fit_actual',lambda atlas,city:fit_variants(atlas,city,baselineFit)):
            checks=w.checks(new,after,recipe)
        report=dict(scope='Physical local join trial only; measured from baked near/mid and collision, no district or runtime approval.',sources={str(p):digest(p) for p in [source,*SOURCES,Path(__file__),Path(__file__).with_name('triangle_gap.py')]},atlasHashes={k:digest(new/'atlas'/k) for k in report0['atlasHashes']},
                    priorAtlas=report0['atlasHashes'],selected=dict(bearingX=BEARING_X,thickness=THICKNESS,endpoints=ends),counts=counts,
                    windowsAndShadeBefore=original,windowsAndShadeAfter=proposed,oldBearings=originalBearings,newBearings=newBearings,unchangedNonShelteredStock=True,checks=checks)
        (out/'report.json').write_text(json.dumps(report,indent=1,allow_nan=False)+'\n')
        for k,v in proposed.items():
            assert not any(v[mode]['forward'] or v[mode]['reverse'] for mode in ('render','collision')),(k,v)
        report['views']=render(new,out)
        (out/'report.json').write_text(json.dumps(report,indent=1,allow_nan=False)+'\n')
        originalRules=corner_cost.fitted_rules
        def trial(rules):
            p=originalRules(rules);p['lights']['midCut']=sorted(set(p['lights']['midCut'])|{6});return p
        with patch.object(corner_cost,'fitted_rules',trial):
            exported=w.landing.pack_sample(new,after,report['views']['cameras'],report['views']['files'])
        (out/'packed.json').write_text(json.dumps(exported,indent=1,allow_nan=False)+'\n')
        report['pack']=dict(hash=digest(out/'packed.json'),failure=exported.get('error'))
        (out/'report.json').write_text(json.dumps(report,indent=1,allow_nan=False)+'\n')

# The reusable projection uses aliases for newly named variants, while preserving
# the original rule and restoring it immediately after the experiment.
def fit_variants(atlas,city,original):
    alias={'FactorShelterPlus':'FactorBackVariantPlus','FactorShelterMinus':'FactorBackVariantMinus'}
    rec=dict(city,pieces={alias.get(k,k):v for k,v in city['pieces'].items()},
             layout=[[alias.get(r[0],r[0]),*r[1:]] for r in city['layout']])
    old=original(atlas,rec);inverse={v:k for k,v in alias.items()}
    old['pieces']={inverse.get(k,k):v for k,v in old['pieces'].items()}
    return old

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--factor-source',type=Path,default=Path('kits/thornmarsh/dres_bay.py'))
    p.add_argument('--prior',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    run(a.out,a.factor_source,a.prior)
