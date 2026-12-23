"""Reconstruct the non-scoring diagnostic pairs without versioning duplicate crops."""
from pathlib import Path
import json, hashlib, sys, os
here=Path(__file__).resolve().parent
root=here.parents[3]
sys.path.insert(0,str(root/'skills/derive-architecture-kit/scripts'))
import correspondence as pairs
def main(out,revised=False):
    base=Path("../stone/revised" if revised else "build")
    os.chdir(here)
    check=json.loads((base/'report.json').read_text())['renders']
    for k in ('near','grey','mid','detail','detail-grey'):
        assert hashlib.sha256((base/(k+'.jpg')).read_bytes()).hexdigest()==check[k]['image']
    for a,b in [('near','grey'),('near','mid'),('detail','detail-grey')]:
        for attr in ('atlas','view','width','height','sunDirection','placed')+(() if b=='mid' else ('mesh',)):
            assert check[a][attr]==check[b][attr],attr
    table=json.loads(Path('revised.json' if revised else 'cells.json').read_text())
    for mode in ('grey','near','mid'):
        matches={}
        for cell,(title,box,note) in table.items():
            x,y,w,h=box
            matches[cell]=dict(feature=title,image=f'{base}/{mode}.jpg',rect=[x/880,y/660,w/880,h/660],note=note,defects=[note],measurements={'framePx':box})
        out.mkdir(exist_ok=True,parents=True)
        p=out/(mode+'.json')
        p.write_text(json.dumps(matches,indent=1))
        pairs.run(Path('Lintel.png'),p,out/mode)
        pairs.verify(out/mode)
if __name__=='__main__':main(Path(sys.argv[1]).resolve(),'--revised' in sys.argv[2:])
