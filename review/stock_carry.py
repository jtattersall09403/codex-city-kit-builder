"""Transfer only isolated observations whose inputs still match a new scan.

Produce new notes before stock_followup. Family ordinals can change. Host,
room, clear approach and open cases always require another observation.
"""
from pathlib import Path
import argparse,gzip,json
from stock_sight import require,sha,read

def match(previous,delta,targets,root):
    require(delta['before']['sha256']==previous['source']['game.db'],'old pack mismatch')
    allowed={'enclosed','projected','external','local'}
    pairs={}
    for zone,piece,lod,scale,before,after in delta['variants']['reusable']:
        require(before not in pairs,'duplicate donor')
        pairs[before]=(after,zone,piece,lod)
    existing={}
    for v in previous['rows']:
        old=v['index']
        if old not in pairs or v['status']not in allowed:continue
        new,zone,piece,lod=pairs[old]
        require((zone,piece,lod)==(v['zone'],v['piece'],v['lod']),'mismatched donor')
        existing[new,v['family']]=v
    root=root.resolve()
    checked=set()
    for r in targets:
        if max(r['orbit'],r['focus'],r['render']):continue
        v=existing.get((r['index'],r['family']))
        if not v:continue
        require(all(r[k]==v[k]for k in ('zone','piece','lod','faces','method')),'changed family')
        rel=v['evidence']
        if rel not in checked:
            p=(root/rel).resolve()
            require(p.is_relative_to(root) and sha(p)==previous['files'][rel],'evidence changed')
            checked.add(rel)
        yield dict(index=r['index'],family=v['family'],status=v['status'],geometry=v['geometry'],
                   evidence=rel,camera=v.get('camera'),finding=v['finding'],
                   origin=dict(pack=delta['before']['sha256'],index=v['index']))

def run(previous,delta,directory,old_orbit,new_orbit,root,out):
    prior=json.loads(previous.read_bytes())
    changes=json.loads(delta.read_bytes())
    source=json.loads((directory/'summary.json').read_bytes())['inputs']
    require(changes['after']['sha256']==source['game.db'],'new pack mismatch')
    require(prior['source']['sightSHA256']==sha(old_orbit) and source['sightSHA256']==sha(new_orbit),
            'mismatched orbit source')
    first,second=read(old_orbit)[0],read(new_orbit)[0]
    require(all(first[k]==second[k] for k in ('alphaSHA256','width','height','poses')),
            'camera or cutout changes require review')
    require(first['versions']['sources']['stock_lens.py']==second['versions']['sources']['stock_lens.py'],
            'lens implementation changed')
    with gzip.open(directory/'targets.jsonl.gz','rt')as f:
        notes=list(match(prior,changes,map(json.loads,f),root))
    with out.open('x')as dest:
        for note in notes:dest.write(json.dumps(note,separators=(',',':'))+'\n')
    print(len(notes),'isolated observations retained')

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    for key in ('previous','delta','directory','old_orbit','new_orbit','root','out'):
        parser.add_argument(key,type=Path)
    run(**vars(parser.parse_args()))
