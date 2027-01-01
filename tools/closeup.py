"""A render held against its study, whole and then square by square: docs/studies.md, "Hold your render against it".

The reader (a fresh subagent, never the builder) does all of this and nobody else writes a verdict.

  1  python tools/closeup.py cut DIR STUDY RENDER [MORE RENDERS...]     (where STUDY's list has a row for it, its "leave" goes into the form)
        DIR/whole.jpg     the study and the first render, side by side
        DIR/study-1.jpg.. the study cut in 4 by 3 squares, enlarged, four to a sheet, named A1 to C4
        DIR/render-1.jpg..each render with a ruler of tenths along its edges
        DIR/form.json     a row for each square, to be filled
     Read the whole first. Then for each square of the study write in the form
        "shows"   what is in it: the thing, and the fine detail it has
        "ours"    [left, top, right, bottom] in tenths of the render (0 to 10): where OUR picture shows the thing that this is meant to be.
                  It is seldom the same corner of the picture: find the thing. "render": 2 when it is in the second one.
                  null when ours has no such thing: then its score is 0, or null when the thing is one of those that are not counted.
                  A square that holds several things: take what was BUILT in it, the largest, and judge only that. A tree, roots or ferns
                  count only where they grow on or break what is built; a free-standing tree or bush is the game's own and is not counted.
  2  python tools/closeup.py pair DIR
        DIR/pair-1.jpg..  each square of the study beside the place in ours that you gave it, both enlarged
     Look at each pair and write in the form
        "there"   what OUR crop shows. Is it the same thing as in "shows"? A tree beside an arch is no pair: move "ours", and `pair` again.
        "says"    which of the two is richer, and in what: form, depth, edges, material, wear, growth, fullness
        "score"   the quality and detail of ours as a per cent of the study's, 0 to 100. LIKENESS IS NOT SCORED: another shape, colour,
                  arrangement or design that is as well made and as rich is 100. The study is a generated picture, not the plan.
                  null = not counted, with the reason in "says": only sky, haze, light, water or far plants; a plain stand-in for one of
                  the game's own things; something odd or impossible in the study; a thing that the builder's notes leave out on purpose.
     and "whole": {"says", "score"} for the two whole pictures, in the same way.
  3  python tools/closeup.py keep DIR STUDIES.json NAME...
        saves the form beside the list as close/<study>.json and the side by side picture, and writes the verdict into the row of the scenes
        or rooms NAME: "equal" when the whole and the mean of the counted squares are both 95 or more. The squares under 95 are listed,
        poorest first: that is the order of work.

After a cure: `cut` again with the new render into the same DIR. What the squares show and where they are is taken over; look at every pair
again, and move a box when the thing has moved. Draw renders 2560 pixels wide. A square whose place in ours is under 250 pixels wide needs a closer
render: give it as one more. A reader who cannot draw judges what can be seen and names those squares in the return; the builder draws them."""
import argparse
import hashlib
import json
import os
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SQUARES = [r+str(c) for r in 'ABC' for c in (1, 2, 3, 4)]
WIDE = 1600
BAR = 95


def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def form(d): return json.loads((Path(d)/'form.json').read_text(encoding='utf-8'))
def write(p, x): Path(p).write_text(json.dumps(x, indent=1, ensure_ascii=False)+'\n', encoding='utf-8')


def _fit(im, w, h):
    from PIL import Image, ImageOps
    c = Image.new('RGB', (w, h), (24, 24, 24)); q = ImageOps.contain(im, (w, h), Image.LANCZOS); c.paste(q, ((w-q.width)//2, (h-q.height)//2)); return c


def _sheets(d, name, tiles, across):
    """[(label, picture)] in sheets of two rows; every one 800 by 450."""
    from PIL import Image, ImageDraw, ImageFont
    try: font = ImageFont.load_default(size=26)
    except TypeError: font = ImageFont.load_default()
    for p in d.glob(f'{name}-*.jpg'): p.unlink()
    n = across*2; out = []
    for k in range(0, len(tiles), n):
        s = Image.new('RGB', (across*808, 2*458))
        for i, (t, im) in enumerate(tiles[k:k+n]):
            x, y = i % across*808, i//across*458; s.paste(_fit(im, 800, 450), (x, y)); ImageDraw.Draw(s).text((x+8, y+4), t, font=font, fill='white', stroke_width=3, stroke_fill='black')
        out.append(d/f'{name}-{k//n+1}.jpg'); s.save(out[-1], quality=90)
    return out


def square(im, k, lap=.05):
    r, c = 'ABC'.index(k[0]), int(k[1])-1; w, h = im.size
    return im.crop((round(max(0, (c-lap)/4)*w), round(max(0, (r-lap)/3)*h), round(min(1, (c+1+lap)/4)*w), round(min(1, (r+1+lap)/3)*h)))


def cut(d, study, renders):
    from PIL import Image, ImageDraw
    d = Path(d); d.mkdir(parents=True, exist_ok=True); old = {r['square']: r for r in form(d)['squares']} if (d/'form.json').exists() else {}
    if old and form(d)['study_sha'] != sha(study): old = {}
    S = Image.open(study).convert('RGB'); R = [Image.open(r).convert('RGB') for r in renders]
    if min(im.width for im in R) < WIDE: raise SystemExit(f'draw it again at least {WIDE} pixels wide, better 2560: a square of a smaller picture shows no fine detail')
    whole = Image.new('RGB', (2*1208, round(1200*S.height/S.width))); whole.paste(S.resize((1200, whole.height), Image.LANCZOS)); whole.paste(_fit(R[0], 1200, whole.height), (1216, 0)); whole.save(d/'whole.jpg', quality=90)
    made = [d/'whole.jpg', *_sheets(d, 'study', [(k, square(S, k)) for k in SQUARES], 2)]
    for i, im in enumerate(R):
        q = im.resize((1600, round(1600*im.height/im.width)), Image.LANCZOS); g = ImageDraw.Draw(q)
        for t in range(1, 10):
            for x, y, e in ((160*t, 0, (160*t, 22)), (160*t, q.height-22, (160*t, q.height)), (0, q.height*t//10, (22, q.height*t//10)), (1578, q.height*t//10, (1600, q.height*t//10))): g.line(((x, y), e), fill='white', width=4)
            g.text((160*t+5, 2), str(t), fill='white', stroke_width=2, stroke_fill='black'); g.text((26, q.height*t//10-7), str(t), fill='white', stroke_width=2, stroke_fill='black')
        q.save(d/f'render-{i+1}.jpg', quality=90); made.append(d/f'render-{i+1}.jpg')
    t = Path(study).parent/'studies.json'; leave = [r.get('leave', '') for r in json.loads(t.read_text(encoding='utf-8')) if r.get('picture') == Path(study).name] if t.exists() else []
    write(d/'form.json', dict(leave=' '.join(leave), study=str(Path(study).resolve()), study_sha=sha(study), renders=[str(Path(r).resolve()) for r in renders], renders_sha=[sha(r) for r in renders], whole=dict(says='', score=''),
                              squares=[dict(square=k, shows=old.get(k, {}).get('shows', ''), ours=old.get(k, {}).get('ours', 'not looked for yet'), render=min(old.get(k, {}).get('render', 1), len(R)), there='', says='', score='') for k in SQUARES]))
    return made


def looked(f):
    """What the first look still owes."""
    out = [] if [r.get('square') for r in f['squares']] == SQUARES else ['the form has a row for each square, A1 to C4, once']
    for r in f['squares']:
        k, b = r.get('square'), r.get('ours')
        if len(str(r.get('shows', ''))) < 8: out.append(f'{k}: what does the study show there?')
        if b is None: continue
        if not (isinstance(b, list) and len(b) == 4 and all(isinstance(v, (int, float)) and 0 <= v <= 10 for v in b) and b[0] < b[2] and b[1] < b[3]): out.append(f'{k}: where in ours is it? [left, top, right, bottom] in tenths, or null')
        if not 1 <= r.get('render', 1) <= len(f['renders']): out.append(f'{k}: there is no render {r.get("render")}')
    return out


def pair(d):
    from PIL import Image
    d = Path(d); f = form(d); bad = looked(f)
    if bad: raise SystemExit('\n'.join(bad))
    S = Image.open(f['study']).convert('RGB'); R = [Image.open(r).convert('RGB') for r in f['renders']]; T = []; small = []
    for r in f['squares']:
        T.append((r['square']+' study', square(S, r['square'])))
        if r['ours'] is None: T.append((r['square']+' ours has none', Image.new('RGB', (800, 450), (60, 20, 20)))); continue
        im = R[r.get('render', 1)-1]; a, t, b, u = r['ours']; q = im.crop((round(a/10*im.width), round(t/10*im.height), round(b/10*im.width), round(u/10*im.height))); T.append((r['square']+' ours', q))
        if q.width < 250: small.append(f"{r['square']}: only {q.width} pixels wide in ours; draw it closer and give that render as one more")
    return _sheets(d, 'pair', T, 2), small


def score(r):
    """A form of the first hours (30 December 2026, before 19:00) has words for its verdicts."""
    return r['score'] if 'score' in r else {'equal': 100, 'short': 80, 'not counted': None}.get(r.get('verdict'), '')


def judged(f):
    """What the reading still owes, and what is short of the bar, poorest first."""
    owed, low, n = looked(f), [], []
    for k, r in [('the whole', f['whole'])]+[(r['square'], r) for r in f['squares']]:
        v = score(r); num = isinstance(v, (int, float)) and not isinstance(v, bool) and 0 <= v <= 100
        if not num and (v is not None or k == 'the whole'): owed.append(f'{k}: a score from 0 to 100'+('' if k == 'the whole' else ', or null when it is not counted'))
        elif len(str(r.get('says', ''))) < 12: owed.append(f'{k}: say which is richer and in what, or why it is not counted')
        elif num and k != 'the whole' and r['ours'] is not None and 'score' in r and len(str(r.get('there', ''))) < 4: owed.append(f'{k}: what does our crop show? It must be the same thing')
        elif num:
            if k != 'the whole': n.append(v)
            if v < BAR: low.append((v, f"{k} at {v:g}: {r['says']}"))
    if not n and not owed: owed.append('no square is counted: the study shows nothing of what is built; make another')
    if owed: return owed, []
    return [], [t for _, t in sorted(low)] if score(f['whole']) < BAR or sum(n)/len(n) < BAR else []


def keep(d, table, names):
    """Several readers end at once: each waits for the list in turn."""
    import fcntl
    with open(Path(table).resolve().parent/'.keep.lock', 'w') as l: fcntl.flock(l, fcntl.LOCK_EX); short = _keep(d, table, names); import scores; scores.told(table); return short          # the kit's row in the register says its latest score


def _keep(d, table, names):
    d, table = Path(d), Path(table); f = form(d); owed, short = judged(f)
    if owed: raise SystemExit('\n'.join(owed))
    if f['study_sha'] != sha(f['study']) or f['renders_sha'] != [sha(r) for r in f['renders']]: raise SystemExit('a picture has changed since `cut`: cut it again')
    rows = json.loads(table.read_text(encoding='utf-8')); mine = [r for r in rows if set(r['of']) & set(names)]
    own = [r for r in mine if r.get('picture') == Path(f['study']).name]; twice = own and len(mine) > len(own)          # two studies of one scene or room: each keeps its own row and its own files
    if twice: mine = own
    if not mine or set(names)-{o for r in mine for o in r['of']}: raise SystemExit(f"{table} has no row for {', '.join(names)}")
    stem = Path(mine[0].get('picture') or names[0]).stem if len(names) != 1 or twice else names[0]; c = table.parent/'close'; c.mkdir(exist_ok=True)
    f.pop('study'); f['renders'] = [Path(r).name for r in f['renders']]
    for r in mine:
        shutil.copy(d/'whole.jpg', c/f'{stem}.jpg'); r['against'] = os.path.relpath((c/f'{stem}.jpg').resolve(), ROOT); r['close'] = f'close/{stem}.json'
        r['verdict'] = 'short' if short else 'equal'; r['says'] = ' '.join(short) or f['whole']['says']
    f['whole_sha'] = sha(c/f'{stem}.jpg'); write(c/f'{stem}.json', f); write(table, rows); return short


def faults(row, folder, root=ROOT):
    """Why a row of studies.json may not say `equal` yet."""
    p = Path(folder)/str(row.get('close') or 'none')
    if not p.is_file(): return ['never held against its study square by square by a fresh reader (python tools/closeup.py)']
    f = json.loads(p.read_text(encoding='utf-8')); owed, short = judged(f); a = Path(root)/str(row.get('against'))
    if not a.is_file() or sha(a) != f.get('whole_sha'): owed.append('the picture beside its study is not the one that was read')
    s = Path(folder)/str(row.get('picture'))
    if row.get('picture') and s.is_file() and sha(s) != f['study_sha']: owed.append('the study is not the one that was read')
    return owed+short


if __name__ == '__main__':
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('do', choices=('cut', 'pair', 'keep')); a.add_argument('dir'); a.add_argument('rest', nargs='*'); a = a.parse_args()
    if a.do == 'cut': print(*cut(a.dir, a.rest[0], a.rest[1:]), Path(a.dir)/'form.json', sep='\n')
    elif a.do == 'pair': m, small = pair(a.dir); print(*m, *small, sep='\n')
    else: s = keep(a.dir, a.rest[0], a.rest[1:]); print('\n'.join(s) or f'equal: {BAR} per cent or more of its quality and detail, whole and by its squares'); sys.exit(bool(s))
