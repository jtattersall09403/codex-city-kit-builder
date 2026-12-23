"""Reusable Tsonac physical stock and a two-cut workshop atlas.

Call register(lib) with an existing constructor mapping. Run this module from
the checkout or the flat staged src folder to build separate review exhibits.
"""
import argparse
from contextlib import contextmanager
from functools import partial
import hashlib
import json
import os
from pathlib import Path
import re
import sys

import numpy as np

HERE=Path(__file__).resolve().parent
if HERE.name=='arnesian' and HERE.parent.name=='kits':
    ROOT=HERE.parents[1]
    sys.path[:0]=[str(ROOT/path) for path in (
        'kits/core','kits/materials','kits/blackwood','kits/thornmarsh',
        'kits/arnesian','targets/skyrim-se','targets/skyrim-argonia','review','viewer')]
    SCALES=ROOT/'kits/materials/scales.json'
else:
    SCALES=HERE.parent/'materials/index.json'

import buried_ribs
import contact_fit
import finish
import forge
import high_gate
import landing
import quay_crane
import quay_hearth
import return_course
import return_finish
import roomkit
import screens
import shop_shade
import soil_sources
import soiling
import stone
import surface
import trade_sign
from fabric import Fabric, frame


# Nominal sign measurements from the carrier trial, in metres. Only the
# receiver and separate fixed lamp belong in the registry.
CARRIER=trade_sign.Carrier(142*.6/70,22*.6/70,18*.6/70,33.2*1.69/70,4.3*1.69/70,.039)
GATE=high_gate.Fit()
ORIGINS={
    'Market':(0,0,0),'Privacy':(16,0,0),'DryStone':(32,0,0),'Screen':(48,0,0),
    'Gate':(0,16,0),'Buried':(16,16,0),'Forge':(32,16,0),'Hearth':(48,16,0),
    'Crane':(0,32,0),'Landing':(16,32,0),'Sign':(32,32,0),
}


def recipes():
    """Raw constructor pairs. Individual wear losses belong to placed variants."""
    for prefix,wet in (('Dry',False),('Market',True)):
        pier=contact_fit.fitted(stone.pier) if wet else stone.pier
        beam=contact_fit.fitted(stone.cornice) if wet else stone.cornice
        for label,side in [('Left',-1),('Right',1)]:
            yield prefix+'Pier'+label,partial(pier,seed=11+side,reveal=-side,weathered=wet)
        yield prefix+'Head',partial(beam,weathered=wet)
    yield 'MarketReturn',return_course.shop
    yield 'MarketCeiling',return_finish.ceiling
    yield 'MarketApron',return_course.apron
    yield 'MarketPassage',return_course.passage
    yield 'MarketRoom',return_course.counter_room
    yield 'FlankLeft',partial(return_finish.flank,hand=-1)
    yield 'FlankRight',partial(return_finish.flank,hand=1)
    yield 'FlankHead',partial(contact_fit.fitted(stone.cornice),seed=6,weathered=True)
    yield 'SalesBlind',partial(screens.blind,width=1.40,drop=1.04)
    yield 'PrivacyBlind',shop_shade.shade
    yield 'ReedBlind',partial(screens.blind,drop=.985)
    yield 'SignReceiver',partial(trade_sign.receiver,carrier=CARRIER)
    yield 'WallLamp',trade_sign.oil_lamp
    yield 'VelothiRecess',buried_ribs.niche
    yield 'AyleidRib',buried_ribs.rib
    yield 'WatchLeft',partial(high_gate.shoulder,fit=GATE,hand=-1)
    yield 'WatchRight',partial(high_gate.shoulder,fit=GATE,hand=1)
    yield 'WatchHead',partial(high_gate.head,fit=GATE)
    yield 'WatchWalk',partial(high_gate.walk,fit=GATE)
    yield 'Landing',partial(landing.landing,bed=-1.76)
    yield 'Crane',quay_crane.crane
    yield 'Forge',forge.surround
    yield 'Hearth',quay_hearth.hearth


def register(lib):
    """Refuse ambiguous export names before modifying a shared registry."""
    seen={key.casefold() for key in lib}
    additions={}
    for suffix,builder in recipes():
        key=roomkit.valid('Tso'+suffix)
        if key.casefold() in seen:
            raise ValueError('Duplicate stock key '+key)
        seen.add(key.casefold())
        additions[key]=builder
    lib.update(additions)
    return lib


def layout(lib):
    """Display assemblies only. The public market and private setting reuse stock."""
    rows=[]
    def add(group,key,x=0,y=0,z=0,a=0):
        X,Y,Z=ORIGINS[group]
        rows.append(['Tso'+key,X+x,Y+y,Z+z,a,group,1,1,1])

    host=Fabric('TsoMarketReturn',1,profile='game')
    lib[host.key](host)
    socket,=[s[1:] for s in host.sockets if s[0]=='screen']
    for group,blind in [('Market','SalesBlind'),('Privacy','PrivacyBlind'),('DryStone',None)]:
        prefix='Market' if blind else 'Dry'
        add(group,prefix+'PierLeft',-1.38)
        add(group,prefix+'PierRight',1.38)
        add(group,prefix+'Head',z=2.418)
        if blind:
            for part in ('Return','Ceiling','Apron','Passage','Room'):
                add(group,'Market'+part)
            for x,side in [(-3.6,'Left'),(3.6,'Right')]:
                add(group,'Flank'+side,x)
                add(group,'FlankHead',x,z=2.418)
            add(group,blind,*socket)
    add('Screen','ReedBlind',z=2.15)
    add('Sign','SignReceiver',-.68,z=3.06)
    add('Sign','WallLamp',.297,z=2.84)
    add('Buried','VelothiRecess',-1.583)
    add('Buried','AyleidRib',1.19)
    add('Gate','WatchHead',z=GATE.bed)
    add('Gate','WatchLeft',-GATE.centre)
    add('Gate','WatchRight',GATE.centre)
    add('Gate','WatchWalk')
    for part in ('Landing','Crane','Forge','Hearth'):
        add(part,part)
    return rows


def projectors():
    """Keep cap-joint stains and the two pier feet in their local frames."""
    fields={'TsoMarketCeiling':return_finish.shelter(),
            'TsoFlankLeft':return_finish.runoff(-1),'TsoFlankRight':return_finish.runoff(1)}
    for key,span,depth,seed in [('TsoMarketHead',3.6,.75,1),('TsoFlankHead',3.6,.75,6),
                                ('TsoWatchHead',GATE.span,.862,41)]:
        head=surface.runoff(span,depth,0.,seed=seed)
        fields[key]=dict(head,plumes=head['plumes'][:-2])
    body=surface.runoff(3.6,.75,2.418)
    for key,plume in zip(('TsoMarketPierLeft','TsoMarketPierRight'),body['plumes'][-2:]):
        local=[[z,0.,*rest] for z,x,*rest in plume]
        fields[key]=dict(body,plumes=[local])
    return fields


def exhibit_soil(source):
    """Keep the viewer's section names when selecting the Tsonac recipe."""
    plan=roomkit.read(source)
    rule=['^(?:'+'|'.join(map(re.escape,ORIGINS))+')$','tsonac']
    if not plan['rules'] or plan['rules'][0]!=rule:
        plan['rules'].insert(0,rule)
    return plan


def checked(lib,meta):
    """Compare the actual two construction passes, including mid-only data."""
    contracts={}
    def wrap(fn):
        def make(f):
            fn(f)
            for mat in f.faces.keys() | f.raw.keys():
                base=finish.substrate(mat)
                if base not in meta or base not in finish.profiles:
                    raise ValueError(('Unsupported material',f.key,mat,base))
            data=json.dumps([f.hulls,f.sockets],allow_nan=False)
            if f.lod and contracts.get(f.key)!=data:
                raise ValueError('Collision or socket drift in '+f.key)
            contracts[f.key]=data
        return make
    return {k:wrap(fn) for k,fn in lib.items()}


def bounds(a,b):
    return [(np.floor(a*1000)/1000).tolist(),(np.ceil(b*1000)/1000).tolist()]


def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream,'sha256').hexdigest()


def audit(folder,city,counts):
    """Validate byte ranges and bill source stock separately from visible instances."""
    atlas=folder/'atlas'
    pieces={k:dict(boxes=len(p['hulls']),sockets=p['sockets']) for k,p in city['pieces'].items()}
    lods=('near','mid')
    total={}
    for level,label in enumerate(lods):
        path=atlas/f'city{level}.bin'
        rows=np.memmap(path,mode='r',dtype='<f4').reshape(-1,8)
        cursor=0
        for key,item in pieces.items():
            parts=city['pieces'][key][str(level)]
            start=cursor
            for mat,offset,n in parts:
                if offset!=cursor*32 or n<=0 or n%3 or mat not in city['surfaces']:
                    raise ValueError((key,label,'Invalid material range',mat,offset,n))
                cursor+=n
            xyz=rows[start:cursor,:3]
            if not len(xyz) or cursor>len(rows) or not np.isfinite(rows[start:cursor]).all():
                raise ValueError((key,label,'Incomplete stream'))
            item[label]=dict(triangles=len(xyz)//3,batches=len(parts),bytes=32*len(xyz))
            lo,hi=xyz.min(0).astype(float),xyz.max(0).astype(float)
            if 'bounds' in item:
                a,b=item['bounds']
                lo,hi=np.minimum(a,lo),np.maximum(b,hi)
            item['bounds']=bounds(lo,hi)
        if cursor!=len(rows):
            raise ValueError('Unclaimed atlas data')
        total[label]=dict(triangles=cursor//3,bytes=path.stat().st_size,placedTriangles=counts[level])
    groups={}
    for group,origin in ORIGINS.items():
        members=[]
        corners=[]
        for key,x,y,z,a,tag,*scale in city['layout']:
            if tag!=group:
                continue
            lo,hi=pieces[key]['bounds']
            vertices=np.array(np.meshgrid(*zip(lo,hi))).reshape(3,-1).T
            corners.extend((vertices*scale)@frame(a).T+[x,y,z])
            members.append(key)
        groups[group]=dict(origin=list(origin),bounds=bounds(np.min(corners,0),np.max(corners,0)),
                           members=list(dict.fromkeys(members)),instances=len(members),
                           triangles=[sum(pieces[k][d]['triangles'] for k in members) for d in lods])
    total.update(stock=len(pieces),placements=len(city['layout']),
                 boxes=sum(v['boxes'] for v in pieces.values()),
                 sockets=sum(len(v['sockets']) for v in pieces.values()))
    return dict(schema=1,profile='game',units='metres',total=total,
                atlas={p:digest(atlas/p) for p in ('city.json','city0.bin','city1.bin')},
                materials={k:finish.substrate(k) for k in sorted(city['surfaces'])},
                groups=groups,pieces=pieces)


@contextmanager
def environment(**settings):
    saved={k:os.environ.get(k) for k in settings}
    try:
        os.environ.update(settings)
        yield
    finally:
        for k,v in saved.items():
            if v is None:
                os.environ.pop(k,None)
            else:
                os.environ[k]=v


def pack(dest,materials=None,mineral=None,soil=None):
    """Create a fresh portable atlas. Prepared maps are linked read-only."""
    metadata=materials/'index.json' if materials else SCALES
    meta=roomkit.read(metadata)
    overrides=roomkit.read(mineral/'index.json') if mineral else {}
    if mineral and (not materials or set(overrides)!={'basalt','freestone','patina'}):
        raise ValueError('The mineral overlay requires the base maps and three stone entries')
    meta.update(overrides)
    lib=register({})
    rows=layout(lib)
    if set(lib)!={p[0] for p in rows} or len(rows)!=len(set(map(tuple,rows))):
        raise ValueError('Unused stock or duplicate placement')
    dest.mkdir(parents=True,exist_ok=False)
    if soil:
        roomkit.write(dest/'soil.json',exhibit_soil(soil))
    roomkit.write(dest/'soil-sources.json',dict(sources=projectors()))
    with environment(KIT_PROFILE='game',KEEP_BURIED='0',SOIL_PLAN=str(dest/'soil.json')):
        if not soil_sources.sources().keys()<=lib.keys():
            raise ValueError('Orphaned weathering source')
        if soil and any(soiling.resolve(row[5],row[0])!='tsonac' for row in rows):
            raise ValueError('Unexpected exhibit soil profile')
        city,counts=roomkit.bake(dest,checked(lib,meta),rows,meta,interior=False)
    report=audit(dest,city,counts)
    maps=dest/'materials'
    maps.mkdir()
    substrates=sorted(set(report['materials'].values()))
    roomkit.write(maps/'index.json',{k:meta[k] for k in substrates})
    if materials:
        for name in substrates:
            root=mineral if name in overrides else materials
            for suffix in ('','_n','_r'):
                src=(root/(name+suffix+'.png')).resolve(strict=True)
                (maps/(name+suffix+'.png')).symlink_to(src)
    report.update(mapsLinked=bool(materials),mineral=sorted(overrides),
                  soil=digest(dest/'soil.json') if soil else None,
                  projectors=digest(dest/'soil-sources.json'),
                  materialIndex=digest(maps/'index.json'))
    roomkit.write(dest/'report.json',report)
    return report


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('destination',type=Path)
    parser.add_argument('--materials',type=Path)
    parser.add_argument('--mineral',type=Path)
    parser.add_argument('--soil',type=Path)
    args=parser.parse_args()
    print(pack(args.destination,args.materials,args.mineral,args.soil)['total'])
