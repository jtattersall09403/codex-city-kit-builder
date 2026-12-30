"""The size of any piece the game holds: python kits/core/furnish/measures.py WORD... [--kind K] [--most N]

Every word must be in the name. Sizes in metres, width x depth x height; `under` is how far the model goes below its own zero.
kinds: fixed furniture container plant door light weapon armour book loose ingredient "food or potion". The ids are what a goods
row's `items` takes for a loose thing (kinds weapon, armour, book, loose, ingredient, food or potion). Names and sizes only are
here: no game file may enter this repository. Written by skyrim-argonia (tools/places/placing/measures.py)."""
import argparse
import json
from pathlib import Path


def find(words=(), kind=None):
    for line in Path(__file__).with_name('measures.jsonl').read_text().splitlines():
        r = json.loads(line)
        if (not kind or r['kind'] == kind) and all(w.lower() in r['name'] for w in words):
            yield r


if __name__ == '__main__':
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('word', nargs='*'); a.add_argument('--kind'); a.add_argument('--most', type=int, default=40)
    a = a.parse_args(); got = list(find(a.word, a.kind))
    for r in got[:a.most]:
        x, y, z = (h - l for l, h in zip(r['lo'], r['hi']))
        print(f"{r['id']:44}{r['name'][:38]:40}{r['kind']:15}{x:5.2f} x {y:5.2f} x {z:5.2f}  under {-min(0, r['lo'][2]):.2f}{'  (record only)' if r.get('by') else ''}")
    if len(got) > a.most: print(f'{len(got) - a.most} more: add a word, a --kind or --most')
