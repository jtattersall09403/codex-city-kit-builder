"""Your own pictures, gone over square by square for what is wrong in them: docs/studies.md, "Look closely at your own".

The study says how rich a thing should be (tools/closeup.py). This says whether ours is well made, wherever the study shows nothing of it. A fresh reader
(a subagent that built nothing) does it in every round, for every view of a scene or room.

  1  python tools/ownlook.py cut DIR RENDER [MORE RENDERS...]
        DIR/whole-1.jpg..   each render whole
        DIR/own-1-1.jpg..   each render cut in 4 by 3 squares, enlarged, four to a sheet, named 1 A1 to 1 C4
        DIR/own.json        a row for each square, to be filled
     Open every sheet. In each row write
        "shows"   what is there, as a stranger sees it
        "wrong"   a list of what a player would see is wrong, [] when there is nothing. Ask of every thing in the square:
                  does it float, sink, lean on nothing or pass through another? Is it plain, blocky, square-ended, flat as card? Is the surface
                  smooth, stretched, repeated, or of the wrong stuff or scale? Is cloth, thatch, rope, root or leaf stiff, thin or stuck on? Do joints
                  meet? Is an edge cut like paper? Is it empty where people would have things? Does it make sense: could it be used, reached, opened?
        "small"   a list of lesser things, seen only by looking for them: they are work for later and stop nothing
  2  python tools/ownlook.py keep DIR STUDIES.json NAME
        saves it as own/<NAME>.json beside the list, for the scene or room NAME, and prints what is wrong. Exit 1 while anything is.

After a cure, draw again and begin at `cut`: a picture that has changed is looked at afresh, all of it, since a cure may break its neighbour.
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from closeup import SQUARES, WIDE, _sheets, sha, square, write                # noqa: E402


def cut(d, renders):
    from PIL import Image
    d = Path(d); d.mkdir(parents=True, exist_ok=True); made = []; rows = []
    for p in [*d.glob('whole-*.jpg'), *d.glob('own-*.jpg')]: p.unlink()
    for i, r in enumerate(renders, 1):
        im = Image.open(r).convert('RGB')
        if im.width < WIDE: raise SystemExit(f'{r}: draw it again at least {WIDE} pixels wide, better 2560')
        im.resize((1600, round(1600*im.height/im.width)), Image.LANCZOS).save(d/f'whole-{i}.jpg', quality=90)
        made += [d/f'whole-{i}.jpg', *_sheets(d, f'own-{i}', [(f'{i} {k}', square(im, k)) for k in SQUARES], 2)]
        rows += [dict(render=i, square=k, shows='', wrong='not looked at yet', small=[]) for k in SQUARES]
    write(d/'own.json', dict(renders=[str(Path(r).resolve()) for r in renders], renders_sha=[sha(r) for r in renders], squares=rows))
    return made


def owed(f):
    """What the look still lacks."""
    want = [(i, k) for i in range(1, len(f['renders_sha'])+1) for k in SQUARES]
    out = [] if want and [(r.get('render'), r.get('square')) for r in f['squares']] == want else ['the form has a row for each square of each render, once']
    for r in f['squares']:
        n = f"{r.get('render')} {r.get('square')}"
        if len(str(r.get('shows', ''))) < 8: out.append(f'{n}: what is there?')
        for k in ('wrong', 'small'):
            if not (isinstance(r.get(k), list) and all(isinstance(w, str) and len(w) > 7 for w in r[k])): out.append(f'{n}: "{k}" is a list, each thing in words; [] when there is none')
    return out


def wrong(f): return [f"{r['render']} {r['square']}: {w}" for r in f['squares'] for w in r['wrong']]


def keep(d, table, name):
    f = json.loads((Path(d)/'own.json').read_text(encoding='utf-8')); bad = owed(f)
    if bad: raise SystemExit('\n'.join(bad))
    if f['renders_sha'] != [sha(r) for r in f['renders']]: raise SystemExit('a picture has changed since `cut`: cut it again')
    o = Path(table).parent/'own'; o.mkdir(exist_ok=True); f['renders'] = [Path(r).name for r in f['renders']]; write(o/f'{name}.json', f)
    return wrong(f)


def faults(name, folder, row, views=1):
    """Why the scene or room `name` is not done by its own look. `row`: its row of studies.json, whose reading must be of pictures looked at here."""
    p = Path(folder)/'own'/f'{name}.json'
    if not p.is_file(): return ['its own pictures were never gone over square by square (python tools/ownlook.py)']
    f = json.loads(p.read_text(encoding='utf-8')); out = owed(f)
    if out: return out
    c = Path(folder)/str(row.get('close') or 'none')
    if c.is_file() and len(row['of']) == 1 and set(json.loads(c.read_text(encoding='utf-8'))['renders_sha'])-set(f['renders_sha']): out.append('the picture read against the study is not among those gone over: look at it too')
    if len(f['renders_sha']) < views: out.append(f"it has {views} views, and {len(f['renders_sha'])} were gone over")
    return out+['wrong in our own picture, '+w for w in wrong(f)]


if __name__ == '__main__':
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('do', choices=('cut', 'keep')); a.add_argument('dir'); a.add_argument('rest', nargs='+'); a = a.parse_args()
    if a.do == 'cut': print(*cut(a.dir, a.rest), Path(a.dir)/'own.json', sep='\n')
    else: w = keep(a.dir, *a.rest); print('\n'.join(w) or 'nothing wrong in any square'); sys.exit(bool(w))
