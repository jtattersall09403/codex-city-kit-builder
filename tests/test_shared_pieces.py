"""The pieces every place needs (kits/core/lite/wares.py, works.py): each builds from any place's own sheets, inside its cost, right side out."""
import json
import math
import sys
from pathlib import Path
import numpy as np
import pytest
ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT/'kits/core'), str(ROOT/'tools')]
pytest.importorskip('shapely')
import shared_proof as proof  # noqa: E402
from lite import craft, fire, rooms, wares, works  # noqa: E402
from sheets import cloth, fibre, goods, metal, wood  # noqa: E402

ALL = [(n, i) for n, made in proof.SUBJECTS.items() for i in range(len(made))]
PLACES = 'gideon thorn tsonac fort-thornmoth highwater ysan coldbrine marshgate'.split()


def made(n, i):
    m = proof.SUBJECTS[n][i](); return m if isinstance(m, tuple) else (m, [])


@pytest.mark.parametrize('n,i', ALL)
def test_each_piece_is_whole_and_inside_its_cost(n, i):
    m, fires = made(n, i); parts = m.merged(); T = np.concatenate([q[0] for q in parts.values()])
    assert all(np.isfinite(q[k]).all() for q in parts.values() for k in range(4))
    assert len(parts) <= 4 and 100 <= m.count <= 3600          # docs/cost.md: a piece is 300 to 1,500, a whole canopy or jetty more, none over 6,000
    if n in ('basket', 'jar', 'sack', 'crate', 'barrel', 'screen', 'ladder', 'cloth', 'mat', 'stairs', 'lantern'): assert m.count <= (1500 if (n, i) != ('screen', 1) else 1700)          # a woven one is cover.wattle
    lo, hi = m.bounds()
    if n in ('basket', 'jar', 'sack', 'crate', 'barrel', 'pile'): assert abs(lo[2]) < .02          # it stands on the floor
    if n == 'lantern': assert fires and not fire.faults(wares.burn(fires, 'x'))
    assert np.linalg.norm(np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]), axis=1).min() >= 0


@pytest.mark.parametrize('n,i', ALL)
def test_nothing_is_inside_out(n, i):
    pytest.importorskip('embreex'); from lite import faces
    m, _ = made(n, i); T = np.concatenate([q[0] for q in m.merged().values()]); lo, hi = m.bounds(); c, r = (lo+hi)/2, max((hi-lo).max()*.9, 1.2); S = faces._scene(T); N = np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]); g = np.random.default_rng(1)
    zs = (c[2]-1.2, c[2], c[2]+.8) if n == 'lantern' else (max(lo[2], 0)+.3, max(lo[2], 0)+1.6, hi[2]+1.2); E = np.array([(c[0]+k*r*math.cos(a), c[1]+k*r*math.sin(a), z) for z in zs for k in (1, 1.8) for a in np.arange(12)*math.pi/6+.1])
    if (n, i) == ('lantern', 0): E = E[E[:, 1] < -.05]          # it hangs on a wall at y = 0
    O = np.repeat(E, 400, 0); D = lo+(hi-lo)*g.random((len(O), 3)); D[:, 2] = np.maximum(D[:, 2], 0 if n != 'lantern' else lo[2]); D[:, 2] = np.minimum(D[:, 2], -.05) if (n, i) == ('lantern', 2) else D[:, 2]; D = D-O; D /= np.linalg.norm(D, axis=1)[:, None]; h = S.run(O.astype('f4'), D.astype('f4')); q = h >= 0
    assert ((N[h[q]]*D[q]).sum(1) > 0).mean() < .025


@pytest.mark.parametrize('place', PLACES)
def test_every_place_can_call_them(place):
    """The one thing a place brings is its sheets: rows as the library lays them, names and colours its own. Nothing else gets in."""
    s = lambda k, rows, metres, kind='wood', **more: craft.Stock(f'{place}_{k}', rows, metres, kind, **more)
    W, F, M, G = s('wood', wood.rows(), 2.), fibre.stock(f'{place}_fibre'), s('metal', metal.rows(0), metal.METRES, 'iron', whole=metal.EDGED), s('glass', dict(pane=(0, 1)), 1., 'glass')
    D, S = wares.dyes(cloth.Cloth(), f'{place}_cloth'), wares.shelf(goods.Goods(), f'{place}_goods'); row, fill = next(iter(D.rows)), next(iter(S.heaps)); q = [(-1, .8, 2.4), (1, .8, 2.4), (1, -.8, 2.1), (-1, -.8, 2.1)]
    made = [wares.cloth(q, D, row, tie=F), wares.cloth(q, F, None), wares.mat(q, F), works.canopy(2.8, 2.4, D, row, W, F), works.screen(2, 1.7, F, W), wares.lantern('cage', 'rope', M, G, F)[0], wares.lantern('bowl', 'bracket', M)[0], wares.lantern('gourd', 'post', None, G, F, W)[0],
            wares.basket(fill, F, S), wares.jar(S), wares.sack(fill, S), wares.crate(fill, W, S), wares.barrel(fill, W, S, M), wares.pile(S, F), works.boat(4.5, 1.3, .55, W, 'lapped', F), works.jetty([(0, 0), (5, 0)], 2, W, F), works.ladder(2.6, W, F), works.stairs(proof.plan(6., 3.4, 3.), W)]
    for m in made: assert m.count and all(k.startswith(place+'_') for k in m.parts), sorted(m.parts)


def test_a_held_thing_is_not_made_again():
    """The game's own shut crate, tied sack and empty basket are placed, never modelled: each of these asks what fills it."""
    held = json.dumps(json.loads((ROOT/'kits/core/furnish/table.json').read_text())).lower(); assert 'barrel' in held and 'crate' in held
    F = proof.T
    with pytest.raises(ValueError): wares.basket('', F.FIBRE, F.GOODS)
    with pytest.raises(ValueError): wares.crate(None, F.WOOD, F.GOODS)


def test_what_cannot_be_made_says_so():
    F = proof.T; q = [(-1, .8, 2.4), (1, .8, 2.4), (1, -.8, 2.1), (-1, -.8, 2.1)]
    with pytest.raises(ValueError): wares.cloth(q, F.DYES, 'wine', hem='lace')
    with pytest.raises(ValueError): works.boat(5, 1.4, .6, F.WOOD, 'clinker')
    with pytest.raises(ValueError): works.screen(2, 1.7, F.FIBRE, F.WOOD, 'lattice')
    with pytest.raises(ValueError): wares.lantern('cage', 'string', F.METAL, F.GLASS, F.FIBRE)


@pytest.mark.parametrize('l,w,h', [(6., 3.4, 3.), (3.6, 3.4, 3.), (5.2, 3.2, 2.4), (4.2, 4.2, 3.6)])
def test_a_stair_leaves_headroom_or_is_not_built(l, w, h):
    st = proof.plan(l, w, h); rise, last = st.flights[0][5], st.flights[-1]
    assert abs(last[2]+last[4]*rise-h) < rise+1e-6 and .12 < rise < .24 and works.stairs(st, proof.T.WOOD).bounds()[1][2] > h+.8
    with pytest.raises(ValueError): proof.plan(1.6, 1.2, 3.)


def test_two_of_a_kind_are_not_the_same_one():
    a, b = (np.concatenate([q[0] for q in wares.pile(proof.T.GOODS, proof.T.FIBRE, seed=s).merged().values()]) for s in (1, 2)); assert a.shape == b.shape and np.abs(a-b).max() > .01


def test_a_drop_ring_shows_its_outside():
    """It was drawn from within until these pieces were looked at from every side."""
    from lite import ironwork, mesh
    m = mesh.Mesh(); ironwork.ring(m, (0, 0, 0), (0, -1, 0), .05, .008, proof.T.METAL); T = np.concatenate([q[0] for q in m.merged().values()]); assert (np.cross(T[:, 0], T[:, 1])*T[:, 2]).sum() > 0


def test_a_caged_lamps_hoops_lie_on_its_bars():
    """Turned with six sides a hoop had its corners half a pane round from the bars, and ran through the glass: dashes in every pane."""
    I = craft.Stock('I', metal.rows(0), metal.METRES, 'metal', metal.EDGED); G = craft.Stock('G', {'pane': (0., 1.)}, 1., 'glass'); m = wares.lantern('cage', 'rope', I, G, None)[0]; P = {k: np.concatenate([np.asarray(r[0]).reshape(-1, 3) for r in R]) for k, R in m.parts.items()}
    g = P['G']; z0, z1 = g[:, 2].min(), g[:, 2].max(); r = lambda z: np.interp(z, (z0, z1), (np.hypot(*g[g[:, 2] < z0+.01][:, :2].T).max(), np.hypot(*g[g[:, 2] > z1-.01][:, :2].T).max()))
    v = P['I']; v = v[(v[:, 2] > z0+.05) & (v[:, 2] < z1-.03)]; q = np.hypot(*v[:, :2].T); a = np.abs((np.degrees(np.arctan2(v[:, 1], v[:, 0]))+30) % 60-30); hoop = v[q > .9*r(v[:, 2])]
    assert len(hoop) and (a[q > .9*r(v[:, 2])] < 8).all()
