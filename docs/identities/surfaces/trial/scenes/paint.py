"""The library sheets the small scenes stand on, painted once into work/scratch/scenes: python docs/identities/surfaces/trial/scenes/paint.py"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
sys.path[:0] = [str(ROOT/'kits/core')]
from sheets import embers, fibre, field, metal, strand, weave, wild, wood  # noqa: E402

OUT = ROOT/'work/scratch/scenes'


def coat():
    F = fibre.Fibre(straw=(176, 146, 92)); c, h, s, M, a = fibre.sheet(F, 2048); c, h, s, a = strand.shag(c, h, s, a, F.straw, seed=F.seed, hem=strand.FINE); return c, h, s, M, a


MADE = dict(reedA=coat, fibA=lambda: fibre.sheet(fibre.Fibre(), 2048), woodA=lambda: wood.timber(wood.Wood(), 2048), clothA=weave.weave, emberA=embers.embers, metalA=metal.metal, riverA=wild.river_stone)


def one(k):
    q = MADE[k](); field.save(OUT, k, *q[:4], **({'glow': q[5]} if k == 'emberA' else {'alpha': q[4]} if len(q) > 4 else {})); (OUT/f'{k}_d.png').replace(OUT/f'{k}.png'); return k


if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(2) as p: print(*p.map(one, MADE))
