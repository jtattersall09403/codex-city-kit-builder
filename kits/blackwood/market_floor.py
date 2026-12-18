"""Rain edge for a run of covered shops. +Y towards shops, shop sill at z0."""
from functools import partial

PITCH=3.2
RILL=-3.253
BED=-.035
SEAT=.805
INSET=.044
# Host paving stays continuous at BED. The channel and its margins lie
# between these offsets from the shop face, even at a handed return.
PAVING=(RILL-.527,RILL+.513)

def edge(f):
    from settled_flags import inset
    # Each raised margin needs its own bed. The host paving is too far
    # below the inner arris for the thin inset skirt to reach it.
    for y,w,mat,z in ((-.343,.341,'basalt',.018),(.326,.305,'worn',.024)):
        f.box(mat,0,y,z-.048,PITCH,w,.096)
        with f.at(0,y,z):inset(f,PITCH,w,pitch=(.613,.53),stone=mat,seed=mat)
    for j in range(4):
        x=(j-1.5)*.80
        f.box('wet',x,0,.003,.801,.339,.027,.006)
        for s in (-1,1):
            f.box('patina',x,s*.151,.012,.798,.071,.047,.008)
    f.socket('fall',-1.6,0,.015)

def grate(f):
    # The two stone lips already carry a grate. Recess the iron rails
    # between them with an invert just above the channel stone.
    B=f.box
    B('shadow',0,0,.017,.592,.219,.012)
    for s in (-1,1):
        B('iron',0,s*.099,.026,.613,.038,.024,.003)
        B('iron',s*.285,0,.026,.04,.171,.024,.003)
        if not f.lod:
            for j in (-1,1):
                f.turn('bronze',j*.284,s*.099,[(.034,.013),(.042,.011)],7,game_error=.001)
    for j in range(-6,7):
        B('iron',j*.041,0,.028,.021,.176,.021,.003)

def outlet(f,hand=1):
    # Set the foot away from the pillar and towards the bay, with the
    # discharge over one end of the grate. Keep its centre clear to stand.
    with f.at(hand*SEAT):grate(f)
    # Keep the leader off a neighbouring stair coping. The back plate
    # still fits the gallery post and the bell seats on the rain rail.
    with f.at(hand*INSET):leader(f,hand)

def leader(f,hand):
    f.turn('bronze',0,.287,[(5.72,.061),(5.812,.071),(5.876,.132),(5.905,.151),
             (5.928,.151),(5.946,.127),(6.036,.125)],14,game_error=.0018)
    f.turn('bronze',0,.287,[(.273,.069),(.39,.069),(.4,.0505),(5.741,.0505)],12,game_error=.0012)
    # Tie into the actual front of the shaft, spandrel and gallery post.
    for i,z in enumerate((.56,1.531,2.95,3.27,4.52,5.579)):
        band=[(z-.045,.055),(z-.031,.069),(z+.03,.069),(z+.035,.056)]
        if (f.profile=='game' and i>1) or f.lod:band=band[1:3]
        f.turn('iron',0,.287,band,10,game_error=.0014 if i<2 else .0022)
        if i in (0,2,4):
            face=(.636,.624,.817)[i//2]
            f.box('iron',0,(face+.287)/2,z,.052,face-.287,.037,.005)
            # Sink the lower tail deeper into the curved shaft.
            thickness=.119 if not i else .071
            f.box('bronze',0,face-.0535+thickness/2,z,.116,thickness,.184,.009)
            f.socket('clamp',0,face,z)
    x=hand*(SEAT-INSET-.199)
    f.beam('bronze',(0,.287,.339),(x,.029,.134),.113,rounds=12)
    f.turn('iron',x,.029,[(.084,.076),(.113,.076),(.117,.067),(.186,.067)],12,game_error=.0014)
    f.hit(0,.277,2.73,.141,.184,5.35)
    f.socket('foot',hand*(SEAT-INSET),0,.038)
    f.socket('shoe',x,.029,.084)

def install(A,n):
    for j in range(n):A('MarketRill',(j+.5)*PITCH,RILL,BED)
    for i in range(0,n+1):
        if not i or i==n or i%3==0 and n-i>=2:
            A('MarketOutfallR' if i==n else 'MarketOutfall',i*PITCH,RILL,BED)

def register(lib):
    lib.update(MarketRill=edge,MarketOutfall=outlet,MarketOutfallR=partial(outlet,hand=-1))
