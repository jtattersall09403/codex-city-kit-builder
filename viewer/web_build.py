"""Exact low-storage exterior build. The ordinary modelling bake stays unchanged.

From a prepared district containing src, plans, survey and the shared atlas
    python -B src/web_build.py --source . --output /tmp/fresh --leafcards
    python -B src/web_build.py --verify /tmp/fresh/atlas
Mount only fresh/atlas as a child of the shared atlas. Rebuild to another
fresh directory with --reuse /tmp/fresh/atlas to share identical chunks.
The exterior is a display package. Shared terrain tint and camera stations
are inputs. No room, navigation, evidence or release claims are inherited.
"""
import argparse
from contextlib import chdir
import hashlib
import json
import os
from pathlib import Path
import shutil
import sys
import zlib
import numpy as np


def sha(data):
    return hashlib.sha256(data).hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def write(path, value):
    path.write_text(json.dumps(value, separators=(',', ':')), encoding='utf8')


def bounds(v):
    xyz = np.ascontiguousarray(v[:, :3].T)
    return np.r_[xyz.min(1), xyz.max(1)].tolist()


def unpack(folder, entry, size):
    import web_geometry
    slug, count = entry['id'], entry['vertices']
    if len(slug) != 64 or any(c not in '0123456789abcdef' for c in slug):
        raise ValueError('Invalid geometry digest')
    if not 0 < count <= size:
        raise ValueError('Invalid vertex count')
    path = folder / (slug + '.bin')
    data = path.read_bytes()
    if len(data) != entry['bytes'] or sha(data) != slug:
        raise ValueError('Damaged geometry chunk ' + slug)
    return path, web_geometry.decode(data, count, size)


def verify(atlas):
    """Check the virtual near stream and real far stream without city0.bin."""
    import web_geometry
    atlas = Path(atlas)
    chunks = atlas / 'geometry'
    index = read(chunks / 'index.json')
    parts, crc = web_geometry.layout(atlas)
    if (index['format'] != web_geometry.FORMAT or index['cityCRC32'] != crc or
            set(index['pieces']) != {key for _, key, _ in parts}):
        raise ValueError('Stale geometry manifest')
    digest, length, files = hashlib.sha256(), 0, {}
    for offset, key, n in parts:
        item = index['pieces'][key]
        path, v = unpack(chunks, item, n)
        if length != offset or not np.isfinite(v).all() or bounds(v) != item['bounds']:
            raise ValueError('Invalid near data for ' + key)
        files[path] = item['bytes']
        length += v.nbytes
        digest.update(v)
    if length != index['sourceBytes'] or digest.hexdigest() != index['nearSHA256']:
        raise ValueError('Incorrect near stream digest')
    seen = 0
    city = read(atlas/'city.json')
    for offset, n in sorted((o, n) for p in city['pieces'].values() for _,o,n in p['1']):
        if offset != seen or n <= 0 or n % 3:
            raise ValueError('Invalid far groups')
        seen += n * 32
    with (atlas/'city1.bin').open('rb') as source:
        if os.fstat(source.fileno()).st_size != seen:
            raise ValueError('Incorrect far stream size')
        far = hashlib.file_digest(source, 'sha256').hexdigest()
    if far != read(atlas.parent/'web-build.json')['farSHA256']:
        raise ValueError('Incorrect far stream digest')
    return dict(keys=len(parts), files=len(files), compressedBytes=sum(files.values()),
                sourceBytes=length, farBytes=seen, nearSHA256=digest.hexdigest(), farSHA256=far)


class WebBuild:
    """One raw piece in memory. Original offsets count triangle corners."""
    def __init__(self, atlas='atlas', reuse=None, budget=None):
        import web_geometry
        self.atlas = Path(atlas)
        self.dest = self.atlas/'geometry'
        self.receipt = self.atlas.parent/'web-build.json'
        if self.receipt.exists() or any((self.atlas/name).exists()
                for name in ('city0.bin', 'city1.bin', 'city.json', 'rooms', 'geometry')):
            raise FileExistsError('Build to an empty secondary atlas')
        self.dest.mkdir(parents=True)
        self.budget, self.total, self.offset = budget, 0, 0
        self.digest = hashlib.sha256()
        self.buffer, self.items, self.cache, self.sizes = bytearray(), {}, {}, {}
        self.old, self.reused = {}, 0
        if reuse is not None:
            self.previous = Path(reuse)/'geometry'
            receipt = read(self.previous.parent.parent/'web-build.json')
            if receipt['format'] != web_geometry.FORMAT:
                raise ValueError('Incompatible reuse format')
            self.old = receipt['chunks']

    def tell(self):
        return self.offset + len(self.buffer)

    def write(self, data):
        self.buffer.extend(data)

    def seal(self, key):
        """Do not reuse by piece name, layout, source timestamp or face count."""
        import web_geometry
        if key in self.sizes:
            raise ValueError('Duplicate piece ' + key)
        raw, self.buffer = self.buffer, bytearray()
        self.sizes[key] = n = len(raw) // 32
        if not n:
            if raw:
                raise ValueError('Incomplete vertex')
            return
        v = np.frombuffer(raw, '<f4').reshape(-1, 8)
        if n % 3 or not np.isfinite(v).all():
            raise ValueError('Invalid triangle corners for ' + key)
        self.digest.update(raw)
        self.offset += len(raw)
        sig = sha(raw)
        if sig in self.cache:
            self.items[key] = self.cache[sig]
            return
        source = None
        if sig in self.old:
            item = self.old[sig]
            source, previous = unpack(self.previous, item, n)
            if previous.tobytes() != raw or bounds(v) != item['bounds']:
                raise ValueError('Invalid cache entry for ' + key)
            self.reused += 1
        else:
            count, data = web_geometry.encode(v)
            item = dict(id=sha(data), bytes=len(data), vertices=count, bounds=bounds(v))
        self.total += item['bytes']
        if self.budget is not None and self.total > self.budget:
            raise ValueError('Compressed output exceeds the requested byte budget')
        target = self.dest/(item['id']+'.bin')
        if source is None:
            with target.open('xb') as f:
                f.write(data)
        else:
            try:
                os.link(source, target, follow_symlinks=False)
            except OSError:
                shutil.copyfile(source, target)
        self.cache[sig] = self.items[key] = item

    def positions(self, key):
        if not self.sizes[key]:
            return np.empty((0, 3, 3), dtype='f')
        _, v = unpack(self.dest, self.items[key], self.sizes[key])
        return v[:, :3].copy().reshape(-1, 3, 3)

    def publish(self):
        import web_geometry
        if self.buffer:
            raise ValueError('Unfinished piece')
        crc = zlib.crc32((self.atlas/'city.json').read_bytes())
        write(self.dest/'index.json', dict(format=web_geometry.FORMAT, cityCRC32=crc,
            pieces=self.items, sourceBytes=self.offset, nearSHA256=self.digest.hexdigest()))
        with (self.atlas/'city1.bin').open('rb') as f:
            far = hashlib.file_digest(f, 'sha256').hexdigest()
        write(self.receipt, dict(format=web_geometry.FORMAT, chunks=self.cache,
            reused=self.reused, farSHA256=far))
        return verify(self.atlas)


def stage(source):
    """Package the local viewer. Native maps and sky resolve at the parent URL."""
    import finish, soiling, viewer_manifest, leaf_transfer
    atlas, shared = Path('atlas'), source/'atlas'
    city = read(atlas/'city.json')
    leaves = leaf_transfer.enabled(city)
    if not (shared/'sky.hdr').is_file():
        raise FileNotFoundError(shared/'sky.hdr')
    with chdir(source), leaf_transfer.bindings(leaf_transfer.active(city)):
        responses = {m:finish.response(m) for m in sorted(
            {finish.substrate(name) for name in city['surfaces']} | {'wash'})}
    write(atlas/'response.json', responses)
    soiling.publish()
    viewer_manifest.write()
    for name in ('three.core.min.js', 'three.module.min.js', 'THREE-LICENSE.txt',
                 'OrbitControls.js', 'RGBELoader.js', 'texture-stream.js',
                 'room-explorer.js', 'soil.js', 'geometry-stream.js'):
        shutil.copyfile(shared/name, atlas/name)
    shutil.copyfile(source/'survey/views.json', atlas/'views.json')
    # Support older viewer templates by patching only the secondary copy.
    text = (shared/'main.js').read_text()
    for original, replacement in [
        ('a.href=m.file;', "a.href='../'+m.file;"),
        ('schedule,updateStatus,response);', "schedule,updateStatus,response,'../');"),
        ("load('sky.hdr',", "load('../sky.hdr',"),
        ('farOnly=!index&&nearSize>=1e9;', 'farOnly=!index;')]:
        if text.count(original) != 1:
            raise ValueError('Unexpected viewer template at ' + original)
        text = text.replace(original, replacement)
    for card in leaf_transfer.active(city):
        if f'materials.{card}.alphaTest' not in text or f'materials.{card}.side=T.DoubleSide' not in text:
            raise ValueError(f'Viewer lacks {card} masked support')
    (atlas/'main.js').write_text(text, encoding='utf8')
    page = (shared/'index.html').read_text()
    page = page.replace('Blackwood &nbsp;·&nbsp; Argonia', 'Game profile · Exterior')
    (atlas/'index.html').write_text(page, encoding='utf8')


def district_game(source, output, reuse=None, leaves=False, budget=None):
    """Fresh secondary root only. Run once in a new process."""
    from unittest.mock import patch
    output.mkdir()
    (output/'survey').mkdir()
    (output/'materials').mkdir()
    for filename in ('survey/plan.json','materials/index.json'):
        shutil.copyfile(source/filename, output/filename)
    shutil.copytree(source/'plans', output/'plans')
    with chdir(output), patch.dict(os.environ, KIT_PROFILE='game',
            KIT_LEAFCARDS=str(int(leaves)), SOIL_PLAN='plans/soil.json'):
        import build, district, ground
        if build.scene:
            raise RuntimeError('Use a fresh process to register the exterior')
        if read(Path('materials/index.json')).get('silt') != [600,41,1.146]:
            raise ValueError('Prepare the shared terrain response first')
        web = WebBuild(reuse=reuse, budget=budget)
        # A full terrain field is still needed for roads and footholds.
        # Only the colour bake is skipped, as in the stock inventory.
        with patch.object(ground, 'surface', lambda *args: None):
            district.build(build.lib, build.put)
        print(len(build.lib), 'registered keys', len(build.scene), 'initial placements', flush=True)
        build.bake(web=web)
        stage(source)
        print(json.dumps(dict(profile='game', leafcards=leaves, placements=len(build.scene),
                              reused=web.reused, compressedBytes=web.total, sourceBytes=web.tell())))


def main():
    cli = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    cli.add_argument('--source', type=Path, default=Path.cwd())
    cli.add_argument('--leafcards', action='store_true')
    cli.add_argument('--reuse', type=Path, help='Previously streamed atlas with its sibling web-build.json')
    cli.add_argument('--budget', type=int, help='Maximum bytes of compressed near geometry')
    group = cli.add_mutually_exclusive_group(required=True)
    group.add_argument('--output', type=Path, help='A fresh secondary project directory')
    group.add_argument('--verify', type=Path, help='Check a previously streamed atlas and its receipt')
    args = cli.parse_args()
    source = args.source.resolve()
    sys.path.insert(1, str(source/'src'))
    if args.verify:
        print(json.dumps(verify(args.verify)))
    else:
        district_game(source, args.output.resolve(), args.reuse.resolve() if args.reuse else None,
                      args.leafcards, args.budget)


if __name__ == '__main__':
    main()
