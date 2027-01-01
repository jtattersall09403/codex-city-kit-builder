"""Furnish a zone from the kit's own set: lay(space, 'C', 'mess', seed=3, full=.7). The space is anything with `things`, `free` and `zones` in the form of docs/furnish-while-building.md.

`settle(space, check)` then works the rows out and moves, turns to another wall or drops whatever does not fit, so what is written is what stands."""
import json
import math
from pathlib import Path
import numpy as np
TABLE = json.loads((Path(__file__).resolve().parents[1]/'core/furnish/table.json').read_text())['pieces']
SET = json.loads(Path(__file__).with_name('furnish.json').read_text())
TALLY = dict(n='nesw', e='eswn', s='swne', w='wnes')


def lay(space, zone, group, seed=0, full=.6, owner='the crew', walls='nesw', held=lambda i: i, hang=1., user=None, dens=.42):
    """Rows for one zone. full: how much of `may` for the floor there is; walls: which sides may be used; hang: how many hung things to a wall."""
    G = SET['groups'][group]; g = np.random.default_rng(seed*101+sum(map(ord, zone))); Z = next(z for z in space.zones if z['zone'] == zone); w, d = Z['hi'][0]-Z['lo'][0], Z['hi'][1]-Z['lo'][1]; n = 0; P = f'zone:{zone}'; pick = lambda q: q[int(g.integers(len(q)))]
    def id_(k): nonlocal n; n += 1; return f'{zone.lower()}{seed}-{k}-{n}'
    def tops(row, i, piece):
        if not row.get('top') and TABLE[piece].get('tops') and row['role'] != 'container': row = dict(row, top=pick([['candle', 'bowl', 'book'], ['bottle', 'bowl', 'candle'], ['crock', 'bread', 'candle'], ['ink', 'book', 'bottle']]), amount='some')
        if row.get('top'): space.things.append(dict(id=f'{i}-on', role='goods', put={'on': i}, goods='household', owner=owner, amount=row.get('amount', 'few'), items=[held(t) for t in row['top']], why='among them '+', '.join(t.split('#')[0].replace('food ', '') for t in row['top'][:4])))
    def one(row, must=False):
        if row.get('goods'): i = id_('goods'); space.things.append(dict(id=i, role='goods', put={'against': pick(walls), 'in': P, 'along': round(float(g.uniform(.05, .95)), 2)}, goods=row['goods'], owner=owner, amount=row.get('amount', 'some'), items=[held(t) for t in row['items']], wide=row['floor'], why=pick(row['why']))); return
        piece = pick(row['pieces']); i = id_(piece.split()[-1]); q = dict(id=i, piece=piece, role=row['role'], why=pick(row['why']))
        if row.get('middle'): q['put'] = {'middle': P, 'faces': ('n' if w >= d else 'e')}
        else: s = [c for c in row.get('sides', walls) if c in walls] or list(walls); q['put'] = {'against': pick(s), 'in': P, 'along': round(float(g.uniform(.05, .95)), 2)}
        if must: q['must'] = True
        if row.get('owner'): q.update(owner=owner, contents=row['contents'], lock=row['lock'])
        if row['role'] in ('bed', 'seat', 'table') and user: q['user'] = user
        space.things.append(q); tops(row, i, piece)
        for k, side in enumerate(('back', 'front')[:len(row.get('seats', ()))]): space.things.append(dict(id=f'{i}-seat{k}', piece=row['seats'][0], role='seat', put={'at': i, 'side': side, 'gap': .12}, why='one side of the table'))
    for row in G['must']: one(row, True)
    want = max(0, round(w*d*dens*full)-len(G['must'])*2); M = list(G['may']); k = 0
    while want > 0 and k < 40: row = M[k % len(M)] if k < len(M) else pick(M); one(row); want -= 2 if row.get('goods') else 1; k += 1
    H = SET['walls'].get(G.get('wall'), []); o = list(g.permutation(len(H)))
    for s in walls:
        L = w if s in 'ns' else d
        for j in range(int(round(L/3.8*hang)) if H else 0):
            if not o: o = list(g.permutation(len(H)))
            piece, why = H[int(o.pop())]; tall = piece in ('hide frame', 'clothes line with washing'); space.things.append(dict(id=id_('hung'), piece=piece, role='dressing', put={'hung': s, 'in': P, 'along': round((j+.5)/max(1, round(L/3.8*hang)), 2), 'height': 1.55} if not tall else {'against': s, 'in': P, 'along': .5}, why=why))
    if G.get('bare'): [space.free.append(dict(id=f'bare-{zone}{s}', at=P, wall=s, why=G['bare'])) for s in 'nesw']


def settle(space, check, rounds=7, drop=False, reason='the lamp, the irons and what is built there are its dressing'):
    """check() gives [(id, words)]. Whatever cannot stand is tried further along its wall, then on the next wall, then left out; a wall still blank is said to be so and why."""
    tries = {}; F = []                                                 # drop: a last look at a whole space: what still fails is left out at once
    for k in range(rounds):
        F = check(); T = {t['id']: t for t in space.things}; bad = []; moved = False
        for i, w in F:                                                  # what must stand wins: the other gives way where the words name one that may
            if i not in T: continue
            rival = [q for q in T if q != i and q in w.replace(':', ' ').replace(',', ' ').replace(')', ' ').split()] if T[i].get('must') else []; loose = [q for q in rival if not T[q].get('must')]
            bad += loose or ([] if T[i].get('must') and k < 3 and not rival and not drop else [i])
        for i in dict.fromkeys(bad):
            t = T[i]; p = t['put']; tries[i] = n = tries.get(i, 0)+1; key = 'against' if 'against' in p else 'hung' if 'hung' in p else None; moved = True
            if key and n < 5 and not drop and p[key] in TALLY: p['along'] = round((p.get('along', .5) if isinstance(p.get('along', .5), float) else .5)*1.0+.37, 2) % 1.; p['along'] = round(p['along'], 2); p[key] = TALLY[p[key]][n % 4 if n % 2 == 0 else 0]
            elif t['put'].get('middle') and n < 3: p['faces'] = 'e' if p.get('faces') == 'n' else 'n'
            elif t['put'].get('middle') and not drop: z = next(z for z in space.zones if 'zone:'+z['zone'] == p['middle']); t['put'] = {'against': 's' if z['hi'][0]-z['lo'][0] > z['hi'][1]-z['lo'][1] else 'w', 'in': p['middle'], 'along': .3}; tries[i] = 0; [q['put'].update(side='front') for q in space.things if q['put'].get('at') == i]
            else:
                why = next((w for j, w in F if j == i), '')
                if t.get('must') or drop: print('   left out:', getattr(space, 'name', ''), i, t.get('piece', 'goods'), '-', why[:110], flush=True)
                gone = {i}|{q['id'] for q in space.things if q['put'].get('on') == i or q['put'].get('at') == i}; space.things[:] = [q for q in space.things if q['id'] not in gone]
        if not moved: break
    for i, w in F:
        if i.startswith('zone:') and 'wall is blank' in w: s = w.split('its ')[1][0]; space.free.append(dict(id=f'plain-{i[5:]}{s}', at=i, wall=s, why=reason))
    return check()


FIRE = [('short street bench', 'seat', 'back', .5, ['out of the smoke', 'the long seat, for whoever came first']), ('stool', 'seat', 'left', .5, ['whoever is on watch', 'the cook\'s']), ('firewood', 'store', 'right', .7, ['bunks and props, split for the fire', 'the night\'s wood']), ('stool', 'seat', 'front', .6, ['pulled up by a stranger who was asked to sit', 'nobody\'s in particular'])]


def camp(space, zone, at, seed=0, owner='the crew', held=lambda i: i, more=True, shelter=None):
    """A fire on open ground and what is set down round it: seats, wood, a few things landed or stolen. at: the middle of the fire's bed, on the ground. Everything stands by the fire, so it needs no wall."""
    g = np.random.default_rng(seed); x, y, z = at; f = f'fire{seed}'; space.reserve(f, 'fire', at, 0, (1.1, 1.1, .3)); pick = lambda q: q[int(g.integers(len(q)))]; T = space.things; n = lambda k: f'{f}-{k}'
    for k, (piece, role, side, gap, why) in enumerate(FIRE[:3+(seed % 2)]): T.append(dict(id=n(k), piece=piece, role=role, put={'at': f, 'side': side, 'gap': gap}, why=pick(why), **({'must': True} if k == 0 else {})))
    big = pick(['stack of crates', 'stack of small casks']); T.append(dict(id=n('goods'), piece=big, role='store', put={'at': n(2), 'side': 'right', 'gap': .95}, why=pick(['landed last night', 'off a cart that took the wrong road'])))
    T.append(dict(id=n('cask'), piece='store barrel', role='container', put={'at': n('goods'), 'side': 'left', 'gap': .15}, owner=owner, contents='food', lock=0, why='rainwater'))
    import dress; space.put(dress.hearthring, (x, y, z), .4*seed, seed=seed % 2, section='camp')
    if shelter: space.put(dress.leanto, (x+shelter[0], y+shelter[1], z), shelter[2], seed=seed % 3, row=('linen', 'olive', 'rust')[seed % 3], section='camp')
                                                                          # a slab on two blocks from the ruin is the camp's table
    space.put(dress.ledge, (x-1.75, y+1.75, z), math.pi*.25, wide=1.1, deep=.5, high=.5, section='camp'); space.reserve(n('slab'), 'top', (x-1.75+.18, y+1.75-.18, z), math.pi*.25, (1.0, .42, .5)); T.append(dict(id=n('slab-on'), role='goods', put={'on': n('slab')}, goods='kitchen', owner=owner, amount='some', items=[held(t) for t in ('bread', 'bowl', 'ale', 'iron dagger', 'candle')], why='bread, bowls, ale and a dagger, among them a candle'))
    if more:
        T.append(dict(id=n('sack'), piece=pick(['tied sack', 'sack']), role='store', put={'at': n('goods'), 'side': 'right', 'gap': .12}, why='meal, half used')); T.append(dict(id=n('rope'), piece=pick(['rope coil', 'wide basket']), role='store', put={'at': n(0), 'side': 'left', 'gap': .35}, why='set down by the seat')); T.append(dict(id=n('pallet'), piece='sleeping pallet', role='bed', put={'at': n(0), 'side': 'back', 'gap': 1.0}, why='for whoever has the late watch', user='the watch')); T.append(dict(id=n('small'), piece='small table', role='table', put={'at': n(1), 'side': 'right', 'gap': .5}, why='it was carried a long way to be here'))
        T.append(dict(id=n('small-on'), role='goods', put={'on': n('small')}, goods='household', owner=owner, amount='few', items=[held(t) for t in ('bowl', 'ale', 'candle')], why='a bowl, ale and a candle'))
    0 and T.append(dict(id=n('on'), role='goods', put={'on': n('goods')}, goods='household', owner=owner, amount='few', items=[held(t) for t in pick([('lantern', 'bottle', 'bread'), ('bread', 'cheese', 'iron dagger'), ('hammer', 'lantern', 'ale')])], why='a lantern, something to eat, something to drink'))
    [space.free.append(dict(id=f'open-{zone}{s}', at=f'zone:{zone}', wall=s, why='it is open ground')) for s in 'nesw']
