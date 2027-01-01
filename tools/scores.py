"""How good every kit is: its latest score, in its row of kits/register.json, written by the tools that make a score and never by hand.

    python tools/scores.py show-<lane>|<place>     writes the score of each kit of that show from its latest readings (closeup.py keep does it by itself)
    python tools/register.py scores                every kit's score, each from the branch it is made on

A scene or room scores the lower of its two figures: the whole picture, and the mean of its squares (tools/closeup.py), each a per cent of its
study's quality and detail. A kit's score is the mean of its show's scenes and rooms. 95 is the bar, and a kit is at it only when every one of them
has passed. In the row:
  "score": {"is": 84.4, "passed": 0, "of": 16, "unread": [...], "short": {"ChimeGallery": 65.9, ...}, "at": "2027-01-01", "from": "cities/show-kothringi"}
`short` is the work that is left, poorest first. A kit that was judged another way (the cities in the game, by their place's figures) says so in
`from` and has no list. A kit with no score was never read: the first work on it is a reading.
"""
import datetime
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BAR = 95


def folder(city, root=ROOT):
    return Path(root)/(f"docs/identities/{city.removeprefix('show-')}/studies" if city.startswith('show-') else f'cities/{city}/studies')


def city_of(table):
    """Whose list of studies this is."""
    p = Path(table).resolve().parent.parent
    return f'show-{p.name}' if p.parent.name == 'identities' else p.name


def reading(f):
    """A kept form: (the whole, the mean of the squares that count)."""
    from closeup import score
    num = lambda v: isinstance(v, (int, float)) and not isinstance(v, bool)
    n = [score(r) for r in f['squares'] if num(score(r))]; w = score(f['whole'])
    return (w, sum(n)/len(n)) if n and num(w) else None


def of(city, root=ROOT):
    """The score as the readings in this checkout give it, or None where nothing was read."""
    d = folder(city, root); t = d/'studies.json'; s = Path(root)/'cities'/city/'scenes.json'
    if not t.is_file() or not (d/'close').is_dir(): return None
    rows = json.loads(t.read_text(encoding='utf-8')); got, ok = {}, {}
    for r in rows:
        p = d/str(r.get('close') or 'none'); v = reading(json.loads(p.read_text(encoding='utf-8'))) if p.is_file() else None
        for o in r['of']:
            if v: got[o] = min([round(min(v), 1)]+([got[o]] if o in got else []))           # two studies of one room: the poorer counts
            ok[o] = ok.get(o, True) and r.get('verdict') == 'equal' and bool(v)
    need = [n for c in json.loads(s.read_text(encoding='utf-8'))['scenes'] for n in (c['id'], *c.get('rooms', ()))] if s.is_file() else list(ok)
    have = [n for n in need if n in got]
    if not have: return None
    return {'is': round(sum(got[n] for n in have)/len(have), 1), 'passed': sum(ok[n] for n in have), 'of': len(need), 'unread': [n for n in need if n not in got],
            'short': dict(sorted(((n, got[n]) for n in have if not ok[n]), key=lambda x: x[1])), 'from': f'cities/{city}'}


def rows_of(city, kits):
    """The kits a show stands for: those with its folder, and those made on its branch."""
    return [k for k in kits if f'cities/{city}' in (k.get('folders') or []) or city.startswith('show-') and k.get('branch') == f"kits/id-{city.removeprefix('show-')}"]


def at_bar(score):
    return bool(score) and (score['passed'] == score['of'] if 'of' in score else score['is'] >= BAR)


def words(score):
    """One line for whoever comes to use the kit."""
    if not score: return 'NEVER SCORED: read it first, then bring it to 95'
    n = f", {score['passed']} of {score['of']} scenes and rooms passed" if 'of' in score else f" ({score['from']})"
    return f"{score['is']:g} of 100{n}, {score['at']}: "+('at the bar' if at_bar(score) else 'UNDER 95, bring it up' if score['is'] < BAR else f"{score['of']-score['passed']} not passed yet, bring them to 95")


def write(city, root=ROOT, today=None):
    """Puts the score into the row of every kit of the show. Returns their ids."""
    p = Path(root)/'kits/register.json'; new = of(city, root)
    if not new or not p.is_file(): return []
    reg = json.loads(p.read_text(encoding='utf-8')); mine = rows_of(city, reg['kits'])
    for k in mine:
        if {f: v for f, v in (k.get('score') or {}).items() if f != 'at'} != new: k['score'] = new | {'at': today or datetime.date.today().isoformat()}
    p.write_text(json.dumps(reg, indent=1, ensure_ascii=False)+'\n', encoding='utf-8')
    return [k['id'] for k in mine]


def told(table, root=ROOT):
    """After a reading was kept: the register follows, and says so."""
    city = city_of(table); ids = write(city, root)
    if of(city, root): print(f"the register of kits has it: {', '.join(ids)}" if ids else f'NO KIT in kits/register.json has cities/{city} in its `folders`: give the kit its row, then python tools/scores.py {city}')


def faults(city, root=ROOT):
    """A score that the readings no longer give, or that nobody wrote down."""
    new = of(city, root); p = Path(root)/'kits/register.json'
    if not new or not p.is_file(): return []
    mine = rows_of(city, json.loads(p.read_text(encoding='utf-8'))['kits']); cure = f'python tools/scores.py {city}'
    if not mine: return [f'score: no kit in the register has cities/{city} in its `folders`: give it its row, then {cure}']
    return [f"score: {k['id']} does not say its latest score in the register: {cure}" for k in mine if {f: v for f, v in (k.get('score') or {}).items() if f != 'at'} != new]


if __name__ == '__main__':
    sys.path.insert(0, str(ROOT/'tools'))
    if len(sys.argv) != 2 or sys.argv[1].startswith('-'): raise SystemExit(__doc__)
    ids = write(sys.argv[1]); print(', '.join(ids) or 'nothing read, or no kit of that show in the register'); sys.exit(not ids)
