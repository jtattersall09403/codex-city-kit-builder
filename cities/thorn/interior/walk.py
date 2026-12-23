"""Every room walked in its own collision, from the committed records: from each door to every check, with kits/core/furnish's walker. About 25 s.

    python walk.py [Cell...]          prints what cannot be reached, and what an empty room would already get wrong in the furnishing check
"""
import json, sys
from multiprocessing import Pool
from pathlib import Path
ROOMS = Path(__file__).resolve().parents[1]/'rooms'; sys.path.insert(0, str(Path(__file__).resolve().parents[3]/'kits/core'))
from furnish.check import check, near, read_solids, volume, walk
WAITS = ('no thing serves', 'no bed fills')          # what only furniture can cure


def job(k):
    rec = json.loads((ROOMS/f'{k}.json').read_text()); s = read_solids(ROOMS/f'solids/{k}.json'); V, lo = volume(s); lab = walk(V)
    home = set.intersection(*(near(lab, lo, d['arrival'][:3], .4) for d in rec['doors'])); lost = [n for n, p in rec['checks'].items() if not near(lab, lo, p, .45) & home] if home else ['no way in']
    return k, len(rec['checks']), lost, [f for f in check(rec, dict(things=[]), s)[0] if not any(w in f[1] for w in WAITS)]


def main(want=()):
    with Pool(4) as p: R = p.map(job, want or sorted(p.stem for p in ROOMS.glob('*.json')), chunksize=1)
    for k, n, lost, F in R:
        if lost or F: print(k, 'lost', lost[:8], 'faults', F[:6])
    print(len(R), 'interiors', sum(r[1] for r in R), 'checks', sum(len(r[2]) for r in R), 'lost', sum(len(r[3]) for r in R), 'faults'); return R


if __name__ == '__main__': sys.exit(any(r[2] or r[3] for r in main(sys.argv[1:])))
