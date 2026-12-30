"""The shared parts of the light kit face the way they are seen. The game draws one side of a triangle, a preview both."""
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'kits/core'))
pytest.importorskip('mapbox_earcut')
from lite import parts  # noqa: E402
from lite.mesh import Face, Mesh  # noqa: E402



def wall(a, b, high=4.):
    return Face((*a, 0), (*b, 0), (*a, high), (*b, high))


WALLS = [wall((0, 0), (4, 0)), wall((4, 0), (4, 5)), wall((3, 3), (0, 1))]


def triangles(m, mat):
    P = np.concatenate([np.asarray(q[0], float).reshape(-1, 3, 3) for q in m.parts[mat]])
    n = np.cross(P[:, 1]-P[:, 0], P[:, 2]-P[:, 0])
    return P.mean(1), n/np.linalg.norm(n, axis=1)[:, None]


@pytest.mark.parametrize('face', WALLS)
@pytest.mark.parametrize('shape', ['rect', 'round', 'pointed'])
def test_a_reveal_faces_into_its_opening_and_the_back_and_surround_face_out(face, shape):
    o = parts.outline(shape, 2., .8, 1., 1.8)
    m = Mesh()
    parts.opening(m, face, o, .3, 'reveal', backmat='back')
    parts.band(m, face, o, .1, .05, 'band', (0., .2), edge=False)
    out = face.at(1., 1., 1.)-face.at(1., 1., 0.)
    c, n = triangles(m, 'reveal')
    middle = face.at(*o.mean(0), -.15)
    assert (((middle-c)*n).sum(1) > 0).all()
    for mat in ('back', 'band'):
        assert (triangles(m, mat)[1] @ out > .99).all(), mat


@pytest.mark.parametrize('face', WALLS)
def test_a_buttress_and_a_surrounds_edge_face_away_from_their_middle(face):
    m = Mesh()
    parts.fin(m, face, 2., .8, .5, 0., 3., mat='fin')
    c, n = triangles(m, 'fin')
    assert (((c-face.at(2., 1.5, .02))*n).sum(1) > 0).all()
    o = parts.outline('rect', 2., .8, 1., 1.8)
    m = Mesh()
    parts.band(m, face, o, .1, .05, 'band', (0., .2))
    c, n = triangles(m, 'band')
    assert (((c-face.at(*o.mean(0), -.3))*n).sum(1) > 0).all()


def test_a_moulding_round_a_ring_faces_out_up_and_down():
    m = Mesh()
    parts.ringstrip(m, [(0, 0), (6, 0), (6, 4), (0, 4)], 2., 2.3, .2, 'strip', (0., .2))
    c, n = triangles(m, 'strip')
    flat = abs(n[:, 2]) < .5
    assert (((c-[3, 2, 2.15])*n)[flat].sum(1) > 0).all()
    assert (n[~flat, 2]*(c[~flat, 2]-2.15) > 0).all()


def test_a_round_thing_drawn_inside_out_is_named():
    from lite import winding
    a = np.linspace(0, 2*np.pi, 13); G = np.array([[(np.cos(t), np.sin(t), z) for t in a] for z in np.linspace(0, 4, 5)]); U = G[..., :2]
    good, bad = Mesh(), Mesh(); good.grid('bark', G, U); bad.grid('bark', G[:, ::-1], U)
    assert winding.inward(good) == [] and [q[0] for q in winding.inward(bad)] == ['bark'] and winding.inward(bad, but=('bark',)) == []


def test_the_roots_logs_pipes_and_toadstools_of_the_imperial_workings_look_out():
    pytest.importorskip('scipy')
    root = Path(__file__).resolve().parents[1]; code = "import sys; sys.path[:0]=['kits/imperial-workings','kits/core']\nimport dress, drift\nfrom lite import winding\nfor m in (dress.roots(), dress.wallroots(), dress.boughroot(), dress.greatroot(), dress.log(), dress.pipe('run'), dress.pipe('riser'), drift.toadstool()): print(winding.inward(m))"
    import subprocess
    r = subprocess.run([sys.executable, '-c', code], cwd=root, capture_output=True, text=True); assert r.returncode == 0, r.stderr[-600:]; assert set(r.stdout.split('\n')) == {'[]', ''}, r.stdout
