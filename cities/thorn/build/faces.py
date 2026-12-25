"""What the streets of Thorn see of the backs of surfaces, before and after repair: python faces.py"""
import scene, skins
from lite import faces
if __name__ == '__main__':
    p = scene.assemble(shaded=False); a = lambda: faces.check(p.pieces, p.refs, scene.eyes(3), (*skins.CUTOUT, 'land')); a(); scene.one_sided(p); a(); print(sum(p.pieces[r[0]].count for r in p.refs), 'triangles')
