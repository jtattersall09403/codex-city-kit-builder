"""Fitted sales return, rear passage and stepped drain. Use a fresh study folder."""
import argparse
import json
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import numpy as np

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'patina'))
import probe
from probe import Fabric, roomkit, thorn_lens
import contact
import return_course as wall
import screens

VIEWS={
    'front': ([-.89,-6.38,1.02],[0,-.32,1.49],35.),
    'sill':  ([-.91,-.75,1.28],[.56,1.83,1.18],26.),
    'step':  ([1.05,-2.82,.52],[-.07,-.656,.24],29.),
    'rear':  ([-.65,2.56,1.72],[.38,.24,2.30],26.),
}


def blind(f):
    screens.blind(f,width=1.40,drop=1.04)


LIB={probe.KEY:probe.fixture,
    'MarketReturn':wall.shop,
    'MarketCeiling':wall.ceiling,
    'MarketApron':wall.apron,
    'MarketPassage':wall.passage,
    'MarketShop':wall.counter_room,
    'MarketShade':blind,
    'MarketWall':wall.neighbour}


def layout():
    host=Fabric('MarketReturn',1,profile='game')
    wall.shop(host)
    socket,=[s[1:] for s in host.sockets if s[0]=='screen']
    rows=[]
    for name in LIB:
        poses=[(0.,0.,0.,0.)]
        if name=='MarketShade':
            poses=[socket]
        if name=='MarketWall':
            poses=[(-3.60,0.,0.,0.),(3.60,0.,0.,0.)]
        rows.extend([[name,*pose,'Tsonac',1.,1.,1.] for pose in poses])
    return rows


def overlay(materials,patina,folder):
    """Use the verified mineral palette and keep untouched inputs read only."""
    dest=folder/'materials'
    dest.mkdir()
    meta=roomkit.read(materials/'index.json')
    overrides=roomkit.read(patina/'index.json')
    meta.update(overrides)
    for name in meta:
        root=patina if name in overrides else materials
        for suffix in ('','_n','_r'):
            path=root/(name+suffix+'.png')
            if path.is_file():
                (dest/path.name).symlink_to(path.resolve())
    roomkit.write(dest/'index.json',meta)
    return dest,meta


def build(folder,materials,patina,dest,preview):
    probe.soil(folder)
    os.environ['SOIL_STRENGTH']='1.42'
    maps,meta=overlay(materials,patina,folder)
    model,counts=roomkit.bake(folder,LIB,layout(),meta,interior=False)
    atlas=folder/'atlas'
    report=dict(layout=model['layout'],triangles=counts,renders={},pieces={})
    for name,info in model['pieces'].items():
        report['pieces'][name]=dict(hulls=len(info['hulls']),sockets=info['sockets'],
            triangles=[sum(n//3 for m,o,n in info[d]) for d in ('0','1')])
    report['checks']=contact.audit(folder,model)
    print(counts,flush=True)
    if not preview and os.getenv('NIF_WRITER'):
        report['SSE']=contact.transfer(folder,model)
        print('Read back and rebound',len(model['pieces'])*2,'NIFs',flush=True)
    from hashlib import sha256
    report['sources']={p.name:sha256(p.read_bytes()).hexdigest() for p in [
        Path(__file__),Path(contact.__file__),Path(wall.__file__),Path(screens.__file__),
        Path(probe.__file__),Path(probe.stone.__file__),Path(probe.surface.__file__),
        folder/'soil.json',folder/'soil-sources.json',maps/'index.json']}
    for key,view in VIEWS.items():
        passes=[('near',0,False)]
        if not preview and key in ('front','sill','step'):
            passes.extend([('grey',0,True),('mid',1,False)])
        for label,level,grey in passes:
            name=key+'-'+label
            dest_file=dest/(name+'.jpg')
            im,log=thorn_lens.render(atlas,view,660 if preview else 880,level,grey,
                   maps,4 if preview else 8,10,soiled=not grey,sun_direction=(-.29,-.96,.395))
            print(name,log['reverse'],log['missing'],flush=True)
            if log['missing'] or log['reverse']>.001*log['covered']:
                raise ValueError(log)
            im.save(dest_file,quality=90,optimize=True,subsampling=0)
            report['renders'][name]=dict(log,image=thorn_lens.digest(dest_file))
    roomkit.write(dest/'report.json',report)


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('materials',type=Path)
    parser.add_argument('patina',type=Path)
    parser.add_argument('out',type=Path)
    parser.add_argument('--preview',action='store_true')
    args=parser.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory() as tmp:
        build(Path(tmp),args.materials,args.patina,args.out,args.preview)
