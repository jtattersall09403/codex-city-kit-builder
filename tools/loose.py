"""Whatever looks as if a player could pick it up, can be: docs/identities/README.md, "What a player can take".

    python tools/loose.py like WORD... [--kind weapon]     what the held things of that name weigh and cost; a weapon's class, damage, speed, reach
    python tools/loose.py check show-<lane>                what is owed; exit 1 while anything is

Two files are checked.

`cities/show-<lane>/takeable.json`, from a reader who is shown a picture and asked only: "Name every thing here that you would expect to
pick up and put in your bag." One row a thing: {"picture": "...", "where": "WeirHouse" (the room, or the scene for its outside),
"thing": "a coil of rope on the peg", and one of
  "item": "Skyrim.esm:0747FB"      the held thing that is laid there by a goods row
  "item": "<kit>:<id>"             a new item of kits/<kit>/items.json that is laid there
  "fixed": "why it is plainly part of the building, hung up as a tool or a rope is, or too big to carry"}
Hung herbs, garlic, fish and game are harvested where they hang: their "item" is a held plant that hangs, or a new one of kind harvest.
A picture in which nobody would take anything has one row: {"picture", "where", "none": true}.

`kits/<kit>/items.json`, a list of the new items: {"id", "name", "kind": "misc|food|ingredient|book|weapon|harvest", "model", "size": [w, d, h] metres,
"weight", "value", "like": [ids of two or more held things of its sort], "why": "which held ones were tried, and why none serves"}.
Weight and value lie inside what its kin have. A weapon says besides "on_purpose": why this people needs a weapon of its own, and
"base": the held weapon it works as: its class, speed, reach, damage and keywords are taken from that one, and its longest side is
within a tenth of it. A harvest row (a bunch of herbs, a hung fish) has "gives", the held ingredient or food
it yields, in place of weight, value and like. Armour and clothes are never made."""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
F = 'kits/core/furnish/'
KINDS = 'misc', 'food', 'ingredient', 'book', 'weapon', 'harvest'
HANGS = {f'Skyrim.esm:{k}' for k in ('034D30', '034D2D', '034D2C', '038B0F', '038B0E', '038B0D', '038B0C')}      # harvested where they hang
FROM_BASE = 'anim', 'speed', 'reach', 'damage', 'keywords'


def lines(p):
    return [json.loads(x) for x in p.read_text(encoding='utf-8').splitlines() if x.strip()]


def books(root=ROOT):
    """The ids of the real books that are chosen by title."""
    p = root/F/'books.jsonl'
    return {r['id'] for r in lines(p)} if p.exists() else set()


def item(r, worth, size):
    """What is wrong with one new item. `worth`: {id: row}; `size`: {id: longest side in metres}."""
    out, kin = [], [worth[k] for k in r.get('like', ()) if k in worth]
    if r.get('kind') not in KINDS: return [f"the kind {r.get('kind')!r} is not one of {', '.join(KINDS)}: armour and clothes are not made"]
    out += [f'no `{k}`' for k in ('id', 'name', 'model', 'size', 'why') if not r.get(k)]
    if r['kind'] == 'harvest': return out+([] if worth.get(r.get('gives'), {}).get('kind') in ('ingredient', 'food', 'food or potion') else ['`gives` is no held ingredient or food (tools/loose.py like WORD)'])
    if len(kin) < 2: out.append('`like` needs two or more held things of its sort that are in worth.jsonl (tools/loose.py like WORD)')
    for k in ('weight', 'value'):
        v = r.get(k)
        if not isinstance(v, (int, float)): out.append(f'no `{k}`')
        elif len(kin) >= 2 and not min(q[k] for q in kin) <= v <= max(q[k] for q in kin):
            out.append(f"its {k} {v} is outside its kin's, {min(q[k] for q in kin)} to {max(q[k] for q in kin)}")
    if r['kind'] == 'weapon':
        b = worth.get(r.get('base'))
        if not r.get('on_purpose'): out.append('a weapon is made on purpose or not at all: say why in `on_purpose`')
        if not b or not b.get('anim'): return out+['`base` is no held weapon that is swung, drawn or thrown (tools/loose.py like WORD --kind weapon)']
        out += [f"its {k} is not its base's, {b.get(k)}" for k in FROM_BASE if k in r and r[k] != b.get(k)]
        if r.get('size') and r['base'] in size and abs(max(r['size'])/size[r['base']]-1) > .1: out.append(f"it is {max(r['size'])} m long and its base {size[r['base']]:.2f}: the swing and the hit are the base's")
    return out


def check(city, root=ROOT):
    worth = {r['id']: r for r in lines(root/F/'worth.jsonl')}
    held = HANGS | books(root) | set(worth) | set(json.loads((root/F/'held.json').read_text(encoding='utf-8'))['things']) | {r['id'] for r in lines(root/F/'measures.jsonl')}
    size = {r['id']: max(h-l for l, h in zip(r['lo'], r['hi'])) for r in lines(root/F/'measures.jsonl')}
    new, out = set(), []
    for f in sorted((root/'kits').glob('*/items.json')):
        for r in json.loads(f.read_text(encoding='utf-8')):
            k = f"{f.parent.name}:{r.get('id')}"; new.add(k); out += [f'{k}: {w}' for w in item(r, worth, size)]
    d = root/'cities'/city; scenes = json.loads((d/'scenes.json').read_text(encoding='utf-8'))['scenes']
    f = d/'takeable.json'; rows = json.loads(f.read_text(encoding='utf-8')) if f.exists() else []
    need = {s['id'] for s in scenes} | {r for s in scenes for r in s.get('rooms', ())}
    out += [f'{n}: no reader has said what a player would take there' for n in sorted(need-{r.get('where') for r in rows})]
    for r in rows:
        if r.get('none') or len(str(r.get('fixed', ''))) > 7 or r.get('item') in held or r.get('item') in new: continue
        out.append(f"{r.get('where')}: {r.get('thing')} looks as if one could take it, and " + (f"{r['item']} is no item we have" if r.get('item') else 'nobody can'))
    return out


if __name__ == '__main__':
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('do', choices=('like', 'check')); a.add_argument('word', nargs='+'); a.add_argument('--kind')
    a = a.parse_args()
    if a.do == 'like':
        for r in lines(ROOT/F/'worth.jsonl'):
            if all(w.lower() in r['name'] for w in a.word) and a.kind in (None, r['kind']):
                print(f"{r['id']:44}{r['name'][:34]:36}{r['kind']:15}weight {r['weight']:<7}value {r['value']:<6}" + (f"{r['anim']}, damage {r['damage']}, speed {r['speed']}, reach {r['reach']}" if r.get('anim') else ''))
        sys.exit()
    bad = check(a.word[0]); print('\n'.join(bad) or f'{a.word[0]}: all that looks as if one could take it, one can'); sys.exit(bool(bad))
