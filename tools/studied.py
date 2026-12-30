"""Every scene and every room of a kit's show was made from a study and held against it: docs/identities/README.md, "The loop of a scene".

    python tools/studied.py check show-<lane>      what is owed; exit 1 while anything is

The list is docs/identities/<lane>/studies/studies.json, one row a study:
  {"of": ["weir-house", "WeirHouse"],            the scenes (their outside) and the rooms that it shows
   "picture": "weir-house.jpg",                  beside the list
   "price": 0.052, "take": "...", "leave": "...",
   "against": "cities/show-<lane>/progress/pairs/weir-house.jpg",    the study and your own render side by side, the last one made
   "verdict": "equal",                           "short" while your render has less detail, depth, wear or life than the study
   "says": "what was short in each round, and what cured it"}
A study dropped after three tries: {"of": [...], "dropped": "why", "against": the study its part was held against instead, "verdict": ...}.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def check(city, root=ROOT):
    lane = city.removeprefix('show-'); f = root/'cities'/city/'scenes.json'; d = root/'docs/identities'/lane/'studies'
    if not f.exists(): return ['no scenes.json']
    scenes = json.loads(f.read_text(encoding='utf-8'))['scenes']
    need = {s['id']: 'the outside of a scene' for s in scenes} | {r: 'a room' for s in scenes for r in s.get('rooms', ())}
    rows = json.loads((d/'studies.json').read_text(encoding='utf-8')) if (d/'studies.json').exists() else []
    out, had = [], {}
    for r in rows:
        for o in r['of']: had[o] = r
        name = ', '.join(r['of'])
        if not r.get('dropped') and not (r.get('picture') and (d/r['picture']).exists()): out.append(f'{name}: its picture is not in {d.relative_to(root)}')
        if not r.get('against') or not (root/r['against']).exists(): out.append(f'{name}: never set side by side with your own render')
        elif r.get('verdict') != 'equal': out.append(f"{name}: still short of its study: {r.get('says', '')}")
    return [f'{n}: {k} without a study' for n, k in need.items() if n not in had] + out


if __name__ == '__main__':
    bad = check(sys.argv[2]); print('\n'.join(bad) or f'{sys.argv[2]}: every scene and room was held against its study'); sys.exit(bool(bad))
