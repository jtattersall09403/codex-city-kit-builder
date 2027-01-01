"""Lay an original study beside the matching explorer view. Keep review tiles local."""
import sys
from pathlib import Path
from PIL import Image, ImageOps

here = Path(__file__).parent
root = here.parents[1]
name, view = sys.argv[1:]
study = root/'docs/identities/velothi/studies'/f'{name}.jpg'
render = root/'work/explore/show-velothi/pictures'/f'{view}.jpg'
actual = Image.open(render)
w, h = actual.size
board = Image.new('RGB', (2*w+4,h), '#342e2a')
board.paste(ImageOps.pad(Image.open(study), (w,h), color='#342e2a'))
board.paste(actual,(w+4,0))
out = here/'progress/pairs'
out.mkdir(exist_ok=True, parents=True)
board.save(out/f'{name}.jpg', quality=91)
tiles = root/'work/explore/show-velothi/tiles'/name
tiles.mkdir(parents=True,exist_ok=True)
for y in range(3):
    for x in range(3):
        actual.crop((x*w//3,y*h//3,(x+1)*w//3,(y+1)*h//3)).save(tiles/f'{y*3+x}.png')
