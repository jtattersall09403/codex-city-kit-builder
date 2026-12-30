"""Does every fire lie on its bed? Rays straight down at its middle and at eight points of its rim, in the room as it is built.
Run: python beds.py [room ...]     Names each fire that hangs over an edge or lies in or over its bed; ends in an error if any does."""
import sys
from multiprocessing import Pool
import numpy as np
import backs, build


def job(k):
    c = build.make(build.layout.cells()[k]); T, own, cut = backs.laid(c); S = backs.faces._scene(T); bad = []
    for f in c.fires:
        if 'width' not in f: continue
        a = np.arange(8)*np.pi/4; p = np.array(f['at'])+np.concatenate([[[0, 0, 0]], np.stack([np.cos(a), np.sin(a), 0*a], 1)*f['width']/2*.97]); d = np.tile([0, 0, -1.], (9, 1)).astype('f4')
        z = p[0, 2]+.14-np.array(S.run((p+[0, 0, .14]).astype('f4'), d, query='DISTANCE')); who = S.run((p+[0, 0, .14]).astype('f4'), d); log = np.array([own[h][1] == 'beam' if h >= 0 else False for h in who])
        off = z-p[0, 2]; rim = off[1:][~log[1:]]
        if (np.abs(rim) > .045).any() or not log[0] and abs(off[0]) > .03: bad.append((f['id'], f['fixture'], f['width'], off.round(2).tolist()))
    return k, bad


if __name__ == '__main__':
    n = 0
    with Pool(4) as p:
        for k, bad in p.imap(job, sys.argv[1:] or list(build.layout.cells())):
            for b in bad: n += 1; print(k, *b)
    print(n, 'fires off their beds'); sys.exit(bool(n))
