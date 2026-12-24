"""Masked leaves keep all painted samples, anchors and nominal alpha tests."""
import sys,tempfile,unittest,os
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
for rel in ('targets/skyrim-se','kits/core','kits/blackwood','kits/materials','cities/gideon'):
    sys.path.append(str(ROOT/rel))
from fabric import Fabric
import leafcards,leafsheet


class Margins(unittest.TestCase):
    def test_filtered_area(self):
        from scipy.ndimage import map_coordinates
        cwd=Path.cwd()
        with tempfile.TemporaryDirectory() as tmp:
            try:
                os.chdir(tmp)
                import dds
            finally:os.chdir(cwd)
        # Simulate the narrow stems passing at texel centres but disappearing
        # in the area between them. Test a different integration grid.
        tile=np.zeros((8,8),'f')
        tile[1:7,2:6:2]=171
        tile[[2,5],3]=102
        orig=tile.copy()
        uv=(np.indices((80,80))+.5)/10-.5
        def fraction(a):
            return (map_coordinates(a,uv,order=1,mode='grid-wrap')>127).mean()
        goal=(orig>127).mean()
        dds.filtered_coverage(tile,goal)
        np.testing.assert_array_equal(orig>127,tile>127)
        np.testing.assert_array_equal(orig[orig<128],tile[orig<128])
        self.assertLess(abs(fraction(tile)-goal),abs(fraction(orig)-goal))
        self.assertLessEqual(tile.max(),255)

    def test_midrib_mips(self):
        from scipy.ndimage import label,map_coordinates
        cwd=Path.cwd()
        with tempfile.TemporaryDirectory() as tmp:
            try:
                os.chdir(tmp)
                import dds
            finally:os.chdir(cwd)
        # Use the physical sheet. Real wrap neighbours can affect a root
        # near an edge, so take filtered samples from the assembled atlas.
        mask=np.empty((2048,2048),'f')
        for k in range(4):
            y,x=divmod(k,2)
            mask[y*1024:(y+1)*1024,x*1024:(x+1)*1024]=np.rint(leafsheet.sprout(k)[:,:,7])
        coverage=(mask.reshape(2,1024,2,1024)>127).mean((1,3)).ravel()
        n=221
        y,x=(np.indices((n,n))+.5)/n
        def sample(field,k):
            j,i=divmod(k,2)
            xy=np.array([j+.02+.96*y,i+.0078125+.984375*x])
            return map_coordinates(field,xy*len(field)/2-.5,order=1,mode='grid-wrap')
        target={k:(sample(mask,k)>127).mean() for k in (0,1,3)}
        for _ in range(3):mask=dds.reduce2(mask)
        paths=dds.stalk_paths(mask)
        self.assertEqual(set(paths),set(target))
        for _ in range(4):
            mask=dds.reduce2(mask)
            side=len(mask)//2
            plain=dds.cutout_mip(mask,coverage)
            live=dds.cutout_mip(mask,coverage,paths)
            np.testing.assert_array_equal(live[side:,:side],plain[side:,:side])
            for k,want in target.items():
                pixels=sample(live,k)>127
                self.assertTrue(pixels[-1,n//2],(side,k))
                self.assertLess(abs(pixels.mean()-want),.015,(side,k))
                groups,_=label(pixels)
                largest=np.bincount(groups.ravel())[1:].max()/pixels.sum()
                self.assertGreater(largest,.90 if side<=16 else .98,(side,k))

    def test_card_crop(self):
        for tile in range(4):
            mask=leafsheet.sprout(tile)[:,:,7]>127
            for aged in (False,):         # the worn blade's strip now holds the thatch fringe
                field=(np.hsplit(mask,2)[int(aged)] if tile==2 else mask)
                h,w=field.shape
                for lod in ((0,1) if tile else (0,)):
                    host=Fabric('Audit',lod,profile='game')
                    if tile==2:
                        leafcards.lance(host,.428,.512,.124,.012,.19,weathered=aged)
                    else:
                        knee=[0,0,.4] if tile==0 else None
                        leafcards.sprig(host,[0,0,0],[0,0,.8],.39,tile=tile,
                                         pair=False,knee=knee,trim=True)
                    q=np.vstack([uv for _,uv,_ in host.faces['leafcards']])
                    offset=(tile%2)*.5+(aged*.25 if tile==2 else 0.)
                    # Match the full-precision master to the packed SSE chart.
                    u=(q[:,0]-offset)*2048/w
                    v=1-q[:,1].astype(float)
                    v=(v.astype('f2').astype(float)-(tile//2)*.5)*2
                    stations=np.unique(v)
                    ring=[max(abs(u[v==a]-.5)) for a in stations]
                    y,x=np.where(field)
                    yy=(y+.5)/h
                    live=(yy>=stations[0])&(yy<=stations[-1])
                    extent=np.interp(yy[live],stations,ring)
                    self.assertLess(max(ring),.492)
                    self.assertTrue((abs((x[live]+.5)/w-.5)<extent).all(),(tile,aged,lod))


if __name__=='__main__':unittest.main()
