from probe import *
import unittest

def tetra():
    v=np.array([[0,0,0],[1,0,0],[0,1,0],[0,0,1]],float)
    return v[[[0,2,1],[0,1,3],[2,0,3],[1,2,3]]]

class Probe(unittest.TestCase):
    def bodies(self,t):
        ix,g=shells(t)
        return ix,g,[properties(t[k],ix[k],np.array(['oak']*len(k))) for k in g]

    def test_reversal(self):
        self.assertFalse(self.bodies(tetra())[2][0]['reversedClosed'])
        self.assertTrue(self.bodies(tetra()[:,::-1])[2][0]['reversedClosed'])

    def test_contact(self):
        t=tetra()
        self.assertTrue(intersects(t,t+[.1,.1,.1]))
        self.assertFalse(intersects(t,t+[.7,.7,0]))

    def test_disconnected(self):
        t=tetra()
        parts=np.concatenate([t,t+[.2,.2,.2],t+[3,0,0]])
        graph=inspect_links(parts,*self.bodies(parts),{0})
        self.assertEqual([r['body'] for r in graph['loose']],[2])

    def test_open_face(self):
        t=tetra()[:-1]
        graph=inspect_links(t,*self.bodies(t),{0})
        self.assertEqual(graph['cutEdges'][0]['uncovered'],9)

    def test_axis(self):
        np.testing.assert_allclose(axis_cuts(tetra(),[.2,.3,.4],1),[0,.4])

if __name__=='__main__':unittest.main()
