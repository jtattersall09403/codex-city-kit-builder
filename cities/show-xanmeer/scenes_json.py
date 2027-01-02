"""python cities/show-xanmeer/scenes_json.py     Writes scenes.json from the scenes' own views."""
import json
import math

import build
import scenes
from place import HERE

ROWS = [
    dict(id='drowned-temple', of='temple', title='A temple with its feet in the water', peoples=['xanmeer-age'], review=True, line='The old Argonians built this temple on dry land and the lake rose round it. A stair leads down from the door into a flooded hall, and a room that its priests shut can be reached by swimming.', radius=42, rooms=['WaterHall'], start=[0., -14.6, 1.5, 0], water=0.,
         stands_for=['sunken-ruin-23-m112', 'sunken-ruin-24-m109', 'sunken-ruin-28-m103', 'sunken-ruin-30-m101', 'ayiin', 'farm-6-m97'], covers=['tier', 'stair', 'ruin', 'house', 'head', 'band', 'hall', 'way', 'flood', 'seal', 'altar', 'niche', 'star', 'dead', 'lamp', 'sunstone', 'bronze', 'pool', 'paving', 'heap', 'green', 'daylight'], first=['from the lake', 'foot of the stair', 'from the camp', "the divers' camp", 'from the door', 'from the west ledge', 'back to the door', 'the star chamber'], names={'WaterHall': 'The hall under the temple'}),
    dict(id='stair-street', of='street', title='A street of stairs behind falling water', peoples=['stone-sleepers'], review=True, line='Quarry families who never gave up stone live here on the steps of a hill. Each roof is the street of the row above, and one spring falls past every door. A visitor finds a carver to buy from, a bed beside the water and an elder who trades old jade.', radius=46, rooms=['CarverShop', 'SleepersHouse', 'ElderHouse'], start=[1.8, -14.6, 1.25, 330], water=0.,
         stands_for=['tselan', 'ayiin', 'oxayo', 'soulrest', 'mine-16-m69'], covers=['tier', 'stair', 'house', 'band', 'niche', 'altar', 'lamp', 'bronze', 'water', 'home', 'paving', 'quay', 'green', 'jars', 'sleeper', 'head', 'heap'], first=['from across the river', 'from the river', 'under the fall', 'along the quay', 'the middle street', "in the carver's shop", "in the sleepers' house", "in the elder's house"], names={'CarverShop': "The carver's shop", 'SleepersHouse': "The sleepers' house", 'ElderHouse': "The elder's house"}),
    dict(id='crocodile-light', of='lamp', title="A drowned town's lamp in a crocodile's jaws", peoples=['xanmeer-age'], review=True, line='A stone head stands above the open sea with a lamp on its tongue. Smugglers live in the square rooms down its throat, one under another, and a shaft falls through all of them.', radius=40, rooms=['LampRooms'], start=[0., -10.6, 1.35, 0], water=0., first=['before the jaws', 'from the open sea', 'on the tongue', 'out through the teeth', 'down the throat', 'the crew room', 'the oil store', 'up the shaft'],
         stands_for=['sunken-ruin-31-m110', 'sunken-ruin-24-m109', 'sunken-ruin-30-m108', 'hixinoag', 'sunken-ruin-27-m111'], covers=['stair', 'ruin', 'gate', 'head', 'band', 'room', 'way', 'shaft', 'niche', 'lamp', 'bar', 'paving', 'drum', 'heap', 'jars'], names={'LampRooms': 'The rooms under the light'}),
    dict(id='idol-pit', of='pit', title='A quarry where the old gods were buried', peoples=['xanmeer-age'], review=False, line='The old Argonians cut this pit to bury their gods in, and five of the figures still lean over its edge. A quarry family lives on one ledge. Under the floor is a hall heaped with the gods that were thrown down.', radius=44, rooms=['QuarryCave', 'IdolHall'], start=[-8.4, -12.9, .2, 20], water=-60., first=['from the south lip', 'under the gods', 'from the yard', 'the thrown god', 'in the cave', 'from the hall door', 'over the fallen', 'the largest god'],
         stands_for=['quarry-m14-m107', 'mine-16-m69', 'farm-6-m97', 'bucalos', 'tselan', 'oxayo'], covers=['tier', 'stair', 'ruin', 'figure', 'band', 'hall', 'altar', 'niche', 'lamp', 'quarry', 'cave', 'heap', 'green', 'daylight', 'sleeper', 'hollow'], names={'QuarryCave': "The quarry family's cave", 'IdolHall': 'The hall under the pit'}),
    dict(id='reservoir', of='reservoir', title='The measuring gate', peoples=['xanmeer-age'], review=True,
         line='A flight by the mooring reaches the open eye. The well stair turns round a tree in four courses and the sluice has an air well behind it.',
         radius=52, rooms=['WellStair','GateRoom'], start=[-5.45,-32.85,.59,0], water=0.,
         stands_for=['ayiin','sunken-ruin-23-m112'], covers=['tier','stair','gate','way','shaft','flood','band','quay','pool','bronze','daylight'],
         names={'WellStair':'The well stair','GateRoom':'The measuring gate'}),
]


def main():
    out = []
    for r in ROWS:
        r = dict(r); s = r.pop('of'); o = build.OFFSET[s]; P = scenes.get(s)[0]; at = lambda p: [round(p[0]+o[0], 2), round(p[1]+o[1], 2), round(p[2], 2)]; a = r['start']; r['start'] = [round(a[0]+o[0], 2), round(a[1]+o[1], 2), *a[2:]]; r['centre'] = [round(v, 2) for v in o]; r['hour'] = scenes.OUT[s][1]
        r['views'] = [dict(name=k, eye=at(e), look=at(t), lens=l) for k, (e, t, l) in P.views.items()]+[dict(name=k, room=q, eye=[round(float(v), 2) for v in e], look=[round(float(v), 2) for v in t], lens=l) for q in r['rooms'] for k, (e, t, l) in scenes.get(q)[0].views.items()]; first = r.pop('first', ()); r['views'].sort(key=lambda v: first.index(v['name']) if v['name'] in first else 99); out.append(r)
    (HERE/'scenes.json').write_text(json.dumps(dict(kit='xanmeer', scenes=out), indent=1, ensure_ascii=False)+'\n')


if __name__ == '__main__': main()
