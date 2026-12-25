"""The yard's three corners the scavengers sleep in, furnished by relation: the camp in the west wall's lee, the leader's
tower and the lookout's stump. Writes draft/spaces.json and draft/outdoors/<space>/{room,furnish,solids}.json, then works
out every pose (kits/core/furnish/check.py).

    python cities/calvian/yard.py        # after ruin.py; reads draft/heights.json (the ground's height every half metre)
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1]/"kits"/"core")]
from furnish import check  # noqa: E402
from ruin import MIDDLE, SITE, STREET, U  # noqa: E402

I3 = np.eye(3)
D = HERE/"draft"
H = json.loads((D/"heights.json").read_text())      # {"x0","y0","step","z":[[...]]} yard metres, z in world units


def height(x, y):
    i, j = (x-H["x0"])/H["step"], (y-H["y0"])/H["step"]
    return H["z"][round(j)][round(i)]


def pallet(i, who, why, **put):
    return dict(id=i, piece="sleeping pallet", role="bed", put=put, user=who, must=True, why=why)


def goods(i, on, kind, why, owner, amount="few"):
    return dict(id=i, role="goods", put={"on": on}, goods=kind, owner=owner, amount=amount, why=why)


BAND, LEADER, WATCH = "the scavengers", "their leader", "the lookout"
SPACES = {
    "Camp": dict(floor=1934, lo=(-15.4, -5.6), hi=(-2.6, 3.8), arrival=(1.0, -4.2), of=BAND,
                 about="where the band eats and three of them sleep, out of the wind behind the west wall",
                 reserves=[dict(role="hearth", id="fire", position=[-8.6, -1., 0., 0.], extent=[1.5, 1.5, .5], built=True)],
                 things=[
                     pallet("pallet-1", BAND, "the first of the band sleeps against the wall", against="w", **{"in": "zone:A"}, along=.16),
                     pallet("pallet-2", BAND, "the second sleeps beside the breach, away from the smoke", against="w", **{"in": "zone:A"}, along=.54),
                     dict(id="board", piece="saxhleel small table", role="table", put={"at": "seat-1", "side": "right", "gap": .25, "faces": "same"}, user=BAND, why="picked up on the way, and the only table they have"),
                     goods("board-top", "board", "tools", "a hammer and a pair of tongs for prising metal out of the walls", BAND),
                     dict(id="seat-1", piece="bench", role="seat", put={"at": "fire", "side": "left", "gap": .75, "faces": "it"}, user=BAND, why="whoever is awake sits here"),
                     dict(id="seat-2", piece="stool", role="seat", put={"at": "fire", "side": "back", "gap": .8, "faces": "it"}, user=BAND, why="the cook's place"),
                     dict(id="wood", piece="firewood", role="store", put={"at": "fire", "side": "right", "gap": 1.3}, user=BAND, why="split wood kept near the fire and off the wet ground"),
                     dict(id="block", piece="chopping block", role="station", put={"at": "wood", "side": "right", "gap": .7}, user=BAND, why="where the wood is split"),
                     dict(id="barrel", piece="store barrel", role="container", put={"at": "crate-1", "side": "back", "gap": .3}, owner=BAND, contents="food", lock=0, why="the food they share"),
                     goods("barrel-top", "barrel", "kitchen", "a loaf, a cup and a knife", BAND),
                     dict(id="sacks", piece="sack", role="store", put={"at": "block", "side": "back", "gap": .4}, user=BAND, why="scrap metal, sorted, ready to carry off"),
                     dict(id="crate-1", piece="crate", role="store", put={"at": "wood", "side": "back", "gap": .5}, user=BAND, why="scrap metal that has not been sorted"),
                     dict(id="rope", piece="rope coil", role="store", put={"at": "sacks", "side": "back", "gap": .25}, user=BAND, why="for lowering what they prise loose"),
                     dict(id="water", piece="wide jar", role="store", put={"at": "seat-2", "side": "right", "gap": .35}, user=BAND, why="the cook's water, carried up from the draw"),
                     dict(id="frame", piece="hide frame", role="store", put={"at": "fire", "side": "front", "gap": 2.}, user=BAND, why="a hackwing hide, stretched while the meat cooks"),
                 ]),
    "Tower": dict(floor=2006, lo=(-18.6, 7.6), hi=(-13.4, 12.6), arrival=(-14.0, 8.0), of=LEADER,
                  about="the leader sleeps apart, in the stump of the tower",
                  reserves=[dict(role="berth", id="dry", position=[-15.75, 11.3, 0., math.pi], extent=[2.1, .95, 1.], built=False)],
                  things=[
                      pallet("bed", LEADER, "the one dry floor in the ruin, and he keeps it", fills="dry"),
                      dict(id="box", piece="small chest", role="container", put={"at": "bed", "side": "right", "gap": .35}, owner=LEADER, contents="household", lock=1, why="his own things, locked against his own people"),
                      dict(id="stand", piece="small table", role="table", put={"at": "bed", "side": "left", "gap": .3, "faces": "same"}, user=LEADER, why="a table for his lamp"),
                      dict(id="lamp", piece="table candle", role="light", put={"on": "stand"}, user=LEADER, why="he sits up counting"),
                      dict(id="sack", piece="tied sack", role="store", put={"against": "w", "in": "zone:A", "along": .2}, user=LEADER, why="the best of the metal, which he sells himself"),
                      dict(id="crate", piece="crate", role="store", put={"at": "sack", "side": "left", "gap": .15}, user=LEADER, why="what he has taken as his share"),
                      dict(id="count", piece="crate", role="store", put={"against": "w", "in": "zone:A", "along": .5}, user=LEADER, why="iron cramps and lead, packed for the dealer in Stormhold"),
                      dict(id="seat", piece="stool", role="seat", put={"at": "stand", "side": "left", "gap": .2, "faces": "it"}, user=LEADER, why="he counts what each of them has brought in"),
                      dict(id="rug", piece="rush rug", role="dressing", put={"at": "bed", "side": "front", "gap": .1}, user=LEADER, why="something dry to put his feet on"),
                  ]),
    "Lookout": dict(floor=1985, lo=(11.2, -10.4), hi=(15.4, -6.2), arrival=(11.4, -6.4), of=WATCH,
                    about="one of the band watches the gate from the last bay of the east wall",
                    reserves=[dict(role="berth", id="lee", position=[14.55, -8.4, 0., math.pi/2], extent=[2.1, .95, 1.], built=False)],
                    things=[
                        pallet("bed", WATCH, "the lookout's bed, in reach of the gate", fills="lee"),
                        dict(id="box", piece="saxhleel small table", role="table", put={"at": "bed", "side": "left", "gap": .3}, user=WATCH, why="a table at the bed's head"),
                        dict(id="seat", piece="stool", role="seat", put={"at": "bed", "side": "front", "gap": 1.3, "faces": "away", "slide": -1}, user=WATCH, why="where the watch is kept"),
                        dict(id="kit", piece="tied sack", role="store", put={"at": "box", "side": "left", "gap": .15}, user=WATCH, why="packed, in case the band has to run"),
                        dict(id="bolts", piece="crate", role="store", put={"at": "seat", "side": "left", "gap": .3}, user=WATCH, why="crossbow bolts, in reach of the seat"),
                        dict(id="water", piece="wide jar", role="store", put={"at": "kit", "side": "left", "gap": .2}, user=WATCH, why="water for a long watch"),
                        goods("box-top", "box", "kitchen", "a bottle, a cup and a knife to pass the watch with", WATCH),
                    ]),
}


def solids(q, z0):
    out = []
    for x in np.arange(q["lo"][0]-3, q["hi"][0]+3, .5):
        for y in np.arange(q["lo"][1]-3, q["hi"][1]+3, .5):
            out.append(((x, y, (height(x, y)-z0)/U-.05), (.5, .5, .1), I3))
    base = (STREET-z0)/U
    for key, x, y, up, a, what in SITE:
        if key.startswith("Ruin"):
            c, s = round(math.cos(a)), round(math.sin(a))
            out.append(((x, y, base+2.6), (6.4 if c else 1.36, 1.36 if c else 6.4, 5.2), I3))
        elif key == "KeepStub":        # its four walls, the gaps on the yard's side left open
            for dx, dy in ((-1, 0), (0, 1)):         # the two behind the bed
                out.append(((x+dx*3., y+dy*3., base+2.), (1.4 if dx else 7.4, 1.4 if dy else 7.4, 4.), I3))
            for dx, dy in ((1, 0), (0, -1)):
                for s in (-1, 1):
                    c = (x+dx*3.0+(s*2.3 if dy else 0), y+dy*3.0+(s*2.3 if dx else 0), base+2.5)
                    out.append((c, (1.4 if dx else 2.6, 1.4 if dy else 2.6, 5.), I3))
    return out


def main():
    spaces = []
    for name, q in SPACES.items():
        f, z0 = D/"outdoors"/name, q["floor"]
        f.mkdir(parents=True, exist_ok=True)
        ax, ay = q["arrival"]
        way = [ax, ay, round((height(ax, ay)-z0)/U, 3), 0.]
        room = dict(shell=name, title=name, outdoors=True, world=[*MIDDLE, z0], turn=0, operator=q["of"],
                    turns="counter-clockwise seen from above, radians; a turned thing looks along its own +y",
                    arrival=way, doors=[dict(slot="the yard", kind="way in", position=way, arrival=way)], checks={}, views={}, lights=[],
                    reserves=q["reserves"], zones=[dict(zone="A", lo=[*q["lo"], 0.], hi=[*q["hi"], 4.], floor=round((q["hi"][0]-q["lo"][0])*(q["hi"][1]-q["lo"][1]), 1), headroom=4.)],
                    uses=[], serves=[], walls=[], people=[], built=dict(by="Imperial"))
        (f/"room.json").write_text(json.dumps(room, indent=1)+"\n")
        check.write_solids(f/"solids.json", solids(q, z0))
        furnish = dict(room=name, about=q["about"], things=q["things"], left_free=[dict(id="open", at="zone:A", why="the way through and the ground they fight on")])
        (f/"furnish.json").write_text(json.dumps(furnish, indent=1)+"\n")
        w = [[MIDDLE[0]+U*x, MIDDLE[1]+U*y] for x, y in ((q["lo"][0], q["lo"][1]), (q["hi"][0], q["lo"][1]), (q["hi"][0], q["hi"][1]), (q["lo"][0], q["hi"][1]))]
        at = [MIDDLE[0]+U*ax, MIDDLE[1]+U*ay, round(height(ax, ay), 1)]
        mid = [MIDDLE[0]+U*(q["lo"][0]+q["hi"][0])/2+(210 if name == "Camp" else 0), MIDDLE[1]+U*((q["lo"][1]+q["hi"][1])/2+(-1.6 if name == "Camp" else 0)), z0]
        spaces.append(dict(id=name, name=name, use="yard", **{"for": q["about"]}, holder=q["of"], outline=w, ground=z0,
                           ways_in=[dict(at=at, **{"from": "the yard"}, main=True)], ways=[dict(line=[at, mid], wide=1.2, **{"for": "people"})],
                           pitches=[], walls=[], edges=[], cover=[], seams=[], outside=True, serves=[],
                           views=[dict(eye=[*at[:2], at[2]+115], target=[*mid[:2], z0+60])]))
    spots = [("leader", "stand", -15.4, 8.7, math.pi, "the leader, at the tower's gap"),
             ("watch", "stand", 11.6, -9.4, math.pi, "the lookout, facing the gate"), ("draw", "stand", 9.5, 8.6, 0., "the one who watches the way down to the draw")]
    (D/"spots.json").write_text(json.dumps([dict(id="calvian."+i, need="calvian", kind=k, at=[MIDDLE[0]+U*x, MIDDLE[1]+U*y, round(height(x, y), 1)], turn=a, metres=[x, y, round(height(x, y)/U, 3)], **{"for": f})
                                             for i, k, x, y, a, f in spots], indent=1)+"\n")
    (D/"spaces.json").write_text(json.dumps(dict(spaces=spaces), indent=1)+"\n")


if __name__ == "__main__":
    main()
