"""Stained timber borrows cedar maps. NIF readback requires a v3 NIF_WRITER."""
from pathlib import Path
import os,sys,tempfile,unittest
from unittest.mock import patch
import numpy as np
for sub in ('kits/core','kits/materials','review','targets/skyrim-se','targets/skyrim-argonia','cities/gideon','tools'):
    sys.path.append(str(Path(__file__).resolve().parents[1]/sub))
import dependencies,finish,relief

class Stain(unittest.TestCase):
    def test_finish(self):
        key='redcedar'
        self.assertEqual(relief.lookup[key],'wood')
        self.assertEqual(finish.game(key),finish.game('cedar'))
        self.assertEqual(finish.substrate('madder'),'madder')
        self.assertEqual(finish.surfaces({'cedar':[.91,2,3]},[key])[key],[.91,2,3,finish.STAINS[key]])
        samples=np.array([[0.,0.],[.5,0.],[.41,.137]])
        rgb=finish.pigment(key,samples)
        np.testing.assert_array_equal(rgb,finish.pigment(key,samples+[22,-17]))
        np.testing.assert_array_equal(np.rint(255*rgb[:2]),[[162,28,35],[224,78,68]])

    def test_offline(self):
        for room in (False,True):
            shader,p=dependencies.finish_inputs(Path(finish.__file__),stable=True,room=room)
            self.assertEqual(p['redcedar']['base'],p['cedar'])
            with tempfile.TemporaryDirectory() as td:
                def signature():
                    return dependencies.surface_input('redcedar',shader,p,Path(td))
                initial=signature()
                Path(td,'madder_n.png').write_bytes(b'cloth')
                self.assertEqual(initial,signature())
                Path(td,'cedar_n.png').write_bytes(b'wood')
                self.assertNotEqual(initial,signature())

    @unittest.skipUnless(os.getenv('NIF_WRITER'),'set NIF_WRITER and provide navmesh tools for SSE proof')
    def test_mixed(self):
        import export,packcheck,leaf_transfer
        import sse_readback
        key='StainTest'
        v=np.array([[0,0,0,0,0,1,0,0],[.5,0,0,0,0,1,.5,0],[0,.5,0,0,0,1,0,.5]],'<f4')
        a=np.vstack([v,v,v])
        a[3:6,2]+=.1
        a[6:,2]+=.2
        groups=[['redcedar',0,3],['cedar',96,3],['leafcards',192,3]]
        data={'pieces':{key:{'0':groups,'hulls':[]}}}
        with leaf_transfer.bindings(True),tempfile.TemporaryDirectory() as td,patch.object(export,'out',Path(td)), \
                patch.object(export,'model_data',return_value=data),patch.object(export,'source',return_value=a), \
                patch.object(export,'local_bounds',return_value=(a[:,:3].min(0),a[:,:3].max(0))), \
                patch.object(export,'soil_recipe') as recipe,patch.dict(os.environ,SOIL_STRENGTH='1'):
            recipe.return_value.rgb.return_value=np.full((3,3),.5,'f')
            def read(preset):
                file=export.bake(key,np.ones(3),0,preset)[0]+'.nif'
                path=Path(td,file)
                self.assertNotIn(b'redcedar.dds',path.read_bytes())
                self.assertEqual([p["mat"] for p in sse_readback.shapes(path.read_bytes())],["redcedar","cedar","leafcards"])
                return packcheck.decode(path)[0]
            for strength,preset in ((1.,'clean'),(.5,'sample')):
                result=read(preset)
                self.assertEqual('rgba' in result['cedar'].dtype.names,preset!='clean')
                self.assertEqual('rgba' in result['leafcards'].dtype.names,preset!='clean')
                expected=np.rint(finish.pigment('redcedar',v[:,6:8])*strength*255)
                np.testing.assert_array_equal(result['redcedar']['rgba'][:,:3],expected)
            with patch.dict(os.environ,SOIL_STRENGTH='0'):
                np.testing.assert_array_equal(read('sample')['redcedar'],read('clean')['redcedar'])

if __name__=='__main__':unittest.main()
