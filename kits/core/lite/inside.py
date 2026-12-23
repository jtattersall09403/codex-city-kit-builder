"""Look at real built rooms: the lite Stage with a closed, lamp-lit world. Seconds a view."""
import numpy as np
from .show import Stage


class Inside(Stage):
    def __init__(self, skins, maps, cutout=(), ambient=.16, tone=(1., .93, .84), grey=False, lit=('glass', 'lampglass'), glow=2.2):
        super().__init__(skins, cutout, maps, grey=grey); b = self.b; self.lit = lit; self.glow = glow
        for o in [o for o in b.data.objects if o.type == 'LIGHT']: b.data.objects.remove(o)
        n = self.s.world.node_tree.nodes['Background']; [self.s.world.node_tree.links.remove(l) for l in list(n.inputs[0].links)]; n.inputs[0].default_value = (*tone, 1); n.inputs[1].default_value = ambient; c = self.s.cycles; c.max_bounces = 4; c.diffuse_bounces = 3; c.sample_clamp_indirect = 4; c.caustics_reflective = c.caustics_refractive = False; c.adaptive_threshold = .06

    def material(self, k):
        new = k not in self.mats; m = super().material(k)
        if new and (k == self.lit if isinstance(self.lit, str) else k in self.lit) and not self.grey:
            n, l = m.node_tree.nodes, m.node_tree.links; p = n['Principled BSDF']; t = n.new('ShaderNodeTexImage'); t.image = self.b.data.images.load(str(self.maps/(k+'_g.png'))); l.new(t.outputs[0], p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = self.glow
        return m

    def lamp(self, at, colour=(1., .62, .30), watts=60., radius=.12, shadow=True):
        L = self.b.data.lights.new('lamp', 'POINT'); L.energy = watts; L.color = colour; L.shadow_soft_size = radius; L.use_shadow = shadow; o = self.b.data.objects.new('lamp', L); o.location = at; self.s.collection.objects.link(o)
