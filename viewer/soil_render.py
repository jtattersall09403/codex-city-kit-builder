"""Vertex colour variants for Cycles. No changes to packed geometry.

SOIL_FORCE overrides location selection for comparisons. Clean or clay
scenes use the original meshes and shaders without a colour attribute.
"""
from collections import Counter
from pathlib import Path
import hashlib
import json
import os

import numpy as np


class Coats:
    """Share one mesh per (stock, finish), including its material seams."""
    def __init__(self,city,*,room=None,clay=False):
        self.by_place = {}
        self.by_piece = {}
        self.meshes = {}
        self.materials = {}
        self.force = None if clay else os.getenv('SOIL_FORCE','').strip() or None
        self.shader = None
        self.strength = 1.
        skipped = set()
        if not clay and self.force!='clean':
            import soiling
            self.shader = soiling
            self.strength = soiling.strength()
            conf = soiling.config()
            skipped = set(conf.get('skip',()))
            if self.force and self.force not in conf['profiles']:
                raise ValueError('Unknown SOIL_FORCE preset '+self.force+' in active soil plan')
        if not self.strength:
            self.force = 'clean'
        for key,_,_,_,_,section,*_ in city['layout']:
            place = (key,section)
            if place in self.by_place:
                continue
            preset = 'clean' if clay or key in skipped else self.force or self.shader.resolve(section,key,room=room)
            self.by_place[place] = preset
            self.by_piece.setdefault(key,set()).add(preset)

    def settings(self):
        """Keep comparison overrides and the resolved local finish in receipts."""
        if not self.force and all(p=='clean' for p in self.by_place.values()):
            return {}
        digest = hashlib.sha256(Path(__file__).read_bytes())
        if self.shader:
            import soil_beds
            digest.update(Path(self.shader.__file__).read_bytes())
            digest.update(Path(soil_beds.__file__).read_bytes())
            conf = self.shader.config()
            active = {p:conf['profiles'][p] for p in self.by_place.values()}
            contacts = {k:[soil_beds.bed(k,None),soil_beds.origin(k),conf.get('seams',{}).get(k,0)] for k in self.by_piece}
            import soil_sources
            for k,field in soil_sources.sources().items():
                if k in contacts:
                    digest.update(Path(soil_sources.__file__).read_bytes())
                    digest.update(json.dumps([k,field],sort_keys=True).encode())
            if conf.get('marks') and any(any(c[1]) for c in contacts.values()):
                digest.update(json.dumps([(row,conf['profiles'][row[-1]]) for row in conf['marks']]).encode())
            digest.update(json.dumps([conf['materials'],active,contacts],sort_keys=True).encode())
        digest.update(json.dumps(sorted(self.by_place.items()),separators=(',',':')).encode())
        extra={}
        if self.strength!=1 and (self.strength==0 or any(v!='clean' for v in self.by_place.values())):
            extra['strength']=self.strength
            digest.update(self.strength.hex().encode('ascii'))
        return dict(soil=dict(force=self.force,profiles=dict(Counter(self.by_place.values())),
                              sha256=digest.hexdigest(),**extra))

    def _multipliers(self,key,v,groups,bounds,preset):
        # Blender loops follow packed triangle corners, even for the welded
        # exterior vertex stream. A joint can share a position but have two
        # material responses. Store linear float colour on the CORNER domain.
        colors = None
        slots = {}
        start = 0
        for slot,(material,_,count) in enumerate(groups):
            end = start+count
            for lo in range(start,end,131072):
                hi = min(lo+131072,end)
                rows = v[lo:hi]
                value = self.shader.rgb(material,rows[:,:3],rows[:,3:6],bounds,preset,self.strength,key=key)
                if value.shape!=(hi-lo,3) or not np.isfinite(value).all():
                    raise ValueError((material,preset,'invalid vertex colour'))
                if not np.all(value==1):
                    if colors is None:
                        colors = np.ones((len(v),4),dtype=np.float32)
                    colors[lo:hi,:3] = value
                    slots[slot] = material
            start = end
        if start!=len(v):
            raise ValueError('material groups do not cover the triangle stream')
        return colors,slots

    def attach(self,key,mesh,rows,groups,make_material):
        import finish
        if any(m in finish.STAINS for m,_,_ in groups):
            colors=np.ones((len(rows),4),dtype=np.float32)
            start=0
            for m,_,n in groups:
                if m in finish.STAINS:
                    colors[start:start+n,:3]=finish.pigment(m,rows[start:start+n,6:8])
                start+=n
            attr=mesh.color_attributes.new(name='Pigment',type='FLOAT_COLOR',domain='CORNER')
            attr.data.foreach_set('color',colors.ravel())
            del colors
        presets = self.by_piece.get(key,{'clean'})
        pristine = 'clean' in presets
        if pristine:
            self.meshes[key,'clean'] = mesh
        active = sorted(presets-{'clean'})
        if not active:
            return
        xyz = rows[:,:3]
        bounds = (xyz.min(0),xyz.max(0))
        for preset in active:
            colors,slots = self._multipliers(key,rows,groups,bounds,preset)
            if colors is None:
                self.meshes[key,preset] = mesh
                pristine = True
                continue
            # A single-use piece is common. Reuse its original mesh on the
            # final pass unless it is already serving an unmodified section.
            variant = mesh.copy() if pristine or preset!=active[-1] else mesh
            variant.name = key+'.'+preset
            attr = variant.color_attributes.new(name='Soil',type='FLOAT_COLOR',domain='CORNER')
            attr.data.foreach_set('color',colors.ravel())
            del colors
            for slot,material in slots.items():
                if material not in self.materials:
                    self.materials[material] = make_material(material)
                variant.materials[slot] = self.materials[material]
            variant.update()
            self.meshes[key,preset] = variant

    def mesh(self,key,section):
        return self.meshes[key,self.by_place[key,section]]
