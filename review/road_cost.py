"""Cost each laid route in a compose plan per metre at both game distances.
Run from the repository: python -B review/road_cost.py examples/fenward-road.json
Triangles come from the packed game profile. A shape is one material group
of one placed piece, the unit a Skyrim SE NIF submits. Collision counts boxes.
"""
from pathlib import Path
from collections import defaultdict
import argparse, json, sys
ROOT=Path(__file__).resolve().parents[1]
if (ROOT/'kits').exists():
    for part in ('kits/core','kits/materials','kits/blackwood','targets/skyrim-se','targets/skyrim-argonia'):
        sys.path.append(str(ROOT/part))
import compose,roadway,settlement
from fabric import Fabric

def measure(layout,stock,meta):
    parts={}
    for key in dict.fromkeys(r[0] for r in layout):
        row=[]
        for lod in (0,1):
            f=Fabric(key,lod,profile='game');stock[key](f)
            packed=f.pack(meta)
            row+=[sum(len(v) for v in packed.values())//3,len(packed)]
        parts[key]=dict(near=row[0],nearShapes=row[1],far=row[2],farShapes=row[3],boxes=len(f.hulls))
    return parts

def run(plan):
    spec=json.loads(plan.read_bytes())
    meta=json.loads((ROOT/('kits/materials/scales.json' if (ROOT/'kits').exists() else 'materials/index.json')).read_bytes())
    roadway.laid.clear()
    layout=compose.compile_plan(spec)
    parts=measure(layout,settlement.registry(layout),meta)
    out={}
    for name,report in roadway.laid.items():
        groups=defaultdict(lambda:defaultdict(int))
        for key,*_,group,_,_,_ in layout:
            if not group.startswith(name+'/'):continue
            g=groups[group[len(name)+1:]]
            g['placements']+=1
            for k,v in parts[key].items():g[k]+=v
        total=defaultdict(int)
        for g in groups.values():
            for k,v in g.items():total[k]+=v
        length=report['length']
        spans=sum(k['count']*roadway.STOCK[k['kind']]['pitch']*k['stretch'] for k in report['crossings'])
        out[name]=dict(length=length,spanned=round(spans,2),groups={k:dict(v) for k,v in groups.items()},total=dict(total),
                       perMetre={k:round(v/length,2) for k,v in total.items()},
                       roadPerMetre={k:round(v/(length-spans),2) for k,v in groups['road'].items()},
                       spanPerMetre={k:round(v/spans,2) for k,v in groups['spans'].items()} if spans else {})
    return out

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('plan',type=Path)
    print(json.dumps(run(parser.parse_args().plan),indent=1))
