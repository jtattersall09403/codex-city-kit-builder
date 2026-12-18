"""Distant wall-sign rings should wind outwards on both delivery profiles."""
import unittest
import numpy as np
import sys
from pathlib import Path
for part in ('review','kits/core','kits/blackwood','kits/materials','cities/gideon','targets/skyrim-se'):
    sys.path.append(str(Path(__file__).resolve().parents[1]/part))
from fabric import Fabric
from fittings import links


class Hanger(unittest.TestCase):
    def test_link_normals_and_seat(self):
        for profile in ('game','source'):
            for x,metal in [(-.363,'iron'),(.258,'iron'),(.207,'bronze')]:
                with self.subTest(profile=profile,x=x,metal=metal):
                    f=Fabric('sign-ring',1,profile=profile)
                    links(f,x,metal)
                    quads=np.array([p for p,_,_ in f.faces[metal]])
                    self.assertEqual(quads.shape,(48,4,3))
                    local=quads-[x,0,.4695]
                    np.testing.assert_allclose(np.ptp(local.reshape(-1,3),axis=0),[.252,.026,.252],atol=1e-8)
                    # At a quad midpoint use the two radial endpoints of the
                    # polygonal centreline, rather than the smooth circle.
                    mid=local.mean(axis=1)
                    radial=mid.copy()
                    radial[:,1]=0
                    wire=mid-radial*(.113*np.cos(np.pi/12)/np.linalg.norm(radial,axis=1)[:,None])
                    for a,b,c in [(0,1,2),(0,2,3)]:
                        n=np.cross(local[:,b]-local[:,a],local[:,c]-local[:,a])
                        self.assertTrue(np.all(np.einsum('ij,ij->i',wire,n)>0))


if __name__=='__main__':unittest.main()
