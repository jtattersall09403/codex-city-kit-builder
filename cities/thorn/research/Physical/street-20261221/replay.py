"""Generate the two standard Line-0 comparisons. New renders need new notes."""
from pathlib import Path
import hashlib,sys,subprocess,json,shutil,os
from PIL import Image
tool,study,scene,notes,out=map(lambda v:Path(v).resolve(),sys.argv[1:])
digest=lambda path:hashlib.sha256(path.read_bytes()).hexdigest()
out.mkdir(parents=True)
os.chdir(out)
shutil.copyfile(study,'study.png')
rects=[(32,188,348,319),(249,212,562,354),(492,211,854,364),(686,196,992,370),
       (48,274,339,465),(274,304,546,478),(487,296,837,469),(682,277,979,487),
       (34,412,342,571),(264,414,539,573),(483,414,817,572),(685,422,1024,575)]
rows=json.loads(notes.read_text())
sources={'study':digest(study),'tool':digest(tool)}
for suffix,dest,field in [('-grey','Grey','grey'),('','Finished','finish')]:
    name='Line-0'+suffix
    for ext in ('.jpg','.json'):
        path=scene/(name+ext)
        shutil.copyfile(path,path.name)
        sources[path.name]=digest(path)
    meta=json.loads(Path(name+'.json').read_text())
    assert meta['image']==sources[name+'.jpg'] and meta['grey']==bool(suffix)
    assert Image.open(name+'.jpg').size==(1024,768) and not meta['missing'] and meta['level']==0
    def identity(m):
        return tuple(m[k] for k in ('atlas','mesh','view','width','height','level','sunDirection','renderer','triangles','placed','covered','reverse'))
    if suffix: grey=identity(meta)
    else: assert identity(meta)==grey
    table={}
    for i,(x,y,r,b) in enumerate(rects):
        key='ABCD'[i%4]+str(i//4+1)
        item=rows[key]
        table[key]=dict(feature=item[0],note=item[1 if suffix else 2],defects=item[3:],missing=key in ['B2','B3','C3'],image=name+'.jpg',rect=[x/1024,y/768,(r-x)/1024,(b-y)/768])
    path=Path('matches'+suffix+'.json')
    path.write_text(json.dumps(table,indent=2)+'\n')
    subprocess.run([sys.executable,tool,'study.png',path,dest],check=True)
    subprocess.run([sys.executable,tool,'--verify',dest],check=True)
Path('inputs.json').write_text(json.dumps(sources,indent=2)+'\n')
