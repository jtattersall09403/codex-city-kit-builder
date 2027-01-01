"""Every kit there is or will be, and what each shares with the others. One register: kits/register.json.

    python tools/register.py show [kit]            a kit's row, and what it takes at each level, read from its branch
    python tools/register.py check [kit] [--here]  is the register whole, and does each kit share as it must
    python tools/register.py uptake [kit]          what a kit still makes for itself that a shared recipe does
    python tools/register.py scores                every kit's latest score and what is short, each from the branch it is made on (tools/scores.py)
    python tools/register.py gather                main's rows as they stand on the branches, each with its picture: the lead, when kits are paused or finished
    python tools/register.py page                  writes docs/kits.md
    python tools/register.py places FILE           writes each kit's places from skyrim-argonia's place_designs.jsonl

Six levels of sharing. The first three are read from the kit's own code, never from what anyone says of it:
  a code     what every kit uses and none writes again: mesh, model writer, packer, shade, collision, viewer
  b recipes  surfaces painted by the shared painters, each kit with its own settings
  c methods  how kinds of thing are made: joinery, cranes, roofs, openings, rooms, weather
  d family   parts shared inside one family of kits and by nobody else (`parts` of a kit, `family` of its takers)
  e own      what gives one place its silhouette and character: the finished landmark, the plan, the emblems. Never copied whole.
             The parts it is put together from are lent: `lends` says to whom, `parts` which files
  f held     Skyrim's and the mods' pieces used as they are, never made here

--here reads the files of this checkout for the kit whose branch is checked out. Use it before you push.
"""
import argparse
import ast
import json
import re
import subprocess
import sys
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
FILE = ROOT / 'kits/register.json'
KINDS = dict(family='Families of buildings', city='Cities', furnishing='Furnishing and dressing', roads='Roads and bridges', rocks='Rocks and cliffs')
STATES = ('planned', 'in work', 'exported', 'taken in', 'in game', 'retired')
NEED = ('id', 'name', 'kind', 'state', 'look', 'by', 'updated')

# a: what gives a second copy away, and what to use. Read from the syntax tree, so a word in a comment never counts.
CODE = dict(mesh=('its own Mesh class', 'lite/mesh.py'), models=('its own NIF writer', 'lite/nif.py'), packer=('its own DDS packer', 'lite/dds.py'),
            shade=('its own ray-cast shade', 'lite/shade.py'), collision=('its own collision writer', 'lite/collide.py, lite/nif.py'), viewer=('its own Blender stage', 'lite/show.py, lite/inside.py'))
# b and c: a function whose name says it does a job a shared file does. A hint, so it is reported and never fails.
RECIPES = dict(timber=(r'(wood|timbers?|oak|boards?|planks?|bark)', 'sheets/wood.py'), stone=(r'(wall|masonry|ashlar|slabs|flags|paving|rubble|basalt|rock)', 'sheets/masonry.py, stone.py'),
               plaster=(r'(plaster|limewash|lime)', 'sheets/masonry.py'), metal=(r'(metal|iron|bronze|gilt|brass|copper)', 'sheets/metal.py'),
               fibre=(r'(thatch|reeds?|mat|rope|weave|wicker|basket)', 'sheets/fibre.py'), tiles=(r'(tiles?|slates?|shingles?)', 'sheets/roof.py'),
               glass=(r'(glass|glow)', 'sheets/glass.py'), cloth=(r'(cloth|banner|awning|fabric|hide|rugs?)', 'sheets/cloth.py'),
               leaves=(r'(leaf|leaves|vines?|fern|foliage|blade)', 'sheets/leaf.py'), noise=(r'_?(noise|fbm|spectral|perlin)', 'sheets/field.py'), relief=(r'_?(normal|normals|bake_normal)', 'sheets/field.py'))
METHODS = dict(joinery=(r'(beam|pole|timber|post|lashing|wrap|strap|hoop|pin|chain|rope)', 'lite/craft.py'), gear=(r'(crane|hoist|winch|wheel|sheave|drum|block_and_tackle)', 'lite/hoist.py'),
               weather=(r'(damp|weather|soil|soot|stain|grime|moss)', 'lite/weather.py'), roofs=(r'(roof|gable|hip)', 'lite/parts.py'), openings=(r'(opening|window|door|arch|reveal)', 'lite/parts.py'))
SHARED = ('kits/core/lite/', 'kits/core/sheets/')


def git(*a, ok=False):
    r = subprocess.run(['git', '-C', str(ROOT), *a], capture_output=True, text=True)
    if r.returncode and not ok:
        raise SystemExit(f"git {' '.join(a)}: {r.stderr.strip()}")
    return r.stdout


def load(file=FILE):
    return json.loads(Path(file).read_text())['kits']


def live(kits):
    """Each kit's row as it stands: its own branch's (kits/ for a people's kit, build/ for a place's) while that holds work main has not, else main's."""
    out = {k['id']: k for k in kits}
    for ref in git('for-each-ref', '--no-merged=origin/main', '--format=%(refname:short)', 'refs/remotes/origin/kits', 'refs/remotes/origin/build', ok=True).split():
        text = git('show', f'{ref}:kits/register.json', ok=True)
        for k in json.loads(text)['kits'] if text else ():
            if f"origin/{k.get('branch')}" == ref:
                out[k['id']] = {**out.get(k['id'], {}), **k}
    return list(out.values())


def gather(kits):
    """The live rows for main's own register. A picture that is only on the branch comes with its row."""
    out = live(kits)
    for k in out:
        p = ROOT / 'docs' / k['picture'] if k.get('picture') else None
        if p and not p.is_file():
            got = subprocess.run(['git', '-C', str(ROOT), 'show', f"origin/{k.get('branch')}:docs/{k['picture']}"], capture_output=True)
            if got.returncode:
                continue
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(got.stdout)
    return out


def score_lines(kits):
    from scores import at_bar, words
    for k in sorted(kits, key=lambda k: (at_bar(k.get('score')), (k.get('score') or {'is': -1})['is'])):
        s = k.get('score'); yield f"{k['id']}: {words(s)}"
        if s and s.get('short'): yield '    short: '+', '.join(f'{n} {v:g}' for n, v in s['short'].items())
        if s and s.get('unread'): yield '    never read: '+', '.join(s['unread'])


class Tree:
    """The Python files of one branch, or of this checkout."""

    def __init__(self, ref=None, files=None):
        self.ref, self.files = ref, files
        # Target adapters also supply bare modules (e.g. export beside dds).
        # Include them when deciding whether only one candidate exists.
        self.names = sorted(files) if files is not None else (git('ls-tree', '-r', '--name-only', ref, 'cities', 'kits', 'targets') if ref else git('ls-files', '-co', '--exclude-standard', 'cities', 'kits', 'targets')).splitlines()
        self.names = [n for n in self.names if n.endswith('.py') and '/research/' not in n]
        self.stem = {}
        for n in self.names:
            self.stem.setdefault(Path(n).stem, []).append(n)
        self.text = {}

    def under(self, folders):
        return [n for n in self.names if n.startswith(tuple(folders))]

    def fetch(self, names):
        names = [n for n in names if n not in self.text]
        if self.files is not None:
            self.text.update({n: self.files[n] for n in names})
        elif not self.ref:
            self.text.update({n: (ROOT / n).read_text() for n in names if (ROOT / n).exists()})
        elif names:                                         # all in one go: a branch reads in a fraction of a second
            p = subprocess.run(['git', '-C', str(ROOT), 'cat-file', '--batch'], input=''.join(f'{self.ref}:{n}\n' for n in names).encode(), capture_output=True, check=True).stdout
            i = 0
            for n in names:
                j = p.index(b'\n', i)
                size = int(p[i:j].split()[-1])
                self.text[n] = p[j + 1:j + 1 + size].decode('utf8', 'replace')
                i = j + 2 + size


def words(node):
    for n in ast.walk(node):
        if isinstance(n, ast.Constant) and isinstance(n.value, (str, bytes)):
            yield n.value.decode('latin1') if isinstance(n.value, bytes) else n.value


def read(tree, folders):
    """What the code under these folders takes and makes: {file: dict(takes, code, recipes, methods, modules)}."""
    names = tree.under(folders)
    tree.fetch(names)
    out = {}
    for f in names:
        try:
            T = ast.parse(tree.text.get(f, ''))
        except SyntaxError:
            continue
        docs = {id(n.body[0].value) for n in ast.walk(T) if isinstance(n, (ast.Module, ast.FunctionDef, ast.ClassDef)) and n.body and isinstance(n.body[0], ast.Expr)}
        said = [n.value.decode('latin1') if isinstance(n.value, bytes) else n.value for n in ast.walk(T) if isinstance(n, ast.Constant) and isinstance(n.value, (str, bytes)) and id(n) not in docs]
        local, takes, modules = {}, set(), set()
        for n in ast.walk(T):
            if isinstance(n, ast.ImportFrom) and n.module and not n.level:
                top = n.module.split('.')[0]
                if top in ('sheets', 'lite'):
                    for a in n.names:
                        local[a.asname or a.name] = f'{n.module}.{a.name}'
                else:
                    modules.add(top)
            elif isinstance(n, ast.Import):
                modules |= {a.name.split('.')[0] for a in n.names}
        used = set()
        for n in ast.walk(T):
            if isinstance(n, ast.Attribute) and isinstance(n.value, ast.Name) and local.get(n.value.id, '').count('.') == 1:
                used.add(f'{local[n.value.id]}.{n.attr}')
        takes = used | {v for v in local.values() if v.count('.') == 2} | {v for v in local.values() if v.count('.') == 1 and not any(u.startswith(v + '.') for u in used)}
        code = set()
        if any(isinstance(n, ast.ClassDef) and n.name == 'Mesh' for n in ast.walk(T)):
            code.add('mesh')
        if any('Gamebryo File Format' in s for s in said):
            code.add('models')
        if any(s.startswith('DDS ') and len(s) < 8 or 'dds:compression' in s for s in said):
            code.add('packer')
        if modules & {'embreex', 'embree', 'trimesh', 'mathutils'} and any(isinstance(n, ast.FunctionDef) and re.fullmatch(r'_?(shade|ao|occlusion|occlude|corner_shade)\w*', n.name) for n in ast.walk(T)):
            code.add('shade')
        if any(re.match('bhk[A-Z]', s) for s in said):
            code.add('collision')
        if 'bpy' in modules and any(isinstance(n, ast.Attribute) and n.attr == 'render' for n in ast.walk(T)):
            code.add('viewer')
        recipes, methods = {}, {}
        for n in T.body + [m for c in T.body if isinstance(c, ast.ClassDef) for m in c.body]:
            if isinstance(n, ast.FunctionDef):
                inner = {i.id for i in ast.walk(n) if isinstance(i, ast.Name)} & set(local) or any(isinstance(i, ast.ImportFrom) and (i.module or '').split('.')[0] in ('sheets', 'lite') for i in ast.walk(n))
                for table, into in ((RECIPES, recipes), (METHODS, methods)):
                    for job, (rx, _) in table.items():
                        if re.fullmatch(rx, n.name) and not inner:
                            into.setdefault(job, []).append(f'{n.name}:{n.lineno}')
        out[f] = dict(takes=sorted(takes), code=code, recipes=recipes, methods=methods, modules=modules)
    return out


def where(tree, module, near):
    """The file a bare import means: beside the importer first, then the shared core, then a library if only one has it."""
    if (ROOT / 'kits/core' / module).is_dir():          # `from furnish.put import table` means the shared folder, not some city's own furnish.py
        return None
    hits = tree.stem.get(module, [])
    for test in (lambda h: str(Path(h).parent) == str(Path(near).parent), lambda h: h.startswith(near.rsplit('/', 1)[0]), lambda h: h.startswith('kits/core/'), lambda h: h.startswith('kits/materials/')):
        for h in hits:
            if test(h):
                return h
        if test('kits/core/') and (ROOT / 'kits/core' / module / '__init__.py').exists():      # a shared package, not a city's file of the same name
            return f'kits/core/{module}/__init__.py'
    return hits[0] if len(hits) == 1 else None


class Look:
    """One kit read at one ref."""

    def __init__(self, kit, kits, tree):
        self.kit = kit
        self.files = read(tree, kit.get('folders', []))
        theirs = [(f, k) for k in kits if k['id'] != kit['id'] and not (k.get('city') and k.get('city') == kit.get('city')) for f in k.get('folders', []) + k.get('parts', [])]
        self.borrowed = {}
        for f, r in self.files.items():
            for m in r['modules']:
                h = where(tree, m, f)
                k = h and max(((d, k) for d, k in theirs if h.startswith(d)), key=lambda x: len(x[0]), default=None)
                if k and not h.startswith(tuple(kit.get('folders', []))):
                    self.borrowed.setdefault((k[1]['id'], h), []).append(f)

    def takes(self, folder):
        out = {}
        for r in self.files.values():
            for t in r['takes']:
                p = t.split('.')
                if p[0] == folder and len(p) > 1 and (ROOT / 'kits/core' / folder / (p[1] + '.py')).exists():      # not a city's own `sheets.py`
                    out.setdefault(p[1], set()).update(p[2:3])
        return out

    def own(self, level):
        out = {}
        for f, r in self.files.items():
            for job in r[level]:
                out.setdefault(job, []).append(f if level == 'code' else f"{f} ({', '.join(r[level][job])})")
        return out


@lru_cache(None)
def tree_of(ref):
    return Tree(ref)


def ref_of(kit, here=False):
    b = kit.get('branch')
    if not b:
        return None
    if here and git('rev-parse', '--abbrev-ref', 'HEAD').strip() == b:
        return ''
    r = f'origin/{b}'
    return r if git('rev-parse', '-q', '--verify', r, ok=True) else 'origin/main'


def looks(kits, here=False, only=None):
    for k in kits:
        if k.get('folders') and k.get('repo', 'kits') == 'kits' and (not only or k['id'] == only):
            r = ref_of(k, here)
            yield k, Look(k, kits, tree_of(r or None)), r or 'this checkout'


def faults(kits, seen):
    """seen: [(kit, Look)]. A list of (level, sentence)."""
    out, ids = [], [k.get('id') for k in kits]
    out += [('row', f'{i} has two rows') for i in {i for i in ids if ids.count(i) > 1}]
    by = {k['id']: k for k in kits}
    for k in kits:
        out += [('row', f"{k.get('id')}: `{n}` is empty") for n in NEED if not k.get(n)]
        if k.get('kind') not in KINDS or k.get('state') not in STATES:
            out.append(('row', f"{k['id']}: kind is one of {', '.join(KINDS)}; state is one of {', '.join(STATES)}"))
        out += [('row', f"{k['id']}: family {f} has no row") for f in k.get('family', []) if f not in by]
        if k.get('kind') == 'rocks':                            # everyone's to take, so it says what there is and how
            out += [('row', f"{k['id']}: `{n}` is empty") for n in ('pieces', 'picture', 'take', 'models', 'places') if not k.get(n)]
            if k.get('picture') and not (ROOT / 'docs' / k['picture']).is_file():
                out.append(('row', f"{k['id']}: no picture at docs/{k['picture']}"))
        elif k.get('state') not in ('planned', 'retired') and not k.get('own'):
            out.append(('e', f"{k['id']} is {k['state']} and does not say what is its own"))
        if k.get('kind') in ('family', 'city') and k.get('state') not in ('planned', 'retired') and not k.get('score'):
            out.append(('score', f"{k['id']} is {k['state']} and has no score: read it against its studies (tools/closeup.py)"))
        if k.get('kind') == 'city' and not k.get('lends'):      # no kit is made for one place alone
            out.append(('d', f"{k['id']}: `lends` is empty. Say which of its parts other places can be built from, and which places those are"))
        if k.get('state') in ('exported', 'taken in', 'in game') and not k.get('cost'):
            out.append(('row', f"{k['id']} is {k['state']} and has no measured cost"))
    for k, l in seen:
        owed = {(o['what'], o['file']) for o in k.get('owed', [])}
        have = {(job, f) for job, fs in l.own('code').items() for f in fs}
        for job, f in sorted(have - owed):
            out.append(('a', f"{k['id']}: {f} has {CODE[job][0]}. Use kits/core/{CODE[job][1]}"))
        out += [('a', f"{k['id']}: {f} no longer has {CODE[w][0]}: take it off `owed`") for w, f in sorted(owed - have)]
        for (other, h), users in sorted(l.borrowed.items()):
            o = by[other]
            if h.startswith(tuple(o.get('parts', [])) or ('\0',)):
                continue                                    # d: a part its maker lends, to its family and to any place that shares its identity
            if any(b['file'] == h for b in k.get('borrows', [])):
                continue
            out.append(('e', f"{k['id']}: {users[0]} uses {h}, which is {other}'s own. A part others can use is made general (sizes, colours and seed as arguments) and its file listed in {other}'s `parts`; never copy it"))
        for f, r in l.files.items():
            if re.search(r'(^|/|_)hist(_|\.|$)', f) and 'stand' not in f and not k.get('hist_stand_in'):
                out.append(('f', f"{k['id']}: {f} makes a Hist tree. Leave a stand-in: the mod puts its own there"))
    return out


def lines(k, l=None, ref=''):
    yield f"{k['name']} ({k['id']}): {KINDS[k['kind']].lower()}, {k['state']}"
    yield f"  look: {k['look']}"
    for n in ('family', 'places', 'branch', 'folders', 'session'):
        if k.get(n):
            yield f"  {n}: {', '.join(k[n]) if isinstance(k[n], list) else k[n]}"
    if k.get('cost'):
        yield f"  cost: {k['cost']}"
    if l:
        yield f'  read at {ref}'
        s = lambda d: '; '.join(f"{a} ({', '.join(sorted(b))})" if b else a for a, b in sorted(d.items())) or 'nothing'
        yield '  a, b, c takes from lite: ' + s(l.takes('lite'))
        yield '  b takes from sheets: ' + s(l.takes('sheets'))
        yield '  a own copies: ' + ('; '.join(f"{j}: {', '.join(f)}" for j, f in l.own('code').items()) or 'none')
        yield '  d, e takes from other kits: ' + ('; '.join(f'{h} ({o})' for o, h in l.borrowed) or 'nothing')
    if k['state'] != 'planned' or k.get('score'):
        from scores import words
        yield '  score: ' + words(k.get('score'))
    if k.get('lends'):
        yield '  d lends: ' + '; '.join(k['lends'])
    if k.get('own'):
        yield '  e its own: ' + '; '.join(k['own'])
    if k.get('held'):
        yield '  f held: ' + '; '.join(k['held'])


def uptake(l):
    for level, table in (('recipes', RECIPES), ('methods', METHODS)):
        for job, fs in sorted(l.own(level).items()):
            yield level, job, fs, table[job][1]


def page(kits, seen):
    L = {k['id']: l for k, l, _ in seen}
    o = ['# Every kit, and what they share', '', '*Written by `python tools/register.py page` from `kits/register.json` and from each branch. Change those, not this page.*', '',
         'A kit is one set of parts that combines into many places. It may be made for one place first, a great city above all, and is never made for that place alone. Before you start one, or make anything for one, read what is already shared here. Then follow "Starting a kit" in [the light kit](light-kit.md).', '',
         '## What is shared, and how far', '', '| Level | What it covers | Rule |', '| --- | --- | --- |',
         '| a. Code | Mesh, model writer, sheet packer, corner shade, collision, viewer: `kits/core/lite` | Every kit uses it. A second copy fails the check |',
         '| b. Recipes | Timber, stone, plaster, metal, straw and rope, tiles, glass, cloth, leaves: `kits/core/sheets` | Every kit uses them with its own settings, so no two walls match |',
         '| b. Solved coverings | Thatch, reed walls, mats, wattle, boards, shingles, rope, moss and the rest of [solved materials](solved-materials.md): one call each | Call it first, for every surface. A covering laid by hand fails the check |',
         '| c. Methods | Joinery, cranes and gear, roofs, openings, rooms, weather: `kits/core/lite` and [materials and methods](materials-and-methods.md) | Call the shared method; the piece you make with it is your own |',
         '| d. Lent | Parts of one kit that other places share: a family\'s, or a city\'s (its `parts` and `lends`) | By every place that shares that identity, material or way of building, in new combinations |', '| e. Own | The finished landmark, the plan and the emblems that give a place its outline and character | Never copied whole. What they are put together from is lent like any other part |',
         '| f. Held | Pieces of Skyrim and of the mods we depend on | Used as they are. Every Hist tree is held, never made. A loose thing a player takes is a held item, or now and then a new one in the items.json of the kit |', '']
    from scores import BAR, at_bar
    o += ['## How good each kit is', '', f'The latest score of each, written into its row by the tool that made the reading ([how](../tools/scores.py)). {BAR} is the bar, and a kit is at it when every scene and room has passed. '
          'Whoever uses a kit that is under it, or was never scored, brings it up to the bar as part of that work ([use, extend or make new](light-kit.md#use-extend-or-make-new)). The newest: `python tools/register.py scores`.', '',
          '| Kit | Score | Passed | Read | Poorest |', '| --- | --- | --- | --- | --- |']
    for k in sorted((k for k in kits if k.get('score')), key=lambda k: (-at_bar(k['score']), -k['score']['is'])):
        s = k['score']; o.append(f"| {k['name']} | {s['is']:g}{'' if at_bar(s) else ', under the bar' if s['is'] < BAR else ', not all passed'} | {str(s['passed']) + ' of ' + str(s['of']) if 'of' in s else s['from']} | {s['at']} | {', '.join(f'{n} {v:g}' for n, v in list((s.get('short') or {}).items())[:4])} |")
    o += ['', 'Never scored: ' + ', '.join(k['name'] for k in kits if not k.get('score')) + '.', '']
    for kind, title in KINDS.items():
        rows = [k for k in kits if k['kind'] == kind]
        if not rows:
            continue
        if kind == 'rocks':
            o += [f'## {title}', '', 'Any place may use these. Look here first. Make a new one only where none looks right for the country, by Skyrim\'s methods (`kits/core/lite/rock.py` sculpts one in a second), and add its row the same day.', '',
                  '| Kit | Look | Pieces | Cost, measured | Used by | How to take it |', '| --- | --- | --- | --- | --- | --- |']
            o += [f"| ![{k['name']}]({k['picture']})<br>**{k['name']}** | {k['look']} | {k['pieces']} | {k['cost']} | {', '.join(k['places'])} | {k['take']} |" for k in rows] + ['']
            continue
        o += [f'## {title}', '', '| Kit | Look | State | Places | Cost, measured |' if kind != 'family' else '| Kit | Look | State | Places | Its own |', '| --- | --- | --- | --- | --- |']
        for k in rows:
            pic = f"![{k['name']}]({k['picture']})<br>" if k.get('picture') and (ROOT / 'docs' / k['picture']).is_file() else ''
            pl = k.get('places', [])
            o.append(f"| {pic}**{k['name']}** | {k['look']} | {k['state']}{', `' + k['branch'] + '`' if k.get('branch') else ''} | {len(pl)}{': ' + ', '.join(pl) if 0 < len(pl) < 5 else ''} | {k.get('cost', '') if kind != 'family' else '; '.join(k.get('own', []))} |")
        o.append('')
    o += ['## What each kit takes, read from its code', '', '| Kit | a. Code it uses | a. Copies still its own | b. Recipes it uses | c. Methods it uses | Still makes for itself |', '| --- | --- | --- | --- | --- | --- |']
    low = {'mesh', 'nif', 'dds', 'shade', 'collide', 'show', 'inside', 'zoom'}
    for k, l, ref in seen:
        lite = l.takes('lite')
        still = '; '.join(f'{j} ({len(f)})' for _, j, f, _ in uptake(l))
        o.append(f"| {k['name']} | {', '.join(sorted(set(lite) & low)) or 'none'} | {', '.join(sorted(l.own('code'))) or 'none'} | {', '.join(sorted(l.takes('sheets'))) or 'none'} | {', '.join(sorted(set(lite) - low)) or 'none'} | {still or 'nothing'} |")
    o += ['', 'The last column counts functions whose names say they do a job a shared file does. `python tools/register.py uptake <kit>` lists them with their lines and the file to use.', '', '## What each city lends to other places', '', *(f"* **{k['name']}**: {'; '.join(k['lends'])}." for k in kits if k.get('lends')), '',
          '## What is each kit\'s own, and never copied whole', '']
    o += [f"* **{k['name']}**: {'; '.join(k['own'])}." for k in kits if k.get('own') and k['kind'] != 'family']
    return '\n'.join(o) + '\n'


def set_places(kits, designs):
    """Each kit's places, from the designs. A place that is not built from a kit is left on the rows that list it."""
    built = {d['place_id'] for d in designs if d['method'] == 'kit'}
    for k in kits:
        if k['kind'] == 'family':
            uses = {d['place_id'] for d in designs if k['id'] in {re.sub(r' \(.*', '', x.strip()) for x in d.get('kit', '').split(',')}}
            k['places'] = sorted({p for p in k.get('places', []) if p not in built} | uses)
    return kits


def save(kits, file=FILE):
    head = json.loads(Path(file).read_text())
    Path(file).write_text(json.dumps(head | {'kits': kits}, indent=1, ensure_ascii=False) + '\n')


def rows(kit):
    """The faults of fire, plants and cost in a kit's export, where this checkout has one (kits/core/lite/fire.py, plants.py, cost.py), of its
    surfaces (tools/solved.py) and of its spaces (tools/furnished.py)."""
    sys.path[:0] = [str(ROOT / 'kits/core'), str(ROOT / 'tools')]
    import furnished
    import solved
    from lite import cost, fire, plants
    out = []
    for c in sorted({f.split('/')[1] for f in kit.get('folders', []) if f.startswith('cities/')}):
        out += [('b', f"{kit['id']}: {b}") for b in solved.check(c)] + [('bare', f"{kit['id']}: {b}") for b in furnished.check(c)]
    for d in sorted({'/'.join(f.split('/')[:2]) for f in kit.get('folders', []) if f.startswith('cities/')}):
        for what, by in (('fire', fire), ('plant', plants)):
            out += [(what, f"{kit['id']}: {space}: {b}") for space, bad in by.export(ROOT / d / 'draft') if (space == 'outside') == ('interior' not in kit['id']) for b in bad]
        if 'interior' not in kit['id'] and (ROOT / d / 'draft/cost.json').exists():
            out += [('cost', f"{kit['id']}: {b}") for b in cost.faults(d.split('/')[1], ROOT / d / 'draft')]
    return out


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('do', choices=('show', 'check', 'uptake', 'scores', 'gather', 'page', 'places'))
    p.add_argument('kit', nargs='?')
    p.add_argument('--here', action='store_true')
    a = p.parse_args()
    kits = load()
    if a.do in ('scores', 'page', 'show') and not a.here:
        kits = live(kits)
    if a.do == 'scores':
        print('\n'.join(score_lines([k for k in kits if not a.kit or k['id'] == a.kit])))
        return 0
    if a.do == 'gather':
        save(gather(kits))
        return 0
    if a.do == 'places':
        save(set_places(kits, [json.loads(x) for x in Path(a.kit).read_text().splitlines() if x.strip()]))
        return 0
    if a.kit and a.kit not in {k['id'] for k in kits}:
        raise SystemExit(f"No kit {a.kit}. The kits: {', '.join(k['id'] for k in kits)}")
    seen = list(looks(kits, a.here, a.kit))
    if a.do == 'page':
        (ROOT / 'docs/kits.md').write_text(page(kits, seen))
    elif a.do == 'show':
        L = {k['id']: (l, r) for k, l, r in seen}
        for k in kits:
            if not a.kit or k['id'] == a.kit:
                print('\n'.join(lines(k, *L.get(k['id'], ()))))
    elif a.do == 'uptake':
        for k, l, r in seen:
            print(f"{k['name']} at {r}")
            for level, job, fs, use in uptake(l):
                print(f'  {job}: {"; ".join(fs)}. Shared: kits/core/{use}')
    else:
        bad = [f for f in faults(kits, [(k, l) for k, l, _ in seen]) if not a.kit or a.kit in f[1]]
        if a.here and a.kit:
            bad += rows(next(k for k in kits if k['id'] == a.kit))
        for level, s in bad:
            print(f'{level}: {s}')
        owed = sum(len(k.get('owed', [])) for k in kits)
        print(f"{len(kits)} kits, {len(seen)} read from code, {len(bad)} faults, {owed} old copies still to convert")
        return bool(bad)
    return 0


if __name__ == '__main__':
    sys.exit(main())
