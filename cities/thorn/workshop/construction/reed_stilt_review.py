"""Detached waterfront foundation review. The LAND sample is replay-only."""
from pathlib import Path
from functools import partial
from tempfile import TemporaryDirectory
from math import pi,cos,sin
import argparse,hashlib,json,os,sys
import numpy as np

os.environ.setdefault('KIT_PROFILE','game')
if os.environ['KIT_PROFILE'] != 'game':raise ValueError('Review requires the Skyrim game profile')
HERE=Path(__file__).resolve()
REPO=Path(os.environ.get('THORN_REPO', '.')).resolve()
CITY=REPO/'cities/thorn'
sys.path.insert(0,str(CITY))
for folder in ('kits/core','kits/materials','kits/blackwood','kits/thornmarsh','review','viewer','tests','targets/skyrim-se'):
    sys.path.append(str(REPO/folder))
from terrain.revision.relief import Relief
from fabric import Fabric
import house,estuary,roomkit,thorn_lens,headroom
from reed_stilt import build,stations,RADIUS,EMBED
from test_reed_stilt import stream,cast
MATS=Path(os.environ['REED_MATS'])
META=roomkit.read(MATS/'index.json')
SITE=Relief()
WATER=-2.4
PLOT=tuple([8.5,6.5,2.6])
CASES={
    'Canal17':dict(centre=(-8.75,-86.95),a=0.,size=PLOT),
    'Canal16-rotated':dict(centre=(-8.75,-67.45),a=pi,size=PLOT),
}
VIEWS={
    'bank': [[-8.,-9.,-1.12],[0,0,.18],35.],
    'water':[[8,-9,-1.18],[0,0,.04],32.],
    'walk':[[-2.88,-6,1.65],[-2.55,2,.60],32.],
    'contact':[[-4.8,-4.9,-1.25],[-2.1,-.6,-1.63],38.],
    'foot':[[-6.35,1.8,-1.21],[-2.8,2.7,-1.96],42.],
}

def world(case,x,y):
    c,s=cos(case['a']),sin(case['a'])
    x0,y0=case['centre'];return x0+c*x-s*y,y0+s*x+c*y

def local(case,x,y):
    c,s=cos(case['a']),sin(case['a'])
    x0,y0=case['centre'];return c*(x-x0)+s*(y-y0),-s*(x-x0)+c*(y-y0)

def cells(x,y,r):
    # Native-cell vertices bounding every contact. Both diagonal choices
    # interpolate inside this min/max, even when actual engine diagonal is
    # unknown. The bounding square contains the plywood/collision envelope.
    i0=np.searchsorted(SITE.east,x-r,side='right')-1
    i1=np.searchsorted(SITE.east,x+r,side='left')
    j0=np.searchsorted(-SITE.north,-y-r,side='right')-1
    j1=np.searchsorted(-SITE.north,-y+r,side='left')
    return SITE.z[j0:j1+1,i0:i1+1]/70+WATER

def survey(case):
    rows=[]
    for x,y in stations(*case['size']):
        X,Y=world(case,x,y)
        z=cells(X,Y,RADIUS)
        rows.append(dict(local=[x,y],xy=[X,Y],low=float(z.min()),high=float(z.max()),
                         nativeCorners=z.tolist(),bottom=float(z.min()-EMBED)))
    return rows

def wall(f):house._bay(f,'reed',False)
def door(f):house._bay(f,'reed',True)
def stop(f):
    f.box('wicker',0,.19,1.7,1.85,.38,3.4,hit=True)
    for z in (.155,.34,3.274):f.box('drift',0,.04,z,1.85,.47,.25)
    for x in (-.86,.86):f.box('drift',x,.02,1.68,.22,.20,3.36)
    f.beam('drift',(-.82,-.03,.25),(.82,-.03,2.28),.118)

def mud(f,case,alternate=False):
    # Actual replayed, local surveyed terrain triangles. Pure scene
    # context; not a game LAND export or a substitute for pinned data.
    X,Y=case['centre'];r=27
    ix=np.where((SITE.east>=X-r)&(SITE.east<=X+r))[0]
    jy=np.where((SITE.north>=Y-r)&(SITE.north<=Y+r))[0]
    for j in jy[:-1]:
        for i in ix[:-1]:
            p=[]
            for a,b in [(i,j),(i,j+1),(i+1,j+1),(i+1,j)]:
                x,y=local(case,SITE.east[a],SITE.north[b]);z=SITE.z[b,a]/70+WATER
                p.append((x,y,z))
            for q in ([(0,1,3),(1,2,3)] if alternate else [(0,1,2),(0,2,3)]):
                f.face('earth',[p[k] for k in q])

def fixture(case,old=False):
    width,length,walk=case['size']; w=width/2; x0=-w+walk; x1=w-.50
    bed=survey(case)
    lib=dict(ReedStilt=estuary.base if old else partial(build,width=width,length=length,walk=walk,beds=[v['low'] for v in bed],water=WATER),
             Bed=partial(mud,case=case),Wall=wall,Door=door,Stop=stop)
    rows=[['ReedStilt',0,0,0,0,'Reed bank row',1,1,1],['Bed',0,0,0,0,'Land fixture',1,1,1]]
    if old:
        x0=-1.1;x1=3.119
    for y in (-1.6,1.6):
        rows.append(['Wall',x1,y,0,pi/2,'Canal17',1,1,1])
        rows.append(['Door' if y<0 else 'Wall',x0,y,0,-pi/2,'Canal17',1,1,1])
    if not old:
        for y,turn in [(-3.2,0.),(3.2,pi)]:
            rows.extend([['Wall',x0+1.60,y,0,turn,'Canal17',1,1,1],
                         ['Stop',x0+4.125,y,0,turn,'Canal17',1,1,1]])
    else:
        for y,turn in [(-3.2,0.),(3.2,pi)]:rows.append(['Wall',1.01,y,0,turn,'Canal17',1,1,1])
    return lib,rows,bed

def measure(case):
    lib,rows,bed=fixture(case)
    results={}
    for lod in (0,1):
        mesh,hulls=stream(lib['ReedStilt'],lod)
        data={'visualTris':len(mesh),'collisionTris':len(hulls),'bedFits':[]}
        for name,t in [('visual',mesh),('collision',hulls)]:
            rec=[]
            for v in bed:
                x,y=v['local']; bottom=cast(t,[(x,y,v['bottom']-.3)],[0,0,1])[0]
                d=float(v['low']-bottom)
                assert .42<=d<=.48
                rec.append({'minimumEmbed_m':d,'footBottomLocal_m':float(bottom)})
            data['bedFits'].append({name:rec})
            # Wide uniform ray sweep excludes only the guard, which is
            # intentionally above the walking datum at the deck margin.
            w,l,_=case['size']
            probes=np.array([(x,y,.3) for x in np.linspace(-w/2+.62,w/2-.25,119)
                            for y in np.linspace(-l/2+.008,l/2-.008,91)])
            h=cast(t,probes,[0,0,-1])
            assert np.isfinite(h).all() and abs(h).max()<=.022
            data[name+'Deck']={'rays':len(h),'min_m':float(h.min()),'max_m':float(h.max())}
            # Three clear parallel routes through actual platform, approach
            # doorway via perpendicular path at its centre.
            for xx in (-3.18,-2.87,-2.19):
                p=np.array([xx,-2.77,0.]);q=np.array([xx,2.77,0.])
                assert not headroom.test(t,p,q)
            assert not headroom.test(t,np.array([-2.8,-1.6,0.]),np.array([-.8,-1.6,0.]))
        # Measure clear route in actual assembled visual and collision,
        # excluding independently unpinned LAND and open cropped roof.
        arrays={'visual':mesh,'collision':hulls}
        for k,x,y,z,a,*_ in rows[2:]:
            t,h=stream(lib[k],lod,key=k)
            c,s=cos(a),sin(a);R=np.array([[c,-s,0],[s,c,0],[0,0,1]])
            arrays['visual']=np.concatenate([arrays['visual'],t@R.T+[x,y,z]])
            arrays['collision']=np.concatenate([arrays['collision'],h@R.T+[x,y,z]])
        for name,t in arrays.items():
            # route radius margin from wall frame and guard stock, actual geometry
            for xx in (-3.19,-2.91,-2.52):
                assert not headroom.test(t,np.array([xx,-2.77,0.]),np.array([xx,2.77,0.]))
            assert not headroom.test(t,np.array([-2.9,-1.6,.05]),np.array([-.70,-1.6,.05]))
        data['walkSegmentsClear']=8;results[str(lod)]=data
    return {'survey':bed,'measurements':results}

def render(out):
    out.mkdir(parents=True,exist_ok=True)
    report={'scope':'Detached physical platform + current reed wall fixture. Cropped roof and temporary return panel. Neither city assembly nor pinned game terrain.',
            'terrain':SITE.info,'cases':{}}
    for caseid,case in CASES.items():
        lib,rows,bed=fixture(case)
        report['cases'][caseid]={**case,**measure(case),'views':{}}
        with TemporaryDirectory() as work:
            d=Path(work);_,counts=roomkit.bake(d,lib,rows,META,interior=False)
            report['cases'][caseid]['counts']=counts
            for name in (VIEWS if caseid=='Canal17' else ['bank','walk']):
                passes=[('near',0,False),('grey',0,True),('mid',1,False)] if name in ('bank','walk') else [('near',0,False),('grey',0,True)]
                for pas,lvl,grey in passes:
                    view=VIEWS[name]
                    img,r=thorn_lens.render(d/'atlas',view,1200 if name=='bank' else 960,lvl,grey,MATS,3,20.,sea=WATER,soiled=not grey,sun_direction=(-.67,-.45,.88))
                    path=out/f'{caseid}-{name}-{pas}.jpg';img.save(path,quality=94,subsampling=0);r['sha256']=thorn_lens.digest(path)
                    report['cases'][caseid]['views'][path.name]=r
    (out/'receipt.json').write_text(json.dumps(report,indent=1)+'\n')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    render(a.out)
