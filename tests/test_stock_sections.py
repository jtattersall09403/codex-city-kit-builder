"""Keep section views distinct from external witnesses and bind reuse to a current audit."""
from hashlib import sha256
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
for folder in ('review', 'kits/core', 'kits/materials', 'kits/blackwood',
               'cities/gideon', 'targets/skyrim-se'):
    sys.path.append(str(ROOT / folder))
import stock_gallery as gallery
import stock_page as page


def exposure(family, pixels, reverse=0):
    return dict(family=family, pixels=pixels, reversePixels=reverse)


class PriorViews(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.old, self.new, self.checked = [self.root / k for k in ('old', 'new', 'checked')]
        for path in (self.old, self.new, self.checked):
            path.mkdir()

    def capture(self, folder, number=1, **overrides):
        view = folder / f'view{number:04d}.jpg'
        data = (folder.name + view.name).encode()
        view.write_bytes(data)
        shot = dict(zone='room', key='Rack', lod=0, family='pin', geometry='scaled',
                    copies=2, op='metal pin', width=64, height=48, lens=54, reverse=12,
                    materials={'iron': []}, eye=[0, -.09, 0], aim=[0, 0, 0],
                    imageSHA256=sha256(data).hexdigest(), sectionCamera=folder == self.old,
                    exposed=[exposure('pin', 140, 12), exposure('rack', 500)])
        shot.update(overrides)
        view.with_suffix('.json').write_text(json.dumps(shot))
        return shot, view

    def test_reuse_requires_audited_image_and_128_target_front_pixels(self):
        accepted, path = self.capture(self.old)
        duplicate, _ = self.capture(self.old, 2)
        short, _ = self.capture(self.old, 3, key='short',
                                exposed=[exposure('pin', 500, 373), exposure('rack', 900)])
        other, _ = self.capture(self.old, 4, key='other', exposed=[exposure('rack', 900)])
        _, missing = self.capture(self.old, 5, key='unaudited')
        missing.unlink()
        valid = {s['imageSHA256'] for s in (accepted, duplicate, short, other)}
        self.assertEqual(page.reusable([self.old], valid),
                         {page.identity(accepted): (accepted, path)})
        path.write_bytes(b'edited after audit')
        with self.assertRaisesRegex(ValueError, 'Changed prior image'):
            page.reusable([self.old], valid)

    def test_identity_covers_placement_and_physical_stock(self):
        shot, _ = self.capture(self.old)
        for key, value in dict(zone='exterior', key='Gate', lod=1, family='rivet',
                               geometry='rescaled', copies=1, op='wooden pin').items():
            with self.subTest(field=key):
                self.assertNotEqual(page.identity(shot), page.identity({**shot, key: value}))

    def test_publication_rechecks_variant_and_keeps_selected_camera_label(self):
        old, old_path = self.capture(self.old)
        new, new_path = self.capture(self.new)
        recipe = dict(recipe='trial')
        (self.new / 'summary.json').write_text(json.dumps(dict(recipe=recipe)))
        row = dict(image=new_path.name, imageSHA256=new['imageSHA256'], variant='7')
        (self.new / 'audit.jsonl').write_text(json.dumps(row) + '\n')
        for name, variant, status, selected in (
            ('different', 8, 'matched', new_path),
            ('stale', 7, 'maps changed', new_path),
            ('current', 7, 'matched', old_path),
        ):
            with self.subTest(case=name):
                lens = [dict(status='matched', variantIndex=7, image=new['imageSHA256']),
                        dict(status=status, variantIndex=variant, image=old['imageSHA256'])]
                (self.checked / 'summary.json').write_text(json.dumps(dict(recipe=recipe, lens=lens)))
                out = self.root / name
                page.index(self.new, self.checked, out, previous=[self.old])
                record, = json.loads((out / 'index.json').read_bytes())['records']
                self.assertEqual((out / record['image']).read_bytes(), selected.read_bytes())
                self.assertEqual(record['sectionCamera'], selected == old_path)
                self.assertEqual(record['pixels'], 128)


class SectionCamera(unittest.TestCase):
    def setUp(self):
        target = np.float32([[-1, 0, -1, 0, -1, 0, 0, 0],
                             [1, 0, -1, 0, -1, 0, 1, 0],
                             [0, 0, 1, 0, -1, 0, .5, 1]])
        cover = target.copy()
        cover[:, 1] = -.035
        self.packed = {'iron': (np.vstack((cover, target)), np.array([0, 1]))}
        self.parts = [dict(id=k, operator='fixture') for k in ('cover', 'pin')]
        self.target = dict(family='pin')

    def test_real_occluded_face_needs_a_section(self):
        with TemporaryDirectory() as td:
            maps = Path(td)
            Image.new('RGB', (8, 8), (82, 117, 94)).save(maps / 'iron.png')
            Image.new('RGB', (8, 8), (128, 128, 255)).save(maps / 'iron_n.png')
            hits, image, report = gallery.observe(self.packed, self.parts, maps, self.target, 64, 1)
        self.assertTrue(report['attempts'])
        self.assertTrue(all(a['pixels'] == 0 for a in report['attempts']))
        self.assertTrue(report['sectionCamera'])
        self.assertEqual(image.size, (128, 48))
        self.assertEqual(hits, 64 * 48)
        self.assertEqual([a['family'] for a in report['exposed']], ['pin'])
        self.assertTrue(-.035 < report['eye'][1] < 0)

    def test_rank_by_target_front_pixels_and_forward_mask(self):
        cards = {'leafcards': self.packed['iron']}
        attempts = [ValueError('Empty framing'),
                    ('best', dict(exposed=[exposure('pin', 103, 3)])),
                    ('reverse', dict(exposed=[exposure('pin', 999, 998), exposure('cover', 900)]))]
        with patch.object(gallery.lens, 'snapshot', side_effect=attempts) as snapshot:
            hits, frame, report = gallery.inset(cards, self.parts, None, self.target, 64, 2)
        self.assertEqual((hits, frame), (100, 'best'))
        self.assertTrue(report['sectionCamera'])
        self.assertEqual(snapshot.call_count, 3)
        for call in snapshot.call_args_list:
            self.assertTrue(call.kwargs['masked'])
            eye, aim = call.args[3:5]
            self.assertAlmostEqual(aim[1], 0.)
            self.assertLess(eye[1], aim[1])

    def test_no_owner_or_degenerate_target_does_not_start_capture(self):
        with patch.object(gallery.lens, 'snapshot') as snapshot:
            for wanted in ('missing', 'pin'):
                self.packed['iron'][0][3:, :3] = 0.
                self.assertEqual(gallery.inset(self.packed, self.parts, None,
                                               dict(family=wanted), 64, 1), (0, None, {}))
            snapshot.assert_not_called()

    def test_reverse_only_misses_and_unexpected_lens_errors(self):
        args = self.packed, self.parts, None, self.target, 64, 1
        reverse = ('back', dict(exposed=[exposure('pin', 512, 512)]))
        with patch.object(gallery.lens, 'snapshot', return_value=reverse):
            self.assertEqual(gallery.inset(*args), (0, None, {}))
        with patch.object(gallery.lens, 'snapshot', side_effect=ValueError('Missing coverage')):
            with self.assertRaisesRegex(ValueError, 'Missing coverage'):
                gallery.inset(*args)


if __name__ == '__main__':
    unittest.main()
