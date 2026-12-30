"""Look at real built rooms: the lite Stage with a closed, lamp-lit world. Seconds a view.

    st = Inside(skins, maps); st.piece(...); st.place(...)
    st.furnish('cities/coldbrine/draft/rooms/Hut')          # every thing of its furnish.json, as plain blocks at its true size and place
    st.shoot(...)                                           # refuses a room that is not furnished

These are your own working pictures. The pictures people see are drawn on the game's side, with the real pieces in place.
"""
import json, sys
from pathlib import Path
import numpy as np
from .show import Stage


def _rule():
    t = str(Path(__file__).resolve().parents[3]/'tools')
    if t not in sys.path: sys.path.append(t)
    import furnished; return furnished


class Inside(Stage):
    def __init__(self, skins, maps, cutout=(), ambient=.16, tone=(1., .93, .84), grey=False, lit='glass', glow=2.2):
        super().__init__(skins, cutout, maps, grey=grey); b = self.b; self.lit = lit; self.glow = glow
        for o in [o for o in b.data.objects if o.type == 'LIGHT']: b.data.objects.remove(o)
        n = self.s.world.node_tree.nodes['Background']; [self.s.world.node_tree.links.remove(l) for l in list(n.inputs[0].links)]; n.inputs[0].default_value = (*tone, 1); n.inputs[1].default_value = ambient; c = self.s.cycles; c.max_bounces = 4; c.diffuse_bounces = 3; c.sample_clamp_indirect = 4; c.caustics_reflective = c.caustics_refractive = False; c.adaptive_threshold = .06

    def material(self, k):
        new = k not in self.mats; m = super().material(k)
        if new and k == self.lit and not self.grey:
            n, l = m.node_tree.nodes, m.node_tree.links; p = n['Principled BSDF']; t = n.new('ShaderNodeTexImage'); t.image = self.b.data.images.load(str(self.maps/(k+'_g.png'))); l.new(t.outputs[0], p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = self.glow
        return m

    def lamp(self, at, colour=(1., .62, .30), watts=60., radius=.12, shadow=True):
        L = self.b.data.lights.new('lamp', 'POINT'); L.energy = watts; L.color = colour; L.shadow_soft_size = radius; L.use_shadow = shadow; o = self.b.data.objects.new('lamp', L); o.location = at; self.s.collection.objects.link(o)

    def furnish(self, folder, own=None, blocks=True):
        """The furniture and the goods' own places, as `furnish.json` lays them: blocks, for judging fill, sightlines and ways. Never handed on as a picture.
        own: {a piece's word in the table: its Mesh}, what the kit has made itself: that is drawn as it is and not as a block. blocks=False leaves the game's own pieces out, for a close look at what was made: the room is checked all the same."""
        d = Path(folder); _rule().before_picture(d); from furnish import check; from .mesh import Mesh
        room = check.check(json.loads((d/'room.json').read_text()), json.loads((d/'furnish.json').read_text()), check.read_solids(d/'solids.json'))[1]; m = Mesh(); self.furnished = d
        real = {i: t for i, t in room.things.items() if t.row.get('piece') in (own or {})}
        for i, t in real.items():
            w = t.row['piece']
            if w not in self.data: self.piece(w, own[w].merged())
            self.place(w, tuple(float(v) for v in t.pose[:3]), float(t.pose[3]))
        for i, kind, o, a, b in check.shapes(room):
            if i in real or not blocks: continue
            o = np.asarray(o, float); o = o[:-1] if np.allclose(o[0], o[-1]) else o; o = o if np.sum(o[:, 0]*np.roll(o[:, 1], -1)-np.roll(o[:, 0], -1)*o[:, 1]) > 0 else o[::-1]; lo, hi = np.column_stack((o, np.full(len(o), a))), np.column_stack((o, np.full(len(o), b)))
            m.poly('_block', hi); [m.quad('_block', lo[k], lo[(k+1) % len(o)], hi[(k+1) % len(o)], hi[k]) for k in range(len(o))]
        if m.count: self.skins['_block'] = (1., (.34, .25, .17), 20, .1); self.piece('_furniture', m.merged()); self.place('_furniture')

    def shoot(self, *a, **k):
        if not getattr(self, 'furnished', None): _rule().before_picture()
        super().shoot(*a, **k)
