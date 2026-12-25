"""Opt-in Thorn reed street eave. Metres, street -Y, post tangent Y=0.
Open bay only. The wall and remaining roof beyond y=1.35 belong to the host.
"""
from math import ceil,cos,hypot,isfinite,pi,sin,tau
import numpy as np
from thatching import _reed


def _wrap(f,x,z,n=3):
    # Low-sided continuous winding. End rings lie under the post skin.
    side=8 if f.lod else 12
    section=[(0,.123)]
    if f.lod:
        section += [(.011,.159),(.041*n-.011,.159)]
    else:
        for i in range(n):
            section.extend([(.041*i+.002,.144),(.041*i+.019,.164),(.041*i+.034,.159)])
    section.append((.041*n,.123))
    last=None
    for lift,r in section:
        ring=[(x+r*cos(tau*j/side),.14+r*sin(tau*j/side),z+lift) for j in range(side)]
        if last:
            for j in range(side):
                a,b=tau*.154*(j-1)/side,tau*.154*j/side
                f.face('cord',[last[j-1],last[j],ring[j],ring[j-1]],
                       uv=[(a,prev),(b,prev),(b,lift),(a,lift)])
        last,prev=ring,lift
    if not f.lod:
        _reed(f,'cord',[(x-.055,-.009,z+.008),(x,-.023,z+.055),(x+.055,-.009,z+.041*n-.005)],.015,5)


def _fork(f,x,direction,plate):
    # A flared knee, cut flat at the head and seated against the post.
    # The second knee supports the projecting rafter.
    for angle,run,side in [(0,.66,direction),(-pi/2,.575,1)]:
        with f.at(x,.14,plate,a=angle):
            bands=[(.108,-.61,-.27),(.22,-.43,-.18),(.36,-.26,-.082),
                   (run-.145,-.178,0),(run,0,0)]
            if angle:
                bands=[(.108,-.61,-.27),(.22,-.39,-.12),(.36,-.14,.089),
                       (run-.145,-.018,.24),(run,.24,.24)]
            if f.lod:
                bands=[bands[k] for k in (0,2,3,4)]
            for (u,b,t),(v,B,T) in zip(bands,bands[1:]):
                outline=[(side*u,b),(side*v,B)]
                if T>B:outline.append((side*v,T))
                outline.append((side*u,t))
                f.slab('drift',outline[::side],0,.142)
            if not f.lod and angle==0:
                # Recess colour along the front cheek. A narrow line echoes
                # the curved knee rather than a painted sign.
                pts=[(.147,-.396),(.23,-.318),(.3,-.211),(.398,-.119),(.465,-.069)]
                for (u,z),(v,h) in zip(pts,pts[1:]):
                    f.face('straw',[(side*u,-.073,z),(side*v,-.073,h),
                                    (side*v,-.073,h+.018),(side*u,-.073,z+.018)][::side])


def _roof(f,width,height,stations):
    h=height-1.06
    # Rafter top rises 0.32 m/m. Flat heel from -0.58 to +0.28 on plate.
    def bed(y):
        return h+.14+.32*(y+.58)
    for x in stations:
        outline=[(-.58,h),(.28,h),(1.35,bed(1.35)-.17),
                 (1.35,bed(1.35)),(-.58,bed(-.58))]
        with f.at(x,0,0,a=pi/2):
            f.slab('drift',outline,0,.138)
    # Clockwise from soffit in the direction of increasing Y, then back up
    # the roof surface toward the street. Sheaves share one continuous heel.
    profile=[(-.58,bed(-.58)),(1.35,bed(1.35)),(1.35,height-.038),
             (.67,bed(.67)+.254),(.05,bed(.05)+.261),(-.43,bed(-.43)+.288),
             (-.609,bed(-.58)+.277),(-.719,bed(-.58)+.228),
             (-.767,bed(-.58)+.153),(-.762,bed(-.58)+.074),
             (-.708,bed(-.58)+.017)]
    if f.lod:profile=[profile[i] for i in (0,1,2,5,7,9,10)]
    n=max(7,round(width/.238))
    cuts=np.linspace(-width/2,width/2,n+1)
    # Meter-developed V follows the curved fibre direction around the nose.
    v=np.r_[0,np.cumsum([hypot(y-Y,z-Z) for (y,z),(Y,Z) in zip(profile,profile[1:]+profile[:1])])]
    def section(x,lift):
        return [(x,y-(lift*.55 if y<-.61 else 0), z+(lift if i>=2 else 0))
                for i,(y,z) in enumerate(profile)]
    rows=[]
    for i,x in enumerate(cuts):
        rows.append(section(x,0))
        if not f.lod and i<n:
            rows.append(section((x+cuts[i+1])/2,.021+.009*sin(i*3.1+.39)))
    for left,right in zip(rows,rows[1:]):
        u,U=left[0][0],right[0][0]
        for j in range(len(left)):
            k=(j+1)%len(left)
            f.face('rush',[left[j],left[k],right[k],right[j]],
                   uv=[(u,v[j]),(u,v[j+1]),(U,v[j+1]),(U,v[j])])
    # Triangulate cheeks about an interior point, keeping nose facets separate.
    for sign,ring in [(-1,rows[0]),(1,rows[-1])]:
        centre=(ring[0][0],-.4,bed(-.4)+.124)
        for j in range(len(ring)):
            f.face('rush',[centre,ring[j-1],ring[j]][::sign])
    for i in range(1,n,3):
        # Double rope turns at the thick folded lip. The return bites into
        # the backing sheaf, beneath the eave.
        for dx in ([0] if f.lod else [-.021,.021]):
            x=cuts[i]+dx
            path=[(x,.55,bed(.55)+.243),(x,.06,bed(.06)+.281),
                  (x,-.43,bed(-.43)+.305),(x,-.62,bed(-.58)+.293),
                  (x,-.735,bed(-.58)+.239),(x,-.788,bed(-.58)+.152),
                  (x,-.782,bed(-.58)+.061),(x,-.716,bed(-.58)-.002),
                  (x,-.58,bed(-.58)-.014),(x,-.37,bed(-.37)+.017)]
            _reed(f,'cord',path,.028 if f.lod else .022,4 if f.lod else 5,guide=(1,0,0))
    # Broad collision strip protects overhead canopy, leaving the street clear.
    f.hit(0,-.08,bed(-.58)+.158,width,1.28,.308)
    f.hit(0,.955,height-.297,width,.79,.515)


def build(f,width=4.0,height=4.0):
    """Open framed eave test. No invented wall, sill, door, floor or occupier."""
    if not(isfinite(width) and isfinite(height) and 3.15<=width<=4.6 and 3.75<=height<=4.5):
        raise ValueError('Eave needs width 3.15–4.6 m, height 3.75–4.5 m')
    plate=height-1.30
    end=width/2-.24
    for direction in (-1,1):
        x=-direction*end
        sides=8 if f.lod else 12
        rings=[[(x+.14*cos(tau*j/sides),.14+.14*sin(tau*j/sides),z)
                for j in range(sides)] for z in (0,plate)]
        f.loft('drift',rings)
        f.hit(x,.14,plate/2,.28,.28,plate)
        for z in (.19,plate-.79):
            _wrap(f,x,z)
        _fork(f,x,direction,plate)
    f.beam('drift',(-width/2,.14,plate+.12),(width/2,.14,plate+.12),.24,.28,hit=True)
    _roof(f,width,height,np.linspace(-end,end,5))
