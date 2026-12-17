"""A single independent triangle validates staging without a game or material build."""
import importlib.util
import json
from pathlib import Path
import struct
import sys
from tempfile import TemporaryDirectory
import unittest

SCRIPT = Path(__file__).resolve().parents[1]/'tools/standalone.py'
spec = importlib.util.spec_from_file_location('standalone',SCRIPT)
viewer = importlib.util.module_from_spec(spec)
spec.loader.exec_module(viewer)


class Standalone(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.site = Path(folder.name)/'ford'
        self.cache = Path(folder.name)/'cache'
        self.cache.mkdir()
        self.atlas = self.site/'atlas'
        self.atlas.mkdir(parents=True)
        survey = self.site/'survey'
        survey.mkdir()
        for name in ('three.module.min.js','three.core.min.js','OrbitControls.js','RGBELoader.js','sky.hdr',
                     'pine.webp','pine_n.webp','pine_r.webp','unused.webp','other-city.json'):
            (self.cache/name).write_text('fixture')
        (self.cache/'response.json').write_text(json.dumps(dict(
            pine=dict(normal=.9,metal=0,specular=.2),unused=dict(normal=1,metal=0,specular=.3))))
        self.scene = dict(pieces={'P':{'0':[['pine',0,3]],'1':[['pine',0,3]]}},surfaces={'pine':[]},
                          layout=[['P',0,0,0,0,'market',1,1,1]])
        (self.atlas/'city.json').write_text(json.dumps(self.scene))
        for level in (0,1):
            (self.atlas/f'city{level}.bin').write_bytes(struct.pack('<24f',0,0,0,0,0,1,0,0,
                                                                   1,0,0,0,0,1,1,0,
                                                                   0,1,0,0,0,1,0,1))
        (survey/'views.json').write_text(json.dumps(dict(Bridge=[[4,2,5],[0,0,0],30])))
        (survey/'site.json').write_text(json.dumps(dict(name='Ford',houses={},paths={'mill':[]},private='draft')))
        self.output=self.site/'viewer'

    def test_stages_only_used_assets_and_site(self):
        result=viewer.prepare(self.site,self.cache)
        self.assertEqual((result['site'],result['views'],result['materials']),('Ford',1,1))
        self.assertTrue((self.output/'pine_r.webp').is_file())
        self.assertTrue((self.output/'city0.bin').is_file())
        self.assertFalse((self.output/'unused.webp').exists())
        self.assertFalse((self.output/'other-city.json').exists())
        info=viewer.read(self.output/'site.json')
        self.assertNotIn('private',info)
        self.assertEqual(set(info['profiles']),{'pine'})
        self.assertNotIn('Gideon',(self.output/'index.html').read_text())
        with self.assertRaises(ValueError):
            viewer.prepare(self.site,self.cache)

    def test_clay_copy_has_no_texture_dependencies(self):
        (self.cache/'response.json').unlink()
        staged=viewer.prepare(self.site,self.cache,copy=True,clay=True)
        self.assertEqual(staged['links'],0)
        self.assertFalse(any(p.is_symlink() for p in self.output.iterdir()))
        self.assertFalse((self.output/'pine.webp').exists())
        self.assertTrue(viewer.read(self.output/'site.json')['clay'])

    def test_missing_material_and_malformed_mesh_leave_no_partial_output(self):
        (self.cache/'pine_n.webp').unlink()
        with self.assertRaisesRegex(ValueError,'pine_n.webp'):
            viewer.prepare(self.site,self.cache)
        self.assertFalse(self.output.exists())
        (self.atlas/'city0.bin').write_bytes(b'bad')
        with self.assertRaisesRegex(ValueError,'vertex range'):
            viewer.prepare(self.site,self.cache,clay=True)
        self.assertFalse(self.output.exists())

    def log_capture(self):
        folder=self.site/'Review'/'Render01'
        folder.mkdir(parents=True)
        frame=folder/'Bridge.png'
        import base64
        frame.write_bytes(base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk+A8AAQUBAScY42YAAAAASUVORK5CYII='))
        pose=viewer.read(self.site/'survey/views.json')['Bridge']
        log=dict(view='Bridge',pose=pose,image=viewer.sha(frame),
                 revision='external-'+viewer.sha(self.atlas/'city.json'),level=0,samples=8,grey=False)
        frame.with_suffix('.json').write_text(json.dumps(log))
        rows=[dict(kind=k,id='Bridge',accepted=False) for k in ('street','view')]
        rows.append(dict(kind='placement',id='0',accepted=False))
        (folder.parent/'pending.json').write_text(json.dumps(rows))
        return frame

    def test_review_associations_and_replacement(self):
        frame=self.log_capture()
        result=viewer.prepare(self.site,self.cache)
        self.assertEqual(result['review'],dict(records=3,cameras=1,captureRecords=1,markedAccepted=0))
        data=viewer.read(self.output/'register.json')
        self.assertEqual([r['state'] for r in data['rows']],['related','unverified','pending'])
        self.assertEqual(data['rows'][2]['piece'],'P')
        first=data['captures']['Bridge'][0]
        self.assertEqual((self.output/first['file']).read_bytes(),frame.read_bytes())
        frame.write_bytes(b'replaced')
        viewer.refresh(self.site)
        updated=viewer.read(self.output/'register.json')
        self.assertEqual(updated['rows'][1]['state'],'changed')
        self.assertNotIn('file',updated['captures']['Bridge'][0])
        self.assertFalse(any(r['accepted'] for r in updated['rows']))

    def test_local_receipt_survives_rebuild_and_detects_visible_binary_edit(self):
        sys.path.insert(0,str(SCRIPT.parents[1]/'review'))
        try:
            import scene_dependencies as proof
        finally:
            sys.path.pop(0)
        src=self.cache.parent/'src'
        src.mkdir()
        for name in ('render.py','light.py'):
            (src/name).write_text('# fixture')
        path=self.log_capture().with_suffix('.json')
        record=viewer.read(path)
        scene=proof.Scene(self.atlas,proof.Inputs(src,self.cache.parent/'materials'))
        settings=dict(level=0,grey=True,neutral=True,raw=True)
        record.update(grey=True,dependencies=scene.receipt(record['pose'],settings))
        path.write_text(json.dumps(record))
        self.scene['layout'][0][5]='renamed'
        (self.atlas/'city.json').write_text(json.dumps(self.scene))
        (self.atlas/'city1.bin').write_bytes(bytes(96))
        viewer.prepare(self.site,self.cache)
        data=viewer.read(self.output/'register.json')
        self.assertEqual(data['rows'][1]['state'],'captured')
        self.assertTrue(data['captures']['Bridge'][0]['retained'])
        extra=self.site/'Review'/'Render02'
        extra.mkdir()
        (extra/'Bridge.png').write_bytes(path.with_suffix('.png').read_bytes())
        (extra/'Bridge.json').write_text(json.dumps(dict(record,pose=[[4,3,5],[0,0,0],30])))
        viewer.refresh(self.site,assets=self.cache)
        data=viewer.read(self.output/'register.json')
        self.assertEqual(data['rows'][1]['state'],'captured')
        self.assertEqual({f['state'] for f in data['captures']['Bridge']},{'captured','changed'})
        # UV change inside the referenced triangle leaves the AABB intact.
        mesh=self.atlas/'city0.bin'
        mesh.write_bytes(mesh.read_bytes()[:-4]+struct.pack('<f',.3))
        other=self.site/'other'
        viewer.prepare(self.site,self.cache,output=other)
        data=viewer.read(other/'register.json')
        self.assertEqual(data['rows'][1]['state'],'changed')
        self.assertFalse(data['rows'][1]['accepted'])

    def test_wrong_revision_missing_capture_and_refusal_to_mix_sites(self):
        frame=self.log_capture()
        path=frame.with_suffix('.json')
        path.write_text(json.dumps(dict(viewer.read(path),revision='external-'+'0'*64)))
        viewer.prepare(self.site,self.cache)
        self.assertEqual(viewer.read(self.output/'register.json')['rows'][1]['state'],'unverified')
        frame.unlink()
        viewer.refresh(self.site)
        self.assertEqual(viewer.read(self.output/'register.json')['rows'][1]['state'],'unverified')
        (self.atlas/'city1.bin').write_bytes(b'new scene')
        with self.assertRaisesRegex(ValueError,'inputs changed'):
            viewer.refresh(self.site)
