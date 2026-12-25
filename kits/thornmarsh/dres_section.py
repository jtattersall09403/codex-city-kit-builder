"""Canal25 physical trial. Interior metres, positive local Y into each room."""
from math import pi, hypot, asinh
import random
import numpy as np
import homestead
import thorn_rooms


def hook(f, side):
    """A single mitred red return, with its back bedded inside the lime."""
    # Outline offsets in mm. Each station gives the centre line and
    # the mitred half-width on the left of travel in the u,z plane.
    path = [(6,1115,0,8), (83,1115,-8,8), (83,1161,-8,8),
            (139,1161,8,8), (139,1089,8,-8), (99,1089,0,-8)]
    rings = []
    for u,z,du,dz in path:
        ring = [(side*(1.354-(u+t*du)/1000),y,(z+t*dz)/1000)
                for t,y in ((-1,.127),(-1,.141),(1,.141),(1,.127))]
        rings.append(ring[::-1] if side>0 else ring)
    f.loft('madder',rings,wrap=False)


def light(f, *, domestic, exterior=False):
    """One pane and common bar axes. The weather bars face out across the same bed."""
    plane = .041
    def depth(y):
        return 2*plane-y if exterior else y

    f.box('amber' if domestic else 'quarry', 0, plane, 1.73, 1.2, .038, 1.47, hit=True)
    for i in range(-2, 3):
        f.box('oak', i*.194, depth(.088), 1.74, .037, .084, 1.46, .004)
    # The sixth oak member must not reseed the two shutters or the arch.
    state = f.r.getstate() if exterior else None
    for z in ((2.145,) if domestic else (1.482,1.96)):
        f.box('oak', 0, depth(.114), z, 1.18, .068, .042, .004)
    if exterior:
        f.r.setstate(state)


def opening(f, kind, *, domestic=False):
    door = kind == 'D'
    r, base, head = (.75, 0, 2.29) if door else (.58, 1.01, 2.45)
    B = f.box
    H = homestead.H

    def pier(x, w, low, high):
        B('ochre', x, .067, (low+high)/2, w, .134, high-low, hit=True)
        if not low:
            for i in range(3):
                B('patina', x, .139, .151+i*.302, w-.004, .076, .3, .005,
                  as_course=False)
            B('freestone', x, .153, .917, w, .092, .065, .005)
    if kind in ('S','N'):
        # No light or socket on the return joint and curtain wall.
        pier(0,3.2,0,H)
        B('patina',0,.176,.075,3.196,.118,.15,.005,True,as_course=False)
        B('madder',0,.137,1.004,3.2,.015,.043)
        B('madder',0,.137,2.68,3.2,.015,.032)
        for sign in (-1,1):
            B('madder',sign*1.354,.137,1.845,.024,.013,1.668)
            hook(f,sign)
        if kind=='N':
            # Keep the household hanging local to this surveyed return.
            # The projecting sill clears the separate ledger.
            B('ochre',0,.144,1.787,1.37,.045,1.29,as_course=False)
            from dres_tally import tally
            with f.at(0,.1665,1.49):
                tally(f)
            for sign in (-1,1):
                x=sign*.765
                for i in range(5):
                    B('freestone',x,.192,.231+i*.463,.215,.204,.46,.006,as_course=False)
                B('patina',x,.194,.135,.298,.245,.27,.006,as_course=False)
                f.hit(x,.192,1.156,.215,.204,2.312)
                for i in range(3):
                    B('freestone',sign*(.765-i*.053),.207,2.300+i*.067,
                      .258+i*.076,.217,.071,.006,as_course=False)
                B('glaze',x,.319,2.367,.099,.027,.05)
            B('freestone',0,.224,1.165,1.398,.26,.09,.006,True,as_course=False)
            # Both heels land inside the upper courses. The crown and key
            # must clear the bronze line under the vault rib at z=2.736.
            f.arch('freestone',0,.19,2.391,.686,.099,.20,11,.117,key=False)
            for m,w,y in [('patina',.121,.287),('bronze',.096,.309),('glaze',.077,.33)]:
                f.slab(m,[(0,2.551-w),(w,2.551),(0,2.551+w),(-w,2.551)],y,.031)
        return
    for s in (-1, 1):
        pier(s*(1.6+r)/2, 1.6-r, 0, H)
        B('oak', s*(r+.016), .119, (base+head)/2, .096, .15, head-base, .005)
        # Oxide border follows the shoulder of the wall panel.
        B('madder', s*1.354, .137, 1.879, .024, .013, 1.73)
        hook(f, s)
        B('madder', s*(1.6+r)/2, .137, 1.004, 1.6-r, .015, .043)
        B('madder', s*(1.6+r)/2, .137, 2.818, 1.6-r, .015, .032)
        B('madder', s*1.218, .137, 2.74, .29, .013, .027)
    pier(0, 2*r, head, H)
    B('oak', 0, .127, head+.034, 2*r+.12, .15, .109, .007)
    if door:
        f.socket('load', 0, .103, 0, pi)
        B('patina', 0, .126, .006, 1.733, .231, .052, .006)
        for s in (-1, 1):
            B('oak', s*.737, .143, 1.139, .074, .068, 2.278, .006)
        B('oak', 0, .137, 2.272, 1.527, .104, .081, .007)
        # The outer ring beds on the engaged jambs. A narrower radial
        # key descends to the lintel instead of covering the arch with a panel.
        f.arch('freestone',0,.20,2.49,.761,.112,.177,13,.207)
        f.slab('patina',[(-.192,2.346),(.192,2.346),(.316,2.838),
                         (.204,2.985),(-.204,2.985),(-.316,2.838)],.197,.205)
        for mat,w,y in [('freestone',.276,.298),('bronze',.197,.326),
                        ('patina',.162,.34),('glaze',.14,.353)]:
            f.slab(mat, [(0,2.64-w),(w,2.64),(0,2.64+w),(-w,2.64)], y,
                   .042 if mat=='freestone' else .024)
    else:
        pier(0, 2*r, 0, base)
        f.socket('daylight', 0, .254, 1.73)
        light(f, domestic=domestic)
        B('freestone', 0, .215, .98, 1.42, .25, .108, .009, True, as_course=False)
    thorn_rooms.dres_reveal(f, kind)


def soffit(f, a, h, b, k, depth, origin):
    """Develop the parabolic underside on one chart across all spans.

    The ordinary planar mapping changes axes on steep faces. Use distance
    along the spring curve instead, measured from the west wall.
    """
    def primitive(t):
        slope = .425*t
        return .8*(t*hypot(1,slope)+asinh(slope)/.425)

    def length(x):
        return round((origin+4.8)/3.2)*2*primitive(1)+primitive((x-origin)/1.6-1)+primitive(1)

    u, v = length(a), length(b)
    # CCW viewed from below. Each strip shares the same UV at its seam.
    f.face('plaster', [(a,depth,h),(b,depth,k),(b,-depth,k),(a,-depth,h)],
           uv=[(u,depth),(v,depth),(v,-depth),(u,-depth)])
    # Close both ends and the roof. The two spring edges lie in the
    # masonry. No duplicate vertical interiors between adjacent strips.
    front = [(a,-depth,h),(b,-depth,k),(b,-depth,3.4),(a,-depth,3.4)]
    back = [(x,depth,z) for x,_,z in front]
    f.face('plaster',front)
    f.face('plaster',back[::-1])
    f.face('plaster',[front[3],front[2],back[2],back[3]])
    if a < -4.799:
        f.face('plaster',[front[0],front[3],back[3],back[0]])
    if b > 4.799:
        f.face('plaster',[front[1],back[1],back[2],front[2]])


def vault(f, W, D):
    """Shallow barrel fields carried on longitudinal ribs and paired capitals."""
    B = f.box
    for i in range(round(W/1.6)+1):
        start = -W+i*3.2
        # Keep the complete end capital inside the party-wall plane.
        x = max(-W+.216, min(W-.216,start))
        # Moving the wall rib inboard raises the spring over its full
        # width. Keep the underside on the cap and seat the top in plaster.
        top = 3.076 if abs(x-start)>.01 else 2.99
        B('patina', x, 0, (2.76+top)/2, .21, 2*(D-.09), top-2.76,
          .009, as_course=False)
        B('freestone', x, 0, 2.787, .274, 2*(D-.12), .089, .008, as_course=False)
        f.hit(x,0,(2.736+top)/2,.274,2*(D-.12),top-2.736)
        B('bronze', x, 0, 2.743, .021, 2*(D-.19), .014)
        for sign in (-1, 1):
            with f.at(x, sign*D, 0, pi if sign>0 else 0):
                for z, w, d, h in [(2.21,.122,.124,.14),(2.34,.18,.173,.15),
                                    (2.47,.235,.224,.14),(2.59,.305,.292,.16),
                                    (2.72,.39,.38,.12)]:
                    B('freestone',0,.05+d/2,z,w,d,h,.008,True,as_course=False)
                def shoulder(z,w,d):
                    return [(-w,.096,z),(w,.096,z),(w,d,z),(-w,d,z)]
                f.loft('patina',[shoulder(2.286,.060,.236),
                                 shoulder(2.469,.088,.294),
                                 shoulder(2.606,.136,.366)])
                B('glaze',0,.43,2.72,.129,.016,.068,.004)
        if start>W-.5:
            continue
        n = 8 if f.lod else 16
        def point(j):
            t = 2*j/n-1
            return start+1.6*(1+t), 3.27-.34*t*t
        for j in range(n):
            a,h = point(j)
            b,k = point(j+1)
            soffit(f,a,h,b,k,D-.064,start)
            for sign in (-1,1):
                f.slab('madder',[(a,h-.012),(b,k-.012),(b,k+.016),(a,h+.016)],
                       sign*(D-.193),.031)
        # The flat top closes the haunches. Eight sloping hulls track
        # the intrados. Offset along each segment normal by half depth.
        f.hit(start+1.6,0,3.335,3.2,2*D,.13)
        for j in range(8):
            a,h = point(j*n//8)
            b,k = point((j+1)*n//8)
            # Trim only the ends buried in the exterior wall. The back
            # corners of a tilted collision box extend past its soffit.
            gradient = (k-h)/(b-a)
            if a < -W+.04:
                h += (-W+.04-a)*gradient
                a = -W+.04
            if b > W-.04:
                k -= (b-W+.04)*gradient
                b = W-.04
            scale = .051/hypot(b-a,k-h)
            dx,dz = (h-k)*scale,(b-a)*scale
            f.hit_beam((a+dx,0,h+dz),(b+dx,0,k+dz),.102,2*(D-.08))


def pavement(f, W, D):
    B = f.box
    B('flags',0,0,-.094,W*2,D*2,.188,hit=True)
    for s in (-1,1):
        B('umber',s*(W-.27),0,-.014,.21,2*D-.314,.05,.005,as_course=False)
        B('umber',0,s*(D-.27),-.014,2*W-.75,.21,.05,.005,as_course=False)
    w, d = W-.375, D-.375
    for j in range(9):
        cuts = [-w]+[(i+(j%2)*.5)*w/5 for i in range(-4-j%2,5)]+[w]
        for i,(a,b) in enumerate(zip(cuts,cuts[1:])):
            material = 'worn' if (i+3*j)%11 else 'freestone'
            # Keep each repair on one chart across cuts without reseeding
            # the host's stream. Worn already uses the slab centre.
            host = f.r
            if material == 'freestone':
                f.r = random.Random(f'DresRepair/{j}/{i}')
            try:
                B(material,(a+b)/2,((2*j+1)/9-1)*d,-.014,b-a-.007,2*d/9-.007,
                  .05,.005,as_course=False)
            finally:
                f.r = host


class Domestic(thorn_rooms.Cell):
    schedule = [['WDW','WW','WWW','WW']]
    street = False

    def build(self, f):
        if self.spec['tradition'] != 'dres' or self.spec['walls'] != self.schedule:
            raise ValueError('unproved domestic section')
        def joints(material, before, packed):
            # Wear must not move a party face over the plot boundary or
            # shift the soffit lip across the side of its collision box.
            xyz = before.reshape(-1,3)
            for axis, bound in enumerate((self.W,self.D)):
                # Ease displacement into the party plane over the last
                # 25 mm, including bevels and newly sampled edges.
                t = np.clip((bound-abs(xyz[:,axis]))/.025,0,1)
                packed[:,axis] = xyz[:,axis]+t*t*(3-2*t)*(packed[:,axis]-xyz[:,axis])
                if abs(packed[:,axis]).max()>bound+1e-6:
                    i = abs(packed[:,axis]).argmax()
                    raise ValueError(('party plane',material,axis,bound,xyz[i],packed[i,:3]))
            if self.street:
                t=np.clip((3.4-xyz[:,2])/.025,0,1)
                packed[:,2]=xyz[:,2]+t*t*(3-2*t)*(packed[:,2]-xyz[:,2])
            if material=='freestone':
                x = abs(xyz[:,0])
                lip = (abs(xyz[:,2]-2.787)<.05) & (abs(abs(x-1.6)-.137)<.00001)
                packed[lip,0] = xyz[lip,0]
        vars(f).setdefault('normal_guides', []).append(joints)
        f.socket('arrival', *self.arrival)
        for side,mask in enumerate(self.spec['walls'][0]):
            for i,c in enumerate(mask):
                with f.at(a=side*pi/2), f.at((i-(len(mask)-1)/2)*3.2,
                                            -self.W if side%2 else -self.D):
                    opening(f,'N' if self.street and (side,i)==(1,0) else c,
                            domestic=self.street)
        vault(f,self.W,self.D)
        pavement(f,self.W,self.D)
        self.fitting(f)

    def trim(self, f, c):
        # The integrated wall already carries its own reveal.
        pass


class WestRim(Domestic):
    schedule = [['WDW','SS','SSS','WW']]
    street = True

    def build(self,f):
        super().build(f)
        for old,new in (('plaster','dreslime'),('ochre','dresochre')):
            f.faces[new].extend(f.faces.pop(old))
