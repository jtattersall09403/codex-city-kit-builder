"""Verify every exposed post in both roundhouse modes bears inside the fitted platform."""
import json
import os
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

import numpy as np

ROOT=Path(__file__).resolve().parents[1]
for folder in ('kits/core','kits/blackwood','kits/materials','review','targets/skyrim-se','targets/skyrim-argonia'):
    sys.path.append(str(ROOT/folder))

from fabric import Fabric
import settlement
from stock_reuse import hits


class RoundBearings(unittest.TestCase):
    @patch.dict(os.environ,KIT_PROFILE='game',SURFACE_DETAIL='assembly',KIT_LEAFCARDS='0')
    def test_seated(self):
        lib=settlement.registry([])
        meta=json.loads((ROOT/'kits/materials/scales.json').read_bytes())
        grid=np.linspace(-.141,.141,25)
        x,y=np.meshgrid(grid,grid)
        inside=np.hypot(x,y)<.141
        foot=np.stack((x[inside],y[inside]-3.411),axis=1)
        for lod in (0,1):
            def geometry(key):
                f=Fabric(key,lod,profile='game')
                lib[key](f)
                return np.concatenate(list(f.pack(meta).values()))[:,:3]
            deck=geometry('Trestle')
            for key in ('Thatch','Saxhleel'):
                # The enclosed model has a door where the open shelter has its first post.
                angles=np.arange(int(key=='Saxhleel'),12)*np.pi/6
                xy=np.array([foot@[[np.cos(a),np.sin(a)],[-np.sin(a),np.cos(a)]] for a in angles])
                points=np.dstack((xy,np.full(xy.shape[:2],.063)))
                top=.063-hits(deck,points,2,-1,.153)
                points[...,2]=-.095
                bottom=-.095+hits(geometry(key),points,2,1,.153)
                # Permit cracks and worn edges. Require most of each full footprint to bear.
                for i,fraction in enumerate((bottom<top).mean(axis=1)):
                    with self.subTest(key=key,lod=lod,index=i):
                        self.assertGreater(fraction,.5)


if __name__=='__main__':
    unittest.main()
