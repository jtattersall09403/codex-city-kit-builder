"""Cutout shader verification, cache invalidation and optional SSE writer smoke test."""
import io,os,struct,subprocess,sys,tempfile,unittest
from pathlib import Path
from types import SimpleNamespace
ROOT=Path(__file__).resolve().parents[1]
for rel in ('review','targets/skyrim-se'):
    sys.path.append(str(ROOT/rel))
import scene_dependencies
try:
    import packcheck
except ModuleNotFoundError as error:
    if error.name not in ('tools','tools.navmesh','tools.navmesh.nif'):raise
    packcheck=None


class Receipt(unittest.TestCase):
    def test_mask(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)
            (p/'finish.py').write_text("assign('leaf',.73)\n")
            for name in ('leaf','leafcards'):
                for suffix in ('','_n','_r'):
                    (p/(name+suffix+'.png')).write_bytes(b'constant')
            def signature(name):
                inputs=scene_dependencies.Inputs(p,p)
                return [inputs.surface(name,active=mode) for mode in (False,True)]
            leaf=signature('leaf')
            with self.assertRaises(FileNotFoundError):signature('leafcards')
            alpha=p/'leafcards_a.png'
            alpha.write_bytes(b'outline A')
            a=signature('leafcards')
            alpha.write_bytes(b'outline B')
            self.assertTrue(all(x!=y for x,y in zip(a,signature('leafcards'))))
            self.assertEqual(leaf,signature('leaf'))


@unittest.skipIf(packcheck is None,'Requires project tools.navmesh')
class Shader(unittest.TestCase):
    def test_masked_only(self):
        raw=bytearray(224)
        n=SimpleNamespace(types=['BSTriShape','BSLightingShaderProperty','NiAlphaProperty'],
                          offsets=[0,112,194],i32=lambda i:struct.unpack_from('<i',raw,i)[0])
        def check(material,alpha,flags,prop=(4844,127)):
            struct.pack_into('<ii',raw,92,1,alpha)
            struct.pack_into('<II',raw,128,0x80000301,flags)
            struct.pack_into('<HB',raw,206,*prop)
            return packcheck.check_surface(n,raw,0,material,painted)
        for painted in (False,True):
            opaque=0x8001|(0x20 if painted else 0)
            card=opaque|0x10
            self.assertEqual(check('leaf',-1,opaque),1)
            self.assertEqual(check('leafcards',2,card),1)
            for params in [('leafcards',2,opaque),('leafcards',2,card^0x20),
                           ('leafcards',-1,card),('leafcards',1,card),('leafcards',3,card),
                           ('leafcards',2,card,(4845,127)),('leafcards',2,card,(4844,126)),
                           ('leaf',2,opaque),('moss',-1,card)]:
                with self.assertRaises(ValueError):check(*params)

    @unittest.skipUnless(os.getenv('NIF_WRITER'),'Set NIF_WRITER to compiled writer.cpp')
    def test_writer(self):
        with tempfile.TemporaryDirectory() as tmp:
            for painted in (False,True):
                stream=io.BytesIO()
                stream.write(struct.pack('<I',2))
                for name in (b'leafcards',b'moss'):
                    stream.write(struct.pack('<I',len(name))+name)
                    stream.write(struct.pack('<ffII',17.,.52,3,1))
                    stream.write(struct.pack('<9f',0,0,0,14,0,0,14,0,14))
                    stream.write(struct.pack('<6f',.01,.49,.49,.49,.49,.01))
                    stream.write(struct.pack('<9f',*(0,-1,0)*3))
                    if painted:stream.write(bytes([238,250,213])*3)
                    stream.write(struct.pack('<3H',0,1,2))
                stream.write(struct.pack('<I',0))
                path=Path(tmp)/('Painted.nif' if painted else 'Clean.nif')
                subprocess.run([os.environ['NIF_WRITER'],str(path),'--finish-v2' if painted else '--finish-v1'],
                               input=stream.getvalue(),check=True)
                parts,_,_=packcheck.decode(path)
                self.assertEqual(set(parts),{'leafcards','moss'})
                self.assertEqual('rgba' in parts['leafcards'].dtype.names,painted)

if __name__=='__main__':unittest.main()
