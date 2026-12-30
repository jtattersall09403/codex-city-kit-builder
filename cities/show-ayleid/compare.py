"""Set a named working camera beside its study and save nine lossless inspection tiles."""
from pathlib import Path
import sys
from PIL import Image, ImageOps

HERE = Path(__file__).resolve().parent
def compare(scene, study, view):
    pic = Image.open(HERE/'draft'/'look'/scene/(view+'.jpg')).convert("RGB")
    ref = Image.open(HERE.parents[1]/'docs'/'identities'/'ayleid'/'studies'/(study+'.jpg'))
    w,h = pic.size
    pair = Image.new("RGB",(2*w,h))
    pair.paste(ImageOps.fit(ref,(w,h))); pair.paste(pic,(w,0))
    dest = HERE/'progress'/'pairs'
    dest.mkdir(parents=True,exist_ok=True)
    pair.save(dest/(study+'.jpg'),quality=96)
    for i in range(9):
        y,x = divmod(i,3)
        pic.crop((x*w//3,y*h//3,(x+1)*w//3,(y+1)*h//3)).save(HERE/'draft'/'look'/f'{study}-{i}.png')

if __name__ == '__main__':
    compare(*sys.argv[1:])
