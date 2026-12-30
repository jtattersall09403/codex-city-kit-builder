"""Update the frontier room lists from the same callable groups the houses use."""
import json
from pathlib import Path

import ground
from halls import Place
import underroad_ay as home

HABITS = {
    "common": "Warm the seats with the hearth. The table leaves a way from the door past the fire.",
    "kitchen": "Keep the mortar and working board in window light. Use sealed jars for flour and spices.",
    "store": "Keep beer and chips against the pier. Leave room for the cellar stair.",
    "family": "Sleep above the flood. Keep a cradle by the parents and a locked chest on the dry floor.",
    "landing": "Wait for a bed on a street bench. Ask to see what the creek gave up.",
    "lodgers": "Give travellers two free beds and water to share, apart from the household.",
    "cellar": "Store butter in the old press. Keep the beer cool and the saltrice above the floor.",
}


def profile(room):
    h=home.furnish(Place("frontier"),room,0,0)
    return dict(assembly="underroad_ay.furnish",habit=HABITS[room],
                count=len(h.things)+len(h.furn),
                pieces=[t["key"] for t in h.things]+[t["piece"] for t in h.furn],
                dress=[dict(place=t["put"],items=t["items"],amount=t["amount"],goods=t["goods"])
                       for t in h.loose])


if __name__ == "__main__":
    file=Path(home.__file__).with_name("furnish.json")
    data=json.loads(file.read_text())
    rooms=data["people"]["gideon-frontier"]["rooms"]
    rooms.update({name:profile(name) for name in HABITS})
    file.write_text(json.dumps(data,indent=2,ensure_ascii=False)+"\n")
