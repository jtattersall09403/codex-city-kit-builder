"""The loose and bedded stone of the river bluff, for any kit to take (`thornmoth-rocks` in kits/register.json). Shared code only: put `kits/core` on the path."""
from functools import lru_cache


@lru_cache(1)
def stones():
    """Fallen stone of the bluff, by the shared sculptor: a split block, a slab, a boulder, a heap."""
    from lite.rock import carve
    B = dict(worn=.10, rough=.07, moss=.5, sides=10); K = {}
    K['Block'] = carve(411, [((0, 0, .5), (1.35, 1.0, .95))], 150, beds=(.62, .16, (.12, -.1)), depth=.5, grid=52, **B); K['Slab'] = carve(422, [((0, 0, .25), (1.7, 1.15, .55)), ((1.1, .5, .1), (.9, .8, .5))], 112, beds=(.40, .16, (-.18, .1)), depth=.45, grid=52, **B)
    K['Outcrop'] = carve(455, [((0, 0, .45), (3.3, 1.9, 1.7)), ((1.5, .5, .15), (1.9, 1.5, 1.2)), ((-1.5, -.35, .05), (1.7, 1.4, 1.0)), ((.4, -.9, -.1), (1.5, 1.0, .8))], 250, beds=(.46, .16, (.12, -.08)), depth=.5, grid=72, **B); K['Ledge'] = carve(466, [((0, 0, .3), (2.5, 1.5, 1.2)), ((-1.1, .4, .05), (1.4, 1.2, .8))], 156, beds=(.38, .16, (-.1, .1)), depth=.45, grid=64, **B)
    K['Marker'] = carve(477, [((0, 0, .55), (.52, .44, 1.5)), ((.06, 0, 1.15), (.34, .36, .55))], 130, depth=.22, grid=54, worn=.14, rough=.05, moss=.5, sides=9); K['Boulder'] = carve(433, [((0, 0, .35), (.95, .8, .75))], 84, depth=.4, grid=44, worn=.24, rough=.06, moss=.55, sides=11); K['Heap'] = carve(444, [((0, 0, .15), (.62, .5, .42)), ((.8, .3, .05), (.42, .38, .3)), ((.2, -.7, 0), (.36, .4, .28)), ((-.7, -.35, 0), (.3, .3, .24))], 62, depth=.25, grid=60, worn=.2, rough=.05, moss=.4, sides=10)
    import numpy as np; from lite.collide import follow
    for m in K.values(): m.hulls = follow(np.concatenate([np.asarray(v[0]).reshape(-1, 3, 3) for v in m.merged().values()]), most=14)          # one block over a broken stone is a floor nobody sees
    return {'Fallen'+k: m for k, m in K.items()}
