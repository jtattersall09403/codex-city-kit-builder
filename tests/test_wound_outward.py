"""Soft and heaped stock shows its faces outward: the game draws a face from its front only."""
import os, sys, unittest
from pathlib import Path
import numpy as np
R = Path(__file__).resolve().parents[1]
for p in ('kits/core', 'kits/materials', 'kits/blackwood', 'cities/gideon'): sys.path.insert(0, str(R/p))
from fabric import Fabric
import footway, lodgewares, reedcourt, yardwares


def volume(faces):
    F = [np.array(r[0], float) for r in faces]; o = np.concatenate(F).mean(0)
    return sum(np.dot(p[0]-o, np.cross(p[i]-o, p[i+1]-o)) for p in F for i in range(1, len(p)-1))/6


class Outward(unittest.TestCase):
    def test_bundles_traps_and_ridges(self):
        for name, make, mat, least in (('LodgeTraps', lodgewares.traps, 'wicker', .1), ('LodgeReed', lodgewares.reed, 'rush', .1), ('YamBed', reedcourt.yambed, 'earth', 1.)):
            f = Fabric(name); make(f); self.assertGreater(volume(f.faces[mat]), least, name)

    def test_a_mat_has_its_faces_out(self):
        f = Fabric('Mat'); f.lod = True; yardwares._mat(f, lambda u, v: (u*2, v, 0), 6, 4, edge=0.); self.assertAlmostEqual(volume(f.faces['wicker']), 2*.014, delta=.002)

    def test_a_coping_can_be_closed_behind(self):
        f = Fabric('Cope'); footway.stone(f, 'patina', .8, .6, .2, back=True); self.assertGreater(volume(f.faces['patina']), .08)
        n = [np.cross(np.subtract(p[1], p[0]), np.subtract(p[2], p[0])) for p in (np.array(r[0]) for r in f.faces['patina'])]; self.assertGreater(sum(v[1] for v in n if v[1] > .9*np.linalg.norm(v)), .12)


if __name__ == '__main__': unittest.main()
