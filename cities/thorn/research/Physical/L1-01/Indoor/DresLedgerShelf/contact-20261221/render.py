"""Render corresponding grey and material passes from the trial room atlases."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import thorn_lens


def digest(p):
    return sha256(p.read_bytes()).hexdigest()


def render(root, maps, out, grey):
    out.mkdir(parents=True, exist_ok=True)
    meta = out / ('grey.json' if grey else 'finish.json')
    rows = {}
    for host, view, lod in (('Ulvarys', 'ShelfJoints', 0), ('Ulvarys', 'ShelfJoints', 1),
                            ('Ulvarys', 'LedgerShelf', 0), ('Riana', 'LedgerShelf', 0)):
        folder = root / ('HomeThorn_'+host)
        atlas = folder/'atlas'
        room = json.loads((folder/'room.json').read_text())
        pose = room['views'][view]
        name = f'{host}-{view}-{lod}' + ('-grey' if grey else '') + '.jpg'
        im, rec = thorn_lens.render(atlas, pose, 1120, lod, grey, maps, 6, 20.,
                                    soiled=False, sun_direction=(.39, -.74, .88))
        im.save(out/name, quality=93, subsampling=0)
        rec.update(image=digest(out/name), roomRevision=room['revision'],
                   atlas={k:digest(atlas/k) for k in ('city.json', f'city{lod}.bin')})
        rows[name] = rec
        meta.write_text(json.dumps(rows, indent=1)+'\n')
        print(name, rec['missing'], flush=True)


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('rooms', type=Path)
    p.add_argument('maps', type=Path)
    p.add_argument('destination', type=Path)
    p.add_argument('--grey', action='store_true')
    a = p.parse_args()
    render(a.rooms, a.maps, a.destination, a.grey)
