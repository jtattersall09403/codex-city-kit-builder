"""The fort's five rooms: what each is, who lives in it, what stands where. South is always the court side here; `turn` lays the two southern
ranges the other way about. Copied and reworked from cities/thorn/interior (programme, uses, households) on build/thorn-interior."""
from shell import *
import joinery, functools
TABLE = json_ = None
def pieces():
    global TABLE
    if TABLE is None:
        from furnish.put import table; TABLE = table()['pieces']
    return TABLE
WAY = dict(n=(0, 1), s=(0, -1), e=(1, 0), w=(-1, 0)); SPRING, RISE = 1.45, 1.74


def stand(C, id, piece, x, y, face, role, why, z=0., show=(), must=False, **kw):
    """A thing on a spot the builder kept for it: x, y the middle of the piece, `face` the way its front looks."""
    p = pieces()[piece]; f = WAY[face] if isinstance(face, str) else (-math.sin(face), math.cos(face)); a = math.atan2(-f[0], f[1]); w, d = p['size'][:2]
    if p['kind'] == 'bed': w, d = d, w          # a bed is drawn from its long side
    C.reserves.append(dict(id=f'spot-{id}', role={'bed': 'berth'}.get(p['kind'], 'spot'), position=[x, y, z, a], extent=[round(w+.02, 3), round(d+.02, 3), max(p['size'][2], .1)], note=why)); row = dict(id=id, piece=piece, role=role, put=dict(fills=f'spot-{id}', **({'head': kw.pop('head')} if 'head' in kw else {})), why=why, **({'must': True} if must else {}), **kw); C.things.append((row, show)); return row
def hung(C, id, piece, wall, zone, along, height, why, role='dressing', show=(), **kw): C.things.append((dict(id=id, piece=piece, role=role, put=dict(hung=wall, **{'in': 'zone:'+zone}, along=along, height=height), why=why, **kw), show))
def by(C, id, piece, wall, zone, along, why, role='store', show=(), **kw): C.things.append((dict(id=id, piece=piece, role=role, put=dict(against=wall, **{'in': 'zone:'+zone}, along=along), why=why, **kw), show))
def goods(C, on, kind, owner, why, amount='some', **kw): C.things.append((dict(id=f'g-{on}', role='goods', put=dict(on=on), goods=kind, owner=owner, amount=amount, why=why, **kw), ()))
def run(C, id, zone, wall, along, wide, kind, owner, why, amount='some', height=None, show=()):
    C.things.append((dict(id=id, role='goods', put=dict(**({'hung': wall, 'height': height} if height else {'against': wall}), **{'in': 'zone:'+zone}, along=along), wide=wide, goods=kind, owner=owner, amount=amount, why=why), show))


def faces(x0, x1, y0, y1, z0, h):
    F = lambda a, b: Face([*a, z0], [*b, z0], [*a, z0+h], [*b, z0+h]); return dict(s=F((x1, y0), (x0, y0)), n=F((x0, y1), (x1, y1)), e=F((x1, y1), (x1, y0)), w=F((x0, y0), (x0, y1)))


def range_(C, W, two, wins, ups=(), arches=(-1.47, 1.47), mats=('bond', 'rubble'), upmat='rubble', fallen=(1, 1), names=('0', '1'), bars=False, north=()):
    """Two lots of a range: the vaulted one on the side -two, the timbered one with its upper room on the side two."""
    X = W-.559; Y = 2.941; one = -two; c = W/2; id = C.id; lots = {}
    for k, s in ((names[0], one), (names[1], two)):
        x0, x1 = sorted((s*PARTY, s*X)); h = SPRING+RISE+.05 if s == one else 3.0; F = faces(x0, x1, -Y, Y, 0., h); tag = 'Vault' if s == one else 'Hall'; w = C.p(tag+'Walls'); t = tone(0., h, 1. if s == one else .96); outer, party = ('e', 'w') if s > 0 else ('w', 'e'); room = f'{id}.{k}.0'
        floor(C, C.p(tag+'Floor'), x0, x1, -Y, Y, 0., seed=int(W*10)+s)
        S = F['s']; pos = lambda x: x1-x; hs = [doorway(C, S, pos(s*c), f'{id}.{k}.door', room)]
        for dx, l in wins[k]: x = s*c+dx*1.58*(1 if W < 7 else 1.42); hs.append(window(C, S, pos(x), lit=l, room=room, name=tag+'Windows', bars=bars))
        cover(C, w, S, hs, mats[s == two], t, proud=9, seed=3)
        for q in 'n', outer, party:
            f = F[q]; hs = []
            if q == party: hs = [archway(C, 'Arches', -PARTY, PARTY, y, 1.7, 2.22)(f) for y in arches]; [surround(w, f, h_['o'], .24, .04, red=True) for h_ in hs]
            if q == 'n': hs += [n(C, f, room) for z, n in north if z == k]
            cover(C, w, f, hs, mats[s == two], t, proud=12 if q != party else 5, seed=ord(q))
            if q == 'n' and s == two: o = patch(f, f.L*.42, 1.5, 1.5, 1.5, np.random.default_rng(8)); P = f.at(o[:, 0], o[:, 1], .012); w.poly('rubble' if mats[1] != 'rubble' else 'bond', P, f.uv(o[:, 0], o[:, 1], 'rubble')+.4, t(P)*[1.1, 1.04, .94])
        C.rooms.append(dict(id=room, floor=0., height=h, box=(x0, x1, -Y, Y))); lots[k] = (x0, x1)
        if s == one: C.crown = vault(C, 'Vault', x0, x1, -Y, Y, 2, SPRING, RISE, fallen=(fallen[0], fallen[1]), seed=int(W))
        else:
            xs = s*(X-.53); hole = (*sorted((s*(X-1.06), s*X)), -.72, 1.95); ceiling(C, 'Hall', x0, x1, -Y, Y, hole=hole, seed=int(W)); stair(C, 'Stair', xs, -1.58, 3.5, 0., UP, 1.0, 1, rail=-s)
            U = faces(x0, x1, -Y, Y, UP, 2.35); u = C.p('LoftWalls'); tu = tone(UP, UP+2.6, 1.02); up = f'{id}.{k}.1'; sx = U['s']; hs = [window(C, sx, pos(s*c+dx*(1.45 if W < 7 else 2.15)), .72, .8, 1.25, lit=l, room=up, name='LoftWindows', deep=.46) for dx, l in ups]; cover(C, u, sx, hs, upmat, tu, rows=(.9,), proud=6, foot=False)
            for q in ('n', 'e', 'w'): cover(C, u, U[q], [n(C, U[q], up) for z, n in north if z == 'loft' and q == 'n'], upmat, tu, rows=(.9,), proud=6, foot=False, seed=ord(q)); 
            for q in ('e', 'w'): gable(C, 'LoftWalls', U[q], UP+2.35, UP+4.0, upmat, tu)
            rafters(C, 'Roof', x0, x1, -Y, Y, UP+2.35, UP+4.0); e = s*(X-1.10); railing(C, 'Rail', [(e, 1.95), (e, -.76), (s*X, -.76)], UP); C.rooms.append(dict(id=up, floor=UP, height=3.6, box=(x0, x1, -Y, Y)))
            for x in np.linspace(x0, x1, 5)[1:-1]: beam(C.p('Roof'), V3(x, Y-.06, UP), V3(x, Y-.06, UP+2.35), .15, .13, .85); beam(C.p('Roof'), V3(x, -Y+.06, UP+2.05), V3(x, -Y+.06, UP+2.35), .15, .13, .85)
    return lots


def use(C, name, zone, x, y, w, d, z=0.): C.uses.append(dict(use=name, at=[x, y, z], size=[w, d], zone=zone))


def arms():
    """The arms store: a buyer stands before a counter that bars the vault; everything behind it has a number and a place, and some places are empty."""
    C = Cell('MothArms', math.pi); C.kind = 'shop'; C.whose = 'the quartermaster'; q = 'the quartermaster'
    C.about = 'Dulvas Raviel sells what the Legion left. Racks in order, crates still tied with Legion rope, and more gone from the store than the issue book says.'
    range_(C, 6.2, -1, {'0': [(-1, True), (1, True)], '1': [(-1, True), (1, False)]}, [(-1, True), (1, False)], mats=('bond', 'rubble'), upmat='bond')
    use(C, 'enter', '0.0', 3.1, -1.9, 1.4, 1.2); use(C, 'sell', '0.0', 3.7, -.75, 2.6, 1.); use(C, 'keep', '0.0', 3.0, 1.7, 3.6, 1.2); use(C, 'store', '1.0', -2.3, .4, 2.6, 2.); use(C, 'work', '1.0', -2.6, -1.6, 1.8, 1.2); use(C, 'sleep', '1.1', -2., 1.2, 2., 1.6, UP); use(C, 'work 2', '1.1', -2.2, -1.5, 2.2, 1.4, UP)
    hang(C, 'lantern-1', (3.07, -1.47, 2.95), 2.04, '0.0'); hang(C, 'lantern-2', (3.07, 1.47, 2.95), 2.10, '0.0', 60); hang(C, 'lantern-3', (-2.4, -.2, 2.70), 2.02, '1.0', 60); hang(C, 'lantern-4', (-2.35, 0, UP+2.2), UP+1.98, '1.1', 55)
    s = functools.partial(stand, C)
    s('counter', 'issue counter', 3.86, .02, 's', 'table', 'arms are looked over and paid for across it; nobody but the quartermaster goes round', show=[('sword', -.35, -.1, .1, 0), ('openbook', .52, .05, 0, 0), ('scales', 1.02, .08, .3, 0), ('candle', .16, .2, 0, 0), ('knife', -.95, -.12, .5, 0), ('helm', -1.12, .16, .4, 0)], must=True, user=q, serves=['fort-services'])
    goods(C, 'counter', 'for sale', q, 'a sword and a dagger laid out for a buyer, the issue ledger open beside the candle', 'some')
    s('swords-a', 'issue sword rack', 1.92, 2.76, 's', 'store', 'Legion short swords behind a locked bar; an empty notch is one sold'); s('swords-b', 'issue sword rack', 3.78, 2.76, 's', 'store', 'the second rack, not so well kept')
    s('coat', 'fort armour cross', 4.88, 2.62, 's', 'store', 'the best coat left, set where the lamp falls on it')
    s('shelf-a', 'fort shelves', 5.40, 1.30, 'w', 'store', 'helmets, straps and arrow heads by number', show=[('helm', -.45, -.02, .1, 3), ('helm', -.1, 0, .3, 3), ('helm', .3, -.03, -.2, 3), ('arrows', -.3, 0, .1, 2), ('arrows', .35, 0, -.1, 2), ('books', -.4, 0, .2, 1), ('pouch', .1, 0, 0, 1), ('pouch', .35, .03, 1, 1), ('coil', -.3, 0, 0, 0), ('coil', .25, 0, 1, 0)])
    goods(C, 'shelf-a', 'for sale', q, 'gloves, a belt, a hinge and nails sorted into jars', 'full')
    hung(C, 'shields-a', 'shield board', 'e', '0.0', .16, 1.75, 'three marsh shields taken in trade, chained', 'dressing')
    s('crate-a', 'fort rope crate', 5.12, -1.05, 'w', 'store', 'Legion rope, still in the coils it was sent in'); s('barrel-a', 'store barrel', 5.14, -2.0, 'w', 'store', 'oil for the blades')
    s('bench-a', 'fort stool', 1.35, -.35, 's', 'seat', 'for whoever waits to be served', user='a buyer')
    s('spears-a', 'issue spear rack', 1.05, .95, 'e', 'store', 'spears on their butts; the long ones are for boar') if False else None
    s('mat-a', 'fort rush mat', 3.1, -1.15, 's', 'dressing', 'buyers stand on it; the flags are cold')
    # the hall beside it: what has not been counted yet
    s('bench-w', 'fort workbench', -1.52, -2.45, 'n', 'table', 'straps cut and hilts bound, under the window', show=[('knife', -.3, -.05, .4, 0), ('coil', .45, .1, 0, 0), ('pouch', .1, .12, 0, 0), ('sword', -.2, .14, 0, 0), ('candle', .7, .15, 0, 0)], user=q); goods(C, 'bench-w', 'tools', q, 'a hammer, a knife and thongs of hide', 'some')
    s('shelf-b', 'fort shelves', -1.45, 2.70, 's', 'store', 'stores counted in the Legion\'s day and never since', show=[('coil', -.4, 0, 0, 1), ('coil', 0, 0, 1, 1), ('pouch', .4, 0, 0, 1), ('helm', -.3, 0, .5, 2), ('boots', .2, 0, .2, 2), ('jug', -.45, 0, 0, 3), ('books', .3, 0, .2, 3), ('arrows', 0, 0, 0, 0)]); goods(C, 'shelf-b', 'stores', q, 'boots, rope, a lamp and jars of salve', 'full')
    s('spears-b', 'issue spear rack', -3.05, 2.76, 's', 'store', 'spears that have been mended'); s('swords-c', 'issue spear rack', -4.35, 2.76, 's', 'store', 'the long ones are for boar')
    s('crate-b', 'crate', -4.72, .55, 'e', 'store', 'nailed shut, with the Legion\'s cord still on it', z=0.) if False else None
    s('crate-c', 'crate', -2.55, 1.05, 'e', 'store', 'arrow shafts'); s('crate-d', 'crate', -2.52, .45, 'e', 'store', 'arrow shafts, a second crate the book does not show'); s('rope-b', 'fort rope crate', -3.35, .75, 's', 'store', 'more of the rope')
    s('stock', 'fort chest', -3.95, -2.60, 'n', 'container', 'the trade\'s stock; the quartermaster has the key', owner=q, contents='stock', lock=2) if False else None
    hung(C, 'rail-a', 'fort hook rail rope', 'e', '1.0', .5, 1.35, 'halters and belts, on hooks made good with bone')
    # upstairs: a wheel by the window, a bed that is too neat
    s('wheel', 'grindstone', -1.35, -1.75, 'e', 'station', 'a grindstone by the light: whoever buys a blade may put an edge on it', z=UP, must=True, serves=['fort-services'], user=q)
    s('bed', 'fort bunk rust', -1.10, 1.72, 'w', 'bed', 'a Legion bunk, made as if it were inspected', z=UP, user=q, must=True, serves=['fort-services'])
    s('chest', 'fort chest', -2.72, 2.58, 's', 'container', 'coin and clothes; the lock is new, and the quartermaster has the one key', z=UP, owner=q, contents='household', lock=3, must=True)
    s('desk', 'fort desk', -3.25, -2.52, 'n', 'table', 'the issue book, ten years back: the numbers do not agree with the racks', z=UP, show=[('openbook', 0, -.12, 0, 0), ('candle', .5, -.05, 0, 0), ('scrolls', -.45, -.1, .5, 0), ('cup', .3, -.2, 0, 0)], user=q); goods(C, 'desk', 'papers', q, 'the issue book, an invoice with a name scratched out, a quill', 'some')
    s('seat', 'fort stool', -3.25, -1.82, 's', 'seat', 'he sits with his back to the stair', z=UP, user=q) if False else s('seat', 'fort stool', -3.25, -1.86, 's', 'seat', 'for the one who keeps the book', z=UP, user=q)
    s('mat-b', 'fort rush mat', -2.15, 1.5, 'e', 'dressing', 'beside the bed', z=UP); s('ash', 'tall jar', -4.15, 2.60, 's', 'store', 'ash from the east, kept shut', z=UP); hung(C, 'cloth', 'fort hanging', 'n', '1.1', .60, 1.35, 'a length of green over the draught')
    hung(C, 'rail-b', 'fort hook rail', 'e', '1.1', .30, 1.25, 'a cloak from drier country'); hung(C, 'ledge', 'fort wall shelf', 'e', '1.1', .72, 1.45, 'what he brought with him', show=[('carving', -.3, 0, 0, 0), ('seabowl', .1, 0, 0, 0), ('books', .42, 0, 0, 0)]); goods(C, 'ledge', 'household', q, 'a cup, an urn no bigger than a fist, a book of the east', 'few')
    C.free = [dict(id='free-a', at='sell', why='whoever buys or asks stands here'), dict(id='free-b', at='zone:0.0', wall='w', why='the ways through to the store')]
    C.serves = ['fort-services']; C.purpose = dict(name='Fort Armoury', use='armoury and shop', who="the fort's quartermaster", door='open by day', errand=''); C.gives = [dict(kind='trader-blacksmith', detail='arms and armour the Legion left'), dict(kind='grindstone', detail='upstairs, by the window'), dict(kind='secret', detail='the issue book on the desk: ten years of numbers that do not agree with the racks')]
    C.views = {'counter': ([2.2, -2.45, 1.62], [3.9, 1.6, 1.15], 17), 'store': ([-.95, -1.5, 1.62], [-3.4, 2.4, 1.1], 17), 'loft': ([-4.6, 2.35, UP+1.62], [-1.6, -1.9, UP+.9], 17)}
    C.built = dict(**{'for': "the quartermaster's armoury", 'by': 'Imperial', 'lives': 'Dunmer', 'holder': q, 'sleeps': 1}); return C
