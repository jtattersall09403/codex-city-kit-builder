"""Round trips for byte-exact, lazy exterior packages and stale manifests."""
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

import numpy as np

VIEWER = Path(__file__).resolve().parents[1]/'viewer'
sys.path.insert(0, str(VIEWER))
import web_geometry as pack


class WebGeometry(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        # Include split normals, UV seams, repeated rows, and signed zero.
        rows = np.arange(12*8, dtype='<f4').reshape(12, 8)
        rows[3:6] = rows[:3]
        rows[3, 0] = -0.
        rows[4, 6] += .5
        rows[5, 3] *= -1
        rows[6:] = rows[:3].repeat(2, 0)
        self.raw = rows.tobytes()
        self.city = {'pieces': {'Board': {'0': [['oak', 0, 3], ['iron', 96, 6]]},
                                'Pin': {'0': [['iron', 288, 3]]}}}
        self.source = self.root/'city0.bin'
        self.source.write_bytes(self.raw)
        self.meta = self.root/'city.json'
        self.meta.write_text(json.dumps(self.city))
        self.dest = self.root/'geometry'

    def test_exact_round_trip(self):
        summary = pack.publish(self.root)
        self.assertEqual((summary['pieces'], summary['files']), (2, 2))
        info = json.loads((self.dest/'index.json').read_text())['pieces']
        self.assertEqual(info['Board']['vertices'], 6)
        self.assertEqual(info['Board']['bounds'], [0, 1, 2, 16, 17, 18])
        self.assertTrue(pack.publish(self.root, verify=True)['verified'])
        self.assertEqual(self.source.read_bytes(), self.raw)
        with self.assertRaises(FileExistsError):
            pack.publish(self.root)

    def test_stale_source_and_manifest(self):
        pack.publish(self.root)
        self.source.write_bytes(bytes(len(self.raw)))
        with self.assertRaisesRegex(ValueError, 'mismatch'):
            pack.publish(self.root, verify=True)
        self.source.write_bytes(self.raw)
        self.meta.write_text(json.dumps(self.city)+'\n')
        with self.assertRaisesRegex(ValueError, 'Stale'):
            pack.publish(self.root, verify=True)

    def test_budget_and_bad_stream_never_publish_partial_set(self):
        with self.assertRaisesRegex(ValueError, 'budget'):
            pack.publish(self.root, budget=1)
        self.assertFalse(self.dest.exists())
        for raw in (self.raw[:-1], self.raw+b'x'):
            self.source.write_bytes(raw)
            with self.assertRaises(ValueError):
                pack.publish(self.root)
            self.assertFalse(self.dest.exists())
        self.source.write_bytes(self.raw)
        self.city['pieces']['Board']['0'][1][1] += 32
        self.meta.write_text(json.dumps(self.city))
        with self.assertRaisesRegex(ValueError, 'groups'):
            pack.publish(self.root)

    def test_corrupt_chunk(self):
        pack.publish(self.root)
        next(self.dest.glob('*.bin')).write_bytes(b'broken')
        with self.assertRaisesRegex(ValueError, 'Damaged'):
            pack.publish(self.root, verify=True)

    def test_javascript_decoder_and_cancellation(self):
        import shutil
        node = shutil.which('node')
        if not node or int(subprocess.check_output([node, '-p', 'process.versions.node.split(".")[0]'])) < 20:
            self.skipTest('Node 20+ needed for the browser decoder exercise')
        pack.publish(self.root)
        module = self.root/'geometry-stream.mjs'
        shutil.copyfile(VIEWER/'web/geometry-stream.js', module)
        subprocess.run([node, '--input-type=module', '-e', """
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {geometryManifest,createGeometryStream} from './geometry-stream.mjs';
Object.defineProperty(globalThis,'navigator',{value:{deviceMemory:4}});
globalThis.matchMedia=()=>({matches:false});
globalThis.fetch=async (file,opts)=>{
  opts?.signal?.throwIfAborted();
  return new Response(fs.readFileSync(file));
};
const bytes=fs.readFileSync('city.json'), city=JSON.parse(bytes);
const index=await geometryManifest(city,bytes);
await assert.rejects(geometryManifest(city,Buffer.from('stale')));
const meshes=new Map();
const stream=createGeometryStream(index,{attach:(k,g)=>meshes.set(k,g),
    detach:k=>meshes.delete(k),notify:()=>{}});
const first=stream.isolate(['Pin']);
assert(await stream.isolate(['Board']));
assert.equal(await first,false);
const g=meshes.get('Board');
const expanded=Buffer.concat([...g.index].map(i=>Buffer.from(g.vertices.buffer,i*32,32)));
assert.deepEqual(expanded,fs.readFileSync('city0.bin').subarray(0,9*32));
assert.equal(await stream.isolate(['Board','Pin']),true);
assert.equal(meshes.size,2);
stream.clear();
assert.equal(meshes.size,0);
assert.equal(stream.stats().pending,0);
"""], cwd=self.root, check=True, timeout=15)


if __name__ == '__main__':
    unittest.main()
