"""Hosted bundles on small unseen atlases: links, limits, stored files and maps."""
import base64
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'tools'))
import publish_bundle as bundle

MiB = 1024*1024


class PublishBundle(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def write(self, name, size, fill=b'a'):
        path = self.root/name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(fill*size)
        return path

    def test_work_links_follow_the_host(self):
        rows = {'items': [{'links': [
            {'href': './#MillRace', 'label': 'View'}, {'href': './#room/Mill/Wheel', 'label': 'Room'},
            {'href': './', 'label': 'City'}, {'href': 'Mill.jpg', 'label': 'Still'},
            {'href': 'Lost.jpg', 'label': 'Gone'}, {'href': 'stills.html?view=Mill', 'label': 'Gallery'},
            {'href': 'work.html?item=L9-01', 'label': 'Row'}, {'href': 'https://example.org/a', 'label': 'Out'}]}]}
        served = {'Mill.jpg', 'work.html'}
        hosted = bundle.hosted_work(json.loads(json.dumps(rows)), {'explorer': 'https://host/x'}, served)
        self.assertEqual([l['href'] for l in hosted['items'][0]['links']],
                         ['https://host/x#MillRace', 'https://host/x', 'https://host/x', 'Mill.jpg',
                          'work.html?item=L9-01', 'https://example.org/a'])
        # Without a hosted explorer no row may point at a missing 3D page.
        alone = bundle.hosted_work(rows, {}, served)
        self.assertEqual([l['label'] for l in alone['items'][0]['links']], ['Still', 'Row', 'Out'])

    def test_calls_respect_size_and_count(self):
        names = [f'g/{i}.txt' for i in range(7)]
        files = {n: self.write(n, 25*MiB if i in (1, 2, 3) else 1024) for i, n in enumerate(names)}
        calls = bundle.calls(names, files, 3, 'as')
        self.assertEqual([[f['as'][2] for f in c] for c in calls], [['0', '1', '2'], ['3', '4', '5'], ['6']])
        self.assertTrue(all(sum(files[f['as']].stat().st_size for f in c) <= bundle.BATCH for c in calls))
        self.assertTrue(all(Path(f['path']).is_absolute() for c in calls for f in c))
        big = self.write('huge.txt', bundle.FILE+1)
        with self.assertRaises(SystemExit):
            bundle.calls(['huge.txt'], {'huge.txt': big}, 3, 'as')

    def test_refresh_sends_only_changes(self):
        for name, fill in (('index.html', b'a'), ('g/one.txt', b'b'), ('g/two.txt', b'c'), ('relief.webp', b'd')):
            self.write(name, 64, fill)
        order = [['index.html'], ['g/one.txt', 'g/two.txt']]
        first = bundle.batches(self.root, order, ['relief.webp'], None)
        self.assertEqual([f['as'] for f in first['batches'][0]], ['index.html', 'g/one.txt', 'g/two.txt'])
        self.assertTrue(first['files']['relief.webp']['store'])
        self.write('g/two.txt', 64, b'e')
        (self.root/'g/one.txt').unlink()
        again = bundle.batches(self.root, [['index.html'], ['g/two.txt']], ['relief.webp'], first)
        self.assertEqual([f['as'] for f in again['batches'][0]], ['g/two.txt'])
        # A stored file was never in the version, so it is not listed for removal.
        self.assertEqual(again['remove'], ['g/one.txt'])
        with self.assertRaises(SystemExit):
            bundle.batches(self.root, [['index.html', 'index.html']], [], None)

    def test_stored_files_match_by_content(self):
        self.write('g/near.txt', 40, b'n')
        self.write('relief.webp', 40, b'r')
        self.write('twin.webp', 40, b'r')
        held = [{'sha256': hashlib.sha256(b'r'*40).hexdigest(), 'url': '/_blob/77'},
                {'sha256': hashlib.sha256(b'stale').hexdigest(), 'url': '/_blob/00'}]
        address, due = bundle.stored(self.root, ['g/near.txt', 'relief.webp', 'twin.webp'], held)
        self.assertEqual(address, {'relief.webp': '/_blob/77', 'twin.webp': '/_blob/77'})
        self.assertEqual(due, ['g/near.txt'])

    def test_map_limit_keeps_the_coding(self):
        from PIL import Image
        import numpy as np
        noise = np.random.default_rng(7).integers(0, 255, (1024, 1024, 3), dtype=np.uint8)
        Image.fromarray(noise).save(self.root/'relief.webp', lossless=True)
        Image.fromarray(noise).save(self.root/'colour.webp', quality=80)
        Image.fromarray(noise[:512, :512]).save(self.root/'small.webp', lossless=True)
        for name, coding in (('relief', b'VP8L'), ('colour', b'VP8 ')):
            dest = self.root/(name+'-out.webp')
            self.assertTrue(bundle.cap(self.root/(name+'.webp'), dest, 512))
            self.assertEqual(dest.read_bytes()[12:16], coding)
            with Image.open(dest) as im:
                self.assertEqual(im.size, (512, 512))
        self.assertFalse(bundle.cap(self.root/'small.webp', self.root/'none.webp', 512))
        self.assertFalse((self.root/'none.webp').exists())

    def test_register_serves_only_what_it_holds(self):
        atlas, out = self.root/'atlas', self.root/'out'
        atlas.mkdir()
        out.mkdir()
        head = '<!doctype html><title>Mill</title><a href="./">Explore the city</a>'
        for name in ('inspection.html', 'work.html', 'materials.html'):
            (atlas/name).write_text(head if name == 'inspection.html' else '<title>Mill</title>')
        (atlas/'available.js').write_text('window.available={"rooms":true,"gallery":true,"stills":["Mill"],"paths":true};\n')
        (atlas/'work.json').write_text(json.dumps({'items': [{'links': [
            {'href': './#MillRace'}, {'href': 'L901Mill.jpg'}, {'href': 'L901Lost.jpg'}]}]}))
        for name in ('scrutiny.json', 'materials.json', 'L901Mill.jpg'):
            (atlas/name).write_text('{}')
        pages = list(bundle.PAGES['register'])
        self.addCleanup(bundle.PAGES.__setitem__, 'register', pages)
        order = bundle.register(atlas, out, {'explorer': 'https://host/x'}, False)
        self.assertEqual((out/'index.html').read_text(), (out/'inspection.html').read_text())
        self.assertIn('claude:search', (out/'index.html').read_text())
        self.assertIn('href="https://host/x"', (out/'index.html').read_text())
        self.assertNotIn('href="./"', (out/'index.html').read_text())
        data = json.loads((out/'available.js').read_text().strip()[len('window.available='):-1])
        self.assertEqual((data['rooms'], data['gallery'], data['stills'], data['paths']), (False, False, [], False))
        links = [l['href'] for l in json.loads((out/'work.json').read_text())['items'][0]['links']]
        self.assertEqual(links, ['https://host/x#MillRace', 'L901Mill.jpg'])
        self.assertTrue((out/'L901Mill.jpg').is_file())
        # A live record replaces the built rows. Its stills still come from the atlas.
        live = self.root/'live.json'
        live.write_text(json.dumps({'items': [{'status': 'active', 'links': [{'href': 'L901Mill.jpg'}, {'href': './#Weir'}]}]}))
        shutil.rmtree(out)
        out.mkdir()
        bundle.register(atlas, out, {'explorer': 'https://host/x'}, False, live)
        row = json.loads((out/'work.json').read_text())['items'][0]
        self.assertEqual((row['status'], [l['href'] for l in row['links']]), ('active', ['L901Mill.jpg', 'https://host/x#Weir']))
        self.assertTrue((out/'L901Mill.jpg').is_file())
        # An absent optional record is skipped, not listed for upload.
        self.assertNotIn('room-reviews.json', order[0])
        report = bundle.batches(out, order, [], None)
        self.assertEqual(set(report['files']), {p.name for p in out.iterdir()})

    def test_browser_decodes_transit_text(self):
        data = bytes(range(256))*41+b'\x00\xff'
        bundle.text(data, self.root/'far.bin')
        self.assertEqual(base64.b64decode((self.root/'far.bin.txt').read_bytes()), data)
        done = subprocess.run(['node', str(ROOT/'tests/test_transit_stream.cjs'), str(self.root/'far.bin.txt')],
                              capture_output=True, text=True)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(done.stdout.strip().split()[-1], hashlib.sha256(data).hexdigest())


if __name__ == '__main__':
    unittest.main()
