"""Run from workshop root. Paired native comparisons of the UV-only experiment."""
import sys,json,hashlib
from pathlib import Path
from PIL import Image
sys.path.insert(0,'review')
import correspondence as c

p=Path(__file__).resolve().parent
old=Path(sys.argv[1]).resolve()
out=Path(sys.argv[2]).resolve()
out.mkdir(parents=True,exist_ok=False)
lod=int(sys.argv[3])
assert lod in (0,1)
root=(p if lod else old)/'frames'
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
for tone in ('grey', 'finish'):
    spec=json.loads((p/'matches.json').read_bytes())
    rec=json.loads((root/(tone+'.json')).read_bytes())
    for cell,row in spec.items():
        name='Ulvarys-ShelfJoints-'+str(lod)+('-grey' if tone=='grey' else '')+'.jpg'
        row['image']=str(root/name)
        if sha(root/name)!=rec[name]['image']:raise ValueError(name)
        x,y,w,h=row['rect']
        row['rect']=[x/1120,y/840,w/1120,h/840]
    assignment=out/(tone+'.json')
    assignment.write_text(json.dumps(spec,indent=1)+'\n')
    folder=out/tone
    c.run(p/'study.png', assignment, folder)
    data=c.verify(folder)
    print(tone,data['counts'],flush=True)
    for cell in c.CELLS:
        a=Image.open(folder/'reference'/(cell+'.png'))
        b=Image.open(folder/'actual'/(cell+'.png'))
        pair=Image.new('RGB',(a.width+b.width+8,max(a.height,b.height)),'#152525')
        pair.paste(a)
        pair.paste(b,(a.width+8,0))
        pair.save(out/(tone+'-'+cell+'.png'))
