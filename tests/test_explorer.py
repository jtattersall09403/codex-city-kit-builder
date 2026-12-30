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


def test_chest_lid_faces_out_under_the_hoops():
    k = props.K('dun')
    k.n = 5
    props.chest(k, 0)
    p = np.concatenate([q[0] for q in k.m.merged().values()])
    lid = p[(np.ptp(p[..., 0], axis=1) > .9) & (p[..., 2].mean(axis=1) > .55*.62)]
    assert len(lid) == 14
    normals = np.cross(lid[:, 1]-lid[:, 0], lid[:, 2]-lid[:, 0])
    assert np.all(normals[:, 2] > 0)


def test_cookpot_stays_meet_the_belly():
    class Stand:
        def __init__(self):
            self.tops = []

        def pot(self, centre, profile, iron, sides, **kwargs):
            self.radii, heights = np.array(profile).T
            self.heights = heights + centre[2]
            self.factor = np.cos(np.pi / sides)

        def round(self, path, *args):
            self.tops.append(path[0])

    stand = Stand()
    props.cookpot(stand, 0)
    assert len(stand.tops) == 3
    for x, y, z in stand.tops:
        assert stand.heights[0] < z < stand.heights[-1]
        assert np.hypot(x, y) < stand.factor*np.interp(z, stand.heights, stand.radii)
