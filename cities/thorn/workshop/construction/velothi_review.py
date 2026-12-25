from pathlib import Path
from functools import partial
from tempfile import TemporaryDirectory
import json,hashlib,argparse,sys
import numpy as np
from PIL import Image
from fabric import Fabric
import roomkit,thorn_lens,headroom
from velothi_crown import pavilion,dimensions,_outer,_inner
from fittings import lantern
from test_velothi_crown import proof,EXAMPLES
from math import pi,cos,sin

MATS=Path(__import__('os').environ.get('VELOTHI_MATS','work/Thorn/materials'))
META=roomkit.read(MATS/'index.json')
VIEWS={'front':[[0,-13.8,1.72],[.1,0,3.75],31.],
       'head':[[2.7,-5.6,1.65],[2.6,-1.2,1.62],37.],
       'roof':[[4.3,-8.4,9.3],[2.8,0,6.15],31.],
       'reverse':[[-6.4,8.6,2.3],[-2.8,0,4.2],31.]}

def lamp(f):
    f.box('iron',0,.025,.172,.096,.092,.471,.012)
    f.beam('bronze',(0,.016,.364),(0,-.315,.364),.047,rounds=7)
    f.beam('iron',(0,-.014,.183),(0,-.194,.356),.027)
    with f.at(0,-.288,-.049):lantern(f,True)


def ledge(f):
    f.box('oldstone',0,0,.36,.48,.36,.72,.015,True)
    f.box('patina',0,0,.72,.82,.55,.13,.019,True)

def ground(f):
    f.box('flags',0,-1.6,-.48,15,13,.28,0,True)

def fixture():
    lib={k:partial(pavilion,radius=r,shaft=h,cap=c,steps=True)
         for k,(r,h,c) in EXAMPLES.items()}
    lib.update(VelothiLamp=lamp,VelothiLedge=ledge,VelothiDeck=ground)
    rows=[['VelothiDeck',0,0,0,0,'Street surfaces',1,1,1]]
    for k,x,side in [('VelothiBlue',-2.8,-1),('VelothiGold',2.6,1)]:
        r,h,c=EXAMPLES[k];d=dimensions(r,h,c)
        z=1.53;a=1.5*pi+side*.69
        rr=_outer(d,z)-.026
        rows.append([k,x,0,0,0,'Velothi',1,1,1])
        rows.append(['VelothiLamp',x+rr*cos(a),rr*sin(a),z,a+pi/2,'Velothi',1,1,1])
        rows.append(['VelothiLedge',x,.85 if r<2.5 else 1.3,0,0,'Velothi',1,1,1])
    return lib,rows

def render(OUT):
    OUT.mkdir(parents=True,exist_ok=True)
    lib,rows=fixture()
    doc={'scope':'Two representative physical pavilion studies at trial dimensions; no full shrine precinct closure or grade.',
         'proof':proof(META),'views':{}}
    with TemporaryDirectory() as temp:
        d=Path(temp)
        _,counts=roomkit.bake(d,lib,rows,META,interior=False)
        doc['counts']=counts
        for name,view in VIEWS.items():
            for pass_,lev,grey in [('near',0,False),('grey',0,True),('mid',1,False)] if name=='front' else [('near',0,False),('grey',0,True)]:
                img,report=thorn_lens.render(d/'atlas',view,1160 if name=='front' else 960,lev,grey,MATS,3,20.,soiled=not grey,sun_direction=(.39,-.74,.88))
                fn=OUT/(name+'-'+pass_+'.jpg')
                img.save(fn,quality=94,subsampling=0)
                report['imageSha256']=hashlib.sha256(fn.read_bytes()).hexdigest()
                doc['views'][fn.name]=report
    # Held-back taller blue and alternate broad gold variant. Both
    # preserve the same metal and aperture family under another radius.
    for key,tag,view in [('VelothiTall','tall',[[4.2,-14.6,1.65],[0,0,5.25],31.]),
                         ('VelothiGoldTall','gold-tall',[[4.2,-14.9,1.65],[0,0,4.55],31.])]:
        with TemporaryDirectory() as temp:
            d=Path(temp)
            _,counts=roomkit.bake(d,lib,[['VelothiDeck',0,0,0,0,'Street surfaces',1,1,1],
                    [key,0,0,0,0,'Velothi',1,1,1]],META,interior=False)
            doc[tag+'Counts']=counts
            for pass_,lev,grey in [('near',0,False),('grey',0,True),('mid',1,False)]:
                img,report=thorn_lens.render(d/'atlas',view,960,lev,grey,MATS,3,20.,
                                            soiled=not grey,sun_direction=(.39,-.74,.88))
                fn=OUT/(tag+'-'+pass_+'.jpg')
                img.save(fn,quality=94,subsampling=0)
                report['imageSha256']=hashlib.sha256(fn.read_bytes()).hexdigest()
                doc['views'][fn.name]=report
    (OUT/'receipt.json').write_text(json.dumps(doc,indent=1)+'\n')
    print(doc['counts'],doc['tallCounts'],{k:v['roofDelta'] for k,v in doc['proof'].items()})

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',required=True,type=Path)
    render(parser.parse_args().out)

