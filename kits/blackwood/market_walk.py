"""Street-facing arcade at a terrace. Datum is the ground shop sill.
The masonry arcade carries a sheltered, continuous upper gallery.
Each plot receives a real casement, shared by the paired room specification.
"""
from math import atan2,pi,hypot
import numpy as np

RAIL=-2.329
def rail(f,length):
    B=f.box
    for z,w,h in ((.178,.137,.127),(.991,.159,.123),(1.073,.184,.055)):
        B('oak',0,0,z,length-.166,w,h,.009)
    f.hit(0,0,.553,length,.172,1.11)
    for s in (-1,1):
        f.beam('cedar',(-length/2+.093,s*.035,.594-.362*s),
               (length/2-.093,s*.035,.594+.362*s),.093,.071,.009)
    if not f.lod:
        for x in (-length/2+.14,0,length/2-.14):
            for z in ((.587,) if not x else (.212,.992)):
                f.beam('bronze',(x,-.082,z),(x,-.109,z),.047,rounds=8)

def top(f):
    """One 3.2 m bay spanning the arcade, with its left jamb and handrail."""
    B=f.box
    import roofing
    # Bear on springing wall and opposite ledger. Overlap the deck edge in
    # the masonry rebate, leaving the floor flush at the casement.
    B('oak',0,-.078,3.112,3.192,.221,.226,.014)
    for i in range(5):
        x=(i-2)*.64
        f.beam('oak',(x,-2.527,3.222),(x,.056,3.222),.147,.191,.011)
    # Rebate the flooring into a continuous weather bed. It covers the
    # butt joints between adjacent bays and the wet front edge.
    B("oak",0,-1.257,3.282,3.219,2.617,.049,.004)
    for j in range(14):
        y=.017-.183*(j+.5)
        B('drift',0,y,3.346,3.198,.181,.104,.007)
        if not f.lod and j in (0,4,9,13):
            for x in (-1.28,0,1.28):
                f.turn('iron',x,y,[(3.387,.014),(3.401,.014),(3.403,.012)],6)
    f.hit(0,-1.26,3.272,3.20,2.579,.252)
    B('oak',0,RAIL,6.013,3.197,.231,.235,.014)
    B('oak',0,-2.796,5.978,3.199,.142,.174,.012)
    post(f,-1.6)
    B('oak',0,RAIL,3.958,.16,.167,1.241,.011)
    B('bronze',0,RAIL,4.559,.21,.207,.066,.009)
    for x in (-.8,.8):
        with f.at(x,RAIL,3.403):rail(f,1.6)
    length=hypot(2.612,.582)
    axes=np.array(((1,0,0),(0,2.612/length,-.582/length),(0,.582/length,2.612/length)))
    with f.at(0,-2.887,6.203,axes=axes):
        roofing.sheet(f,3.2,length,thickness=.105)
        for i in range(6):
            f.beam('oak',((i-2.5)*.533,-.029,-.144),((i-2.5)*.533,length+.081,-.144),.126,.152,.009)
    f.socket('gutter',0,-2.966,6.097)
    f.socket('walk',0,-1.109,3.407)

def post(f,x):
    B=f.box
    B('oak',x,RAIL,4.626,.211,.214,2.806,.014,True)
    for z,w,d in ((3.547,.287,.293),(3.661,.237,.246),(5.797,.274,.276)):
        B('oak',x,RAIL,z,w,d,.156,.012)
    for z in (3.536,4.371,5.712):
        B('iron',x,RAIL,z,.219 if z>3.7 else .299,.223 if z>3.7 else .308,.062,.005)
    f.beam('cedar',(x,RAIL,5.271),(x,RAIL+.813,6.149),.163,.137,.008)
    for side in (-1,1):
        # The transverse kneebrace points into the bay. The partner is
        # carried on the neighbouring beam, including the last end.
        if x<0 and side<0 or x>0 and side>0:continue
        f.beam('oak',(x,RAIL,5.396),(x+side*.611,RAIL,5.982),.149,.124,.011)

def return_end(f,hand):
    x=hand*1.6
    if hand>0:
        post(f,x)
        from streets import order
        with f.at(x,-2.374,-.088):order(f,2.214,'freestone')
    f.box('oak',x,-.119,3.957,.195,.204,1.237,.012)
    with f.at(x,(RAIL-.119)/2,3.403,pi/2):rail(f,-.119-RAIL)
    f.beam('cedar',(x,-2.901,6.128),(x,-.297,6.721),.159,.193,.01)

def stall(f):
    """Fixed shutters below a sale ledge, leaving the public aisle clear."""
    B=f.box
    for x in (.92,-.92):
        B('damp',x,0,.018,.266,.53,.245,.016)
        B('oak',x,0,.438,.172,.416,.769,.011)
    for i in range(12):
        x=(i-5.5)*.151
        B('drift',x,-.186,.395,.148,.067,.788,.006)
    for z in (.067,.699):
        B('oak',0,-.221,z,2.07,.116,.137,.01)
    for i in (-1,0,1):B('oak',0,i*.209,.827,2.266,.205,.103,.011)
    for x in (-.92,.92):
        B('iron',x,-.026,.861,.066,.657,.049,.005)
        for y in (-.24,.24):f.turn('bronze',x,y,[(.875,.018),(.89,.017),(.895,.009)],8)
    f.hit(0,0,.374,2.254,.627,.994)
    f.socket('counter',0,0,.892)

def register(lib):
    import market_floor
    market_floor.register(lib)
    lib.update(MarketWalk=top,MarketL=lambda f:return_end(f,-1),
               MarketR=lambda f:return_end(f,1),MarketStall=stall)

def street(A,n,stalls=(),lamps=(),growth=(),*,drainage=False):
    """One run. Origin at the left corner of the shopfront. +Y into the house."""
    if type(n)!=int or n<2:raise ValueError('at least two full bearings required')
    for seq in (stalls,lamps,growth):
        if any(type(x)!=int or not 0<=x<n for x in seq) or len(set(seq))!=len(seq):
            raise ValueError('invalid or repeated market bay')
    if type(drainage)!=bool:raise ValueError("drainage flag required")
    if drainage:
        import market_floor
        market_floor.install(A,n)
    for j in range(n):
        x=(j+.5)*3.2
        A('Colonnade',x,-2.374,-.088)
        A('MarketWalk',x)
        A('RainRail',x,-2.966,6.097)
        if j in stalls:A('MarketStall',x,-2.392)
        if j in growth:A('Ivy',x+.955,-2.792,3.19,0,.35,.72,.81)
        if j in lamps:A('WallLamp',x-.996,-.031,2.977)
    A('MarketL',1.6)
    A('MarketR',3.2*n-1.6)

def row(A,plots,knots,*,stalls=(),lamps=(),growth=(),drainage=False,**options):
    """Fit the upper doors and a continuous front walk to one terrace row.
    Number frontage bays from zero across all plots. Reserve each entry bay.
    The caller supplies both paving and the route to the rear public passage.
    """
    import terrace_row
    n=0
    for plot in plots:
        if plot.get('gallery',True) is not True:
            raise ValueError('a market row requires one upper opening per plot')
        width=plot['width']
        if n+width//2 in stalls:
            raise ValueError('counter conflicts with shop approach')
        n+=width
    if any(type(i)!=int or not 0<=i<n for seq in (stalls,lamps,growth) for i in seq) or any(
            len(set(seq))!=len(seq) for seq in (stalls,lamps,growth)):
        raise ValueError('invalid or repeated market bay')
    bays=terrace_row.row(A,plots,knots,gallery=True,**options)
    street(A.child([0,-3.2,0,0],'Portico'),n,stalls,lamps,growth,drainage=drainage)
    return bays
