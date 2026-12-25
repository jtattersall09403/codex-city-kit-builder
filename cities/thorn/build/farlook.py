"""The far cuts alone, from the toll road and the water: farlook.py -> work/Thorn/shots/far_*.jpg."""
import scene, draft
from lite.mesh import Mesh
W = str(scene.SITE.parents[1]/'work/Thorn'); p = scene.assemble(); lod = draft.far(p); big = {r[0] for r in p.refs if r[0] in lod}; full = {k: p.pieces[k] for k in big}
V = [dict(scene.VIEWS['Overview'], name='far_a')]
scene.show(p, [dict(scene.VIEWS['Overview'], name='far_full')], W+'/shots', W+'/maps', size=(900, 564), spp=6)
p.pieces.update(lod); p.refs = [r for r in p.refs if r[0] in lod or r[0].startswith(('Pave', 'Paddy', 'Toll', 'South'))]; scene.show(p, V, W+'/shots', W+'/maps', size=(900, 564), spp=6)
from PIL import Image
a, b = (Image.open(f'{W}/shots/{n}.jpg') for n in ('far_full', 'far_a')); I = Image.new('RGB', (900, 1132)); I.paste(a, (0, 0)); I.paste(b, (0, 568)); I.save(W+'/shots/far.jpg', quality=88)
