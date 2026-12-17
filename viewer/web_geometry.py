"""Publish exact, indexed near meshes for the static web explorer.

    python src/web_geometry.py atlas
    python src/web_geometry.py atlas --verify

Keep city0.bin for the modelling tools. The packed web viewer only needs
city.json, city1.bin and geometry/ for the exterior. Rooms retain their own
streams. For updates, pack a new folder with --output and deploy it together
with the matching city.json and city1.bin. Requires NumPy and Python 3.11+.
"""
import argparse
import gzip
import hashlib
import json
import tempfile
from pathlib import Path
import zlib

import numpy as np

FORMAT = 'indexed-f32-gzip-1'


def shuffle(a):
    """Place like bytes together so gzip can see common exponents."""
    return a.view(np.uint8).reshape(len(a), -1).T.tobytes()


def encode(vertices):
    # Compare all 32 raw bytes. This preserves UV seams, split normals,
    # signed zeroes and winding. First-use ordering also improves locality.
    groups, first, inverse = np.unique(vertices.view('V32'), return_index=True, return_inverse=True)
    order = np.argsort(first)
    remap = np.empty(len(groups), '<u4')
    remap[order] = np.arange(len(groups), dtype='<u4')
    unique = vertices[first[order]]
    index = remap[inverse.ravel()]
    payload = shuffle(unique) + shuffle(index)
    return len(unique), gzip.compress(payload, compresslevel=3, mtime=0)


def decode(data, count, size):
    raw = np.frombuffer(gzip.decompress(data), np.uint8)
    vertices = raw[:count*32].reshape(32, count).T.copy().view('<f4')
    indices = raw[count*32:].reshape(4, size).T.copy().view('<u4').ravel()
    return vertices[indices]


def layout(folder):
    raw = (folder/'city.json').read_bytes()
    city = json.loads(raw)
    crc = zlib.crc32(raw)
    by_offset = []
    for key, value in city['pieces'].items():
        groups = value['0']
        if not groups:
            continue
        start = offset = groups[0][1]
        for _, pos, n in groups:
            if type(n) is not int or n <= 0 or n % 3 or pos != offset:
                raise ValueError(f'Invalid packed groups for {key}')
            offset += 32*n
        by_offset.append((start, key, (offset-start)//32))
    return sorted(by_offset), crc


def process(folder, dest, verify=False, budget=None):
    pieces, crc = layout(folder)
    manifest = dict(format=FORMAT, cityCRC32=crc, pieces={})
    if verify:
        manifest = json.loads((dest/'index.json').read_text())
        if (manifest['format'] != FORMAT or manifest['cityCRC32'] != crc or
                set(manifest['pieces']) != {k for _, k, _ in pieces}):
            raise ValueError('Stale exterior geometry manifest')
    seen = set()
    total = 0
    digest = hashlib.sha256()
    with (folder/'city0.bin').open('rb') as stream:
        for start, key, size in pieces:
            if stream.tell() != start:
                raise ValueError(f'Invalid packed offset for {key}')
            source = stream.read(size*32)
            if len(source) != size*32:
                raise ValueError('Truncated city0.bin')
            digest.update(source)
            if verify:
                entry = manifest['pieces'][key]
                count, slug = entry['vertices'], entry['id']
                if len(slug) != 64 or any(c not in '0123456789abcdef' for c in slug):
                    raise ValueError('Invalid geometry ID')
                data = (dest/(slug+'.bin')).read_bytes()
                if entry['bytes'] != len(data) or hashlib.sha256(data).hexdigest() != slug:
                    raise ValueError(f'Damaged package for {key}')
                if decode(data, count, size).tobytes() != source:
                    raise ValueError(f'Round trip mismatch for {key}')
            else:
                v = np.frombuffer(source, '<f4').reshape(-1, 8)
                if not np.isfinite(v).all():
                    raise ValueError(f'Non-finite attributes for {key}')
                count, data = encode(v)
                slug = hashlib.sha256(data).hexdigest()
                xyz = np.ascontiguousarray(v[:, :3].T)
                bounds = np.concatenate((xyz.min(1), xyz.max(1))).tolist()
                manifest['pieces'][key] = dict(id=slug, bytes=len(data), vertices=count, bounds=bounds)
            if slug not in seen:
                total += len(data)
                seen.add(slug)
                if budget is not None and total > budget:
                    raise ValueError('Compressed output exceeds the requested byte budget')
                if not verify:
                    (dest/(slug+'.bin')).write_bytes(data)
        if stream.read(1):
            raise ValueError('Trailing data in city0.bin')
        size = stream.tell()
    if verify:
        if digest.hexdigest() != manifest['nearSHA256'] or size != manifest['sourceBytes']:
            raise ValueError('Near stream revision mismatch')
    else:
        manifest.update(sourceBytes=size, nearSHA256=digest.hexdigest())
        (dest/'index.json').write_text(json.dumps(manifest, separators=(',', ':')))
    return dict(pieces=len(pieces), files=len(seen), originalBytes=size, compressedBytes=total,
                nearSHA256=digest.hexdigest(), verified=verify)


def publish(folder, output=None, verify=False, budget=None):
    dest = output or folder/'geometry'
    if verify:
        return process(folder, dest, verify=True)
    if dest.exists():
        raise FileExistsError(f'Use a fresh output directory instead of {dest}')
    dest.parent.mkdir(exist_ok=True, parents=True)
    with tempfile.TemporaryDirectory(dir=dest.parent) as td:
        trial = Path(td)/'geometry'
        trial.mkdir()
        result = process(folder, trial, budget=budget)
        trial.rename(dest)
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('folder', nargs='?', type=Path, default=Path('atlas'))
    parser.add_argument('--output', type=Path, help='geometry folder, default inside the atlas')
    parser.add_argument('--verify', action='store_true', help='compare every decoded corner byte against city0.bin')
    parser.add_argument('--budget', type=int, help='maximum compressed payload in bytes')
    print(json.dumps(publish(**vars(parser.parse_args())), indent=2))
