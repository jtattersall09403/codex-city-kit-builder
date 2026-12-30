"""What one person puts into a settled room by hand: named rows out, named pieces in, each at its first good place among those given, by the check's own
rules. Nothing else in the room moves.   python hand.py            (every room below)   python hand.py Canal14"""
import json
import re
import sys
import numpy as np
import furnishing as F

FILL = ('kept', 'jar', 'cask', 'ledge', 'sign', 'own', 'wall', 'store', 'wood', 'fish', 'tray')          # what only fills a wall gives way to what says the use
WALLS = (.5, .3, .7, .15, .85, 0., 1.)
MORE = {'Canal02': ('shelf', 'jar', 'table-b'), 'Canal14': ('mid', 'shelf')}          # and in these rooms this too
# interior: (rows that go, [(id, piece, role, room, how, why, more)]); how is 'wall', 'hung' or a list of places
HAND = {
 'Canal01': ([], [('shelf-sell', 'reed shelf', 'store', '0.0', 'wall', 'what is sold over the counter: bows, arrows and short staves', dict(goods=('for sale', 'some', 'a bow, a quiver of arrows and a hatchet')))]),
 'Canal01Return1': ([], [('rail-a', 'thorn practice wall', 'dressing', r, 'hung', 'wood only: whoever wants an edge brings their own', {}) for r in ('0.0', '0.0b')]),
 'Canal02': ([], [(f'cases-{c}', piece, 'store', r, 'wall', w, {}) for c, piece, r, w in (('a', 'dres bookcase', '0.0', 'bought by the house and sold by the book'), ('b', 'dres bookcase', '0.0', 'letters bound into books'), ('c', 'dres narrow bookcase', '0.0', 'shelved by family name, not by title'), ('d', 'dres narrow bookcase', '0.0', 'nobody has asked for these yet'), ('e', 'dres bookcase', '0.1', 'the ones he will not sell'), ('f', 'dres bookcase', '0.1b', 'bought by the box and not read yet'))]),
 'Ulvarys': ([], [('rolls-a', 'dres roll rack', 'store', '0.0', 'wall', 'every debt has its own roll, and none is ever thrown out', {}), ('rolls-b', 'dres roll rack', 'store', '1.0', 'wall', 'the counts of the year before', {})]),
 'Canal14': ([], [('pot-great', 'thorn great pot', 'store', '1.0', 'wall', 'the common pot: whoever has worked eats', {}), ('pot-great', 'thorn great pot', 'store', '0.0b', 'wall', 'the common pot: whoever has worked eats', {}), ('rail-a', 'thorn sickle rack', 'dressing', '0.0b', 'hung', 'one sickle each, and one is out', {}), ('rail-a', 'thorn sickle rack', 'dressing', '0.0', 'hung', 'one sickle each, and one is out', {})]),
}


def put(k):
    path = F.ROOMS/f'furnish/{k}.json'; rec, f = json.loads((F.ROOMS/f'{k}.json').read_text()), json.loads(path.read_text()); P = F.C.table()['pieces']; S = F.C.read_solids(F.ROOMS/f'solids/{k}.json'); F.Floors.keep.clear(); F.Room.keep.clear(); off, more = HAND[k]; mine = {m[0] for m in more}
    f['things'] = [r for r in f['things'] if r['id'] not in off and r['id'] not in mine and (r.get('put') or {}).get('on') not in mine | set(off)]; fit = F.Fit(rec, F.World(np.load(F.WORK/k/'shell.npy'), S), P); W = {w['use']: w['room'].split('.', 1)[1] for w in rec['walls']}; out = []; base = len(F.keep_rows(k, f, rec, S)); done = set(); went = []
    fit.sat = F.sat(f['things'])
    for r in f['things']:
        try: t = F.C.Laid(fit.room.put(r))
        except F.U.Unput: continue
        fit.L[r['id']] = t; fit.body[r['id']] = fit.bodies(t, t.t.on)
    fill = FILL+MORE.get(k, ()); alls = {r['id']: r for r in f['things']}
    def off_with(gone):          # a thing goes with whatever stands on it or is drawn up to it
        gone = set(gone)
        while new := {i for i, r in alls.items() if i not in gone and any((r.get('put') or {}).get(a) in gone for a in ('on', 'in', 'at', 'beside'))}: gone |= new
        return gone
    def lift(ids): return [(d, i, d.pop(i)) for i in ids for d in (fit.L, fit.room.things, fit.body) if i in d]
    def back(was): [d.__setitem__(i, v) for d, i, v in was]
    for i, piece, role, room, how, why, x in more:
        if i in done: continue
        h = P[piece]['size'][2]; walls = [w for w in W if W[w] == room]; x = dict(x); goods = x.pop('goods', None); found = []
        for w in [{'hung': w, 'along': a, 'height': round(z, 2)} for z in (2.12-h/2, 1.95-h/2, 2.3-h/2) for a in WALLS for w in walls] if how == 'hung' else [{'against': w, 'along': a} for a in WALLS for w in walls]:
            row = dict(id=i, piece=piece, role=role, put=w, why=why, **x); gone = set(); was = []
            while True:
                t, y = fit.tries(row); m = None if t else re.match(r'(?:goes into|stands where) (\S+)', y or '')
                if t or not m or m[1] not in alls or not m[1].startswith(fill) or len(gone) > 5: break
                new = off_with([m[1]])-gone
                if any(not n.startswith((*fill, 'goods', 'seat')) for n in new): break
                gone |= new; was += lift(new)
            if t: found.append((len(gone), len(found), w, sorted(gone), fit.room.things[i].pose)); lift([i])
            back(was)
        for _, _, w, gone, pose in sorted(found)[:12]:
            row = dict(id=i, piece=piece, role=role, put=w, why=why, **x, pose=pose, form=P[piece]['form']); add = [row]+([dict(id='goods-'+i, role='goods', goods=goods[0], owner=f['things'][0].get('owner') or 'the house', amount=goods[1], why=goods[2], put={'on': i})] if goods else []); rows = [r for r in f['things'] if r['id'] not in gone]+add
            if len(F.keep_rows(k, dict(f, things=rows), rec, S)) > base: continue
            f['things'] = rows; lift(gone); [alls.pop(g) for g in gone]; alls[i] = row; done.add(i); fit.tries(row); went += gone; break
        else: out.append(i)
    path.write_text(F.text(f)); return k, sorted(done), sorted(set(out)-done), went, F.keep(k)[1]


if __name__ == '__main__':
    from multiprocessing import Pool
    with Pool(4) as p:
        for k, done, out, went, faults in p.imap_unordered(put, sys.argv[1:] or list(HAND)): print(k, 'in', *done, '| no place', *out, '| gave way', *went, *[f'\n   {i}: {w}' for i, w in faults])
