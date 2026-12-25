"""Where people sleep, work and wait in the mine and the three rooms, in each room's own metres. The records in spaces.py and the spots both read it."""
import math

import mine

H = math.pi/2
LOFT = 2.42
# id: (room, kind, (x, y, z), turn, why). A turn is the way one faces: 0 looks along +y
ROWS = dict([
    ("overseer.bed", ("Hut", "bed", (1.25, -1.20, 0.), 0., "he sleeps here with the key on its hook: a player picks the shed's lock meanwhile")),
    ("hands.bed-1", ("PanHouse", "bed", (-8.42, -1.10, LOFT), -H, "a hired hand's, in the loft end")),
    ("hands.bed-2", ("PanHouse", "bed", (-8.42, 1.62, LOFT), -H, "a hired hand's, in the loft end")),
    *[(f"digger.{i+1}", ("Shed", "bed", (x, 1.36, .09), H, "a digger's mat")) for i, x in enumerate((-3.45, -2.05, -.65, .75, 2.15, 3.45))],
    ("crab.lair", ("Mine", "beast", (-32., 5.3, .42), 2.2, "the giant mudcrab lies here")),
    ("bones.father", ("Mine", "thing", (-34.7, 7.1, .55), 0., "at the lair's edge: a sack of bones")),
    ("gallery.door", ("Mine", "door", (*mine.DOOR[:2], .40), mine.DOOR[2]-H, "the walled gallery's own door, locked")),
    ("gallery.floor", ("Mine", "area", (-21., .4, .38), H, "clear, 8 by 8 metres: the dead get up here")),
    ("gallery.chest", ("Mine", "container", (-16.35, -.90, .38), H, "the sealed chest, at the gallery's end")),
    ("satchel", ("Mine", "container", (-17.3, 3.2, .40), 2.4, "a dead man's satchel, by the sixth of the nine")),
    ("works.3", ("PanHouse", "work", (1.8, -1.35, 0.), 0., "stirs a boiling pan")),
    ("works.4", ("PanHouse", "work", (-4.35, -1.35, 0.), 0., "scrapes a boiling pan")),
    ("works.5", ("Mine", "work", (-4.0, -2.2, .52), -1.1, "fills buckets on the landing under the shaft")),
    ("works.6", ("Mine", "work", (-16.5, 21.5, .56), -.3, "cuts salt at the working face"))])


def spots():
    """(id, kind, point, a point it looks at, why, room)."""
    return [(k, kind, p, (p[0]-math.sin(a), p[1]+math.cos(a)), why, f"rooms/{room}") for k, (room, kind, p, a, why) in ROWS.items()]


def of(room):
    return [dict(id=k, kind=kind, at=[round(float(v), 3) for v in p], turn=round(a, 4), **{"for": why}) for k, (r, kind, p, a, why) in ROWS.items() if r == room]
