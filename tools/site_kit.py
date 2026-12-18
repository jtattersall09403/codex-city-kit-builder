"""Make or check a portable new-site kit. See docs/site-kit.md."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

# Verifying a moved kit must leave the kit itself unchanged.
original_bytecode = sys.dont_write_bytecode
try:
    sys.dont_write_bytecode = True
    import city
finally:
    sys.dont_write_bytecode = original_bytecode

SUPPORT = ('tools/city.py', 'tools/site_kit.py', 'tools/reference.py',
           'tools/saffron_map.py', 'kits/materials/scales.json', 'requirements.txt',
           'examples/saffron-hook.json', 'examples/saffron-hook.md', 'docs/site-kit.md')


def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def source_map(root):
    files = [*city.site_sources(root), *(root/name for name in SUPPORT)]
    result = {}
    for path in files:
        if path.resolve() != path.absolute():
            raise ValueError(f'Linked source {path}')
        result[path.relative_to(root).as_posix()] = digest(path)
    return result


def inventory(folder, exclude_work=False):
    """Hash actual members. Never follow a symlink supplied in a handoff."""
    result = {}
    for base, dirs, names in os.walk(folder, onerror=raise_error):
        here = Path(base)
        for name in dirs + names:
            if (here/name).is_symlink():
                raise ValueError(f'Linked input {here/name}')
        if exclude_work and here == folder and 'work' in dirs:
            dirs.remove('work')
        for name in names:
            path = here/name
            if not path.is_file():
                raise ValueError(f'Unexpected input {path}')
            result[path.relative_to(folder).as_posix()] = digest(path)
    return result


def raise_error(error):
    raise error


def require_match(expected, actual):
    if expected != actual:
        changed = sorted(k for k in set(expected) | set(actual) if expected.get(k) != actual.get(k))
        raise ValueError('Missing, added or changed files '+', '.join(changed[:8]))


def write(path, data):
    with path.open('x', encoding='utf8') as stream:
        json.dump(data, stream, indent=2, sort_keys=True)
        stream.write('\n')


def pack(path, *, example=False):
    manifest = source_map(city.ROOT)
    path.mkdir(parents=True)
    for name in manifest:
        target = path/'kit'/name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(city.ROOT/name, target)
    for folder in city.FOLDERS:
        if not folder.startswith('cities/'):
            (path/'kit'/folder).mkdir(parents=True, exist_ok=True)
    require_match(manifest, inventory(path/'kit'))
    write(path/'sources.json', dict(schema=1, example=example, files=manifest))


def proof(path):
    """Check bindings between the named example and the recorded measurements."""
    def load(name):
        return json.loads((path/name).read_bytes())

    site = load('site/survey/site.json')
    rooms = load('site/rooms/index.json')
    routes = load('site/rooms/Review/roomcheck/index.json')['rooms']
    occupied = load('site/rooms/Review/occupied.json')
    clearance = load('site/Review/clearance.json')
    turn = site['turns']['DyePass']
    if not (turn['passage'] and 'return1' in rooms[turn['owner']]['checks']
            and len(rooms) == len(site['houses']) == 4
            and site['sourceSHA256'] == digest(path/'kit/examples/saffron-hook.json')
            and site['reference']['archiveSHA256'] == digest(path/'source/files.sha256')
            and site['fabrication']['profile'] == 'game'
            and site['fabrication']['materialIndexSHA256'] == digest(path/'kit/kits/materials/scales.json')):
        raise ValueError('Different layout, reference or profile')
    names = ('city.json', 'city0.bin', 'city1.bin')
    require_match(site['geometrySHA256'], {n:digest(path/'site/atlas'/n) for n in names})
    for mode in ('collision', 'render'):
        report = load(f'site/Review/{mode}.json')
        if not (report['ok'] and report['corridors']['DyePass']['continuous']):
            raise ValueError('Passage failed '+mode)
    for host, room in rooms.items():
        key = room['shell']
        if key != Path(key).name or key in ('', '..'):
            raise ValueError('Invalid room name')
        bound = (room, site['houses'][host]['interior'], routes[key], occupied[key], clearance[key])
        revision = hashlib.sha256()
        for name in names:
            with (path/'site/rooms'/key/'atlas'/name).open('rb') as stream:
                for chunk in iter(lambda:stream.read(1<<20), b''):
                    revision.update(chunk)
        if not (all(row['revision'] == revision.hexdigest() for row in bound)
                and room['slot'] == site['houses'][host]['loadSlot']
                and routes[key]['ok'] and occupied[key]['clear'] and not room['enclosure']['escaped']
                and clearance[key]['status'] == 'clear' and clearance[key]['root'] == 'rooms'):
            raise ValueError('Unverified room '+host)
    return dict(name=site['name'], placements=site['placements'], triangles=site['triangles'],
                rooms=len(rooms), owner=turn['owner'], stations=sum(r['stations'] for r in routes.values()),
                pending=sum(not item['accepted'] for item in load('site/Review/pending.json')))


def verify(path, current=False):
    for name in ('kit', 'sources.json', 'site', 'controls', 'source', 'result.json'):
        if (path/name).is_symlink():
            raise ValueError('Linked package member '+name)
    record = json.loads((path/'sources.json').read_bytes())
    if record.get('schema') != 1 or type(record.get('example')) is not bool:
        raise ValueError('Unknown source receipt')
    manifest = record['files']
    require_match(manifest, inventory(path/'kit', exclude_work=True))
    if current:
        require_match(source_map(city.ROOT), manifest)
    if record['example']:
        receipt = json.loads((path/'result.json').read_bytes())
        require_match(receipt['outputs'], outputs(path))
        if digest(path/'sources.json') != receipt['sourcesSHA256'] or receipt['site'] != proof(path):
            raise ValueError('The measurements belong to another build')
        return receipt['site']
    return {'sources': len(manifest)}


def outputs(path):
    return {part+'/'+name:sha for part in ('controls','site','source')
            for name,sha in inventory(path/part).items()}


def demo(path):
    pack(path, example=True)
    tools = path/'kit/tools'
    controls = path/'controls'
    controls.mkdir()
    def run(script, *args):
        env = dict(os.environ, KIT_PROFILE='game', KIT_LEAFCARDS='0', SURFACE_DETAIL='assembly',
                   OPENBLAS_NUM_THREADS='1', OMP_NUM_THREADS='1', PYTHONDONTWRITEBYTECODE='1')
        subprocess.run([sys.executable, '-B', tools/script, *args], cwd=controls, env=env, check=True)
    run('saffron_map.py')
    run('reference.py', '--input', 'references.json', '--output', path/'source')
    run('reference.py', '--verify', path/'source')
    run('city.py', 'new-site', '--input', path/'kit/examples/saffron-hook.json',
        '--reference', path/'source', '--output', path/'site', '--walk', '--interiors')
    write(path/'result.json', dict(sourcesSHA256=digest(path/'sources.json'),site=proof(path),
                                  outputs=outputs(path)))


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('operation', choices=('pack','demo','verify'))
    cli.add_argument('folder', type=Path)
    cli.add_argument('--current', action='store_true', help='also compare against the running source kit')
    args = cli.parse_args()
    path = args.folder.resolve()
    if args.operation == 'pack':
        pack(path)
    elif args.operation == 'demo':
        demo(path)
    print(json.dumps(verify(path, args.current or args.operation != 'verify')))


if __name__ == '__main__':
    main()
