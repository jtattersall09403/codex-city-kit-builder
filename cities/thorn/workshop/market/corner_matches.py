"""Archive two verified sets of enlarged pairs, and a compact index for GitHub."""
import argparse
import hashlib
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory

import correspondence


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def compare(folder, dest):
    control = json.loads((folder/'corner.json').read_bytes())
    detail = json.loads((folder/'detail.json').read_bytes())
    cost = json.loads((folder/'cost.json').read_bytes())
    frames = {name:value for group in [control,*detail.values()]
              for name,value in group.items() if name.endswith('.jpg')}
    for name, frame in frames.items():
        if (sha(folder/name) != frame['image'] or frame['atlas'] != cost['hashes']['city.json']
                or frame['mesh'] != cost['hashes'][f"city{frame['level']}.bin"]):
            raise ValueError(f'{name} changed or came from another assembly')
    if any(frames[k]['level'] != 0 for k in ('turn.jpg','spout.jpg','corner.jpg')):
        raise ValueError('Expected a near capture')
    for target in ('corner','turn','spout'):
        near = frames[target+'.jpg']
        grey = frames[target+'-grey.jpg']
        if near['grey'] or not grey['grey'] or near['level'] or grey['level']:
            raise ValueError('Incorrect camera pass')
        for field in ('view','width','height','sunDirection','renderer'):
            if near[field] != grey[field]:
                raise ValueError((target,field))
            if target == 'corner' and near[field] != frames['corner-far.jpg'][field]:
                raise ValueError(('Distance switch moved',field))
    if frames['corner-far.jpg']['level'] != 1 or frames['corner-far.jpg']['grey']:
        raise ValueError('Expected a textured mid cut')
    return pairs(folder,dest,frames)


def fixtures(folder,dest):
    views=json.loads((folder/'views.json').read_bytes())
    frames={k:v for k,v in views.items() if k.endswith('.jpg')}
    for key,frame in frames.items():
        if sha(folder/key)!=frame['image']:
            raise ValueError(key+' changed')
    for name in ('lamp','east'):
        near, grey = (frames[name+k] for k in ('.jpg','-grey.jpg'))
        if near['grey'] or not grey['grey'] or near['level'] or grey['level']:
            raise ValueError('Incorrect camera pass')
        for field in ('view','width','height','sunDirection','renderer','atlas','mesh'):
            if near[field]!=grey[field]:
                raise ValueError((name,field))
    mid=frames['lamp-mid.jpg']
    if mid['level']!=1 or mid['grey'] or any(mid[field]!=frames['lamp.jpg'][field]
                for field in ('view','width','height','sunDirection','renderer','atlas')):
        raise ValueError('Lamp distance switch moved')
    costs=json.loads((folder.parent/'return'/'cost.json').read_bytes())['hashes']
    for name in ('lamp.jpg','lamp-mid.jpg'):
        frame=frames[name]
        if frame['atlas']!=costs['city.json'] or frame['mesh']!=costs[f"city{frame['level']}.bin"]:
            raise ValueError('Packed trial source changed')
    return pairs(folder,dest,frames)


def pairs(folder,dest,frames,*,study='study.jpg',assignments='matches.json'):
    original = folder/assignments
    items = correspondence.parse(original.read_bytes())
    output = dict(study=sha(folder/study), assignments=sha(original),
                  frames={k:v['image'] for k,v in frames.items()}, cells={})
    for variant in ('finish','grey'):
        for item in items.values():
            if not item['unavailable']:
                filename = item['image']
                if variant == 'grey':
                    filename = filename.replace('.jpg','-grey.jpg')
                if (filename not in frames or frames[filename]['level'] != 0
                        or frames[filename]['grey'] != (variant=='grey')):
                    raise ValueError('Unregistered pass '+filename)
                item['image'] = filename
        mapping = dest/(variant+'.json')
        mapping.write_text(json.dumps(items,indent=1))
        correspondence.run(folder/study,mapping,dest/variant)
        review = correspondence.verify(dest/variant)
        for k,v in review['cells'].items():
            entry = dict(status=v['status'],studyBox=v['studyBox'],actualBox=v.get('actualBox'))
            previous = output['cells'].setdefault(k,entry.copy())
            if any(previous[key]!=value for key,value in entry.items()):
                raise ValueError('Changed framing at '+k)
            if 'source' in v:
                previous[variant] = v['image']
        print(variant,review['counts'])
    return output


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('destination',type=Path,help='new local review directory')
    ap.add_argument('--fixtures',action='store_true')
    args=ap.parse_args()
    dest=args.destination.resolve()
    folder=Path('cities/thorn/research/Physical/merchant/return').resolve()
    if args.fixtures:
        folder=folder.parent/'lamps'
    os.chdir(folder)
    with TemporaryDirectory(dir=dest.parent) as tmp:
        summary=(fixtures if args.fixtures else compare)(folder,Path(tmp))
        (Path(tmp)/'pairs.json').write_text(json.dumps(summary,indent=1)+'\n')
        dest.mkdir()
        for item in Path(tmp).iterdir():
            item.rename(dest/item.name)


if __name__=='__main__':
    main()
