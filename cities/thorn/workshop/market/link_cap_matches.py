"""Reconstruct the link shoulder trial's native correspondence crops and audit.
Run from repo root in workshop environment:
  python cities/thorn/workshop/market/link_cap_matches.py <evidence folder> <new temp archive>
The sheltered factor trial folder contains report.json, study.jpg, matches.json and frames.
"""
import argparse
from pathlib import Path
import json
import os
from hashlib import sha256

from corner_matches import pairs
import correspondence


def digest(path):
    return sha256(Path(path).read_bytes()).hexdigest()


def review(folder,destination):
    folder,destination=folder.resolve(),destination.resolve()
    report=json.loads((folder/'report.json').read_text())
    frames=report['views']['files']
    for name,v in frames.items():
        level=v['level']
        if digest(folder/name)!=v['image'] or v['atlas']!=report['atlasHashes']['city.json'] or v['mesh']!=report['atlasHashes'][f'city{level}.bin']:
            raise ValueError('Incorrect capture '+name)
    for name in ('upper','reverse','side','street'):
        near=frames[name+'.jpg'];grey=frames[name+'-grey.jpg']
        if near['level'] or grey['level'] or near['grey'] or not grey['grey']:
            raise ValueError('Incorrect pass '+name)
        for key in ('view','width','height','sunDirection','renderer','atlas','mesh'):
            if near[key]!=grey[key]:raise ValueError((name,key))
    for name in ('street','upper'):
        a,b=frames[name+'.jpg'],frames[name+'-mid.jpg']
        if b['level']!=1 or b['grey']:
            raise ValueError('Incorrect mid '+name)
        for key in ('view','width','height','sunDirection','renderer','atlas'):
            if a[key]!=b[key]:raise ValueError((name,key))
    for name,v in report['beforeViews'].items():
        assert digest(folder/name)==v['image'] and v['atlas']==report['priorAtlas']['city.json'] and v['mesh']==report['priorAtlas']['city0.bin']
        current=frames[name.removeprefix('before-')]
        for key in ('view','width','height','sunDirection','renderer'):
            assert current[key]==v[key],(name,key)
    if (folder/'packed.json').exists():
        packed=json.loads((folder/'packed.json').read_text())
        if 'hashes' in packed:
            if packed['hashes']!=report['atlasHashes']:
                raise ValueError('Packing came from different geometry')
    destination.mkdir()
    os.chdir(folder)
    summary=pairs(folder,destination,frames)
    # Retain reconstructable crop hashes and bounds, without copying all
    # full-resolution render files into each of the two permanent archives.
    for name in ('finish','grey'):
        manifest=correspondence.verify(destination/name)
        summary[name+'Counts']=manifest['counts']
        for cell,row in manifest['cells'].items():
            summary['cells'][cell][name+'Tiles']={k:row[k] for k in ('referenceTile','actualTile','zoom') if k in row}
        summary[name+'ArchiveSha256']=digest(destination/name/'files.sha256')
    return summary


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('folder',type=Path);cli.add_argument('archive',type=Path)
    args=cli.parse_args()
    destination=args.archive.resolve()
    summary=review(args.folder,destination)
    (destination/'pairs.json').write_text(json.dumps(summary,indent=1,allow_nan=False)+'\n')
