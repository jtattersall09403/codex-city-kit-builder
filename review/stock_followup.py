"""Join individual observations to the unresolved rows from a frozen triage.

Each JSON line supplies index, family, geometry, status, finding and evidence.
Evidence is relative to the supplied root. A partial run must display all
uninvestigated rows as open. A first hit never grants review or deletion.
"""
import argparse,gzip,json,math
from collections import Counter
from pathlib import Path
from stock_sight import require,sha

LABELS={'open':'Open','local':'Local view','external':'Outside view',
        'room':'Room view','connected':'Clear approach','host':'Needs backing',
        'projected':'Directional cover','enclosed':'Enclosed'}

def collect(targets,variants,notes,root):
    rows={}
    for r in targets:
        if max(r[k]for k in ('orbit','focus','render')):continue
        index,family=r['index'],r['family']
        v=variants[index]
        require((index,family)not in rows,'duplicate family in scan')
        require(all(v[k]==r[k]for k in ('piece','lod','zone','copies')),'wrong carrier')
        rows[index,family]=dict(**{k:r[k]for k in ('index','family','method','piece','faces','zone','lod','copies')},
            geometry=v['geometry'],status='open',finding='No follow-up recorded.')
    root=root.resolve()
    seen=set()
    files={}
    for note in notes:
        key=note['index'],note['family']
        require(key in rows and key not in seen,'unmatched or duplicate observation')
        seen.add(key)
        row=rows[key]
        require(row['geometry']==note['geometry'],'changed geometry')
        require(note['status']in LABELS and note['finding'].strip(),'missing finding')
        rel=note['evidence']
        path=(root/rel).resolve()
        require(path.is_relative_to(root) and path.is_file(),'missing evidence')
        if rel not in files:files[rel]=sha(path)
        for k in ('status','finding','evidence'):row[k]=note[k]
        if note.get('origin'):
            row['origin']=note['origin']
        if note.get('camera'):
            camera=note['camera']
            for k in ('eye','aim'):
                require(len(camera[k])==3 and all(math.isfinite(t)for t in camera[k]),'bad camera')
            require(math.dist(camera['eye'],camera['aim'])>0,'coincident lens')
            row['camera']=camera
    return dict(labels=LABELS,files=files,counts=dict(Counter(r['status']for r in rows.values())),
                rows=list(rows.values()))

def run(directory,orbit,notes,root,out):
    summary=json.loads((directory/'summary.json').read_bytes())
    require(sha(orbit)==summary['inputs']['sightSHA256'],'different orbit')
    with gzip.open(orbit,'rt')as source:
        variants={v['variantIndex']:v for v in map(json.loads,source)if v['type']=='variant'}
    with gzip.open(directory/'targets.jsonl.gz','rt')as src,notes.open()as f:
        result=collect(map(json.loads,src),variants,map(json.loads,f),root)
    require(len(result['rows'])==summary['totals']['noFront'],'coverage mismatch')
    result['source']=summary['inputs']
    result['triageSHA256']=sha(directory/'summary.json')
    result['targetSHA256']=sha(directory/'targets.jsonl.gz')
    result['notesSHA256']=sha(notes)
    out.write_text(json.dumps(result,separators=(',',':'),allow_nan=False)+'\n')
    print(result['counts'])

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('directory','orbit','notes','root','out'):p.add_argument(k,type=Path)
    run(**vars(p.parse_args()))
