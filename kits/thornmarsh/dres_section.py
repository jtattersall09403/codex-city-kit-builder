"""Canal25 physical trial. Interior metres, positive local Y into each room."""
from math import pi
import homestead
import thorn_rooms


def opening(f, kind):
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
    for s in (-1, 1):
        pier(s*(1.6+r)/2, 1.6-r, 0, H)
        B('oak', s*(r+.016), .119, (base+head)/2, .096, .15, head-base, .005)
        # Oxide border follows the shoulder of the wall panel.
        B('madder', s*1.354, .137, 1.845, .024, .013, 1.81)
        B('madder', s*1.218, .137, 2.74, .29, .013, .027)
    pier(0, 2*r, head, H)
    B('oak', 0, .127, head+.034, 2*r+.12, .15, .109, .007)
    if door:
        f.socket('load', 0, .103, 0, pi)
        B('patina', 0, .126, .006, 1.733, .231, .052, .006)
        for s in (-1, 1):
            B('oak', s*.737, .143, 1.139, .074, .068, 2.278, .006)
        B('oak', 0, .137, 2.272, 1.527, .104, .081, .007)
        f.slab('freestone', [(-.46,2.36),(.46,2.36),(.16,2.78),(.084,3.05),
                             (-.084,3.05),(-.16,2.78)], .208, .154)
        for mat, w, y in [('bronze',.161,.285),('glaze',.135,.297)]:
            f.slab(mat, [(0,2.61-w),(w,2.61),(0,2.61+w),(-w,2.61)], y,.018)
    else:
        pier(0, 2*r, 0, base)
        f.socket('daylight', 0, .254, 1.73)
        B('quarry', 0, .041, 1.73, 1.2, .038, 1.47, hit=True)
        for i in range(-2, 3):
            B('oak', i*.194, .088, 1.74, .037, .084, 1.46, .004)
        for z in (1.482,1.96):
            B('oak', 0, .114, z, 1.18, .068, .042, .004)
        B('freestone', 0, .215, .98, 1.42, .25, .108, .009, True, as_course=False)
    thorn_rooms.dres_reveal(f, kind)


def vault(f, W, D):
    """Shallow barrel fields carried on longitudinal ribs and paired capitals."""
    B = f.box
    for i in range(round(W/1.6)+1):
        x = -W+i*3.2
        B('patina', x, 0, 2.875, .21, 2*(D-.09), .23, .009, True, as_course=False)
        B('freestone', x, 0, 2.787, .274, 2*(D-.12), .089, .008, as_course=False)
        B('bronze', x, 0, 2.743, .021, 2*(D-.19), .014)
        for sign in (-1, 1):
            with f.at(x, sign*D, 0, pi if sign>0 else 0):
                for z, w, d, h in [(2.21,.122,.124,.14),(2.34,.18,.173,.15),
                                    (2.47,.235,.224,.14),(2.59,.305,.292,.16),
                                    (2.72,.39,.38,.12)]:
                    B('freestone',0,.05+d/2,z,w,d,h,.008,True,as_course=False)
                B('glaze',0,.43,2.72,.129,.016,.068,.004)
        if x>W-.5:
            continue
        n = 8 if f.lod else 16
        def point(j):
            t = 2*j/n-1
            return x+1.6*(1+t), 3.27-.34*t*t
        for j in range(n):
            a,h = point(j)
            b,k = point(j+1)
            f.slab('plaster', [(a,h),(b,k),(b,3.4),(a,3.4)], 0, 2*(D-.064))
            for sign in (-1,1):
                f.slab('madder',[(a,h-.012),(b,k-.012),(b,k+.016),(a,h+.016)],
                       sign*(D-.193),.031)
        f.hit(x+1.6,0,3.335,3.2,2*D,.13)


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
            material = 'patina' if (i+3*j)%11 else 'freestone'
            B(material,(a+b)/2,((2*j+1)/9-1)*d,-.014,b-a-.007,2*d/9-.007,
              .05,.005,as_course=False)


class Domestic(thorn_rooms.Cell):
    def build(self, f):
        if self.spec['tradition'] != 'dres' or self.spec['walls'] != [['WDW','WW','WWW','WW']]:
            raise ValueError('unproved domestic section')
        f.socket('arrival', *self.arrival)
        for side,mask in enumerate(self.spec['walls'][0]):
            for i,c in enumerate(mask):
                with f.at(a=side*pi/2), f.at((i-(len(mask)-1)/2)*3.2,
                                            -self.W if side%2 else -self.D):
                    opening(f,c)
        vault(f,self.W,self.D)
        pavement(f,self.W,self.D)
        self.fitting(f)

    def trim(self, f, c):
        # The integrated wall already carries its own reveal.
        pass
