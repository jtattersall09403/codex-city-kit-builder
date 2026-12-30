"""Stains, prints and patches that lie on a wall or a floor: hands, splashes, runs, moss, soot, a fresh patch of plaster, a dried crust, a wet slick.

    c, h, s, metres, alpha = stains()                     # cells(name) says where each lies in the sheet
    u0, v0, u1, v1 = cells()['hands-red']                 # v up
"""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from . import field, plaster

KINDS = 'hands', 'splash', 'run', 'moss', 'soot', 'patch', 'dry', 'slick'
CELLS = 'hands-red', 'hands-white', 'hands-blue', 'splash-red', 'splash-blue', 'splash-yellow', 'run-red', 'run-blue', 'moss', 'moss-2', 'soot', 'patch', 'dry', 'slick', 'run-dark', 'run-white'
COLOURS = {'red': (118, 48, 38), 'blue': (62, 74, 92), 'yellow': (172, 130, 60), 'white': (206, 192, 164), 'dark': (54, 42, 36), 'moss': (62, 66, 36), 'moss-2': (78, 78, 46), 'soot': (30, 25, 23), 'patch': (172, 112, 86), 'dry': (150, 112, 82), 'slick': (112, 46, 32)}


def cells(names=CELLS): return {k: ((i % 4)/4+.004, 1-(i//4+1)/4+.004, (i % 4+1)/4-.004, 1-(i//4)/4-.004) for i, k in enumerate(names)}


def stains(cells=CELLS, colours=COLOURS, n=1024):
    """Sixteen stains and prints on nothing, four rows of four: (colour, relief, shine, metres, alpha). n: 2048 or a half of it, and a half of that. cells: their names in order, any of KINDS with a colour after a dash.
    A cell is laid on a wall as a copy of the wall's own triangles, a hair over it (lite/clay.py, Clay.mark), so that it bends with it."""
    g = np.random.default_rng(97); N = 2048; q = N//4; A = Image.new('L', (N, N), 0); D = ImageDraw.Draw(A); C = np.zeros((N, N, 3), 'f4'); f = lambda k, a, b, e=1.: field.noise(k, a, b, e, shape=(N, N)); rag = f(98, 8, 60)+.6*f(99, 60, 400, .5); alpha = np.zeros((N, N), 'f4')
    col = {**COLOURS, **colours}
    def hand(cx, cy, s, a0):
        D.ellipse([cx-s*.42, cy-s*.40, cx+s*.42, cy+s*.48], fill=255)
        for a, L in ((-.62, 1.15), (-.20, 1.42), (.20, 1.40), (.95, 1.02)): e = cx+s*L*np.sin(a+a0), cy-s*L*np.cos(a+a0); D.line([(cx+s*.2*np.sin(a+a0), cy-s*.2*np.cos(a+a0)), e], fill=255, width=int(s*.24)); r = s*.12; D.ellipse([e[0]-r, e[1]-r, e[0]+r, e[1]+r], fill=255)
    for i, k in enumerate(cells):
        x0, y0 = (i % 4)*q, (i//4)*q; kind, _, c = k.partition('-'); C[y0:y0+q, x0:x0+q] = plaster.lin(col.get(k, col.get(c, col.get(kind))))
        if kind == 'hands': [hand(x0+q*u+g.normal()*9, y0+q*v+g.normal()*9, 48*g.uniform(.85, 1.1), g.uniform(-.3, .3)) for u, v in ((.2, .32), (.55, .26), (.84, .36), (.3, .76), (.7, .78))]
        if kind == 'splash':
            for _ in range(46): r = abs(g.normal())*q*.17; a = g.uniform(0, 6.3); s = q*.085*np.exp(-r/(q*.16))*g.uniform(.4, 1.4)+3; cx, cy = x0+q*.5+r*np.cos(a), y0+q*.36+r*.8*np.sin(a); D.ellipse([cx-s, cy-s, cx+s, cy+s], fill=255)
            for _ in range(9): cx = x0+q*.5+g.normal()*q*.12; L = g.uniform(.15, .55)*q; D.line([(cx, y0+q*.36), (cx+g.normal()*3, min(y0+q*.36+L, y0+q-14))], fill=255, width=int(g.uniform(4, 13)))
        if kind == 'run':
            for _ in range(15): cx = x0+g.uniform(.10, .90)*q; D.line([(cx, y0+12), (cx+g.normal()*5, y0+q*g.uniform(.25, .95)-14)], fill=255, width=int(g.uniform(6, 22)))
            for _ in range(60): cx, cy, s = x0+g.uniform(.08, .92)*q, y0+18+g.uniform(0, 26), g.uniform(4, 15); D.ellipse([cx-s, cy-s*.6, cx+s, cy+s*.9], fill=255)
    a = np.asarray(A.filter(ImageFilter.GaussianBlur(2.2)), 'f4')/255
    for i, k in enumerate(cells):
        x0, y0 = (i % 4)*q, (i//4)*q; sl = np.s_[y0:y0+q, x0:x0+q]; yy, xx = (np.mgrid[0:q, 0:q]+.5)/q-.5; kind = k.partition('-')[0]; w = rag[sl]
        if kind in ('hands', 'splash', 'run'): alpha[sl] = np.clip(a[sl]*1.3-.16*np.clip(w, -1, 3), 0, 1); continue
        edge = np.maximum(np.abs(xx), np.abs(yy)); round_ = np.hypot(xx, yy); base = dict(moss=.40-round_+.10*w, soot=.40-np.hypot(xx, (yy-.08)*.8)+.06*w, patch=.42-round_*.8-edge*.25+.03*f(100, 3, 9)[sl], dry=.44-round_+.03*w, slick=.43-round_+.05*w)[kind]; alpha[sl] = np.clip(.5+base*9, 0, 1)*(edge < .488)
        if kind == 'dry': cr = np.abs(f(104, 5, 16)[sl]); line = np.exp(-(cr/.09)**2); C[sl] *= (1-.62*line)[..., None]
    C = C*(1+.16*f(101, 6, 60)+.12*f(102, 80, 600, .5))[..., None]; h = .0008*alpha+.0003*f(103, 20, 300, .6); half = lambda X: np.asarray(X, 'f4').reshape(n, N//n, n, N//n, -1).mean((1, 3)).squeeze(); return half(C).clip(0, 1), half(h).astype('f4'), np.full((n, n), .12, 'f4'), 2., half(alpha)
