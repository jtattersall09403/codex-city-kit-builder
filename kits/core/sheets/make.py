"""python -m sheets.make OUT [name...]   Paint every sheet, one process each; a sheet whose code did not change is left alone."""
import hashlib, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from . import field, stone, trim

ALL = {**stone.SHEETS, **trim.SHEETS}
HERE = Path(__file__).parent


def mark(name):
    files = ('field.py', 'stone.py') + (('wood.py',) if name == 'timber' else ()) + (('trim.py',) if name in trim.SHEETS else ())
    return hashlib.sha256(b''.join((HERE / f).read_bytes() for f in files)).hexdigest()


def one(args):
    out, name = args
    r = ALL[name]()
    field.save(out, name, *r[:4], alpha=r[4] if len(r) > 4 else None)
    (Path(out) / f'{name}.key').write_text(mark(name))
    return name


def main(out, names=()):
    out = Path(out)
    todo = [(str(out), n) for n in (names or ALL) if names or not (out / f'{n}.key').exists() or (out / f'{n}.key').read_text() != mark(n)]
    with ProcessPoolExecutor(4) as p:
        for n in p.map(one, todo):
            print('painted', n, flush=True)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2:])
