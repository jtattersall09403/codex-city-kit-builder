"""Draft reference IDs and local-frame limits of SSE vertex colour baking."""
from contextlib import chdir, redirect_stdout
import hashlib
import io
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
module_paths = [str(ROOT/folder) for folder in (
    'kits/materials', 'targets/skyrim-se', 'targets/skyrim-argonia')]
with patch.object(sys, 'path', module_paths + sys.path):
    import consolidate
    import export
    import stage


def make_city(*keys):
    return dict(pieces={k: {} for k in keys},
                layout=[[k, x+1., 2., 0., .25, 'Quay', 1, 1, 1]
                        for x, k in enumerate(keys)])


def legacy_id(text):
    return 'gideon/'+hashlib.sha256(text.encode()).hexdigest()[:16]


def draft(city, refs, reads=None):
    def bounds(key):
        if reads is not None:
            reads.append(key)
        return {'lo': [-1.125, 0, 0], 'hi': [2.125, 1.5, 0]}
    _, clean = export.plan(model=city)
    origin = lambda _: np.array([4096., -2048., .25])
    return stage.draft(city, refs, clean, origin, 4096, bounds)


class StageIdentity(unittest.TestCase):
    def test_anchor_can_be_imported_without_a_project_or_built_survey(self):
        stage.site_data.cache_clear()
        self.addCleanup(stage.site_data.cache_clear)
        db = {'place': [dict(id='gideon', world_x=50, world_y=-5)],
              'terrain_build': [dict(water_level_units=-20)]}
        with patch.object(stage, 'rows', side_effect=db.__getitem__):
            np.testing.assert_array_equal(stage.anchor('gideon'), [50, -5, -20])

    def test_preset_changes_models_only(self):
        city = make_city('Bay_soil_Arch', 'StoneSeat', 'Grille', 'Grille', 'Leaf', 'Leaf')
        city['layout'][2][-3:] = [2., 1., .65]
        city['layout'][3][-3:] = [1.2]*3
        _, clean = export.plan(model=city)
        self.assertEqual(len(clean), 5)
        self.assertEqual(clean[0]['mesh'], 'ARGGidBay_soil_Arch')
        self.assertRegex(clean[1]['mesh'], '^ARGGidGrille_[a-f0-9]{9}$')
        self.assertEqual(clean[2]['scale'], 1.2)
        _, prior, _ = draft(city, clean)
        for preset in ('quay', 'street-2'):
            with patch.object(export, 'soil_recipe') as recipe:
                recipe.return_value.resolve.return_value = preset
                _, refs = export.plan(True, model=city)
            reads = []
            bases, records, doors = draft(city, refs, reads)
            self.assertEqual(reads, list(dict.fromkeys(r['mesh'] for r in refs)))
            self.assertEqual([r['id'] for r in prior[-1]], [r['id'] for r in records[-1]])
            for ref, row, plain in zip(refs, records[-1], clean, strict=True):
                mesh = plain['mesh']+'_soil_'+preset
                self.assertEqual(ref['mesh'], mesh)
                self.assertEqual(row['base'], 'ArgoniaOwn.esp:'+mesh)
                self.assertEqual(row['model'], 'Argonia\\Gideon\\'+mesh+'.nif')
                self.assertEqual(bases[mesh]['model'], row['model'])
                self.assertEqual(bases[mesh]['obnd'], [-2, 0, 0, 3, 2, 0])
                if not ref['slot']:
                    old = [plain['mesh'], row['pos'], -.25, row['scale']]
                    self.assertEqual(row['id'], legacy_id(json.dumps(old)))
            for i, door in enumerate(doors, 1):
                self.assertEqual(door['id'], legacy_id(f'Quay/entry.{i}'))
                self.assertEqual(door['base'], 'ARGGidLeaf_soil_'+preset)
            self.assertEqual(len(doors), 2)

    def test_reject_changed_recipe_and_duplicate_placements(self):
        city = make_city('Bay')
        _, refs = export.plan(model=city)
        for change in (dict(mesh='ARGGidOther_soil_quay'), dict(mesh='ARGGidBay_soil_../x'),
                       dict(scale=.8), dict(section='Elsewhere'), dict(slot='entry')):
            with self.assertRaises(ValueError):
                draft(city, [{**refs[0], **change}])
        with self.assertRaises(ValueError):
            draft(city, [])
        city['layout'] *= 2
        with self.assertRaisesRegex(ValueError, 'duplicate'):
            draft(city, refs+[dict(refs[0], mesh='ARGGidBay_soil_quay')])

    def test_clean_assemblies_work_and_soiled_assemblies_stop_early(self):
        city = make_city('A', 'B')
        for piece in city['pieces'].values():
            piece.update(hulls=[], sockets=[])
            for level in '01':
                piece[level] = [['ivory', 0, 3]]
        with TemporaryDirectory() as work, chdir(work):
            Path('atlas').mkdir()
            Path('atlas/city.json').write_text(json.dumps(city))
            with self.assertRaisesRegex(ValueError, 'SOILING=0'):
                consolidate.run('blocked', [0, 0], painted_export=True)
            self.assertFalse(Path('blocked').exists())
            tri = np.zeros((3, 8), dtype='<f4')
            tri[:, 5] = 1
            tri[1, 0] = tri[2, 1] = tri[1, 6] = tri[2, 7] = 1
            for level in '01':
                tri.tofile(f'atlas/city{level}.bin')
            with redirect_stdout(io.StringIO()):
                consolidate.run('plain', [0, 0])
            merged = json.loads(Path('plain/atlas/city.json').read_text())
        key, = merged['pieces']
        info = merged['pieces'][key]
        self.assertTrue(info['mergedStatic'])
        for level in '01':
            self.assertEqual(info[level], [['ivory', 0, 6]])
        _, refs = export.plan(model=merged)
        bases, _, _ = draft(merged, refs)
        self.assertIn('ARGGid'+key, bases)
        with self.assertRaisesRegex(ValueError, 'SOILING=0'):
            consolidate.require_local_frame('Renamed', info)
        del info['mergedStatic']  # Older assembly files used only the Fixed hash.
        with self.assertRaisesRegex(ValueError, 'SOILING=0'):
            export.plan(True, model=merged)
        with patch.object(export, 'model_data', return_value=merged):
            with self.assertRaisesRegex(ValueError, 'SOILING=0'):
                export.bake(key, np.ones(3), 0, preset='quay')
        with self.assertRaisesRegex(ValueError, 'SOILING=0'):
            draft(merged, [dict(refs[0], mesh=refs[0]['mesh']+'_soil_quay')])
        consolidate.require_local_frame('FixedSeat', {})


if __name__ == '__main__':
    unittest.main()
