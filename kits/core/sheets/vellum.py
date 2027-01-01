"""Small skins that hang to dry or to be seen: written on, drawn on and painted, each with its own torn and curled edge, six on one sheet.

    from sheets import vellum
    colour, height, shine, metres, cut = vellum.vellum(vellum.Vellum())          # a cut-out sheet: draw it from both sides
    u0, v0, u1, v1 = vellum.cell(3)                                              # where a skin lies, v from the top; a cell is as wide as it is high

Cells 0 to 2 are written, 3 to 5 painted with a beast or a boat in the people's colours. The skin itself is sheets/hide.py's, so its veins and thick places run under the ink, and the ink has sunk or flaked with them.
Lay a cell on a bent grid of the piece (six by eight is enough): the outline is the sheet's, and no edge is cut from triangles. Yours to set: the skin, the inks, the paints, the figures, how worn.
"""
import math
from dataclasses import dataclass
import numpy as np
from PIL import Image, ImageDraw
from . import hide as _hide
from .field import blur, develop, ease, mix, noise
from .masonry import lin


@dataclass(frozen=True)
class Vellum:
    skin: tuple = (206, 176, 128)
    dark: tuple = (120, 80, 46)
    ink: tuple = (46, 32, 24)
    paints: tuple = ((166, 54, 38), (38, 104, 108), (206, 146, 54), (84, 58, 104))
    figures: tuple = ('fish', 'boat', 'heron')
    worn: float = .5                    # how much of the ink and the paint has gone
    seed: int = 1


def cell(i): return (i % 3)/3, (i//3)/2, (i % 3+1)/3, (i//3+1)/2


def _outline(g, w, h):
    """A skin trimmed by hand: straight runs, ears where it was pegged, a tear or two. Points in dots."""
    A = np.linspace(0, math.tau, 721)[:-1]; c, s = np.cos(A), np.sin(A)
    r = 1/(np.abs(c)**6+np.abs(s)**6)**(1/6)*.43
    for a in (math.pi/4, 3*math.pi/4, -math.pi/4, -3*math.pi/4): r += g.uniform(.0, .045)*np.exp(-(np.angle(np.exp(1j*(A-a-g.normal(0, .08))))/.13)**2)
    for _ in range(5): r -= g.uniform(.015, .05)*np.exp(-(np.angle(np.exp(1j*(A-g.uniform(0, math.tau))))/g.uniform(.05, .22))**2)
    for k in (5, 11, 23, 47): r += .016*(5/k)**.75*np.sin(k*A+g.uniform(0, math.tau))
    return np.stack([w*(.5+np.minimum(r, .487)*c), h*(.5+np.minimum(r, .487)*s)], 1)


def _written(g, w, h, k=2):
    im = Image.new('L', (w*k, h*k), 0); d = ImageDraw.Draw(im); y = h*k*.17
    while y < h*k*g.uniform(.72, .86):
        x, x1 = w*k*(.15+.03*g.random()), w*k*g.uniform(.62, .85)
        while x < x1:
            l = h*k*.0155; kind = int(g.integers(6)); t = np.linspace(0, 1, 9); a = l*g.uniform(.8, 1.5)
            q = {0: (t*a, -l*np.sin(t*math.pi)), 1: (t*a, l*(.9-1.8*t)), 2: (a*.5*(1+np.cos(t*5)), -l*.8*np.sin(t*5)), 3: (0*t, l*(.9-2.3*t)), 4: (t*a, l*.7*np.sin(t*7)), 5: (a*t, -l*.9*np.abs(2*t-1))}[kind]
            d.line([(x+a_, y+b_+g.normal(0, l*.06)) for a_, b_ in zip(*q)], fill=int(g.uniform(170, 255)), width=max(2, round(l*.30)), joint='curve')
            if g.random() < .18: d.ellipse([x+a*.4, y-l*1.8, x+a*.4+l*.42, y-l*1.4], fill=230)
            x += a+l*g.uniform(.45, .8)+(l*1.6 if g.random() < .22 else 0)
        y += h*k*.052
    return np.asarray(im.resize((w, h), Image.LANCZOS), 'f4')/255


def vellum(look=Vellum(), n=2048):
    """(colour, height, shine, metres, cut-out)."""
    c, h, thick, v = _hide._skin(_hide.Hide(base=look.skin, dark=look.dark, smoke=.35, veins=.6, seed=look.seed+40), n, (n, n)); cut = np.zeros((n, n), 'f4'); dist = np.zeros((n, n), 'f4')
    wear = ease(noise(look.seed+1, 12, 300, .8, shape=(n, n)), 1.7-2.2*look.worn, 3.-1.4*look.worn); blot = ease(noise(look.seed+2, 2, 24, 1.3, shape=(n, n)), .6, 2.2)
    for i in range(6):
        g = np.random.default_rng([look.seed, i, 5]); u0, v0, u1, v1 = cell(i); x0, x1, y0, y1 = round(u0*n), round(u1*n), round(v0*n), round(v1*n); w, t = x1-x0, y1-y0; s = (slice(y0, y1), slice(x0, x1))
        q = _outline(g, w*2, t*2); im = Image.new('L', (w*2, t*2), 0); d = ImageDraw.Draw(im); d.polygon([tuple(p) for p in q], fill=255)
        for a in (.16, .84): d.ellipse([w*2*a-5, t*2*.075-5, w*2*a+5, t*2*.075+5], fill=0)
        m = np.asarray(im.resize((w, t), Image.LANCZOS), 'f4')/255; cut[s] = m; near = blur(m, n/90); rim = np.clip(1.7*(1-near), 0, 1); thin = blur(m, n/340)
        tone = lin(look.skin)*0+mix(c[s], lin(look.dark)*.62, (.80*rim**1.3+.35*blot[s]).clip(0, .9)); tone = tone*(1+.55*np.clip(.75-thin, 0, .4)*(thin > .5))[..., None]*g.uniform(.86, 1.08)
        if i < 3: ink = _written(g, w, t); pen = np.broadcast_to(lin(look.ink), tone.shape)
        else:
            f = look.figures[i-3]; ink = np.asarray(Image.fromarray((_hide.figure(f, w, round(w*1.5))*255).astype('u1')).resize((round(w*.78), round(t*.74)), Image.LANCZOS), 'f4')/255; pad = np.zeros((t, w), 'f4'); a, b = (t-ink.shape[0])//2, (w-ink.shape[1])//2; pad[a:a+ink.shape[0], b:b+ink.shape[1]] = ink; ink = pad
            yy = np.mgrid[:t, :w][0]/t; k = len(look.paints); P = [lin(p) for p in look.paints]; split = ease(yy+.06*noise(look.seed+9+i, 2, 9, 1.2, shape=(t, w)), .44, .50)[..., None]; pen = P[(i) % k]*(1-split)+P[(i+1) % k]*split
            edge = np.clip(blur(ink, n/500)-blur(ink, n/130), 0, 1)*2.2; band = np.exp(-((np.abs(yy-.5)-.395)/.010)**2)*(np.abs(np.mgrid[:t, :w][1]/w-.5) < .33); ink = np.maximum(ink, band); pen = mix(pen, lin(look.ink), np.clip(edge+.0, 0, .85))
        ink = ink*(1-.85*wear[s])*(.90+.10*thick[s]); c[s] = mix(tone, pen, .92*ink); h[s] = h[s]+.0016*rim-.0003*ink
    return *develop(c.clip(0, 1), h, np.full((n, n), .18, 'f4'), 1., 'plaster', .5), 1., cut
