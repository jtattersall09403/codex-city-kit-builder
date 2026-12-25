"""Permanent original Thorn ledger shelf. Separate empty STAT, no animated object.

Three actual support boards, unique IDs and flat measured tops. The masonry
plinth, structural wood, corbels and decorative fittings are integral.
Local front is -Y; height datum is seated floor; metres.
"""
from functools import partial
import numpy as np
from math import pi,cos,sin

SIZES={'DresLedgerShelf':1.60,'DresLedgerShelfNarrow':1.32,'DresLedgerShelfCompact':1.08}
HEIGHTS={'ledger-low':.34,'ledger-middle':.86,'ledger-high':1.40}
DEPTH=.46
TOP=2.05

def surfaces(key):
    w=SIZES[key]
    # No contact in the two supporting piers, the back or the boards' bevel.
    x=w/2-.218;y0=-.17;y1=.157
    out=[]
    for name,z in HEIGHTS.items():
        out.append(dict(id=name,signature='STAT',supportZ=z,polygons=[[[-x,y0,z],[x,y0,z],[x,y1,z],[-x,y1,z]]],
                        surfaceThicknessMetres=.06,load='Ordinary loose books, small urns and ledgers; measured fit',
                        nativeReference=None,fixtureAnimation=None,movingParts=[],looseItems='native separately',
                        contactFrame='Local xyz metres; +Z up; -Y user side'))
    return out

def stock(f,w):
    if w not in SIZES.values():raise ValueError('use a measured shelf width')
    B=f.box
    d=DEPTH;side=w/2-.105;inside=w/2-.196
    # Retain measurable flat shelf tops, feet and exact supporting seats.
    def guide(material,before,packed):
        v=before.reshape(-1,3)
        if material in ('oak','cedar'):
            for z in list(HEIGHTS.values())+[TOP,1.98]:
                m=np.isclose(v[:,2],z,atol=1e-7);packed[m,2]=z
        if material in ('ashlar','freestone','patina','splash'):
            m=np.isclose(v[:,2],-.012,atol=1e-7);packed[m,2]=-.012

    def stone(mat,x,z0,z1,wide,depth=.42,y=.012,b=.007,hit=True):
        B(mat,x,y,(z0+z1)/2,wide,depth,z1-z0,b,hit,as_course=False)
    # Full bearing masonry plinth; two pier feet tied by lower stone.
    stone('splash',0,-.012,.094,w-.016,.432)
    stone('patina',0,.094,.178,w-.044,.41)
    stone('freestone',0,.178,.235,w-.068,.398)
    # Actual square-jointed piers. Four shoulders look like coursed ashlar
    # while all courses sit on the continuous physical base.
    for s in (-1,1):
        x=s*side
        stone('splash',x,-.012,.121,.21,.46)
        stone('patina',x,.121,.184,.199,.434)
        stone('freestone',x,.184,.241,.185,.416)
        # Continuous piers in structural segments; near bevels retain joints.
        stops=[.241,.575,.906,1.237,1.568,1.817]
        for j,(a,b) in enumerate(zip(stops[:-1],stops[1:])):
            stone('freestone' if j%3!=1 else 'patina',x,a,b,.174,.407,y=.007,b=.004)
        for a,b,t,dd in [(1.817,1.857,.19,.42),(1.857,1.921,.205,.432),(1.921,1.98,.21,.46)]:
            stone('freestone',x,a,b,t,dd,y=.0)
        # Inset-looking copper/jade decoration captured on the pier plane.
        y=-.1965
        def plate(mat,dx0,dx1,z0,z1,depth=0.003):
            B(mat,x+(dx0+dx1)/2,y-depth,(z0+z1)/2,dx1-dx0,.008,z1-z0,.001,as_course=False)
        for centre in (.56,1.42):
            for (a,b,lo,hi) in [(-.038,-.018,-.22,-.02),(-.039,.032,-.02,.002),(.012,.032,0,.19)]:
                plate('patina',a-.005,b+.005,centre+lo-.005,centre+hi+.005,.002)
                plate('bronze',a,b,centre+lo,centre+hi,.007)
        for z in (1.01,1.889):
            plate('patina',-.046,.046,z-.042,z+.042,.003)
            plate('bronze',-.034,.034,z-.031,z+.031,.007)
            plate('glaze',-.027,.027,z-.025,z+.025,.012)
        # Rear structural timber, interior jamb side: boards are tenoned into it.
        B('cedar',s*(inside+.015),.096,1.11,.057,.161,1.75,.006,True,exposed=True)
        # Large enough for the physical board support but sheltered from
        # the authored clear shelf polygon.
        for z in HEIGHTS.values():
            stone('freestone',s*(inside+.010),z-.151,z-.12,.104,.295,y=-.020,b=.004)
            stone('patina',s*(inside-.012),z-.12,z-.09,.149,.32,y=-.027,b=.004)
            stone('freestone',s*(inside-.025),z-.09,z-.06,.18,.34,y=-.027,b=.004)
    # Rear wood boards seated on lower plinth and captured by top rails.
    n=max(5,round((w-.36)/.15));xs=np.linspace(-inside-.008,inside+.008,n+1)
    for j,(a,b) in enumerate(zip(xs[:-1],xs[1:])):
        B('oak',(a+b)/2,.205,1.107,b-a-.002,.041,1.744,.002,True,exposed=True)
        if not f.lod:
            for z in (.275,.48,.99,1.53,1.925):
                f.slab('iron',[((a+b)/2+.0065*cos(i*pi/3),z+.0065*sin(i*pi/3)) for i in range(6)],.177,.014)
    # An inset stepped motif travels along the front timber face.
    def stepped(z,span,y,mat='bronze',scale=1,wide=False):
        nodes=[(-span/2,0),(-.21,0),(-.21,.009),(-.10,.009),(-.10,.019),(-.038,.019)]
        nodes+= [(-x,h) for x,h in nodes[::-1]]
        for p,q in zip(nodes[:-1],nodes[1:]):
            if p==q:continue
            a=(p[0],y,z+p[1]*scale);b=(q[0],y,z+q[1]*scale)
            def strip(material,w,d,yy):
                # Straight prism with no generic forged bevel tessellation.
                vx,vz=b[0]-a[0],b[2]-a[2];L=(vx*vx+vz*vz)**.5
                nx,nz=-vz/L*w/2,vx/L*w/2
                outline=[(a[0]-nx,a[2]-nz),(b[0]-nx,b[2]-nz),(b[0]+nx,b[2]+nz),(a[0]+nx,a[2]+nz)]
                f.slab(material,outline,yy,d)
            # Seat the rear of the bronze beyond the worked surface relief.
            # Increasing thickness about the old centre would also push the
            # visible line out of the jade setting. Keep the front fixed.
            tail=.006 if wide else .008
            strip(mat,.017 if wide else .008,(.010 if wide else .006)+tail,y+tail/2)
            if wide:strip('glaze',.008,.004,y-.006)
        B('bronze',0,y-.004,z+.019*scale,.078,.008,.036,.003,as_course=False)
        B('glaze',0,y-.010,z+.019*scale,.063,.008,.025,.002,as_course=False)
    # Three independent support boards. Front apron and back joints don't
    # protrude above the measured clear top polygon.
    for name,z in HEIGHTS.items():
        # Three exact rectangular load planks with shared unchamfered
        # functional top seams; grain/colour remain ordinary wood material.
        for y in (-.125,0,.125):
            a=inside+.066;lo=y-.0625;hi=y+.0625
            def ring(h):return [(-a,lo,h),(a,lo,h),(a,hi,h),(-a,hi,h)]
            # The distant generic loft projects square caps across the fibres.
            # Use the same long-grain chart in both cuts, with true end grain.
            from worked import loft_grain
            if not loft_grain(f,'oak',[ring(z-.06),ring(z)],(0,0),True):
                raise ValueError('invalid ledger plank')
            f.hit(0,y,z-.03,2*a,.125,.06)
        B('cedar',0,-.204,z-.037,2*(inside+.038),.043,.062,.004,True,exposed=True)
        stepped(z-.054,(w-.51)*.80,-.229)
        # Pegs are fitted only into the actual front end rails, outside top patch.
        for s in (-1,1):
            for h in (z-.017,z-.047):
                x=s*(inside+.015)
                if not f.lod:f.beam('bronze',(x,-.217,h),(x,-.235,h),.014,rounds=7)
                else:B('bronze',x,-.226,h,.013,.016,.013,.0,as_course=False)
        f.socket(name,0,-.015,z)
    # Real roof board; the upper sheet is fixed, upper surface not registered.
    B('oak',0,0,2.015,w,.46,.07,.004,True,exposed=True)
    B('cedar',0,-.214,1.935,w-.012,.042,.09,.004,True,exposed=True)
    stepped(1.916,w-.17,-.237,scale=2,wide=True)
    stepped(.109,w-.39,-.196,scale=2.4,wide=True)
    f.socket('standing-approach',0,-.76,0)
    for s in (-1,1):f.socket('stone-foot',s*side,0,0)
    f.normal_guides=[*getattr(f,'normal_guides',()),guide]

def makers():return {k:partial(stock,w=w) for k,w in SIZES.items()}
