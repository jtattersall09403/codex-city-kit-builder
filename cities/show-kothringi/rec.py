"""python cities/show-kothringi/rec.py [SCENE ...]     Builds the scenes, writes their rooms and spaces, says every fault of the furnishing. One process a space, so it takes under a minute."""
import sys
from concurrent.futures import ProcessPoolExecutor

import scenes


def one(q):
    import contextlib
    import io
    scene, name = q
    s, = scenes.build([scene])
    o = io.StringIO()
    with contextlib.redirect_stdout(o):
        {**s.rooms, **s.spaces}[name].write()
    return o.getvalue()


def names(scene):
    import site_
    s, = scenes.build([scene])
    return scene, [*s.rooms, *s.spaces], len(s.refs), sum(site_.PIECES[r["key"]].count for r in s.refs)


if __name__ == "__main__":
    want = [a for a in sys.argv[1:] if ":" not in a] or ([] if len(sys.argv) > 1 else scenes.NAMES)
    with ProcessPoolExecutor(4) as ex:
        todo = [tuple(a.split(":")) for a in sys.argv[1:] if ":" in a]
        for scene, rooms, n, t in ex.map(names, want):
            print("##", scene, n, "placed", t, "triangles outside")
            todo += [(scene, r) for r in rooms]
        for r in ex.map(one, todo):
            print(r.rstrip())
