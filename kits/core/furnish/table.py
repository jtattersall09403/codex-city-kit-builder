"""Look a piece up in table.json: python kits/core/furnish/table.py [WORD] [--culture C] [--kind K] [--wealth 1..4] [--wide METRES]

A piece with no culture suits anyone; `suits` says whose taste it is. --wide leaves out what is longer than that."""
import argparse
import json
from pathlib import Path


def find(word='', culture=None, kind=None, wealth=None, wide=None):
    for w, r in json.loads((Path(__file__).with_name('table.json')).read_text())['pieces'].items():
        said = f"{w} {r['suits']} {r.get('culture', '')}".lower()
        if (word.lower() in said and (not culture or r.get('culture', culture) == culture) and (not kind or r['kind'] == kind)
                and (not wealth or r.get('wealth', [1, 4])[0] <= wealth <= r.get('wealth', [1, 4])[1]) and (not wide or max(r['size'][:2]) <= wide)):
            yield w, r


if __name__ == '__main__':
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument('word', nargs='?', default='')
    for k, t in dict(culture=str, kind=str, wealth=int, wide=float).items():
        a.add_argument(f'--{k}', type=t)
    for w, r in find(**vars(a.parse_args())):
        x, y, z = r['size']
        print(f"{w:22}{r['kind']:10}{x:5.2f} x {y:4.2f} x {z:4.2f}  " + (f"wealth {r['wealth'][0]}-{r['wealth'][1]}  " if 'wealth' in r else '') + r['suits'])
