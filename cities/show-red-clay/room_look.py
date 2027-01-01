"""python cities/show-red-clay/room_look.py OUT ROOM [view ...]     A room by its own lights, furnished: what is held is drawn as plain shapes of its true size."""
import json
import math
import os
import sys

from base import DEG, HERE, Path, np
import insides
import stock
from lite import fire
from lite.inside import Inside
from lite.mesh import Mesh

HUE = dict(bed=(.42, .26, .15), seat=(.30, .19, .11), table=(.33, .21, .12), store=(.36, .23, .13), container=(.28, .16, .09), dressing=(.34, .20, .12), light=(.5, .36, .16), station=(.2, .17, .15))


class Look(Inside):
    def __init__(self, ambient):
        skins = {k: (1, (.4, .3, .2), v.get('gloss', 30), v.get('spec', .3)) for k, v in stock.LOOKS.items()}; skins[stock.DARK] = (1, (.03, .02, .015), 5, .05); skins.update(water=(1, (.03, .035, .025), 400, .5), dye=(1, (1., 1., 1.), 300, .5), sap=(1, (.50, .20, .03), 300, .6), red=(1, (.22, .06, .035), 200, .5)); [skins.__setitem__('h_'+k, (1, v, 25, .2)) for k, v in HUE.items()]
        super().__init__(skins, HERE/'draft/maps', [k for k, v in stock.LOOKS.items() if v.get('cutout')], ambient=0., tone=(1., .92, .84), lit='-')
        for turn, e in (((0, 0, 0), 1.15), ((math.pi, 0, 0), .6), ((math.pi/2, 0, 0), .9), ((-math.pi/2, 0, 0), .8), ((0, math.pi/2, 0), .85), ((0, -math.pi/2, 0), .95)):          # the game's own even light: from every side, shaded by nothing
            L = self.b.data.lights.new('ambient', 'SUN'); L.energy, L.color, L.use_shadow, L.angle, L.specular_factor = ambient*e, (1., .90, .80), False, 0., 0.; o = self.b.data.objects.new('ambient', L); o.rotation_euler = turn; o.visible_glossy = False; self.s.collection.objects.link(o)

    def material(self, k):
        new = k not in self.mats; m = super().material(k); g = self.maps/f'{k}_g.png'
        if new and (g.exists() or k == 'sap'):
            n, l = m.node_tree.nodes, m.node_tree.links; p = n['Principled BSDF']; p.inputs['Emission Strength'].default_value = {'RcDay': 6., 'sap': .22}.get(k, 1.4)
            if k == 'sap': p.inputs['Emission Color'].default_value = (1., .36, .03, 1)
            else: t = n.new('ShaderNodeTexImage'); t.image = self.b.data.images.load(str(g)); l.new(t.outputs[0], p.inputs['Emission Color'])
        return m


def held(S, d):
    """Furniture by its true outline at each height, and loose things by their true sizes in the places they are put."""
    from lite.inside import _rule
    _rule().before_picture(d); from furnish import check
    furnish = json.loads((d/'furnish.json').read_text()); room = check.check(json.loads((d/'room.json').read_text()), furnish, check.read_solids(d/'solids.json'))[1]; S.furnished = d; m = Mesh(); things = json.loads((HERE.parents[1]/'kits/core/furnish/held.json').read_text())['things']
    for i, kind, o, a, b in check.shapes(room):
        role = next((r.get('role') for r in furnish['things'] if r['id'] == i), 'store'); o = np.asarray(o, float); o = o[:-1] if np.allclose(o[0], o[-1]) else o; o = o if np.sum(o[:, 0]*np.roll(o[:, 1], -1)-np.roll(o[:, 0], -1)*o[:, 1]) > 0 else o[::-1]; k = 'h_'+(role if role in HUE else 'store'); lo, hi = np.column_stack((o, np.full(len(o), a))), np.column_stack((o, np.full(len(o), b))); m.poly(k, hi); m.poly(k, lo[::-1]); [m.quad(k, lo[j], lo[(j+1) % len(o)], hi[(j+1) % len(o)], hi[j], None, .8) for j in range(len(o))]
    rec = {r['id']: r for r in json.loads((d/'room.json').read_text())['reserves']}; tops = {i: max(b for _, _, _, _, b in [q for q in check.shapes(room) if q[0] == i]) for i in {q[0] for q in check.shapes(room)}}; g = np.random.default_rng(4)
    for r in furnish['things']:
        if r.get('role') != 'goods' or 'on' not in r['put']: continue
        on = r['put']['on']
        if on in rec: q = rec[on]; x, y, z, a = q['position']; w, e = q['extent'][:2]
        elif on in room.things: outs = np.concatenate([np.asarray(o) for i, _, o, _, _ in check.shapes(room) if i == on]); x, y = outs.mean(0); t = room.things[on]; a = float(getattr(t, 'yaw', getattr(t, 'turn', 0)) or 0); z = tops[on]; w, e = np.ptp(outs @ np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]]), axis=0)
        else: continue
        n = dict(few=4, some=7, full=11)[r.get('amount', 'some')]; u = -w/2+.06
        for j in range(n):
            size = things[r['items'][j % len(r['items'])]]['size']; q = sorted(size); R = min(max(size[0], size[1])/2, .2, e/2-.01); h = min(size[2], .5)
            if u+2*R > w/2-.02: break
            p = np.array([u+R, g.uniform(-1, 1)*max(e/2-R-.03, 0)]); u += 2*R+g.uniform(.01, .06); c, s_ = math.cos(a), math.sin(a); at = (x+p[0]*c-p[1]*s_, y+p[0]*s_+p[1]*c, z+.004); k = ['h_light', 'h_seat', 'h_container', 'h_bed'][int(g.integers(4))]
            if h > .06 and q[0] > .05: m.lathe(k, at, [(R*.55, 0), (R*.95, h*.3), (R, h*.5), (R*.6, h*.85), (R*.7, h), (0.001, h*.97)], 10, .9)
            else: m.box(k, at, (max(size[0], .03), max(size[1], .03), max(h, .015)), g.uniform(0, 3), .9)
    if m.count: S.piece('_furniture', m.merged()); S.place('_furniture')


def main(out, name, want):
    s = insides.ALL[name](); s, P = insides.lifted(s, s.finish(s.tris)); import houses; S = Look(getattr(s, 'ambient', .6))
    for k, m in P.items(): S.piece(k, m.merged()); S.place(k)
    for d in s.doors: k = d['key']; S.data.get(k) or S.piece(k, (houses.leaf('mat') if k == 'LeafMat' else houses.leaf('plank', 1.3, 2.05) if k == 'LeafLow' else houses.leaf()).merged()); S.place(k, d['at'], d['yaw'])
    for i, w in enumerate(s.waters): m = Mesh(); A = np.linspace(0, math.tau, 33)[:-1]; m.poly(w['kind'], [(w['at'][0]+w['r']*math.cos(a), w['at'][1]+w['r']*math.sin(a), w['z']) for a in A]); S.piece(f'_w{i}', m.merged()); S.place(f'_w{i}')
    d = HERE/'draft/rooms'/name
    if (d/'furnish.json').exists() and not os.environ.get('BARE'): held(S, d)
    else: S.furnished = 'shell: my own look at the bare walls while they are shaped'
    fire.draw(S.b, s.fires, scene=S.s)
    for q in fire.lights(s.fires)+s.lights:
        L = S.b.data.lights.new('fire', 'POINT'); L.energy = 30*(q['radius']/3.7)**2*q.get('strength', 1.)*(2.4 if q['kind'] == 'daylight' else 1.); L.color = q['colour']; L.shadow_soft_size = .15; o = S.b.data.objects.new('fire', L); o.location = q['at']; o.visible_glossy = False; S.s.collection.objects.link(o)
    print({k: m.count for k, m in P.items()}, 'boxes', sum(len(m.boxes) for m in P.values()), 'hulls', sum(len(m.hulls) for m in P.values())); size = tuple(int(v) for v in os.environ.get('SIZE', '1100x690').split('x'))
    for v in want or s.views: e, t, lens = s.views[v]; S.shoot(Path(out)/f'{name}-{v}.jpg', e, t, lens, size=size, spp=int(os.environ.get('SPP', '14')), exposure=getattr(s, 'exposure', .6))


if __name__ == '__main__': main(sys.argv[1], sys.argv[2], sys.argv[3:])
