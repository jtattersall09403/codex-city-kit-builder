"""Build packed Thorn stock and exercise the actual doors, hulls and boarding paths."""
from pathlib import Path
import os
import sys
from tempfile import TemporaryDirectory
from unittest import TestCase, main
from unittest.mock import patch

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
for folder in ('kits/core','kits/blackwood','kits/materials','kits/thornmarsh',
               'targets/skyrim-argonia','targets/skyrim-se','review'):
    sys.path.insert(0, str(ROOT/folder))
import clearance
import roomkit as rk
import roomcheck
import thorn_water
import vesselfit


def bake(root, operator):
    lib = {}
    layout = []
    def put(key,x,y,z=0,a=0,section='Water'):
        layout.append([key,x,y,z,a,section,1.,1.,1.])
    operator(lib,put)
    meta = rk.read(ROOT/'kits/materials/scales.json')
    model, counts = rk.bake(root,lib,layout,meta,interior=False)
    if set(lib) != set(model['pieces']):
        raise AssertionError('Unused stock ' + repr(set(lib)-set(model['pieces'])))
    for shape in model['pieces'].values():
        for h in shape['hulls']:
            basis = np.reshape(h[6:],(3,3))
            np.testing.assert_allclose(basis.T @ basis,np.eye(3),atol=1.e-7)
    print(operator.__name__, 'meshes',len(lib),'instances',len(layout),
          'near/far triangles',counts)
    return model


@patch.dict(os.environ, {'KIT_PROFILE':'game','KIT_LEAFCARDS':'0'})
class TestThornWater(TestCase):
    def check_routes(self, atlas, city, lines):
        for stream in ('render','collision'):
            tri = roomcheck.geometry(atlas,city,stream)
            result = roomcheck.direct(tri,lines)
            self.assertEqual(set(result),set(lines))
            for name,row in result.items():
                self.assertTrue(row['supported'] and row['clear'],(stream, name, row))

    def test_berths(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            atlas = root/'atlas'
            city = bake(root,thorn_water.harbour)
            capstan = city['pieces']['ThornCapstan']
            # Distant cut retains the rope winding and a rounded foot.
            self.assertIn('cord',{m for m,_,_ in capstan['1']})
            data = np.memmap(atlas/'city1.bin',mode='r',dtype='<f4').reshape(-1,8)
            _,o,n = next(row for row in capstan['1'] if row[0]=='patina')
            foot = data[o//32:o//32+n,:3]
            ring = foot[(foot[:,2]>.13)&(foot[:,2]<.19),:2]
            self.assertGreaterEqual(len(np.unique(ring.round(3),axis=0)),24)
            lines = {'quay':[[-2.5,-30,0],[-2.5,30,0]]}
            for name,rig,y,dock in thorn_water.BERTHS:
                route = [[-2.5,y,0],[-.12,y,0],[.9,y,-.48],[19.12,y,-.48]]
                if rig == 'coaster':
                    route += [[21.4,y,-.11],[23.602,y,-.11],[23.602,y+2.8,-.11]]
                    lines['hatch'] = [[23.492,13.417,-.11],[23.492,12.7,-.11]]
                else:
                    route += [[19.95,y,-.58],[21.543,y,-.58],[21.543,y+.68,-.58]]
                lines[name] = route
            self.check_routes(atlas,city,lines)
            # Check the distance from each end of all four fitted leads
            # to a real bitt socket, independently of the mooring formula.
            eyes, bitts = [], []
            for key,x,y,z,a,*_ in city['layout']:
                for role,u,v,w,_ in city['pieces'][key]['sockets']:
                    if role in ('eye','bitt'):
                        point = rk.frame(a) @ [u,v,w] + [x,y,z]
                        (eyes if role=='eye' else bitts).append(point)
            self.assertEqual(len(eyes),8)
            for p in eyes:
                self.assertLess(np.min(np.linalg.norm(bitts-p,axis=1)),.001)
            survey = root/'survey'
            for folder in (survey,root/'plans',root/'materials'):
                folder.mkdir()
            rk.write(root/'plans/holds.json',rk.read(ROOT/'cities/thorn/holds.json'))
            rk.write(root/'materials/index.json',rk.read(ROOT/'kits/materials/scales.json'))
            rk.write(survey/'fleet.json',[{'name':b[0]} for b in thorn_water.BERTHS])
            rk.write(survey/'catalogue.json',city['pieces'])
            jobs = thorn_water.ship_rooms(root)
            self.assertEqual(len(jobs),3)
            rooms = atlas/'rooms'
            rk.write(rooms/'index.json',jobs)
            report = vesselfit.audit(atlas,rooms,survey)
            self.assertEqual(set(jobs),set(report))
            self.assertFalse(vesselfit.failures(report),report)
            if os.environ.get('RECAST'):
                # Keep the compact-span checks reproducible with the pinned checkout.
                _, driver = roomcheck.recast(root)
                targets = dict(arrival=[-2.5,0,0], cabin=[23.602,14.8,-.11],
                               packet=[21.543,-11.32,-.58], hatch=[23.492,13.417,-.11],
                               north=[-2.5,30,0], south=[-2.5,-30,0])
                for stream in ('collision','render'):
                    tri = roomcheck.geometry(atlas,city,stream)
                    result = roomcheck.validate(tri,driver,4,targets,lines,'harbour')
                    self.assertTrue(result['ok'],result['issues'])
                check = roomcheck.run(rooms,root/'Review')
                self.assertEqual(check['clear'],len(jobs))
                # Include future cargo, sleeping and chart use in route obstructions.
                from housing import occupied
                occupied(rooms,{k:dict(job,reserves=clearance.reservations(job),checks={})
                                for k,job in jobs.items()})
            for room in jobs.values():
                self.assertEqual(clearance.inspect(rooms,room,.003)['status'],'clear')
                for place in room['bearing']['entries'].values():
                    self.assertIn(place['status'],('as drawn','fitted'))
                self.assertEqual(room['enclosure']['escaped'],0)
                path = rooms/room['shell']/'atlas'
                inside = rk.read(path/'city.json')
                targets, lines = roomcheck.programme(room, inside)
                self.assertGreater(len(targets),1)
                self.check_routes(path,inside,lines)

    def test_fields(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            field = bake(root/'bed',thorn_water.paddy)
            self.assertEqual(sum(k=='ThornSaltrice' for k,*_ in field['layout']),12)
            self.assertEqual(field['pieces']['ThornDitch']['sockets'][0][0],'harvest')
            tree = bake(root/'tree',thorn_water.hist)
            self.assertEqual([s[0] for s in tree['pieces']['ThornHist']['sockets']],
                             ['hist','worship'])


if __name__ == '__main__':
    main()
