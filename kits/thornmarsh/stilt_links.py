"""Fitted boardwalk end caps, quay bridge landing and shore platform.
Local zero is finished walk; caller owns surveyed terrain and scene.
Reuse reed_stilt board field and pile stock; no change to historic recipes.
"""
from math import ceil,isfinite,pi
import numpy as np
from reed_stilt import _boards,_pile,EMBED
from settled_flags import floor

def support_stations(width,length,rows=None):
    """3+ cross-pile lines, ≤3.15m spans, one row for short end caps."""
    if not all(map(isfinite,(width,length))) or not (3<=width<=9 and .75<=length<=9):
        raise ValueError('Unproved landing dimensions')
    n=rows or max(2,ceil((width-.48)/3)+1)
    xs=np.linspace(-width/2+.24,width/2-.24,n)
    if length<1.0: ys=[0.]
    else:ys=np.linspace(-length/2+.27,length/2-.27,max(2,ceil((length-.54)/3.15)+1))
    return [(float(x),float(y)) for y in ys for x in xs]

def end_lock(f,width,length,thickness,materials,*,edges=('x','y')):
    """Keep exact fitting boundary through shared relief, as reed_stilt."""
    org,axes=f.org.copy(),f.R.copy()
    def lock(material,before,rows):
        if material not in materials:return
        local=(before.reshape(-1,3)-org)@axes
        for dim,half,edge in ((0,width/2,'x'),(1,length/2,'y')):
            if edge not in edges:continue
            on=(np.abs(np.abs(local[:,dim])-half)<1.e-5)&(local[:,2]>=-thickness-.001)&(local[:,2]<=.002)
            if on.any():
                q=rows[on,:3].astype(float)
                drift=((q-org)@axes)[:,dim]-local[on,dim]
                rows[on,:3]=q-drift[:,None]*axes[:,dim]
    vars(f).setdefault('normal_guides',[]).append(lock)

def landing(f,*,width,length,beds,walk=2.6,guards=('west',),water=-2.4,rows=None):
    """Horizontal local deck. Beds are low native corners at piles.
    'north'/'south' guard the closure; x-edge guards run lengthwise.
    """
    pts=support_stations(width,length,rows)
    if len(pts)!=len(beds):raise ValueError('One bed per pile')
    xs=sorted(set(x for x,y in pts));ys=sorted(set(y for x,y in pts))
    if not set(guards)<=set(('west','east','north','south')):raise ValueError('unknown guard')
    # Reuse exact planks and concealed seam from L1 physical stock.
    deck_hull=len(f.hulls)
    _boards(f,width,length,min(walk,width*.43))
    # Native export converts two exact-touch hulls independently to game
    # unit vertices. The rotated bridge head and masonry gate produced a
    # sub-mm seam ray miss. A 6 mm collision-only bearing lap at each end
    # gives the shared flat tread continuous collision after export.
    assert len(f.hulls)==deck_hull+1
    f.hulls[deck_hull][4]+=.012
    end_lock(f,width,length,.142,('drift','oak','endgrain'))
    for x in xs:f.box('drift',x,0,-.245,.278,length,.230,.012,True)
    for y in ys:f.box('drift',0,y,-.396,width-.068,.290,.224,.012,True)
    for (x,y),bed in zip(pts,beds):
        edge=('west' in guards and x==xs[0] or 'east' in guards and x==xs[-1] or
              'north' in guards and y==ys[-1] or 'south' in guards and y==ys[0])
        _pile(f,x,y,bed,.97 if edge else -.272,water,edge)
        # braces seat onto same header and pile, avoiding footpath above;
        # lengthwise fit is limited by short cap's own bounds.
        if len(xs)>1:
            idx=xs.index(x)
            if idx in (0,len(xs)-1):
                direction=1 if idx==0 else -1
                lo=max(float(bed)+.25,-1.45)
                if lo<-.62:
                    n=xs[idx+direction];f.beam('drift',(x,y,lo),(x+.44*(n-x),y,-.445),.18,.172,.013,True)
    for name,x in (('west',xs[0]),('east',xs[-1])):
        if name in guards:
            for z in (.46,.825):
                f.beam('drift',(x,-length/2,z),(x,length/2,z),.112,.114,.008,True)
    # Rail solid end post is actual pile; for a terminal end the highest
    # post row lies .27m inside the tread. Continue to side guards.
    for name,y in (('south',ys[0]),('north',ys[-1])):
        if name in guards:
            for z in (.46,.825):
                f.beam('drift',(xs[0],y,z),(xs[-1],y,z),.112,.114,.008,True)
    f.socket('arrival',0,-length/2,0)
    f.socket('departure',0,length/2,0)

def gate(f,*,width,length,lowest,guards=True):
    """Basalt WaterGate platform on a sunk masonry body.
    West/east route edges are open; protected north/south edges.
    """
    if not -5<lowest<-.4 or (width,length) not in ((6.,6.),(2.5,6.)):
        raise ValueError('Unproved gate profile')
    bottom=lowest-.36
    f.box('splash',0,0,(bottom-.145)/2,width,length,-.145-bottom,.008,True)
    # Standard pavement operator plus exact seam plane on the underlying bed.
    floor(f,width,length,.19,stone='basalt',pitch=(.79,.68),seed='shoregate')
    end_lock(f,width,length,.19,('flags','basalt'))
    # Guard walls on exposed edges. East/west ends meet named way footprints.
    for y in ((-length/2+.19,length/2-.19) if guards else ()):
        f.box('oldstone',0,y,.31,width,.36,.62,.016,True,exposed=True)
        f.box('patina',0,y,.65,width,.436,.12,.014,True)
        for x in (-width/2+.23,width/2-.23):
            f.box('basalt',x,y,.36,.46,.50,.72,.022,True)
            f.box('patina',x,y,.762,.52,.542,.105,.016,True)
    f.socket('shoreEntry',-width/2,0,0)
    f.socket('bridge',width/2,0,0)
