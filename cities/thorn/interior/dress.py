"""The last pass over a furnished interior: nothing blank, bare or dark.

furnishing.py calls `enrich` when every planned thing stands. It asks the shared check what is still missing (a wall blank at eye height, less in the
room than Skyrim has on as much floor, a place people use that no lamp reaches at night) and adds to it: something of theirs on the wall, goods
along its foot, a lantern. Each addition is tried like any other thing, so none stands in another or in the way. What a wall gets depends on whose
room it is and what is done there. A wall nothing can hang on is said in `left_free`, with the reason.
"""
import numpy as np
import own
from furnish import check as C, put as U
FIRE = {'hearth', 'open hearth', 'kitchen bench'}
HOLY = {'altar', 'shrine'}
from shapely.geometry import Point
BARE = {'cell': 'a prisoner is given nothing to pull down', 'strongroom': 'bare walls show at once if anyone has been at them'}
AT = (.5, .25, .75, .1, .9, .38, .62, 0., 1., .18, .82, .31, .69, .44, .56, .06, .94)


def rows_for(p, z, n):
    """What the walls of this room take, in turn: [(words for the row, what lies on it or None)]. Each entry tries a few heights."""
    h, roles = p.h, z['roles']; out = []
    hung = lambda piece, why, hs=(1.6, 1.8), on=None: out.append((dict(k='sign', piece=piece, role='dressing' if on is None else 'store', why=why), [('hung', v) for v in hs], on))
    goods = lambda kind, why, wide=(1.2, .8): out.append((dict(k='wall', role='goods', goods=kind, owner=z['folk'], amount='some', why=why, wide=wide), [('hung', 1.7), ('hung', 1.9)], None))
    shelf = lambda on, why: hung('wall shelf', why, (1.5, 1.7), (on, why))
    if roles & FIRE: goods('kitchen', 'strung up to dry where the smoke reaches it'); shelf('kitchen', 'bowls and jars the cook reaches for')
    if roles & {'counter', 'pitch', "brokers' table"}: shelf('for sale', 'the better wares, where a buyer cannot finger them'); goods('for sale', 'hung up so it is seen from the door')
    if z['bench']: goods('tools', 'each tool on its own peg'); shelf('tools', 'small tools and spare parts')
    if roles & {'desk', 'reading table', 'map table'}: shelf('papers', 'last year\'s papers')
    if not h.sax and not roles & HOLY: hung('woven panel', 'woven for this wall', (1.6, 1.45, 1.75)); hung('flat basket', 'brought from the old house')
    if h.sax and not roles & HOLY:
        hung('flat basket', 'woven by someone in the family'); hung('woven panel', 'keeps the damp of the wall off', (1.5, 1.35)); hung('woven star', 'hung up when a child hatched'); hung('feather hanging', 'moves when somebody comes in')
    if z['sleep']: hung('cloak pegs', 'clothes for tomorrow', (1.55, 1.7)); shelf('household', 'what is wanted at night')
    if roles & HOLY: shelf('offerings', 'what the shrine has no more room for'); goods('household', 'thanks for a safe return')
    goods('household', 'baskets kept off the damp floor'); shelf('household', 'put up here and forgotten')
    hung('cloak pegs', 'wet things dry here', (1.55, 1.7)); goods('kitchen', 'bought by the bunch, hung to keep'); shelf('household', 'the good things, out of reach')
    n %= len(out); return out[n:]+out[:n]


ALONG = dict(holy=[('offerings', 'what the altar cannot hold is set down along the wall'), ('offerings', 'left by families whose turn it was')], fire=[('stores', 'oil, meal and pickles by the fire'), ('fuel', 'dry wood for a week'), ('kitchen', 'big pots, and what needs washing')], sale=[('for sale', 'stock, within reach of the counter'), ('stores', 'not yet unpacked'), ('for sale', 'more of the same')],
             work=[('tools', 'the larger tools'), ('stores', 'what the work is made of'), ('stores', 'finished, to be collected')], sleep=[('household', 'their own baskets and bundles'), ('household', 'bedding for the cold months')],
             any=[('stores', 'kept here because it is dry'), ('household', 'things nobody has found a place for'), ('stores', 'jars and baskets, some of them empty')])


def furnishing_kind(rec): import furnishing; return furnishing.kind(rec)


def enrich(F, plan, rec, rows, free, reach=None, light=False):
    """Adds to F and to the rows until the check has nothing to ask for, or no place is left."""
    ids = {r['id'] for r in rows}; n = {}; zones = {}; H = plan.h; R = rec['rooms']
    for r in R:
        Q = [q for q in plan.rec['reserves'] if q['room'] == r['id']]; roles = {q['role'] for q in Q}
        zones['zone:'+r['id'].split('.', 1)[1]] = dict(roles=roles, folk=plan.h.folk, area=r['area'], floor=r['floor'], sleep=bool(roles & {'berth', 'watch bunk'}), bench=any(q['role'].endswith('station') or 'bench' in q['role'] for q in Q), turn=H.s+len(zones), stands=0)
    named = {q['at'] for q in free if not q.get('wall')}
    def name(k):
        for j in range(1, 700):          # the first letter free: a thing that found no place gives its name back
            i = f'{k}-{chr(96+j)}' if j < 27 else f'{k}-{chr(96+(j-1)//26)}{chr(97+(j-1) % 26)}'
            if i not in ids: ids.add(i); return i
    solid = lambda: [t for t in F.L.values() if not t.flat and t.lo < t.t.pose[2]+1.9]
    floors = C.Floors.last; shut = set(floors.lost(solid())[0])
    made = [H.s]; ask = reach.asked(list(F.room.things.values())) if reach else []; shut_out = set(reach.lost(ask, list(F.room.things.values()))) if reach else set()
    def add(row, on=None):
        row = dict(row); made[0] += 1; row.update({'piece': own.choose(row['piece'], plan.hand, made[0])} if 'piece' in row else {}); row['id'] = name(row.pop('k')); t, why = F.tries(row)
        if not t: ids.discard(row['id']); return None
        if not t.flat and t.lo < t.t.pose[2]+1.2 and not {'over', 'hung', 'on'} & set(row['put']) and any(abs(u['at'][2]-t.t.pose[2]) < .6 and t.plan.distance(Point(u['at'][:2])) < .45 for u in rec['uses']): del F.L[row['id']], F.room.things[row['id']], F.body[row['id']]; ids.discard(row['id']); return None          # never on the spot where somebody stands to use a thing
        if 'over' not in row['put'] and set(floors.lost(solid())[0])-shut: del F.L[row['id']], F.room.things[row['id']], F.body[row['id']]; ids.discard(row['id']); return None
        if reach and 'over' not in row['put'] and set(reach.lost(ask, list(F.room.things.values())))-shut_out: del F.L[row['id']], F.room.things[row['id']], F.body[row['id']]; ids.discard(row['id']); return None
        if reach and row.get('role') == 'seat':          # its own seats are asked for too, now and with everything set down later
            mine = F.room.things[row['id']]
            if reach.lost([mine], list(F.room.things.values())): del F.L[row['id']], F.room.things[row['id']], F.body[row['id']]; ids.discard(row['id']); return None
            ask.append(mine)
        rows.append(row)
        if on: rows.append(dict(id=name('goods'), role='goods', put={'on': row['id']}, goods=on[0], owner=H.folk, amount='some', why=on[1]))
        return row
    # the dark, first: what hangs after gives way to the lights
    lit = lambda p: any(np.linalg.norm(p-l['at']) < l['radius'] for l in C.lamps(rec) if l['kind'] != 'daylight') or any(np.linalg.norm(p-[*t.t.middle(), t.lo+.3]) < C.REACH for t in F.L.values() if t.t.piece.get('light'))
    for u in rec['uses']:
        p = np.array(u['at'], float)+(0, 0, 1.)
        if lit(p): continue
        z = min((k for k in zones if abs(zones[k]['floor']-u['at'][2]) < 1.2), key=lambda k: np.linalg.norm(np.array(F.room.part(k)['at'][:2])-p[:2]), default=None)
        if z is None: continue
        on = [t.t.row['id'] for t in sorted(F.L.values(), key=lambda t: np.linalg.norm(t.t.middle()-p[:2])) if t.t.piece['kind'] in ('table', 'shelf') and t.t.piece['tops'] and np.linalg.norm([*(t.t.middle()-p[:2]), t.t.pose[2]-u['at'][2]]) < 2.6]
        here = [u['reserve']] if u.get('reserve') in F.room.parts else []; lamp = lambda piece, k, why, put: add(dict(k=k, piece=piece, role='light', put=put, why=why))
        tries = [('hanging lantern', 'lamp', 'lit at dusk by whoever is last in', {'over': i, 'where': [.5, .5]}) for i in on]+[('hanging lantern', 'lamp', 'lit at dusk by whoever is last in', {'over': z, 'where': list(v)}) for v in ((.5, .5), (.3, .5), (.7, .5), (.5, .3), (.5, .7), (.2, .2), (.8, .8), (.2, .8), (.8, .2))]
        tries += [('wall candle', 'candle', 'the lamps do not reach this far', {'hung': s, 'in': z, 'along': a, 'height': 1.7}) for a in AT for s in 'nesw']+[('table candle', 'candle', 'to see the work by', {'on': i, 'where': [w, .5]}) for i in on+here for w in (.15, .85, .5)]+[('candle stand', 'stand', 'stood where the lamps do not reach', {'at': i, 'side': s, 'gap': g}) for i in here+on for g in (.12, .5) for s in ('left', 'right', 'front', 'back')]+[('candle stand', 'stand', 'stood beside the way, where the lamps do not reach', {'at': i, 'side': 'front', 'gap': g, 'slide': w}) for i in here+on for g in (.12, .5) for w in (-.95, .95)]+[('candle stand', 'stand', 'stood where the lamps do not reach', {'corner': c, 'in': z}) for c in ('ne', 'nw', 'se', 'sw')]
        # no wall and no table near: a stand on the open floor, a step or two from the spot, named by the middle of three things about it
        from itertools import combinations_with_replacement as three
        P_ = {i: np.array(v['at'][:2], float) for i, v in F.room.parts.items() if v.get('at') is not None and np.linalg.norm(np.array(v['at'][:2], float)-p[:2]) < 6.5 and (len(v['at']) < 3 or abs(v['at'][2]-u['at'][2]) < 1.2 or i.startswith('light'))}
        mid = sorted(((abs(np.linalg.norm(sum(P_[i] for i in t)/3-p[:2])-1.5), list(t)) for t in three(sorted(P_), 3)), key=lambda t: t[0])[:240:4]
        tries += [('candle stand', 'stand', 'stood between the places, for all to share', {'middle': t, 'faces': 's'}) for _, t in mid]
        for q in tries:
            got = lamp(*q)
            if got and lit(p): break
            if got: del F.L[got['id']], F.room.things[got['id']], F.body[got['id']]; ids.discard(got['id']); rows.remove(got)
    if light: return rows, free
    def hang(z, side):
        """The next thing of theirs that this wall takes, or None."""
        q = zones[z]
        for row, hs, on in rows_for(plan, q, q['turn']):
            wide = row.get('wide'); base = {a: b for a, b in row.items() if a != 'wide'}; q['turn'] += 1
            for how, v in hs:
                for w in wide or (None,):
                    for a in AT:
                        got = add(dict(base, put={how: side, 'in': z, 'along': a, 'height': v}, **({'wide': w} if w else {})), on)
                        if got: return got

    # the open middle of a big room: people draw up a table there
    from shapely.geometry import Polygon; from shapely import maximum_inscribed_circle; from itertools import combinations_with_replacement as pick
    QUIET = {'cell', 'altar', 'shrine', 'open hold floor', 'work floor', 'practice floor', 'confiscation store', 'strongroom', 'devotion point'} | set(BARE)
    for r in R:
        z = 'zone:'+r['id'].split('.', 1)[1]; q = zones[z]
        if q['roles'] & (QUIET if r['area'] < 70 else {'altar', 'shrine', 'cell', 'strongroom', 'confiscation store', 'practice floor'}) or any('floor' in x or 'shrine' in x for x in q['roles']) and r['area'] < 70 or r['area'] < 16: continue
        names = [z]+[x['id'] for x in rec['reserves'] if x['room'] == r['id']]; at = {k: np.array(F.room.spot(k)[0][:2]) for k in names if k in F.room.parts or k == z}; wide_ = r['area'] > 100; some = list(at)[:14]; tried_ = []
        if wide_:          # a hall is measured from spots all over it, not from the first corner's
            some = [z]
            while len(some) < min(18, len(at)): some.append(max((k for k in at if k not in some), key=lambda k: min(np.hypot(*(at[k]-at[o])) for o in some)))
        spots_ = [(np.mean([at[k] for k in c], 0), list(c)) for c in pick(some, 3)]
        most = min(4 if r['area'] < 300 else 7, 1+int(r['area']//45)); drawn = 0
        for turn in range(most*3 if wide_ else most):          # a gallery's well or a pier spoils some spots of a hall: look further before giving up
            if drawn >= most: break
            g = Polygon(r['outline']).buffer(0)
            for t in F.L.values():
                if not t.flat and abs(t.t.pose[2]-r['floor']) < .6: g = g-t.plan.envelope
            for x in rec['reserves']:
                if x['room'] == r['id'] and x['role'] != 'light': g = g-Point(x['position'][:2]).buffer(.45 if 'floor' not in x['role'] else max(x['extent'][:2])/2+1.5)
            for d in rec['doors']:
                if d['room'] == r['id']: g = g-Point(d['arrival'][:2]).buffer(1.)
            for p in tried_: g = g-Point(p).buffer(1.6)
            for u in rec['uses']:          # and room to come to each use with a chair drawn out at the table
                if u['room'] == r['id']: g = g-Point(u['at'][:2]).buffer(.8)
            if g.is_empty or g.area < 4: break
            c = maximum_inscribed_circle(g); m = np.array(c.coords[0]); got = None
            if c.length < 1.75: break
            near = sorted((float(np.hypot(*(p-m))), n) for p, n in spots_ if g.contains(Point(p)))[:12]; kind = 'round table' if turn % 2 == 0 else 'work table'; sale = bool(q['roles'] & {'counter', 'bench', 'hearth', "brokers' table"})
            why = ['wherever there is room, somebody draws up a stool', 'for whoever comes in late', 'moved nearer the light on dark days', 'cards and dice, when the work is done'][(H.s+made[0]) % 4]
            if wide_ and drawn % 3 == 1:          # not a hall of one table many times over: here two benches face each other across a rug
                pair_ = a_ = None
                for d_, n in near:
                    if pair_: break
                    a_ = d_ < 1.8 and add(dict(k='seat', piece='back bench', role='seat', user=H.folk, why='where talk goes on after the meeting', put={'middle': n, 'faces': 's'}))
                    if not a_: continue
                    pair_ = next((v for g_ in (1.1, 1.3, .9, 1.5) for v in [add(dict(k='seat', piece='back bench', role='seat', user=H.folk, why='drawn up to face the other', put={'at': a_['id'], 'side': 'front', 'gap': g_, 'faces': 'it'}))] if v), None)
                    if not pair_: del F.L[a_['id']], F.room.things[a_['id']], F.body[a_['id']]; ids.discard(a_['id']); rows.remove(a_); ask[:] = [t for t in ask if t.row['id'] != a_['id']]
                if pair_: drawn += 1; continue
            for piece in (kind, 'round table', 'small table'):
                got = next((v for d_, n in near if d_ < (1.8 if wide_ else .9) for f in 'se' for v in [add(dict(k='mid', piece=piece, role='table', user=H.folk, why=why, put={'middle': n, 'faces': f}), ('kitchen', 'cups left from last night') if sale else ('papers', 'what the council has not yet settled') if wide_ else ('household', 'whatever was in somebody\'s hands'))] if v), None)
                if got: break
            if not got and wide_: tried_.append(m); continue
            if not got: break
            drawn += 1; sat = []
            for side in ('front', 'back', 'left', 'right')[:4 if q['area'] > 28 else 3]:
                sat.append(next((v for slide in (0, .25, -.25) for v in [add(dict(k='seat', piece='stool', role='seat', user=H.folk, why='pulled up to the table', put={'at': got['id'], 'side': side, **({'slide': slide} if slide else {})}))] if v), None))
            if turn % 3 != 2: add(dict(k='rug', piece='rush rug' if turn % 3 else 'great rug', role='dressing', why='worn where the chairs are drawn back', put=dict(got['put']))) or add(dict(k='rug', piece='rush rug', role='dressing', why='worn where the chairs are drawn back', put=dict(got['put'])))          # not every table has one
            if any(sat): F.sat.add(got['id']); F.body[got['id']] = None          # it is used from its stools: what is set down after must leave room for them, not for somebody standing where they are
            if wide_ and sum(1 for l in C.lamps(rec) if l['kind'] != 'daylight' and np.hypot(*(np.array(l['at'][:2])-m)) < 3.9 and abs(l['at'][2]-r['floor']-1.5) < 2)+sum(1 for t in F.L.values() if t.t.piece.get('light') and np.hypot(*(np.array(t.t.pose[:2])-m)) < 3.9) < 4: add(dict(k='lamp', piece='hanging lantern', role='light', why='hung low enough to read by', put={'over': got['id'], 'where': [.5, .5]}))

        if wide_:          # and no table of a hall stands out of the light: a lantern over it, while the spot has room for one more
            for i, t in list(F.L.items()):
                if t.t.piece['kind'] != 'table' or abs(t.t.pose[2]-r['floor']) > .6 or not Polygon(r['outline']).buffer(0).contains(Point(t.t.middle())): continue
                near_ = [np.hypot(*(np.array(l['at'][:2])-t.t.middle())) for l in C.lamps(rec) if l['kind'] != 'daylight' and abs(l['at'][2]-r['floor']-1.5) < 2]+[np.hypot(*(o.t.middle()-t.t.middle())) for o in F.L.values() if o.t.piece.get('light') and abs(o.t.pose[2]-r['floor']-1.5) < 2]
                if min(near_, default=9) > 2.6 and sum(d < 3.9 for d in near_) < 4: add(dict(k='lamp', piece='hanging lantern', role='light', why='hung low enough to read by', put={'over': i, 'where': [.5, .5]}))

    # the walls
    for turn in range(16):
        B = [b for b in C.blank(rec, F.room) if b[0] in zones and b[0] not in named and not any(q['at'] == b[0] and q.get('wall') == b[1] for q in free)]
        if not B: break
        for z, side, long, _ in B:
            q = zones[z]; why = next((w for r, w in BARE.items() if r in q['roles']), None); got = None
            if not why:
                got = hang(z, side)
            if not got: free.append(dict(id=name('free'), at=z, wall=side, why=why or 'a stair, a beam or a door leaves nothing on it to hang by'))
    # the floor along the walls: the emptiest room first
    for t in F.L.values():
        z = min((k for k in zones if abs(zones[k]['floor']-t.t.pose[2]) < 2.6 and t.t.pose[2] > zones[k]['floor']-.3), key=lambda k: float(np.maximum(np.abs(t.t.middle()-F.room.part(k)['at'][:2])-np.array(F.room.part(k)['size'][:2])/2, 0).sum()), default=None)
        if z: zones[z]['stands'] += 1
    floors_done = set(); F.room.walked = float(sum((l[-1] > 0).sum() for l in floors.first)*C.CELL**2)
    while len(floors_done) < len(zones):
        have, least, most = C.fullness(F.room, furnishing_kind(rec))
        if have >= least+max(1, (.8 if sum(q['area'] for q in zones.values()) < 20 else .5)*(most-least)): break
        z = min((k for k in zones if k not in floors_done), key=lambda k: zones[k]['stands']/max(zones[k]['area'], 1)); q = zones[z]; got = None
        S = ALONG['holy' if q['roles'] & HOLY else 'fire' if q['roles'] & FIRE else 'sale' if q['roles'] & {'counter', 'pitch', "brokers' table"} else 'work' if q['bench'] else 'sleep' if q['sleep'] else 'any']; kind, why = S[q['turn'] % len(S)]; q['turn'] += 1
        if not q['roles'] & {'cell'}:
            for w in (1.5, 1., .6, .4):
                for a in (.1, .9, .3, .7, .5, .2, .8, 0., 1., .4, .6):
                    for side in np.roll(list('nesw'), q['turn']):
                        got = add(dict(k='along', role='goods', goods=kind, owner=q['folk'], amount='some', why=why, wide=w, put={'against': str(side), 'in': z, 'along': a}))
                        if got: break
                    if got: break
                if got: break
        if not got and not any(r in q['roles'] for r in BARE): got = next((g for side in np.roll(list('nesw'), q['turn']) for g in [hang(z, str(side))] if g), None)          # no floor left: up the walls
        if not got and not any(r in q['roles'] for r in BARE):          # nor wall: from the beams
            for piece, why in (('hanging basket', 'kept from the mice'), ('drying elves ear', 'hung to dry where the air moves'), ('drying frost mirriam', 'dried for the winter')):
                got = next((g for v in ((.2, .2), (.8, .8), (.2, .8), (.8, .2), (.5, .2), (.5, .8), (.2, .5), (.8, .5)) for g in [add(dict(k='dry', piece=piece, role='dressing', why=why, put={'over': z, 'where': list(v)}))] if g), None)
                if got: break
        if got: q['stands'] += round(got.get('wide', .5)/.5)
        else: floors_done.add(z)
    return rows, free
