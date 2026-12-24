"""The Calvian Waystation: a roofless Imperial road post, two thirds sunk in marsh mud.

    python cities/calvian/ruin.py          # writes draft/refs.jsonl

One low arch between two stretches of broken wall. The pieces are the ruin family's own (kits/blackwood/breach.py,
keep_parts.py), as Gideon exports them, on their 6.4 m grid. Metres in the yard's own frame: its middle at nought,
+Y north, the gate in the south wall. Every piece stands on one buried street level, so the string courses still line
up while the mud drowns the north side and leaves the south and west standing.
"""
import hashlib
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
U = 70.0
MIDDLE = (-86267.0, 194440.0)    # world units, on the shelf west of the draw
STREET = 1810.0                  # the old street's height in the world; the mud now lies 1 to 3.5 m over it
TURN = 0.                        # the old road's bearing: over the rise from Jal-Veesa and on to the north

H = math.pi/2
# piece, x, y, up, turn (from above, against the clock), what it is
SITE = [
    # the south wall, the front a traveller sees: three bays, the gate, one stump
    ("RuinTooth", -12.8, -12.8, 0, 0, "south-west corner bay"),
    ("RuinBreach", -6.4, -12.8, 0, math.pi, "the wall between, fallen low"),
    ("RuinGate", 0, -12.8, 0, 0, "the bay that holds the arch on the west"),
    ("DucalGate", 6.4, -12.8, 0, 0, "the gate arch, still whole"),
    ("RuinFall", 12.8, -12.8, 0, 0, "the last bay on the east, a stump at its end"),
    # the west wall, whole enough to sleep behind
    ("RuinRake", -16, -9.6, 0, -H, "west wall, its south bay"),
    ("RuinScarp", -16, -3.2, 0, -H, "west wall, its middle bay"),
    ("RuinBreach", -16, 3.2, 0, -H, "west wall, the second breach"),
    # the tower at the north-west corner
    ("KeepStub", -16, 10.1, -.35, 0, "the roofless stub tower"),
    # the north wall runs out where the ground went
    ("RuinRake", -9.0, 12.8, 0, math.pi, "north wall"),
    ("RuinFall", -2.6, 12.8, 0, math.pi, "north wall, going down to nothing"),
    # the east wall: one bay stands, the rest lies in the draw
    ("RuinFall", 16, -9.6, 0, H, "east wall, the one bay left"),
    ("RuinBreach", 16.1, -3.2, -.8, H, "east wall, its foot only"),
    # the eagle's plinth stands on the mud, its hollow at the back, away from the gate
    ("*ArgCalPlinth", 3.4, -.6, 1.66, math.pi, "the plinth"),
]


def rows():
    c, s = math.cos(TURN), math.sin(TURN)
    out = []
    for key, x, y, up, a, what in SITE:
        out.append(dict(id="calvian/"+hashlib.sha1(what.encode()).hexdigest()[:16], key=key[1:] if key[0] == "*" else "ARGGid"+key, section="Calvian",
                        pos=[round(MIDDLE[0]+U*(c*x-s*y), 1), round(MIDDLE[1]+U*(s*x+c*y), 1), round(STREET+U*up, 1)],
                        turn=round(-(TURN+a), 6), scale=1, what=what))
    if len({r["id"] for r in out}) != len(out):
        raise SystemExit("two pieces share one description: each says what it is")
    return out


if __name__ == "__main__":
    d = HERE/"draft"
    d.mkdir(exist_ok=True)
    R = rows()
    (d/"refs.jsonl").write_text("".join(json.dumps(r)+"\n" for r in R))
    for name in ("reservations", "interactions", "fires", "lights", "plants", "occlusion"):
        (d/f"{name}.json").write_text("[]\n")       # nothing of these: no door, no lamp, no pot was ever here to keep
    print(len(R), "pieces")
