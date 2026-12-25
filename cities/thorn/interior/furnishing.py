"""Every room of Thorn furnished from what it is for and who lives in it, as docs/furnish-while-building.md words it.

    python furnishing.py                 all interiors: writes rooms/furnish/<cell>.json (a few minutes; only what changed is laid again)
    python furnishing.py Canal02 ...     those interiors, with a plan of each in work/Thorn/Interiors/<cell>/Review/plan.png

A room keeps spots for its furniture (rooms/<cell>.json, `reserves`). ROLE says what stands on each kind of spot, trades.py what a trade keeps
at its bench, households.py who the people are and what of theirs is seen. Nothing here gives a position: each row says what it stands by, in
order of preference, and `settle` takes the first that fits the drawn room and leaves every way open.
"""
import told
import os
os.environ.setdefault('OMP_NUM_THREADS', '1'); os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')      # four workers, one thread each
import hashlib, inspect, json, math, sys, time
from multiprocessing import Pool
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[2]; ROOMS = HERE.parent/'rooms'; WORK = ROOT/'work/Thorn/Interiors'
sys.path[:0] = [str(HERE), str(ROOT/'kits/core')]
import numpy as np
from shapely.geometry import Point, LineString, Polygon
from furnish import check as C
from furnish import put as U
from furnish.put import backed
import groups
import households as H
import own
import trades as T

SAX, DUN, MIX = 'Saxhleel', 'Dunmer', 'Saxhleel and Dunmer'


# What each building is, in the words the check counts fullness by; every other one is a home.
KIND = dict(shop='ResinShop ResinShopReturn1 ConclaveOne Votives TwoLanterns', store='HideStore GuildGranary MothArms MothBond', hall='ThornPalace MerchantHall', office='StoneMarket Ulvarys TollClerk TollClerkReturn1 Vicecanons', guard='OldKeep OldKeepReturn1 MothBarracks', temple='SaintRoris Nine', works='WestForge', inn='DockTavern', hold='SaltriceQueen')
def kind(rec): b = rec['shell'].split('.')[0]; return next((k for k, v in KIND.items() if b in v.split()), 'home')


class Plan:
    """The rows of one interior, each with the places it may take, best first."""

    def __init__(self, rec):
        self.rec = rec; self.rows = []; self.n = {}; self.free = []; self.wants = []; self.h = H.of(rec); self.lives = rec['built']['lives']; self.chests = 0; self.hand = own.hand(rec); self.turned = 0
        self.res = {}; self.cur = None; self.taken = set()
        for q in rec['reserves']: self.res.setdefault(q['room'], []).append(q)

    def id(self, k):
        self.n[k] = self.n.get(k, 0)+1; n = self.n[k]-1; return f"{k}-{chr(96+n//26) if n > 25 else ''}{chr(97+n % 26)}"          # letters: the record's own spots are numbered

    def add(self, k, piece, role, puts, why, must=False, **f):
        """A row. `piece` may be a list: each is tried in every place before the next."""
        i = self.id(k); self.turned += 1; n = self.h.s+self.turned; ps = [own.choose(q, self.hand, n) for q in (piece if isinstance(piece, (list, tuple)) else [piece])]
        self.rows.append(dict(row=dict(id=i, piece=ps[0], role=role, put=None, why=why, **{a: b for a, b in f.items() if b is not None}, **(dict(must=True) if must else {})), alts=[(p, w) for p in ps for w in puts], room=self.room, spot=self.cur if any(w.get('fills') == self.cur or w.get('hung') == f'{self.cur}-wall' for w in puts) and self.cur not in self.taken else None)); self.taken.add(self.rows[-1]['spot'])
        return i

    def goods(self, on, kind, owner, amount, why, k='goods'):          # arms are the tools of whoever fights: `of` says which
        self.rows.append(dict(row=dict(id=self.id(k), role='goods', put={'on': on}, **({'goods': 'tools', 'of': 'arms'} if kind == 'arms' else {'goods': kind}), owner=owner, amount=amount, why=why, **({'serves': self.serves} if self.serves else {})), alts=None, room=self.room))

    def leave(self, at, why): self.free.append(dict(id=self.id('free'), at=at, why=why))

    def wall(self, q, *alongs):
        """Places along the wall behind a spot."""
        return [{'against': q['id']+'-wall', 'along': a} for a in alongs or ('middle', .1, .9)]

    def spot(self, q, wide=True):
        """On the spot itself, then along its wall, then on any wall of the room."""
        return [{'fills': q['id']}]+(self.wall(q) if self.has(q) else [{'middle': q['id'], 'faces': f} for f in 'snew'])+(self.cards() if wide else [])

    def cards(self, how='against', at=(.5, .12, .88, .3, .7, 0., 1.), **k):
        """Every wall of the room at each of these places along it, starting at a different wall in each house."""
        W = [w['use'] for w in self.rec['walls'] if w['room'] == self.room and w['use'].startswith('wall-')]; n = self.h.s % max(len(W), 1); W = W[n:]+W[:n]
        return [{how: w, 'along': a, **k} for a in at for w in W]

    def has(self, q): return any(w['use'] == q['id']+'-wall' for w in self.rec['walls'])

    # ---- one spot after another
    def lay(self):
        for r in self.rec['rooms']:
            self.room = r['id']; self.key = r['id'].split('.', 1)[1]; self.zone = 'zone:'+self.key; self.serves = r['serves']; Q = self.res.get(r['id'], []); self.here = Q
            self.sleepers = [q for q in Q if q['role'] in ('berth', 'watch bunk')]
            for q in sorted(Q, key=lambda q: 1.5 if q['role'].endswith('station') or q['role'] in ('counter', 'alchemy table', 'repair bench', 'work bench', 'pitch') else ORDER.get(q['role'], 5)):
                f = ROLE.get(q['role']) or (T.bench if q['role'].endswith('station') or q['role'] in T.KEPT else None)
                self.cur = q['id']
                if f: f(self, q)
            self.cur = None
            H.touches(self, r); groups.more(self)
        return self

    @property
    def folk(self): return self.h.folk

    def who(self, q):
        """Whose a thing by this spot is: who sleeps here, or the house."""
        b = self.sleepers[0] if len(self.sleepers) == 1 else None
        n = (b or {}).get('note', ''); return n if b and n and not n.startswith(('sleeping', 'the sick')) else self.folk


# ------------------------------------------------------------------------------------------- what stands on each kind of spot
def bed(p, q):
    n = q.get('note') or p.folk; two = [{'fills': q['id']}, {'fills': q['id'], 'head': 'left'}]+(p.cards(at=(0., 1., .5, .25, .75)) if q.get('use') != 'hold' and not any(z['role'] == 'cell' for z in p.here) else [])
    first = not p.n.get('bed'); i = p.add('bed', 'sleeping pallet' if first or p.hand == 'dres' and len(p.sleepers) < 3 else 'low bed', 'bed', two, p.h.bed(q, p), must=True, user=n, serves=p.serves)
    if p.h.rug and p.key not in p.h.bare: p.add('mat', 'rush rug', 'dressing', [{'at': i, 'side': s, 'gap': .03} for s in ('left', 'right', 'front', 'back')], 'bare feet in the morning')


def chest(p, q):
    n = (q.get('note') or '').lower(); trade = any(w in n for w in ('takings', 'seized', 'stolen', 'pay', 'evidence', 'gear', 'letter', 'cash', 'ship', 'lost', 'private', 'travelling')); shop = any(z['role'] == 'counter' for z in p.here)
    kind = next((k for w, k in (('stolen', 'stolen goods'), ('evidence', 'evidence'), ('seized', 'evidence'), ('gear', 'evidence'), ('lost', 'evidence'), ('letter', 'papers'), ('private', 'papers'), ('travelling', 'clothes'), ('sea chest', 'clothes'), ('takings', 'money'), ('cash', 'money'), ('pay', 'money')) if w in n), 'stock' if shop or 'shipping' in n else None)
    if not kind: p.chests += 1; kind = 'household' if p.chests == 1 else 'clothes'
    lock = 4 if 'cash' in n else 3 if kind in ('stolen goods', 'money', 'evidence') else 1 if kind == 'papers' else 0
    why = q.get('note') or {'household': 'money, papers and the good cloth, where the household sleeps', 'clothes': 'their own clothes and small things', 'stock': 'the trade\'s stock, out of a buyer\'s reach'}[kind]
    p.add('chest', 'strong chest' if kind in ('money', 'stolen goods', 'evidence') else 'household chest', 'container', p.spot(q), why+(f'; {p.h.key} has the key' if lock else ''), must=True, owner=p.who(q) if kind == 'clothes' else p.folk, contents=kind, lock=lock, serves=p.serves if trade or shop else None)


# What a store holds, by the word its note uses; else one of the household's own. (piece, role, contents or None, why)
B, CR, TJ, WJ, LB, WB = 'store barrel', 'crate', 'tall jar', 'wide jar', 'lidded basket', 'wide basket'
STORE = {
    'kegs': [(B, 'beer'), (B, 'beer'), (CR, 'cups sent up from the quay')], 'oil': [(TJ, 'lamp oil'), (TJ, 'lamp oil'), (WJ, 'the small measure')], 'charcoal': [(B, 'charcoal'), (CR, 'bar iron'), (CR, 'nails and offcuts')],
    'wool': [(LB, 'spun wool'), (WB, 'fleece'), (LB, 'thread by colour')], 'yarn': [(LB, 'dyed yarn'), (WB, 'yarn to be wound'), (LB, 'plain yarn')], 'eel': [(WB, 'eel pots'), (B, 'eels in brine'), (WB, 'bait')], 'nets': [(WB, 'nets'), (B, 'smoked fish'), (LB, 'floats and line')],
    'madder': [(WJ, 'madder'), (WJ, 'indigo'), (B, 'salt')], 'winter': [(B, 'rice'), (TJ, 'cooking oil'), (LB, 'dried fish')], 'landed': [(CR, 'just landed'), (B, 'just landed'), (CR, 'not yet entered in the book')], 'saltrice': [(LB, 'saltrice'), (B, 'saltrice'), (LB, 'saltrice')],
    'barrels': [(B, 'water and salt fish'), (B, 'saltrice'), (CR, 'ship\'s stores')], 'rope': [(WB, 'coiled rope'), (CR, 'canvas'), (WB, 'blocks and twine')], 'signal': [(TJ, 'signal oil'), (CR, 'flares and rag')],
    'staves': [('tied sack', 'feathers and glue'), (CR, 'staves, a year dry'), (CR, 'arrow shafts by the hundred')], 'padded': [(LB, 'padded coats'), (WB, 'wooden swords'), (CR, 'shields with cracks')], 'picks': [(CR, 'picks and short spades'), ('rope coil', 'forty paces of rope'), (CR, 'helmets and candles')],
    'flour': [('sack', 'flour'), (B, 'flour, the lid kept on'), ('tied sack', 'bran')], 'salt': [(WJ, 'salt, sealed with wax'), (B, 'coarse salt'), (WJ, 'salt for the ships')], 'seed': [(LB, 'seed, dry'), (WJ, 'seed under wax')], 'linen': [(LB, 'sheets'), (WB, 'towels'), (LB, 'shirts, folded')],
    'papers': [('scroll chest', 'deeds of families that have gone'), (LB, 'letters to be sorted')], 'pitch': [(B, 'pitch'), (CR, 'copper nails'), (B, 'tar')]}


def stores(p, q):
    n = (q.get('note') or '').lower(); S = next((v for k, v in STORE.items() if k in n and n != 'barrels, sacks and crates'), None) or p.h.store(p, q); w = q['extent'][0]; m = 2 if w < 1.5 else 3 if w < 2.2 else 4
    S = (S+S)[:m] if m > len(S) else S[:m]; at = {2: (.1, .9), 3: (0, .5, 1), 4: (0, .33, .66, 1)}[m]; last = None
    for (piece, what), a in zip(S, at):
        puts = ([{'against': q['id']+'-wall', 'beside': last, 'to': 'right', 'gap': .06}] if last else [])+p.wall(q, a, max(a-.15, 0), min(a+.15, 1)); box = piece == B
        last = p.add('store', piece, 'container' if box else 'store', puts, what, owner=p.folk if box else None, contents=('food' if any(k in what for k in ('rice', 'fish', 'eel', 'beer', 'water', 'salt')) else 'stock') if box else None, lock=0 if box else None)


def stack(p, q):
    """Goods on the open floor, walked round: a barrel or crate in the middle and the rest against it."""
    K = p.h.stack(p, q); a = p.add('stack', K[0][0], 'store' if K[0][0] != B else 'container', [{'middle': q['id'], 'faces': f} for f in 'snew'], K[0][1], **(dict(owner=p.folk, contents='stock', lock=0) if K[0][0] == B else {}))
    if K[0][0] == B: p.add('stack', LB, 'store', [{'on': a, 'where': [.5, .5], 'turn': t} for t in (12, -9, 0)], 'one on another, to leave room to walk')          # a crate is opened from above: nothing on its lid
    for (piece, what), side in zip(K[1:], ('left', 'right', 'back', 'left', 'right')): a2 = p.add('stack', piece, 'store', [{'at': a, 'side': side, 'faces': f, 'gap': g} for g in (.04, .1) for f in ('same', 'away')], what)


def dresser(p, q):

    n = (q.get('note') or '').lower(); u = 'papers' if any(w in n for w in ('record', 'log', 'claim', 'book', 'map', 'bounty')) or q.get('use') == 'write' or any(z['role'] == 'desk' for z in p.here) and not any(z['role'] in ('hearth', 'counter') for z in p.here) else 'for sale' if any(z['role'] in ('counter', 'counter') for z in p.here) else 'offerings' if 'vestment' in n else 'kitchen' if any(z['role'] == 'hearth' for z in p.here) else 'household'
    i = p.add('shelf', [{'papers': 'scroll shelf'}.get(u) or ('drawer shelf' if u == 'for sale' and p.hand != 'reed' and any(w in p.rec['built']['for'].lower() for w in ('resin', 'apothec', 'alchem', 'herb', 'spice', 'dye')) else 'open shelf'), 'open shelf', 'long shelf'], 'store', p.spot(q), q.get('note') or {'papers': 'the books and papers in use', 'for sale': 'the wares a buyer sees first', 'kitchen': 'bowls and dry food by the fire', 'household': 'what the house uses every day'}.get(u, 'the good things'), serves=p.serves)
    p.goods(i, u, p.folk, p.h.amount(u), q.get('note') or 'in daily use')


def wallshelf(p, q):
    n = (q.get('note') or '').lower(); u = 'papers' if any(w in n for w in ('book', 'map')) else 'for sale' if any(z['role'] == 'counter' for z in p.here) else 'household'
    i = p.add('ledge', 'wall shelf', 'store', [{'hung': q['id']+'-wall', 'along': a, 'height': h} for h in (1.5, 1.62, 1.4) for a in ('middle', 0, 1)], q.get('note') or 'small things kept off the floor')
    p.goods(i, u, p.folk, p.h.amount(u), q.get('note') or 'small things in daily use')


def pegs(p, q): p.add('pegs', 'cloak pegs', 'dressing', [{'hung': q['id']+'-wall', 'along': a, 'height': h} for h in (1.55, 1.7) for a in ('middle', 0, 1)], q.get('note') or 'cloaks and wet things by the way in')


def seats(p, t, n, users=None, piece='stool', sides=('front', 'back', 'left', 'right')):
    """Seats at a table, a side each, then two to a side."""
    P = [[{'at': t, 'side': s}, *[{'at': t, 'side': z, 'slide': v} for z in sides for v in (-.8, .8)], *[{'at': t, 'side': z} for z in sides]] for s in sides]
    for k in range(n):
        puts = P[k % len(sides)] if k < len(sides) else [{'at': t, 'side': z, 'slide': v} for z in sides[:2] for v in (-.8, .8, 0)]
        p.add('seat', 'chair' if k == 0 and n > 1 and piece == 'stool' else piece, 'seat', puts, 'one each' if n > 1 else 'whoever works here sits to it', must=k == 0, user=users[k % len(users)] if users else p.folk)


def table(p, q):
    n = p.h.at_table(p); w = p.spot(q, False); turned = [{'middle': q['id'], 'faces': f} for f in 'nesw']
    i = p.add('table', ['work table', 'small table'] if q['extent'][0] > 1.3 else 'small table', 'table', w+[x for x in turned if x not in w]+p.cards(), p.h.table, must=True, user=p.folk, serves=p.serves); seats(p, i, n); p.goods(i, 'kitchen', p.folk, 'few', p.h.meal)
    if p.hand in ('dres', 'hall', 'mixed') and p.key not in p.h.bare: p.add('carpet', ['great rug', 'rush rug'], 'dressing', [{'middle': q['id'], 'faces': f} for f in 'sewn'], 'under the table, to keep the cold of the stone off')


def long(p, q, n, why, bench=True, goods=('kitchen', 'few', 'the next meal')):
    """A table longer than one piece: two set end to end, with benches or stools down both sides."""
    a = p.add('table', 'work table', 'table', [{'middle': q['id'], 'faces': f} for f in p.h.long(q)], why, must=True, user=p.folk, serves=p.serves); two = q['extent'][0] > 2.7
    if two: b = p.add('table', 'work table', 'table', [{'at': a, 'side': s, 'gap': g} for g in (.0, .03) for s in ('left', 'right')], 'set end to end with the other')
    for t in (a, b) if two else (a,):
        if p.hand == 'watch' and n > 3: [p.add('form', 'bench', 'seat', [{'at': t, 'side': s}, {'at': t, 'side': s, 'gap': .02}], 'room for two', must=s == 'front', user=p.folk) for s in ('front', 'back')]
        else: seats(p, t, n//2 if two else n, sides=('front', 'back'))
    if goods: p.goods(a, goods[0], p.folk, goods[1], goods[2])


def workside(p, q):
    i = p.add('board', ['small table', 'work table'], 'table', p.spot(q), q.get('note') or p.h.cooks, user=p.folk); p.goods(i, 'kitchen', p.folk, 'some', 'what is being cut up')


def desk(p, q):
    n = q.get('note') or p.who(q); i = p.add('desk', ['desk', 'small table', 'work table'], 'table', p.spot(q), 'papers and accounts, with the light on them', must=True, user=n, serves=p.serves); seats(p, i, 1, [n], 'chair', sides=('front', 'left', 'right')); p.goods(i, 'papers', p.folk, 'some', n)


def fire(p, q):
    """The usable pot on the fire, and wood within reach. The fire is the light kept nearest the hearth."""
    x = np.array(q['position'][:2])
    near = min(((np.linalg.norm(np.array(z['position'][:2])-x), z['id']) for z in p.rec['reserves'] if z['role'] == 'light' and z.get('note', '').startswith('the fire') and z['room'] == q['room']), default=(9, None))
    pot = q.get('note') or p.h.pot
    if near[0] < 1.6 and p.key not in p.h.cold: p.add('pot', 'cooking pot', 'station', [{'on': near[1]}, {'on': near[1], 'where': [.5, .2]}, {'on': near[1], 'where': [.5, .8]}], pot, user=p.folk, serves=p.serves)
    sides = [{'at': q['id'], 'side': s, 'gap': g, 'faces': 'same'} for g in (.08, .25) for s in p.h.wood(q)]
    p.add('wood', 'firewood', 'store', sides, 'split and dry beside the fire')


def counter(p, q):
    p.goods(q['id'], *p.h.counter(p, q)); p.leave(q['id'], 'whoever buys or asks stands here')


def rack(p, q):
    """Where arms are kept: two standing racks with their weapons on the spot itself, a shelf for what is laid flat, a notched rack, a coat of mail."""
    for a in (.05, .95): p.add('arms', 'weapon rack', 'store', p.wall(q, a, 'middle', .3, .7)+p.cards(), 'what is issued first when the bell goes', serves=p.serves)
    i = p.add('rack', 'long shelf', 'store', p.cards(at=(.25, .75, .5, .1, .9)), 'bows and quivers laid flat, under the eye of whoever is on duty', serves=p.serves); p.goods(i, 'arms', p.folk, 'some', 'in the watch\'s own order')
    p.add('stand', 'arms rack', 'store', [{'at': i, 'side': s, 'gap': .1, 'faces': 'same'} for s in ('left', 'right')]+p.cards(), 'the watch\'s spears and bows, each in its notch'); p.add('mail', ['armour stand', 'shield stand'], 'store', p.cards(), 'the coat of whoever is on duty')
def bins(p, q): p.goods(q['id'], 'for sale', p.folk, 'full', 'saltrice, loose in the bin')
def offer(p, q):
    if q['role'] == 'altar':
        for s in ('left', 'right'): p.add('flank', 'candle stand', 'light', [{'at': q['id'], 'side': s, 'gap': g, 'slide': k} for g in (.12, .3, .5) for k in (0., .3, -.3)], 'lit at either hand of the altar')
    p.goods(q['id'], 'offerings', p.folk, 'some' if q['role'] == 'altar' else 'few', p.h.shrine(q))
def bare(p, q): p.h.hanging(p, q)
def clear(p, q): p.leave(q['id'], q.get('note') or {'guard post': 'a guard stands here', 'open hearth': 'the household sits round it'}.get(q['role'], 'kept clear for its use'))
def rugged(p, q): p.add('mat', 'rush rug', 'dressing', [{'middle': q['id'], 'faces': f} for f in 'sewn'], 'soft floor for the children'); clear(p, q)
def pew(p, q): p.add('pew', 'back bench', 'seat', [{'fills': q['id']}], q.get('note') or 'faces the first shrine', must=True, user='worshippers', serves=p.serves)
def game(what, piece=None, by='the smith', role='station'):
    """A usable piece the game holds; where none is held yet its spot is kept and the piece is asked for."""
    if piece is None: return lambda p, q: (p.wants.append(f"{what}, usable, for {q['id']}"), p.leave(q['id'], f'{what} stands here: the game\'s own usable piece, not yet in the table'))
    return lambda p, q: p.add(piece.replace(' ', '-'), piece, role, [{'fills': q['id']}, {'middle': q['id'], 'faces': 's'}]+p.cards(), q.get('note') or f'{what} for the day\'s work', must=True, serves=p.serves, **(dict(user=by) if role == 'station' else {}))


def broker(p, q): long(p, q, 4, q.get('note') or 'samples are poured out and priced here', goods=('for sale', 'some', 'samples of cloth, rice and dye'))
def mess(p, q): long(p, q, 4 if q['extent'][0] < 2.8 else 8 if q['extent'][0] > 3.4 else 6, q.get('note') or 'everyone on this turn eats together')
def maps(p, q):
    if p.rec['shell'] == 'Canal02Return1': p.add('maps', 'thorn map table', 'table', [{'middle': q['id'], 'faces': f} for f in p.h.long(q)], q['note'], must=True, user=p.folk, serves=p.serves); p.leave(q['id'], 'the plan covers the whole table, and the crews stand round it'); return
    long(p, q, 2, q.get('note') or '', goods=('papers', 'full', 'field maps and claims'))


def measure(p, q): i = p.add('bench', 'thorn measuring bench', 'table', p.spot(q), q['note'], must=True, user=p.folk, serves=p.serves); p.goods(i, 'tools', p.folk, 'few', 'a saw, a mallet and a list of lengths')
def quiet(p, q): i = p.add('table', 'small table', 'table', p.spot(q, False)+p.cards(), q['note'], must=True, user='the purse-cutter', serves=p.serves); seats(p, i, 2, ['the purse-cutter', 'a learner'])


def pitch(p, q):
    """A stall inside a hall: a table to sell across, its goods behind."""
    i = p.add('stall', 'work table', 'table', p.spot(q), 'a trader who rents this pitch by the day', must=True, user='a trader', serves=p.serves); p.goods(i, 'for sale', 'a trader', 'full', p.h.pitch(p)); a, b = p.h.pitched(p)
    p.add('store', a, 'store', [{'at': i, 'side': s, 'gap': .1} for s in ('left', 'right')], 'behind the stall'); p.add('store', b, 'store', [{'at': i, 'side': s, 'gap': .1} for s in ('right', 'left')], 'what is not yet unpacked')


ORDER = {'berth': 0, 'watch bunk': 0, 'chest': 1, 'table': 2, 'desk': 2, 'hearth': 2, 'open hearth': 2, 'dresser': 3, 'wall shelf': 6, 'pegs': 6, 'stores': 5, 'stack': 5, 'bare wall': 7}
ROLE = {'berth': bed, 'chest': chest, 'stores': stores, 'dresser': dresser, 'table': table, 'reading table': table, 'pegs': pegs, 'wall shelf': wallshelf, 'kitchen bench': workside, 'desk': desk, 'hearth': fire, 'open hearth': fire, 'counter': counter, 'receiving bench': counter,
        'receiving counter': counter, "factor's bench": counter, 'arms rack': rack, 'household niche': offer, 'ancestor niche': offer, 'shrine': offer, 'altar': offer, 'bare wall': bare, 'stack': stack, 'sack stack': stack, 'hide stack': stack, 'play floor': rugged, 'work floor': clear, 'drill floor': clear, 'robing floor': clear,
        'open floor for receptions': clear, 'open floor between claimants': clear, 'open hold floor': clear, 'guard post': clear, 'lookout': clear, 'hiding spot': clear, 'quiet way out': clear, 'public balance': clear, 'pew': pew, 'grain bin': bins, "brokers' table": broker, 'private table': broker, 'mess table': mess, "guards' table": mess, 'refectory table': mess,
        'dining table': mess, 'map table': maps, 'quiet corner': quiet, 'pitch': pitch, 'strongbox': chest, 'anvil': game('an anvil', 'anvil'), 'grindstone': game('a grindstone', 'grindstone'), 'armour workbench': game('an armour workbench', 'armour bench'), 'enchanting table': game('an enchanting table'), 'loom': T.loom,
        'tanning rack': game('a tanning rack'), 'straw post': game('straw post', 'thorn practice post', role='store'), **{k: game(k, 'thorn '+k, role='store') for k in ('timber rack', 'candle bank', 'great pot')}, 'roll rack': game('roll rack', 'dres roll rack', role='store'),
        **{k: (lambda p, q, H=H: p.add('rail', 'thorn '+q['role'], 'dressing', [{'hung': q['id']+'-wall', 'along': 'middle', 'height': h} for h in H], q['note'], must=True)) for k, H in (('practice wall', (1.2, 1.12, 1.3)), ('sickle rack', (1.6, 1.5, 1.7)))}, 'bookcase': game('bookcase', 'dres bookcase', role='store'), 'measuring bench': measure, **{k: game(k, k, role='store') for k in ('cloth rack', 'rope coil')}}


# ------------------------------------------------------------------------------------------- the places taken
class Fit:
    """What stands so far, and whether one more thing may stand beside it: the check's own rules, tried on one thing at a time."""

    def __init__(self, rec, world, pieces):
        self.rec, self.w = rec, world; self.room = Room(rec, world, pieces); self.L = {}; self.body = {}; self.sat = set(); D = [self.room.parts[f'door-{i+1}'] for i in range(len(rec['doors']))]
        self.ways = [LineString([p['at'][:2], d['arrival'][:2]]).buffer(.47, cap_style='flat').union(Point(np.array(p['at'][:2])+np.array(p['look'], float)*C.STEP).buffer(C.CLEAR+.02)) for p, d in zip(D, rec['doors'])]; self.leaves = [Point(p['at'][:2]).buffer(C.LEAF+.01) for p in D]; self.z = [d['arrival'][2] for d in rec['doors']]

    def panes(self):
        """The room's windows, written by the export: [x0, y0, x1, y1, foot, head]."""
        if not hasattr(self, 'panes_'): f = WORK/self.rec['shell']/'windows.json'; self.panes_ = json.loads(f.read_text()) if f.exists() else []
        return self.panes_

    def glass(self, t):
        """Whether a hung thing covers part of a window. The pane stands back in the wall; a shelf may run on under its sill."""
        r, up = (.17, .04) if t.t.piece.get('tops') else (.25, .04)          # nor its surround of stone
        return any(min(t.hi, z1)-max(t.lo, z0) > up and t.plan.intersection(LineString([(x0, y0), (x1, y1)]).buffer(r, cap_style='square')).area > .0015 for x0, y0, x1, y1, z0, z1 in self.panes())

    def hides(self, t, h):
        """Whether a standing thing hides a hung one from the room: a quarter of its height behind it, and a third of its width."""
        if t.t.piece['kind'] in ('hung', 'rug', 'over') or h.t.piece['kind'] != 'hung' or t.t.on is not None or t.hi-t.lo < 1.25 or not t.lo-.2 < h.lo < t.lo+2.6: return False
        return t.hi-h.lo > .25*(h.hi-h.lo) and t.plan.buffer(.35).intersection(h.plan).area > .35*h.plan.area

    def bars(self, t):
        """Whether a tall standing thing stands before more than a fifth of a window."""
        if t.t.piece['kind'] in ('hung', 'rug', 'over') or t.t.on is not None or t.hi-t.lo < 1.4 or t.t.piece['kind'] in ('bed', 'seat') or 'drying' in t.t.row['piece']: return False
        return any(t.hi > z0+.3 and t.lo < z1 and LineString([(x0, y0), (x1, y1)]).buffer(1.1, cap_style='flat').intersection(t.plan).area > .2*math.dist((x0, y0), (x1, y1))*.25 for x0, y0, x1, y1, z0, z1 in self.panes())

    def astride(self, t):
        """The table or chest a drying frame is stood over: its two feet miss it, its cloths and poles do not."""
        a = 'drying rack' in (t.t.row.get('piece') or '')
        for j, o in self.L.items():
            r, q = (t, o) if a else (o, t)
            if o is t or (not a and 'drying rack' not in (o.t.row.get('piece') or '')) or q.flat or q.t.piece['kind'] in ('hung', 'over') or q.t.on is not None: continue
            if r.lo-.2 < q.lo < r.lo+1.4 and q.hi > r.lo+.62 and r.plan.convex_hull.intersection(q.plan).area > .01: return j
        return None

    def framed(self, t):
        """Whether a hanging lies over the stones of a way through."""
        if not hasattr(self, 'ways_'): f = WORK/self.rec['shell']/'ways.json'; self.ways_ = json.loads(f.read_text()) if f.exists() else []
        return any(k == 'way' and z-.3 < t.lo < z+2.3 and LineString([(x0, y0), (x1, y1)]).buffer(.30, cap_style='flat').intersection(t.plan).area > .10*max(.02, t.plan.area) for k, x0, y0, x1, y1, z in self.ways_)

    def across(self, t):
        """Whether a thing taller than a table stands into the frame of a way through, or along the parapet of a stairwell."""
        if t.t.piece['kind'] in ('hung', 'rug', 'over') or t.t.on is not None: return False
        low = t.t.piece['kind'] in ('bed', 'seat') or t.hi-t.lo < 1.2          # a bench or a table may stand near a way, never across half of it
        if not hasattr(self, 'ways_'): f = WORK/self.rec['shell']/'ways.json'; self.ways_ = json.loads(f.read_text()) if f.exists() else []
        return any(abs(z-t.lo) < .5 and not (low and k != 'way') and LineString([(x0, y0), (x1, y1)]).buffer(.45 if low else .8 if k == 'way' else .3, cap_style='flat').intersection(t.plan).area > (.07 if low else .012) for k, x0, y0, x1, y1, z in self.ways_)

    def bodies(self, t, on):
        k = t.t.piece; o = t.t; works = 'use' in k and o.id not in self.sat
        if not works and 'enter' not in k: return None
        base = self.L.get(on); z = base.t.pose[2] if base else self.room.part(on)['at'][2] if on else o.pose[2]; r = C.WORK if works else C.STAND; out = []
        for e in (k['use'] if works else k['enter']):
            v, c = o.way(e['side']), o.middle(); ref = (base or t).plan; g = np.concatenate([np.array(q.exterior.coords) for q in getattr(ref, 'geoms', [ref])]); xy = c+v*(float((g@v).max()-c@v)+C.WORK+.05) if works else o.world(e['stand']); rx = r if works else C.STAND_DEEP
            out.append((Polygon(U.turned([(-rx, -r), (rx, -r), (rx, r), (-rx, r)], np.arctan2(v[1], v[0]))+xy), z))
        return out

    def open(self, body, z, skip):
        if any(l.intersects(body) for l in self.leaves): return False
        x0, y0, x1, y1 = body.bounds
        for j, q in self.L.items():
            if j in skip or q.flat: continue
            if not hasattr(q, 'reach_'): B = np.array([p.bounds for _, _, p in q.layers]); q.reach_ = (*B[:, :2].min(0).tolist(), *B[:, 2:].max(0).tolist())
            b = q.reach_
            if b[0] > x1 or b[2] < x0 or b[1] > y1 or b[3] < y0: continue
            if any(min(h, z+1.8)-max(l, z+.1) > .02 and p.intersects(body) for l, h, p in q.layers): return False
        xs = C.cells(body.buffer(-.02), .1); return not self.w.inside(np.array([[x, y, z+h] for x, y in xs for h in (.1, .4, .7, 1., 1.3, 1.6, 1.78)])).any()

    def tries(self, row):
        """The Laid thing where this row's place is good, else why not."""
        try: th = self.room.put(row)
        except U.Unput as e: return None, str(e)
        t = C.Laid(th); i = row['id']; why = self.wrong(t, row)
        if why: del self.room.things[i]; return None, why
        self.L[i] = t; b = self.bodies(t, th.on); self.body[i] = b; return t, None

    def wrong(self, t, row):
        i = row['id']; on = t.t.on
        for j, o in self.L.items():
            if t.flat == o.flat and on != j and t.crosses(o) > C.SKIN: return f'goes into {j}'
        for a, b, p in t.layers:
            q = p.buffer(-C.SKIN)
            if q.is_empty: continue
            xy = C.cells(q)
            if t.flat:
                if self.w.inside(np.column_stack((xy, np.full(len(xy), b+.04)))).mean() > .05: return 'under the building'
                continue
            zs = np.arange(a+.03, max(b-.02, a+.04), .1); zs = zs[(zs < t.hi-.35) | (t.t.piece['kind'] != 'over')]; zs = zs[(zs > t.lo+.12) | (on not in self.room.parts)]
            if len(zs) and self.w.inside(np.array([[x, y, z] for x, y in xy for z in zs]), .005).any(): return 'the building is in it'
        kind = t.t.piece['kind']
        if kind not in ('station', 'hearth') and not (on or '').startswith('light'):          # the check's own flames
            for f in self.rec.get('fires') or []:
                x, y, z = f['at']; c = Point(x, y); r = .22 if f['kind'] == 'candle' else f.get('width', .6)/2+.15; q = Point((f.get('light_at') or f['at'])[:2]); g = LineString([c, q]).buffer(r) if c.distance(q) > .01 else c.buffer(r)
                if any(b > z-.02 and a < z+(.55 if f['kind'] == 'candle' else 1.1) and p.intersects(g) for a, b, p in t.layers): return f"in the flame of {f['id']}"
        if on is None and kind not in ('hung', 'over'):
            xy = C.cells(t.layers[0][2]); down = self.w.cast(np.column_stack((xy, np.full(len(xy), t.lo+.2))), [0, 0, -1])
            for q in ((.03, 0), (-.03, 0), (0, .03), (0, -.03)):          # a gap between two boards is no hole: the check's own measure
                if (gap := down > .23).any(): down[gap] = np.minimum(down[gap], self.w.cast(np.column_stack((xy[gap]+q, np.full(gap.sum(), t.lo+.2))), [0, 0, -1]))
            if (np.abs(down-.2) > .03).mean() > .1: return 'no level floor under it'
        for way, z in zip(self.ways, self.z):
            if not t.flat and t.lo < z+C.HEADWAY and t.hi > z+.02 and t.plan.intersects(way): return 'in the way in'
        if kind in ('hung', 'over'):
            for l in self.rec['lights']:
                if l['kind'] == 'daylight' and t.lo < l['at'][2]+.3 and t.hi > l['at'][2]-.3 and Polygon(t.plan.envelope.exterior).buffer(.25).intersects(LineString([l['at'][:2], (l['at'][0]+.01, l['at'][1])])): return 'covers a window'
        if kind == 'hung' and self.glass(t): return 'hangs across a window'
        if kind == 'hung' and self.framed(t): return 'hangs over the stones of a way through'
        if j := self.astride(t): return f'a drying frame and {j} stand in each other'
        if self.bars(t): return 'stands before a window'
        if self.across(t): return 'stands across a way through'
        for j, o in self.L.items():
            if j != t.t.id and (self.hides(t, o) or self.hides(o, t)): return f'one of it and {j} hides the other'
        if kind == 'hung' and backed(self.w, t.t) > .12: return 'hangs over an opening'
        if t.t.piece.get('lid'):
            p = t.plan.buffer(-.05); a, b = t.hi, t.hi+t.t.piece['lid']; xy = C.cells(p)
            if self.w.inside(np.array([[x, y, z] for x, y in xy for z in np.arange(a+.05, b, .1)]), .005).any(): return 'its lid meets the building'
            if any(min(d, b)-max(c, a+.02) > .02 and q.intersects(p) for o in self.L.values() for c, d, q in o.layers): return 'its lid meets something'
        for j, o in self.L.items():
            if o.t.piece.get('lid') and any(min(d, o.hi+o.t.piece['lid'])-max(c, o.hi+.02) > .02 and q.intersects(o.plan.buffer(-.05)) for c, d, q in t.layers): return f'stops the lid of {j}'
        b = self.bodies(t, on)
        if b:
            ok = [self.open(q, z, (i, on)) for q, z in b]
            if not (any(ok) if 'enter' in t.t.piece else all(ok)): return 'nobody can come to it'
        if not t.flat:
            for j, b in self.body.items():             # and whoever used what stood here before still can
                if not b or j == on or self.L[j].t.piece['kind'] != 'seat' and kind == 'seat' and (row['put'].get('at') == j): continue
                self.L[i] = t; ok = [self.open(q, z, (j, self.L[j].t.on)) for q, z in b]; del self.L[i]
                if not (any(ok) if 'enter' in self.L[j].t.piece else all(ok)): return f'stands where {j} is used'
        return None


class World(U.Drawn):
    """The drawn room, with only the solids near a question asked: the answers are the check's own."""

    def __init__(self, tris, rows): super().__init__(tris, rows); self.r = np.einsum('nij,nj->ni', np.abs(self.R), self.h); self.lo, self.hi = self.c-self.r, self.c+self.r

    def inside(self, p, skin=0.):
        p = np.asarray(p, float).reshape(-1, 3); out = np.zeros(len(p), bool)
        if not len(p): return out
        a, b = p.min(0), p.max(0)
        for i in np.flatnonzero(((self.lo <= b) & (self.hi >= a)).all(1)): out |= (np.abs((p-self.c[i])@self.R[i]) <= self.h[i]-skin).all(1)
        return out


class Room(U.Room):
    """The shared Room, each stretch of bare wall measured once an interior."""
    keep = {}

    def __init__(self, record, world, pieces):
        k = json.dumps(record, sort_keys=True, default=str)          # another interior, or this one built anew: nothing measured before holds
        if Room.now != (k, len(getattr(world, 't', getattr(world, 'c', ())))): Room.now = (k, len(getattr(world, 't', getattr(world, 'c', ())))); Room.keep.clear(); Floors.keep.clear()
        super().__init__(record, world, pieces)
    now = None

    def once(self, name, *a):
        k = (name, *[np.asarray(v, float).round(4).tobytes() for v in a])
        if k not in self.keep:
            try: self.keep[k] = getattr(super(), name)(*a), None
            except U.Unput as e: self.keep[k] = None, str(e)
        v, bad = self.keep[k]
        if bad: raise U.Unput(bad)
        return v

    def stands(self, *a): return self.once('stands', *a)
    def run(self, *a): return self.once('run', *a)
    def true(self, *a): return self.once('true', *a)
    def wall(self, d, spot, width, heights, starts=(0.,)): return self.once('wall', d, spot, width, heights, starts)


class Floors(C.Floors):
    """The check's floors: the bare room read once, and a storey walked again only when what stands on it changes."""
    keep = {}

    def __init__(self, room, spots, meant=()):
        K = self.keep
        if 'bare' not in K: super().__init__(room, spots); K['bare'] = {a: getattr(self, a) for a in ('lo', 'z', 'bare')}
        self.__dict__.update(K['bare']); self.world, self.rises, self.spots, self.seen = room.world, K.setdefault('rises', {}), spots, {}
        self.first = [w[:1]+b[1:] for w, b in zip(self.maps(meant), self.maps(()))]; self.home = [self.start(i, self.first[i]) for i in range(len(self.z))]; Floors.last = self; self.narrow = sorted(set().union(*(g for i, m in enumerate(self.maps(())) for g in self.start(i, m)[0]))-set().union(*(g for h in self.home for g in h[0])))

    def at(self, lab, p, r=.45):
        A = self.keep.setdefault('at', {}); k = (id(lab), *map(float, p), r)
        if k not in A: A[k] = super().at(lab, p, r)
        return A[k]

    def maps(self, things):
        out = []; M = self.keep.setdefault('maps', {}); M.clear() if len(M) > 1500 else None; R = self.keep.setdefault('marks', {})
        for n, (q, m) in enumerate(zip(self.z, self.bare)):
            on = [t for t in things if not t.flat and t.hi > q+.08 and t.lo < q+1.8]; k = (n, frozenset((t.t.row.get('piece') or t.t.row['id'], *t.t.pose) for t in on))
            if k not in M:
                m = m.copy()
                for t in on:
                    r = (n, t.t.row.get('piece') or t.t.row['id'], *t.t.pose)
                    if r not in R:
                        g = [((C.cells(p, C.CELL/2)-self.lo)/C.CELL).astype(int) for a, b, p in t.layers if b > q+.08 and a < q+1.8]; g = np.unique(np.concatenate(g), axis=0) if g else np.zeros((0, 2), int); R[r] = g[((g >= 0) & (g < m.shape)).all(1)]
                    m[R[r][:, 0], R[r][:, 1]] = False
                far = C.ndi.distance_transform_edt(np.pad(m, 1))[1:-1, 1:-1]*C.CELL; M[k] = [C.ndi.label(far >= w)[0] for w in (C.WIDE, C.WALK, C.SLIM)]
            out.append(M[k])
        return out


C.Floors = Floors; U.Room = Room                         # put.lay makes its rooms by this name


def blame(plan, room, have, rec, first):
    """The things that shut a way between them, where no one of them does: the least needed first, and only as many as open it."""
    F = Floors.last; own = {u['use']: next((e['row']['id'] for e in plan.rows if e.get('spot') == u.get('reserve') and u.get('reserve')), None) for u in rec['uses']}; more = {e['row']['id']: len(e['alts']) for e in plan.rows if e['alts']}
    L = {i: C.Laid(t) for i, t in room.things.items()}; L = {i: t for i, t in L.items() if not t.flat and t.lo < t.t.pose[2]+1.9 and t.t.on not in L}
    rank = lambda e: (bool(e['row'].get('must')), e['row']['role'] == 'seat'); E = [e['row']['id'] for e in sorted(reversed([e for e in plan.rows if e['row']['id'] in L and e['row']['id'] in have]), key=rank)]; off = []
    lost = F.lost([t for t in map(C.Laid, room.things.values()) if not t.flat and t.lo < t.t.pose[2]+1.9])[0]
    mine = [i for i in {own.get(k) for k in lost} if i in have and first[i]+1 < more[i]] if len(lost) < 3 else []
    if mine: return mine[:1]                           # where it stands nobody can come to it: it moves, not its neighbours
    for i in E:
        off.append(i)
        if not F.lost([t for k, t in L.items() if k not in off])[0]: break
    else: return []
    for i in list(off[:-1]):
        if not F.lost([t for k, t in L.items() if k not in off or k == i])[0]: off.remove(i)
    return off[:1]


def adopt(rec, plan, things):
    """The record as the room now is: a spot goes where its furniture went, with the place it is used from; a spot nothing stands on is given up."""
    rec = dict(rec, reserves=[dict(q) for q in rec['reserves']]); E = {e['spot']: e['row']['id'] for e in plan.rows if e.get('spot')}; Q = {q['id']: q for q in rec['reserves']}; gone = set(); at = {}
    for k, i in E.items():
        t = things.get(i); q = Q[k]
        if t is None: gone.add(k); continue
        own = t.piece['enter'][0]['side'] if t.piece['kind'] == 'bed' else t.piece['front']; look = t.way(own); m = t.middle(); a = np.arctan2(look[1], look[0])-np.pi/2; z = q['position'][2]
        q['position'] = [round(float(m[0]), 3), round(float(m[1]), 3), z, round(float(np.arctan2(np.sin(a), np.cos(a))), 5)]
        p = m+look*(t.half(look)+.5); at[k] = [round(float(p[0]), 3), round(float(p[1]), 3), z]
        if t.piece['kind'] == 'bed': q['extent'] = [2.1, .95, q['extent'][2]]
    rec['uses'] = [dict(u, at=at.get(u.get('reserve'), u['at']), **({'size': [.95, .95]} if u.get('reserve') in at else {})) for u in rec['uses'] if u.get('reserve') not in gone]; rec['reserves'] = [q for q in rec['reserves'] if q['id'] not in gone]
    old = {q['id']: q['position'] for q in plan.rec['reserves']}; beds = [k for k in old if k.startswith('berth')]; keep = []
    for q in rec['reserves']:                          # a sleeper wakes beside the bed, wherever it now stands
        if q['role'] == 'wake':
            b = min((k for k in beds if abs(old[k][2]-q['position'][2]) < 1), key=lambda k: np.hypot(old[k][0]-q['position'][0], old[k][1]-q['position'][1]), default=None)
            if b in gone: continue
            if b in at and np.hypot(Q[b]['position'][0]-old[b][0], Q[b]['position'][1]-old[b][1]) > .1: q['position'] = [*at[b], q['position'][3]]
        keep.append(q)
    stand = [C.Laid(t) for t in things.values() if t.piece['kind'] not in ('rug', 'hung', 'over')]      # a floor point under furniture is no longer floor; each use keeps its own
    rec['reserves'] = keep; rec['checks'] = {k: p for k, p in rec['checks'].items() if not any(t.lo < p[2]+1 and t.lo > p[2]-.5 and t.plan.distance(C.Point(p[:2])) < .5 for t in stand)}
    return rec


PATIENCE = 150          # seconds: after this a room is not tried over again for what found no place in it


def settle(rec, plan, solids, tris):
    """(furnish.json, faults, Room, what was left out). Each thing takes its first good place; what then shuts a way moves on to its next."""
    # what a room cannot do without is placed first, with whatever it stands on or beside, so the rest gives way to it
    kin = {e['row']['id']: U.needs(dict(put=e['alts'][0][1])) for e in plan.rows if e['alts']}; must = {e['row']['id'] for e in plan.rows if e['row'].get('must')}; more = list(must)
    while more: more = [j for i in more for j in kin.get(i, ()) if j in kin and j not in must]; must |= set(more)
    plan.rows.sort(key=lambda e: 3 if e['row']['id'] not in must else 0 if e['row']['role'] == 'bed' else 1 if own.like(e['row'].get('piece')) in ('household chest', 'strong chest', 'reed chest') else 2)
    base = rec; pieces = C.table()['pieces']; world = World(tris, solids) if tris is not None else U.Boxes(solids); first = {e['row']['id']: 0 for e in plan.rows}; need = {e['row']['id']: U.needs(dict(put=e['alts'][0][1])) for e in plan.rows if e['alts']}; Floors.keep.clear(); Room.keep.clear()
    from furnish.reach import Used; reach = Used(base, solids); T = lambda room, rows: [room.things[r['id']] for r in rows if r['id'] in room.things]

    began = time.time(); late = lambda: time.time()-began > PATIENCE
    seen = {}
    def run(first, rounds=80):
        first = dict(first); out = {}; rec = base
        for turn in range(rounds):
            F = Fit(base, world, pieces); rows = []; why = {}
            F.sat = {w['at'] for e in plan.rows if e['alts'] and e['row']['role'] == 'seat' for _, w in e['alts'][:1] if 'at' in w}
            for e in plan.rows:
                r = dict(e['row']); i = r['id']
                if e['alts'] is None: rows.append(r); continue
                for n in range(first[i], len(e['alts'])):
                    piece, w = e['alts'][n]; r.update(piece=piece, put=w); t, y = F.tries(r); why.setdefault(i, y or '') if not t else None
                    if t: first[i] = n; rows.append(r); break
                else: first[i] = len(e['alts']); out[i] = why.get(i) or out.get(i, 'shut a way')
            have = {r['id'] for r in rows}; parts = set(F.room.parts); keep = lambda r: r['role'] != 'goods' or r['put']['on'] in have or r['put']['on'] in parts and r['put']['on'] not in first
            rows = [r for r in rows if keep(r)]; f = dict(room=base['shell'], kind=kind(base), **H.whose(base['shell']), about=plan.h.about, table=C.table()['digest'], things=rows, left_free=[q for q in plan.free if q['at'] in parts])
            rec = adopt(base, plan, F.room.things)
            beds = {e['row']['id']: e['spot'] for e in plan.rows if e['row']['role'] == 'bed'}
            for r in rows:
                if r['id'] in beds: r['put'] = {'fills': beds[r['id']]}
            real = C.Boxes, C.Drawn; C.Boxes = C.Drawn = lambda *a: world
            try: faults, room = C.check(rec, f, solids, drawn=tris)
            finally: C.Boxes, C.Drawn = real
            order = {e['row']['id']: k for k, e in enumerate(plan.rows)}; moved = set()
            for i, w in faults:
                hit = [i]*(i in first)+[j for j in first if j != i and f' {j}' in w.replace(')', ' ').replace(',', ' ').replace(';', ' ')+' ' and j in have]
                hit = [j for j in hit if j in have and first[j] < len(next(e for e in plan.rows if e['row']['id'] == j)['alts'] or ())]
                if i == 'room': hit = blame(plan, room, have, rec, first) if 'no way' in w else []
                if hit: moved.add(max(hit, key=order.get))
            if not moved:          # the room as a person walks it: what shuts anybody out from a bed, a seat or a work place moves on
                bad, by = reach.culprit(T(room, rows)); a = len(next((e['alts'] for e in plan.rows if e['row']['id'] == by), None) or ())
                if bad and by in first and first[by] < a: moved.add(by); seen.setdefault(by, set()).update(bad)
            if not moved or rounds < 80 and late(): break
            for i in moved: first[i] += 1
        return rec, f, faults, room, {i: w for i, w in out.items() if i not in have}, first, F

    best = run(first)
    # A thing that ran out of places while others stood in its way is tried again from its first place, now that the room is settled; what then
    # shuts a way moves on as before. Kept only where the room is the better for it: no new fault, fewer needed things missing.
    needed = {e['row']['id'] for e in plan.rows if e['row'].get('must')}; ways = lambda b: sum(not later(w) for _, w in b[2]); score = lambda b: (ways(b), len(needed & set(b[4])), len(b[4]))
    for i in [e['row']['id'] for e in plan.rows if e['row']['id'] in needed & set(best[4])]:
        if i not in best[4] or late(): continue
        again = dict(best[5]); again[i] = 0
        for e in plan.rows:
            if i in need.get(e['row']['id'], ()): again[e['row']['id']] = 0
        b = run(again, 40)
        if score(b) < score(best): best = b
    # What gave way to a thing that has itself gone since is asked back, all at once.
    back = [i for i, w in best[4].items() if w == 'shut a way' and i not in needed]
    if len(back) > 2 and not late():
        b = run(dict(best[5], **{i: 0 for i in back}), 40)
        if score(b) < score(best): best = b
    # the last pass: nothing blank, bare or dark (dress.py). It works on the room exactly as it was kept, so the ways are read there again.
    import dress
    rec, f, faults, room, out, _, F = best; real = C.Boxes, C.Drawn; C.Boxes = C.Drawn = lambda *a: world
    try:
        had = {r['id'] for r in f['things']}; C.check(rec, f, solids, drawn=tris); rows, free = dress.enrich(F, plan, rec, f['things'], f['left_free'], reach); f = dict(f, things=rows, left_free=free); faults, room = C.check(rec, f, solids, drawn=tris)
        # whatever this pass added goes again where it stops the use of something: the nearest first, until the fault is gone
        hard = lambda F: {i for i, w in F if not later(w)}
        def without(things, gone):          # a thing goes with whatever stands on it or is drawn up to it
            gone = set(gone)
            while more := {r['id'] for r in things if r['id'] not in gone and gone & set(U.needs(r))}: gone |= more
            return [r for r in things if r['id'] not in gone]
        def heal(f, faults, room):
            for i in sorted(hard(faults)):
                at = room.things[i].middle() if i in room.things else None; near = sorted((r['id'] for r in f['things'] if r['id'] not in had and r['id'] in room.things), key=lambda j: 0 if at is None else float(np.hypot(*(room.things[j].middle()-at))))
                for j in near[:8]:
                    less = without(f['things'], [j]); F2, room2 = C.check(rec, dict(f, things=less), solids, drawn=tris)
                    if i not in hard(F2) and (len(hard(F2)) < len(hard(faults)) or not hard(F2) & hard(faults)): f = dict(f, things=less); rows, faults, room = less, F2, room2; break
            return f, faults, room
        for _ in range(6):          # the check speaks of seats nobody can reach only when every way is open: heal again until it is silent
            was = hard(faults); f, faults, room = heal(f, faults, room); rows = f['things']
            if not hard(faults) or hard(faults) == was: break
        if any(i == 'room' for i, w in faults if not later(w)):          # several shut a way between them: the last to come go first, then back come those that were not to blame
            new = [r['id'] for r in f['things'][::-1] if r['id'] not in had and r['id'] in room.things and room.things[r['id']].piece['kind'] not in ('over', 'hung') and not C.Laid(room.things[r['id']]).flat]; shut = lambda gone: 'room' in hard(C.check(rec, dict(f, things=without(f['things'], gone)), solids, drawn=tris)[0]); lo, hi = 0, len(new)
            if new and not shut(new):
                while hi-lo > 1:
                    mid = (lo+hi)//2; lo, hi = (lo, mid) if not shut(new[:mid]) else (mid, hi)
                gone = new[:hi]
                for i in list(gone[:-1]):
                    if not shut([j for j in gone if j != i]): gone.remove(i)
                f = dict(f, things=without(f['things'], gone)); rows = f['things']; faults, room = C.check(rec, f, solids, drawn=tris)
        f, faults, room = heal(f, faults, room); rows = f['things']          # what the opening of a way brought to light
        for _ in range(12):          # a seat or a table of this pass that nobody can walk to is not kept
            bad, by = reach.culprit(T(room, rows)); mine = [i for i in ([by] if by else [])+bad if i not in had]
            if not mine: break
            f = dict(f, things=without(f['things'], mine[:1])); rows = f['things']; faults, room = C.check(rec, f, solids, drawn=tris)
        if any('dark at night' in w for _, w in faults):          # a lantern goes with the table it hung over: light what that left dark
            stay = {r['id'] for r in f['things']}
            for i in [i for i in F.L if i not in stay]: del F.L[i]; F.room.things.pop(i, None); F.body.pop(i, None)
            rows, _ = dress.enrich(F, plan, rec, list(f['things']), f['left_free'], reach, light=True); f = dict(f, things=rows); faults, room = C.check(rec, f, solids, drawn=tris)
        faults = list(faults)+[(i, f'nobody can walk to it: {by} is in the way') for i in bad]
    finally: C.Boxes, C.Drawn = real
    out = dict(out); plan.moved = {i: sorted(b) for i, b in seen.items() if i in room.things}; return rec, f, faults, room, out


def later(words): return any(w in words for w in ('wall is blank', 'it is bare', 'dark at night'))          # what the last pass sees to


def key(k):
    src = b''.join((HERE/n).read_bytes() for n in ('furnishing.py', 'trades.py', 'households.py', 'groups.py', 'dress.py', 'own.py'))+b''.join((ROOT/'kits/core/furnish'/n).read_bytes() for n in ('put.py', 'check.py', 'reach.py', 'table.json', 'made/thorn.json'))
    plan = json.loads((WORK/k/'room.plan.json' if (WORK/k/'room.plan.json').exists() else ROOMS/f'{k}.json').read_text()); plan.pop('gives', None)          # where a give lies follows the furniture: it is no reason to fit the room again
    return hashlib.sha1(src+json.dumps(plan, sort_keys=True).encode()+(ROOMS/f'solids/{k}.json').read_bytes()).hexdigest()


def text(f):
    """furnish.json as it is written: one thing a line."""
    head = {a: b for a, b in f.items() if a not in ('things', 'left_free')}; return '{'+json.dumps(head)[1:-1]+',\n "things": [\n'+',\n'.join('  '+json.dumps(r) for r in f['things'])+'\n ],\n "left_free": '+json.dumps(f['left_free'])+'}\n'


def stands(plan, old):
    """Whether a room fitted to an older plan still answers the new one: every use asked for is there, of the same kind and size, between the same walls."""
    A, B = ({q['id']: (q['role'], q['room'], tuple(round(v, 2) for v in q['extent'])) for q in r['reserves']} for r in (plan, old))
    return all(B.get(i) == q for i, q in A.items()) and [(x['id'], x['area']) for x in plan['rooms']] == [(x['id'], x['area']) for x in old['rooms']]


def worded(old, plan):
    """The older fit with the words of the new plan: who lives there, what it gives, whose each bed is."""
    N = {q['id']: q for q in plan['reserves']}; new = {**old, **{k: plan[k] for k in ('built', 'gives', 'purpose', 'serves', 'lights', 'fires') if k in plan}}
    new['reserves'] = [{**q, **{w: N[q['id']][w] for w in ('note', 'sleeper') if w in N.get(q['id'], {})}} for q in old['reserves']]; return new


def job(a):
    k, fresh = a; t = time.time(); plan0 = WORK/k/'room.plan.json'; rec = json.loads((plan0 if plan0.exists() else ROOMS/f'{k}.json').read_text()); sh = WORK/k/'shell.npy'; path = ROOMS/f'furnish/{k}.json'; done = WORK/k/'furnish.key'; fit = WORK/k/'room.fit.json'; h = key(k)
    if not fresh and path.exists() and fit.exists() and done.exists() and done.read_text().split('\n')[0] == h:          # the export has just written the room as planned: give it back as furnished
        fit.write_text(json.dumps({**json.loads(fit.read_text()), 'gives': rec['gives']}, separators=(',', ':'))+'\n'); (ROOMS/f'{k}.json').write_text(fit.read_text()); (WORK/k/'room.json').write_text(json.dumps(json.loads(fit.read_text()), indent=1)); return k, *json.loads(done.read_text().split('\n')[1]), 0.
    if not fresh and path.exists() and fit.exists() and [old := json.loads(fit.read_text())] and (not done.exists() or stands(rec, old)):          # only words changed, or a fresh checkout with no stamps yet: the room is asked again, not fitted again
        was = (ROOMS/f'{k}.json').read_text(); (ROOMS/f'{k}.json').write_text(json.dumps(worded(old, rec), separators=(',', ':'))+'\n')
        if not keep(k)[1]: (WORK/k/'room.json').write_text(json.dumps(json.loads(fit.read_text()), indent=1)); return k, *json.loads(done.read_text().split('\n')[1]), 0.
        (ROOMS/f'{k}.json').write_text(was)
    p = Plan(rec).lay(); rec, f, faults, room, out = settle(rec, p, C.read_solids(ROOMS/f'solids/{k}.json'), np.load(sh) if sh.exists() else None)
    plain = json.dumps(rec, separators=(',', ':'))+'\n'; (ROOMS/f'{k}.json').write_text(plain); (WORK/k).mkdir(parents=True, exist_ok=True); fit.write_text(plain); (WORK/k/'room.json').write_text(json.dumps(rec, indent=1))
    if p.wants: f['wants'] = sorted(set(p.wants))
    path.parent.mkdir(exist_ok=True)
    told.tell(k, f['things']); page = text(f)
    path.write_text(page); (WORK/k/'furnish.json').write_text(page); (WORK/k/'Review').mkdir(parents=True, exist_ok=True); C.plan(room, rec, WORK/k/"Review/plan.png", 110)
    lost = [i for i in out if next(e for e in p.rows if e['row']['id'] == i)['row'].get('must')]
    (WORK/k/'moved.json').write_text(json.dumps(p.moved))          # what was moved because it shut somebody out, and from what
    res = [len(room.things), [list(x) for x in faults], out, lost]; done.write_text(h+'\n'+json.dumps(res))
    import hand
    if k in hand.HAND: hand.put(k)          # what one person put in by hand goes in again
    import fuller; fuller.put(k)          # and so does what brought the room to the middle of its kind
    cases(k)
    return k, *res, time.time()-t


def cases(k):
    """The bookcases of a house hold other books, each its own: the same size, so nothing else moves."""
    import furniture
    path = ROOMS/f'furnish/{k}.json'; f = json.loads(path.read_text()); base = {n: b for b, N in furniture.CASES.items() for n in N}; seen = {}; was = json.dumps(f['things'])
    for r in f['things']:
        b = base.get(r.get('piece'))
        if b: N = furniture.CASES[b]; r['piece'] = N[(seen.setdefault(b, sum(map(ord, k)))) % len(N)]; seen[b] += 1
    if json.dumps(f['things']) != was: path.write_text(text(f))


def sat(rows):
    """What is used from the seats drawn up to it: nobody has to stand there as well."""
    return {r['put']['at'] for r in rows if r.get('role') == 'seat' and 'at' in (r.get('put') or {})}


def keep_rows(k, f, rec, solids):
    """The faults of a room with these rows, nothing written."""
    from furnish.reach import Used
    sh = WORK/k/'shell.npy'; faults, room = C.check(rec, f, solids, drawn=np.load(sh) if sh.exists() else None); bad, by = Used(rec, solids).culprit([room.things[r['id']] for r in f['things'] if r['id'] in room.things]); return [*faults, *bad]


def rehang(k):
    """Only what hangs over another hung thing or a window is moved, to the first free stretch of the same room's walls; what has none comes down. All else stays."""
    path = ROOMS/f'furnish/{k}.json'; rec, f = json.loads((ROOMS/f'{k}.json').read_text()), json.loads(path.read_text()); P = C.table()['pieces']; sh = WORK/k/'shell.npy'; S_ = C.read_solids(ROOMS/f'solids/{k}.json'); Floors.keep.clear(); Room.keep.clear()
    F = Fit(rec, World(np.load(sh), S_) if sh.exists() else U.Boxes(S_), P); F.sat = sat(f['things']); hung = lambda r: r.get('piece') and P[r['piece']]['kind'] == 'hung'; rows = {r['id']: r for r in f['things']}; rank = lambda r: (r['id'].startswith('sign'), not r.get('must'), r['role'] == 'dressing'); W = {w['use']: w['room'] for w in rec['walls']}; gone = []; moved = []
    for r in sorted(rows.values(), key=lambda r: (bool(hung(r)), rank(r) if hung(r) else 0)):
        if 'piece' not in r and 'run' not in r and 'hung' not in (r.get('put') or {}) and not r['id'].startswith('wall'): continue
        try: t = C.Laid(F.room.put(r))
        except U.Unput: gone.append(r['id']); continue
        if not hung(r) or not F.glass(t) and not any(F.hides(o, t) for o in F.L.values()) and not any(o.t.piece['kind'] == 'hung' and t.crosses(o) > C.SKIN for o in F.L.values()): F.L[r['id']] = t; F.body[r['id']] = F.bodies(t, t.t.on); continue
        del F.room.things[r['id']]; h = P[r['piece']]['size'][2]; at = W.get(r['put'].get('hung')) or next((q['room'] for q in rec['reserves'] if (r['put'].get('hung') or '').startswith(q['id'])), None); z0 = r['put'].get('height', 1.6)
        alts = [{'hung': w, 'along': a, 'height': round(z, 2)} for z in (z0, 2.1-h/2, 1.9-h/2, 2.35-h/2) for a in (.5, .3, .7, .15, .85, 0., 1.) for w in W if W[w] == at and w.startswith('wall-')]
        for w in alts:
            if F.tries(dict(r, put=w))[0]: r['put'] = w; moved.append(r['id']); break
        else: gone.append(r['id'])
    if not gone and not moved and not keep(k)[1]: return k, [], [], []
    while True:
        more = [i for i, r in rows.items() if i not in gone and any((r.get('put') or {}).get(a) in gone for a in ('on', 'in', 'at', 'beside'))]
        if not more: break
        gone += more
    f['things'] = [r for r in f['things'] if r['id'] not in gone]
    for r in f['things']:
        if r['id'] in moved: r['pose'] = F.room.things[r['id']].pose
    path.write_text(text(f)); faults = keep(k)[1]
    for i, w in [x for x in faults if 'is blank for' in x[1]]:          # what came down left this wall bare: one small thing for its middle
        zone = i.split(':')[1]; side = w.split('its ')[1][0]
        for j, (piece, l, h) in enumerate((q, l, h) for q in ('reed flat basket', 'thorn small hanging', 'reed star') for h in (1.6, 1.8, 1.4) for u in W if W[u].endswith('.'+zone) and u.startswith('wall-') for l in [(u, a) for a in (.5, .3, .7, .15, .85)]):
            row = dict(id='sign-by-'+side+'-2'*('sign-by-'+side in {r['id'] for r in f['things']}), piece=piece, role='dressing', put={'hung': l[0], 'along': l[1], 'height': h}, why='hung where the wall was bare')
            if not F.tries(row)[0]: continue
            row.update(pose=F.room.things[row['id']].pose, form=P[piece]['form']); f['things'].append(row); path.write_text(text(f)); left = keep(k)[1]
            if len(left) < len(faults): faults = left; moved.append(row['id']); break
            f['things'].pop(); del F.L[row['id']]; del F.room.things[row['id']]
    if not faults and not path.read_text() == text(f): path.write_text(text(f)); keep(k)
    return k, moved, gone, faults


def keep(k):
    """The room as it stands, asked again: where nothing is wrong with it, it is stamped as fitted by the code and table of now, and no room is fitted afresh."""
    from furnish.reach import Used
    cases(k); path = ROOMS/f'furnish/{k}.json'; rec, f, S_ = json.loads((ROOMS/f'{k}.json').read_text()), json.loads(path.read_text()), C.read_solids(ROOMS/f'solids/{k}.json'); sh = WORK/k/'shell.npy'; f['table'] = C.table()['digest']; f = {**dict(list(f.items())[:2]), **H.whose(k), **f}
    Floors.keep.clear(); Room.keep.clear(); faults, room = C.check(rec, f, S_, drawn=np.load(sh) if sh.exists() else None); bad, by = Used(rec, S_).culprit([room.things[r['id']] for r in f['things'] if r['id'] in room.things]); faults = [list(x) for x in faults]+[[i, f'nobody can walk to it: {by} is in the way'] for i in bad]
    if not faults:
        path.write_text(text(f)); (WORK/k/'furnish.json').write_text(path.read_text())
        plain = json.dumps(rec, separators=(',', ':'))+'\n'; (WORK/k/'room.fit.json').write_text(plain); (WORK/k/'furnish.key').write_text(key(k)+'\n'+json.dumps([len(room.things), [], {}, []]))
    return k, faults


def main(want):
    if '--rehang' in want:
        with Pool(4) as p: R = p.map(rehang, [w for w in want if w != '--rehang'] or sorted(p.stem for p in ROOMS.glob('*.json')), chunksize=1)
        for k, moved, gone, faults in R:
            if moved or gone: print(k, 'moved', *moved, '| down', *gone, *[f'\n   {i}: {w}' for i, w in faults])
        print(sum(len(r[1]) for r in R), 'moved', sum(len(r[2]) for r in R), 'down', sum(len(r[3]) for r in R), 'faults'); return sum(len(r[3]) for r in R)
    if '--keep' in want:
        with Pool(4) as p: R = p.map(keep, [w for w in want if w != '--keep'] or sorted(p.stem for p in ROOMS.glob('*.json')), chunksize=1)
        for k, faults in R:
            for i, w in faults: print(k, i, w)
        print(len(R), 'interiors asked again', sum(bool(f) for _, f in R), 'with a fault'); return sum(len(f) for _, f in R)
    t = time.time(); ks = want or sorted(p.stem for p in ROOMS.glob('*.json'))
    with Pool(4, maxtasksperchild=6) as p: R = list(p.imap_unordered(job, [(k, bool(want)) for k in ks]))
    for k, n, faults, out, lost, s in sorted(R):
        if want or faults or lost: print(k, n, 'things', len(faults), 'faults', f'{s:.0f} s', *[f'\n   {i}: {w}' for i, w in faults], *[f'\n   without {i}{" (must)" if i in lost else ""}: {w}' for i, w in out.items() if want or i in lost])
    print(len(R), 'interiors', sum(r[1] for r in R), 'things', sum(len(r[2]) for r in R), 'faults', sum(len(r[3]) for r in R), 'left out', sum(len(r[4]) for r in R), 'of them needed', f'{time.time()-t:.0f} s'); return sum(len(r[2])+len(r[4]) for r in R)


if __name__ == '__main__':
    sys.modules['furnishing'] = sys.modules['__main__']; sys.exit(bool(main(sys.argv[1:])))
