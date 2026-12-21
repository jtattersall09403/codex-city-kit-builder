"""Deep return above the original Thorn walk. Dimensions in metres.

The large and small cuts share a pitched roof, intersected against the actual
folded roof stations. No wall, moving leaf, light or ridge lantern is removed.
"""
from functools import partial
from math import pi
import numpy as np

import house


class Cut:
    front = -2.385
    frame = -1.721

    def __init__(self, temple):
        self.temple = temple
        self.depth = 2 if temple else 3
        self.run = self.depth*house.BAY/2 + .591
        self.width = 2.22 if temple else 3.78  # half span
        self.peak = 3.18 if temple else 5.12
        self.post = 1.281 if temple else house.BAY-1.281
        self.stop = self.depth*house.BAY/2 - (1.23 if temple else .55)
        self.grade = (self.peak-self.host(self.stop)+.28)/(self.stop-self.front)

    def host(self, y):
        """Under-tile datum of the running stock, linear within each plate."""
        n = self.depth*2
        v = np.clip((self.run-.591-y)/self.run, 0., 1.)*n
        k = min(n-1,int(v))
        def z(j):
            t = j/n
            return .094+house._rise(self.run,False)*(1-t)*(1-.406*t)
        return z(k)+(v-k)*(z(k+1)-z(k))

    def roof(self, x, y):
        t = abs(x)/self.width
        # Sweep upward at the peak. Keep the drip clear of the old eave.
        drop = self.peak - .42 - abs(self.front)*self.grade
        return self.peak-drop*t*(1+.32*(1-t))-(y-self.front)*self.grade

    def end(self, x):
        # Finish the plate below the old pantiles. The exposed valley follows
        # the actual intersection, independent of LOD. Leave the lantern clear.
        lo,hi = 0.,self.stop
        for _ in range(22):
            y=(lo+hi)/2
            if self.roof(x,y)>self.host(y)-.28:
                lo=y
            else:
                hi=y
        return hi


def _cover(f, c):
    front=c.front
    mat='patina' if not c.temple else 'ivory'
    for sign in (-1,1):
        n=6 if c.temple else 9
        for j in range(n):
            x,X=sign*c.width*j/n, sign*c.width*(j+1)/n
            a,b=c.end(x),c.end(X)
            # Contiguous four-corner weatherboards across the converging valley.
            xy=[(x,front),(X,front),(X,b),(x,a)][::sign]
            f.loft('smoked',[[(u,y,c.roof(u,y)+z) for u,y in xy] for z in (-.195,0)])
            f.loft('smoked',[[(u,y,c.roof(u,y)+z+(.068 if u==X else .008))
                               for u,y in xy] for z in (-.081,0)])
            # The rain baffle and exposed rake are distinct courses.
            for y,dz,w,m in ((front,.012,.241,mat),(front+.044,-.224,.19,'oak')):
                f.beam(m,(x,y,c.roof(x,y)+dz),(X,y,c.roof(X,y)+dz),w,w,.016)
            if not f.lod:
                # Sloping bars follow each fold and bury their last ends.
                f.beam('smoked',(X,front,c.roof(X,front)+.066),
                       (X,b,c.roof(X,b)+.066),.102,rounds=7)
                f.beam('bronze',(x,front-.122,c.roof(x,front)+.043),
                       (X,front-.122,c.roof(X,front)+.043),.045,rounds=6)
            # Follow the full fall line. A box built across the rake
            # first shears away from the adjacent strip on a graded roof.
            # Both long edges now meet the next plate along the full run.
            along=np.array([0.,1.,-c.grade])
            along/=np.linalg.norm(along)
            across=np.array([X-x,0,c.roof(X,front)-c.roof(x,front)])
            normal=np.cross(across,along)*sign
            normal/=np.linalg.norm(normal)
            axes=np.column_stack((np.cross(along,normal),along,normal))
            points=np.array([(u,y,c.roof(u,y)-.064) for u,y in xy])@axes
            lower,upper=points.min(0),points.max(0)
            # Keep the lower corner behind the bronze lip. The outer
            # diagonal of a bounding rectangle can exceed the drip line.
            lower[1]=max(lower[1],max((front-.135-axes[1,0]*u-axes[1,2]*v)/along[1]
                                       for u in (lower[0],upper[0])
                                       for v in (lower[2]-.0815,upper[2]+.0815)))
            centre=axes@((lower+upper)/2)
            u=(x+X)/2
            with f.at(*centre,axes=axes):
                f.hit(0,0,0,upper[0]-lower[0],upper[1]-lower[1],.163)
            # A closed front, inset behind the extended verge.
            y=c.frame
            poly=[(x,-.055),(X,-.055),(X,c.roof(X,y)-.106),(x,c.roof(x,y)-.106)]
            f.slab('ochre' if c.temple else 'plaster',poly[::sign],y,.226)
            h = min(c.roof(x,y),c.roof(X,y))-.106
            f.hit(u,y,h/2,abs(X-x),.21,h)
            if j and not f.lod:
                f.box('oak',x,y-.114,h*.5,.073,.085,h+.095,.007)
        # Deep returned soffit and brackets tie the eaves to the walk posts.
        x=sign*c.width
        y=c.end(x)
        f.beam('oak',(x,front,c.roof(x,front)-.205),(x,y,c.roof(x,y)-.205),
               .208,.234,.013)
        with f.at(x=sign*(c.width-.15),a=pi/2):
            f.slab('oak',[(c.frame,-.05),(.015,-.05),(.015,.338),
                          (c.frame,c.roof(x,c.frame)-.119)],0,.176)
        p=sign*c.post
        # Follow the existing column shafts up through the walk roof.
        f.box('oak',p,c.frame,-2.077,.242,.247,4.609,.021,hit=True)
        f.box('patina',p,c.frame,-.176,.381,.386,.226,.013)
        f.beam('oak',(p,c.frame,-1.534),(x*.91,c.frame,.014),.19,.192,.016)
        f.beam('oak',(p,c.frame,-.283),(p,.036,.131),.192,.245,.015)
        tip=.586 if c.temple else .822
        base=.704
        f.beam(mat,(sign*base,front,c.roof(base,front)),(-sign*tip,front,c.peak+1.12),
               .201,.219,.019)
        f.beam('bronze',(-sign*tip*.76,front,c.peak+.86),
               (-sign*tip*1.14,front,c.peak+1.32),.124,.141,.01)
    f.box('oak',0,c.frame,.014,c.width*2,.342,.291,.015,hit=True)
    f.beam(mat,(0,front-.137,c.peak+.082),(0,c.stop,c.roof(0,c.stop)+.082),
           .312,rounds=11)
    _light(f,c)


def _light(f,c):
    """Tall nested light and braces over the open central bay."""
    y=c.frame-.17
    w=c.post-.163
    m='bronze' if c.temple else 'ivory'
    # Triangle sits on the tie. Deep jambs extend down to the walk.
    h=c.roof(0,y)-.554
    f.slab('amber', [(-w,.127),(w,.127),(0,h)],y,.078)
    for s in (-1,1):
        x=s*c.post
        f.beam(m,(x,y,-.088),(0,y,h+.305),.196,.228,.016)
        f.beam('oak',(x,y,-1.976),(0,y,h*.433),.192,.216,.014)
        f.box(m,x,y,-1.938,.143,.108,4.088,.011)
    for i in range(-3,4):
        x=i*w/4
        z=h*(1-abs(i)/4)+.031
        f.box('oak',x,y-.065,(z+.067)/2,.091,.106,z-.06,.008)
    for j in range(1,6):
        z=.128+(h-.128)*j/6
        width=2*w*(1-j/6)+.059
        if f.lod:
            # Keep the bronze across the amber at the distance switch.
            # Return both edges to the glass so the shadow stays attached.
            x=width/2
            v,back=y-.1265,y-.038
            f.face('bronze',[(-x,v,z-.024),(x,v,z-.024),(x,v,z+.024),(-x,v,z+.024)])
            for sign in (-1,1):
                top=z+sign*.024
                f.face('bronze',[(-x,v,top),(x,v,top),(x,back,top),(-x,back,top)][::sign])
        else:
            f.box('bronze',0,y-.086,z,width,.081,.048,.006)


def dress(lib,put,b):
    temple=b['style']=='temple'
    if b['style'] not in ('temple','palace') or (b['w'],b['d'],b['levels'])!=(
            (3,2,2) if temple else (5,3,2)):
        raise ValueError('The high gable requires its matching two-storey porch and roof')
    key='TmSanctuaryGable' if temple else 'TmPetitionGable'
    lib.setdefault(key, partial(_cover,c=Cut(temple)))
    put(key,0,-b['d']*house.BAY/2,2*house.RISE,0)
