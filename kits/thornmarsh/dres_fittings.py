"""Permanent, inert Dres writing and ledger counters, in metres.

Local origin is the seated floor station, -Y is the standing user's side.
The visible stock is one STAT. No native FURN/CONT, attached books, fake lid,
activation, or simulated marker is supplied. Every placed reference using the
stock needs a measured unobstructed support surface and real user approach.
"""
from math import pi
from functools import partial
import numpy as np

READING = 'DresReadingCounter'
LEDGER = 'DresLedgerCounter'
SIZES = {READING:(1.46,.76,.99),LEDGER:(1.24,.70,.99)}

def counter(f,width,depth,height=.99):
    """Two load-bearing panel supports, a rear tie and a flat book surface.

    The width changes the clear span, not the proportion of carved details.
    The stone foot overlaps below nominal base by 12 mm for a seated tile.
    """
    if not 1.19 <= width <= 1.50 or not .69 <= depth <= .77 or height != .99:
        raise ValueError('Unproved counter dimensions')
    B=f.box
    topz=height;side=width/2-.235
    def bearing_and_inlay(material,before,packed):
        # The ordinary tools add a millimetric carved relief. The planar
        # support datum has a special functional tolerance: freeze the top
        # face, then leave all other surfaces/materials to normal relief.
        old=before.reshape(-1,3)
        if material=='oak':
            face=np.isclose(old[:,2],topz,atol=1e-7)
            packed[face,2]=topz
        # Pin deliberate flush inlay and its carrier to their individual
        # pre-relief slope, avoiding different material displacement
        # burying a gold edge or raising it off the support.
        if material in ('freestone','patina','bronze','glaze'):
            t=(old[:,2]-.178)/(.690-.178)
            ws=.300-.071*t;ds=depth-.188-.067*t
            front=.024-ds/2
            legal=(t>=.005)&(t<=.995)
            frontmask=legal&(old[:,1]<=front+.001)&(old[:,1]>=front-.009)
            packed[frontmask,:3]=old[frontmask]
            for s in (-1,1):
                outer=s*(side+ws/2)
                dd=s*(old[:,0]-outer)
                mask=legal&(dd>=-.001)&(dd<=.009)
                packed[mask,:3]=old[mask]
    f.normal_guides=(*getattr(f,'normal_guides',()),bearing_and_inlay)
    # Grounded piers. Each lower slab carries the next over its full stem.
    for s in (-1,1):
        x=s*side
        for z0,z1,w,d,y,mat in (
                (-.012,.113,.348,depth-.148,.012,'patina'),
                (.113,.178,.307,depth-.18,.018,'freestone'),
                (.690,.765,.263,depth-.188,.024,'freestone'),
                (.765,.826,.344,depth-.114,.008,'patina')):
            B(mat,x,y,(z0+z1)/2,w,d,z1-z0,.008,True,as_course=False)
        # Battered carved piers. Every motif is in the slope's actual
        # plane, with shallow raised rims and corner bevels; no floating
        # decorative strips cross the taper. Keep the exact silhouette in mid.
        base,cap=.178,.690
        def profile(z):
            t=(z-base)/(cap-base)
            return .300-.071*t, depth-.188-.067*t
        def ring(z,ex=0):
            w,d=profile(z);w/=2;d/=2
            c=.012 if not f.lod else .006
            w-=ex;d-=ex
            return [(x+a,.024+b,z) for a,b in (
                (-w+c,-d),(w-c,-d),(w,-d+c),(w,d-c),
                (w-c,d),(-w+c,d),(-w,d-c),(-w,-d+c))]
        f.loft('freestone',[ring(base,.002),ring(base+.009),ring(cap-.008),ring(cap,.002)])
        for lo,hi in zip((base,.349,.520),(.349,.520,cap)):
            w,d=profile(lo)
            f.hit(x,.024,(lo+hi)/2,w,d,hi-lo)
        def motif(side):
            # Map local painted/carved face at the TRUE tapered profile.
            def point(u,z,offset):
                w,d=profile(z)
                if side==0:return (x+u,.024-d/2-offset,z)
                if side==s:return (x+s*(w/2+offset),.024+s*u,z)
            def plate(mat,u0,u1,z0,z1,offset=.004):
                q=[point(u,z,offset) for u,z in ((u0,z0),(u1,z0),(u1,z1),(u0,z1))]
                # Front faces -Y; outward side uses the signed Y axis.
                f.face(mat,q)
            scale=1 if side==0 else 1.5
            # Broad patinated channel and narrower bronze line live on
            # each flat face and share the same stepped visual language.
            segments=[(-.067,-.030,.305,.426),(-.067,.034,.426,.465),(.002,.034,.465,.570),
                      (.002,.071,.570,.604)]
            for u0,u1,z0,z1 in segments:
                u0*=scale;u1*=scale
                plate('patina',u0,u1,z0,z1,.003)
                shrink=.005
                plate('bronze',u0+shrink,u1-shrink,z0+shrink,z1-shrink,.005)
            # Inlaid main tile at the foot, supported by the same plane.
            plate('patina',-.072*scale,.072*scale,.213,.317,.003)
            plate('bronze',-.062*scale,.062*scale,.221,.309,.005)
            plate('glaze',-.053*scale,.053*scale,.229,.301,.007)
        motif(0);motif(s)
        # Cap shoulder glazed bound inset. It is carried by the top
        # courses; ordinary walking contact remains the pier hulls.
        front=.008-(depth-.114)/2
        B('patina',x,front-.006,.794,.118,.012,.049,.004,as_course=False)
        B('bronze',x,front-.014,.794,.104,.006,.042,.003,as_course=False)
        B('glaze',x,front-.019,.794,.090,.007,.031,.002,as_course=False)
        if not f.lod:
            for dx in (-.048,.048):
                f.beam('bronze',(x+dx,front-.019,.794),(x+dx,front-.025,.794),.009,rounds=6)
    # Structural rear tie, captured by both piers at its ends.
    B('cedar',0,depth/2-.137,.715,width-.46,.118,.09,.009,True)
    for s in (-1,1):
        # Stone corbel tucked at the bearing shoulder, no unsupported face.
        B('freestone',s*(side-.109),.035,.748,.169,depth-.237,.078,.009,as_course=False)
    # Load-bearing apron and slab. Both broad support shoulders seat
    # exactly to .826 m. Oak is divided into square-ended planks with
    # flat top faces, identical near/mid support height.
    for y in (-depth/2+.085,depth/2-.085):
        B('cedar',0,y,.866,width-.112,.114,.085,.007,True)
    # Short central apron leaves the two carved cap shoulders in view.
    # It closes the actual span under the load-bearing front rail.
    apron=depth/2-.093
    span=2*(side-.09)
    for end in (-1,1):
        B('cedar',end*span/3,-apron,.838,span/3,.067,.112,.006,True)
    B('cedar',0,-apron,.854,span/3,.067,.080,.005,True)
    B('bronze',0,-apron-.034,.822,span/3,.008,.011,.002,as_course=False)
    for s in (-1,1):
        B('bronze',s*span/3,-apron-.034,.790,span/3,.008,.012,.002,as_course=False)
        B('bronze',s*span/6,-apron-.034,.806,.011,.008,.029,.002,as_course=False)
    B('oak',0,0,.890,width-.045,depth-.044,.065,.006,True)
    # The uninterrupted planks share their square seams. Long outer
    # edges have actual bevels only 4 mm wide. Keep the same outline in mid.
    for j in (-1,0,1):
        w=width-.006;d=(depth-.008)/3
        y=j*d
        def ring(z,a):
            return [(-w/2+a,y-d/2+a,z),(w/2-a,y-d/2+a,z),
                    (w/2-a,y+d/2-a,z),(-w/2+a,y+d/2-a,z)]
        f.loft('oak',[ring(.9225,.003),ring(topz-.004,0),ring(topz,.004)] if not f.lod else [ring(.9225,0),ring(topz,0)])
    f.hit(0,0,(.9225+topz)/2,width-.006,depth-.008,topz-.9225)
    # Captured continuous moulding, narrow edge strips, two rounded
    # peened pins at each end. No loose ornaments over the support top.
    for front in (-1,1):
        B('cedar',0,front*(depth/2-.024),.950,width,.048,.053,.006)
        for x in (-side,side):
            B('bronze',x,front*(depth/2-.004),.947,.049,.012,.026,.003,as_course=False)
            if not f.lod:
                f.beam('bronze',(x,front*(depth/2-.001),.947),(x,front*(depth/2+.008),.947),.020,rounds=7)
    for s in (-1,1):
        B('cedar',s*(width/2-.018),0,.950,.036,depth-.01,.050,.005)
    f.socket('support-writing-top',0,0,topz)
    f.socket('standing-approach',0,-depth/2-.504,0)
    for s in (-1,1):
        f.socket('stone-foot',s*side,.012,0)

def makers():
    return {k:partial(counter,width=d[0],depth=d[1],height=d[2]) for k,d in SIZES.items()}

def surface(key):
    w,d,h=SIZES[key]
    # Exclude outer bevel, end trim and thin plank grooves. Three finite
    # support polygons permit exactly named book and ink placements.
    t=(d-.008)/3;half=w/2-.025
    polygons=[[[a,b,h] for a,b in [(-half,j*t-t/2+.012),(half,j*t-t/2+.012),
                 (half,j*t+t/2-.012),(-half,j*t+t/2-.012)]] for j in (-1,0,1)]
    return dict(id='writing-top',signature='STAT',supportZ=h,polygons=polygons,
                surfaceThicknessMetres=.0675,load='small ordinary books and writing implements only',
                nativeReference=None,fixtureAnimation=None,movingParts=[],looseItems='native separately',
                contactFrame='local xyz metres; +Z up; -Y reader side')
