"""python cities/show-xanmeer/water.py     Writes docs/identities/xanmeer/water.json: every spot where water falls, runs or stands in the scenes, for the water lane. Metres of the scene or the room."""
import json

from place import ROOT
import scenes

ROWS = [('lamp', None, dict(kind='pool', top=[0., -14., 0.], foot=[0., -14., -6.6], wide=80., deep=6.6, why='the open sea round the drowned town, one level')), ('temple', None, dict(kind='pool', top=[0., -20., 0.], foot=[0., -20., -3.], wide=80., deep=3., why='the lake that rose round the temple, one level with the water in its hall')), ('street', None, dict(kind='pool', top=[0., -20., 0.], foot=[0., -20., -2.], wide=80., deep=2., why='the river before the quay, one level; the last fall lands in it'))]
ID = dict(temple='drowned-temple', street='stair-street', lamp='crocodile-light', pit='idol-pit'); r3 = lambda v: [round(float(x), 2) for x in v]


def main():
    out = [dict(scene=ID[s], room=r, colour='green, clear to about two metres' if s == 'temple' else 'clear, a little green', **q) for s, r, q in ROWS]
    for s in [*scenes.OUT, *scenes.ROOM]:
        P = scenes.get(s)[0]; home = s if s in ID else next(k for k, v in HOME.items() if s in v)
        out += [dict(scene=ID[home], room=None if s in ID else s, colour='green, clear to about two metres' if home == 'temple' else 'clear', **q) for q in P.waters]
    for q in out: q['top'], q['foot'], q['wide'], q['deep'] = r3(q['top']), r3(q['foot']), round(float(q['wide']), 2), round(float(q['deep']), 2)
    (ROOT/'docs/identities/xanmeer/water.json').write_text('[\n'+',\n'.join(' '+json.dumps(q) for q in out)+'\n]\n'); print(len(out), 'spots')


HOME = dict(temple=('WaterHall',), street=('CarverShop', 'SleepersHouse', 'ElderHouse'), lamp=('LampRooms',), pit=('QuarryCave', 'IdolHall'))
if __name__ == '__main__': main()
