"""PYTHONPATH=kits/thornmarsh:work/Thorn/src python cities/thorn/workshop/market/cistern_check.py"""
import json
from math import pi
import os
from pathlib import Path
import tempfile
import numpy as np
import clearance
import market_cistern
import roomkit
import roomcheck
from fabric import frame
from thorn_lens import render, digest

HERE=Path(__file__).resolve().parents[2]
OUT=HERE/'research/Physical/restart'


def trial_floor(f):
    f.box('flags',0,0,-.127,11,9,.254,.016,True)


def inspect(folder):
    os.environ.update(KIT_PROFILE='game',SOIL_PLAN=str(HERE/'soil.json'),SOIL_STRENGTH='1')
    root=Path('work/Thorn/materials')
    lib={'TsonacCistern':market_cistern.cistern,'TsonacSeat':market_cistern.seat,'TrialFloor':trial_floor}
    layout=[['TsonacCistern',0,0,0,0],['TrialFloor',0,0,0,0]]+[
        ['TsonacSeat',-3.98,-1.7,0,1.97], ['TsonacSeat',2.04,-3.63,0,-2.63]]
    rows=[row+['Tsonac market',1,1,1] for row in layout]
    city,counts=roomkit.bake(folder,lib,rows,roomkit.read(root/'index.json'),interior=False)
    atlas=folder/'atlas'
    sockets=[]
    for name,x,y,z,a in layout:
        for role,u,v,w,b in city['pieces'][name]['sockets']:
            sockets.append([role,*(frame(a)@[u,v,w]+[x,y,z]),a+b])
    assert sum(s[0]=='water-out' for s in sockets)==2
    assert sum(s[0]=='seat-access' for s in sockets)==2
    report=dict(sockets=sockets,placement=layout,trianglesNearFar=counts,
                note='Dry stone trial with temporary floor. Water and native furniture bindings pending.')
    for mode in ('render','collision'):
        triangles=roomcheck.geometry(atlas,city,mode)
        for role,x,y,z,a in sockets:
            if role!='seat-access':
                continue
            if clearance.triangles((triangles-[x,y,.946])@frame(a),np.array([.467,.467,.918])).any():
                raise ValueError((mode,x,y))
        report[mode+'AccessClear']=2
    for grey in (True,False):
        view=[[.55,-10.3,3.01],[0,-.43,.96],33]
        image,meta=render(atlas,view,1120,0,grey,root,5,10,soiled=True)
        path=OUT/('cistern-grey.jpg' if grey else 'cistern.jpg')
        image.save(path,quality=94,subsampling=0)
        meta['output']=digest(path)
        report[path.name]=meta
    return report


if __name__=='__main__':
    OUT.mkdir(exist_ok=True,parents=True)
    with tempfile.TemporaryDirectory() as folder:
        result=inspect(Path(folder))
        (OUT/'cistern.json').write_text(json.dumps(result,indent=2)+'\n')
        print(result['trianglesNearFar'],result['sockets'])
