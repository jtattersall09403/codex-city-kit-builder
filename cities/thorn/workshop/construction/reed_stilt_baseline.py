from pathlib import Path
from tempfile import TemporaryDirectory
from functools import partial
import json
import os,sys
repo=Path(os.environ.get("THORN_REPO",".")).resolve()
for folder in ("kits/core","kits/materials","kits/blackwood","kits/thornmarsh","review","viewer","cities/thorn"):
    sys.path.append(str(repo/folder))
os.environ.setdefault("KIT_PROFILE","game")
import estuary,house,roomkit,thorn_lens
MATS=Path(os.environ['REED_MATS'])
META=roomkit.read(MATS/'index.json')
OUT=Path(os.environ['REED_OUT'])
VIEWS={'water': [[8,-9,-1.18],[0,0,.04],32.],
       'walk':[[-3,-6,1.65],[-2.7,2,.6],32.]}
def _wall(f):
    house._bay(f,'reed',False)
def _door(f):
    house._bay(f,'reed',True)
def bed(f):
    # Neutral silt bed as baseline visual context; not a measured terrain fixture.
    f.box('earth',0,0,-2.9,28,29,.2,hit=True)
lib={'OldDeck':estuary.base,'ReedWall':_wall,'ReedDoor':_door,'Bed':bed}
rows=[['OldDeck',0,0,0,0,'Waterfront',1,1,1],
      ['Bed',0,0,0,0,'land',1,1,1],
      ['ReedWall',3.119,-1.6,0,1.5707963,'Waterfront',1,1,1],
      ['ReedWall',3.119,1.6,0,1.5707963,'Waterfront',1,1,1],
      ['ReedDoor',-1.1,-1.6,0,-1.5707963,'Waterfront',1,1,1],
      ['ReedWall',-1.1,1.6,0,-1.5707963,'Waterfront',1,1,1],
      ['ReedWall',1.01,-3.2,0,0,'Waterfront',1,1,1],
      ['ReedWall',1.01,3.2,0,3.1415926,'Waterfront',1,1,1]]
with TemporaryDirectory() as work:
    d=Path(work);_,counts=roomkit.bake(d,lib,rows,META,interior=False);o={'counts':counts}
    for k,v in VIEWS.items():
        for pas,lvl,grey in [('near',0,False),('grey',0,True)]:
            img,r=thorn_lens.render(d/'atlas',v,1000,lvl,grey,MATS,3,20.,sea=-2.4,soiled=not grey,sun_direction=(.39,-.74,.88))
            path=OUT/f'baseline-{k}-{pas}.jpg';img.save(path,quality=92,subsampling=0);r['sha256']=thorn_lens.digest(path);o[path.name]=r
    (OUT/'baseline.json').write_text(json.dumps(o,indent=1)+'\n')
