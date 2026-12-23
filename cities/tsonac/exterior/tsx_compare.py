"""Put a concept view and our render of the same view on one grid.
`python tsx_compare.py East [render.jpg] [cols rows]` writes work/ts/cmp/East-<row><col>.jpg: concept left, ours right."""
import sys
from pathlib import Path
from PIL import Image, ImageOps, ImageDraw
R = Path(__file__).resolve().parents[3]
C = R / 'cities/tsonac/concepts'
SRC = dict(East='compass/east', North='compass/north', South='compass/south', West='compass/west', Discovery='Tsonac-Discovery',
           Raft='studies/03-Raft-Arrival', RootLanding='studies/04-Root-Landing', HistSquare='studies/05-Hist-Square',
           ThornGate='studies/01-Thorn-Causeway', WestGate='studies/02-Tselan-West-Way', MasonsLane='studies/06-Masons-Lane',
           MarketEast='studies/08-Market-East', Roofs='studies/13-Roofs-and-Courts')


def main(v, ours=None, cols=3, rows=2):
    a = Image.open(C / (SRC[v] + '.png')).convert('RGB')
    b = Image.open(ours or R / f'work/ts/r/{v}.jpg').convert('RGB')
    W = 2400
    a = a.resize((W, round(W * a.height / a.width)), Image.LANCZOS)
    b = ImageOps.fit(b, a.size, Image.LANCZOS)
    w, h = W // int(cols), a.height // int(rows)
    out = R / 'work/ts/cmp'
    out.mkdir(parents=True, exist_ok=True)
    for j in range(int(rows)):
        for i in range(int(cols)):
            r = (i * w, j * h, i * w + w, j * h + h)
            im = Image.new('RGB', (2 * w + 8, h), 'white')
            im.paste(a.crop(r), (0, 0))
            im.paste(b.crop(r), (w + 8, 0))
            ImageDraw.Draw(im).text((8, 8), f'{v} {"ABCD"[j]}{i + 1}  concept | ours', fill='white', stroke_width=2, stroke_fill='black')
            im.save(out / f'{v}-{"ABCD"[j]}{i + 1}.jpg', quality=90)


if __name__ == '__main__':
    main(*sys.argv[1:])
