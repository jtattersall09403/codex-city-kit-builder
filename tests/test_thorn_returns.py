"""Trace the prison returns through both packed cuts and the collision hulls."""
from pathlib import Path
import sys
import tempfile
import unittest

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'tests'))
from test_thorn_rooms import fixture, roomkit, thorn_rooms
import roomcheck
import watchproof


def streams(atlas):
    city = roomkit.read(atlas/'city.json')
    part = city['pieces']['HomeThorn_MothBond']
    for level in ('0','1'):
        vertices = np.fromfile(atlas/f'city{level}.bin','<f4').reshape(-1,8)
        blocks = [vertices[start//32:start//32+count,:3] for _,start,count in part[level]]
        yield level, np.concatenate(blocks).reshape(-1,3,3)
    yield 'collision', roomcheck.geometry(atlas,city,'collision')


class PrisonReturns(unittest.TestCase):
    def test_seats_and_openings(self):
        plot = next(b for b in roomkit.read(ROOT/'tests/fixtures/thorn-compact.json')['buildings']
                    if b['service']=='bond')
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            cell = thorn_rooms.bake_one(root,plot,fixture(plot),
                                        roomkit.read(ROOT/'kits/materials/scales.json'))
            for mode,tri in streams(root/cell['shell']/'atlas'):
                scene,mesh = watchproof.scene(tri)

                def sweep(x,y,z,axis,blocked=True):
                    points = np.array(np.broadcast_arrays(x,y,z)).T.astype('f')
                    directions = np.tile(np.eye(3,dtype='f')[axis],(len(points),1))
                    distances = scene.run(points,directions,output=1)['tfar']
                    bad = (distances < .45) != blocked
                    self.assertFalse(bad.any(),(mode,points[bad][:5],bad.sum()))

                # Centre each sample in one millimetre of the last run before
                # the lining. Keep the gate checks independent of these seats.
                for sign in (-1,1):
                    sweep(sign*np.arange(4600.5,4666)/1000,-.65,4.91,1)
                    sweep(sign*1.34-.25,-np.arange(3020.5,3066)/1000,1.51,0)
                    sweep(sign*1.34-.25,-1.78+np.arange(-660,661)/1000,1.51,0,False)
                sweep(3.18+np.arange(-660,661)/1000,-.65,4.91,1,False)
                # The lower grille is open below its timber plate.
                for j,y in enumerate((-.494,-.40)):
                    sweep(3.18,y-.25,j*3.4+np.arange(3100.5,3270)/1000,1)


if __name__=='__main__':
    unittest.main()
