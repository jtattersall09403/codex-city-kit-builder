"""Single-process diagnostic contact sheets of legacy room meshes."""
import json,sys,time
from functools import lru_cache
from pathlib import Path
from PIL import Image,ImageFont,ImageDraw
from types import SimpleNamespace
import numpy as np
import thorn_lens as lens

site=Path('/workspace/freeze/work/Thorn')
rooms=site/'atlas/rooms'
maps=Path('/workspace/baymaps')
out=Path('stills')
out.mkdir(exist_ok=True)
def read(p): return json.loads(p.read_bytes())
def write(p,v): p.write_text(json.dumps(v,indent=1)+'\n')
index=read(rooms/'index.json')
by_shell={r['shell']:r for r in index.values()}
lens.digest=lru_cache(None)(lens.digest)

# Avoid decoding the same source maps or building the same mip for every room.
# Pass the original PIL reductions back to the workshop's sampler.
class Cached:
    def __init__(self,path):
        with Image.open(path) as im:
            self.image=im.convert('RGB')
        self.size=self.image.size
        self.data=np.asarray(self.image)
        self.levels={}
    def __enter__(self): return self
    def __exit__(self,*args): pass
    def convert(self,kind):
        assert kind=='RGB'
        return self
    def __array__(self,dtype=None,copy=None): return np.asarray(self.data,dtype=dtype)
    def reduce(self,k):
        if k not in self.levels:self.levels[k]=np.asarray(self.image.reduce(k))
        return self.levels[k]
lens.Image=SimpleNamespace(open=lru_cache(maxsize=64)(Cached),fromarray=Image.fromarray)

def font(size,bold=False):
    return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if bold else '')+'.ttf',size)

def capture(key,view,width,level=0,grey=False,ao=4):
    r=by_shell[key]
    atlas=rooms/key/'atlas'
    cam=read(atlas/'views.json')[view]
    assert cam==r['views'][view]
    name=f'{key}-{view}-{width}-{level}'+('-grey' if grey else '')
    dest=out/(name+'.jpg')
    if not dest.exists():
        t=time.time()
        image,report=lens.render(atlas,cam,width,level,grey,maps,ao,2.)
        image.save(dest,quality=95,subsampling=0)
        report.update(shell=key,roomRevision=r['revision'],viewName=view,
                      cameraSource=str(atlas/'views.json'),viewsSha=lens.digest(atlas/'views.json'),
                      jpegSha=lens.digest(dest),materialsRoot=str(maps))
        write(dest.with_suffix('.json'),report)
        print(name,round(time.time()-t,2),report['missing'],flush=True)
    return dest

def sheet(rows,name,title,columns,width=320,level=0,grey=False,ao=4):
    height=width*3//4
    gap=12
    n=(len(rows)+columns-1)//columns
    im=Image.new('RGB',(gap+columns*(width+gap),82+n*(height+54)),(24,27,31))
    d=ImageDraw.Draw(im)
    d.text((gap,9),title,font=font(22,True),fill='#f0eada')
    d.text((gap,41),'THORN    /    Compact legacy rooms    •    actual meshes    •    '+('grey' if grey else 'textured')+'    •    '+('forced mid' if level else 'near')+'    •    diagnostic lighting',font=font(14),fill='#c6b685')
    reports=[]
    for i,(key,view) in enumerate(rows):
        p=capture(key,view,width,level,grey,ao)
        r=by_shell[key]
        report=read(p.with_suffix('.json'))
        reports.append(str(p.with_suffix('.json')))
        x=gap+(i%columns)*(width+gap);y=74+(i//columns)*(height+54)
        with Image.open(p) as img: im.paste(img,(x,y))
        d.text((x,y+height+4),key.removeprefix('HomeThorn_'),font=font(16,True),fill='#e9e3d6')
        d.text((x+width-2,y+height+4),view,font=font(15),anchor='ra',fill='#c8b784')
        d.text((x,y+height+25),f"{report['view'][2]} mm    •    {report['triangles']:,} triangles"+('    •    fallback' if report['missing'] else ''),font=font(12),fill='#b4c1c5')
    dest=Path(name+'.jpg')
    im.save(dest,quality=95,subsampling=0)
    write(Path(name+'.json'),dict(title=title,sheets=reports,sha256=lens.digest(dest)))
    print('SHEET',dest,flush=True)

rep=[('HomeThorn_'+k,v) for k,v in [('ThornPalace','Entry'),('SaintRoris','Rise'),('Ulvarys','Stacks'),('DockTavern','Guest'),('MothBarracks','Bunks')]]+[('QueenHold','Coast')]
preferred={k:v for k,v in rep}
preferred.update(HomeThorn_MothArms='Counter',HomeThorn_MothBond='Guard',HomeThorn_Canal19='Loft',HomeThorn_Canal01='Rise',HomeThorn_Cardruhn='Work')
def row(key):
    views=by_shell[key]['views']
    return key,preferred.get(key,'Entry' if 'Entry' in views else next(iter(views)))
if __name__=='__main__':
    sheet(rep,'first','01    /    Palace, shrine, counting house, tavern, fort and hold',3,384,ao=6)
    for stem,keys in [('city',list(by_shell)[:17]),('canal-a',list(by_shell)[17:33]),('canal-b',list(by_shell)[33:45]),('fort-ships',list(by_shell)[45:])]:
        sheet([row(k) for k in keys],stem,stem.title()+'    /    Frozen inventory',4)
    sheet(rep,'first-grey','01    /    Form and projection',3,384,grey=True,ao=6)
    sheet(rep,'first-mid','01    /    Camera-matched mid cut',3,384,level=1,ao=6)
