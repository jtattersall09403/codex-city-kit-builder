"""The pictures a hand-over carries, and what a stranger said of each. A hand-over without them is not taken in.

    python tools/handover.py add <city> --picture PATH --eye X,Y,Z --look X,Y,Z [--origin X,Y] --what "Fort, from its jetty"
    python tools/handover.py add <city> --picture PATH --room <slot>
    python tools/handover.py read <city> <picture's file name> good|basic|broken ["which thing, where, what is missing"]
    python tools/handover.py cured <city> <picture's file name> "what was done" [--picture NEW]
    python tools/handover.py check <city or draft folder>

The list is `cities/<city>/draft/seen.json`. `add` writes down which pieces stand in the picture: every one at least 4 m
long, within 45 m of the eye and in front of it. `check` then says which big pieces, and which rooms, stand in no picture,
which picture nobody has read, and which one was found basic or broken and is not cured. Eye and look are in the placings'
own frame (game units), or in kit metres when --origin gives the world position of the kit's 0, 0.
The reader is an agent of its own that is told nothing: not the place, not the brief, not what was hard.
"""
import argparse
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
UNITS, BIG, FAR, WIDE = 70, 4 * 70, 45 * 70, math.cos(math.radians(50))


def folder(city):
    p = Path(city)
    return p if (p / 'bases.json').is_file() else ROOT / 'cities' / city / 'draft'


def load(draft):
    f = draft / 'seen.json'
    return json.loads(f.read_text(encoding='utf-8')) if f.is_file() else []


def save(draft, rows):
    (draft / 'seen.json').write_text('[\n' + ',\n'.join(json.dumps(r, ensure_ascii=False) for r in rows) + '\n]\n', encoding='utf-8')


def big(draft):
    """{id: (name, section, x, y, z, half its length)} of the pieces long enough to be a building, a wall or a landmark."""
    bases = json.loads((draft / 'bases.json').read_text(encoding='utf-8')); out = {}
    for f in [draft / 'refs.jsonl', *sorted((draft / 'refs').glob('*.jsonl'))]:
        for line in f.read_text(encoding='utf-8').splitlines() if f.is_file() else ():
            r = json.loads(line); key = r.get('key') or r['base'].split(':')[-1]; b = bases.get(key)
            if not b: continue
            s = r.get('scale', 1); lo, hi = b['obnd'][:3], b['obnd'][3:]; size = max(h - l for l, h in zip(lo, hi)) * s
            if size < BIG or r.get('section') == 'occlusion': continue
            a = r.get('turn', r.get('rz', 0)); c = [(l + h) / 2 * s for l, h in zip(lo, hi)]; x, y, z = r['pos']
            out[r['id']] = (key, r.get('section', ''), x + c[0] * math.cos(a) + c[1] * math.sin(a), y - c[0] * math.sin(a) + c[1] * math.cos(a), z + c[2], size / 2)
    return out


def saw(pieces, eye, look):
    d = [b - a for a, b in zip(eye, look)]; n = math.hypot(*d); out = []
    for i, (_, _, x, y, z, half) in pieces.items():
        v = (x - eye[0], y - eye[1], z - eye[2]); r = math.hypot(*v)
        if r < half or (r - half < FAR and sum(p * q for p, q in zip(v, d)) > WIDE * r * n): out.append(i)
    return sorted(out)


def faults(draft):
    rows, out = load(draft), []
    seen = {i for r in rows for i in r.get('saw', ())}; missing = {}
    for i, p in big(draft).items():
        if i not in seen: missing.setdefault(p[1] or p[0], []).append(p[0])
    out += [f"in no picture: {s}: {', '.join(sorted(set(k))[:4])}{' and more' if len(set(k)) > 4 else ''}" for s, k in sorted(missing.items())]
    rooms = ({p.parent.name for p in draft.glob('rooms/*/room.json')} | {p.stem for p in draft.parent.glob('rooms/*.json') if draft.name == 'draft'}) - {r.get('room') for r in rows}          # a city writes its rooms in either place
    out += [f'room in no picture: {r}' for r in sorted(rooms)]
    for r in rows:
        if not r.get('read'): out.append(f"{r['picture']}: no stranger has read it")
        elif r['read'] != 'good' and not r.get('cured'): out.append(f"{r['picture']}: {r['read']}: {r.get('says', '')}")
    return out if rows else ['no pictures: seen.json is not there'] + out


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); sub = ap.add_subparsers(dest='do', required=True)
    three = lambda s: [float(v) for v in s.split(',')]
    p = sub.add_parser('add'); p.add_argument('city'); p.add_argument('--picture', required=True); p.add_argument('--eye', type=three); p.add_argument('--look', type=three)
    p.add_argument('--origin', type=three); p.add_argument('--room'); p.add_argument('--what', default='')
    p = sub.add_parser('read'); p.add_argument('city'); p.add_argument('name'); p.add_argument('verdict', choices=('good', 'basic', 'broken')); p.add_argument('says', nargs='?', default='')
    p = sub.add_parser('cured'); p.add_argument('city'); p.add_argument('name'); p.add_argument('how'); p.add_argument('--picture')
    p = sub.add_parser('check'); p.add_argument('city')
    a = ap.parse_args(argv); draft = folder(a.city); rows = load(draft)
    if a.do == 'check':
        got = faults(draft); print('\n'.join(got) or f'{len(rows)} pictures, every big piece and room in one, every one read'); return bool(got)
    if a.do == 'add':
        row = dict(picture=a.picture, what=a.what)
        if a.room: row['room'] = a.room
        elif a.eye and a.look:
            at = (lambda q: [q[0] * UNITS + a.origin[0], q[1] * UNITS + a.origin[1], q[2] * UNITS]) if a.origin else (lambda q: q)
            row['saw'] = saw(big(draft), at(a.eye), at(a.look))
        else: ap.error('a picture needs --eye and --look, or --room')
        rows = [r for r in rows if r['picture'] != a.picture] + [row]; print(f"{len(row.get('saw', ()))} big pieces stand in it" if 'saw' in row else row['room'])
    else:
        hit = [r for r in rows if Path(r['picture']).name == Path(a.name).name]
        if not hit: ap.error(f'no picture {a.name}')
        if a.do == 'read':
            if a.verdict != 'good' and not a.says: ap.error('say which thing, where, and what is missing')
            hit[0].update(read=a.verdict, says=a.says); hit[0].pop('cured', None)
        else: hit[0].update(cured=a.how, **(dict(picture=a.picture) if a.picture else {}))
    save(draft, rows); return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
