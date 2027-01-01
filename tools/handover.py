"""The pictures a hand-over carries, and what a stranger said of each. A hand-over without them is not taken in.

    python tools/handover.py add <city> --picture PATH --eye X,Y,Z --look X,Y,Z [--origin X,Y] --what "Fort, from its jetty"
    python tools/handover.py add <city> --picture PATH --room <slot>
    python tools/handover.py reader <city>                    # the whole message for your own reader subagent
    python tools/handover.py rows <city> FILE                  # its rows, one JSON object a line, as it wrote them
    python tools/handover.py read <city> <picture's file name> good|basic|broken ["which thing, where, what is missing"]
    python tools/handover.py cured <city> <picture's file name> "what was done" --picture NEW
    python tools/handover.py meant <city> <picture's file name> "brief, 4: the last figure has no face"
    python tools/handover.py check <city or draft folder>      # --rooms where the outside is another branch's to hand over

The list is `cities/<city>/draft/seen.json`. `add` writes down which pieces stand in the picture: every one at least 4 m
long, within 45 m of the eye and in front of it. `check` then says which big pieces, and which rooms, stand in no picture,
which picture nobody has read, which one is broken, and which was found basic and neither cured nor answered. How many read
as good is no gate: readers find faults, they do not rule on look. Basic is a fault to cure first; a mark that is left after a
cure is taste. `cured --picture NEW` has the new picture read again; `meant` answers a finding about a stand-in or a thing
the brief means so, with the brief's line, and leaves the reading as it is. Broken fails: cure it, or, where what is left is
real but small, ask for the lead's ruling, written with `left`; no session gives it to itself. Eye and look are in the placings'
own frame (game units), or in kit metres when --origin gives the world position of the kit's 0, 0.
`check` also walks the last export and prints where a foot sinks or something undrawn stops it; those lines fail nothing. For a kit's show it then
walks every stair, door and passage with the body of Skyrim's player and holds every fitting against its wall (kits/core/lite/layout.py); those lines do.
`add` takes no picture of a room or a place whose spaces stand bare, and `check` fails while a solved material is laid another
way (tools/solved.py) or a built space is not furnished (tools/furnished.py). These are working pictures for the reader. The
ones people are shown are drawn on the game's side, with the game's own pieces in place.
The reader is a subagent the session starts itself, with the message `reader` prints and nothing else: not the place's name,
not the brief, not what was hard. Nobody else's verdict is waited for (docs/handover.md).
"""
import argparse
import json
import math
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / 'tools') not in sys.path: sys.path.append(str(ROOT / 'tools'))
import main_check; main_check.on()                                              # no push to main without its check
KNOWN = ('docs/images/kits/thorn.jpg', 'docs/images/kits/tsonac.jpg')          # finished work, set unnamed among the rest: they prove the reader's eye
UNITS, BIG, FAR, WIDE = 70, 4 * 70, 45 * 70, math.cos(math.radians(50))


def folder(city):
    p = Path(city)
    return p if (p / 'bases.json').is_file() or (p / 'rooms').is_dir() else ROOT / 'cities' / city / 'draft'


def load(draft):
    f = draft / 'seen.json'
    return json.loads(f.read_text(encoding='utf-8')) if f.is_file() else []


def save(draft, rows):
    (draft / 'seen.json').write_text('[\n' + ',\n'.join(json.dumps(r, ensure_ascii=False) for r in rows) + '\n]\n', encoding='utf-8')


def big(draft):
    """{id: (name, section, x, y, z, half its length)} of the pieces long enough to be a building, a wall or a landmark."""
    if not (draft / 'bases.json').is_file() and not any((draft / r).exists() for r in ('refs.jsonl', 'refs')): return {}        # rooms alone: a branch that builds the insides only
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


def faults(draft, inside=False):
    rows, out = load(draft), []
    if inside: rows = [r for r in rows if r.get('room')]
    seen = {i for r in rows for i in r.get('saw', ())}; missing = {}
    for i, p in ({} if inside else big(draft)).items():
        if i not in seen: missing.setdefault(p[1] or p[0], []).append(p[0])
    out += [f"in no picture: {s}: {', '.join(sorted(set(k))[:4])}{' and more' if len(set(k)) > 4 else ''}" for s, k in sorted(missing.items())]
    rooms = {p.parent.name for p in draft.glob('rooms/*/room.json')} - {r.get('room') for r in rows}
    out += [f'room in no picture: {r}' for r in sorted(rooms)]
    for r in rows:
        if not r.get('read'): out.append(f"{r['picture']}: no stranger has read it")
        elif r.get('left'): continue
        elif r['read'] == 'broken' or r['read'] == 'basic' and not r.get('meant') and not r.get('was'): out.append(f"{r['picture']}: {r['read']}: {r.get('says', '')}")
    return out if rows else ['no pictures: seen.json is not there'] + out


KIND = {r[0]: r[1:] for r in ([c.strip() for c in l.strip('| \n').split('|')] for l in (ROOT / 'docs/rooms-for-furnishing.md').read_text(encoding='utf-8')
        .partition('## How full a room is')[2].partition('\n## ')[0].splitlines() if l.startswith('|')) if len(r) == 7 and r[0][0] not in 'K-'}


def city_of(draft):
    """The city a draft folder belongs to, or None for one that stands elsewhere."""
    p = Path(draft).resolve()
    return p.parent.name if p.name == 'draft' and p.parent.parent.name == 'cities' else None


def rules(draft):
    """The two rules of docs/solved-materials.md and docs/furnish-while-building.md: every surface from the library, every built space furnished."""
    import furnished, loose, scores, shared, solved, studied
    city = city_of(draft)
    owed = ['study: ' + b for b in studied.check(city)] + scores.faults(city) if city and (ROOT / 'cities' / city).is_dir() else []
    owed += ['for everyone: ' + p + ' is not on main: python tools/shared.py send' for p in shared.owed()] if city and city.startswith('show-') else []
    owed += ['to take: ' + b for b in loose.check(city)] if city and city.startswith('show-') else []
    return owed if city is None or not (ROOT / 'cities' / city).is_dir() else ['material: ' + b for b in solved.check(city)] + ['bare: ' + b for b in furnished.check(city)] + owed


def not_shown(draft, room=None):
    """Why a picture is not taken yet: the room, or a space outside, stands bare."""
    import furnished
    owed = (furnished.owed_of(city_of(draft)) or {}).get('spaces', ())
    F = [draft / 'rooms' / room] if room else sorted(p.parent for p in draft.glob('outdoors/*/room.json'))
    read = lambda d: json.loads((d / 'furnish.json').read_text(encoding='utf-8')) if (d / 'furnish.json').is_file() else None
    return [f'{d.name}: {w}' for d in F if d.name not in owed for w in furnished.bare(read(d))]


def costs(city, draft):
    """What the last export breaks of docs/cost.md's budget: a place over it is not handed over."""
    if not any((Path(draft)/r).exists() for r in ('refs.jsonl', 'refs')): return []        # rooms alone: they have checks of their own
    if not (Path(draft)/'cost.json').exists(): return [f'no {city} cost.json: export with the shared nif.write of main, which writes it']
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'kits/core'))
    from lite import cost
    return ['cost: '+b for b in cost.faults(city, draft)]


def walk(draft):
    """Prints where a walker of the last export sinks or is stopped by nothing drawn (kits/core/lite/walked.py). To look at, never a gate: a solid a little
    over a parapet or a ledge nobody climbs is meant. So a walk that cannot be made says so and stops nothing."""
    if not (Path(draft)/'refs.jsonl').exists() or not (Path(draft)/'Data').is_dir(): print('the walk: not made, no export of an outside is here'); return
    sys.path.insert(0, str(ROOT/'kits/core'))
    print('the walk, each line to look at: cure what a player meets, and leave what is meant', flush=True)
    try:
        from lite import walked
        walked.main([str(Path(draft).resolve())])
    except Exception as e: print(f'the walk: not made, {type(e).__name__}: {e}')


def layout(city, draft):
    """What stops or squeezes a player in a kit's show, and what hangs off its wall (kits/core/lite/layout.py): each line a red, with its cure. The twelve kits' shows alone:
    the places that are in the game already stay as they are."""
    if city is None or not city.startswith('show-'): return []
    if not (Path(draft)/'Data').is_dir(): return ['layout: nobody has walked it: no models in draft/Data, build first or `tools/export.py take`']
    sys.path.insert(0, str(ROOT/'kits/core'))
    from lite import layout as ways
    return ['layout: '+b for b in ways.faults(Path(draft).parent)]


def message(draft):
    """The reader's whole message: each unread picture with its kind of place, the yardsticks, the form of a row."""
    rows = [r for r in load(draft) if not r.get('read')]; kinds = sorted({r['kind'] for r in rows if r.get('kind') in KIND})
    if not rows: return ''
    table = ''.join(f"\n- {k}: furniture and containers to 10 m2 of floor {KIND[k][0]}, floor covered {KIND[k][1]}, walls used {KIND[k][2]}, things hung to 10 m of wall {KIND[k][3]}, small things to 10 m2 {KIND[k][4]}" for k in kinds)
    return f"""You are shown pictures of places in a fantasy role playing game, as a player on foot sees them. You know nothing else about them, and you need nothing else. The bar is the finished towns and rooms of Skyrim.

Open every picture at full size. Cut it in tiles (three by three, or closer where there is much in it) and look at each tile by itself. First write down what the tile shows; only then judge it. Look for:
1. Broken: a thing that floats, sinks or goes through another; a hole, or daylight where a wall should be; a missing face; a picture stretched, smeared or repeated; a thing lying down that is made to hang.
2. Basic form: a plain box, a bare plane, a straight edge with no trim, joint, thickness or wear; the same thing again and again in the same pose; a roof, stair or rail without its parts.
3. Basic materials: one flat colour, noise in place of stone, wood or cloth; grain that runs the wrong way; no wet, worn or dirty places.
4. Empty: bare floor and bare walls where someone lives or works. {'Skyrim measures, the middle room of each kind (barest tenth in brackets):' + table if kinds else ''}
5. Not itself: after one look, say what the place is and what is done there. If you cannot tell, that is a finding.
For everything you call basic, say what makes it so: which surface, edge or join, and what a finished one would have there. "Looks plain" is no finding. Judge form and material, not the plain light and the bare land round a place, which are the preview's own. "good" means it could stand in a finished game as it is, small faults and all; "basic" that a player would take it for unfinished work.
One thing seen twice is one finding. Do not judge taste, and do not praise.

The pictures:
""" + '\n'.join(f"- {r['picture']}: {r.get('kind') or ('a room' if r.get('room') else 'outdoors')}" for r in [*rows, *(dict(picture=k) for k in KNOWN)]) + """

Answer with one JSON object on a line for each picture, and nothing else:
{"picture": "<file name>", "read": "good" | "basic" | "broken", "says": "<what the place is, in a few words>. <each finding: which thing, where in the picture, what is missing or wrong>"}"""


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); sub = ap.add_subparsers(dest='do', required=True)
    three = lambda s: [float(v) for v in s.split(',')]
    p = sub.add_parser('add'); p.add_argument('city'); p.add_argument('--picture', required=True); p.add_argument('--eye', type=three); p.add_argument('--look', type=three)
    p.add_argument('--origin', type=three); p.add_argument('--room'); p.add_argument('--what', default='')
    p.add_argument('--kind', default='', help='the kind of place in a word or two; for a room, a row of docs/rooms-for-furnishing.md: ' + ', '.join(KIND))
    p = sub.add_parser('read'); p.add_argument('city'); p.add_argument('name'); p.add_argument('verdict', choices=('good', 'basic', 'broken')); p.add_argument('says', nargs='?', default='')
    p = sub.add_parser('cured'); p.add_argument('city'); p.add_argument('name'); p.add_argument('how'); p.add_argument('--picture')
    p = sub.add_parser('reader'); p.add_argument('city')
    p = sub.add_parser('rows'); p.add_argument('city'); p.add_argument('file', type=Path)
    p = sub.add_parser('meant'); p.add_argument('city'); p.add_argument('name'); p.add_argument('why')
    p = sub.add_parser('left', help='for the owner\'s side alone: a real but small mark that stays'); p.add_argument('city'); p.add_argument('name'); p.add_argument('ruling')
    p = sub.add_parser('check'); p.add_argument('city')
    p.add_argument('--rooms', action='store_true', help='the rooms alone: the outside is another branch\'s to hand over')
    a = ap.parse_args(argv); draft = folder(a.city); rows = load(draft)
    if a.do == 'check':
        if not a.rooms: walk(draft)
        got = faults(draft, a.rooms)+rules(draft)+([] if a.rooms else costs(a.city, draft))+layout(city_of(draft), draft); print('\n'.join(got) or f'{len(rows)} pictures, every big piece and room in one, every one read'); return bool(got)
    if a.do == 'reader':
        print(message(draft) or 'every picture has been read'); return 0
    if a.do == 'rows':
        by, got = {Path(r['picture']).name: r for r in rows}, [json.loads(l) for l in a.file.read_text(encoding='utf-8').splitlines() if l.strip().startswith('{')]
        names, strict = {Path(k).name for k in KNOWN}, 0
        for g in got:
            if Path(g['picture']).name in names: strict += g['read'] != 'good'; continue
            r = by.get(Path(g['picture']).name)
            if r is None or g['read'] not in ('good', 'basic', 'broken') or (g['read'] != 'good' and not g.get('says')): ap.error(f'not a row: {g}')
            r.update(read=g['read'], says=g.get('says', '')); r.pop('meant', None); r.pop('left', None)
        if strict == len(names): print('This reader calls two finished cities basic too. Take its findings; start one other reader for the marks.')
        save(draft, rows); print(f"{len(got)} rows; to cure: {sum(g['read'] != 'good' for g in got)}"); return 0
    if a.do == 'add':
        if bad := not_shown(draft, a.room): print('No picture is taken of a bare space. Furnish it first:\n  ' + '\n  '.join(bad)); return 1
        row = dict(picture=a.picture, what=a.what, **(dict(kind=a.kind) if a.kind else {}))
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
            hit[0].update(read=a.verdict, says=a.says); hit[0].pop('meant', None); hit[0].pop('left', None)
        elif a.do == 'meant': hit[0].update(meant=a.why)
        elif a.do == 'left':
            if not re.match(r'lead, \d{4}-\d\d-\d\d: \S.{15,}', a.ruling): ap.error('write "lead, <date>: <why it is small>": it is the lead\'s to give, never a session\'s own')
            if re.search(r'\b(holes?|inside out|see[- ]through|float\w*|strand\w*|falls? through|blocked)\b', a.ruling, re.I): ap.error('a hole, a side that is missing, a floating piece or one that stops a player is cured, never left')
            hit[0].update(left=a.ruling)
        else:
            r = hit[0]; r['was'] = r.get('was', []) + [dict(picture=r['picture'], read=r.get('read'), says=r.get('says', ''), cured=a.how)]
            r.update(picture=a.picture or r['picture']); r.pop('read', None); r.pop('says', None)
    save(draft, rows); return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
