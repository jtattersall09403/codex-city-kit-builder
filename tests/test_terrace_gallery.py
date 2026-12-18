"""Site-independent contract for continuous terrace housing. PYTHONPATH=src."""
import sys
from pathlib import Path
for name in ("kits/core","kits/materials","kits/blackwood","cities/gideon","targets/skyrim-argonia"):
    sys.path.append(str(Path(__file__).resolve().parents[1]/name))
"""Gallery is an upper opening to the shared walk, separate from the lower leaf."""
import math,unittest
import numpy as np
import compose,terrace_row,roomset

class Gallery(unittest.TestCase):
    plots=[dict(name='Wall',width=3),dict(name='Common',width=4)]
    def run_case(self,flags,**changes):
        args=dict(plots=self.plots,knots=[[0,3.8],[22.4,3.8]],wall=8.689,pitch=.311)
        args.update(changes)
        rows=compose.compile_plan(dict(site=[dict(id='Raised',recipe='terrace-row',pose=[-17,82,1.52,127],parameters=args)]))
        cells=terrace_row.cells('Raised',dict(Wall='ink curing',Common='copy drying'),**args)
        self.assertFalse(any(r[0]=='GalleryBay' for r in rows))
        for enabled,(name,h)in zip(flags,cells.items()):
            room=h.room()
            index=roomset.exterior(dict(layout=rows),room)
            self.assertEqual(index['slot'],name+'/entry.1')
            self.assertEqual(len(index['galleries']),int(enabled))
            self.assertEqual('gallery'in room['routes'],enabled)
            if enabled:
                gallery,=index['galleries']
                self.assertEqual(gallery['slot'],name+'/gallery.1')
                np.testing.assert_allclose(np.subtract(gallery['exteriorPose'],index['exteriorPose']),[0,0,3.4,0],atol=1.e-7)
                np.testing.assert_allclose(np.subtract(gallery['transform'],room['transform']),[0,0,3.4,0],atol=1.e-7)
                self.assertEqual(room['routes']['gallery'][0],room['checks']['landing0'])
                self.assertEqual(room['routes']['gallery'][-1],room['checks']['gallery'])
    def test_whole_span(self):
        self.run_case([True,True],gallery=True)
    def test_partial_span(self):
        self.run_case([False,True],gallery=True,plots=[dict(self.plots[0],gallery=False),self.plots[1]])
        self.run_case([True,False],plots=[dict(self.plots[0],gallery=True),self.plots[1]])
    def test_policy(self):
        self.run_case([False,False])
        with self.assertRaises(ValueError):self.run_case([],gallery=1)
        with self.assertRaises(ValueError):self.run_case([],plots=[self.plots[0],dict(self.plots[1],gallery="no")])
    def test_individual_balcony(self):
        rows=[]
        compose.house(compose.Group(rows),balcony=[(1,1)])
        self.assertEqual(sum(r[0]=='GalleryBay'for r in rows),1)
        self.assertEqual(sum(r[0]=='Casement'for r in rows),1)
if __name__=='__main__':unittest.main()
