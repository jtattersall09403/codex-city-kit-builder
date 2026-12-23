"""python -m roomcell.zoom OUT IMAGE [cols rows]   Cut an image into enlarged, overlapping tiles to inspect in order.

Read them left to right, top to bottom, the owner's study first and then our render of the same subject.
"""
import sys
from pathlib import Path
from PIL import Image


def tiles(out, image, cols=3, rows=3, lap=.06, width=1280):
    im = Image.open(image).convert('RGB')
    W, H = im.size
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    made = []
    for r in range(rows):
        for c in range(cols):
            x0, x1 = max(0, (c - lap) * W / cols), min(W, (c + 1 + lap) * W / cols)
            y0, y1 = max(0, (r - lap) * H / rows), min(H, (r + 1 + lap) * H / rows)
            t = im.crop(tuple(map(round, (x0, y0, x1, y1))))
            k = width / t.width
            p = out / f'{Path(image).stem}-r{r + 1}c{c + 1}.jpg'
            t.resize((width, round(t.height * k)), Image.LANCZOS).save(p, quality=90)
            made.append(p)
    return made


if __name__ == '__main__':
    a = sys.argv
    for p in tiles(a[1], a[2], *map(int, a[3:5])):
        print(p)
