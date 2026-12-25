"""Reconstruct the full 12-cell native correspondence archive for each cut."""
from pathlib import Path
import argparse,os,json,hashlib
import correspondence
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def run(folder,out):
    folder=folder.resolve();out=out.resolve();out.mkdir()
    frames=json.loads((folder/'verified/receipt.json').read_text())
    for name,meta in frames['views'].items():
        assert digest(folder/'verified'/name)==meta['image']
    for name in ('front','detail','rear','far'):
        ref=frames['views'][name+'.jpg']
        for suffix in ('-grey','-mid'):
            test=frames['views'][name+suffix+'.jpg']
            for k in ('view','width','height','sunDirection','renderer','atlas'): assert ref[k]==test[k],(name,k)
    people=correspondence.parse((folder/'matches.json').read_bytes())
    os.chdir(folder)
    summary={'study':digest(folder/'study.jpg'),'matches':digest(folder/'matches.json'),'cells':{}}
    for variant in ('finish','grey'):
        for v in people.values():
            if variant=='grey':v['image']=v['image'].replace('.jpg','-grey.jpg')
        mapping=out/(variant+'.json');mapping.write_text(json.dumps(people,indent=2)+'\n')
        correspondence.run(folder/'study.jpg',mapping,out/variant)
        archive=correspondence.verify(out/variant);assert archive['counts']=={'matched':12}
        summary[variant+'Counts']=archive['counts'];summary[variant+'Manifest']=digest(out/variant/'files.sha256')
        for k,v in archive['cells'].items():
            item=summary['cells'].setdefault(k,{})
            item[variant]={q:v[q] for q in ('status','studyBox','actualBox','image','referenceTile','actualTile','zoom')}
    (out/'pairs.json').write_text(json.dumps(summary,indent=1)+'\n')
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('folder',type=Path);p.add_argument('out',type=Path);a=p.parse_args();run(a.folder,a.out)
