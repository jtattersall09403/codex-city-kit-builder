"""Build two sanctuaries in one part library without loading a baked site."""
from copy import deepcopy
from math import cos, pi, sin
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
for directory in ('kits/core', 'kits/blackwood', 'kits/materials', 'cities/gideon',
                  'targets/skyrim-argonia'):
    sys.path.insert(0, str(ROOT / directory))

from fabric import Fabric, site_plan
import compose
import twyllbek


def compact():
    return dict(
        name='Compact', pose=[20, 18, 2, pi / 2],
        well=[0, 0, 1.45, 4.51, 16],
        paths=[[2.4, [[-10, 0], [9.25, 0]]], [2.7, [[0, -9], [0, 7]]]],
        stoop=[-11, 0, .71, 3.62, 2.82],
        walls=[
            [[-8.72, -7.7], [-8.72, -2.36], [2]],
            [[-8.72, 2.36], [-8.72, 7.49], [3]],
            [[-8.72, 7.49], [8.72, 7.49], [3, 1, 2, 5]],
            [[8.72, 7.49], [8.72, 2.36], [1]],
        ],
        arches=[['Half', 5.67, 0, pi / 2], ['Scar', 0, -6.098, 0]],
        beds=[['Wet', 4.513, 4.547, pi * .1]],
    )


def assemble(library, spec=None):
    # Exercise the district's placement callback with its native argument order.
    rows = []

    def at(x, y, yaw, group, z):
        def place(key, u=0., v=0., h=0., turn=0.):
            rows.append((key, x+u*cos(yaw)-v*sin(yaw), y+u*sin(yaw)+v*cos(yaw),
                         z+h, yaw+turn, group))
        return place

    twyllbek.install(library, at, spec)
    return rows


def piece(library, key, lod=1):
    part = Fabric(key, lod)
    library[key](part)
    return part


def fitted(rows):
    return [r[0] for r in rows if r[0].startswith('Pavement')]


class SanctuaryPlans(unittest.TestCase):
    @patch.dict(twyllbek.variants, clear=True)
    def test_precinct_blueprint_replays_from_an_empty_registry(self):
        parameters = compact()
        del parameters['pose'], parameters['name']
        job = dict(id='garden', recipe='precinct', parameters=parameters)
        site = dict(definitions={'courts': [job]},
                    site=[dict(id='river', use='courts', pose=[20, 18, 2, 90])])
        expected = assemble({}, compact())
        rows = compose.compile_plan(site)
        self.assertEqual(len(rows), len(expected))
        for source, row in zip(expected, rows):
            self.assertEqual(row[0], source[0])
            np.testing.assert_allclose(row[1:5], source[1:5], atol=1e-9, rtol=0)
            self.assertEqual(row[5:], ['river/garden', 1, 1, 1])
        twyllbek.variants.clear()
        other = deepcopy(parameters)
        other['well'][2] = 1.56
        compose.compile_plan(dict(site=[dict(job, parameters=other)]))
        rebuilt = compose.compile_plan(site)
        self.assertEqual(rows, rebuilt)
        self.assertEqual(set(compose.variants(rebuilt, {})), {r[0] for r in rows})
        for nested in (dict(name='duplicate'), dict(pose=[1, 2, 3, 0])):
            broken = dict(job, parameters={**parameters, **nested})
            with self.assertRaises(ValueError):
                compose.compile_plan(dict(site=[broken]))

    def test_rotate_all_children_about_new_anchor(self):
        library = {}
        local = compact()
        local['pose'] = [0, 0, 0, 0]
        original = deepcopy(local)
        base = assemble(library, local)
        self.assertEqual(local, original)
        self.assertEqual(len(base), 22)
        for yaw in (pi/2, -1.342):
            moved = assemble(library, dict(local, pose=[-7, 29, 3.75, yaw]))
            self.assertEqual(len(base), len(moved))
            for (key, x, y, z, turn, group), actual in zip(base, moved):
                self.assertEqual((actual[0], actual[5]), (key, group))
                np.testing.assert_allclose(actual[1:5],
                    [-7+x*cos(yaw)-y*sin(yaw), 29+x*sin(yaw)+y*cos(yaw),
                     z+3.75, turn+yaw], atol=1e-9, rtol=0)

    def test_shared_library_retains_different_fitted_cuts(self):
        library = {}
        original = assemble(library)
        self.assertEqual(len(fitted(original)), 3)
        before = {k: np.array(piece(library, k).hulls) for k in fitted(original)}
        other = assemble(library, compact())
        self.assertEqual(len(fitted(other)), 3)
        self.assertTrue(set(fitted(other)).isdisjoint(before))
        reverse = {}
        self.assertEqual(assemble(reverse, compact()), other)
        self.assertEqual(assemble(reverse), original)
        self.assertIn('OgiveHalf', set(r[0] for r in original) & set(r[0] for r in other))
        for key, hulls in before.items():
            self.assertGreater(len(hulls), 0)
            np.testing.assert_array_equal(piece(library, key).hulls, hulls)
        size = len(library)
        self.assertEqual(assemble(library, compact()), other)
        self.assertEqual(assemble(library), original)
        self.assertEqual(len(library), size)
        # A path revision leaves both the ring and the stair reusable.
        changed = compact()
        changed['paths'][0][0] += .19
        revised = assemble(library, changed)
        difference = set(fitted(revised)) - set(fitted(other))
        self.assertEqual(len(difference), 1)
        self.assertTrue(difference.pop().startswith('PavementWalk'))

    def test_joined_walls_own_one_pier_at_each_corner(self):
        rows = assemble({}, compact())
        piers = [(round(r[1], 5), round(r[2], 5)) for r in rows if r[0].startswith('Pinnacle')]
        self.assertEqual(len(piers), 9)
        self.assertEqual(len(piers), len(set(piers)))
        for x, y in [(-8.72, 7.49), (8.72, 7.49)]:
            self.assertIn((20-y, 18+x), piers)
        self.assertEqual(sum(r[0].startswith('Precinct') for r in rows), 7)

    def test_gideon_planting_socket_and_existing_destination(self):
        library = {}
        rows = assemble(library)
        self.assertEqual(rows, assemble({}, site_plan('twyllbek.json')))
        self.assertEqual({r[5] for r in rows}, {'Gardens'})
        self.assertFalse(any(r[0] in ('Leaf', 'Hatch', 'Hist') for r in rows))
        ring, = [r for r in rows if r[0].startswith('PavementBed')]
        for lod in (0, 1):
            part = piece(library, ring[0], lod)
            marker, = part.sockets
            self.assertEqual(marker[0], 'planting')
            centre = np.add(ring[1:4], marker[1:4])
            np.testing.assert_allclose(centre, [19.28, -99, 1.759], atol=1e-8)
            # Over the planting bed only the soil itself is solid, level with it and under the socket. Check the original Garden
            # waypoint on the surrounding tread with the actual rotated boxes.
            foot = np.subtract([22, -99, 1.74], ring[1:4])
            supports, soil = [], []
            for hull in part.hulls:
                frame = np.reshape(hull[6:], (3, 3))
                half = np.asarray(hull[3:6])/2
                gap = np.maximum(np.abs(frame.T @ hull[:3])[:2]-half[:2], 0)
                if lod == 0 and np.allclose(hull[:2], 0):
                    soil.append(hull[2]+half[2])
                    continue
                self.assertGreater(np.linalg.norm(gap), 1.99)
                if np.all(np.abs(frame.T @ (foot-hull[:3]))[:2] <= half[:2]):
                    supports.append(hull[2]+half[2])
            self.assertTrue(supports)
            self.assertEqual(len(soil), 1-lod)
            for top in soil:
                self.assertTrue(marker[3]-.03 < top <= marker[3])
            self.assertLess(abs(max(supports)), .12)

    def test_causeway_risers_meet_at_the_measured_grade(self):
        for spec, count in ((site_plan('twyllbek.json'), 5), (compact(), 4)):
            library = {}
            stair, = [r for r in assemble(library, spec) if r[0].startswith('PavementStair')]
            sx, sy, height, length, width = spec['stoop']
            x, y, z, yaw = spec['pose']
            np.testing.assert_allclose(stair[1:5],
                [x+sx*cos(yaw)-sy*sin(yaw), y+sx*sin(yaw)+sy*cos(yaw), z, yaw])
            spans = [h for h in piece(library, stair[0], 0).hulls if abs(h[1]) < 1e-6]
            self.assertEqual(len(spans), count+1)
            self.assertTrue(all(abs(h[4]-width) < 1e-6 for h in spans))
            levels = [h[2]+h[5]/2 for h in spans]
            np.testing.assert_allclose(np.diff(levels), -height/count, atol=1e-6)
            self.assertLess(abs(levels[-1]), .04)
            self.assertAlmostEqual(spans[0][0]-spans[0][3]/2, 0, delta=.002)
            self.assertAlmostEqual(spans[-1][0]+spans[-1][3]/2, length, delta=.002)
            for a, b in zip(spans, spans[1:]):
                self.assertGreaterEqual(a[0]+a[3]/2, b[0]-b[3]/2)

    def test_ambulatory_collision_carries_every_radial_joint(self):
        # A box sized at the middle of a sector narrows the outer walk and
        # leaves a wedge-shaped opening at every joint, even on a closed ring.
        for spec in (compact(), site_plan('twyllbek.json')):
            library = {}
            ring, = [r for r in assemble(library, spec) if r[0].startswith('PavementBed')]
            _, _, inner, outer, count = spec['well']
            rays = np.arange(count)*2*pi/count
            radii = np.linspace(inner+.12, outer-.12, 48)
            x = np.outer(np.cos(rays), radii)
            y = np.outer(np.sin(rays), radii)
            points = np.column_stack((x.ravel(), y.ravel(), np.zeros(x.size)))
            supported = np.zeros(len(points), dtype=bool)
            for h in piece(library, ring[0]).hulls:
                local = (points-h[:3]) @ np.reshape(h[6:], (3, 3))
                supported |= np.all(np.abs(local) <= np.array(h[3:6])/2, axis=1)
            self.assertTrue(supported.all(), (spec['name'], points[~supported][:4]))

    def test_bowed_wall_matches_bearings_and_replays_at_other_angles(self):
        library = {}
        spec = compact()
        spec['returns'] = [[-1.8, 2.5, 2.9, 2.5, .46, 3]]
        key, = (r[0] for r in assemble(library, spec) if r[0].startswith('Lunette'))
        bays = np.array(piece(library, key, 0).hulls)
        self.assertEqual(len(bays), 3)
        # Concave chamber facing local -Y with its centre .46 m beyond the chord.
        np.testing.assert_allclose(bays[1, :2], [0, .46], atol=1e-8)
        self.assertAlmostEqual(bays[0, 0], -bays[2, 0])
        self.assertLess(bays[0, 1], bays[1, 1])
        np.testing.assert_allclose(piece(library, key, 1).hulls, bays)
        spec['returns'] = [[-1.8, -1.6, -1.8, 3.1, .46, 3]]
        turned, = (r for r in assemble(library, spec) if r[0].startswith('Lunette'))
        self.assertEqual(key, turned[0])
        np.testing.assert_allclose(turned[1:5], [19.25, 16.2, 2, pi], atol=1e-8)
        spec['returns'] = [[-1.8, -1.6, -1.8, 3.1, .46, 7]]
        with self.assertRaises(ValueError):
            assemble(library, spec)

    def test_offset_seat_under_bridge_joint(self):
        library = {}
        spec = compact()
        old, = (r[0] for r in assemble(library, spec) if r[0].startswith('PavementStair'))
        spec['seat'] = [1.12, -.58, 1.05, .056]
        new, = (r[0] for r in assemble(library, spec) if r[0].startswith('PavementStair'))
        self.assertNotEqual(old, new)
        heel, = (h for h in piece(library, new).hulls if h[0] < 0)
        self.assertAlmostEqual(heel[1], -.58)
        self.assertAlmostEqual(heel[2]+heel[5]/2, spec['stoop'][2]-.056)
        self.assertLessEqual(heel[0]-heel[3]/2, -1.12)
        self.assertGreaterEqual(heel[0]+heel[3]/2, 0)
        spec['seat'][1] = -1.18
        bad, = (r[0] for r in assemble(library, spec) if r[0].startswith('PavementStair'))
        with self.assertRaises(ValueError):
            piece(library, bad)

    def test_reject_incomplete_or_pinched_layouts(self):
        for key, value in (
            ('stoop', [-9, 0, .71, 1, 2.82]),
            ('stoop', [-9, 0, .71, 3.62, 1.5]),
            ('well', [0, 0, 2.05, 3.91, 16]),
            ('paths', [[2.5, [[0, 1]]]]),
            ('walls', [[[1, 1], [5, 7], []]]),
            ('walls', [[[1, 1], [10, 1], [3]]]),
        ):
            with self.subTest(key=key, value=value), self.assertRaises(ValueError):
                assemble({}, {**compact(), key: value})



    def test_walk_wholly_cut_by_ring_or_stair(self):
        for pts in ([[0,0],[1,0]], [[-10.7,0],[-9.1,0]]):
            with self.subTest(pts=pts):
                lib={}
                spec=dict(compact(),paths=[[2.31,pts]])
                with self.assertRaisesRegex(ValueError, 'Empty walk after ring and stair cuts'):
                    key,=[k for k,*_ in assemble(lib,spec) if k.startswith('PavementWalk')]
                    piece(lib,key)

    def test_stair_cut_leaving_only_six_mm_has_no_walk(self):
        # x=-7.38 ends the stair. The remaining 0.01386 m² spans
        # several rows, each smaller than the 0.01 m² flag threshold.
        strip=[2.31,[[-9,0],[-7.374,0]]]
        with self.assertRaisesRegex(ValueError, 'Empty walk after ring and stair cuts'):
            lib={}
            rows=assemble(lib,dict(compact(),paths=[strip]))
            key,=[k for k,*_ in rows if k.startswith('PavementWalk')]
            piece(lib,key)

        # Do not let a separate viable path keep invisible bearings alive.
        lib={}
        paths=[strip,[2.4,[[0,-9],[0,7]]]]
        rows=assemble(lib,dict(compact(),paths=paths))
        key,=[k for k,*_ in rows if k.startswith('PavementWalk')]
        for lod in (0,1):
            boxes=piece(lib,key,lod).hulls
            self.assertTrue(boxes)
            self.assertTrue(all(abs(h[0])<2 for h in boxes))

    def test_walk_bearings_bridge_joints_and_fit_open_cuts(self):
        import shapely as sh
        from shapely.affinity import affine_transform
        # Only the walk and first outer band may cooperate. The exposed bed
        # must stay open even at a slanted junction across several path runs.
        angled=compact()
        angled['paths'].append([2.05,[[-7,6],[1.5,4.91],[3.8,5.73],[6.95,-5.2]]])
        for spec in (compact(),angled,site_plan('twyllbek.json')):
            paths=spec['paths']
            x,y,_,r,_=spec['well']
            sx,sy,_,length,width=spec['stoop']
            run=sh.union_all([sh.LineString(pts).buffer(w/2,cap_style='flat',
                               join_style='bevel') for w,pts in paths])
            run-=sh.Point(x,y).buffer(r-.014,quad_segs=15)
            run-=sh.box(sx-1,sy-width*.5-.03,sx+length,sy+width*.5+.03)
            lib={}
            key,=[k for k,*_ in assemble(lib,spec) if k.startswith('PavementWalk')]
            near,far=[piece(lib,key,d).hulls for d in [0,1]]
            # The near model adds only thin boxes under paving that was drawn and not solid: none stands over the paving.
            self.assertEqual(near[:len(far)],far)
            for a,b,z,w,d,h,*axes in near[len(far):]:
                self.assertAlmostEqual(h,.4)
                self.assertLess(z+h*.5,.032+.12)
            near=far
            self.assertLess(len(near),max(12,run.area*.5))
            boxes=[]
            for a,b,z,w,d,h,*axes in near:
                self.assertAlmostEqual(z+h*.5,.032)
                self.assertGreater(min(w,d),.04)
                boxes.append(affine_transform(sh.box(-w/2,-d/2,w/2,d/2),
                              [axes[0],axes[1],axes[3],axes[4],a,b]))
            bed=sh.union_all(boxes)
            self.assertLess((run-bed).area,1e-6)
            self.assertLess((bed-run.buffer(.1)-sh.Point(x,y).buffer(r)).area,1e-6)
            self.assertGreater(sh.Point(x,y).distance(bed),r-.70)


if __name__ == '__main__':
    unittest.main()
