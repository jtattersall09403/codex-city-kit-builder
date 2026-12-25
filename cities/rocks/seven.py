"""The seven countries side by side in one light: no two may be taken for each other.

    python cities/rocks/seven.py      after build.py; writes pictures/seven.jpg
"""
import numpy as np
import hand, kit, scene

PICK = {'banks-mud': ('Bank8x15', 'Stranded', 'SlickSmall'), 'banks-river': ('Bank8x30', 'Boulder25A', 'Boulder12B')}
CLIFF = {'rocks-ridge': ('Run06High', 'Tilted', 'Boulder12B')}


def main():
    P, R, x = {}, [], 0.
    for c in kit.countries.KINDS:
        wall, a, b = PICK.get(c) or CLIFF.get(c) or ('Run06High', 'Boulder25A', 'Boulder12B'); Q = kit.pieces(c, [wall, a, b]); lo, hi = Q[wall].bounds(); w = hi[0] - lo[0]
        for k, at in ((wall, (x - lo[0], 0., 0.)), (a, (x + w * .30, -4.6, -.1)), (b, (x + w * .78, -5.6, -.1))): P[f'{c}.{k}'] = Q[k]; R.append((f'{c}.{k}', at, 0. if k == wall else .7, 1.))
        R.append(('man', (x + w * .56, -6.4, 0.), .4, 1)); x += w + 2.2
    P['man'] = scene.person(); P['g'] = scene.ground(lambda X, Y: .04 * scene._noise(np.stack((X, Y, 0 * X), -1), 3, 6, 2), -150, x + 150, -90, 300, 3., col=lambda X, Y, Z: np.broadcast_to((.22, .28, .09), (*X.shape, 3))); R.append(('g', (0, 0, 0), 0, 1))
    d = x * .92; scene.draw('seven', P, R, [dict(name='seven', eye=(x * .5, -d, 9.), aim=(x * .5, 0., 4.), lens=32, size=(2200, 900), spp=12)], skins=kit.skins()); from PIL import Image
    Image.open(scene.WORK / 'shots/seven.jpg').convert('RGB').save(hand.OUT / 'seven.jpg', quality=86); print(hand.OUT / 'seven.jpg')


if __name__ == '__main__': main()
