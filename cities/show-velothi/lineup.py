"""python cities/show-velothi/lineup.py OUT.jpg NAME=EXPR ...     Kit parts side by side, each fitted to its own small picture. A name with `in:` before it is seen from its middle, by a lamp."""
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from try_ import HERE, S, Mesh, env, skins


def main(out, *items):
    from lite import shade
    from lite.show import Stage
    st = Stage(skins(), S.CUTOUT, HERE/"draft/maps", sun=(38, 205), sky=1.)
    E = env()
    g = Mesh()
    g.quad("earth", (-900, -90, 0), (3000, -90, 0), (3000, 90, 0), (-900, 90, 0))
    st.piece("g", g.merged())
    st.place("g")
    ims = []
    d = Path(tempfile.mkdtemp())
    for i, t in enumerate(items):
        n, e = t.split("=", 1)
        m = eval(e, E)
        q = {"o": m}
        shade.place(q, [("o", np.zeros(3), 0., 1.)], low=.45)
        lo, hi = m.bounds()
        c, r = (lo+hi)/2, np.linalg.norm(hi-lo)
        z = -min(lo[2], 0) if not n.startswith("in:") and lo[2] < -.9 else 0
        x = i*60.
        st.piece(f"p{i}", m.merged())
        st.place(f"p{i}", (x, 0, z))
        if n.startswith("in:"):
            L = st.b.data.lights.new("l", "POINT")
            L.energy, L.color = 260, (1, .75, .5)
            o = st.b.data.objects.new("l", L)
            o.location = (x+.3, c[1], 2.6)
            st.s.collection.objects.link(o)
            eye, aim, lens = (x+hi[0]*.45, lo[1]*.55+hi[1]*.45, 1.7), (x-hi[0]*.7, hi[1]*.8, 1.6), 16
        else:
            eye, aim, lens = (x+c[0]+r*.62, c[1]-r*1.35, c[2]+z+r*.32), (x+c[0], c[1], c[2]+z), 40
        st.shoot(d/f"{i}.jpg", eye, aim, lens, (400, 340), 14, .5)
        im = Image.open(d/f"{i}.jpg")
        ImageDraw.Draw(im).text((6, 4), n, fill=(255, 255, 0))
        ims.append(im)
    k = min(5, len(ims))
    w = Image.new("RGB", (400*k, 340*((len(ims)-1)//k+1)))
    for i, im in enumerate(ims):
        w.paste(im, (i % k*400, i//k*340))
    w.save(out, quality=88)


if __name__ == "__main__":
    main(*sys.argv[1:])
