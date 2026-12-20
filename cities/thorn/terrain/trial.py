"""Pack and read a non-authoritative Thorn height window in integer LAND units."""
import argparse
import base64
import hashlib
import json
from pathlib import Path
import zlib

import numpy as np

if __package__:
    from .window import cut, sha256
else:
    from window import cut, sha256


HERE = Path(__file__).resolve().parent


def pack(raster, record, out):
    site = json.loads((HERE/'source.json').read_text())
    world = np.load(raster, mmap_mode='r', allow_pickle=False)
    sub, info = cut(world, record, site)
    raw = sub.astype('<i2')
    if not np.array_equal(raw, sub):
        raise ValueError("Window is outside lossless integer storage")
    differences = np.diff(raw, axis=0, prepend=np.int16(0)).astype('<i2')
    info.update(status='source replay only', pinned=False, sha256=sha256(raster),
                reference_sha256=record['sha256'], source='skyrim-argonia@ba5dc3afb28ac248a4a1ccd096787cce285bf86b',
                format='north-up int16 game units differenced along rows from zero, C order, little-endian, zlib + base64',
                sample_sha256=hashlib.sha256(raw.tobytes()).hexdigest(),
                data=base64.b64encode(zlib.compress(differences.tobytes(), 9)).decode())
    out.write_text(json.dumps(info, indent=1)+'\n')
    trial, _ = read(out)
    if not np.array_equal(sub, trial):
        raise ValueError("Height window failed readback")


def read(path=HERE/'trial.json'):
    info = json.loads(path.read_text())
    data = zlib.decompress(base64.b64decode(info.pop('data'), validate=True))
    raw = np.frombuffer(data, '<i2').reshape(info['shape']).cumsum(axis=0, dtype=np.int16).astype('<i2')
    if hashlib.sha256(raw.tobytes()).hexdigest() != info['sample_sha256']:
        raise ValueError("Height payload differs from the recorded trial")
    return raw.astype(np.float32), info


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('heightmap', type=Path)
    parser.add_argument('record', type=Path, help='Reference terrain_build.jsonl in the same grid')
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    pack(args.heightmap, json.loads(args.record.read_text()), args.output)
