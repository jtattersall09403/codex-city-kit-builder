"""Small serialisation checks and checks against the measured two-site transfer."""
from hashlib import sha256
import json
from pathlib import Path
import struct
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
WORKSHOP = ROOT/'cities/tsonac/workshop'
sys.path[:0] = [str(ROOT/'targets/skyrim-se'),str(ROOT/'tools')]
import locale_bindings as bindings
import sse_readback


def block(scope, key):
    diffuse, normal = [s.replace('/','\\').encode() for s in bindings.pair(scope,key)]
    return struct.pack('<II',9,len(diffuse))+diffuse+struct.pack('<I',len(normal))+normal+bytes(28)


def fixture(pair):
    # The parser supplies these fields. A decoy path in another block must stay unchanged.
    plain = b'textures\\Argonia\\Gideon\\patina.dds'
    sizes = (len(plain),len(pair))
    raw = bytearray(struct.pack('<II',*sizes)+bytes(12)+plain+pair+b'footer')
    return SimpleNamespace(version=0x14020007,user=12,bsver=100,strings=[],
                           types=['BSFadeNode','BSShaderTextureSet'],sizes=sizes,
                           offsets=[20,20+len(plain)],b=raw,u32=lambda pos:struct.unpack_from('<I',raw,pos)[0])


class SiteBindings(unittest.TestCase):
    def test_selective_rewrite_and_size_change(self):
        source = fixture(block('Gideon','patina'))
        for site in ('Thorn','Tsonac','Longer-name'):
            self.assertEqual(bindings._patch(source,site,{'patina'}),fixture(block(site,'patina')).b)
        self.assertEqual(bindings._patch(source,'Tsonac',{'freestone'}),source.b)

    def test_reject_wrong_slots_and_header(self):
        for content in (block('Thorn','patina'),block('Gideon','patina').replace(b'_n.',b'_x.')):
            with self.assertRaises(ValueError):
                bindings._patch(fixture(content),'Tsonac',{'patina'})
        wrong = fixture(block('Gideon','patina'))
        wrong.b[4] ^= 1
        with self.assertRaises(ValueError):
            bindings._patch(wrong,'Tsonac',{'patina'})

    def test_distinct_names(self):
        for site,key in [('gideon','patina'),('../thorn','patina'),('tsonac','../patina'),('tsonac','patina_n')]:
            with self.assertRaises(ValueError):
                bindings.policy(site,[key])

    def test_conflicting_borrowed_map_aborts(self):
        with TemporaryDirectory() as d:
            root = Path(d)
            source, shared, out = root/'source',root/'shared',root/'out'
            source.mkdir()
            shared.mkdir()
            (source/'basalt.dds').write_bytes(b'local')
            (shared/'basalt.dds').write_bytes(b'control')
            with patch.object(bindings,'bind',return_value=b'fixture'), patch.object(
                    sse_readback,'shapes',return_value=[{'paths':bindings.pair('Gideon','basalt')}]):
                with self.assertRaisesRegex(ValueError,'Conflicting shared texture'):
                    bindings.stage(['stone.nif'],'tsonac',['patina'],source,shared,out)
            self.assertFalse(out.exists())
            self.assertEqual((shared/'basalt.dds').read_bytes(),b'control')
            with self.assertRaises(FileExistsError):
                bindings.stage([],'tsonac',['patina'],source,shared,shared)

    def test_readback_against_palette(self):
        result = json.loads((WORKSHOP/'bindings/report.json').read_bytes())
        self.assertEqual((result['unchangedThornMeshes'],result['unchangedSharedDDS']),(4,8))
        self.assertEqual(len(result['meshes']),6)
        self.assertEqual(len(result['textures']),12)
        for scope,source in [('Gideon','audit.json'),('Tsonac','weathered.json')]:
            raw = (WORKSHOP/'budget'/source).read_bytes()
            self.assertEqual(result['inputs'][source],sha256(raw).hexdigest())
            for key,row in json.loads(raw)['textures'].items():
                for name,digest in row['sha256'].items():
                    if name.endswith('.dds'):
                        target = 'Gideon' if key=='basalt' else scope
                        self.assertEqual(result['textures'][f'textures/Argonia/{target}/{name}'],digest)
        for name,row in result['meshes'].items():
            if 'ArnesianFront' in name:
                self.assertEqual(row['bindings']['ironred'],'Tsonac/freestone')
                self.assertEqual(row['bindings']['malachite'],'Tsonac/freestone')
                self.assertEqual(row['bindings']['patina'],'Tsonac/patina')
                self.assertEqual(row['bindings']['basalt'],'Gideon/basalt')
            else:
                self.assertTrue(all(p.startswith('Gideon/') for p in row['bindings'].values()))


if __name__=='__main__':
    unittest.main()
