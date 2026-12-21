"""Check the occupied folded corner at its two changed joins and rotated door."""
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from embreex.mesh_construction import TriangleMesh
from embreex.rtcore_scene import EmbreeScene
import clearance, envelope, headroom, roomcheck, roomkit
from merchant_corner import section, MATS
from fabric import frame


def check(folder):
    stock, rows = section(folded=True)
    model, cost = roomkit.bake(folder,stock,rows,roomkit.read(MATS/'index.json'),interior=False)
    atlas = folder/'atlas'
    result = dict(cost=cost)
    west = [r for r in rows if r[5]=='TileShopWest']
    door, = [r for r in west if r[0]=='Leaf']
    entry, = [r for r in west if r[0]=='TmDresEntry']
    assert np.allclose([*entry[1:5],*door[1:5]],[-8,-4.8,0,np.pi/2,-8.103,-4.8,0,np.pi/2])
    for mode in ('render','far','collision'):
        tri = envelope.geometry(atlas,mode)
        info = result[mode] = {}
        scene=EmbreeScene()
        mesh=TriangleMesh(scene,np.ascontiguousarray(tri,'f'))
        # The exposed edges and the deck must never mask a crack at the joins.
        y,z=np.meshgrid(np.arange(.064,3.135,.02),np.arange(.031,3.39,.025))
        wall=np.column_stack((np.full(y.size,-8.5),y.ravel(),z.ravel()))
        x,y=np.meshgrid(np.arange(7.77,8.24,.008),np.arange(.064,3.135,.02))
        roof=np.column_stack((x.ravel(),y.ravel(),np.full(y.size,14.)))
        for name,pts,direction,limit in [('west',wall,[1,0,0],.8),('east',roof,[0,0,-1],7.3)]:
            _,hits=envelope.plane(scene,name,pts,direction,limit)
            info[name]=hits
            if hits['missed']:
                raise ValueError((mode,name,hits))
        if mode=='far':
            continue
        opened=dict(model,layout=[r for r in rows if r is not door])
        bore=roomcheck.geometry(atlas,opened,mode)
        half=np.array([.722,.561,1.097])
        def blocks(t):
            return bool(clearance.triangles((t-[-8.1,-4.8,1.155])@frame(np.pi/2),half).any())
        assert not blocks(bore) and blocks(tri), mode
        assert not headroom.test(bore,np.array([-4.1,-4.8,0]),np.array([-8.7,-4.8,0]),bottom=.055)
        info['openAndClosed']=True
        info['clearBoreM']=[1.444,2.194]
        info['clearApproachM']=4.6
    return result


if __name__=='__main__':
    os.environ['KIT_PROFILE']='game'
    with TemporaryDirectory() as tmp:
        print(json.dumps(check(Path(tmp)),indent=2))
