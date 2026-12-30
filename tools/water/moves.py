"""Does the water of an export move as water, worked out from its rows without a picture. The checks are those of water-measured.md, section E.

    python tools/water/moves.py cities/<city>/draft [--all]

1 the loop closes: each slide of a sheet is a whole number of tiles, so nothing jumps when it begins again.  2 no bare edge: a sheet's two sides fade out, or lie in the stone it was made to.
3 it runs the right way: falling sheets down, running ones never uphill.  4 the speed is right on every strip of the sheet, inside the measured range of its kind.  5 like sheets that meet (a channel
and the next, a channel and its chute) meet in place, within 20 degrees and a quarter of the speed.  6 two sheets laid on each other differ in layout or in loop.  7 a see-through sheet of ours is no
stronger than .8 at its head's first strip or its foot, and never ends at full strength in the air.  8 what it costs. --all prints every sheet, not the faults alone."""
import argparse, json, math, sys
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT/'kits/core'))
from lite import water, water_own                                   # noqa: E402
U = 70.
# units a second, slowest and fastest of the measured page ("the wanted speeds", and B2 for walls, jets and thick liquids). A held piece answers for its own measured speed times its scale.
RANGE = dict(channel=(66, 262), chute=(86, 499), trickle=(79, 106), sap=(4, 31))


def rows_of(d):
    """{space: (rows in metres, still water)} of a draft: outside, and each room."""
    d = Path(d); out = {}; f = d/'moving_water.json'
    if f.is_file(): out['outside'] = ([dict(r, at=[v/U for v in r['at']], turn=-r['turn'], **({'level': r['level']/U} if r.get('level') is not None else {})) for r in json.loads(f.read_text())['rows']], [])
    for f in sorted(d.glob('rooms/*/room.json')):
        q = json.loads(f.read_text())
        if q.get('moving_water') or q.get('still_water'): out[f.parent.name] = (q.get('moving_water') or [], q.get('still_water') or [])
    return out


def pace(s):
    """(units a second on each strip of a sheet, the way it moves on each, as unit steps) from its corners, its UV and its loop: what the eye will see."""
    P, V = s['P'], s['UV'][..., 1]; d = P[1:]-P[:-1]; n = np.linalg.norm(d, axis=2); dv = V[1:]-V[:-1]; ok = (np.abs(dv) > 1e-6) & (n > 1e-4); v = np.where(ok, n/np.where(ok, dv, 1), np.nan)*s['v'][0]/s['v'][1]*U; return np.abs(v), d/np.maximum(n, 1e-9)[..., None]*np.sign(np.where(ok, v, 1))[..., None]


def check(rows, still=(), say=None):
    bad, ends, cost = [], [], {}
    for r in rows:
        kind = water.HELD.get(r.get('piece'), {}).get('kind') or r['spot'].split('@')[0]; name = f"{r['spot']}, {r.get('piece') or r['model']}"; q = water.HELD.get(r.get('piece')); cost[r['spot']] = cost.get(r['spot'], 0)+(q['draws'] if q else len(r['sheets'])+len(r.get('drops') or [])); L = water.lattices(r); own = not q; T = math.radians(r['turn']); R = np.array([[math.cos(T), -math.sin(T), 0], [math.sin(T), math.cos(T), 0], [0, 0, 1]]); seen = []
        what = 'sap' if own and any(s['look'] == 'sap' for s in L) else 'trickle' if own and not any(s['look'] == 'water' for s in L) else 'chute' if own and any(s['look'] == 'fluid' for s in L) else 'channel'
        if q:
            for s in q['sheets']:
                for k in 'vu':
                    if k in s and abs(s[k]['tiles']-round(s[k]['tiles'])) > .001: bad.append(f'{name}: {s["name"]} slides {s[k]["tiles"]} tiles {k}: it jumps')
        for s in L:
            v, way = pace(s); m = float(np.nanmedian(v)); lo, hi = np.nanpercentile(v, [5, 95]); P = s['P'] @ R.T+np.asarray(r['at'], float); down = float(np.nanmean(way[..., 2])); low = P[-1].mean(0)[2]-P[0].mean(0)[2]
            if say: say(f"{name} | {s['name'].split(':')[-1]} | {s['look']} | {m:.0f} ({lo:.0f} to {hi:.0f}) | loop {s['v'][1]:.2f} s, {s['v'][0]} tile | {'down' if down < -.3 else 'along' if abs(down) < .3 else 'up'}")
            for k in ('v', 'u'):
                if abs(s[k][0]-round(s[k][0])) > .001: bad.append(f'{name}: {s["name"]} slides {s[k][0]} tiles in a loop: it jumps')
            if own:
                a, b = RANGE[what]
                if lo < a*.95 or hi > b*1.05: bad.append(f'{name}: {s["name"]} runs at {lo:.0f} to {hi:.0f} units a second; a {what} runs at {a} to {b}')
                if tr := [t for t in water_own.tracks(s) if abs((t[2][-1]-t[2][0]) % 1) > .001]: bad.append(f'{name}: the file\'s own tracks do not close: {tr}')
                e = s['A'][1:-1, [0, -1]].max(); wide = np.linalg.norm(P[:, -1]-P[:, 0], axis=1).min(); hole = r.get('wide')
                if e > .05 and s['look'] not in ('water',) and hole and wide < hole+.08: bad.append(f'{name}: {s["name"]} shows its edge: it is {wide:.2f} m wide in a bed of {hole}')
                if s['look'] in ('fluid', 'whitefall', 'white', 'glint') and max(s['A'][0].max(), s['A'][-1].max()) > .8: bad.append(f'{name}: {s["name"]} ends at strength {max(s["A"][0].max(), s["A"][-1].max()):.2f}: a bright bar')
            if (kind in ('fall', 'leak', 'spout', 'spray') and down > -.3 or own and low > .02) and s['look'] != 'turns': bad.append(f'{name}: {s["name"]} runs uphill')
            key = (tuple(np.round(s['UV'][[0, -1], :][:, [0, -1]].ravel() % 1, 2)), round(s['v'][1], 2), round(m))
            if key in seen: bad.append(f'{name}: two of its sheets move as one: the same layout and the same loop')
            seen.append(key)
            if own and s['look'] == 'water': ends.append((r['spot'], P[0].mean(0), way[0].mean(0) @ R.T, float(np.nanmean(v[0])), P[-1].mean(0), way[-1].mean(0) @ R.T, float(np.nanmean(v[-1]))))
    for a in ends:
        for b in ends:
            if a[0] != b[0] and np.linalg.norm(a[4]-b[1]) < .5:
                turn = math.degrees(math.acos(np.clip(a[5] @ b[2]/max(np.linalg.norm(a[5])*np.linalg.norm(b[2]), 1e-9), -1, 1))); f = abs(b[3]-a[6])/max(a[6], 1); gap = abs(a[4][2]-b[1][2])
                if say: say(f'{a[0]} meets {b[0]}: {turn:.0f} degrees, {a[6]:.0f} then {b[3]:.0f} units a second, {gap*100:.0f} cm apart in height')
                if turn > 20 or f > .25 or gap > .04: bad.append(f'{a[0]} and {b[0]} do not agree where they meet: {turn:.0f} degrees, {a[6]:.0f} then {b[3]:.0f} units a second, {gap*100:.0f} cm apart in height')
    for s in still:
        if 'low' in s and not 1 <= s['speed'] <= 60: bad.append(f"rising water moves {s['speed']} units a second")
    bad += [f'{k}: {n} draws, over 60' for k, n in cost.items() if n > 60]
    if say: say('draws: '+', '.join(f'{k} {n}' for k, n in cost.items()))
    return bad


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument('draft'); ap.add_argument('--all', action='store_true'); a = ap.parse_args(); n = 0; bad = []
    for k, (R, S) in rows_of(a.draft).items(): n += len(R); bad += [f'{k} {b}' for b in [*water.faults(R, S), *check(R, S, print if a.all else None)]]
    print('\n'.join(bad)); print(f'{n} rows of moving water, {len(bad)} faults'); return bool(bad)


if __name__ == '__main__': sys.exit(main())
