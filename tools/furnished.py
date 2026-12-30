"""A room or an outdoor space is built, furnished, dressed and given its loose things before the next one is begun.

    python tools/furnished.py check <city> [--ref R]     every space that is built is furnished, or why not
    python tools/furnished.py held [WORD] [--kind K] [--wide M]      the held loose things to choose from: name, id, size
    python tools/furnished.py owe <city> <ref>...        the kits lane only: the spaces an older city left to our side

`cities/<city>/order.json` lists every space in the order you will build them, written with the layout:

    [{"space": "Hut", "made_by": "rooms.py:hut", "for": "the overseer sleeps here with the key"},
     {"space": "CookFire", "made_by": "yard.py:cook_fire", "for": "the hands eat here"}]

A space is built once the function in `made_by` stands in your code or its room.json is in `draft/rooms` or `draft/outdoors`. From then on
it must be furnished, in the same commit: its furnish.json beside room.json, with furniture (a held or a made piece, by what it stands by),
and its loose things chosen by you: every `goods` row says in `items` the ids of what lies there. `kits/core/furnish/held.json` has them all
by name with their sizes. A space where nothing loose could lie says why in `no_loose`. `nif.write`, `lite.inside`, `tools/register.py check`
and `tools/handover.py` ask this check, so a bare space is neither exported, drawn, pushed nor handed over.
"""
import argparse
import ast
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HELD = ROOT / 'kits/core/furnish/held.json'
OWED = ROOT / 'kits/core/solved_owed.json'
KINDS = 'rooms', 'outdoors'


def git(*a):
    return subprocess.run(['git', '-C', str(ROOT), *a], capture_output=True, text=True).stdout


def held():
    return json.loads(HELD.read_text(encoding='utf-8'))['things']


def takeable():
    """Every id a goods row may lay: the chosen list, the other measured things of a kind one carries, and the kits' own new items."""
    ids = set(held())
    for x in (ROOT / 'kits/core/furnish/measures.jsonl').read_text(encoding='utf-8').splitlines():
        r = json.loads(x)
        if r['kind'] in ('weapon', 'armour', 'book', 'loose', 'ingredient', 'food or potion'):
            ids.add(r['id'])
    ids |= {json.loads(x)['id'] for x in (ROOT / 'kits/core/furnish/books.jsonl').read_text(encoding='utf-8').splitlines() if x.strip()}      # the real books, by title
    from loose import HANGS
    ids |= HANGS
    for f in (ROOT / 'kits').glob('*/items.json'):
        ids |= {f"{f.parent.name}:{r.get('id')}" for r in json.loads(f.read_text(encoding='utf-8'))}
    return ids


def bare(furnish, known=None):
    """Why this space is not furnished yet: a list of plain sentences, empty when it is."""
    known = takeable() if known is None else known
    T = (furnish or {}).get('things') or []
    if not T:
        return ['it is built and stands bare: write its furnish.json now, before anything else is built']
    out = [] if any(r.get('role') != 'goods' and (r.get('piece') or r.get('made')) for r in T) else ['no furniture stands in it, held or made']
    goods = [r for r in T if r.get('role') == 'goods']
    if not goods and len(str(furnish.get('no_loose', ''))) < 12:
        out.append('nothing loose lies in it: add `goods` rows with the ids of what lies there in `items` (tools/furnished.py held), or say in `no_loose` why nothing could')
    for r in goods:
        ids = r.get('items') or []
        if not ids:
            out.append(f"{r.get('id')}: which things lie there? Give their ids in `items` (python tools/furnished.py held WORD)")
        for i in ids:
            if i not in known:
                out.append(f"{r.get('id')}: {i} is no thing one can carry: neither held.json, measures.jsonl nor a kit's items.json has it")
    return out


def functions(texts):
    """{'rooms.py:hut'} for every function of a city's code."""
    out = set()
    for f, t in texts.items():
        try:
            out |= {f'{Path(f).name}:{n.name}' for n in ast.walk(ast.parse(t)) if isinstance(n, (ast.FunctionDef, ast.ClassDef))}
        except SyntaxError:
            pass
    return out


def faults(spaces, order, made, owed=(), older=False, known=None):
    """spaces: {name: furnish.json's contents or None} of what is in the draft. order: the rows of order.json. made: functions()."""
    known, out = takeable() if known is None else known, []
    if not older and spaces and not order:
        out.append('no order.json: list every space in the order you build them, each with `made_by`')
    listed = {r.get('space'): r for r in order}
    built = dict(spaces) | {s: None for s, r in listed.items() if s not in spaces and r.get('made_by') in made}
    for s in sorted(built):
        if s in owed:
            continue
        if order and s not in listed:
            out.append(f'{s}: it has no row in order.json')
        out += [f'{s}: {w}' for w in bare(built[s], known)]
    waiting = [r['space'] for r in order if built.get(r['space'], 0) is None]
    if len(waiting) > 1:
        out.append(f"{len(waiting)} spaces were begun and none is finished ({', '.join(waiting[:5])}): finish {waiting[0]} first")
    return out


def owed_of(city):
    return json.loads(OWED.read_text()).get(city) if OWED.is_file() else None


def read(city, ref=None):
    """(spaces, order, functions) of a city as it stands here or at a ref."""
    d, spaces = f'cities/{city}', {}
    if ref:
        names = git('ls-tree', '-r', '--name-only', ref, d).splitlines()
        get = lambda f: git('show', f'{ref}:{f}')
    else:
        names = [str(p.relative_to(ROOT)) for p in (ROOT / d).rglob('*') if p.suffix in ('.py', '.json')]
        get = lambda f: (ROOT / f).read_text(encoding='utf-8')
    have = set(names)
    for f in names:
        m = re.fullmatch(rf'{d}/draft/({"|".join(KINDS)})/([^/]+)/room\.json', f)
        if m:
            g = f[:-9] + 'furnish.json'
            spaces[m[2]] = json.loads(get(g)) if g in have else None
    order = json.loads(get(f'{d}/order.json')) if f'{d}/order.json' in have else []
    return spaces, order, functions({f: get(f) for f in names if f.endswith('.py')}) if order else set()


def turned(city):
    """An outdoor space is written about the world's own axes: laid on a turned one, nothing in it could be placed on our side."""
    out = []
    for f in sorted((ROOT / 'cities' / city / 'draft/outdoors').glob('*/room.json')):
        if t := json.loads(f.read_text(encoding='utf-8')).get('turn'):
            out.append(f"{f.parent.name}: its room.json is turned by {t}. Write an outdoor space about the world's axes: turn 0, and each thing with its own turn")
    return out


def check(city, ref=None):
    o = owed_of(city)
    return faults(*read(city, ref), (o or {}).get('spaces', ()), o is not None) + ([] if ref else turned(city))


def caller():
    """The city whose code is asking, by its file, or None."""
    f = sys._getframe(1)
    while f:
        m = re.search(r'/cities/([\w-]+)/', f.f_code.co_filename.replace('\\', '/'))
        if m:
            return m[1]
        f = f.f_back
    return None


def before_picture(room=None):
    """lite.inside asks this before it draws: a room is looked at with its furniture in it, never as a shell."""
    city = caller()
    if room is not None:
        f = Path(room) / 'furnish.json'
        why = bare(json.loads(f.read_text(encoding='utf-8')) if f.is_file() else None)
        if why and not (owed_of(city) and Path(room).name in owed_of(city).get('spaces', ())):
            raise SystemExit(f'{Path(room).name} is not drawn yet:\n  ' + '\n  '.join(why))
    elif city and owed_of(city) is None:
        raise SystemExit('A room is drawn with its furniture in it. Call stage.furnish(<its folder in draft/rooms>) before shoot: it puts every thing of furnish.json in its place.')


def before_export(models):
    cities = {m[1] for q in models if (m := re.search(r'cities/([\w-]+)/', Path(q['path']).resolve().as_posix())) and (ROOT / 'cities' / m[1]).is_dir()}
    bad = [f'{c}: {b}' for c in sorted(cities) for b in check(c)]
    if bad:
        raise SystemExit('Nothing is exported while a space stands bare:\n  ' + '\n  '.join(bad))


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('do', choices=('check', 'held', 'owe'))
    p.add_argument('what', nargs='?', default='')
    p.add_argument('at', nargs='*')
    p.add_argument('--ref')
    p.add_argument('--kind', default='')
    p.add_argument('--wide', type=float, default=99.)
    a = p.parse_args(argv)
    if a.do == 'held':
        for i, r in sorted(held().items(), key=lambda q: (q[1]['kind'], q[1]['name'])):
            if a.what.lower() in ' '.join([r['name'], *r['words']]) and a.kind in r['kind'] and max(r['size'][:2]) <= a.wide:
                print(f"{r['name'][:34]:35}{r['kind']:14}{' x '.join(f'{v:.2f}' for v in r['size'])}  {i}")
        return 0
    if a.do == 'owe':
        all_, left = json.loads(OWED.read_text()), {}
        for r in a.at:
            left |= read(a.what, r)[0]
        all_[a.what]['spaces'] = sorted(s for s, f in left.items() if bare(f))
        OWED.write_text(json.dumps(all_, indent=1, sort_keys=True) + '\n')
        print(a.what, len(all_[a.what]['spaces']), 'of', len(left), 'spaces')
        return 0
    bad = check(a.what, a.ref)
    print('\n'.join(bad) or f'{a.what}: every space that is built is furnished, its loose things chosen')
    return bool(bad)


if __name__ == '__main__':
    sys.exit(main())
