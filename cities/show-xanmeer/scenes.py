"""The scenes and their rooms by name: get(name) gives (place, whether it is a room, the hour, its furnished folder)."""
import functools

import lamp
import pit
import reservoir
import street
import temple
from place import HERE

OUT = dict(temple=(temple.outdoors, 'morning'), street=(street.outdoors, 'day'), lamp=(lamp.outdoors, 'dusk'), pit=(pit.outdoors, 'day'), reservoir=(reservoir.outdoors,'day'))
ROOM = dict(GateRoom=reservoir.gate, WellStair=reservoir.well, WaterHall=temple.hall, CarverShop=street.carver, SleepersHouse=street.sleepers, ElderHouse=street.elder, LampRooms=lamp.rooms, QuarryCave=pit.cave, IdolHall=pit.hall)
SPACES = dict(DiversCamp=('temple', temple.camp), BoatStore=('street', street.store), CookRow=('street', street.cooks), LampLanding=('lamp', lamp.landing), QuarryYard=('pit', pit.ledge), **{k: ('street', f) for k, f in street.STRIPS.items()})                                 # an open space that is furnished: its scene
PAIR = {'throat': 'LampRooms/throat-in', 'throat-in': 'CrocodileLight/throat', 'cave': 'QuarryCave/cave-in', 'cave-in': 'IdolPit/cave', 'hall': 'IdolHall/hall-in2', 'hall-in2': 'IdolPit/hall', 'carver': 'CarverShop/carver-in', 'carver-in': 'StairStreet/carver', 'sleepers': 'SleepersHouse/sleepers-in', 'sleepers-in': 'StairStreet/sleepers', 'elder': 'ElderHouse/elder-in', 'elder-in': 'StairStreet/elder', 'temple-top': 'WaterHall/hall-in', 'hall-in': 'DrownedTemple/temple-top'}
PAIR.update({'well':'WellStair/sky','sky':'Reservoir/well','tank':'GateRoom/well-in','well-in':'WellStair/tank'})


def space(name): return SPACES[name][1]()


@functools.lru_cache(None)
def get(name):
    if name in OUT: return OUT[name][0](), None, OUT[name][1], None
    d = HERE/'draft/rooms'/name; return ROOM[name](), name, 'day', d if (d/'furnish.json').exists() else None
