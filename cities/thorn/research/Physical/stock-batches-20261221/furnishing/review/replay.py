"""Generate the two standard Walls-0 comparisons. New renders need new notes."""
from pathlib import Path
import hashlib,sys,subprocess,json,shutil,os
from PIL import Image
tool,study,scene,notes,out=map(lambda v:Path(v).resolve(),sys.argv[1:])
digest=lambda path:hashlib.sha256(path.read_bytes()).hexdigest()
out.mkdir(parents=True)
os.chdir(out)
shutil.copyfile(study,'study.png')
rects=[(123, 204, 252, 296), (224, 190, 463, 304), (428, 189, 681, 304), (628, 188, 825, 308), (75, 274, 309, 415), (244, 268, 476, 400), (428, 278, 683, 415), (615, 274, 849, 458), (70, 354, 307, 503), (224, 333, 474, 493), (420, 342, 685, 529), (625, 413, 862, 529)]
rows=json.loads(notes.read_text())
sources={'study':digest(study),'tool':digest(tool)}
for suffix,dest,field in [('-grey','Grey','grey'),('','Finished','finish')]:
    name='Walls-0'+suffix
    for ext in ('.jpg','.json'):
        path=scene/(name+ext)
        shutil.copyfile(path,path.name)
        sources[path.name]=digest(path)
    meta=json.loads(Path(name+'.json').read_text())
    assert meta['image']==sources[name+'.jpg'] and meta['grey']==bool(suffix)
    assert Image.open(name+'.jpg').size==(896,672) and not meta['missing'] and meta['level']==0
    def identity(m):
        return tuple(m[k] for k in ('atlas','mesh','view','width','height','level','sunDirection','renderer','triangles','placed','covered','reverse'))
    if suffix: grey=identity(meta)
    else: assert identity(meta)==grey
    table={}
    for i,(x,y,r,b) in enumerate(rects):
        key='ABCD'[i%4]+str(i//4+1)
        item=rows[key]
        table[key]=dict(feature=item[0],note=item[1 if suffix else 2],defects=item[3:],missing=key in ['D2'],image=name+'.jpg',rect=[x/896,y/672,(r-x)/896,(b-y)/672])
    path=Path('matches'+suffix+'.json')
    path.write_text(json.dumps(table,indent=2)+'\n')
    subprocess.run([sys.executable,tool,'study.png',path,dest],check=True)
    subprocess.run([sys.executable,tool,'--verify',dest],check=True)
Path('inputs.json').write_text(json.dumps(sources,indent=2)+'\n')
