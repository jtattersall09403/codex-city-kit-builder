"""Fitted reed-housing foundations: local walking plane is z=0, public edge west.

The caller provides surveyed lowest supporting bed per pile footprint, at the
walking datum. No terrain interpolation or placement policy enters physical
stock. Continuous bottom laps are deliberate; top arrises have drainage seams.
Detached opt-in stock; no change to the historical estuary.Base recipes.
"""
from math import ceil, isfinite, pi
from random import Random
import numpy as np
from estuary import binding

RADIUS = .235
EMBED = .45
DECK_DEPTH = .142


def stations(width, length, walk):
    if not (isfinite(width) and isfinite(length) and isfinite(walk)
            and 7 <= width <= 10 and 5.8 <= length <= 8 and 2.5 <= walk <= 3
            and width-walk >= 4.5):
        raise ValueError('Outside proven section range')
    # House-front carries through to its own spine. The two outboard piles
    # remain inside the tread; the longitudinal members project only at ends.
    xs=(-width/2+.24, -width/2+walk, walk/2, width/2-.24)
    if not all(.9 <= b-a <= 3.6 for a,b in zip(xs,xs[1:])):
        raise ValueError('Unsupported stringer span')
    ys=(-length/2+.27, 0, length/2-.27)
    return [(x,y) for y in ys for x in xs]


def _boards(f,width,length,walk):
    xs=[-width/2,-width/2+walk,walk/2,width/2]
    n=ceil(length/.24)
    # Each board's seam is aligned over the stringer. Slightly crooked
    # drainage arrises are bounded, with adjacent boards sharing the cut.
    base=np.linspace(-length/2,length/2,n+1)
    # Keep plank cuts unchanged in near and mid; a dedicated repeatable
    # random stream avoids coupling joints to removed pegs or bevels.
    r=Random(f'{width:.3f},{length:.3f},{walk:.3f}')
    base[1:-1]+=np.array([r.uniform(-.024,.024) for _ in range(n-1)])
    f.hit(0,0,-DECK_DEPTH/2,width,length,DECK_DEPTH)
    # The common relief pass perturbs both sides of a join independently.
    # Preserve authored station planes on exposed deck ends (the same
    # fitted-contact operator pattern as bedcap/quoin). The adjacent piece
    # keeps its own fibre/ripple height, but there is no open slot.
    org, axes = f.org.copy(), f.R.copy()
    def deck_end(material, before, rows):
        if material not in ('drift','oak','endgrain'):return
        local=(before.reshape(-1,3)-org)@axes
        on=(np.abs(np.abs(local[:,1])-length/2)<1.e-5)&(
            local[:,2]>=-DECK_DEPTH-.001)&(local[:,2]<=.002)
        if np.any(on):
            corrected=rows[on,:3].astype(float)
            drift=((corrected-org)@axes)[:,1]-local[on,1]
            rows[on,:3]=corrected-drift[:,None]*axes[:,1]
    vars(f).setdefault('normal_guides',[]).append(deck_end)
    for x0,x1 in zip(xs,xs[1:]):
        # A continuous concealed tongue layer below the 10mm top cuts
        # prevents a deeply open seam when surface relief moves a bevel.
        # This layer is 17mm below the tread and overlaps all lower boards.
        f.box('drift',(x0+x1)/2,0,-.036,x1-x0,length,.038)
        for j,(y0,y1) in enumerate(zip(base,base[1:])):
            # Lower 100mm constitutes the continuous seated lap. Keep
            # all butt ends closed at the exact shared edge of the module.
            # Grain chart rotates along X.
            p=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
            arr=.005
            t=[(x0+(0 if x0==xs[0] else arr),y0+(0 if j==0 else arr)),
               (x1-(0 if x1==xs[-1] else arr),y0+(0 if j==0 else arr)),
               (x1-(0 if x1==xs[-1] else arr),y1-(0 if j==n-1 else arr)),
               (x0+(0 if x0==xs[0] else arr),y1-(0 if j==n-1 else arr))]
            m='oak' if (j+int((x0+width/2)*3))%11==5 else 'drift'
            with f.at(a=pi/2):
                # local first axis maps y; second axis maps -x.
                ring=lambda pts,z:[(y,-x,z) for x,y in pts]
                f.loft(m,[ring(p,-DECK_DEPTH),ring(p,-.009),ring(t,0)],
                       (r.random(),r.random()),wrap=False)
            if j%2 == 0 and not f.lod:
                # Peg ends at actual sill centres, nearly flush in deck
                # boards. Mid keeps the grain and continuous surface.
                x=(x0+.24 if x0==xs[0] else x0+.07)
                f.turn('endgrain',x,(y0+y1)/2,[(-.009,.019),(.001,.017)],7)


def _pile(f,x,y,bed,top,water,guard):
    bottom=bed-EMBED
    if not all(isfinite(v) for v in (bed,top,water)) or not -7 <= bed <= -.80:
        raise ValueError('Unproven bed range; provide grade-fit revision')
    # The 200-235mm radial silhouette tapers to a hewn head. No tree-root
    # extensions: this is a driven construction timber.
    if top-bottom < .7:
        raise ValueError('Insufficient embedded pile length')
    # Split the shaft at the observed wet line for continuous vertex
    # dirt interpolation. The rings are part of the shaft itself.
    band=max(bed,water)
    low=max(bottom+.30,band-.10)
    high=min(top-.24,band+.18)
    profile=[(bottom,.231),(bottom+.28,.233)]
    def radius(z):
        return .233+(.205-.233)*(z-bottom-.28)/(top-.20-bottom-.28)
    if high>low+.05:profile.extend([(low,radius(low)),(high,radius(high))])
    profile.extend([(top-.20,.205),(top-.022,.203),(top,.189)])
    f.turn('drift',x,y,profile,13)
    # Stain comes from the kit's continuous soil absorption at the
    # water datum (soil-beds rule for a named fitted base). Native
    # shaft material and grain stay coherent at every ring. No moss
    # collar, taped facet or overlapping polygon.
    # Slightly conservative rectangular collision avoids a spurious snag
    # wider than the piles at deck height.
    f.hit(x,y,(top+bottom)/2,.42,.42,top-bottom)
    if guard:
        if f.lod:
            f.turn('cord',x,y,[(.74,.192),(.76,.214),(.87,.214),(.89,.192)],10)
        else:
            binding(f,x,y,.74,.212,3,seat=.173)


def _peg(f,x,y,z,axis):
    # Timber joint peg, a capped 36mm tenon through the actual beam side.
    if f.lod:
        return
    # Worked end-grain cap; 40mm recess seats behind exposed face.
    if axis==0: a,b=(x-.035,y,z),(x+.016,y,z)
    else: a,b=(x,y-.035,z),(x,y+.016,z)
    f.beam('oak',a,b,.078,rounds=7)


def build(f, *, width, length, walk, beds, water=-2.4):
    """beds[station] is the conservative low bed height in local metres."""
    pts=stations(width,length,walk)
    beds=list(beds)
    if len(beds)!=len(pts):raise ValueError('Exactly one surveyed bed per pile')
    if not isfinite(water) or not -6<water<-.8:raise ValueError('Water datum required')
    xs=sorted(set(x for x,y in pts));ys=sorted(set(y for x,y in pts))
    _boards(f,width,length,walk)
    # Longitudinal sill: top seats 12mm into planks. Cross members both
    # enter pile and overlap lower sill; true stacked bearing down to grade.
    for x in xs:
        f.box('drift',x,0,-.245,.278,length,.230,.012,True)
    for y in ys:
        f.box('drift',0,y,-.396,width-.068,.290,.224,.012,True)
    for (x,y),bed in zip(pts,beds):
        guard=x==xs[0]
        _pile(f,x,y,bed,.97 if guard else -.272,water,guard)
        if y==ys[0]:
            _peg(f,x,y-.146,-.396,1)
        if y==ys[-1]:
            with f.at(a=pi):_peg(f,-x,-y-.146,-.396,1)
        for u in (-1,1):
            if x==xs[-1] and u==1:
                _peg(f,x+.144,y,-.245,0)
    # Alternating V bracing along the two visible faces. Terminate within
    # the pile and crossing girder before making collision from same axes.
    for y in (ys[0],ys[-1]):
        for i,(a,b) in enumerate(zip(xs,xs[1:])):
            x0,x1=(a,b) if i%2==0 else (b,a)
            idx=pts.index((x0,y))
            low=max(beds[idx]+.25,-1.40)
            if low<-.62:
                top=(x0+(x1-x0)*.44,y,-.445)
                f.beam('drift',(x0,y,low),top,.18,.172,.013,True)
                # No exposed pegs or spikes in the clear walkway.
                if not f.lod:
                    _peg(f,top[0],y-.080,top[2]-.03,1)
    for x in (xs[0],xs[-1]):
        for j,(a,b) in enumerate(zip(ys,ys[1:])):
            y0,y1=(a,b) if not j else (b,a)
            bed=beds[pts.index((x,y0))];low=max(bed+.25,-1.42)
            if low<-.62:
                f.beam('drift',(x,y0,low),(x,y0+(y1-y0)*.42,-.32),
                       .176,.177,.013,True)
    # Land-facing guard forms a seam-spanning connected rail at module
    # edges, supported by the same driven uprights, leaving public lane.
    for z in (.46,.825):
        f.beam('drift',(xs[0],-length/2,z),(xs[0],length/2,z),
               .112,.114,.008,True)
    for j in range(len(ys)):
        if not f.lod:
            binding(f,xs[0],ys[j],.414,.230,3,seat=.174)
    f.socket('publicWalk',-width/2+walk*.52,0,0)
