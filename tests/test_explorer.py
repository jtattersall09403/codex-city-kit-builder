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


def test_a_book_known_by_its_title_alone_is_drawn():
    shop = props.Shop('imp'); assert shop.loose('Skyrim.esm:02A563')[0].startswith('prop:book') and shop.loose('Skyrim.esm:FFFFFF')[0] is None


def test_a_prop_fills_the_box_of_the_piece_it_stands_for():
    shop = props.Shop('imp')
    for w in ('store barrel', 'crate', 'bench'): k, M = shop.piece(w); lo, hi = props.box([dict(P=s['P']@M[:3, :3].T+M[:3, 3]) for s in shop.made[k]]); assert np.allclose(hi-lo, shop.table[w]['size'], atol=.01)


def test_doors_join_by_partner_both_ways():
    class C: doors = [dict(slot='a', partner='a/in', pos=[0, 0, 0], turn=0.)]; wrong = []
    W, R = pack.Space('world'), pack.Space('Hut'); R.extra.update(doors=[], title='The hut'); R.rec = dict(doors=[dict(slot='a/in', position=[0, 0, 0, 0], arrival=[0, 1, 0, 0])]); pack.join(C, W, {'Hut': R}, lambda p: list(p), lambda p, m=1.: True, dict(id='s', title='Outside'))
    assert W.extra['doors'][0]['to'] == 'Hut' and R.extra['doors'][0]['to'] == 'world' and W.extra['doors'][0]['arrive'][1] < 0 and not C.wrong


def test_one_comes_through_a_door_with_it_behind_him():
    door = lambda **k: pack.clear_of(dict(at=[0, 4.5, 0], arrive=[0, 3.2, 0], **k))['face']
    assert abs(abs(door(face=0.))-np.pi) < 1e-3                                   # a record that gives no turn, before a door to the north
    assert door(face=3.0) == 3.0 and pack.clear_of(dict(at=[0, 0, 0], arrive=[0, .1, 1], face=0.))['face'] == 0.


def test_a_scene_in_its_own_metres_is_moved_to_the_citys():
    S = dict(centre=[0, 4], start=[1, 2, 3, 90], views=[dict(eye=[0, 0, 1], look=[0, 1, 1]), dict(room='R', eye=[0, 0, 1], look=[0, 1, 1])]); q = pack.moved(dict(S, at=[180, 0]))
    assert q['centre'] == [180, 4] and q['start'] == [181, 2, 3, 90] and q['views'][0]['eye'] == [180, 0, 1] and q['views'][1]['eye'] == [0, 0, 1] and pack.moved(S) is S


def test_a_rooms_rows_are_read_in_metres_or_in_the_games_units():
    b = dict(lo=[-5, -5, 0], hi=[5, 5, 4]); m = [[4, 4, 1], [-4, 2, 0]]
    assert pack.unit(dict(bounds=b, refs=[dict(position=p) for p in m])) == 1 and pack.unit(dict(bounds=b, refs=[dict(position=[v*70 for v in p]) for p in m])) == 70 and pack.unit(dict(bounds=b, refs=[dict(position=[0, 0, 0])])) == 1
    assert pack.unit(dict(bounds=b, refs=[dict(position=p) for p in ([0, 24, 0], [0, 12, 7])])) == 1        # pieces that reach well past the bounds, in metres


def test_a_library_gives_its_model_and_what_it_lacks_is_a_plain_block(tmp_path, monkeypatch):
    import json, library
    box_ = library.block((.4, .6, .8))[0]; lo, hi = props.box([box_]); assert np.allclose(hi-lo, (.4, .6, .8)) and lo[2] == 0
    a, b, c = (box_['P'][box_['I'][:, k]] for k in range(3)); assert ((np.cross(b-a, c-a)*box_['N'][box_['I'][:, 0]]).sum(1) > 0).all()
    np.savez(tmp_path/'m.npz', **{f'{k}0': box_[k] for k in ('P', 'UV', 'N', 'C', 'I')}); (tmp_path/'index.json').write_text(json.dumps(dict(pieces={'crate': 'm'}, items={}, sheets={}, models={'m': dict(file='m.npz', lo=[-.2, -.3, 0], hi=[.2, .3, .8], shapes=[dict(sheet='held\\m')])})))
    monkeypatch.setenv('EXPLORER_LIBRARY', str(tmp_path)); shop = props.Shop('imp'); k, M = shop.piece('crate'); assert k == 'held:m' and np.allclose(M, np.eye(4)) and shop.made[k][0]['sheet'] == 'held\\m'
    k, _ = shop.piece('bench'); lo, hi = props.box(shop.made[k]); assert shop.made[k][0]['sheet'] == 'explorer\\plain' and np.allclose(hi-lo, shop.table['bench']['size'], atol=.02)
    assert sum(shop.real.values()) == 1 and sum(shop.plain.values()) == 1
