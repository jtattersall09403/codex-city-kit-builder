"""Share matched stock captures through the field register. No private paths."""
import argparse
from pathlib import Path
from hashlib import sha256
import json
import re

def index(gallery,checked,out,triage=None):
    summary=json.loads((gallery/'summary.json').read_bytes())
    evidence=json.loads((checked/'summary.json').read_bytes())
    if summary['recipe']!=evidence['recipe']:raise ValueError('Different surveys')
    valid={(v['image'],v['variantIndex']) for v in evidence['lens'] if v['status']=='matched'}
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
        x={k:shot[k] for k in ('key','op','family','zone','lod','geometry','copies','width','height','lens')}
        x.update(pixels=sum(a['pixels']-a['reversePixels'] for a in shot['exposed'] if a['family']==x['family']),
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
        result['coverage']={k:t[k] for k in ('method','lod','totals','sameLensImplementation')}
    with (out/'index.tmp').open('w') as file:json.dump(result,file,separators=(',',':'))
    (out/'index.tmp').replace(out/'index.json')
    print(len(records),'paired images')

if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    for key in ['gallery','checked','out']:cli.add_argument(key,type=Path)
    cli.add_argument('--triage',type=Path)
    args=cli.parse_args()
    index(args.gallery,args.checked,args.out,args.triage)
