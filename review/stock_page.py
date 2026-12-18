"""Share matched stock captures through the field register. No private paths."""
import argparse
from pathlib import Path
from hashlib import sha256
import json
import re

def reusable(previous,valid):
    """Only retain an earlier view if the new audit independently accepted it."""
    result={}
    for folder in previous:
        for path in sorted(folder.glob('view*.json')):
            old=json.loads(path.read_bytes())
            digest=old.get('imageSHA256')
            if not digest or digest not in valid:continue
            if sha256(path.with_suffix('.jpg').read_bytes()).hexdigest()!=digest:
                raise ValueError('Changed prior image')
            if not any(a['family']==old['family'] and a['pixels']-a['reversePixels']>=128 for a in old['exposed']):continue
            result.setdefault(identity(old),(old,path.with_suffix('.jpg')))
    return result

def identity(shot):
    return tuple(shot[k] for k in ('zone','key','lod','family','geometry','copies','op'))

def index(gallery,checked,out,triage=None,previous=()):
    summary=json.loads((gallery/'summary.json').read_bytes())
    evidence=json.loads((checked/'summary.json').read_bytes())
    if summary['recipe']!=evidence['recipe']:raise ValueError('Different surveys')
    valid={(v['image'],v['variantIndex']) for v in evidence['lens'] if v['status']=='matched'}
    prior=reusable(previous,{h for h,i in valid})
    records=[]
    out.mkdir(parents=True,exist_ok=True)
    for line in (gallery/'audit.jsonl').read_text().splitlines():
        row=json.loads(line)
        if 'image' not in row:continue
        if not re.fullmatch('view[0-9]+[.]jpg',row['image']):raise ValueError('Unexpected image name')
        name=gallery/row['image']
        shot=json.loads(name.with_suffix('.json').read_bytes())
        data=name.read_bytes()
        digest=sha256(data).hexdigest()
        if digest!=row['imageSHA256'] or digest!=shot['imageSHA256'] or (digest,int(row['variant'])) not in valid:
            raise ValueError('Unmatched capture '+name.name)
        candidate=prior.get(identity(shot))
        if candidate and (candidate[0]['imageSHA256'],int(row['variant'])) in valid:
            shot,original=candidate
            data=original.read_bytes()
            digest=sha256(data).hexdigest()
            if digest!=shot['imageSHA256']:raise ValueError('Prior image changed during publication')
        x={k:shot[k] for k in ('key','op','family','zone','lod','geometry','copies','width','height','lens')}
        x.update(sectionCamera=shot.get('sectionCamera',False),pixels=sum(a['pixels']-a['reversePixels'] for a in shot['exposed'] if a['family']==x['family']),
                 maps=sorted(shot['materials']),alpha='cutout' in shot,maskBack=shot.get('maskedReverse',0),
                 reverse=shot.get('opaqueReverse',shot['reverse']),image=digest+'.jpg',
                 distance=round(sum((a-b)**2 for a,b in zip(shot['eye'],shot['aim']))**.5,3))
        (out/x['image']).write_bytes(data)
        records.append(x)
    if not records:raise ValueError('No matched images')
    result=dict(records=records,snapshot=summary['recipe']['recipe'],methods=len({x['op'] for x in records}))
    if triage:
        t=json.loads(triage.read_bytes())
        for name in ('summary.json','variants.csv','families.csv.gz'):
            if t['inputs'][name]!=sha256((checked/name).read_bytes()).hexdigest():
                raise ValueError('Different projection inputs '+name)
        result['triageSHA256']=sha256(triage.read_bytes()).hexdigest()
        result['coverage']={k:t[k] for k in ('method','lod','totals','sameLensImplementation')}
    with (out/'index.tmp').open('w') as file:json.dump(result,file,separators=(',',':'))
    (out/'index.tmp').replace(out/'index.json')
    print(len(records),'paired images')

if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    for key in ['gallery','checked','out']:cli.add_argument(key,type=Path)
    cli.add_argument('--previous',type=Path,action='append',default=[])
    cli.add_argument('--triage',type=Path)
    args=cli.parse_args()
    index(args.gallery,args.checked,args.out,args.triage,args.previous)
