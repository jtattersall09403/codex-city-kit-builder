"""The explorer's packer on things made up here: goods never overlap, props take their measured size, doors join both ways."""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'viewer/explorer'))
import goods, pack, props
from shapely.geometry import box


def laid(space, shop): return [(M@np.c_[s['P'], np.ones(len(s['P']))].T).T[:, :3] for _, S, M in space.parts for s in S]


def test_goods_lie_on_the_top_and_clear_of_each_other():
    shop = props.Shop('imp'); space = pack.Space('x'); ids = [i for i, h in shop.held.items() if max(h['size']) < .4][:6]; n = goods.spread(shop, space, np.eye(4), [(box(-.8, -.4, .8, .4), .9, None)], [(i, None) for i in ids], .5, 4)
    assert n >= 5; by = [np.concatenate([(M@np.c_[s['P'], np.ones(len(s['P']))].T).T[:, :3] for s in S]) for _, S, M in space.parts]
    for P in by: assert abs(P[:, 2].min()-.9) < .02 and np.abs(P[:, 0]).max() < .81 and np.abs(P[:, 1]).max() < .41
    from shapely import MultiPoint
    H = [MultiPoint(P[:, :2]).convex_hull for P in by]; assert all(a.intersection(b).area < 1e-4 for i, a in enumerate(H) for b in H[:i])


def test_a_prop_fills_the_box_of_the_piece_it_stands_for():
    shop = props.Shop('imp')
    for w in ('store barrel', 'crate', 'bench'): k, M = shop.piece(w); lo, hi = props.box([dict(P=s['P']@M[:3, :3].T+M[:3, 3]) for s in shop.made[k]]); assert np.allclose(hi-lo, shop.table[w]['size'], atol=.01)


def test_doors_join_by_partner_both_ways():
    class C: doors = [dict(slot='a', partner='a/in', pos=[0, 0, 0], turn=0.)]; wrong = []
    W, R = pack.Space('world'), pack.Space('Hut'); R.extra.update(doors=[], title='The hut'); R.rec = dict(doors=[dict(slot='a/in', position=[0, 0, 0, 0], arrival=[0, 1, 0, 0])]); pack.join(C, W, {'Hut': R}, lambda p: list(p), lambda p, m=1.: True, dict(id='s', title='Outside'))
    assert W.extra['doors'][0]['to'] == 'Hut' and R.extra['doors'][0]['to'] == 'world' and W.extra['doors'][0]['arrive'][1] < 0 and not C.wrong


def test_a_scene_in_its_own_metres_is_moved_to_the_citys():
    S = dict(centre=[0, 4], start=[1, 2, 3, 90], views=[dict(eye=[0, 0, 1], look=[0, 1, 1]), dict(room='R', eye=[0, 0, 1], look=[0, 1, 1])]); q = pack.moved(dict(S, at=[180, 0]))
    assert q['centre'] == [180, 4] and q['start'] == [181, 2, 3, 90] and q['views'][0]['eye'] == [180, 0, 1] and q['views'][1]['eye'] == [0, 0, 1] and pack.moved(S) is S


def test_unlit_vault_has_only_the_visitors_light(tmp_path, monkeypatch):
    import json
    from types import SimpleNamespace
    room = tmp_path/'rooms'/'cave'
    room.mkdir(parents=True)
    order = dict(refs=[dict(mesh="wall", position=[70, 140, 210])],
                 visitor_light=True, ref_units_per_metre=70, water=-1., dive=True)
    city = SimpleNamespace(draft=tmp_path, wrong=[], solid=lambda key: [],
                           shapes=lambda key: [dict(P=np.eye(3))])
    monkeypatch.setattr(pack, 'furnish', lambda *args: 0)
    for lights in ([], [dict(kind="glow", at=[1, 2, 3])]):
        (room/'room.json').write_text(json.dumps(dict(order, lights=lights)))
        cave, _ = pack.room(city, None, 'cave', {})
        assert bool(cave.extra.get("visitorLight")) != bool(lights)
        assert len(cave.lights) == len(lights)
        assert cave.extra["dive"] and cave.extra["water"][0]["z"] == -1.
        assert np.allclose(cave.parts[0][2][:3, 3], (1., 2., 3.))
