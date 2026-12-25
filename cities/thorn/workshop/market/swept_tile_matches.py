"""Reconstruct the proof's twelve native pairs for the opt-in game mid cut."""
import argparse,json,os
from pathlib import Path
from hashlib import sha256
import correspondence

def digest(path):return sha256(Path(path).read_bytes()).hexdigest()

def run(folder,dest):
    folder,dest=folder.resolve(),dest.resolve()
    r=json.loads((folder/'report.json').read_text())
    frames=r['views']['files']
    for name,meta in frames.items():
        assert digest(folder/name)==meta['image']
        assert meta['mesh']==r['atlasHashes'][f"city{meta['level']}.bin"]
        assert meta['atlas']==r['atlasHashes']['city.json']
    for name in ('upper','street','water','held'):
        near,mid=frames[name+'.jpg'],frames[name+'-mid.jpg']
        assert near['level']==0 and mid['level']==1
        for key in ('view','width','height','sunDirection','renderer'):
            assert near[key]==mid[key],(name,key)
    for name in ('upper','held'):
        mid,grey=frames[name+'-mid.jpg'],frames[name+'-mid-grey.jpg']
        assert not mid['grey'] and grey['grey'] and grey['level']==1
        for key in ('view','width','height','sunDirection','renderer','atlas','mesh'):
            assert mid[key]==grey[key]
    items=correspondence.parse((folder/'matches.json').read_bytes())
    dest.mkdir();os.chdir(folder)
    answer=dict(scope='Fresh reference, actual game mid gray and finish, all 12 native pairs',study=digest(folder/'study.jpg'),assignments=digest(folder/'matches.json'),frames={k:v['image'] for k,v in frames.items()},cells={})
    for variant in ('finish','grey'):
        for item in items.values():
            if not item['unavailable']:
                name=item['image']
                if variant=='grey':name=name.replace('.jpg','-grey.jpg')
                assert frames[name]['level']==1 and frames[name]['grey']==(variant=='grey')
                item['image']=name
        mapping=dest/(variant+'.json');mapping.write_text(json.dumps(items,indent=1))
        correspondence.run(folder/'study.jpg',mapping,dest/variant)
        archive=correspondence.verify(dest/variant)
        assert archive['counts']=={'matched':12}
        answer[variant+'Counts']=archive['counts']
        answer[variant+'ArchiveSha256']=digest(dest/variant/'files.sha256')
        for k,v in archive['cells'].items():
            item=answer['cells'].setdefault(k,{})
            item[variant]={q:v[q] for q in ('status','studyBox','actualBox','image','referenceTile','actualTile','zoom') if q in v}
    (dest/'pairs.json').write_text(json.dumps(answer,indent=1)+'\n')
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('folder',type=Path);p.add_argument('dest',type=Path);q=p.parse_args();run(q.folder,q.dest)
