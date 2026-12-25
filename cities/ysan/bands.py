"""YsaBand: eight carved bands, half a metre high and 4 m to a repeat, softened by a thousand years of tide. Row 0 is the sheet's top.

    uv = row(k, along, up)       along in metres, up from 0 at a band's foot to 1 at its head

0 stepped spirals, 1 a serpent, 2 waves that curl, 3 eyes between bars, 4 stairs up and down, 5 clawed hands and discs, 6 a plait, 7 scales over beads.
Each is drawn once as a mask, cut into the stone two fingers deep and then worn: high edges rounded, whole reaches rubbed nearly flat.
"""
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/"kits"/"core"))
from sheets.field import N, develop, ease, grain, mix, noise  # noqa: E402

ROWS, TILE = 8, 4.
HIGH = TILE/ROWS


def row(k, along, up):
    """Where on the sheet a point of band k lies; a hair is left at top and foot, so that no neighbour shows."""
    return np.stack(np.broadcast_arrays(np.asarray(along, float)/TILE, 1-(k+1-(.02+.96*np.asarray(up, float)))/ROWS), -1)


def marks():
    """1 where the carver left the stone standing. Drawn at the sheet's own size, a row N/8 high."""
    h = N//ROWS
    I = Image.new("L", (N, N), 0)
    D = ImageDraw.Draw(I)

    def line(P, w, k):       # drawn thrice, so that it closes at the sheet's edge
        for s in (-N, 0, N):
            q = [(x*h+s, (k+y)*h) for x, y in P]
            D.line(q, fill=255, width=int(w*h), joint="curve")
            for x, y in (q[0], q[-1]):
                D.ellipse((x-w*h/2, y-w*h/2, x+w*h/2, y+w*h/2), fill=255)

    def poly(P, k, fill=255):
        for s in (-N, 0, N):
            D.polygon([(x*h+s, (k+y)*h) for x, y in P], fill=fill)

    def disc(x, y, r, k, fill=255):
        for s in (-N, 0, N):
            D.ellipse(((x-r)*h+s, (k+y-r)*h, (x+r)*h+s, (k+y+r)*h), fill=fill)
    for k in range(ROWS):       # the two fillets every band has
        D.rectangle((0, (k+.03)*h, N, (k+.11)*h), fill=255)
        D.rectangle((0, (k+.89)*h, N, (k+.97)*h), fill=255)
    for i in range(4):       # 0
        x = i*2
        poly([(x+.08, .82), (x+.08, .66), (x+.26, .66), (x+.26, .50), (x+.44, .50), (x+.44, .34), (x+.62, .34), (x+.62, .82)], 0)
        P = [(x+.62, .76), (x+1.78, .76), (x+1.78, .24), (x+.98, .24), (x+.98, .56), (x+1.46, .56), (x+1.46, .42), (x+1.24, .42)]
        for a, b in zip(P, P[1:]):
            D.rectangle([v for v in ((min(a[0], b[0])-.05)*h, (min(a[1], b[1])-.05)*h, (max(a[0], b[0])+.05)*h, (max(a[1], b[1])+.05)*h)], fill=255)
    t = np.linspace(0, 8, 400)       # 1
    line([(x, .52+.20*math.sin(math.pi*x)) for x in t], .19, 1)
    for i in range(8):
        disc(i+.5, .72-.44*(i % 2 == 0)+.0, .07, 1)
        line([(i+.5-.18, .5-.02), (i+.5, .5+(-.02 if i % 2 else .02))], .05, 1)
    poly([(6.6, .30), (7.4, .24), (7.75, .44), (7.3, .50), (7.7, .60), (7.2, .74), (6.6, .66)], 1)
    disc(7.05, .42, .06, 1, 0)
    for i in range(6):       # 2
        x = i*8/6
        q = np.linspace(-.5*math.pi, 2.6*math.pi, 40)
        line([(x+.72+(.30-.030*a)*math.cos(a), .50+(.27-.027*a)*math.sin(a)) for a in q], .085, 2)
        line([(x-.62, .80), (x-.2, .79), (x+.25, .78), (x+.72, .80)], .10, 2)
        disc(x+.05, .30, .06, 2)
    for i in range(4):       # 3
        x = i*2+.6
        disc(x, .5, .33, 3)
        disc(x, .5, .25, 3, 0)
        disc(x, .5, .19, 3)
        poly([(x, .33), (x+.05, .5), (x, .67), (x-.05, .5)], 3, 0)
        for j in range(3):
            D.rounded_rectangle(((x+.62+j*.26)*h, 3.2*h, (x+.78+j*.26)*h, 3.8*h), .05*h, fill=255)
    for i in range(8):       # 4
        up = i % 2 == 0
        for j in range(4):
            y0, y1 = .82-.16*j-.16, .82-.16*j
            y0, y1 = (y0, y1) if up else (1-y1, 1-y0)
            D.rectangle(((i+.06+j*.11)*h, (4+y0)*h, (i+.94-j*.11)*h, (4+y1)*h-3), fill=255)
        disc(i+.5, .5 if up else .5, .06, 4, 0)
    for i in range(5):       # 5
        x = i*8/5
        s = 1 if i % 2 else -1
        poly([(x+.28, .5-.10*s), (x+.85, .5-.10*s), (x+.85, .5+.24*s), (x+.28, .5+.24*s)], 5)
        for j in range(3):
            line([(x+.34+j*.22, .5-.08*s), (x+.33+j*.22+.02*j, .5-.25*s)], .13, 5)
        line([(x+.90, .5+.1*s), (x+1.0, .5-.08*s)], .12, 5)
        disc(x+1.34, .5, .20, 5)
        disc(x+1.34, .5, .11, 5, 0)
        disc(x+1.34, .5, .05, 5)
    for s in (0, 1):       # 6
        w = [(x, .5+.23*math.sin(math.pi*x*1.5+s*math.pi)) for x in t]
        line(w, .15, 6)
    for i in range(12):
        disc(i*8/12+1/3, .5, .055, 6)
    for i in range(16):       # 7
        x = i*.5
        poly([(x+.03, .16), (x+.47, .16)]+[(x+.25+.22*math.cos(a), .40+.24*math.sin(a)) for a in np.linspace(0, math.pi, 12)], 7)
        disc(x+.0, .77, .055, 7)
    return np.asarray(I, "f4")/255


def soft(A, r):
    """Blurred over r pixels, running on across the sheet's edges."""
    from scipy.ndimage import gaussian_filter
    return gaussian_filter(A, r, mode="wrap")


def bands(seed=44):
    det, hd = grain("rock_05")
    d2, h2 = grain("rock_08")
    k = ease(noise(seed, 2, 12), -.6, .8)
    det, hd = det*(1-k)+d2*k, hd*(1-k)+h2*k
    y, x = np.mgrid[0:N, 0:N]
    wob = lambda s: (2.6*noise(seed+s, 6, 60)).astype(int)
    A = marks()[(y+wob(1)) % N, (x+wob(2)) % N]       # no line is ruled
    worn = ease(noise(seed+3, 2, 14, 1.3), .1, 1.7)
    cut = soft(A, 3.)*(1-worn)+soft(A, 8.)*worn
    flat = 1-.62*worn
    chip = ease(-noise(seed+5, 14, 70, .8), 1.55, 2.5)
    h = .034*cut*flat+.0050*hd+.0050*noise(seed+4, 2, 14, 1.6)-.016*chip
    c = np.array([.345, .318, .240], "f4")*np.clip(det, .5, 1.5)[..., None]**1.15
    c = c*(.60+.40*np.clip(cut*1.15, 0, 1)*flat+.50*(1-flat)*.8)[..., None]                      # the ground of the carving is full of dirt
    c = mix(c, np.array([.120, .138, .078], "f4"), .6*(1-cut)*ease(noise(seed+6, 2, 18, 1.2), -.4, 1.2))
    c = mix(c, np.array([.45, .425, .34], "f4"), .30*ease(cut-soft(A, 14.), .12, .5))            # rubbed pale along the edges that stand out
    c *= (1-.30*chip)[..., None]
    s = np.clip(.22+.10*ease(noise(seed+11, 2, 16), -.3, 1.4), 0, 1).astype("f4")
    c, h, s = develop(c.clip(0, 1).astype("f4"), h.astype("f4"), s, TILE, "stone", .6)
    return c, h, s, TILE
