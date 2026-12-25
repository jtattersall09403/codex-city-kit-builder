"""Free cameras: look.py NAME ex,ey,ez ax,ay,az [lens] ... four words a view -> one contact sheet."""
import sys
import scene
from PIL import Image
if __name__ == '__main__':
    W = str(scene.SITE.parents[1]/'work/Thorn'); a = sys.argv[1:]; V = [dict(name='l_'+n, eye=tuple(map(float, e.split(','))), aim=tuple(map(float, t.split(','))), lens=float(l)) for n, e, t, l in zip(*[iter(a)]*4)]
    scene.show(scene.assemble(), V, W+'/shots', W+'/maps', size=(800, 500), spp=6); c = 2; I = Image.new('RGB', (c*804, -(-len(V)//c)*504)); [I.paste(Image.open(f"{W}/shots/{v['name']}.jpg"), (i % c*804, i//c*504)) for i, v in enumerate(V)]; I.save(W+'/shots/look.jpg', quality=88)
