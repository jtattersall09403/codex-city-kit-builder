"""Every room walked in its own collision, from the committed records: from each door to every check, with kits/core/furnish's walker. About 25 s.

    python walk.py [Cell...]          prints what cannot be reached
    python walk.py --used [Cell...]   with all the furniture standing: whether someone who comes in can walk to where each bed and seat is got onto
                                      and each table, chest and work place is used, and stands there on the floor the thing stands on
"""
import os
os.environ.setdefault('OMP_NUM_THREADS', '1'); os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')      # four workers, one thread each
import json, sys
from multiprocessing import Pool
from pathlib import Path
ROOMS = Path(__file__).resolve().parents[1]/'rooms'; sys.path.insert(0, str(Path(__file__).resolve().parents[3]/'kits/core'))
from furnish.check import read_solids
from furnish.reach import Used, near, volume, walk


def job(k):
    rec = json.loads((ROOMS/f'{k}.json').read_text()); s = read_solids(ROOMS/f'solids/{k}.json'); V, lo = volume(s); lab = walk(V)
    home = set.intersection(*(near(lab, lo, d['arrival'][:3], .4) for d in rec['doors'])); lost = [n for n, p in rec['checks'].items() if not near(lab, lo, p, .45) & home] if home else ['no way in']
    return k, len(rec['checks']), lost


def used(k):
    """(room, how many asked for, [(thing, piece, what shuts it out)])."""
    from furnish.put import Thing, table
    rec = json.loads((ROOMS/f'{k}.json').read_text()); f = json.loads((ROOMS/f'furnish/{k}.json').read_text()); P = table()['pieces']; T = [Thing(r, P[r['piece']], r['pose'], r['put'].get('on')) for r in f['things'] if 'pose' in r and 'piece' in r]
    u = Used(rec, read_solids(ROOMS/f'solids/{k}.json')); bad, by = u.culprit(T); return k, len(u.asked(T)), [(i, next(t.row['piece'] for t in T if t.row['id'] == i), 'cannot be walked to: '+by) for i in bad]


def main(want=()):
    with Pool(4) as p: R = p.map(job, want or sorted(p.stem for p in ROOMS.glob('*.json')), chunksize=1)
    for k, n, lost in R:
        if lost: print(k, 'lost', lost[:8])
    print(len(R), 'interiors', sum(r[1] for r in R), 'checks', sum(len(r[2]) for r in R), 'lost'); return R


def main_used(want=()):
    with Pool(4) as p: R = p.map(used, want or sorted(p.stem for p in ROOMS.glob('*.json')), chunksize=1)
    for k, n, bad in R:
        for b in bad: print(k, *b)
    print(len(R), 'interiors', sum(r[1] for r in R), 'beds, seats and work places', sum(len(r[2]) for r in R), 'not reached'); return R


if __name__ == '__main__' and '--used' in sys.argv: sys.exit(any(r[2] for r in main_used([a for a in sys.argv[1:] if a != '--used'])))
if __name__ == '__main__': sys.exit(any(r[2] for r in main(sys.argv[1:])))
