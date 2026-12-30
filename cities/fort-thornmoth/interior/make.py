"""Build, furnish, check, draw and export the fort's rooms.

    python make.py check [ARMS ...]              room.json, furnish.json, solids.json, shell.npy and what the furnishing check says (seconds)
    python make.py export                        the same, then models, textures and counts into ../draft/rooms and work/Thornmoth/Rooms
    python make.py draw --tag=_r1 MothArms:counter ...     pictures (needs bpy), a view each; eye and aim are in rooms.py
"""
import json, math, sys, time
from pathlib import Path
import numpy as np
import rooms as R, joinery, loose
from kit import SITE, ROOT, WORK, SKINS, oursheet
import skins
from lite.mesh import Mesh
from furnish import check as F, put as Put
OUT = WORK/'Rooms'; DRAFT = SITE/'draft/rooms'; ORIGIN = dict(MothBarracks=(-254.7, -20.1, 10.41), MothCaptain=(-236.8, -20.1, 10.41), MothArms=(-236.8, -49.9, 10.41), MothBond=(-254.7, -49.9, 10.41)); SWAP = dict(n='s', s='n', e='w', w='e')
ALL = dict(MothBarracks='barracks', MothCaptain='captain', MothArms='arms', MothBond='bond')
r3 = lambda v: [round(float(x), 3) for x in v]
def wrap(a): return round(math.atan2(math.sin(a), math.cos(a)), 5)


FIXED = dict(ARGFtmRoomIssueSwordRack="an iron bar runs through the guards of both rows and is locked at the rack's end: the swords are issued, never lent; a loose one lies on the counter or the bench")          # what of ours looks like a thing to take


class Laid:
    """One cell turned as it lies in the world, its record and its furniture."""
    def __init__(self, id):
        C = getattr(R, ALL[id])(); self.C = C; self.id = id; self.flip = abs(C.turn) > 1; s = -1. if self.flip else 1.; self.s = s; t = lambda p: [round(s*float(p[0]), 3), round(s*float(p[1]), 3), round(float(p[2]), 3)]; pose = lambda p: [*t(p), wrap(p[3]+C.turn)]; self.t = t; key = lambda r: r.replace(id+'.', '')
        z = lambda q: (min(s*q['box'][0], s*q['box'][1]), max(s*q['box'][0], s*q['box'][1]), min(s*q['box'][2], s*q['box'][3]), max(s*q['box'][2], s*q['box'][3]))
        P = Put.table()['pieces']; uses = []; seen = {}
        for u in C.uses: uses.append(dict(use=u['use'], at=t(u['at']), size=r3(u['size']), room=f"{id}.{u['zone']}"))
        near = lambda at: next((f"{id}.{q}" for q in ()), None)
        self.record = dict(shell=id, building=id, slot=C.doors[0]['slot'], arrival=pose(C.doors[0]['arrival']), doors=[dict(slot=d['slot'], room=d['room'], position=pose(d['position']), arrival=pose(d['arrival']), width=d['width'], height=d['height']) for d in C.doors], origin=list(ORIGIN[id]), built=C.built, serves=C.serves,
            rooms=[dict(id=q['id'], serves=C.serves, floor=round(q['floor'], 3), headroom=round(q['height'], 2), height=round(q['height'], 2), outline=[[x0, y0], [x1, y0], [x1, y1], [x0, y1]], area=round((x1-x0)*(y1-y0), 1), left_out=[]) for q in C.rooms for x0, x1, y0, y1 in [r3(z(q))]],
            uses=uses, zones=[dict(zone=key(q['id']), lo=[*r3((z(q)[0], z(q)[2])), round(q['floor'], 3)], hi=[*r3((z(q)[1], z(q)[3])), round(q['floor']+q['height'], 3)]) for q in C.rooms],
            reserves=[dict(id=q['id'], role=q['role'], position=pose(q['position']), extent=q['extent'], note=q['note']) for q in C.reserves], walls=[], checks={u['use']: u['at'] for u in uses}, routes={k: [t(p) for p in v] for k, v in C.routes.items()}, views={k: [t(e), t(a), l] for k, (e, a, l) in C.views.items()},
            lights=[dict(l, at=t(l['at'])) for l in C.lights if l['kind'] == 'daylight'], fires=[dict(f, at=t(f['at']), **({'light_at': t(f['light_at'])} if 'light_at' in f else {})) for f in C.fires], windows=[dict(at=t(w['at']), size=r3((w['w'], w['t'])), yaw=0.) for w in C.walls if w.get('window')], bounds=dict(lo=r3(np.min([[z(q)[0], z(q)[2], q['floor']] for q in C.rooms], 0)), hi=r3(np.max([[z(q)[1], z(q)[3], q['floor']+q['height']] for q in C.rooms], 0))), notes=getattr(C, 'notes', []), gives=C.gives, purpose=C.purpose)
        def turn(p):
            p = dict(p)
            if self.flip:
                for k in ('against', 'hung', 'faces'):
                    if p.get(k) in SWAP: p[k] = SWAP[p[k]]
                if 'where' in p: p['where'] = [round(1-v, 3) for v in p['where']]
            return p
        things = [dict(row, put=turn(row['put'])) for row, _ in C.things]; self.show = {row['id']: s_ for row, s_ in C.things if s_}
        self.furnish = dict(room=id, kind=C.kind, whose=C.whose, about=C.about, fixed=FIXED, things=things, left_free=[dict(q, **({'wall': SWAP[q['wall']]} if self.flip and 'wall' in q else {})) for q in C.free])
        r = np.array([[s, 0, 0], [0, s, 0], [0, 0, 1.]]); self.solids = [(r@c, z_, r@m) for c, z_, m in C.solids]; self.R = r
        for m in C.pieces.values(): oursheet(m)
        self.shell = np.concatenate([v[0].reshape(-1, 3, 3)@r.T for m in C.pieces.values() for v in m.merged().values()]).astype('f4')

    def check(self, write=True, plan=False):
        d = OUT/self.id; d.mkdir(parents=True, exist_ok=True); (d/'room.json').write_text(json.dumps(self.record, indent=1)); np.save(d/'shell.npy', self.shell); F.write_solids(d/'solids.json', self.solids); t = Put.table(); self.furnish.pop('table', None); faults, room = F.check(self.record, self.furnish, F.read_solids(d/'solids.json'), drawn=self.shell); self.furnish['table'] = t['digest']; self.room = room
        k = d/'furnish.json'; k.write_text('{'+json.dumps({a: b for a, b in self.furnish.items() if a not in ('things', 'left_free')})[1:-1]+',\n "things": [\n'+',\n'.join('  '+json.dumps(r) for r in self.furnish['things'])+'\n ],\n "left_free": '+json.dumps(self.furnish['left_free'])+'}\n')
        if plan: F.plan(room, self.record, str(d/'plan.png'))
        n, a, b = F.fullness(room, self.furnish['kind']); self.n = n
        area = sum(o.plan.area for o in (F.Laid(q) for q in room.things.values()) if not o.flat and o.lo < 1e9 and q_floor(o)); w = room.walked; print(f'{self.id}: {n:.0f} pieces (Skyrim {a:.0f} to {b:.0f}), {n/w*10:.2f} to 10 m2, floor covered {area/w:.0%}, {len(faults)} faults'); [print('  ', i, ':', s) for i, s in faults]
        return faults


def q_floor(o): return o.t.piece['kind'] not in ('hung', 'over', 'small')


FOOT = {}          # how far a small thing's lowest point is over its own nought


def furniture(word, bank={}):
    if word not in bank: m = (joinery.MADE[word][0] if word in joinery.MADE else joinery.HELD[word])(); bank[word] = oursheet(m) or m
    return bank[word]


def draw(names, tag='', size=(1400, 860), spp=40):
    import pickle
    from lite.inside import Inside
    look = {**skins.SKINS, **SKINS, 'paneglass': skins.SKINS['openings'], 'lampglass': skins.SKINS['openings']}; maps = WORK/'maps'
    by = {}
    for n in names: a, _, v = n.partition(':'); by.setdefault(a, []).extend([v] if v else [])
    for id, views in by.items():
        L = Laid(id); L.check(); C = L.C; S = Inside(look, maps, skins.CUTOUT, ambient=.17, tone=(.86, .90, .96)); S.s.view_settings.look = 'None'; base = S.material
        def material(k):
            new = k not in S.mats; m = base(k if k not in ('paneglass', 'lampglass') else k)
            if new and k in ('paneglass', 'lampglass'):
                n, l = m.node_tree.nodes, m.node_tree.links; p = n['Principled BSDF']; t = n.new('ShaderNodeTexImage'); t.image = S.b.data.images.load(str(maps/'openings.png')); mx = n.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MIX'; mx.inputs[0].default_value = .72 if k == 'paneglass' else .35; mx.inputs[7].default_value = (.72, .86, 1., 1) if k == 'paneglass' else (1., .62, .25, 1); l.new(t.outputs[0], mx.inputs[6]); l.new(mx.outputs[2], p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = 2.6 if k == 'paneglass' else 7.; l.new(t.outputs[0], p.inputs['Base Color'])
            if new and k == 'lampglass':          # horn lets its own light out
                n, l = m.node_tree.nodes, m.node_tree.links; out = next(q for q in n if q.type == 'OUTPUT_MATERIAL'); old = out.inputs['Surface'].links[0].from_socket; p = n.new('ShaderNodeLightPath'); c = n.new('ShaderNodeBsdfTransparent'); x = n.new('ShaderNodeMixShader'); l.new(p.outputs['Is Shadow Ray'], x.inputs[0]); l.new(old, x.inputs[1]); l.new(c.outputs[0], x.inputs[2]); l.new(x.outputs[0], out.inputs['Surface'])
            return m
        S.material = material; yaw = C.turn
        for k, m in C.pieces.items(): S.piece(k, m.merged()); S.place(k, (0, 0, 0), yaw)
        lf = joinery.oursheet_(R.leaf()); S.piece('Leaf', lf.merged()); [S.place('Leaf', L.t(at), y+yaw) for _, at, y in C.leaves]
        if getattr(C, 'gates', None): S.piece('CellGate', joinery.oursheet_(R.gateleaf()).merged()); [S.place('CellGate', L.t(at), y+yaw) for at, y in C.gates]
        for i, th in L.room.things.items():
            w = th.row.get('piece')
            if th.row['role'] == 'goods':
                if th.piece.get('run'):          # goods along a wall, as the game's code will lay them
                    g = np.random.default_rng(len(i)); W = th.piece['size'][0]; x = -W/2+.22; k = 0; order = L.show.get(i) or ('jar', 'basket', 'sack', 'barrel')
                    while x < W/2-.10: q = order[k % len(order)]; n_ = dict(jar='tall jar', basket='lidded basket', sack='tied sack', barrel='store barrel', crate='crate', basket2='wide basket')[q]; m = furniture(n_); half = np.ptp(np.array(m.bounds())[:, 0])/2; S.piece(n_, m.merged()); a = th.pose[3]; p = Put.turned([x+half-.2, 0], a)+th.pose[:2]; S.place(n_, (*p, th.pose[2]), a+g.uniform(-.5, .5)); x += 2*half+.05; k += 1
                continue
            m = furniture(w) if w in joinery.MADE or w in joinery.HELD else None
            if m is None: print('no stand-in for', w); continue
            S.piece(w, m.merged()); S.place(w, th.pose[:3], th.pose[3]); tops = sorted([t['z'] for t in th.piece.get('tops', [])]) or [joinery.np.array(m.bounds())[1, 2]]
            for q in L.show.get(i, ()):
                n_, dx, dy, r, lv = (*q, 0)[:5]; z = tops[lv] if lv < len(tops) else tops[-1]
                if not th.piece.get('tops'): dx, dy, z = max(-.17, min(.17, dx)), 0., z-.010          # a curved lid bears a thing on its crown alone
                if n_ not in S.data: S.piece(n_, joinery.oursheet_(loose.SHOW[n_]()).merged())
                if n_ not in FOOT: FOOT[n_] = float(joinery.np.array(loose.SHOW[n_]().bounds())[0, 2])
                z -= FOOT[n_]; a = th.pose[3]; p = Put.turned([dx, dy], a)+th.pose[:2]; S.place(n_, (*p, th.pose[2]+z+.003), a+r)
            if w in ('table candle', 'candle stand'): S.lamp((*th.pose[:2], th.pose[2]+(.17 if w == 'table candle' else 1.5)), (1., .62, .32), 9 if w == 'table candle' else 22, .03)
            for q in L.show.get(i, ()):
                if q[0] == 'candle': a = th.pose[3]; p = Put.turned([q[1], q[2]], a)+th.pose[:2]; S.lamp((*p, th.pose[2]+tops[(q[4] if len(q) > 4 else 0)]+.20), (1., .62, .32), 9, .03)
        for l in C.lights:
            p = L.t(l['at'])
            if l['kind'] == 'daylight': S.lamp(p, l['colour'], l['watts'], l['size'])
            else: S.lamp(p, l['colour'], l['watts']*.55, l['size']); S.lamp([p[0], p[1], p[2]-.24], l['colour'], l['watts']*.75, l['size'])          # the game's light is not stopped by its own tray
        from lite import fire          # the hearth's own flame, as the game will lay it; its light is among the lamps above
        fire.draw(S.b, [dict(f, id=f['id'], at=L.t(f['at'])) for f in C.fires if f['kind'] == 'hearth'], scene=S.s, lit=False)
        for v in views or list(C.views): e, a, lens = L.record['views'][v]; t0 = time.time(); S.shoot(str(WORK/f'shots/{id}_{v}{tag}.jpg'), e, a, lens=lens, size=size, spp=spp, exposure=.75); print('shot', id, v, round(time.time()-t0, 1), 's', flush=True)


if __name__ == '__main__':
    a = [x for x in sys.argv[1:] if not x.startswith('--')]; o = dict(x[2:].split('=') for x in sys.argv[1:] if x.startswith('--') and '=' in x); t0 = time.time()
    if a[0] == 'check': joinery.table(); sum(len(Laid(k).check(plan='--plan' in sys.argv)) for k in a[1:] or ALL); print(round(time.time()-t0, 1), 's')
    if a[0] == 'draw': draw(a[1:], o.get('tag', ''), tuple(int(v) for v in o['size'].split('x')) if 'size' in o else (1400, 860), int(o.get('spp', 40)))
    if a[0] == 'export': import export_rooms; export_rooms.main()
