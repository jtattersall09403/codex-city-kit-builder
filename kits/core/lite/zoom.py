"""Cut a picture into a grid of enlarged tiles, to be opened and read one after another.

python zoom.py out_folder picture.jpg [reference.jpg] [--grid 3x2]
Each tile overlaps its neighbours a little. With a reference, the same tile of it stands on the left.
"""
import argparse
from pathlib import Path
from PIL import Image, ImageDraw


def tiles(im, cols, rows, lap=.06, width=900):
    w, h = im.size
    for r in range(rows):
        for c in range(cols):
            a, b = max(0, (c-lap)/cols*w), min(w, (c+1+lap)/cols*w); t, u = max(0, (r-lap)/rows*h), min(h, (r+1+lap)/rows*h)
            q = im.crop(tuple(map(round, (a, t, b, u)))); yield f'{"ABCDEFGH"[r]}{c+1}', q.resize((width, round(width*q.height/q.width)), Image.LANCZOS)


def cut(out, picture, reference=None, grid=(3, 2)):
    out = Path(out); out.mkdir(parents=True, exist_ok=True); A = dict(tiles(Image.open(picture).convert('RGB'), *grid)); B = dict(tiles(Image.open(reference).convert('RGB'), *grid)) if reference else {}; made = []
    for k, q in A.items():
        if k in B: s = Image.new('RGB', (q.width+B[k].width+8, max(q.height, B[k].height))); s.paste(B[k], (0, 0)); s.paste(q, (B[k].width+8, 0)); q = s
        ImageDraw.Draw(q).text((6, 4), k, fill='white', stroke_width=2, stroke_fill='black'); p = out/f'{Path(picture).stem}-{k}.jpg'; q.save(p, quality=88); made.append(p)
    return made


if __name__ == '__main__':
    a = argparse.ArgumentParser(); a.add_argument('out'); a.add_argument('picture'); a.add_argument('reference', nargs='?'); a.add_argument('--grid', default='3x2'); a = a.parse_args()
    print(*cut(a.out, a.picture, a.reference, tuple(map(int, a.grid.split('x')))), sep='\n')
