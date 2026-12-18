"""Unit controls plus optional game integration.

Set LEAF_PACK to the directory made by stock_build.py OUTPUT Ivy Creeper.
Set NIF_WRITER to a compatible writer and add Argonia to PYTHONPATH.
"""
from contextlib import chdir
import csv
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from PIL import Image

ROOT=Path(__file__).resolve().parents[1]
for sub in ('targets/skyrim-se','review','kits/core','kits/materials','kits/blackwood',
            'targets/skyrim-argonia','cities/gideon'):
    if (ROOT/sub).is_dir():
        sys.path.append(str(ROOT/sub))
import finish,leaf_transfer as cards,leafsheet,relief,soiling


class LeafTransfer(unittest.TestCase):
    def test_opt_in_is_scoped(self):
        tables=finish.profiles,relief.lookup,soiling.MATERIALS
        before=[dict(t) for t in tables]
        opaque={'leaf':[1.]}
        with patch.dict(os.environ,KIT_PROFILE='game',KIT_LEAFCARDS='1'):
            with self.assertRaisesRegex(ValueError,'interrupt'):
                with cards.construction(opaque) as meta:
                    self.assertTrue(leafsheet.enabled())
                    self.assertEqual(meta['leafcards'],[1.])
                    self.assertNotIn('leafcards',opaque)
                    with patch.dict(os.environ,KIT_LEAFCARDS='0'):
                        with cards.construction(meta) as other:
                            self.assertEqual(opaque,other)
                            self.assertFalse(leafsheet.enabled())
                    self.assertTrue(leafsheet.enabled())
                    raise ValueError('interrupt')
            self.assertEqual(before,list(tables))
        for profile,flag in [('source','1'),('game','yes')]:
            with patch.dict(os.environ,KIT_PROFILE=profile,KIT_LEAFCARDS=flag):
                with self.assertRaises(ValueError):
                    cards.requested()

    def test_no_implicit_activation_or_bad_metadata(self):
        model={'surfaces':{},'pieces':{'Plant':{'0':[],'1':[]}}}
        with patch.dict(os.environ,KIT_PROFILE='game',KIT_LEAFCARDS='1'):
            self.assertFalse(cards.enabled(model))
        model['pieces']['Plant']['1']=[['leafcards',0,12]]
        with self.assertRaises(ValueError):cards.enabled(model)
        model['surfaces']['leafcards']=[2.]
        with self.assertRaises(ValueError):cards.enabled(model)
        model['surfaces']['leafcards']=[1.]
        self.assertTrue(cards.enabled(model))

    def test_solid_tile_and_mislabelled_dds(self):
        with TemporaryDirectory() as tmp,chdir(tmp):
            Path('materials').mkdir()
            mask=Image.new('L',(2048,2048),255)
            file=Path('materials/leafcards_a.png')
            mask.save(file)
            with self.assertRaisesRegex(ValueError,'quadrant'):
                cards.mask()
            for x in (0,1024):
                for y in (0,1024):mask.putpixel((x,y),0)
            mask.save(file)
            self.assertEqual(cards.mask().size,(2048,2048))
            Path('leafcards.dds').write_bytes(b'DDS '+bytes(80)+b'DXT1'+bytes(40))
            with self.assertRaisesRegex(ValueError,'DXT5'):
                cards.validate_dds(Path('.'))

    @unittest.skipUnless(os.getenv('LEAF_PACK') and os.getenv('NIF_WRITER'),
                         'requires actual standalone pack and SSE writer')
    def test_exterior_and_room_exports(self):
        import build,civic,export,kit,packcheck,roomset,stock_build
        lib={'Creeper':kit.garland,'Ivy':civic.planted}
        site=Path(os.environ['LEAF_PACK']).resolve()
        writer=Path(os.environ['NIF_WRITER']).resolve()
        meta=json.loads((site/'atlas/city.json').read_bytes())['surfaces']
        maps=Path('Data/textures/Argonia/Gideon')
        meshes=Path('Data/meshes/Argonia/Gideon')
        tool=Path(export.__file__).resolve()
        paths=[str(Path(p).resolve()) for p in sys.path if p]
        env={**os.environ,'NIF_WRITER':str(writer),'PYTHONPATH':os.pathsep.join(paths),'SOILING':'0'}
        for key in ('KIT_LEAFCARDS','KIT_PROFILE','MESH_OUT'):env.pop(key,None)
        with TemporaryDirectory() as tmp,chdir(tmp),patch.dict(os.environ,KIT_PROFILE='game',KIT_LEAFCARDS='1'):
            for key in ('materials','survey','Review','atlas'):Path(key).mkdir()
            (Path('materials')/'leafcards_a.png').symlink_to(site/'materials/leafcards_a.png')
            self.assertEqual(cards.validate_dds(site/maps)['changedAlphaTestTexels'],0)
            meta.pop('leafcards')
            Path('materials/index.json').write_text(json.dumps(meta))
            with patch.object(build,'scene',[]),patch.object(build,'lib',lib):
                build.put('Ivy',0,0)
                build.put('Creeper',1,0)
                build.put('Ivy',2,0,sx=.71,sy=.71,sz=1.1)
                build.bake()
                roomset.bake(Path('Room'),lib,build.scene,meta)
            for root in (Path('.'),Path('Room')):
                (root/'survey').mkdir(exist_ok=True)
                (root/'Review').mkdir(exist_ok=True)
                subprocess.run([sys.executable,str(tool)],cwd=root,env=env,check=True)
                with (root/'Review/readback.csv').open() as inp:rows=list(csv.DictReader(inp))
                self.assertEqual(len(rows),6)
                for row in rows:
                    name=row['mesh']+'.nif'
                    actual=root/meshes/name
                    reference=site/meshes/name
                    if reference.exists():self.assertEqual(actual.read_bytes(),reference.read_bytes())
                    parts,hits,_=packcheck.decode(actual)
                    self.assertEqual(len(hits),0)
                    self.assertEqual(len(parts['leafcards']),3*int(row['cutoutTris']))
                    self.assertGreater(int(row['cutoutTris']),0)


if __name__=='__main__':unittest.main()
