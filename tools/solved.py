"""Solved materials come first. The list, the page made from it, and the check that a kit takes them.

    python tools/solved.py list [WORD]              what is solved, and the call that lays it
    python tools/solved.py check <city> [--ref R]   every surface comes from the library, or says why not
    python tools/solved.py page                     writes docs/solved-materials.md
    python tools/solved.py owe <city> <ref>...       the kits lane only: an older city's present count, which may fall and never rise

The library is `kits/core/lite/cover.py`, `craft.py`, `parts.py`, `strand.py`, `beasts.py`, `hull.py`, `clay.py`, `hollow.py`, `cliff.py`, `wares.py` and `works.py` over the painters of `kits/core/sheets`; the list is
`kits/core/solved.json`. `check` finds three things, and `nif.write` asks it before it writes a model:

1. **A row laid by hand.** Your code asks for the thatch, reed, mat, rope or board row of a sheet itself (`stock.v('thatch', ...)`,
   `rows()['reed']`) instead of giving the sheet to the call that lays it.
2. **A sheet nobody answers for.** Every sheet your models wear has a row in `cities/<city>/materials.json`:

       {"CbFibre": {"by": "fibre.sheet"},
        "CbCrust": {"new": "salt crust on a pan's edge", "tried": "cliff.face with a white tint: it breaks like rock, and salt grows in rings",
                    "since": "2026-12-24", "then": "moss.crust"}}

   `by` is a shared painter your code really calls. `new` says what it is, `tried` which library material you laid first and why it would
   not do. A new one is moved into the library the day it reads well, and its row becomes `by`; or `only_here` says why no other place
   could ever want it. One that is older than a day and neither is a fault.

3. **A surface left plain**, in every kit begun after 1 January 2027 or still in work then: timber that is not `hewn`, thatch without its `coat`, a box of wood. What is meant so says
   why: `"plain": {"kits/hut/press.py": "the screw press is a town joiner's, planed and waxed"}`. So does a kit that keeps hearths, cloth or roots of its own and never calls the shared
   ones: `"plain": {"hearth": "..."}`, `"drape"`, `"grown"`.

A row may be cut for a thing that is not that covering at all (a grass blade from the thatch row, the edge of a mat's border). Then the file says
so in `materials.json`: `"strips": {"kits/hut/growth.py": {"thatch": "single blades of long grass, never a roof or a wall"}}`.

The code read is the city's and that of each kit whose row in `kits/register.json` lists `cities/<city>` among its `folders`, beside `kits/<kit id>`.
"""
import argparse
import ast
import datetime
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LIST = json.loads((ROOT / 'kits/core/solved.json').read_text())
OWED = ROOT / 'kits/core/solved_owed.json'
ROWS = {r: k for k, v in LIST['materials'].items() for r in v['rows']}
OLD = 'blackwood', 'arnesian', 'thornmarsh'          # the finished cities' kits, which a show may borrow from and does not answer for
LOOKED = '/research/', '/tests/'
STANDING = {'dressing', 'shared-pieces', 'coldbrine', 'marshgate', 'water', 'show-water', *(json.loads(OWED.read_text()) if OWED.is_file() else {})}          # made before 1 January 2027: they stay as they are


def git(*a):
    return subprocess.run(['git', '-C', str(ROOT), *a], capture_output=True, text=True).stdout


def row_of(node):
    """The material whose sheet row a string asks for, or None. 'board0' and f'board{n}' are both the board row."""
    if isinstance(node, ast.JoinedStr) and node.values and isinstance(node.values[0], ast.Constant):
        node = node.values[0]
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return ROWS.get(re.sub(r'\d+$', '', node.value))
    return None


def by_hand(text):
    """[(line, material)] where a file takes a library row to lay it itself."""
    try:
        T = ast.parse(text)
    except SyntaxError:
        return []
    out = {}
    for n in ast.walk(T):
        a = None
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == 'v' and n.args:
            a = n.args[0]
        elif isinstance(n, ast.Subscript) and re.search(r'(?i)\brows?\b', ast.unparse(n.value)):
            a = n.slice
        k = a is not None and row_of(a)
        if k:
            out[n.lineno] = k
    return sorted(out.items())


def called(n):
    """The dotted name that a call calls."""
    return ast.unparse(n.func) if isinstance(n, ast.Call) else ''


def plain(text):
    """[(line, sentence)] where a made surface is left plain: what the owner called basic and blocky on 1 January 2027. Each has a cure that is one word."""
    try:
        T = ast.parse(text)
    except SyntaxError:
        return []
    out = []
    for n in ast.walk(T):
        c = called(n)
        if not c:
            continue
        said = {k.arg for k in n.keywords} | ({'**'} if any(k.arg is None for k in n.keywords) else set())
        if c.endswith('Stock') and re.search(r'\bwood\.rows\(', ast.unparse(n)) and not said & {'hewn', '**'}:
            out.append((n.lineno, 'timber that is planed and ruled: say hewn=.6 for house work, 1 for hewn beams, 1.5 for a wreck in craft.Stock(...), and end posts, rails and gables with joinery.finial, bracket, moulding'))
        if c.endswith('fibre.stock') and not said & {'coat', '**'}:
            out.append((n.lineno, 'thatch in ruled steps: fibre.stock(name, coat=True), its sheet through strand.shag(..., hem=strand.FINE) at 2048; a sheet with no thatch says coat=False'))
        if re.search(r'(^|\.)wares\.(sack|pile)$', c):
            out.append((n.lineno, 'sacking without folds: drape.sack (open_=True for goods, which wares.heap fills), drape.laid and drape.stack'))
        if re.search(r'(^|\.)box$', c) and n.args and re.search(r'(?i)wood|timber|plank|oak', ast.unparse(n.args[0])):
            out.append((n.lineno, 'a plain box of wood: craft.member, joinery.plank or cover.boards lay it as timber'))
    return sorted(set(out))


# what a kit makes of its own though the library has it made well: (a word of its functions' names, the module it must call, what to call)
OWN = (('hearth|fireplace|firepit|firering|embers', 'hearth', 'hearth.fire, ring, crane, spit and trivet lay live coals, ash, charred logs and irons'),
       ('bedding|blanket|cushion|pillow|sacks?', 'drape', 'drape.bed, curtain, over, cushion, sack, laid and stack lay cloth that falls in folds, on one sheet of sheets/weave.py'),
       ('roots?|rootlets|creepers?|vines?|overgrowth', 'grown', 'grown.grip, spread, hang, root and overgrow lay roots that grip, fork and thin, and leaf where they are thick'))


def own(texts):
    """{word: sentence} for each thing a kit draws in functions of its own without ever calling the shared module for it."""
    out = {}
    for names, mod, say in OWN:
        if any(re.search(rf'from (?:lite|\.+) import[^\n]*\b{mod}\b|from (?:lite)?\.+{mod} import|from lite\.{mod} import', t) for t in texts.values()):
            continue
        for f, t in sorted(texts.items()):
            m = re.search(rf'^ *def (?:\w+_)?({names})(?:_\w+)?\(', t, re.M)
            if m and not any(q in f for q in LOOKED):
                out[mod] = f"{f}:{t[:m.start()].count(chr(10))+1}: {m[0].strip()}...) is made here, and nothing calls the library's: {say}"
                break
    return out


def folders(city, ref=None):
    """Where a city's code is: its own folder, and every kit folder that a row of the register lists beside it (a show only calls its kits).
    `kits/core` is the library and answers for itself."""
    d, reg = f'cities/{city}', ROOT / 'kits/register.json'
    said = git('show', f'{ref}:kits/register.json') if ref else reg.read_text(encoding='utf-8') if reg.is_file() else ''
    rows = [[f.rstrip('/') for f in k.get('folders', ())] for k in json.loads(said or '{}').get('kits', ())]
    named = {f for r in rows if d in r for f in r if f.startswith('kits/') and not f.startswith('kits/core')}
    held = {q.split('/')[1] for q in (git('ls-tree', '-r', '--name-only', ref, 'kits').splitlines() if ref else [f'kits/{p.name}/' for p in (ROOT / 'kits').glob('*') if p.is_dir()]) if q.count('/')}-{'core', 'materials', *(OLD if city.startswith('show-') else ())}
    code = git('grep', '-h', '-E', 'kits|sys.path', ref, '--', d) if ref else '\n'.join(p.read_text(encoding='utf-8') for p in (ROOT / d).glob('*.py')) if (ROOT / d).is_dir() else ''
    if city.startswith('show-'):          # a show answers for every kit folder its code names, whether the register's row does or not
        named |= {f'kits/{k}' for k in held if re.search(rf'[\'"/]{re.escape(k)}[\'"/]', code)}
    return [d, *sorted(named)]


def files(city, ref=None):
    """{path: text} of a city's Python, its kits' with it."""
    D = folders(city, ref)
    if ref:
        return {f: git('show', f'{ref}:{f}') for f in git('ls-tree', '-r', '--name-only', ref, *D).splitlines() if f.endswith('.py')}
    return {str(p.relative_to(ROOT)): p.read_text(encoding='utf-8') for d in D for p in ([ROOT / d] if d.endswith('.py') else sorted((ROOT / d).rglob('*.py')))}


def painters(texts):
    """The shared painters a city's code really calls."""
    got = set()
    for t in texts.values():
        for p in LIST['painters']:
            m, f = p.split('.')
            if m in t and re.search(rf'\b{m}\.{f}\b|from sheets\.{m} import [^\n]*\b{f}\b|from \.*sheets import[^\n]*\b{m}\b[^\0]*\b{f}\(', t):
                got.add(p)
    return got


def sheets(cost):
    """The sheets a city's own models wear, by their last name: another city's are its to answer for."""
    return {s.replace('\\', '/').split('/')[-1]: s for r in cost.values() if isinstance(r, dict) for s in r.get('sheets', ())}


def faults(city, texts, said, worn, owed=None, today=None):
    """Every surface made another way than the library's, as plain sentences."""
    owed, out = owed or {}, []
    today = today or datetime.date.today()
    for f, t in sorted(texts.items()):
        got = by_hand(t)
        if len(got) > owed.get('rows', {}).get(f, 0) and not any(q in f for q in LOOKED):
            for k in dict.fromkeys(k for _, k in got):
                if len(str(said.get('strips', {}).get(f, {}).get(k, ''))) > 24:
                    continue
                lines = [str(n) for n, q in got if q == k]
                out.append(f"{f}:{', '.join(lines[:6])}{' and more' if len(lines) > 6 else ''} lays {k} by hand. Call {' or '.join(LIST['materials'][k]['call'][:2])} (docs/solved-materials.md)")
    if city not in STANDING:
        for f, t in sorted(texts.items()):
            kept = said.get('plain', {}).get(f, '')                 # {"plain": {"kits/x/y.py": "why this wood is machine-true"}}
            if any(q in f for q in LOOKED) or len(str(kept)) > 24:
                continue
            by = {}
            for n, why in plain(t):
                by.setdefault(why, []).append(str(n))
            out += [f"{f}:{', '.join(v[:6])}{' and more' if len(v) > 6 else ''}: {why} (docs/solved-materials.md)" for why, v in by.items()]
        out += [f'{why} (docs/solved-materials.md)' for k, why in own(texts).items() if len(str(said.get('plain', {}).get(k, ''))) <= 24]
    used = painters(texts)
    for s in sorted(worn):
        r = said.get(s)
        if s in owed.get('sheets', ()):
            continue
        if r is None:
            out.append(f'{s}: no row in cities/{city}/materials.json says which library painter made it')
        elif 'by' in r:
            if r['by'] not in LIST['painters']:
                out.append(f"{s}: {r['by']} is no painter of the library")
            elif r['by'] not in used:
                out.append(f"{s}: its row says {r['by']}, and no code of {city} calls it")
        elif len(str(r.get('new', ''))) < 4 or len(str(r.get('tried', ''))) < 25 or not re.fullmatch(r'\d{4}-\d\d-\d\d', str(r.get('since', ''))):
            out.append(f'{s}: a new material says `new` (what it is), `tried` (which library material you laid first and why it would not do) and `since`')
        elif not r.get('only_here') and (today - datetime.date.fromisoformat(r['since'])).days > 1:
            out.append(f"{s}: new since {r['since']} and not yet in the library: move it into kits/core and call it from there, or say in `only_here` why no other place could want it")
    return out


def owed_of(city):
    return (json.loads(OWED.read_text()) if OWED.is_file() else {}).get(city, {})


def check(city, ref=None, worn=None):
    d = ROOT / 'cities' / city
    if ref:
        read = lambda n: json.loads(git('show', f'{ref}:cities/{city}/{n}') or '{}')
        cost, said = read('draft/cost.json'), read('materials.json')
    else:
        read = lambda p: json.loads(p.read_text()) if p.is_file() else {}
        cost, said = read(d / 'draft/cost.json'), read(d / 'materials.json')
    return faults(city, files(city, ref), said, sheets(cost) if worn is None else worn, owed_of(city))


def before_export(models, looks):
    """nif.write asks this before it writes: the models of a kit's own city are laid from the library, or nothing is written."""
    sys.path.append(str(ROOT / 'tools'))
    import main_check
    main_check.on()                       # no push to main without its check
    by = {}
    for q in models:
        m = re.search(r'cities/([\w-]+)/', Path(q['path']).resolve().as_posix())
        if m and (ROOT / 'cities' / m[1]).is_dir():
            by.setdefault(m[1], set()).update(looks.get(k, {}).get('sheet', k).replace('\\', '/').split('/')[-1] for k in q['parts'])
    bad = [b for city, worn in by.items() for b in check(city, worn=worn)]
    if bad:
        raise SystemExit('Nothing is exported while a solved material is made another way:\n  ' + '\n  '.join(bad))


def page():
    o = ['# Solved materials', '', '*Written by `python tools/solved.py page` from `kits/core/solved.json`. Change that, not this page.*', '',
         '**The first step for any surface is to call one of these.** Each is the best that any city has made, with one call that lays it finished. There is no rough version to put down first and improve later: the first thing you lay is the finished one, in your own colours. Your shapes, colours, wear and patterns are yours, and they are what makes your place unlike the others.', '',
         '```python', 'from lite import cover, craft', 'from sheets import fibre, wood', "S = fibre.stock('CbFibre')                               # your sheet, painted by fibre.sheet(Fibre(your colours))",
         "W = craft.Stock('CbWood', wood.rows(), wood.METRES)      # painted by wood.timber(Wood(your timber))", 'cover.thatch_roof(m, plan, z, lambda d: d*1.05, S, wood=W)', '```', '',
         '| | Material | Call | Painter | Cost | From |', '| --- | --- | --- | --- | --- | --- |']
    for k, v in LIST['materials'].items():
        o.append(f"| ![{k}]({v['picture']}) | **{k}**<br>{v['what']} | `{v['say']}` | `{v['paint']}` | {v['cost']} | {v['from']} |")
    o += ['', '## Your list', '', 'Write `cities/<city>/materials.json` before your first model: one row for each sheet you will use, with the library painter that makes it (`by`). `python tools/solved.py check <city>` reads that list and your code, which is `cities/<city>` and every `kits/<kit id>` that stands beside it in the `folders` of a row of `kits/register.json`. A strip of a sheet cut for something that is not that covering (a blade of grass from the thatch strip) is said under `strips`, by file and material, with what it is. The export runs the same check and writes nothing while it finds a fault, and so do the hand-over and the game side when it takes the kit in.', '',
          '## When the library has nothing that will do', '', '1. Lay the nearest library material first and look at it on your piece.', '2. If a setting is missing, add the setting to the library, for everyone, in a small push to main.',
          "3. If it is truly another material, make it and give it a row with `new`, `tried` and `since`. `tried` says which library material you laid and what was wrong with it.", '4. The day it reads well, move it into the library with a row in `kits/core/solved.json` and a picture, and call it from there. A material no other place could want stays with you, with the reason in `only_here`.', '',
          '## Cities from before 25 December 2026', '', '`kits/core/solved_owed.json` counts what the older cities still lay by hand. A count may fall and never rise, and nothing there is remade for its own sake. When you mend such a piece for another reason, call the library then.', '']
    return '\n'.join(o)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('do', choices=('list', 'check', 'page', 'owe'))
    p.add_argument('what', nargs='?', default='')
    p.add_argument('at', nargs='*')
    p.add_argument('--ref')
    a = p.parse_args(argv)
    if a.do == 'list':
        for k, v in LIST['materials'].items():
            if a.what.lower() in f"{k} {v['what']}".lower():
                print(f"{k}: {v['what']}\n    {v['say']}\n    painted by {v['paint']}; {v['cost']}")
    elif a.do == 'page':
        (ROOT / 'docs/solved-materials.md').write_text(page())
    elif a.do == 'owe':
        all_, rows, worn = json.loads(OWED.read_text()) if OWED.is_file() else {}, {}, set()
        for r in a.at:                                      # an outside and its insides are two branches of one city
            for f, t in files(a.what, r).items():
                if n := len(by_hand(t)):
                    rows[f] = max(n, rows.get(f, 0))
            for f in git('ls-tree', '-r', '--name-only', r, f'cities/{a.what}').splitlines():
                if f.endswith('/cost.json'):
                    worn |= set(sheets(json.loads(git('show', f'{r}:{f}'))))
        all_[a.what] = dict(rows=rows, sheets=sorted(worn))
        OWED.write_text(json.dumps(all_, indent=1, sort_keys=True) + '\n')
        print(a.what, sum(all_[a.what]['rows'].values()), 'by hand,', len(all_[a.what]['sheets']), 'sheets')
    else:
        bad = check(a.what, a.ref)
        print('\n'.join(bad) or f'{a.what}: every surface comes from the library or says why not')
        return bool(bad)
    return 0


if __name__ == '__main__':
    sys.exit(main())
