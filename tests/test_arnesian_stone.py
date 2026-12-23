"""Arnesian ashlar. No generated maps or atlas are required for these tests."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import unittest

import numpy as np

ROOT=Path(__file__).resolve().parents[1]
for folder in ('kits/core','kits/materials','kits/arnesian','review'):
    sys.path.append(str(ROOT/folder))
from fabric import Fabric
import finish
import relief
import stone
from clearance import triangles

META=json.loads((ROOT/'kits/materials/scales.json').read_text())


def sample(level,seed=3,painted=True):
    # A second span, different shaft sizes, placement, rotation and elevation.
    f=Fabric('ArnesianCheck',level,profile='game')
    with f.at(3,4,.17,np.pi/2):
        for sign in (-1,1):
            with f.at(sign*1.68,0,0):
                stone.pier(f,.61,.68,2.68,seed=seed+sign,painted=painted,reveal=-sign)
        with f.at(0,0,2.68):
            stone.cornice(f,4.20,.72,seed=seed,painted=painted)
    return f,f.pack(META)


class ArnesianStone(unittest.TestCase):
    def test_limits(self):
        for make,opts in ((stone.cornice,dict(length=1.4)),
                          (stone.cornice,dict(depth=.18)),
                          (stone.cornice,dict(wear=np.nan)),
                          (stone.pier,dict(height=1.79)),
                          (stone.pier,dict(width=np.inf)),
                          (stone.pier,dict(reveal=0))):
            f=Fabric('Invalid')
            with self.assertRaises(ValueError):
                make(f,**opts)
            self.assertFalse(f.faces or f.hulls or f.sockets)

    def test_finish(self):
        uv=np.array([[.2,.3],[.77,.21],[.75,.34],[.05,.93]])
        for name in ('ironred','malachite'):
            self.assertEqual(relief.lookup[name],'stone')
            self.assertNotIn(name,relief.WOOD)
            self.assertEqual(finish.game(name),finish.game('freestone'))
            self.assertEqual(finish.surfaces(META,[name])[name][:-1], META['freestone'])
            rgb=finish.pigment(name,uv)
            np.testing.assert_array_equal(rgb,finish.pigment(name,uv+[5,-3]))
            self.assertGreater(len(np.unique(rgb,axis=0)),1)

    @unittest.skipUnless(shutil.which('node'),'web pigment test needs Node')
    def test_viewer_colours(self):
        # Share three indexed corners across all three pigments. Every
        # material must retain the same corner colours as its flat cut.
        web=(ROOT/'viewer/web/main.js').read_text()
        js=web[web.index('function stainGroups('):web.index('function geometry(k,arr')]
        uv=np.array([[.23,.31],[-.6,.75],[1.2,2.4]],dtype='f')
        names=['ironred','malachite','redcedar']
        data={m:{'userData':{'stain':finish.STAINS[m]}} for m in names}
        js+='const materials='+json.dumps(data)+'; const uv='+json.dumps(uv.tolist())+';'
        js+="""
        const v=uv.flatMap(pair=>[0,0,0,0,0,1,...pair]);
        const groups=Object.keys(materials).map((m,i)=>[m,i*96,3]);
        const idx=new Uint32Array([0,1,2,0,1,2,0,1,2]);
        const a=stainGroups(new Float32Array(v),idx,groups);
        const b=stainGroups(new Float32Array([...v,...v,...v]),null,groups);
        const rgb=Array.from(a.index).flatMap(i=>Array.from(a.rgb.slice(3*i,3*i+3)));
        console.log(JSON.stringify([rgb,Array.from(b.rgb),Array.from(idx)]));
        """
        indexed,flat,ids=json.loads(subprocess.check_output(['node','-e',js]))
        self.assertEqual(ids,[0,1,2]*3)
        self.assertEqual(indexed,flat)
        expected=np.concatenate([finish.pigment(m,uv) for m in names])
        np.testing.assert_array_equal(indexed,np.rint(expected.ravel()*255))

    def test_second_bay(self):
        previous=None
        for level in (0,1):
            f,parts=sample(level)
            self.assertEqual(len(f.hulls),7)
            self.assertEqual([s[0] for s in f.sockets],['bed']*2+['bearing']*2)
            sockets=np.array([s[1:] for s in f.sockets])
            np.testing.assert_allclose(sockets[:2],sockets[2:])
            np.testing.assert_allclose(sockets[0],[3,2.32,2.85,np.pi/2])
            if previous:
                np.testing.assert_allclose(f.hulls,previous.hulls)
            previous=f
            rows=np.concatenate(list(parts.values()))
            self.assertTrue(np.isfinite(rows).all())
            mesh=rows[:,:3].reshape(-1,3,3)
            self.assertLess(len(mesh),[11000,1600][level])
            for shift in ([0,0,0],[0,.56,0],[0,0,.4]):
                prism=mesh-np.add([3,4,1.40],shift)
                self.assertEqual(triangles(prism,np.array([.8,1.,1.22])).any(),any(shift))

    def test_repeat(self):
        for level in (0,1):
            base,a=sample(level)
            repeat,b=sample(level)
            other,c=sample(level,seed=9)
            for mat,rows in a.items():
                np.testing.assert_array_equal(rows,b[mat])
            self.assertFalse(np.array_equal(a['freestone'],c['freestone']))
            np.testing.assert_array_equal(base.hulls,other.hulls)
            self.assertEqual(base.sockets,repeat.sockets)
            self.assertEqual(base.sockets,other.sockets)

    def test_bare_stock(self):
        for level in (0,1):
            _,bare=sample(level,painted=False)
            self.assertEqual(set(bare),{'freestone','basalt','patina'})

    def test_three_eyes(self):
        # Each dark inset survives both cuts. Look through the pierced
        # arch, clear of the backing and the raised pale centre.
        for level in (0,1):
            f=Fabric('ThreeEyes',level,profile='game')
            stone.cornice(f)
            parts=f.pack(META)
            rings=parts['basalt'][:,:3].reshape(-1,3,3)
            for x in (-1.188,0,1.188):
                spot=rings-[x,-.419,.453]
                self.assertTrue(triangles(spot,np.array([.025,.011,.009])).any())


if __name__=='__main__':
    unittest.main()
