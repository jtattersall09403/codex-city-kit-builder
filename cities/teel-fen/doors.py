"""python cities/teel-fen/doors.py     Teel-Fen's one door and its partner in the room of hands: a dark gap between two roots, with no leaf. Writes draft/interactions.json. The slot never changes."""
import json

import plan


def doors():
    x, y, _ = plan.GATE
    z = [r for r in plan.seated() if r[0] == "Mouth"][0][4]
    return [dict(id="teel-fen/slump", slot="RoomOfHands", building="teel-fen/slump", kind="entry", key="ARGTeelGap", pos=plan.world(x, y+.30, z), turn=0., middle=plan.world(x, y+.30, z),
                 arrival=plan.world(x, y-1.3, plan.ground(x, y-1.3)), facing=-1.5708, leaf=False, what="the dark between two roots at the foot of the slump", partner="teel-fen/hands/gap")]


if __name__ == "__main__":
    (plan.HERE/"draft"/"interactions.json").write_text(json.dumps(doors(), indent=1)+"\n")
