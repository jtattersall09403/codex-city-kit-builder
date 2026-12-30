"""python cities/teel-fen/room_scene.py     What room_look.py draws: the room of hands with its shade in the corners. Paint the sheets first."""
import json
import pickle

import numpy as np

import room
from stock import HERE, LOOKS
from lite import shade


def shaded(P):
    shade.place(P, [(k, np.zeros(3), 0., 1., k) for k in P], low=.38, reach=1.5)
    return P


if __name__ == "__main__":
    maps = HERE/"draft"/"maps"
    P = shaded(room.pieces())
    R = json.loads((HERE/"draft"/"rooms"/"RoomOfHands"/"room.json").read_text())
    raw = lambda a: (np.asarray(a, "f4").tobytes(), tuple(int(v) for v in np.shape(a)))
    used = {m for p in P.values() for m in p.parts}
    (maps/"room.pkl").write_bytes(pickle.dumps(dict(pieces={k: {q: [raw(a) for a in v] for q, v in m.merged().items()} for k, m in P.items()}, maps=str(maps),
        skins={k: (1, (.5, .45, .38), LOOKS[k]["gloss"], LOOKS[k]["spec"]) for k in used}, views=R["views"], lights=R["lights"], line=R["routes"]["way"])))
