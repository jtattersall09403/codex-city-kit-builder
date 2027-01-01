"""Your own pictures, gone over square by square for what is wrong in them: docs/studies.md, "Look closely at your own".

The study says how rich a thing should be (tools/closeup.py), from one eye. This says whether all the rest is as well made. A fresh reader (a subagent
that built nothing) does it in every round.

  1  python tools/ownlook.py cut DIR RENDER [MORE RENDERS...]
        DIR/whole-1.jpg..   each render whole
        DIR/own-1-1.jpg..   its 4 by 3 squares, enlarged, four to a sheet, named 1 A1 to 1 C4
        DIR/own.json        a row for each square, to be filled
     Open every sheet. In each row write
        "shows"   what is there, as a stranger sees it
        "wrong"   a list of what a player who walks by would see is wrong, [] when there is nothing. Ask of every thing in the square:
                  does it float, sink, lean on nothing or pass through another? Is it plain, blocky, square-ended, flat as card? Is the surface
                  smooth, stretched, repeated, or of the wrong stuff or scale? Is cloth, thatch, rope, root or leaf stiff, thin or stuck on? Do joints
                  meet? Is an edge cut like paper? Is it empty where people would have things? Does it make sense: could it be used, reached, opened?
        "small"   a list of lesser things, seen only by looking for them: work for later, and they stop nothing
     When the squares are done, open the study of the scene or room (STUDIES.json names it) and give each render, in "levels",
        "score"   its quality and detail as a per cent of the study's, 0 to 100, by the rules of tools/closeup.py: likeness is not scored, nor sky,
                  haze, light, water, far plants and the game's own things. 95 is the bar
        "says"    what it is short in, or why it is level
  2  python tools/ownlook.py keep DIR STUDIES.json NAME "WHY THESE ARE ENOUGH"
        saves it as own/<NAME>.json beside the list, for the scene or room NAME, and prints what is short. Exit 1 while anything is. The last words
        are the builder's: how these pictures between them show, large, everything that was built there.

After a cure, draw again and `cut` into the same DIR, the renders in the same order. A square that looks as it did keeps its row and is not on a sheet
again; only what changed is looked at. So a round after the first is small.
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from closeup import BAR, SQUARES, WIDE, _sheets, sha, square, write           # noqa: E402

SAME = 6                                                                      # of 255: how far a patch of a square may move before it is looked at again


def _same(a, b):
    """No patch of the square changed: compared small, so that the grain of a fresh drawing does not count."""
    from PIL import Image, ImageChops
    q = [x.convert('RGB').resize((64, 36), Image.BOX) for x in (a, b)]
    return max(hi for _, hi in ImageChops.difference(*q).getextrema()) <= SAME


def cut(d, renders):
    from PIL import Image
    d = Path(d); d.mkdir(parents=True, exist_ok=True); made = []; rows = []; levels = []; p = d/'own.json'
    F = json.loads(p.read_text(encoding='utf-8')) if p.exists() else {}; had = {(r['render'], r['square']): r for r in F.get('squares', [])}; L = F.get('levels', [])
    for q in [*d.glob('whole-*.jpg'), *d.glob('own-*.jpg')]: q.unlink()
    for i, r in enumerate(renders, 1):
        im = Image.open(r).convert('RGB'); seen = d/f'seen-{i}.png'; look = []
        if im.width < WIDE: raise SystemExit(f'{r}: draw it again at least {WIDE} pixels wide, better 2560')
        im = im.resize((1600, round(1600*im.height/im.width)), Image.LANCZOS) if im.width < 1600 else im
        then = Image.open(seen) if seen.exists() and (i, 'A1') in had else None; then = then if then and then.size == im.size else None
        for k in SQUARES:
            old = had.get((i, k)); ok = then and old and not owed_row(old) and _same(square(im, k), square(then, k))
            rows.append(old if ok else dict(render=i, square=k, shows='', wrong='not looked at yet', small=[]))
            if not ok: look.append((f'{i} {k}', square(im, k)))
        levels.append(L[i-1] if not look and i <= len(L) else dict(render=i, score='', says=''))
        im.save(seen)
        if look: im.resize((1600, round(1600*im.height/im.width)), Image.LANCZOS).save(d/f'whole-{i}.jpg', quality=90); made += [d/f'whole-{i}.jpg', *_sheets(d, f'own-{i}', look, 2)]
    write(p, dict(renders=[str(Path(r).resolve()) for r in renders], renders_sha=[sha(r) for r in renders], levels=levels, squares=rows))
    return made


def owed_row(r):
    n = f"{r.get('render')} {r.get('square')}"; out = [] if len(str(r.get('shows', ''))) >= 8 else [f'{n}: what is there?']
    return out+[f'{n}: "{k}" is a list, each thing in words; [] when there is none' for k in ('wrong', 'small') if not (isinstance(r.get(k), list) and all(isinstance(w, str) and len(w) > 7 for w in r[k]))]


def owed(f):
    """What the look still lacks."""
    n = len(f['renders_sha']); want = [(i, k) for i in range(1, n+1) for k in SQUARES]
    out = [] if want and [(r.get('render'), r.get('square')) for r in f['squares']] == want else ['the form has a row for each square of each render, once']
    for r in f['squares']: out += owed_row(r)
    L = f.get('levels') or []
    if len(L) != n: out.append('"levels" has a row for each render, once')
    for v in L:
        s = v.get('score')
        if isinstance(s, bool) or not isinstance(s, (int, float)) or not 0 <= s <= 100 or len(str(v.get('says', ''))) < 12: out.append(f"render {v.get('render')}: a score from 0 to 100 beside the study, and why")
    return out


def wrong(f):
    return [f"{r['render']} {r['square']}: {w}" for r in f['squares'] for w in r['wrong']]+[f"render {v['render']} at {v['score']:g} of its study: {v['says']}" for v in f['levels'] if v['score'] < BAR]


def keep(d, table, name, enough):
    f = json.loads((Path(d)/'own.json').read_text(encoding='utf-8')); bad = owed(f)
    if len(enough) < 20: bad.append('say how these pictures between them show, large, everything that was built there')
    if bad: raise SystemExit('\n'.join(bad))
    if f['renders_sha'] != [sha(r) for r in f['renders']]: raise SystemExit('a picture has changed since `cut`: cut it again')
    o = Path(table).parent/'own'; o.mkdir(exist_ok=True); f['renders'] = [Path(r).name for r in f['renders']]; f['enough'] = enough; write(o/f'{name}.json', f)
    return wrong(f)


def faults(name, folder, row):
    """Why the scene or room `name` is not done by its own look. `row`: its row of studies.json, whose reading must be of pictures looked at here."""
    p = Path(folder)/'own'/f'{name}.json'
    if not p.is_file(): return ['its own pictures were never gone over square by square (python tools/ownlook.py)']
    f = json.loads(p.read_text(encoding='utf-8')); out = owed(f)
    if out: return out
    c = Path(folder)/str(row.get('close') or 'none')
    if c.is_file() and len(row['of']) == 1 and set(json.loads(c.read_text(encoding='utf-8'))['renders_sha'])-set(f['renders_sha']): out.append('the picture read against the study is not among those gone over: look at it too')
    return out+['in our own picture, '+w for w in wrong(f)]


if __name__ == '__main__':
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('do', choices=('cut', 'keep')); a.add_argument('dir'); a.add_argument('rest', nargs='+'); a = a.parse_args()
    if a.do == 'cut': print(*(cut(a.dir, a.rest) or ['nothing has changed: no square to look at']), Path(a.dir)/'own.json', sep='\n')
    else: w = keep(a.dir, *a.rest); print('\n'.join(w) or 'nothing wrong in any square, and every picture at the bar'); sys.exit(bool(w))
