"""Exercise incremental surface baking using tiny native PNG and DDS fixtures."""
import contextlib
from collections import namedtuple
import io
import json
import os
from pathlib import Path
import struct
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from PIL import Image

ROOT=Path(__file__).resolve().parents[1]
for where in ('tools','targets/skyrim-se'):
    if (ROOT/where).is_dir():
        sys.path.insert(0,str(ROOT/where))
import bc3_audit as bc
import surface_bake as bake


def fixture(value,code,cutout):
    # Independent header plus constant compressed blocks. The first 8x8
    # cutout has opaque and transparent quadrants. Small mips remain opaque.
    b=io.BytesIO()
    Image.new('RGBA',(8,8),(128,127,255,255)).save(b,'DDS',pixel_format=code)
    head=bytearray(b.getvalue()[:128])
    n=8 if code=='DXT1' else 16
    for off,x in ((8,0xa1007),(20,n*4),(28,4),(108,0x401008)):
        struct.pack_into('<I',head,off,x)
    block=bytearray(b.getvalue()[128:128+n])
    block[-1]=value
    if cutout:
        block[:8]=bytes([255,255])+bytes(6)
        clear=bytes(8)+block[8:]
        return bytes(head)+clear*2+block*5
    return bytes(head)+block*7


class TestSurfaceBake(unittest.TestCase):
    def setUp(self):
        folder=tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.enterContext(contextlib.chdir(folder.name))
        self.enterContext(patch.object(bake,'NATIVE',(8,)))
        self.bc=SimpleNamespace(source_sha256='audit1',material=bc.material)
        p=namedtuple('Finish','normal rough smooth gloss dark bright strength')(1.,.8,.2,8,8,128,.3)
        self.dds=SimpleNamespace(out=Path('textures'),emit=self.emit,
            finish=SimpleNamespace(profiles={'oak':p,'leafcards':p},
                                   game_mask=lambda k:Image.open('materials/'+k+'_r.png')))
        self.version=dict(encoder='codec1',refiner='cpp1',finish='finish1')
        self.enterContext(patch.object(bake,'_tools',side_effect=lambda a:
            (self.dds,self.bc if a else None,self.version.copy())))
        self.dds.out.mkdir()
        Path('materials').mkdir()
        for key in ('oak','leafcards'):
            Image.new('RGB',(8,8),(71,80,90)).save('materials/'+key+'.png')
            Image.new('RGB',(8,8),(128,128,255)).save('materials/'+key+'_n.png')
            Image.new('L',(8,8),123).save('materials/'+key+'_r.png')
        alpha=Image.new('L',(8,8),127)
        alpha.paste(128,(0,4,8,8))
        alpha.save('materials/leafcards_a.png')
        self.calls=[]
        self.fail=False
        self.lost=False

    def emit(self,key,normal):
        name=key+('_n' if normal else '')+'.dds'
        self.calls.append(name)
        cutout=key=='leafcards' and not normal
        source=key+('_r' if normal else '_a' if cutout else '')+'.png'
        with Image.open(Path('materials')/source) as im:
            value=im.convert('L').getpixel((0,0))
        payload=fixture(value,'DXT5' if normal or cutout else 'DXT1',cutout and not self.lost)
        (self.dds.out/name).write_bytes(payload[:-1] if normal and self.fail else payload)

    def transfer(self,keys=('oak','leafcards','silt'),**kw):
        with patch.object(bake,'_read_tools',return_value=(self.dds.finish,self.version)):
            return bake.verify(keys,directory=self.dds.out,**kw)

    def test_transfer_verified_and_read_only(self):
        grid=bake.ensure(['oak','leafcards'])
        self.calls.clear()
        def snapshot():
            return {p:(p.stat().st_mtime_ns,p.read_bytes()) for p in Path('.').rglob('*') if p.is_file()}
        before=snapshot()
        hashes={k:m['sha256'] for item in grid['materials'].values() for k,m in item['maps'].items()}
        self.assertEqual(self.transfer(staged=(hashes,hashes)),{'verified':2,'dds':4})
        with self.assertRaisesRegex(ValueError,'leafcards_n.dds differs in staging'):
            self.transfer(staged=(hashes,dict(hashes,**{'leafcards_n.dds':'wrong'})))
        self.assertEqual(snapshot(),before)
        self.assertFalse(self.calls)

    def test_transfer_missing_or_damaged_records(self):
        self.assertFalse(bake.CACHE.exists())
        with self.assertRaisesRegex(ValueError,'2 of 2') as error:self.transfer()
        self.assertIn('python src/surface_bake.py leafcards oak',str(error.exception))
        self.assertFalse(bake.CACHE.exists())
        bake.ensure('oak')
        (bake.CACHE/'oak.json').write_text('bad')
        with self.assertRaisesRegex(ValueError,'missing or damaged'):self.transfer('oak')
        with self.assertRaises(ValueError):self.transfer('../oak')

    def test_transfer_detects_same_length_tamper_and_upstream_changes(self):
        bake.ensure(['oak','leafcards'])
        for target in ('oak_n.dds','oak.dds'):
            p=self.dds.out/target
            raw=p.read_bytes()
            p.write_bytes(raw[:-1]+bytes([raw[-1]^1]))
            with self.assertRaisesRegex(ValueError,target+' missing or changed'):self.transfer()
            p.write_bytes(raw)
        self.version['refiner']='changed'
        with self.assertRaisesRegex(ValueError,'2 of 2'):self.transfer()
        self.version['refiner']='cpp1'
        Image.new('L',(8,8),99).save('materials/oak_r.png')
        with self.assertRaisesRegex(ValueError,'oak .native channels changed'):self.transfer()
        Image.new('L',(8,8),123).save('materials/oak_r.png')
        self.dds.finish.profiles['oak']=self.dds.finish.profiles['oak']._replace(gloss=25)
        with self.assertRaisesRegex(ValueError,'oak_n.dds recipe changed'):self.transfer()
        Image.new('L',(8,8),0).save('materials/leafcards_a.png')
        with self.assertRaisesRegex(ValueError,'2 of 2'):self.transfer()


    def test_reuse_and_coverage_upgrade(self):
        first=bake.ensure(['oak','silt','oak'],audit=False)
        self.assertIn('silt',first['skipped'])
        self.assertEqual(first['mipBytes'],7*24)
        self.assertEqual(first['fileBytes'],7*24+256)
        self.assertEqual(first['grade'],'structure-only')
        self.assertNotIn('audit',first['materials']['oak'])
        measured=bake.ensure('oak')
        row=measured['materials']['oak']
        self.assertEqual(row['grade'],'measured')
        self.assertEqual(len(row['audit']['mips']),4)
        self.assertIn('stepDifferenceRMS',row['audit']['mips'][0]['motion']['alongY'])
        self.assertEqual(row['maps']['oak.dds']['format'],'BC1')
        with patch('os.replace',side_effect=AssertionError('unexpected rewrite')):
            self.assertEqual(first,bake.ensure(['silt','oak'],audit=False))
            self.assertEqual(measured,bake.ensure(['oak']))
        self.assertEqual(self.calls,['oak.dds','oak_n.dds'])

    def test_source_content_and_output_tamper(self):
        before=bake.ensure('oak')
        self.calls.clear()
        rough=Path('materials/oak_r.png')
        stat=rough.stat()
        Image.new('L',(8,8),134).save(rough)
        os.utime(rough,ns=(stat.st_atime_ns,stat.st_mtime_ns))
        after=bake.ensure('oak')
        self.assertNotEqual(before,after)
        self.assertEqual(self.calls,['oak_n.dds'])
        path=Path('textures/oak.dds')
        pristine=path.read_bytes()
        path.write_bytes(pristine[:-1]+bytes([pristine[-1]^1]))
        self.assertEqual(bake.ensure('oak'),after)
        self.assertEqual(self.calls,['oak_n.dds','oak.dds'])
        self.assertEqual(path.read_bytes(),pristine)

    def test_algorithm_changes_and_identical_bytes(self):
        a=bake.ensure('oak')
        self.calls.clear()
        self.bc.source_sha256='audit2'
        b=bake.ensure('oak')
        self.assertNotEqual(a,b)
        self.assertEqual(self.calls,[])
        self.version['finish']='blender-only'
        self.assertEqual(bake.ensure('oak')['materials'],b['materials'])
        self.assertEqual(self.calls,[])
        self.version['refiner']='cpp2'
        with patch('os.replace',wraps=os.replace) as replace:
            c=bake.ensure('oak')
        self.assertNotEqual(c,b)
        self.assertEqual(self.calls,['oak.dds','oak_n.dds'])
        self.assertEqual([str(q.args[1]) for q in replace.call_args_list],
                         ['survey/surface-bake/oak.json'])

    def test_failed_validation_does_not_replace_outputs(self):
        bake.ensure('oak')
        before={p:p.read_bytes() for p in Path('textures').iterdir()}
        self.version['encoder']='codec2'
        Image.new('RGB',(8,8),(0,0,0)).save('materials/oak.png')
        self.fail=True
        with self.assertRaisesRegex(ValueError,'mip payload'):
            bake.ensure('oak')
        self.assertEqual(self.dds.out,Path('textures'))
        self.assertEqual({p:p.read_bytes() for p in Path('textures').iterdir()},before)

    def test_optional_and_supplied_profiles(self):
        profile=self.dds.finish.profiles.pop('leafcards')
        self.dds.finish.optional_profiles=lambda:{'leafcards':profile}
        self.assertEqual(bake.ensure('leafcards')['materials']['leafcards']['profile']['gloss'],8)
        overrides={'leafcards':profile._replace(gloss=23)}
        self.assertEqual(bake.ensure('leafcards',profiles=overrides)['materials']['leafcards']['profile']['gloss'],23)

    def test_cutout(self):
        report=bake.ensure('leafcards')
        self.assertEqual(report['mipBytes'],7*32)
        diffuse=report['materials']['leafcards']['maps']['leafcards.dds']
        self.assertEqual(diffuse['format'],'BC3')
        self.assertEqual(diffuse['nativeCoveredTexels'],32)
        self.assertEqual(diffuse['changedAlphaTestTexels'],0)
        self.assertEqual(diffuse['coveredTexels'],[32,16,4,1])
        self.calls.clear()
        self.lost=True
        alpha=Image.new('L',(8,8),0)
        alpha.paste(255,(0,4,8,8))
        alpha.save('materials/leafcards_a.png')
        with self.assertRaisesRegex(ValueError,'cutout lost'):
            bake.ensure('leafcards')
        self.assertEqual(self.calls,['leafcards.dds'])

    def test_cutout_rejects_moved_texels_before_commit(self):
        bake.ensure('leafcards')
        receipt=bake.CACHE/'leafcards.json'
        published=[receipt,self.dds.out/'leafcards.dds',self.dds.out/'leafcards_n.dds']
        before=[p.read_bytes() for p in published]
        # Swap a foreground and a background texel. The fixture encoder
        # still emits 32 accepted texels in the original positions.
        path=Path('materials/leafcards_a.png')
        with Image.open(path) as im:
            alpha=im.copy()
        alpha.putpixel((1,0),128)
        alpha.putpixel((1,4),127)
        alpha.save(path)
        for audit in (False,True):
            with self.assertRaisesRegex(ValueError,'cutout differs at 2 base texels'):
                bake.ensure('leafcards',audit=audit)
            self.assertEqual(before,[p.read_bytes() for p in published])

    def test_old_cutout_receipt_requires_diffuse_recheck(self):
        bake.ensure('leafcards')
        receipt=bake.CACHE/'leafcards.json'
        for field,value in [('changedAlphaTestTexels',1),('changedAlphaTestTexels',None),
                            ('alphaThreshold',127)]:
            with self.subTest(field=field,value=value):
                item=bake._cached(receipt)
                diffuse=item['maps']['leafcards.dds']
                if value is None:
                    del diffuse[field]
                else:
                    diffuse[field]=value
                bake._store(receipt,item)
                self.calls.clear()
                with self.assertRaisesRegex(ValueError,'leafcards.dds cutout differs'):
                    self.transfer('leafcards')
                self.assertFalse(self.calls)
                bake.ensure('leafcards')
                self.assertEqual(self.calls,['leafcards.dds'])
                self.assertEqual(self.transfer('leafcards'),{'verified':1,'dds':2})

    def test_cache_corruption_and_unknown_inputs(self):
        result=bake.ensure('oak')
        path=bake.CACHE/'oak.json'
        changed=json.loads(path.read_bytes())
        changed['item']['audit']['mips']=[]
        path.write_text(json.dumps(changed))
        self.assertEqual(bake.ensure('oak'),result)
        self.assertEqual(len(self.calls),4)
        with self.assertRaises(ValueError):
            bake.ensure('../oak')
        with self.assertRaises(KeyError):
            bake.ensure('unknown')
        Image.new('L',(4,4),80).save('materials/oak_r.png')
        with self.assertRaises(ValueError):
            bake.ensure('oak')


if __name__=='__main__':
    unittest.main()
