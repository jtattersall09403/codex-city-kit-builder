"""Reconstruct both native cistern study comparisons from the immutable evidence."""
from pathlib import Path
import json,hashlib,argparse,os
import correspondence
from corner_matches import pairs

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main(d,out):
    d=d.resolve();out=out.resolve();r=json.loads((d/'integrated.json').read_text());frames=r['views']['files'];out.mkdir()
    for name,v in frames.items():
        assert sha(d/name)==v['image'];assert v['atlas']==r['atlasHashes']['city.json'];assert v['mesh']==r['atlasHashes']['city%d.bin'%v['level']]
    for k in r['views']['cameras']:
        near=frames[k+'.jpg'];grey=frames[k+'-grey.jpg'];assert all(near[t]==grey[t] for t in ('view','width','height','sunDirection','renderer','atlas','mesh'))
        if k+'-mid.jpg' in frames:assert all(near[t]==frames[k+'-mid.jpg'][t] for t in ('view','width','height','sunDirection','renderer','atlas'))
    os.chdir(d);summary=pairs(d,out,frames)
    for mode in ('finish','grey'):
        m=correspondence.verify(out/mode)
        summary[mode+'Counts']=m['counts']
        for c,v in m['cells'].items():summary['cells'][c][mode+'Tiles']={k:v[k] for k in ('referenceTile','actualTile','zoom') if k in v}
        summary[mode+'ArchiveSha256']=sha(out/mode/'files.sha256')
    (out/'pairs.json').write_text(json.dumps(summary,indent=1)+'\n')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('evidence',type=Path);p.add_argument('out',type=Path);a=p.parse_args();main(a.evidence,a.out)
