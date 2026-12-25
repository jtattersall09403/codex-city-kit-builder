"""Leaded crown glass. The glazing plate remains a single daylight component.
One UV chart per side, with physical cames on the exposed face. The
opposite side uses the same traced openings even when it is hidden.
"""
from math import ceil, floor, cos, sin, pi, hypot

def _grid(w,h,x,z,period,phase):
    # Pitch in the unwrapped quarry material. The signs also cover the
    # flipped V convention of the source image.
    a,b=7/period,4/period
    u,v=phase
    du,dv=a*x+u*7,b*z+v*4
    extent=.5*(a*w+b*h)
    count=0
    for i in range(floor(du+dv-extent),ceil(du+dv+extent)):
        for j in range(floor(du-dv-extent),ceil(du-dv+extent)):
            poly=[((i+j+s+t-2*u*7)/(2*a),(i-j+s-t-2*v*4)/(2*b)) for s,t in ((0,0),(0,1),(1,1),(1,0))]
            for k,o,limit in ((0,1,x-w/2),(0,-1,x+w/2),(1,1,z-h/2),(1,-1,z+h/2)):
                if not poly:break
                clipped=[]
                for A,B in zip(poly[-1:]+poly[:-1],poly):
                    p=(A[k]-limit)*o
                    q=(B[k]-limit)*o
                    if (p>=0)!=(q>=0):
                        t=p/(p-q)
                        clipped.append(tuple(a+(b-a)*t for a,b in zip(A,B)))
                    if q>=0:clipped.append(B)
                poly=clipped
            pts=list(dict.fromkeys((round(X,8),round(Z,8)) for X,Z in poly))
            if len(pts)<3:continue
            center=tuple(sum(v)/len(pts) for v in zip(*pts))
            yield i,j,pts,center

def _came(f,y,edge,side,crown):
    (x,z),(X,Z)=edge
    dx,dz=X-x,Z-z
    span=hypot(dx,dz)
    if span<.001:return
    ux,uz=dx/span,dz/span
    # A rolled crown with a flat return buried 3 mm into the glass.
    # Unequal elevations at crossings keep the two strips distinct.
    rings=[]
    for t in (-.001,.47*span,span+.001):
        m=1+.036*cos(11*x+19*(z+t))
        rings.append([(x+t*ux+dz0*uz*m,y+side*seat,z+t*uz-dz0*ux*m)
          for dz0,seat in ((-.0056,-.003),(.0056,-.003),(.0056,.0017),(.0044,crown-.0007),
                             (.0003,crown),(-.0043,crown-.0006),(-.0056,.0015))][::side])
    f.loft('iron',rings)

def _runs(x,z,w,h,period,shift):
    """Clip both families of lead lines to the visible plate. The original
    glass UV origin is preserved even on a cut or phase-shifted light."""
    a,b=7/period,4/period
    for sign in (-1,1):
        center=a*x+7*shift[0]+sign*(b*z+4*shift[1])
        span=.5*(a*w+b*h)
        for k in range(ceil(center-span),floor(center+span)+1):
            ox=(k-center)/a
            left=max(-w/2,ox-b*h/(2*a))
            right=min(w/2,ox+b*h/(2*a))
            if right-left<.012:continue
            yield ((x+left,z+sign*(ox-left)*a/b),
                   (x+right,z+sign*(ox-right)*a/b),sign)

def _leads(f,x,y,z,w,h,period,shift,side,bed):
    # The base is captured by the opaque plate. One length per diagonal
    # keeps the highlights continuous, with one leading strip riding
    # over the other at the soldered crossings.
    for (u,v),(U,V),sign in _runs(x,z,w,h,period,shift):
        size=hypot(U-u,V-v)
        dx,dz=(U-u)/size,(V-v)/size
        value=.0058 if sign>0 else .0045
        ring=((-.0052,value),(.0052,value)) if getattr(f,'lean',False) else ((-.0065,-.0007),(-.0017,value-.0006),(.0002,value),
              (.0019,value-.0005),(.0065,-.0007))
        rings=[[(u+dx*t+dz*j,y+side*q,v+dz*t-dx*j) for j,q in ring]
                for t in (0.,size)]
        for i in range(len(ring)-1):
            a,b=rings
            p=[a[i],a[i+1],b[i+1],b[i]][::-side]
            f.face('quarry',p,(-side*shift[0],shift[1]),[(-side*X,Z) for X,_,Z in p])
    if bed:
        # Seat the outermost clipped leads in a rebate behind the jamb.
        trim='iron' if f.faces.get('iron') or not f.faces.get('oak') else 'oak'
        for s in (-1,1):
            for X,Z,W,H in ((x+s*(w/2-.009),z,.018,h),(x,z+s*(h/2-.009),w-.033,.018)):
                if getattr(f,'lean',False):
                    # A lead's width in the corner of the rebate: its face.
                    Y=y+side*(bed+.006);f.face(trim,[(X+t*W/2,Y,Z+u*H/2) for t,u in ((-1,-1),(1,-1),(1,1),(-1,1))][::-side]);continue
                f.loft(trim,[[(X+t*W/2,Y,Z+u*H/2) for t,u in ((-1,-1),(1,-1),(1,1),(-1,1))]
                           for Y in sorted([y-side*.002,y+side*(bed+.006)],reverse=True)])

def pane(f,x,y,z,w,d,h,*,hit=False,visible=-1,shift=(0.,0.),period=1.62,bed=0.):
    """Rectangle with centre xyz and dimensions w d h. Visible face normal ±Y.
    Bed is the distance from glass face to the frame rebate. Use zero for
    panes already captured by the framing. Keep the same collision hull.
    """
    if visible not in (-1,1) or min(w,h,d,period)<=0:raise ValueError('invalid quarry section')
    if hit:f.hit(x,y,z,w,d,h)
    if getattr(f,'profile','source')=='game' and not f.lod:
        # Four corners and a small crown, tracked to the normal map.
        if getattr(f,'lean',False):
            for side in (-1,1):
                seq=[(x+w*u,z+h*v) for u,v in ((-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5))][::-side]
                f.face('quarry',[(X,y+side*d*.5,Z) for X,Z in seq],(-side*shift[0],shift[1]),[(-side*X,Z) for X,Z in seq])
            return _leads(f,x,y+visible*d*.5,z,w,h,period,shift,visible,bed)
        base=[(x+w*u,z+h*v) for u,v in ((-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5))]
        for (a,b),(A,B) in zip(base[-1:]+base[:-1],base):
            f.face('quarry',[(a,y+d*.5,b),(A,y+d*.5,B),(A,y-d*.5,B),(a,y-d*.5,b)])
            for side in (-1,1):
                seq=[(a,b),(A,B),(x,z)][::-side]
                f.face('quarry',[(X,y+side*(d*.5+(.002 if (X,Z)==(x,z) else 0)),Z) for X,Z in seq],
                       (-side*shift[0],shift[1]),[(-side*X,Z) for X,Z in seq])
        _leads(f,x,y+visible*d*.5,z,w,h,period,shift,visible,bed)
        return
    if f.lod:
        first=len(f.faces['quarry'])
        f.box('quarry',x,y,z,w,d,h)
        for j in range(first,len(f.faces['quarry'])):
            p,q,_=f.faces['quarry'][j]
            a,b,c=q[:3]
            # The rear chart mirrors X. Mirror the U offset too.
            back=(b[2]-a[2])*(c[0]-a[0])-(b[0]-a[0])*(c[2]-a[2])>0
            f.faces['quarry'][j]=p,q,(-shift[0],shift[1]) if back else shift
        return
    face=y+visible*d*.5
    edges={}
    for i,j,poly,(cx,cz) in _grid(w,h,x,z,period,shift):
        center=(cx,cz)
        # Scale the crown down at the narrow, cut perimeter quarries.
        radius=min(hypot(a[0]-cx,a[1]-cz) for a in poly)
        bow=min(.102*radius,.0027+.0011*cos(3.741*i+5.88*j))
        for start,stop in zip(poly[-1:]+poly[:-1],poly):
            if (stop,start) in edges:edges.pop((stop,start))
            else:edges[start,stop]=1
            for side in (-1,1):
                ys=y+side*d*.5
                seq=(start,stop,center)[::-side]
                point=[(X,ys+side*(bow if (X,Z)==center else 0),Z) for X,Z in seq]
                f.face('quarry',point,(-side*shift[0],shift[1]),[(-side*X,Z) for X,Z in seq])
            if start<stop:
                dx=stop[0]-start[0];dz=stop[1]-start[1]
                if abs(dx*dz)>1.e-8:
                    _came(f,face,(start,stop),visible,.0054 if dz>0 else .0044)
    for (u,v),(U,V) in edges:
        f.face('quarry',[(u,y+d*.5,v),(U,y+d*.5,V),(U,y-d*.5,V),(u,y-d*.5,v)])
    if bed:
        for s in (-1,1):
            f.box('iron',x+s*(w*.5-.009),face+visible*bed*.5,z,.018,bed+.013,h,.002)
            f.box('iron',x,face+visible*bed*.5,z+s*(h*.5-.009),w-.03,bed+.013,.018,.002)
