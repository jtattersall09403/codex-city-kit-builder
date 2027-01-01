"""Every scene and every room of a kit's show was made from a study and held against it: docs/identities/README.md, "The loop of a scene".

    python tools/studied.py check show-<lane>      what is owed; exit 1 while anything is

The list is docs/identities/<lane>/studies/studies.json, one row a study:
  {"of": ["weir-house", "WeirHouse"],            the scenes (their outside) and the rooms that it shows
   "picture": "weir-house.jpg",                  beside the list
   "price": 0.052, "take": "...", "leave": "...",
   "against", "close", "verdict", "says"}        written by `tools/closeup.py keep`, from what a fresh reader found in the whole picture and
                                                 in each of its twelve squares; never by hand
For a place, the list is cities/<place>/studies/studies.json, a row for each kept picture there; the kits made before 30 December 2026 have none.
Beside it, own/<scene or room>.json: our own pictures gone over square by square for what is wrong in them (tools/ownlook.py).
A scene or room that had reached its study by the end of 1 January 2027, when that look came in, is done and is not gone over again:
its row says "passed": "<the date it passed>". It is looked at again only where something in it has changed.
A study dropped after three tries: {"of": [...], "dropped": "why", "against": the study its part was held against instead, "verdict": ...}.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

ROOT = Path(__file__).resolve().parents[1]


BEFORE = {'fort-thornmoth', 'gideon', 'highwater', 'teel-fen', 'thorn', 'tsonac', 'ysan', 'dressing', 'rocks', 'shared-pieces'}       # built before the rule


LOOK_CAME_IN = '2027-01-01'


def done(r):
    """It had passed before our own pictures were gone over as a rule: nothing more is asked of it."""
    return r.get('verdict') == 'equal' and '2026' <= str(r.get('passed') or '9') <= LOOK_CAME_IN


def check(city, root=ROOT):
    if city in BEFORE: return []
    import closeup
    import ownlook
    if city.startswith('show-'):
        d = root/'docs/identities'/city.removeprefix('show-')/'studies'; f = root/'cities'/city/'scenes.json'
        if not f.exists(): return ['no scenes.json']
        scenes = json.loads(f.read_text(encoding='utf-8'))['scenes']
        need = {s['id']: 'the outside of a scene' for s in scenes} | {r: 'a room' for s in scenes for r in s.get('rooms', ())}
    else:
        d = root/'cities'/city/'studies'; need = {p.stem: 'a kept study' for p in sorted(d.glob('*.jpg'))}
        if not need: return ['it has no study: docs/studies.md']
    rows = json.loads((d/'studies.json').read_text(encoding='utf-8')) if (d/'studies.json').exists() else []
    out, had = [], {}
    for r in rows:
        for o in r['of']: had[o] = r
        name = ', '.join(r['of'])
        if not r.get('dropped') and not (r.get('picture') and (d/r['picture']).exists()): out.append(f'{name}: its picture is not in {d.relative_to(root)}')
        if not r.get('against') or not (root/r['against']).exists(): out.append(f'{name}: never set side by side with your own render')
        elif r.get('verdict') != 'equal': out.append(f"{name}: still short of its study: {r.get('says', '')}")
        else: out += [f'{name}: {w}' for w in closeup.faults(r, d, root)]
        out += [f'{o}: {w}' for o in r['of'] if o in need and not done(r) for w in ownlook.faults(o, d, r)]
    return [f'{n}: {k} without a study in the list' for n, k in need.items() if n not in had] + out


if __name__ == '__main__':
    bad = check(sys.argv[2]); print('\n'.join(bad) or f'{sys.argv[2]}: every scene and room was held against its study'); sys.exit(bool(bad))
