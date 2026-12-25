"""Isolated physical flank proof. Dimensions in metres. No district edits."""
import argparse,hashlib,json,os
from pathlib import Path
from functools import partial
import numpy as np
import roomkit,thorn_lens
from velothi_review import MATS,META,ground,lamp,ledge
from velothi_crown import pavilion,dimensions,_outer
from math import pi,cos,sin
VIEWS={
 'front':[[5.2,-7.5,1.65],[0,0,2.88],34.],
 'detail':[[5.0,-3.7,1.65],[1.8,-1.15,1.63],36.],
 'rear':[[-4.9,6.0,1.75],[0,0,2.7],35.],
 'far':[[15.6,-22.5,4.95],[0,0,2.88],34.],
}
def run(root,output,mode):
    key='VelothiGold' if mode!='alt' else 'VelothiBlue'
    r,h,c=(2.937755,4.8,'gold') if mode!='alt' else (2.,6.,'blue')
    stock=pavilion
    if mode!='base':
        from velothi_flank import pavilion as stock
    lib={key:partial(stock,radius=r,shaft=h,cap=c,steps=True),'VelothiDeck':ground,
         'VelothiLedge':ledge,'VelothiLamp':lamp}
    d=dimensions(r,h,c)
    z=1.53;a=1.5*pi-.69
    rr=_outer(d,z)-.026
    rows=[['VelothiDeck',0,0,0,0,'Street surfaces',1,1,1],[key,0,0,0,0,'Velothi',1,1,1],
          ['VelothiLamp',rr*cos(a),rr*sin(a),z,a+pi/2,'Velothi',1,1,1],
          ['VelothiLedge',0,.85 if r<2.5 else 1.3,0,0,'Velothi',1,1,1]]
    output.mkdir(parents=True,exist_ok=True)
    _,counts=roomkit.bake(root,lib,rows,META,interior=False)
    atlas=root/'atlas'
    doc={'counts':counts,'mode':mode,'dimensions':d,'rows':rows,'views':{},'atlasHashes':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in atlas.glob('city*') if p.is_file()}}
    names=['front','detail'] if mode=='base' else ['front','detail','rear','far']
    if mode=='alt':names=['front','detail']
    for name in names:
        view=VIEWS[name]
        for suffix,lod,grey in (('',0,False),('-grey',0,True),('-mid',1,False)) if mode!='base' or name=='front' else (('',0,False),):
            img,meta=thorn_lens.render(atlas,view,1120,lod,grey,MATS,3,20.,soiled=not grey,sun_direction=(.39,-.74,.88))
            fn=output/(name+suffix+'.jpg');img.save(fn,quality=92,subsampling=0)
            meta['image']=hashlib.sha256(fn.read_bytes()).hexdigest();doc['views'][fn.name]=meta
    (output/'receipt.json').write_text(json.dumps(doc,indent=1)+'\n')
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--root',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--mode',choices=['base','alt','trial'],required=True);a=p.parse_args();run(a.root,a.out,a.mode)
