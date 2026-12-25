"""Finished models whose goods would fall, given solids that carry them; nothing is drawn again and every drawn block stays.

    python kits/core/lite/goods_solids.py <folder of models> <folder to write to> [name or prefix ...] [--every] [--dry]

Without names it takes each piece whose name says goods lie on it (shelved.carries); a name or prefix takes a piece whatever it is
called. Only a changed model is written. It prints each one with its solids before and after, and at the end what still drops its goods (exit 1).
"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import nif, shelved


def one(a):
    f, to, dry = a
    try: T, B, H, kind = nif.seen(f)
    except RuntimeError as e: return f.stem, None, str(e)
    try:
        was = shelved.fallen(T, B, H)
        if not was: return f.stem, None, ''
        b, h = shelved.shelved(T, B, H); left = shelved.fallen(T, b, h)
    except ValueError as e: return f.stem, None, str(e)
    if not dry: nif.resolid([dict(path=f, to=to, solid=kind, boxes=b, hulls=h)])
    return f.stem, (len(B)+len(H), len(b)+len(h), len(was)), '; '.join(f'{z} m {at}' for z, at, *_ in left)


def main(argv):
    dry = '--dry' in argv; src, out, *names = [a for a in argv if not a.startswith('--')]; src, out = Path(src), Path(out); nif.writer()
    fs = [f for f in sorted(src.rglob('*.nif')) if '_lod' not in f.stem.lower() and (any(f.stem.startswith(n) for n in names) if names else shelved.carries(dict(path=f)))]
    done, before, after, bad = 0, 0, 0, []
    with ProcessPoolExecutor(2) as ex:
        for k, got, left in ex.map(one, [(f, out/f.relative_to(src), dry) for f in fs], chunksize=4):
            if got: done += 1; before += got[0]; after += got[1]; print(f'{k}: solids {got[0]} to {got[1]}, tops that dropped goods {got[2]}'+(f'; STILL: {left}' if left else ''), flush=True)
            if left: bad.append(k)
            if left and not got: print(f'{k}: {left}', flush=True)
    print(f'{len(fs)} pieces read, {done} changed, their solids {before} to {after}; {len(bad)} still wrong: {", ".join(bad[:30])}'); return 1 if bad else 0


if __name__ == '__main__': sys.exit(main(sys.argv[1:]))
