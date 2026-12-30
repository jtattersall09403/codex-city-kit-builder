"""The stilt and reed kit: its furnishing set names only what is held, gives rooms that differ, and its snap rule holds."""
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT/"kits/argonian-stilt-reed"), str(ROOT/"kits/core")]


def test_the_set_names_what_is_held_and_differs():
    import room
    import sets
    T = json.loads((ROOT/"kits/core/furnish/table.json").read_text())["pieces"]
    words = set(T) if isinstance(T, dict) else {p["word"] for p in T}
    flat = lambda v: [x for q in v.values() for x in q] if isinstance(v, dict) else v
    for name, g in sets.SET["groups"].items():
        for t in g["things"]:
            assert not set(flat(t["piece"]))-words, (name, t["id"], set(flat(t["piece"]))-words)
        for q in g.get("goods", []):
            for w in set(flat(q["items"])):
                room.item(w)
    for g in sets.SET["groups"]:
        for who in sets.SET["peoples"]:
            assert sets.fresh(g, who) > 20, (g, who)
    import gear
    for p in sets.SET["peoples"].values():
        assert all(hasattr(gear, f) for use in p["makes"].values() for f, _ in use)


def test_two_walks_meet_on_the_grid():
    import frame
    for l in (2.4, 4.8):
        lo, hi = frame.walk(l).bounds()
        assert lo[0] > -.12 and hi[0] < l+.12
    lo, hi = frame.deck(4.8, 4.8).bounds()
    assert np.allclose(hi[:2], 2.4, atol=.09)


def test_a_house_and_its_room_agree():
    import house
    from stock import COAST
    h = house.House(COAST, house.square(4.8, 7.2), [house.Door(0, 2.4), house.Win(1, 2.)])
    a, b = house.outside(h).bounds(), house.inside(h).bounds()
    assert b[1][2] <= a[1][2]+.02 and (np.abs(b[0][:2]) <= np.abs(a[0][:2])+.02).all()
