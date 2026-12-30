"""python cities/show-xanmeer/scenes_json.py     Writes scenes.json from the scenes' own views."""
import json
import math

import build
import scenes
from place import HERE

ROWS = [
    dict(id='drowned-temple', of='temple', title='A temple with its feet in the water', peoples=['xanmeer-age'], review=True, line='The old Argonians built this temple on dry land and the lake rose round it. A stair leads down from the door into a flooded hall, and a room that its priests shut can be reached by swimming.', radius=42, rooms=['WaterHall'], start=[0., -14.6, 1.5, 0], water=0.,
         stands_for=['sunken-ruin-23-m112', 'sunken-ruin-24-m109', 'sunken-ruin-28-m103', 'sunken-ruin-30-m101', 'ayiin', 'farm-6-m97'], covers=['tier', 'stair', 'ruin', 'house', 'head', 'band', 'hall', 'way', 'flood', 'seal', 'altar', 'niche', 'star', 'dead', 'lamp', 'sunstone', 'bronze', 'pool', 'paving', 'heap', 'green', 'daylight'], first=['from the lake', 'foot of the stair', 'from the camp', "the divers' camp", 'from the door', 'from the west ledge', 'back to the door', 'the star chamber'], names={'WaterHall': 'The hall under the temple'}),
]


def main():
    out = []
    for r in ROWS:
        r = dict(r); s = r.pop('of'); o = build.OFFSET[s]; P = scenes.get(s)[0]; at = lambda p: [round(p[0]+o[0], 2), round(p[1]+o[1], 2), round(p[2], 2)]; a = r['start']; r['start'] = [round(a[0]+o[0], 2), round(a[1]+o[1], 2), *a[2:]]; r['centre'] = [round(v, 2) for v in o]; r['hour'] = scenes.OUT[s][1]
        r['views'] = [dict(name=k, eye=at(e), look=at(t), lens=l) for k, (e, t, l) in P.views.items()]+[dict(name=k, room=q, eye=[round(float(v), 2) for v in e], look=[round(float(v), 2) for v in t], lens=l) for q in r['rooms'] for k, (e, t, l) in scenes.get(q)[0].views.items()]; first = r.pop('first', ()); r['views'].sort(key=lambda v: first.index(v['name']) if v['name'] in first else 99); out.append(r)
    (HERE/'scenes.json').write_text(json.dumps(dict(kit='xanmeer', scenes=out), indent=1, ensure_ascii=False)+'\n')


if __name__ == '__main__': main()
