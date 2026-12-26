"""The fort's five rooms: what each is, who lives in it, what stands where. South is always the court side here; `turn` lays the two southern
ranges the other way about. Copied and reworked from cities/thorn/interior (programme, uses, households) on build/thorn-interior."""
from roomshell import *
import joinery, loose, functools
from mending import _q, V3, tube
from lite import craft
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
def hearth(C, id, piece, x, y, face, why, zone, z=0., width=.86, **kw):
    """A made hearth and its fire: the piece is a row of the furniture, the flame a row of `fires`, its light before the mouth."""
    f = WAY[face]; stand(C, id, piece, x, y, face, 'station', why, z=z, **kw); at = [x+f[0]*.02, y+f[1]*.02, z+.255]; out = [x+f[0]*.62, y+f[1]*.62, z+.62]
    C.fires.append(dict(id='fire-'+id, kind='hearth', at=at, width=width, light=True, light_at=out, shadow=True, fixture='ARGFtmRoom'+''.join(w.title() for w in piece.split()), room=zone)); C.lights.append(dict(at=out, colour=[1., .60, .30], watts=95., radius=7.3, kind='fire', room=zone, size=.16))
def hung(C, id, piece, wall, zone, along, height, why, role='dressing', show=(), **kw): C.things.append((dict(id=id, piece=piece, role=role, put=dict(hung=wall, **{'in': 'zone:'+zone}, along=along, height=height), why=why, **kw), show))
def by(C, id, piece, wall, zone, along, why, role='store', show=(), **kw): C.things.append((dict(id=id, piece=piece, role=role, put=dict(against=wall, **{'in': 'zone:'+zone}, along=along), why=why, **kw), show))
def sit(C, id, piece, at, why, side='front', show=(), **kw): put = dict(at=at, side=side, **{k: kw.pop(k) for k in ('slide', 'gap', 'faces') if k in kw}); C.things.append((dict(id=id, piece=piece, role='seat', put=put, why=why, **kw), show))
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
        C.rooms.append(dict(id=room, floor=0., height=h, box=(x0, x1, -Y, Y))); lots[k] = (x0, x1)
        if s == one: C.crown = vault(C, 'Vault', x0, x1, -Y, Y, 2, SPRING, RISE, fallen=(fallen[0], fallen[1]), seed=int(W))
        else:
            xs = s*(X-.53); hole = (*sorted((s*(X-1.06), s*X)), -.72, 1.95); ceiling(C, 'Hall', x0, x1, -Y, Y, hole=hole, seed=int(W)); stair(C, 'Stair', xs, -1.58, 3.5, 0., UP, 1.0, 1, rail=-s)
            U = faces(x0, x1, -Y, Y, UP, 2.35); u = C.p('LoftWalls'); tu = tone(UP, UP+2.6, 1.02); up = f'{id}.{k}.1'; sx = U['s']; hs = [window(C, sx, pos(s*c+dx*(1.45 if W < 7 else 2.15)), .72, .8, 1.25, lit=l, room=up, name='LoftWindows', deep=.46) for dx, l in ups]; cover(C, u, sx, hs, upmat, tu, rows=(.9,), proud=6, foot=False)
            for q in ('n', 'e', 'w'): cover(C, u, U[q], [n(C, U[q], up) for z, n in north if z == 'loft' and q == 'n'], upmat, tu, rows=(.9,), proud=6, foot=False, seed=ord(q)); 
            for q, f in faces(x0, x1, -Y, Y, 2.96, UP-2.94).items(): cover(C, u, f, [], upmat, t, solid=False, foot=False, seed=ord(q))          # the wall behind the floor's edge, seen up the stair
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
    hang(C, 'lantern-1', (3.07, -1.47, 2.95), 2.04, '0.0'); hang(C, 'lantern-2', (3.07, 1.47, 2.95), 2.10, '0.0', 60); hang(C, 'lantern-3', (-2.4, -.2, 2.70), 2.02, '1.0', 60); hang(C, 'lantern-4', (-2.35, 0, UP+2.62), UP+1.90, '1.1', 55)
    s = functools.partial(stand, C)
    s('counter', 'issue counter', 3.86, .02, 's', 'table', 'arms are looked over and paid for across it; nobody but the quartermaster goes round', show=[('sword', -.35, -.1, .1, 0), ('openbook', .52, .05, 0, 0), ('scales', 1.02, .08, .3, 0), ('candle', .16, .2, 0, 0), ('knife', -.95, -.12, .5, 0), ('helm', -1.12, .16, .4, 0)], must=True, user=q, serves=['fort-services'])
    goods(C, 'counter', 'for sale', q, 'a sword and a dagger laid out for a buyer, the issue ledger open beside the candle', 'some')
    s('swords-a', 'issue sword rack', 1.92, 2.68, 's', 'store', 'Legion short swords behind a locked bar; an empty notch is one sold'); s('swords-b', 'issue sword rack', 3.78, 2.68, 's', 'store', 'the second rack, not so well kept')
    s('coat', 'fort armour cross', 4.88, 2.62, 's', 'store', 'the best coat left, set where the lamp falls on it')
    s('shelf-a', 'fort shelves', 5.40, 1.30, 'w', 'store', 'helmets, straps and arrow heads by number', show=[('helm', -.45, -.02, .1, 3), ('helm', -.1, 0, .3, 3), ('helm', .3, -.03, -.2, 3), ('arrows', -.3, 0, .1, 2), ('arrows', .35, 0, -.1, 2), ('books', -.4, 0, .2, 1), ('pouch', .1, 0, 0, 1), ('pouch', .35, .03, 1, 1), ('coil', -.3, 0, 0, 0), ('coil', .25, 0, 1, 0)])
    goods(C, 'shelf-a', 'for sale', q, 'gloves, a belt, a hinge and nails sorted into jars', 'full')
    hung(C, 'shields-a', 'shield board', 'e', '0.0', .80, 1.45, 'three marsh shields taken in trade, chained', 'dressing')
    s('crate-a', 'fort rope crate', 4.84, -2.25, 'w', 'store', 'Legion rope, still in the coils it was sent in'); s('barrel-a', 'store barrel', 1.30, .55, 'n', 'store', 'oil for the blades')
    s('bench-a', 'fort stool', 1.35, -.35, 's', 'seat', 'for whoever waits to be served', user='a buyer'); s('stand-a', 'fort shield stand', 1.73, -2.68, 'n', 'store', 'shields a buyer may lift and try, under the window', serves=['fort-services'])
    s('mat-a', 'fort rush mat', 3.1, -1.15, 's', 'dressing', 'buyers stand on it; the flags are cold')
    # the hall beside it: what has not been counted yet
    s('bench-w', 'fort workbench', -1.52, -2.45, 'n', 'table', 'straps cut and hilts bound, under the window', show=[('knife', -.3, -.05, .4, 0), ('coil', .45, .1, 0, 0), ('pouch', .1, .12, 0, 0), ('sword', -.2, .14, 0, 0), ('candle', .7, .15, 0, 0)], user=q); goods(C, 'bench-w', 'tools', q, 'a hammer, a knife and thongs of hide', 'some')
    s('shelf-b', 'fort shelves', -1.45, 2.70, 's', 'store', 'stores counted in the Legion\'s day and never since', show=[('coil', -.4, 0, 0, 1), ('coil', 0, 0, 1, 1), ('pouch', .4, 0, 0, 1), ('helm', -.3, 0, .5, 2), ('boots', .2, 0, .2, 2), ('jug', -.45, 0, 0, 3), ('books', .3, 0, .2, 3), ('arrows', 0, 0, 0, 0)]); goods(C, 'shelf-b', 'stores', q, 'boots, rope, a lamp and jars of salve', 'full')
    s('spears-b', 'issue spear rack', -3.00, 2.68, 's', 'store', 'spears that have been mended'); s('swords-c', 'issue spear rack', -4.34, 2.68, 's', 'store', 'the long ones are for boar')
    s('casks', 'fort cask rack', -2.35, .80, 'w', 'store', 'tallow, pickle for hides, and blankets the Legion paid for'); s('crate-c', 'crate', -3.06, 1.42, 's', 'store', 'arrow shafts'); s('crate-d', 'crate', -3.06, -.06, 's', 'store', 'arrow shafts, a second crate the book does not show'); s('rope-b', 'fort rope crate', -3.12, .62, 's', 'store', 'more of the rope')
    s('keg-s', 'store barrel', -4.93, .90, 'e', 'store', 'lamp oil, under the stair'); s('sack-s', 'tied sack', -5.1, 1.55, 'e', 'store', 'rags for the blades'); s('sack-t', 'tied sack', -5.2, 2.10, 'e', 'store', 'more rags'); s('basket-s', 'wide basket', -5.33, 2.60, 'e', 'store', 'broken buckles')
    hung(C, 'rail-a', 'fort short rail', 'e', '1.0', .5, 1.35, 'halters and belts, on hooks made good with bone')
    hung(C, 'shields-b', 'shield board', 'w', '1.0', .16, 1.55, 'three more, their faces scraped of whatever they bore')
    # upstairs: a wheel by the window, a bed that is too neat
    s('wheel', 'grindstone', -1.75, -1.55, 'w', 'station', 'a grindstone by the light: whoever buys a blade may put an edge on it', z=UP, must=True, serves=['fort-services'], user=q)
    s('bed', 'fort bunk rust', -1.10, 1.62, 'w', 'bed', 'a Legion bunk, made as if it were inspected', z=UP, user=q, must=True, serves=['fort-services'])
    s('chest', 'fort chest', -5.0, -2.58, 'n', 'container', 'coin and clothes; the lock is new, and the quartermaster has the one key', z=UP, owner=q, contents='household', lock=3, must=True)
    s('desk', 'fort desk', -3.55, -2.50, 'n', 'table', 'the issue book, ten years back: the numbers do not agree with the racks', z=UP, show=[('openbook', 0, -.12, 0, 0), ('candle', .5, -.05, 0, 0), ('scrolls', -.45, -.1, .5, 0), ('cup', .3, -.2, 0, 0)], user=q); goods(C, 'desk', 'papers', q, 'the issue book, an invoice with a name scratched out, a quill', 'some')
    sit(C, 'seat', 'fort stool', 'desk', 'for the one who keeps the book', user=q)
    s('table-u', 'fort side table', -.88, -.42, 'w', 'table', 'supper, eaten standing up', z=UP, show=[('bread', -.25, 0, .3, 0), ('bowl', .05, .05, 0, 0), ('cup', .28, -.05, 0, 0)]); goods(C, 'table-u', 'kitchen', q, 'bread, a bowl of fish stew, a cup', 'few'); s('basket-u', 'lidded basket', -.84, .34, 'w', 'store', 'linen', z=UP)
    s('crate-u', 'crate', -2.45, -2.50, 'n', 'store', 'blades sent up to be ground', z=UP); s('mat-c', 'fort rush mat', -2.75, -.75, 'n', 'dressing', 'where he walks up and down over the book', z=UP)
    s('mat-b', 'fort rush mat', -2.05, 1.35, 'e', 'dressing', 'beside the bed', z=UP); s('ash', 'tall jar', -2.02, 2.60, 's', 'store', 'ash from the east, kept shut', z=UP); hearth(C, 'hearth', 'fort hearth', -3.10, 2.585, 's', 'the one fire in the range, over the store and not in it: oil and straw are kept below', '1.1', UP, user=q); hung(C, 'cloth', 'fort hanging', 'w', '1.1', .5, 1.45, 'a length of green over the draught')
    hung(C, 'rail-b', 'fort hook rail', 'e', '1.1', .30, 1.25, 'a cloak from drier country'); hung(C, 'ledge', 'fort wall shelf', 'e', '1.1', .72, 1.45, 'what he brought with him', show=[('carving', -.3, 0, 0, 0), ('seabowl', .1, 0, 0, 0), ('books', .42, 0, 0, 0)]); goods(C, 'ledge', 'household', q, 'a cup, an urn no bigger than a fist, a book of the east', 'few')
    C.free = [dict(id='free-a', at='sell', why='whoever buys or asks stands here'), dict(id='free-b', at='zone:0.0', wall='w', why='the ways through to the store')]
    C.serves = ['fort-services']; C.purpose = dict(name='Fort Armoury', use='armoury and shop', who="the fort's quartermaster", door='open by day', errand=''); C.gives = [dict(kind='trader-blacksmith', detail='arms and armour the Legion left'), dict(kind='grindstone', detail='upstairs, by the window'), dict(kind='secret', detail='the issue book on the desk: ten years of numbers that do not agree with the racks')]
    C.views = {'counter': ([1.55, -1.25, 1.62], [4.1, 1.35, 1.10], 16), 'store': ([-1.7, -2.0, 1.62], [-3.4, 2.4, 1.1], 17), 'loft': ([-4.6, 2.35, UP+1.62], [-1.6, -1.9, UP+.9], 17), 'hearth': ([-1.3, -1.7, UP+1.62], [-4.0, 2.4, UP+.85], 17)}
    C.built = dict(**{'for': "the quartermaster's armoury", 'by': 'Imperial', 'lives': 'Dunmer', 'holder': q, 'sleeps': 1}); return C


# ---- what the bond house and the gate room need beside the common range ---------------------------------------------------------------------
GATE = (.98, 1.98)
DARK = np.array([.50, .56, .66])          # old iron, blued and greased
def barred(m, a, b, w, h, col=1., row=0):
    c = (DARK*.55*np.asarray(col/DARK if np.ndim(col) else col)); up = abs(b[2]-a[2]) > .5; forged(m, a, b, w, h, c, .55 if up else .12)          # a bar rusts at its foot


def grille(C, name, a, b, gate=None, h=2.12, z=0.):
    """Iron bars in an oak head and sill, from a to b on plan; `gate` metres along it is the middle of a way left for the gate."""
    m = C.p(name); a, b = V3(*a, z), V3(*b, z); L = float(np.linalg.norm(b-a)); u = (b-a)/L; yaw = math.atan2(u[1], u[0]); g = np.random.default_rng(int(L*50)); w = GATE[0]/2; I = barred
    B = [(0, L)] if gate is None else [(0, gate-w-.05), (gate+w+.05, L)]
    beam(m, a+V3(0, 0, h), b+V3(0, 0, h), .15, .14, .82)
    for p, q in B:
        if q-p < .08: continue
        beam(m, a+u*p+V3(0, 0, .05), a+u*q+V3(0, 0, .05), .16, .10, .66); n = max(2, round((q-p)/.135))
        for i in range(n+1): c = a+u*(p+.03+(q-p-.06)*i/n+g.uniform(-.006, .006)); I(m, c+V3(0, 0, .09), c+u*g.uniform(-.012, .012)*(i % 5 == 2)+V3(0, 0, h-.06), .024, .024, DARK*g.uniform(.8, 1.15), 1); [I(m, c+V3(0, 0, t-.034), c+V3(0, 0, t+.034), .046, .040, DARK*.85, 1) for t in (.75, 1.45)]          # a collar where a bar goes through a rail
        for t in (.75, 1.45): I(m, a+u*p+V3(0, 0, t), a+u*q+V3(0, 0, t), .05, .014, DARK)
        C.solid((a+b)/2 if gate is None else a+u*(p+q)/2+V3(0, 0, h/2) if False else a+u*((p+q)/2)+V3(0, 0, h/2), (q-p, .14, h), yaw)
    for p in (0, L, *([] if gate is None else [gate-w-.03, gate+w+.03])): beam(m, a+u*p, a+u*p+V3(0, 0, h-.05), .11, .11, .78)
    if gate is not None: C.gates.append((a+u*(gate-w), yaw))


def gateleaf():
    """The iron gate of a cell or a store, from its hinge along +x: flat bars, a lock box, a bone tally wired to it."""
    m = Mesh(); w, t = GATE; I = barred; x0, x1 = .02, w-.02
    for x in (x0, x1): I(m, (x, 0, .04), (x, 0, t), .045, .020, DARK*1.05)
    for z in (.06, .72, 1.42, t-.02): I(m, (x0, 0, z), (x1, 0, z), .05, .018, DARK)
    for x in np.linspace(x0, x1, 8)[1:-1]: I(m, (x, .004, .05), (x, .004, t-.03), .022, .022, DARK*(.9+.2*(x > .5)), 1)
    m.box('metal', (w-.12, -.005, .92), (.16, .07, .20), 0, .75, .96); barred(m, (w-.12, -.043, 1.0), (w-.12, -.043, 1.05), .035, .012, .35); [craft.pin(m, V3(w-.12+dx, -.035, .95+dz), V3(w-.12+dx, -.047, .95+dz), .009, joinery.IRON, 'worn', 5, (False, True)) for dx in (-.06, .06) for dz in (0, .15)]; barred(m, (w-.05, -.02, 1.02), (w+.03, -.02, 1.02), .03, .022)          # keyhole, rivets, bolt
    m.box('spar', (w-.30, -.03, 1.02), (.05, .012, .09), 0, 1.3); [I(m, (-.03, 0, z), (.05, 0, z), .06, .05, .7) for z in (.3, 1.65)]
    return m


def irons(C, name, x, y, z, s, drop=.52):
    """A ring in the wall and what hangs from it: a chain of links and an open cuff. s: the side of the wall it is on."""
    m = C.p(name); ring = lambda c, r, a, q: tube(m, [V3(*c)+r*(math.cos(t)*V3(0, 0, 1)+math.sin(t)*V3(math.cos(a), math.sin(a), 0)) for t in np.linspace(0, math.tau, 8)], q, 'spar', 'edge', 4, np.array([.17, .16, .17]))
    joinery.iron(m, (x, y, z), (x+s*.05, y, z), .07, .07, DARK, 1); ring((x+s*.06, y, z-.035), .042, math.pi/2, .008); n = round(drop/.05)
    for i in range(n): ring((x+s*(.055-.01*math.sin(i)), y+.012*math.sin(i*.8), z-.085-i*.05), .030, (0, math.pi/2)[i % 2], .0065)
    ring((x+s*.05, y+.01, z-.10-n*.05-.045), .062, math.pi/2, .013)


def tally(C, name, x, y, z, s, rows=(5, 5, 3), seed=1):
    """Days scratched in the stone, five to a bundle."""
    m = C.p(name); g = np.random.default_rng(seed)
    for k, n in enumerate(rows):
        for i in range(n):
            a, b = (V3(x, y+k*.21+i*.032+g.uniform(-.005, .005), z), V3(x, y+k*.21+i*.032+g.uniform(-.008, .008), z+g.uniform(.085, .115))) if i < 4 else (V3(x, y+k*.21-.02, z+.02), V3(x, y+k*.21+.125, z+.09)); forged(m, a, b, .003, .009, np.array([.10, .09, .08]))          # cut into the stone, and dark


def dwarf(C, name, x, y0, y1, h=1.95, w=.28, seed=3):
    """A wall between two cells: courses of re-used stone, its top uneven."""
    m = C.p(name); g = np.random.default_rng(seed); z = 0.
    while z < h-.1:
        t = min(g.uniform(.24, .36), h-z); y = y0; k = 0
        while y < y1-.03: d = min(g.uniform(.42, .74), y1-y); d = y1-y if y1-y-d < .22 else d; blockstone(m, (x+g.uniform(-.01, .01), y+d/2, z), (w, d-.008, t-.008), 0, col=GREY*(.66+.26*min(1, z/1.2)), seed=int(z*90)+k, skip='b' if y1-y-d > .01 else ''); y += d; k += 1
        z += t
    m.box('ashlar', (x, (y0+y1)/2, 0), (w-.045, y1-y0-.01, h), 0, .30)          # the mortared heart: no light through a joint
    y = y0          # a coping of longer stones, a finger wider than the wall
    while y < y1-.03: d = min(g.uniform(.62, .84), y1-y); d = y1-y if y1-y-d < .3 else d; blockstone(m, (x+g.uniform(-.008, .008), y+d/2, h-.004), (w+.09, d-.008, .13), 0, col=GREY*.9, seed=int(y*50)+9, skip='b' if y1-y-d > .01 else ''); y += d
    C.solid((x, (y0+y1)/2, h/2+.06), (w+.06, y1-y0, h+.12))


SOLDIERS = [('gaius', 'Gaius-Tee', 'fort bunk'), ('ozrik', 'Ozrik-Jei', 'fort bunk rust'), ('marcella', 'Marcella Neeth', 'fort bunk rust'), ('ulu', 'Ulu-Meesh', 'fort bunk'), ('kaz', 'Kaz-Deeh', 'fort bunk'), ('pip', 'Pip-Tzar', 'fort bunk'), ('senka', 'Senka-Vor', 'fort bunk rust'), ('wanan', 'the night watch', 'fort bunk'), ('heshka', 'Heshka', 'fort bunk rust')]
OWN = dict(gaius=('a tally cord and a bag of small coin that is counted twice', [('scales', -.1, 0, .2, 0), ('pouch', .2, .04, 0, 0)]), ozrik=('salt samples in twists, each from a different boat', [('openpouch', -.12, 0, 0, 0), ('pouch', .16, .03, 1, 0)]), marcella=("a grandparent's Legion helmet, oiled", [('helm', 0, 0, .3, 0)]), ulu=('fish hooks and a line, and a book nobody has seen read', [('books', .1, 0, .2, 0), ('shells', -.2, 0, 0, 0)]),
    kaz=('a carving of the hive tower, half done, and the knife', [('carving', -.1, 0, .4, 0), ('knife', .15, .05, .5, 0)]), pip=('boots much too big, kept for growing into', [('boots', 0, 0, 0, 0)]), senka=('letters from Thorn, tied and never answered', [('scrolls', -.05, 0, .3, 0), ('candle', .24, .08, 0, 0)]), wanan=('an eye cloth and a jug: whoever has the night sleeps by day', [('jug', .1, .02, 0, 0), ('cup', -.12, .04, 0, 0)]), heshka=('duck feathers, and bread saved from supper', [('bread', 0, 0, .3, 0), ('bowl', .24, .03, 0, 0)]))


def barracks():
    """The barracks: one long table where the watch eats, nine bunks that each say whose they are, and one bed lent behind a reed screen."""
    C = Cell('MothBarracks'); C.kind = 'guard'; C.whose = 'the watch'; w = 'the watch'; T = 'the garrison'
    C.about = 'Nine of the watch sleep here in Legion bunks cut down and laced with reed. What each keeps at the bed says who it is. The bed behind the screen is lent.'
    range_(C, 7.7, -1, {'0': [(-1, True), (1, True)], '1': [(-1, True), (1, True)]}, [(-1, True), (1, False)], mats=('rubble', 'bond'), upmat='rubble', names=('1', '0'))
    use(C, 'eat', '1.0', 3.6, -.15, 3., 2.2); use(C, 'enter', '1.0', 3.85, -1.95, 1.4, 1.2); use(C, 'guest', '1.0', 5.6, 1.5, 2., .8); use(C, 'sleep', '0.0', -3.7, -.30, 3., .5); use(C, 'kit', '0.0', -3.4, -1.4, 3., 1.4); use(C, 'sleep up', '0.1', -3., 0, 4., .9, UP)
    hang(C, 'lantern-1', (3.82, -1.47, 2.95), 2.06, '1.0', 60); hang(C, 'lantern-2', (3.82, 1.47, 2.95), 2.12, '1.0', 60); hang(C, 'lantern-3', (-3.0, -.3, 2.70), 2.04, '0.0', 60); hang(C, 'lantern-4', (-3.3, 0, UP+2.62), UP+1.90, '0.1', 55)
    s = functools.partial(stand, C); serves = ['fort-garrison']
    s('table', 'fort mess table', 3.55, .02, 's', 'table', 'the watch eats here, one half at a time', show=[('bowl', -.85, -.16, 0, 0), ('bowl', -.3, .2, 0, 0), ('bowl', .55, -.2, 0, 0), ('cup', -.55, -.05, 0, 0), ('cup', .3, .2, 0, 0), ('jug', .02, .02, 0, 0), ('bread', -.12, -.2, .5, 0), ('fish', .86, .1, .4, 0), ('candle', .28, -.03, 0, 0), ('knife', .1, -.26, .3, 0)], user=w, must=True, serves=serves)
    goods(C, 'table', 'household', T, 'bread, smoked fish and small beer, a bowl for each who is off watch', 'full'); sit(C, 'bench-a', 'fort bench', 'table', 'for four', user=w); sit(C, 'bench-b', 'fort bench', 'table', 'for the other four', 'back', user=w)
    hearth(C, 'hearth', 'fort narrow hearth', 1.73, 2.61, 's', 'where the watch dries itself: the bench nearest it is never empty', '1.0', user=w, must=True, serves=serves); s('swords', 'issue sword rack', 3.33, 2.62, 's', 'store', "the watch's own swords, one out: somebody is at the gate"); s('spears', 'issue spear rack', 5.30, -2.70, 'n', 'store', 'spears for the walk, by the door')
    s('food', 'fort shelves', 6.86, -1.35, 'w', 'store', 'bowls, bread and salt', show=[('bowl', -.5, 0, 0, 2), ('bowl', -.2, 0, 0, 2), ('jug', .2, 0, 0, 2), ('jug', .5, 0, 1, 2), ('bread', -.4, 0, .2, 1), ('bread', 0, 0, .6, 1), ('pouch', .45, 0, 0, 1), ('cup', -.4, 0, 0, 3), ('cup', -.2, 0, 0, 3), ('cup', .1, 0, 0, 3)]); goods(C, 'food', 'kitchen', T, 'loaves, dried fish, a jar of pickled marrow', 'full')
    s('barrel', 'store barrel', 6.62, .78, 'w', 'store', 'small beer'); s('jar', 'tall jar', 1.30, -2.30, 'n', 'store', 'water from the cistern')
    s('guest', 'fort bunk bone', 5.66, 2.24, 's', 'bed', 'the lent bed: a visitor may sleep here once the captain says so', user='a visitor', must=True, serves=serves); s('screen', 'fort reed screen', 4.44, 1.96, 'w', 'dressing', 'so that a stranger has a wall'); s('mat-g', 'fort rush mat', 5.6, 1.35, 's', 'dressing', 'beside the lent bed')
    hung(C, 'shelf-g', 'fort wall shelf', 'e', '1.0', .30, 1.35, 'a cup, a candle and nothing of anybody\'s', show=[('cup', -.3, 0, 0, 0), ('candle', .1, 0, 0, 0)])
    def sleeper(i, x, y, z, up, room):
        k, who, piece = SOLDIERS[i]; why, show = OWN[k]
        if up:
            n = y > 0; s('bed-'+k, piece, x, y, 'e' if x < -5 else 'w', 'bed', f'where {who} sleeps', z=z, user=who)
            if x < -5: hung(C, 'ledge-'+k, 'fort wall shelf', 'n' if n else 's', '0.1', .10 if n else .90, 1.45, f"{who}'s: {why}", show=show)
            else: s('box-'+k, 'fort locker', x-1.115, 2.60 if n else -2.60, 's' if n else 'n', 'container', f"{who}'s: {why}", z=z, show=show, owner=who, contents='household', lock=0)
        else: s('bed-'+k, piece, x, y, 'w', 'bed', f'where {who} sleeps', z=z, user=who); s('box-'+k, 'fort locker', x, .30, 's', 'container', f"{who}'s: {why}", z=z, show=show, owner=who, contents='household', lock=0)
    for i, x in enumerate((-1.36, -3.22, -5.30)): sleeper(i, x, 1.70, 0., False, '0.0')
    for i, x in enumerate((-1.02, -3.25, -5.48)): sleeper(3+i, x, 1.72, UP, True, '0.1'); sleeper(6+i, x, -1.72, UP, True, '0.1')
    s('kit', 'fort workbench', -2.1, -2.45, 'n', 'table', 'boots greased and straps mended, under the window', show=[('boots', -.5, 0, .3, 0), ('knife', .1, -.1, .4, 0), ('pouch', .4, .1, 0, 0), ('helm', .65, .1, .3, 0)], user=w); goods(C, 'kit', 'tools', T, 'grease, an awl, a boot with its sole off', 'some')
    s('cross', 'fort armour cross', -5.55, -2.62, 'n', 'store', 'the coat of whoever is on next'); hung(C, 'shields', 'shield board', 'w', '0.0', .82, 1.45, 'three shields painted over', 'dressing') if False else None
    s('keg-h', 'lidded basket', -6.66, 2.25, 'e', 'store', 'candle ends, under the stair'); s('wash-h', 'wide basket', -6.58, 1.60, 'e', 'store', 'shirts to be boiled'); s('sack-h', 'tied sack', -6.62, .95, 'e', 'store', 'straw for the ticks')
    hung(C, 'rail-hall', 'fort short rail', 'e', '0.0', .5, 1.35, 'halters, a hood, a horn cord'); s('mat-1', 'fort rush mat', -4.0, -.65, 's', 'dressing', 'bare feet and cold flags'); s('mat-2', 'fort rush mat', -2.8, 0, 's', 'dressing', 'down the middle of the loft', z=UP); hung(C, 'cloth', 'fort hanging', 'e', '0.1', .5, 1.45, 'marsh green over the draught from the party wall')
    C.free = [dict(id='free-a', at='enter', why='the watch turns out through here at a run'), dict(id='free-b', at='zone:0.0', wall='w', why='the stair goes up it')]
    hung(C, 'shields', 'shield board', 'n', '0.0', .5, 1.75, 'three shields painted over'); hung(C, 'cloth-w', 'fort hanging', 'w', '0.1', .5, 1.45, 'reed cloth'); hung(C, 'rail-w', 'fort hook rail', 'w', '0.1', .20, 1.35, 'cloaks')
    C.serves = serves; C.purpose = dict(name='Fort Barracks', use='barracks', who='the watch', door='open to the garrison; to a visitor by leave', errand=''); C.gives = [dict(kind='bed', detail='the lent bed behind the screen, once the captain trusts the player'), dict(kind='food', detail='what is left on the table'), dict(kind='rumour', detail='what stands beside each bed says who sleeps there and who writes to them')]
    C.views = {'mess': ([1.1, -2.35, 1.62], [5.0, 1.5, 1.0], 17), 'hall': ([-1.7, -2.35, 1.62], [-4.6, 2.2, .9], 17), 'loft': ([-5.55, .15, UP+1.62], [-1.0, -.15, UP+.75], 16)}
    C.built = dict(**{'for': 'the Legion watch of the fort', 'by': 'Imperial', 'lives': 'mixed', 'holder': w, 'sleeps': 9}); return C


def bond():
    """The bond house: two cells, one dry; a cage for what was seized; a desk that has to sign for all of it."""
    C = Cell('MothBond', math.pi); C.gates = []; C.kind = 'guard'; C.whose = 'the gaoler'; q = 'Heshka'; O = 'the garrison'
    C.about = 'Heshka keeps two cells and a cage. One cell is dry. A duck took the other in the spring, and nobody has had the heart. The cage holds seized moon sugar, and the seal on the third crate has been cut and waxed over.'
    range_(C, 7.7, 1, {'0': [(-1, True), (1, True)], '1': [(-1, True), (1, True)]}, [(-1, True), (1, False)], arches=(-1.47,), mats=('rubble', 'rubble'), upmat='bond', names=('1', '0'), bars=True)
    use(C, 'enter', '0.0', 3.85, -1.95, 1.4, 1.2); use(C, 'guard', '0.0', 1.75, .35, .9, .8); use(C, 'evidence', '0.0', 4.4, 1.6, 2.2, 1.2); use(C, 'gaol', '1.0', -4.2, -1.0, 4., 1.4); use(C, 'cell dry', '1.0', -5.4, 1.1, 1.8, .9); use(C, 'cell ducks', '1.0', -1.8, 1.1, 1.6, .9); use(C, 'write', '0.1', 2.6, 0, 3., 1.2, UP)
    hang(C, 'lantern-1', (-3.82, -1.47, 2.95), 2.08, '1.0', 65); hang(C, 'lantern-2', (-5.6, .95, 2.75), 2.22, '1.0', 34); hang(C, 'lantern-5', (-1.9, .95, 2.75), 2.22, '1.0', 34); hang(C, 'lantern-3', (3.2, -.3, 2.70), 2.04, '0.0', 65); hang(C, 'lantern-4', (3.3, 0, UP+2.62), UP+1.90, '0.1', 55)
    s = functools.partial(stand, C); cells, cage = ['fort-cells'], ['fort-cells']
    dwarf(C, 'CellWall', -3.82, .16, 2.94); grille(C, 'CellBars', (-7.13, .12), (-3.90, .12), 2.35); grille(C, 'CellBars', (-3.74, .12), (-.51, .12), 2.45)
    irons(C, 'CellIrons', -3.67, 1.62, 1.18, 1); irons(C, 'CellIrons', -3.97, .80, 1.18, -1); tally(C, 'CellIrons', -3.662, 1.92, 1.36, 1); tally(C, 'CellIrons', -3.978, 1.25, 1.42, -1, (5, 5, 5, 2), 4)
    for thing, x, y, d_ in ((joinery.straw_(3, 1.3, 1.0), -2.75, 1.05, .3), (joinery.straw_(4, 1.2, .7), -5.2, 1.35, 1.1), (joinery.pail_(), -3.44, 1.86, .4), (joinery.pail_(), -6.85, .62, 1.4), (loose.bowl(), -2.42, 1.46, 0), (loose.cup(), -2.24, 1.52, 0)): C.p("CellIrons").add(joinery.oursheet_(thing), (x, y, 0), d_)
    s('bed-dry', 'fort bunk', -5.55, 2.22, 's', 'bed', 'the dry cell: the blanket is aired on market days', user='a prisoner', must=True, serves=cells); s('pail-dry', 'fort stool', -4.30, 1.20, 'w', 'seat', 'the one seat')
    s('bed-duck', 'fort bunk rust', -2.02, 2.22, 's', 'bed', 'the ducks have the straw out of this one', user='a prisoner', must=True, serves=cells); s('nest', 'fort nest box', -3.27, .98, 'e', 'store', 'a duck and five young, in a crate that was evidence', serves=cells)
    s('desk', 'fort desk', -6.72, -1.12, 'e', 'table', 'who came in, who went out, and one line rubbed thin', show=[('openbook', 0, -.12, 0, 0), ('candle', .5, -.05, 0, 0), ('bread', -.42, -.1, .4, 0), ('cup', .28, -.2, 0, 0)], user=q, must=True, serves=cells); goods(C, 'desk', 'papers', q, 'the cell book, a ring of keys drawn in outline on the board, crusts', 'some'); sit(C, 'seat', 'fort stool', 'desk', 'for the gaoler', user=q)
    s('chest-p', 'fort chest', -2.15, -2.58, 'n', 'container', "prisoners' things, a tag on each", owner=O, contents='household', lock=2, must=True, serves=cells); s('bench', 'fort bench', -5.55, -2.66, 'n', 'seat', 'where one waits to be written down', user='whoever is brought in')
    hung(C, 'keys', 'fort hook rail rope', 'w', '1.0', .80, 1.40, 'ropes and a hood; the hook for the cage key is empty'); s('mat-p', 'fort rush mat', -4.3, -.75, 's', 'dressing', 'worn through where the gaoler walks')
    # the cage of seized goods, by the party wall
    grille(C, 'CageBars', (.51, 1.02), (3.02, 1.02), 1.30); grille(C, 'CageBars', (3.02, 1.02), (3.02, 2.93))
    s('sugar', 'fort shelves', 1.45, 2.69, 's', 'store', 'moon sugar in twists and jars, weighed when it came in and lighter now', show=[('openpouch', -.5, 0, 0, 2), ('pouch', -.2, 0, 0, 2), ('pouch', .1, .02, 1, 2), ('pouch', .45, 0, 0, 2), ('jug', -.4, 0, 0, 1), ('jug', 0, 0, 1, 1), ('openpouch', .4, 0, 0, 1), ('pouch', -.45, 0, 0, 0), ('pouch', -.1, 0, 2, 0), ('pouch', .3, 0, 0, 0), ('scales', 0, 0, .1, 3)], must=True, serves=cage); goods(C, 'sugar', 'stores', O, 'moon sugar in twists and jars, a few smugglers\' purses', 'some')
    s('sugar-a', 'crate', 2.55, 2.55, 's', 'store', 'a sealed crate; the wax on it is fresh'); s('sugar-b', 'tied sack', .90, 1.62, 's', 'store', 'sugar that got wet')
    s('evidence', 'fort chest', 3.72, 2.58, 's', 'container', 'evidence: what was in whose boots', owner=O, contents='valuables', lock=3, must=True, serves=cells)
    s('seized', 'fort shelves', 5.02, 2.69, 's', 'store', 'what carts have been relieved of, by month', show=[('carving', -.5, 0, 0, 2), ('shells', -.2, 0, 0, 2), ('boots', .2, 0, .2, 2), ('knife', .5, 0, .4, 2), ('jug', -.4, 0, 0, 1), ('books', 0, 0, .2, 1), ('coil', .42, 0, 0, 1), ('coil', -.3, 0, 0, 0), ('pouch', .3, 0, 0, 0), ('scrolls', .1, 0, .3, 3)]); goods(C, 'seized', 'stores', O, 'false-bottomed jugs, a hollow heel, a carved bird full of dust', 'full')
    s('weigh', 'fort workbench', 1.55, -2.45, 'n', 'table', 'loads are opened and weighed here', show=[('scales', -.4, .05, 0, 0), ('openpouch', .1, 0, 0, 0), ('knife', .4, -.1, .4, 0), ('candle', .66, .12, 0, 0)], user=O); goods(C, 'weigh', 'tools', O, 'a scale, a probe for sacks, a stub of sealing wax', 'some')
    s('spears', 'issue spear rack', 5.52, -2.68, 'n', 'store', 'for whoever stands at the cage'); s('mat-c', 'fort rush mat', 1.8, .38, 's', 'dressing', 'where the guard of the cage stands')
    s('keg-b', 'store barrel', 6.62, .95, 'w', 'store', 'brine, sealed, under the stair'); s('sack-b', 'tied sack', 6.58, 1.60, 'w', 'store', 'meal, one corner wet'); s('sack-c', 'tied sack', .84, .08, 'e', 'store', 'waits to be weighed'); s('sack-e', 'tied sack', .82, .62, 'e', 'store', 'weighed, and found short'); s('sack-d', 'tied sack', 6.6, 2.20, 'w', 'store', 'meal')
    # upstairs: the books of it, and a bed for the long nights
    s('book-desk', 'fort mess table', 2.1, -.10, 's', 'table', 'ten years of seizures, being copied fair', z=UP, show=[('openbook', -.6, -.1, 0, 0), ('scrolls', -.1, .1, .3, 0), ('paper', .3, -.1, 0, 0), ('books', .8, .1, .3, 0), ('candle', .05, -.15, 0, 0), ('cup', -.95, .1, 0, 0)], user=q); goods(C, 'book-desk', 'papers', q, 'entries for a cart let through untouched, one every few days, always the same house', 'full'); sit(C, 'bench-u', 'fort bench', 'book-desk', 'for the one who copies', user=q)
    s('records', 'fort shelves', 1.5, 2.69, 's', 'store', 'seizure books', z=UP, show=[('books', -.45, 0, .1, 2), ('books', 0, 0, .2, 2), ('scrolls', .45, 0, 0, 2), ('books', -.3, 0, 0, 1), ('scrolls', .2, 0, .2, 1), ('books', .1, 0, .3, 3), ('books', .4, 0, .1, 0)]); goods(C, 'records', 'papers', O, 'a book for each year the keepers have held the fort', 'full')
    s('crate-u', 'crate', 2.72, 2.60, 's', 'store', 'unclaimed cloth', z=UP); s('barrel-u', 'store barrel', 3.42, 2.60, 's', 'store', 'duck feed', z=UP); hearth(C, 'hearth', 'fort hearth', 4.66, 2.585, 's', 'ink freezes in no year here, but paper rots: the fire is for the books', '0.1', UP, user=q); s('jar-u', 'tall jar', .98, -2.45, 'n', 'store', 'oil for the locks', z=UP); s('rope-u', 'fort rope crate', 1.80, -2.58, 'n', 'store', 'Legion rope for the bells', z=UP); s('casks', 'fort cask rack', 4.85, -2.62, 'n', 'store', 'seized brandy in the casks, seized blankets over it, all of it entered', z=UP)
    hung(C, 'cloth-u', 'fort hanging', 'w', '0.1', .5, 1.45, 'cloth nobody claimed'); s('box-u', 'fort locker', 3.40, -2.66, 'n', 'container', 'the gaoler\'s spare coat', z=UP, owner=q, contents='clothes', lock=0); s('mat-u', 'fort rush mat', 4.4, .6, 's', 'dressing', 'at the head of the stair', z=UP)
    C.free = [dict(id='free-a', at='guard', why='the guard of the cage stands here'), dict(id='free-b', at='enter', why='two bring a third in through this'), dict(id='free-c', at='zone:1.0', wall='n', why='the backs of the cells: nothing is left there that could be pulled down')]
    hung(C, 'shields-h', 'shield board', 'e', '0.0', .5, 1.45, 'shields taken off a boat that had no soldiers in it'); hung(C, 'rail-o', 'fort hook rail rope', 's', '0.1', .80, 1.35, 'halters off seized carts'); hung(C, 'cloth-e', 'fort hanging', 'e', '0.1', .30, 1.5, 'a sail panel nobody came back for'); hung(C, 'rail-l', 'fort hook rail', 'e', '0.1', .72, 1.35, 'oilskins for the night boats'); hung(C, 'cloth-h', 'fort hanging', 'w', '0.0', .62, 1.5, 'the tariff of the crossing, worked in thread: a boat, a cart, a head'); hung(C, 'rail-u', 'fort hook rail', 'n', '0.1', .39, 1.35, 'cloaks that were left behind'); hung(C, 'ledge-u', 'fort wall shelf', 'w', '0.1', .18, 1.45, 'seals and stubs of wax', show=[('cup', -.3, 0, 0, 0), ('scrolls', .1, 0, 0, 0)]); hung(C, 'shields-u', 'shield board', 'w', '0.1', .86, 1.45, 'three shields nobody has claimed')
    C.serves = cells; C.purpose = dict(name='Fort Bond House', use='cells and seized goods', who='the gaoler', door='open by day', errand=''); C.gives = [dict(kind='treasure', detail='seized moon sugar and a few purses behind the cage; two keys are known, and somebody has a third'), dict(kind='secret', detail="the fair copy upstairs: one house's cart goes through unopened every few days"), dict(kind='lock', detail='evidence chest Expert, prisoners\' chest Adept')]
    C.views = {'cells': ([-6.6, -2.35, 1.62], [-2.6, 1.7, 1.05], 17), 'ducks': ([-.72, .55, 1.62], [-3.0, 1.45, .44], 16), 'cage': ([5.3, -1.5, 1.62], [1.6, 2.3, 1.05], 18), 'loft': ([6.3, 1.1, UP+1.62], [1.2, -1.3, UP+.45], 17), 'hearth': ([2.4, -1.9, UP+1.62], [5.2, 2.2, UP+.85], 17)}
    C.built = dict(**{'for': "the Legion's customs house", 'by': 'Imperial', 'lives': 'mixed', 'holder': 'the gaoler', 'sleeps': 0}); return C


def passage(C):
    """From the upper room through the thickness of the wall: a door, seven stone steps, a landing; then the room over the gate."""
    m = C.p('Passage'); t = tone(UP-.4, 8.5, .84); y0, y1 = 3.50, 4.55; G = UP+1.65; xa, xb, xs, xe = 1.0, 7.05, 2.45, 5.25; n = 7; r = 1.65/n; go = (xe-xs)/n; ref = np.random.default_rng(4)
    F1 = Face([xb, y0, UP-.05], [xa, y0, UP-.05], [xb, y0, G+2.35], [xa, y0, G+2.35]); F2 = Face([xa, y1, UP-.05], [xb, y1, UP-.05], [xa, y1, G+2.35], [xb, y1, G+2.35])
    o = outline('round', xb-1.62, .05, 1.0, 2.1, 4); cover(C, m, F1, [dict(o=o, through=True)], 'bond', t, proud=7, foot=False, seed=3, thick=.45); cover(C, m, F2, [], 'bond', t, proud=9, foot=False, seed=8); E = Face([xa, y0, UP-.05], [xa, y1, UP-.05], [xa, y0, G+2.35], [xa, y1, G+2.35]); cover(C, m, E, [], 'bond', t, foot=False)
    floor(C, m, xa, xs, y0, y1, UP, 2); floor(C, m, xe, xb+.1, y0, y1, G, 3)
    for i in range(n): x = xs+go*i; blockstone(m, (x+go/2+.01, (y0+y1)/2, UP+r*i-.02), (go+.02, y1-y0, r+.02), 0, col=GREY*ref.uniform(.72, .9), seed=i, skip='bfr', e=.03)
    L = math.hypot(xe-xs, 1.65); a = math.atan2(1.65, xe-xs); C.solid(((xs+xe)/2, (y0+y1)/2, UP+.825-.06), (L, 1.05, .2), 0, a)
    for x0, x1, z0, z1 in ((xa, xs, UP+2.25, UP+2.25), (xs, xe, UP+2.25, G+2.25), (xe, xb+.1, G+2.25, G+2.25)):          # slabs laid across, each a little off its neighbour
        k = max(1, round((x1-x0)/.45))
        for i in range(k): u, v = x0+(x1-x0)*i/k, x0+(x1-x0)*(i+1)/k; za, zb = z0+(z1-z0)*i/k, z0+(z1-z0)*(i+1)/k; d = ref.uniform(-.012, .012); slabbed(m, [V3(u, y0, za+.06+d), V3(u, y1, za+.06+d), V3(v, y1, zb+.06+d), V3(v, y0, zb+.06+d)], .05, 'ashlar', GREY*.5, .02, i)
    C.routes['wall'] = [[1.62, 2.4, UP], [1.62, 4.02, UP], [xs, 4.02, UP], [xe, 4.02, G], [6.6, 4.02, G], [7.6, 4.02, G]]


def way(x, w=1.0, t=2.1, thick=.56):
    """A plain arched way through a north wall, at x of the room."""
    def f(C, F, room):
        s = x-F.bl[0]; o = outline('round', s, 0., w, t, 4); m = C.p('LoftWay'); opening(m, F, o, thick, 'ashlar', back=False, col=.85, inner=.6); surround(m, F, o, .24, .04); q = [F.at(s-w/2, 0, -thick-.03), F.at(s+w/2, 0, -thick-.03), F.at(s+w/2, 0, .05), F.at(s-w/2, 0, .05)]; slabbed(m, [p-V3(0, 0, .014) for p in q], .024, 'ashlar', GREY*.85, .02, 5); C.solid(F.at(s, -.1, -thick/2), (w+.2, thick+.2, .2)); return dict(o=o, through=True)
    return f


def gateroom(C):
    """Over the east gate: five windows on the city, one of them lit all night; under a board, what the captain keeps from the quartermaster."""
    x0, x1, y0, y1 = 7.05, 10.4, -3.4, 5.0; G = UP+1.65; h = 2.45; F = faces(x0, x1, y0, y1, G, h); t = tone(G, G+h+.4, 1.0); room = C.id+'.gate.0'; m = C.p('GateWalls')
    floor(C, C.p('GateFloor'), x0, x1, y0, y1, G, 11); E = F['e']; hs = [window(C, E, y1-(y0-.5+9.4*v), .82, .78, 1.22, lit=v in (.33, .5, .67), screen=v not in (.33,), room=room, name='GateWindows', deep=.46) for v in (.13, .33, .5, .67, .85)]; cover(C, m, E, hs, 'bond', t, rows=(.7, 1.6), proud=3)
    S = F['s']; d = doorway(C, S, x1-7.95, C.id+'.gate.door', room, w=1.05, t=2.1, name='GateDoor'); cover(C, m, S, [d], 'bond', t, proud=3); cover(C, m, F['n'], [], 'bond', t, proud=6)
    o = outline('round', 4.025-y0, 0., 1.0, 2.1, 4); W = F['w']; surround(m, W, o, .22, .04, red=True); cover(C, m, W, [dict(o=o, through=True)], 'bond', t, proud=9)
    ceiling(C, 'GateCeiling', x0, x1, y0, y1, z=G+h, top=G+h+.24, at=(8.95, 9.70), seed=5); C.rooms.append(dict(id=room, floor=G, height=h, box=(x0, x1, y0, y1)))
    B = C.p('GateFloor'); hx0, hx1, hy0, hy1 = 8.22, 8.98, -1.72, -.72          # the hatch over the slot: a kerb let into the flags, four boards, two strap hinges, a ring
    for a, b in (((hx0-.05, hy0-.05), (hx1+.05, hy0-.05)), ((hx0-.05, hy1+.05), (hx1+.05, hy1+.05))): beam(B, V3(*a, G+.012), V3(*b, G+.012), .10, .05, .8)
    for x in (hx0-.05, hx1+.05): beam(B, V3(x, hy0-.10, G+.012), V3(x, hy1+.10, G+.012), .10, .05, .72)
    joinery.planks(B, hx0+.006, hx1-.006, hy0+.006, hy1-.006, G+.032, 4, .03, 'y', 1.0, 3)
    for y in (hy0+.22, hy1-.22): forged(B, (hx0-.08, y, G+.040), (hx1-.12, y, G+.038), .055, .010, DARK*.6); tube(B, [V3(hx0-.004, y-.045, G+.044), V3(hx0-.004, y+.045, G+.044)], .011, 'spar', 'edge', 6, DARK*.5); [joinery.nail(B, (x, y, G+.044), (0, 0, 1), .009) for x in np.linspace(hx0+.10, hx1-.18, 4)]
    c = V3(hx1-.13, (hy0+hy1)/2, G+.040); tube(B, [c+.055*V3(math.cos(t), math.sin(t), 0)+V3(0, 0, .006) for t in np.linspace(0, math.tau, 13)], .008, 'spar', 'edge', 6, DARK*.55); forged(B, c-V3(.06, 0, 0)+V3(-.02, 0, 0), c-V3(.045, 0, 0), .03, .022, DARK*.6)
    hang(C, 'lantern-g', (8.7, 1.4, G+h), G+1.95, 'gate.0', 50); return G, room


def captain():
    """The captain's house: a floor kept bare to teach the shield on; the desk and the pay chest; stairs that go on up through the wall to a bed nobody rests in."""
    C = Cell('MothCaptain'); C.kind = 'office'; C.whose = 'the captain'; q = 'Tullus Xoth-Mar'
    C.about = 'Captain Tullus Xoth-Mar teaches the shield here from an old Legion handbook. The family rooms are upstairs and swept. The captain sleeps over the gate, badly, with a light in the window, and counts carts.'
    range_(C, 6.2, 1, {'0': [(-1, True), (1, True)], '1': [(-1, True), (1, True)]}, [(-1, True), (1, False)], mats=('bond', 'rubble'), upmat='rubble', north=[('loft', way(1.62))]); passage(C); G, _ = gateroom(C)
    use(C, 'enter', '0.0', -3.1, -1.95, 1.4, 1.2); use(C, 'drill', '0.0', -3.1, -.2, 3.0, 2.4); use(C, 'write', '1.0', 2.8, 1.5, 1.6, 1.0); use(C, 'house', '1.1', 2.4, 0, 2.6, 1.2, UP); use(C, 'sleep', 'gate.0', 8.9, -.8, 1., 1.6, G); use(C, 'watch', 'gate.0', 9.5, 2.2, 1., 1.4, G)
    hang(C, 'lantern-1', (-3.07, -1.47, 2.95), 2.12, '0.0', 70); hang(C, 'lantern-2', (-3.07, 1.47, 2.95), 2.14, '0.0', 60); hang(C, 'lantern-3', (2.5, -.2, 2.70), 2.04, '1.0', 60); hang(C, 'lantern-4', (2.5, 0, UP+2.62), UP+1.90, '1.1', 50)
    s = functools.partial(stand, C); sv = ['fort-garrison']
    s('post', 'straw post', -3.45, .70, 's', 'dressing', 'the shield is learnt against it before it is learnt against a person', must=True, serves=sv); s('swords', 'issue sword rack', -2.05, 2.62, 's', 'store', 'blunt swords for the lesson'); s('cross', 'fort armour cross', -5.22, 1.30, 'e', 'store', "the captain's own coat, from when it fitted")
    hung(C, 'shields', 'shield board', 'w', '0.0', .42, 1.45, 'three weights of shield: a beginner is given the heavy one'); s('bench', 'fort bench', -5.38, -1.45, 'e', 'seat', 'for whoever has been knocked down', user='a pupil'); s('spears', 'issue spear rack', -4.15, 2.68, 's', 'store', 'staves, not spears: the points are off')
    s('desk', 'fort desk', 2.98, 2.50, 's', 'table', 'the roster, the pay book and an old handbook, open at the shield', show=[('openbook', 0, -.12, 0, 0), ('books', -.5, -.05, .1, 0), ('candle', .5, -.05, 0, 0), ('scrolls', .25, .02, .5, 0)], user=q, must=True, serves=sv); goods(C, 'desk', 'papers', q, 'the handbook of the shield, a letter to Thorn not yet sent', 'some'); sit(C, 'seat', 'fort stool', 'desk', 'for the captain', user=q)
    hung(C, 'map', 'fort hanging', 'n', '1.0', .47, 1.62, 'the river and its landings, worked in green thread') if False else None
    s('pay', 'fort chest', 4.32, 2.57, 's', 'container', 'the pay of nine; the captain has the one key, and counts it', owner=q, contents='valuables', lock=4, must=True, serves=sv)
    s('shelf', 'fort shelves', 1.36, 2.69, 's', 'store', 'books of drill and of law, a helmet, a jug', show=[('bookrow', -.30, .04, 0, 2), ('bookrow2', .38, .04, 0, 2), ('scrolls', .1, -.02, .1, 3), ('helm', -.4, 0, .3, 3), ('jug', .45, 0, 0, 3), ('bookrow2', -.32, .04, 0, 1), ('books', .12, 0, .2, 1), ('scrolls', .45, 0, .2, 1), ('boots', -.3, 0, .1, 0), ('coil', .3, 0, 0, 0)]); goods(C, 'shelf', 'papers', q, 'drill, law, a history of the fort with the last chapter in another hand', 'full')
    hearth(C, 'hearth', 'fort narrow hearth', .84, 0, 'e', 'lit for whoever comes in wet to be paid', '1.0', user=q); s('table', 'fort side table', 1.72, -2.60, 'n', 'table', 'supper for one', show=[('bowl', -.2, -.05, 0, 0), ('cup', .1, .05, 0, 0), ('bread', .33, -.05, .3, 0), ('candle', 0, .18, 0, 0)], user=q); goods(C, 'table', 'household', q, 'bread and a cold bowl', 'few'); sit(C, 'seat-b', 'fort stool', 'table', 'one stool, where there was a bench', user=q)
    s('barrel', 'store barrel', -1.34, 0, 'w', 'store', 'water, for whoever is being taught'); s('stand-l', 'fort shield stand', -1.73, -2.68, 'n', 'store', 'shields for the lesson, light to heavy', serves=sv); s('stand-m', 'fort shield stand', -4.41, -2.68, 'n', 'store', 'the other half of the class', serves=sv); s('mat', 'fort rush mat', 2.98, 1.35, 's', 'dressing', 'under the desk, worn by pacing')
    s('keg-c', 'store barrel', 5.12, .95, 'w', 'store', 'candles, under the stair'); s('basket-c', 'lidded basket', 5.08, 1.60, 'w', 'store', 'shirts to be mended'); s('crate-e', 'crate', 5.15, 2.35, 'w', 'store', 'his books that never had a shelf')
    # the family's room, swept and not used
    s('bed-f', 'fort bunk bone', 1.12, -1.66, 'e', 'bed', 'made, and not slept in this year', z=UP, user='family'); s('box-f', 'fort chest', 2.55, -2.58, 'n', 'container', 'small clothes, folded, with bog myrtle', z=UP, owner=q, contents='clothes', lock=0); s('table-f', 'fort side table', 3.75, 2.50, 's', 'table', 'letters from Thorn', z=UP, show=[('scrolls', -.2, 0, .3, 0), ('shells', .2, .05, 0, 0), ('candle', .42, .1, 0, 0), ('cup', -.45, .1, 0, 0)], user='family'); goods(C, 'table-f', 'papers', q, 'letters in a round hand that ask when the captain is coming', 'some'); sit(C, 'seat-f', 'fort stool', 'table-f', 'pushed in', user='family')
    hung(C, 'cloth-f', 'fort hanging', 'w', '1.1', .38, 1.45, 'a coverlet hung to keep it from the damp'); hung(C, 'ledge-f', 'fort wall shelf', 'w', '1.1', .70, 1.40, 'a child\'s things', show=[('carving', -.50, 0, 0, 0), ('books', -.22, 0, .2, 0), ('shells', .05, 0, 0, 0), ('duck' if 'duck' in _show() else 'carving', .35, 0, 1, 0)]); s('mat-f', 'fort rush mat', 2.3, -1.15, 'w', 'dressing', 'beside the bed', z=UP); s('jar-f', 'tall jar', 3.65, -2.50, 'n', 'store', 'dried reed flowers', z=UP); hung(C, 'rail-f', 'fort short rail', 'w', '1.1', .90, 1.35, 'a halter, and a hood too small for anyone here'); s('box-w', 'fort locker', .84, 1.72, 'e', 'container', 'a child\'s clothes, outgrown', z=UP, show=[('cup', 0, 0, 0, 0)], owner=q, contents='clothes', lock=0); s('basket-f', 'lidded basket', .92, .95, 'e', 'store', 'mending never taken up again', z=UP)
    s('wash-f', 'fort side table', 2.35, 2.52, 's', 'table', 'a basin and a jug, filled every morning', z=UP, show=[('seabowl', -.12, 0, 0, 0), ('jug', .26, .06, 0, 0), ('pouch', -.42, .05, 0, 0)], user='family'); goods(C, 'wash-f', 'household', q, 'a basin, a jug and a bag of soaproot', 'little'); s('table-w', 'fort side table', 3.05, .75, 's', 'table', 'where mending is done, in the light of both windows', z=UP, show=[('jug', -.40, .10, 0, 0), ('books', .36, .10, .3, 0), ('pouch', .05, .12, 0, 0), ('knife', .10, -.12, .5, 0), ('bowl', -.14, -.08, 0, 0)], user='family'); goods(C, 'table-w', 'household', q, 'thread, a knife and buttons in a bowl', 'some'); sit(C, 'seat-w', 'fort stool', 'table-w', 'pushed back a little', user='family'); s('basket-w', 'wide basket', 3.98, .62, 'w', 'store', 'mending, with the needle in it', z=UP); s('mat-e', 'fort rush mat', 3.2, .95, 's', 'dressing', 'bare boards are cold', z=UP);
    # over the gate
    s('bed', 'fort bunk', 9.80, -1.28, 'w', 'bed', 'the captain lies here and hears the carts under the floor', z=G, user=q, must=True, serves=sv); s('box', 'fort locker', 9.92, .22, 'w', 'container', 'a lamp for the window, oil, and a key that is not on the list', z=G, show=[('candle', -.12, .02, 0, 0), ('cup', .15, 0, 0, 0)], owner=q, contents='household', lock=2)
    s('table-g', 'fort side table', 10.0, 2.55, 'w', 'table', 'a tally of carts by the hour, scratched in the wood', z=G, show=[('openbook', 0, 0, 0, 0), ('candle', .4, .1, 0, 0), ('jug', -.38, .08, 0, 0)], user=q); goods(C, 'table-g', 'papers', q, 'a tally: which cart, which hour, who was on the gate', 'some'); sit(C, 'seat-g', 'fort stool', 'table-g', 'with its back to the bed', user=q)
    s('casks-g', 'fort cask rack', 7.38, -.50, 'e', 'store', 'oil for the signal lamp and a winter of blankets, where the quartermaster does not count', z=G); s('mat-g', 'fort rush mat', 8.2, 1.0, 'w', 'dressing', 'over the worst of the draught', z=G); s('spears-g', 'issue spear rack', 7.33, 1.6, 'e', 'store', 'to hand', z=G); s('cross-g', 'fort armour cross', 9.7, 4.55, 's', 'store', 'the coat that is worn', z=G); hung(C, 'rail-g', 'fort hook rail', 'w', 'gate.0', .16, 1.35, 'a wet cloak'); s('jar-g', 'tall jar', 9.9, -2.95, 'w', 'store', 'lamp oil', z=G); s('barrel-g', 'store barrel', 8.7, 4.5, 's', 'store', 'stones for the slot over the gate', z=G)
    C.free = [dict(id='free-a', at='drill', why='the drill floor is kept bare: nothing is ever put down on it'), dict(id='free-b', at='sleep', why='the board that lifts')]
    hung(C, 'map', 'fort hanging', 'n', '1.0', .485, 1.72, 'the river and its landings, worked in green thread'); hung(C, 'rail-e', 'fort hook rail', 'e', '1.0', .86, 1.35, 'cloaks, one of them small')
    C.serves = sv; C.purpose = dict(name="Captain's House", use='office, drill room and lodging', who='the captain', door='open by day', errand=''); C.gives = [dict(kind='trainer-block', detail='the shield, on the drill floor'), dict(kind='book', detail='the old handbook on the desk'), dict(kind='secret', detail='a board beside the bed over the gate lifts'), dict(kind='lock', detail='the pay chest, Expert'), dict(kind='errand', detail='a word to be carried to Thorn without passing the gate')]
    C.views = {'drill': ([-1.75, -2.35, 1.62], [-4.2, 1.6, 1.0], 17), 'desk': ([1.75, -2.2, 1.62], [3.6, 2.4, 1.0], 17), 'loft': ([4.2, 2.3, UP+1.62], [1.0, -1.4, UP+.8], 17), 'gate': ([8.75, 4.5, G+1.62], [9.15, -1.6, G+.75], 17)}
    C.built = dict(**{'for': 'the officer of the Legion watch', 'by': 'Imperial', 'lives': 'mixed', 'holder': 'the captain', 'sleeps': 1}); return C


def _show(): import loose; return loose.SHOW
