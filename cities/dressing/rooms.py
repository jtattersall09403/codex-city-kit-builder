""".venv-bpy/bin/python cities/dressing/rooms.py [slot ...] [--spp 24] [--px 1400] [--out FOLDER]

Seven rooms and two street corners filled with the kit: draft/rooms/<slot>/room.json for each, and one picture. The walls, the floor and
the held things (a table, books, bowls) are stand-ins drawn for the picture; only the kit's own pieces are in `refs`. --json writes no picture."""
import argparse
import json
import math
import sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import props                                                      # noqa: E402
import register                                                   # noqa: E402
from make import K, Z                                             # noqa: E402

T = math.pi/2; UP = dict(n=0., w=T, e=-T, s=math.pi)
# word, wall (or f for free), along that wall (or x, y, turn), and: z over the floor, fill 0..1, goods
ROOMS = {
 'shop': dict(make='arg', size=(5.2, 4.2, 2.9), what='a shop that sells everything', people=[dict(who='the shopkeeper', does='sells', at=[.3, .55, 0.])], arrival=[1.9, -1.8, 0., 0.], eye=(1.95, -2.75, 1.62), aim=(-.42, 1.0, 1.02), lens=23, put=[
    ('wide shop shelves', 'n', -1.98), ('wide shop shelves', 'n', -.76), ('narrow shop shelves', 'n', .16), ('spice stand', 'n', .98), ('shelf of folded cloth', 'n', 1.02, dict(z=1.35)), ('tall jar on a foot', 'f', 1.66, 2.08, 0.), ('rack of cloth bolts', 'n', 2.12),
    ('@counter', 'f', -.35, -.10, 0., dict(fill=.45)), ('hanging rail over a counter', 'f', -.35, -.10, 0., dict(z=2.05)), ('open sack stand', 'w', .62), ('rope coils on a rail', 'w', .62, dict(z=1.12)), ('spools of twine on a rail', 'w', -.42, dict(z=1.25)), ('small crate', 'f', -2.38, -.42, .1), ('small lidded basket', 'f', -2.36, -.42, .4, dict(z=.302)),
    ('narrow wall shelf', 'w', -1.35, dict(z=1.3, fill=.9, goods='stores')), ('stack of jars', 'w', -1.38), ('narrow wall candle holder', 'n', 1.62, dict(z=1.55)), ('small wide basket', 'f', 1.05, -.30, 0.), ('net and snare rail', 'e', .75), ('stack of crates', 'e', .75)]),
 'bookshop': dict(make='imp', size=(5.0, 4.2, 3.0), what='a bookshop where maps are drawn', people=[dict(who='the bookseller', does='writes', at=[.35, -.75, 0.])], arrival=[-1.9, -1.8, 0., 0.], eye=(-1.9, -2.75, 1.62), aim=(.38, 1.0, 1.02), lens=23, put=[
    ('wide tall book shelves', 'n', -1.86), ('repeating middle of tall book shelves', 'n', -.96), ('repeating middle of tall book shelves', 'n', -.36), ('end of book shelves', 'n', -.06), ('book ladder', 'n', -.66, dict(y=-.30)), ('scroll rack', 'n', .50), ('narrow wall candle holder', 'n', 1.02, dict(z=1.5)), ('narrow low book shelves', 'n', 1.36), ('wide low book shelves', 'e', .98), ('small wall map', 'e', .98, dict(z=1.2)),
    ('map case', 'e', -.42, dict(fill=.3)), ('chart board', 'f', 2.18, -.42, -T, dict(z=.885)), ('narrow wall candle holder', 'e', .28, dict(z=1.55)), ('@table', 'f', .15, .02, 0., dict(fill=.35, goods='papers')), ('reading slope', 'f', .32, .22, 0., dict(z=.765)), ('@stool', 'f', .35, -.62, 0.), ('small wide basket', 'f', -.85, -.35, 0.)]),
 'boatshop': dict(make='poo', size=(5.4, 4.4, 2.9), what='a boat builder\'s and joiner\'s workshop', people=[dict(who='the boat builder', does='works', at=[-1.4, .75, 0.])], arrival=[2.0, -1.9, 0., 0.], eye=(2.1, -2.9, 1.62), aim=(-.40, .95, .95), lens=23, put=[
    ('narrow workbench', 'n', -1.55), ('joiner\'s tool board', 'n', -1.55), ('narrow shop shelves', 'n', -.42), ('net and snare rail', 'n', .60), ('heap of offcuts', 'f', .60, 1.84, 0.), ('rope coils on a rail', 'n', 1.85), ('stack of small casks', 'n', 1.85), ('boat\'s rib on trestles', 'f', .30, .10, .18), ('sawdust on the floor', 'f', -.95, .52, .3), ('heap of shavings', 'f', -2.30, 1.0, .5),
    ('chair with no seat', 'w', .10), ('short cloak pegs', 'w', .30), ('unfinished basket', 'f', -2.36, -.62, 0.), ('netmaker\'s tool board', 'w', -.80), ('half-carved block', 'f', -1.15, -.72, .5), ('small firewood stack', 'w', -1.55), ('narrow wall candle holder', 'n', -.86, dict(z=1.5)), ('mending seat', 'f', 1.35, .95, -.5)]),
 'herbalist': dict(make='arg', size=(4.6, 4.0, 2.9), what='a herbalist\'s work room', people=[dict(who='the herbalist', does='works', at=[.0, -.70, 0.])], arrival=[-1.7, -1.7, 0., 0.], eye=(-1.75, -2.75, 1.62), aim=(.36, 1.0, 1.08), lens=23, put=[
    ('wide herb drying frame', 'n', -1.60, dict(fill=.7, goods='kitchen')), ('narrow chest of drawers', 'n', -.52, dict(fill=.7)), ('narrow wall shelf', 'n', -.52, dict(z=1.32, fill=.9, goods='stores')), ('spice stand', 'n', .42), ('narrow wall candle holder', 'n', .0, dict(z=1.5)), ('narrow herb drying frame', 'n', 1.24, dict(fill=.6)), ('tall jar on a foot', 'f', 1.82, 1.80, 0.),
    ('narrow low cupboard', 'e', .72, dict(fill=.8, goods='stores')), ('low crockery shelf', 'e', -.28), ('narrow wall shelf', 'e', .72, dict(z=1.35, fill=.9, goods='stores')), ('short cloak pegs', 'e', -.24), ('@table', 'f', .0, .05, 0., dict(fill=.6, goods='kitchen')), ('wide ceiling rail of hooks', 'f', .0, .05, 0., dict(z=2.50, bunches=1)), ('small lidded basket', 'f', 1.95, -1.02, 0.), ('small wide basket', 'f', -.95, -.38, 0.)]),
 'tavern': dict(make='imp', size=(5.4, 4.3, 2.9), what='a small tavern', people=[dict(who='the innkeeper', does='sells', at=[1.0, .75, 0.])], arrival=[2.0, -1.9, 0., 0.], eye=(2.05, -2.85, 1.62), aim=(-.42, 1.0, .98), lens=23, put=[
    ('corner settle', 'f', -2.11, 2.15, 0.), ('@table', 'f', -1.28, 1.08, .0, dict(fill=.4, goods='kitchen')), ('small wall map', 'n', -1.95, dict(z=1.35)), ('narrow wall candle holder', 'n', -1.22, dict(z=1.5)), ('low crockery shelf', 'n', -.60), ('cup rack', 'n', -.60, dict(z=1.40)), ('wide barrel stand', 'n', .62), ('plate rail', 'n', .62, dict(z=1.45)), ('narrow low cupboard', 'n', 1.78, dict(fill=.7)), ('narrow wall shelf', 'n', 1.78, dict(z=1.40, fill=.9, goods='stores')),
    ('serving hatch shelf', 'w', -.35, dict(fill=.6)), ('short cloak pegs', 'w', .62), ('broom, bucket and basket on a board', 'w', -1.55), ('@stool', 'f', -.42, .92, 0.), ('@stool', 'f', -1.35, .35, .8), ('stack of small casks', 'e', .75), ('lamp stand', 'e', 1.72), ('tall jar on a foot', 'f', -.02, 2.08, 0.), ('small crate', 'f', 1.95, -.35, .2), ('@table', 'f', .55, -.10, .06, dict(fill=.55, goods='kitchen')), ('@stool', 'f', .15, .52, .4), ('@stool', 'f', .95, -.70, .1), ('small firewood stack', 'w', -.42)]),
 'shrine': dict(make='dun', size=(4.4, 4.0, 3.1), what='a small shrine', people=[dict(who='the keeper of the shrine', does='tends', at=[.9, .2, 0.])], arrival=[0., -1.8, 0., 0.], eye=(-1.5, -2.85, 1.62), aim=(.20, 1.0, 1.05), lens=23, put=[
    ('offering stand', 'n', 0., dict(fill=.8)), ('lamp stand', 'n', -.86), ('lamp stand', 'n', .86), ('narrow rail for tokens and cords', 'n', -1.55, dict(z=1.35)), ('narrow night table', 'n', -1.55, dict(fill=.7, goods='offerings')), ('narrow chest of drawers', 'n', 1.62, dict(fill=.7, goods='offerings')), ('narrow wall candle holder', 'n', .0, dict(z=1.75)), ('wide rail for tokens and cords', 'e', .70, dict(z=1.35)), ('short street bench', 'e', .70),
    ('narrow low book shelves', 'e', -.45), ('narrow wall candle holder', 'e', -.12, dict(z=1.6)), ('small wide basket', 'f', -.50, 1.35, 0.), ('small lidded basket', 'f', .48, 1.42, 0.), ('tall jar on a foot', 'f', 1.95, 1.62, 0.), ('scroll rack', 'w', .75)]),
 'home': dict(make='poo', size=(4.4, 4.0, 2.7), what='a poor family\'s one room', people=[dict(who='the parent', does='mends', at=[.55, -.35, 0.])], arrival=[-1.6, -1.7, 0., 0.], eye=(-1.65, -2.75, 1.60), aim=(.32, 1.0, .95), lens=23, put=[
    ('low crockery shelf', 'n', -1.55), ('narrow wall shelf', 'n', -1.55, dict(z=1.45, fill=.9, goods='kitchen')), ('narrow low cupboard', 'n', -.58, dict(fill=.7, goods='kitchen')), ('broom, bucket and basket on a board', 'n', .22), ('@bed', 'n', 1.62), ('narrow night table', 'n', .86, dict(fill=.7)), ('narrow wall candle holder', 'n', .86, dict(z=1.4)), ('cradle', 'f', .30, .85, .25),
    ('clothes line with washing', 'f', -1.0, .85, .12, dict(z=1.62)), ('mending seat', 'f', -.55, .10, .4), ('narrow chest of drawers', 'e', -.75, dict(fill=.6)), ('short cloak pegs', 'e', -.75, dict(z=1.5)), ('small lidded basket', 'f', 1.95, -1.45, 0.), ('small firewood stack', 'w', .60), ('small wide basket', 'f', .10, -.10, 0.)]),
 'quay-corner': dict(make='arg', size=(6.4, 3.4, 3.3), street=True, what='a corner by a landing, under a house wall', people=[dict(who='a fisher', does='mends nets', at=[-.55, .55, 0.])], arrival=[-3.0, -1.5, 0., 0.], eye=(1.5, -3.0, 1.65), aim=(-.42, 1.2, .92), lens=23, door=3.95, put=[
    ('stack of small casks', 'n', -2.35), ('short street bench', 'n', -1.05), ('net and snare rail', 'n', -1.05, dict(z=1.02)), ('rope and net on a post', 'n', -.10), ('stack of crates', 'n', .78), ('rope coils on a rail', 'n', .82, dict(z=1.42)), ('drying line between posts', 'n', 2.24), ('stack of jars', 'w', .55), ('short reed fence', 'f', -3.12, -.55, T), ('short reed fence', 'f', -3.12, -1.55, T), ('end of reed fence', 'f', -3.12, -.05, T), ('unfinished basket', 'f', -1.95, .80, 0.), ('small wide basket', 'f', -.55, .72, 0.)]),
 'market-corner': dict(make='imp', size=(6.4, 3.4, 3.3), street=True, what='a corner of a market street', people=[dict(who='a seller of pots and cloth', does='sells', at=[-1.4, .55, 0.])], arrival=[3.0, -1.5, 0., 0.], eye=(-1.5, -3.0, 1.65), aim=(.42, 1.2, .95), lens=23, door=.32, put=[
    ('back shelves of a stall', 'n', -2.45), ('back shelves of a stall', 'n', -1.32), ('stack of crates', 'n', -3.55), ('handcart on its legs', 'n', 1.75, dict(fill=.9)), ('stack of jars', 'n', -.52), ('short street bench', 'e', .45), ('stack of small casks', 'e', -.75), ('open sack stand', 'f', -1.9, .55, 0.), ('small lidded basket', 'f', -.92, .92, 0.), ('small crate', 'f', -.45, .75, .3)])}


def shell(r):
    """The room itself, a stand-in for the picture: a floor of boards, three walls, posts and beams of the make's own wood. Outdoors two walls, an eave and a door."""
    k = K(r['make']); W, D, H = r['size']; x, y = W/2, D/2; m = k.m; street = r.get('street'); t = dict(arg=(.86, .80, .66), imp=(1., .97, .90), dun=(.74, .55, .46), poo=(.82, .82, .80))[r['make']]; far = 0. if street else 2.2
    if street: m.quad('ground', (-x-8, -y-6, 0), (x+8, -y-6, 0), (x+8, y+.05, 0), (-x-8, y+.05, 0), None, .95)
    else:
        q = np.arange(-y-far, y+.05, .215)
        for i, v in enumerate(q):
            c = -x+W*(.2+.6*props.chance(i, 3)); tone = .80+.2*props.chance(i, 4)
            for a, b in ((-x, c-.003), (c, x)): k.sheet((a, v, 0), (b, v, 0), (b, v+.211, 0), (a, v+.211, 0), ('board0', 'board1')[(i+(a > -x)) % 2], tone*(.92+.12*props.chance(i, a)))
        m.quad('boards', (-x, -y-far, -.006), (x, -y-far, -.006), (x, y+.05, -.006), (-x, y+.05, -.006), None, .15)
    def wall(p, q, n):                                       # p to q along its foot, seen from the side n looks to
        p, q = np.asarray(p, float), np.asarray(q, float); L = np.linalg.norm(q-p); up = lambda v, z: (*v, z)
        if k.arg or k.poo:
            z = 0; j = 0; e = np.cross((*(q-p)/L, 0), Z)[:2]*.02; k.m.quad('boards', up(p-e, 0), up(q-e, 0), up(q-e, H), up(p-e, H), None, .12)
            while z < H-.01: h = min(.44 if k.arg else .215, H-z); k.sheet(up(p, z), up(q, z), up(q, z+h-(0 if k.arg else .004)), up(p, z+h-(0 if k.arg else .004)), 'cane' if k.arg else ('board0', 'board1')[j % 2], (.84+.16*props.chance(j, n))*np.array((1., 1., 1.) if k.arg else (.74, .64, .54))); z += h; j += 1
        else: m.quad('plain', up(p, 0), up(q, 0), up(q, H+.02), up(p, H+.02), None, t)
        d = (q-p)/L; o = np.array((d[1], -d[0]))*-1; n_ = 1
        for g in np.linspace(0, L, round(L/1.6)+1):
            if k.imp or k.dun: v = p+d*g+o*.060; k.upright(v[0], v[1], 0, H, .13, None, .85); continue
            v = p+d*min(max(g, .05), L-.05)-o*.007; k.sheet(up(v+d*.045*n_, 0), up(v+d*.045*n_, H), up(v-d*.045*n_, H), up(v-d*.045*n_, 0), 'beam1', .8)      # a split pole laid over the seam of the wall
        for z, w, h in ((.09, .05, .18), (H-.08, .10, .14)): a, b = p+o*(w/2-.022), q+o*(w/2-.022); k.rail(up(a, z), up(b, z), w, h)
    if street:
        left = r['eye'][0] > 0; wall((-x-(0 if left else 5), y), (x+(5 if left else 0), y), 1); wall((-x, -y-1), (-x, y), 2) if left else wall((x, y), (x, -y-1), 2)
        for g in np.arange(-x-5, x+5, .9): k.rail((g, y+.02, H-.16), (g, y-.72, H-.34), .07, .09)
        k.sheet((x+5, y-.78, H-.30), (-x-5, y-.78, H-.30), (-x-5, y+.02, H-.10), (x+5, y+.02, H-.10), 'board1', .7); k.sheet((-x-5, y-.80, H-.26), (x+5, y-.80, H-.26), (x+5, y+.02, H-.05), (-x-5, y+.02, H-.05), 'cane' if k.arg else 'board0', .8); k.rail((-x-5, y-.78, H-.30), (x+5, y-.78, H-.30), .06, .10)
        if r.get('door') is not None:
            g = r['door']; k.panel(g-.46, g+.46, .06, 2.02, y-.035, .03, w=.09, row='board0')
            for q in (g-.53, g+.53): k.rail((q, y-.03, 0), (q, y-.03, 2.12), .10, .12)
            k.rail((g-.66, y-.03, 2.12), (g+.66, y-.03, 2.12), .12, .14); k.board(g-.56, g+.56, y-.30, y, 0, .06)
    else:
        wall((-x, y), (x, y), 1); wall((-x, -y-far), (-x, y), 2); wall((x, y), (x, -y-far), 3); z = H-.02; m.quad('boards', (x, -y-far, z), (-x, -y-far, z), (-x, y, z), (x, y, z), None, .7)
        for q in np.linspace(-x+.4, x-.4, 5): k.rail((q, -y-far, H-.08), (q, y, H-.08), .13, .16)
    return k.m


def pose(r, row):
    """x, y, turn and what else a row of `put` says."""
    W, D, _ = r['size']; more = row[-1] if isinstance(row[-1], dict) else {}; v = [q for q in row[1:] if not isinstance(q, dict)]
    if v[0] == 'f': return (*v[1:4], more)
    d = more.get('y', 0.); return (v[1], D/2+d, 0., more) if v[0] == 'n' else ((-W/2-d, v[1], T, more) if v[0] == 'w' else (W/2+d, v[1], -T, more))


def lay(slot):
    """Everything in a room: the kit's own pieces, and the stand-ins laid on them."""
    r = ROOMS[slot]; kit, held, fires, reserve = [], [], [], []
    for i, row in enumerate(r['put']):
        x, y, a, more = pose(r, row); c, s = math.cos(a), math.sin(a); at = lambda p, z0: (x+c*p[0]-s*p[1], y+s*p[0]+c*p[1], z0+p[2])
        if row[0][0] == '@':
            w = row[0][1:]; held.append((w, r['make'], i, (x, y, 0.), a)); size = dict(table=(1.3, .72, .76), counter=(1.9, .56, .98), stool=(.32, .32, .45), bed=(.95, 1.95, .92))[w]; b = [0., 0.] if w != 'bed' else [0., -.975]; q = at((*b, 0), 0.); reserve.append(dict(role=w, position=[round(q[0], 3), round(q[1], 3), 0., round(a, 4)], extent=list(size)))
            if more.get('fill'): held += [(w_, r['make'], n, at((X, Y, Z_), 0.), a+t) for w_, n, X, Y, Z_, t in props.fill([dict(z=size[2]+.001, box=[-size[0]/2+.05, -size[1]/2+.05, size[0]/2-(.5 if any(q[0] == 'reading slope' for q in r['put']) else .05), size[1]/2-.05], goods=['household'], head=None)], i, more['fill'], more.get('goods') if more.get('goods') != 'papers' else None) if not (more.get('goods') == 'papers' and w_ in ('jug', 'loaf'))]
            continue
        s_ = register.load()[row[0]]; z = more.get('z', s_['hang'] or 0.); b = register.build(row[0], r['make'], False); kit.append((row[0], (x, y, z), a))
        held += [(w, r['make'], n, at((X, Y, Z_), z), a+t) for w, n, X, Y, Z_, t in props.fill(register.heads(b.tops), i, more.get('fill', .82), more.get('goods'))]
        for q in getattr(b, 'spots', None) or []:
            if q['word'] == 'cup or mug': held.append(('cup', r['make'], len(held), at(q['at'], z), a))
            if q['word'] == 'scroll' and props.chance(len(held), 3) < .7: held.append(('scroll', r['make'], len(held), at((q['at'][0], q['at'][1]-.0, q['at'][2]), z), a+T))
            if more.get('bunches') and q['word'] == 'herb bunch': n = len(kit) % 3; w = ('long-stemmed herb bunch', 'broad-leaved herb bunch', 'seed-head bunch')[n]; h = register.load()[w]['size'][2]-.09+.052; kit.append((w, at((q['at'][0], q['at'][1], q['at'][2]-h), z), a+n*1.3))
        for f in (s_['fires'](b) if callable(s_.get('fires')) else s_.get('fires') or []): p = at(f['at'], z); fires.append({**f, 'at': [round(v, 3) for v in p]})
    return r, kit, held, fires, reserve


def record(slot):
    r, kit, held, fires, reserve = lay(slot); W, D, H = r['size']; goods = []
    for i, (w, p, a) in enumerate(kit):
        t = register.build(w, r['make'], False).tops
        if t: goods.append(dict(put=dict(on=f'{slot}/{i}'), kind=t[0]['goods'][0], owner=r['people'][0]['who'], amount='some'))
    out = dict(shell=None, title=r['what'][0].upper()+r['what'][1:], slot=slot, about='A trial room of the dressing kit. Its walls and floor are stand-ins; metres, a turn is counter-clockwise from above.', arrival=r['arrival'], bounds=dict(lo=[-W/2, -D/2, 0.], hi=[W/2, D/2, H]), headroom=H, outside=bool(r.get('street')),
               refs=[dict(id=f'{slot}/{i}', key=register.name(w, r['make']), pos=[round(v, 3) for v in p], turn=round(a, 4), section='dressing') for i, (w, p, a) in enumerate(kit)], reserves=reserve, fires=fires, lights=[], plants=[], goods=goods, people=r['people'], views={'whole': [list(r['eye']), list(r['aim']), r['lens']]})
    d = HERE/'draft/rooms'/slot; d.mkdir(parents=True, exist_ok=True); (d/'room.json').write_text(json.dumps(out, separators=(',', ':')).replace('},{"id"', '},\n{"id"')+'\n'); return out


def ground():
    """A trodden yard for the street pictures: not part of the kit."""
    import paint
    from sheets import field, plaster
    if not (paint.OUT/'ground.png').exists():
        q = plaster.plaster(plaster.Plaster(base=(116, 98, 76), flaked=0., fallen=0., cracks=.05, mends=0., depth=1., seed=9)); field.save(paint.OUT, 'ground', *q[:4]); (paint.OUT/'ground_d.png').replace(paint.OUT/'ground.png')


def picture(slot, out, px, spp):
    import look
    r, kit, held, fires, _ = lay(slot); ground(); look.LOOKS['ground'] = (2.5, None, 6., .1); look.LOOKS['flame'] = (1., (1., .78, .36), 2., 0.); s = look.stage(.95 if r.get('street') else .42, tone=(.86, .93, 1.) if r.get('street') else (1., .93, .84)); s.piece('shell', shell(r).merged()); s.place('shell'); done = set()
    for w, p, a in kit: look.put(s, w, r['make'], (p[0], p[1], p[2]-(register.load()[w]['hang'] or 0)), a)
    for w, make, i, p, a in held:
        i = i % 24; n = f'{w}{i}'
        if n not in done: s.piece(n, props.made(w, make, i).merged()); done.add(n)
        s.place(n, p, a)
    W, D, H = r['size']; e = np.array(r['eye'])
    if r.get('street'): s.lamp((e[0]+2.5*np.sign(e[0]), -5., 6.), (1., .92, .80), 900, .5); s.lamp((-e[0], -4., 5.), (.8, .9, 1.), 260, 1.2)
    else:
        g = 2.2 if r['make'] == 'poo' else 1.25
        s.lamp((e[0]*.8, -D/2-.2, H-.8), (1., .88, .72), 85*g, .4); s.lamp((-e[0]*.55, -.6, H-.8), (1., .84, .64), 48*g, .3); s.lamp((e[0]*.3, .7, H-.9), (1., .86, .68), 16*g, .2)
        for f in fires: s.lamp((f['at'][0], f['at'][1]-.06, f['at'][2]+.07), (1., .60, .28), 5., .04, False)
    p = Path(out)/f'{slot}.jpg'; s.shoot(p.resolve(), r['eye'], r['aim'], r['lens'], (px, round(px*.625)), spp, .7); return p


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument('slot', nargs='*'); ap.add_argument('--spp', type=int, default=24); ap.add_argument('--px', type=int, default=1400); ap.add_argument('--out', default=str(HERE/'draft/pictures')); ap.add_argument('--json', action='store_true'); a = ap.parse_args(); Path(a.out).mkdir(parents=True, exist_ok=True)
    for slot in a.slot or ROOMS:
        q = record(slot); print(slot, len(q['refs']), 'pieces', len(q['fires']), 'flames')
        if not a.json: picture(slot, a.out, a.px, a.spp)
