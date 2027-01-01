# Models over their size, a scene to a process: python cities/show-kothringi/bench/limits.py
import sys; sys.path[:0]=['cities/show-kothringi']
from concurrent.futures import ProcessPoolExecutor


def one(n):
    import scenes, site_
    scenes.build([n])
    return n, sum(m.count for m in site_.PIECES.values()), [(k, m.count, bool(site_.META[k].get('big'))) for k, m in site_.PIECES.items() if m.count > (40000 if site_.META[k].get('big') else 6000)]


if __name__ == '__main__':
    import scenes
    with ProcessPoolExecutor(4) as ex:
        for n, t, q in ex.map(one, scenes.NAMES): print('##', n, t); [print('  ', *r) for r in q]
