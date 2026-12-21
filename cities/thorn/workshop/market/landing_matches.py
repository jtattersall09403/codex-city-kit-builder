"""Verify the two camera correspondence sets for the new merchant sample."""
from pathlib import Path
from tempfile import TemporaryDirectory
import argparse,json,os
from corner_matches import pairs,sha


def match(folder,dest,which):
    views=json.loads((folder/'views.json').read_bytes())
    frames={k:v for k,v in views.items() if k.endswith('.jpg')}
    for k,frame in frames.items():
        if sha(folder/k)!=frame['image']:raise ValueError(k+' changed')
    fields=('view','width','height','sunDirection','renderer','atlas','mesh')
    for name in ('street','foot','back','apron'):
        near,grey=(frames[name+s] for s in ('.jpg','-grey.jpg'))
        if near['level'] or near['grey'] or not grey['grey'] or grey['level']:
            raise ValueError('Wrong camera pass '+name)
        if any(near[k]!=grey[k] for k in fields):
            raise ValueError('Matched passes are from different assemblies '+name)
    for name in ('street','back'):
        mid=frames[name+'-mid.jpg']
        if mid['level']!=1 or mid['grey'] or any(mid[k]!=frames[name+'.jpg'][k] for k in fields[:-1]):
            raise ValueError('Distance control changed camera')
    if 'packed.json' in {p.name for p in folder.iterdir()}:
        report=json.loads((folder/'packed.json').read_bytes())
        for k,meta in frames.items():
            if meta['atlas']!=report['hashes']['city.json'] or meta['mesh']!=report['hashes'][f"city{meta['level']}.bin"]:
                raise ValueError('Model from a different export: '+k)
    study,assign=('back-study.jpg','back-matches.json') if which=='back' else ('study.jpg','matches.json')
    return pairs(folder,dest,frames,study=study,assignments=assign)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('destination',type=Path)
    cli.add_argument('--back',action='store_true')
    args=cli.parse_args()
    dest=args.destination.resolve()
    folder=Path('cities/thorn/research/Physical/merchant/landing').resolve()
    os.chdir(folder)
    with TemporaryDirectory(dir=dest.parent) as tmp:
        summary=match(folder,Path(tmp),'back' if args.back else 'street')
        (Path(tmp)/'pairs.json').write_text(json.dumps(summary,indent=1)+'\n')
        dest.mkdir()
        for item in Path(tmp).iterdir():
            item.rename(dest/item.name)
