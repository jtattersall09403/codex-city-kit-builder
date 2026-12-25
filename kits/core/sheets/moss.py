"""Hanging grey moss, eight cut-out locks on one sheet, four across and two down. Laid by lite/cover.py `moss`. From Highwater.

    colour, height, shine, metres, alpha = moss.moss(seed=9)          # LOOKS: cutout=True, two=True, gloss=10, spec=.1
"""
import numpy as np

from .field import N, blur


def moss(seed=9, low=(66, 70, 54), high=(178, 180, 146), dry=(140, 118, 84)):
    """Fine curled threads, thousands to a lock: thick at its root, a few long tails. Tried first: the leaf painter's beard; its blades read as grass."""
    from PIL import Image, ImageDraw
    from scipy import ndimage as ndi
    g = np.random.default_rng(seed)
    col, cut, deep = Image.new("RGB", (N, N), (70, 74, 58)), Image.new("L", (N, N), 0), Image.new("L", (N, N), 0)
    D = [ImageDraw.Draw(i) for i in (col, cut, deep)]
    W, T = N//4, N//2
    low, high, dry = (np.array(c, float) for c in (low, high, dry))
    for cell in range(8):
        x0, y0 = cell % 4*W, cell//4*T
        tails = [(g.uniform(.16, .84), g.uniform(.62, .97), g.uniform(.05, .13)) for _ in range(5)]
        full = g.uniform(.42, .60)
        for z in np.sort(g.random(620)):
            if g.random() < .55:
                m, L, w = tails[g.integers(5)]
                x, L = m+g.normal(0, w), L*g.uniform(.45, 1.)
            else:
                x, L = g.uniform(.05, .95), full*g.uniform(.25, 1.15)
            L *= 1-.6*abs(x-.5)**1.5
            q = np.linspace(0, 1, 34)
            a, b, p1, p2 = g.uniform(.004, .020), g.uniform(.004, .012), g.uniform(0, 6.3), g.uniform(0, 6.3)
            px = x+a*np.sin(q*L*g.uniform(18, 40)+p1)+b*np.sin(q*L*g.uniform(60, 110)+p2)+(np.interp(x, [0, 1], [.05, -.05]))*q
            py = q*L
            py = py+max(0., g.normal(.035, .035))
            on = (px > .02) & (px < .98) & (py < .985)
            pts = [(x0+W*u, y0+T*v) for u, v in zip(px[on], py[on])]
            if len(pts) < 3:
                continue
            c = low+(high-low)*z**1.3
            c = c*.55+dry*.45*(.6+.5*z) if g.random() < .16 else c
            c = tuple(int(v) for v in np.clip(c*g.uniform(.88, 1.12), 0, 255))
            w = int(g.integers(2, 5))
            D[0].line(pts, fill=c, width=w, joint="curve")
            D[1].line(pts, fill=255, width=w, joint="curve")
            D[2].line(pts, fill=int(30+220*z), width=w, joint="curve")
            for k in range(3, len(pts)-1, 4):       # short curls off the thread
                x1, y1 = pts[k]
                s_ = g.choice((-1, 1))
                r = g.uniform(5, 15)
                arc = [(x1+s_*r*np.sin(t), y1+r*.9*(1-np.cos(t))) for t in np.linspace(0, g.uniform(1.2, 2.8), 6)]
                if min(v[0] for v in arc) > x0+4 and max(v[0] for v in arc) < x0+W-4 and max(v[1] for v in arc) < y0+T-4:
                    for d, f in zip(D, (c, 255, int(30+200*z))):
                        d.line(arc, fill=f, width=2)
    al = np.asarray(cut, "f4")/255
    near = ndi.distance_transform_edt(al < .5, return_distances=False, return_indices=True)
    c = np.asarray(col, "f4")[tuple(near)]/255
    c = np.where(c <= .04045, c/12.92, ((c+.055)/1.055)**2.4)
    h = blur(np.asarray(deep, "f4")[tuple(near)]/255, .8)*.006
    return c.astype("f4"), h.astype("f4"), np.full((N, N), .06, "f4"), 2., ndi.gaussian_filter(al, .5)
