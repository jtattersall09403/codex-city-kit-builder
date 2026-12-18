"""Check physical material recipes and the normal-pixel identity guard."""
import contextlib
import hashlib
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter

ROOT=Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT/'kits/materials'))
import material_cuts as cuts
import native_maps as maps


class ReliefGuard(unittest.TestCase):
    def test_only_exact_declared_substrates_can_share(self):
        allowed=[('earth','silt'),('endgrain','greycross'),
                 ('fired','smoked'),('oldstone','splash')]
        stamps={'ivory':'ivory','basalt':'basalt'}
        self.assertEqual(maps.check_shared_relief(stamps),[])
        for a,b in allowed:
            stamps[b]=stamps[a]=a
        rows=maps.check_shared_relief(stamps)
        self.assertCountEqual([tuple(r['keys']) for r in rows],allowed)
        for row in rows:
            self.assertTrue(row['reason'].strip())
            self.assertEqual(row['sha256'],row['keys'][0])
        for unrelated in (dict(ivory='basalt'),dict(freestone='oldstone'),
                          dict(earth='fired',silt='fired')):
            with self.subTest(extra=unrelated),self.assertRaisesRegex(ValueError,'identical normal'):
                maps.check_shared_relief({**stamps,**unrelated})

    def test_guard_compares_decoded_rgb_and_reports_accepted_pairs(self):
        with tempfile.TemporaryDirectory() as tmp,contextlib.chdir(tmp):
            for name in ('materials','atlas','Review'):
                Path(name).mkdir()
            # Equal normals, different PNG encodings and alpha channels.
            # Reuse colour and roughness across every material.
            normal=Image.new('RGB',(2048,2048),(128,127,254))
            normal.putpixel((417,281),(120,123,250))
            digest=hashlib.sha256(normal.tobytes()).hexdigest()
            for key in ('fired','smoked','leaf'):
                for suffix in ('','_r'):
                    Image.new('L',normal.size,108).save('materials/'+key+suffix+'.png')
                im=normal.convert('RGBA' if key=='smoked' else 'RGB')
                if key=='smoked':im.putalpha(99)
                im.save('materials/'+key+'_n.png',compress_level=1 if key=='fired' else 6)
            import finish
            finish.roughness('leaf')[0].save('materials/leaf_r.png')
            index=Path('materials/index.json')
            index.write_text(json.dumps({'fired':[1],'smoked':[1],'leaf':[2]}))
            report=Path('Review/normal-sources.json')
            with self.assertRaisesRegex(ValueError,'leaf'):
                maps.check(encode=True)
            self.assertFalse(report.exists())
            self.assertFalse(list(Path("atlas").iterdir()))
            normal.putpixel((417,281),(120,123,251))
            normal.save('materials/leaf_n.png')
            finish.roughness('leaf')[0].save('materials/leaf_r.png')
            with contextlib.redirect_stdout(io.StringIO()):
                maps.check(encode=True)
            audit=json.loads(report.read_text())
            self.assertEqual(audit['normalSHA256'],dict(
                fired=digest,smoked=digest,leaf=hashlib.sha256(normal.tobytes()).hexdigest()))
            self.assertEqual([r['keys'] for r in audit['shared']],[['fired','smoked']])


class MaterialCuts(unittest.TestCase):
    def test_invalid_inputs(self):
        for n in (512,1024,2049):
            with self.assertRaises(ValueError):
                cuts.recipe('ivory',n)
        with self.assertRaises(KeyError):
            cuts.recipe('iron',2048)

    def test_native_relief_and_fresh_repeat(self):
        # One native cut at a time. Keep a sparse physical comparison grid
        # and complete hashes, never a stack of eight native sheets.
        keys=('freestone','ivory','basalt','leaf','madder','shadow','glaze','amber')
        samples=[]
        for key in keys:
            with self.subTest(key=key):
                height,tone,colour=cuts.recipe(key,2048)
                for field,dims in ((height,()),(tone,()),(colour,(3,))):
                    self.assertEqual(field.shape,(2048,2048)+dims)
                    self.assertTrue(np.isfinite(field).all())
                if key==keys[0]:
                    hashes=[hashlib.sha256(a).digest() for a in (height,tone,colour)]
                # Same prefilter as surface_core.out, in millimetres.
                relief=gaussian_filter(height,.8,mode='wrap')
                self.assertGreater(relief.std(),.08)
                samples.append(relief[::8,::8].ravel().copy())
                for field in (relief,tone):
                    for x in (field,field.T):
                        edge=np.sqrt(np.mean((x[0]-x[-1])**2))
                        step=np.sqrt(np.mean(np.diff(x,axis=0)**2))
                        self.assertGreater(step,.001)
                        self.assertLess(edge,1.6*step)
                del height,tone,colour,relief,field,x
        # Even a scaled or re-tinted common height field must fail.
        correlation=np.corrcoef(samples)
        np.fill_diagonal(correlation,0)
        self.assertLess(abs(correlation).max(),.3)
        again=cuts.recipe(keys[0],2048)
        self.assertEqual([hashlib.sha256(a).digest() for a in again],hashes)


if __name__=='__main__':
    unittest.main()
