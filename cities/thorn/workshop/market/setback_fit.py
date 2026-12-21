"""Measure a shared entrance-view envelope and test occupied setbacks.

Run at the repository root with the same environment as east_fit. This is a
planning proof using the existing render and collision triangles for the
folded hall and court. New building volumes are conservative envelopes only.
The script never changes district.json.
"""
from itertools import product
from collections import Counter
import json
from pathlib import Path

import numpy as np
import shapely as sh
from shapely.geometry import mapping

import fold_fit as fold
from east_fit import transform

ROOT = Path('cities/thorn')
EAST = ROOT / 'research/Physical/merchant/lamps/east.json'
RETURN = ROOT / 'research/Physical/merchant/return/fit.json'
TOWER_MARG = .15
GRID = .2
WALL = .3


def rounded(n):
    return round(float(n), 4)


def make_rectangles(poly):
    """Largest exact, axis-aligned viable room rectangle on a 20 cm raster.

    Grid cells count only if fully covered, after a 5 cm margin. Rectangle
    dimensions are external; account for wall thickness separately.
    """
    if poly.is_empty:
        return None
    x0, y0, x1, y1 = poly.bounds
    xs = np.arange(np.ceil(x0/GRID)*GRID, x1+1e-8, GRID)
    ys = np.arange(np.ceil(y0/GRID)*GRID, y1+1e-8, GRID)
    if min(len(xs), len(ys)) < 2:
        return None
    x, y = np.meshgrid(xs[:-1], ys[:-1])
    cells = sh.box(x, y, x+GRID, y+GRID)
    valid = sh.covers(poly.buffer(-.05), cells)
    h = np.zeros(valid.shape[1], int)
    minimum = int(np.ceil((3.2 + 2*WALL)/GRID-1e-8))
    best = None
    for row, ok in enumerate(valid):
        h = np.where(ok, h+1, 0)
        stack = []
        for col, height in enumerate([*h, 0]):
            start = col
            while stack and stack[-1][1] >= height:
                left, prev = stack.pop()
                if prev >= minimum and col-left >= minimum:
                    area = prev * (col-left)
                    if best is None or area > best[0]:
                        best = area, left, row-prev+1, col, row+1
                start = left
            if height:
                stack.append((start, height))
    if best is None:
        return None
    _, l, b, r, t = best
    room = sh.box(xs[l], ys[b], xs[r], ys[t])
    assert poly.covers(room.buffer(.049)), room
    return room


def dimensions(room):
    if room is None:
        return None
    x, y, X, Y = room.bounds
    return dict(bounds=fold.xy(room.bounds), outside=fold.xy([X-x,Y-y]),
                clear=fold.xy([X-x-2*WALL,Y-y-2*WALL]), area_m2=rounded(room.area))


def all_points(eye, axis, offsets, heights, target, widths, levels):
    eyes = [np.r_[eye + off*axis, float(fold.terrain(*(eye+off*axis)))+h]
            for off,h in product(offsets,heights)]
    ends = [np.r_[np.array(target)+[w,0], level] for w, level in product(widths,levels)]
    return np.array(eyes), np.array(ends)


def trace(scenes, eyes, ends, eye, matrix, deck, row, ownership):
    """Test actual core + conservative new eastern row + terrain."""
    start = np.repeat(eyes,len(ends),axis=0)
    dest = np.tile(ends,(len(eyes),1))
    vectors = dest-start
    local = np.c_[(start[:,:2]-eye)@matrix.T+fold.eye, start[:,2]-deck]
    rays = np.c_[vectors[:,:2]@matrix.T, vectors[:,2]]
    hits, firstHits = {}, {}
    for key,(scene,handle) in scenes.items():
        hit = scene.run(local.astype('f'), rays.astype('f'),output=1)
        bad=(hit['geomID']>=0)&(hit['tfar']<1)
        hits[key] = bad.reshape(len(eyes),len(ends))
        # fold.screen assembles triangles row by row with the same exclusions.
        # The export readback gives independently measured triangles per stock.
        countkey='nearTriangles' if key=='render' else 'collisionTriangles'
        rows,pieces=ownership
        counts=np.cumsum([pieces[r[0]][countkey] for r in rows])
        ids=np.searchsorted(counts,hit['primID'][bad],side='right')
        tally=Counter((rows[i][0],tuple(rows[i][1:4])) for i in ids)
        firstHits[key]=[dict(piece=k,localPosition=xyz,rays=n)
                        for (k,xyz),n in tally.most_common()]
    hits['easternEnvelope'] = np.array([row.intersects(sh.LineString([s[:2],d[:2]]))
         for s,d in zip(start,dest)]).reshape(len(eyes),len(ends))
    # Fixed 501 fractions include end points. Grade remains a ray sample,
    # not a proof of finished mesh support.
    t = np.linspace(0,1,501)
    line = start[:,None,:]+vectors[:,None,:]*t[None,:,None]
    gaps = (line[:,:,2]-fold.terrain(line[:,:,0],line[:,:,1])).min(1)
    hits['terrain'] = (gaps <= 0.).reshape(len(eyes),len(ends))
    return hits, gaps.reshape(len(eyes),len(ends)), firstHits


def envelope(eyes, ends, cap):
    """Conservative projection of each rising ray below an obstruction cap.

    The convex hull of end points and intersections with the cap at all
    extreme eye and target positions covers the sampled eye span and target
    width. For descending stair rays keep the full projection.
    """
    result = []
    for o,d in product(eyes, ends):
        if d[2] <= o[2]:
            result.extend([o[:2],d[:2]])
            continue
        t = np.clip((cap+TOWER_MARG-o[2])/(d[2]-o[2]),0,1)
        result.extend([o[:2],o[:2]+t*(d[:2]-o[:2])])
    return sh.MultiPoint(result).convex_hull


def clear_rays(poly, top, eyes, ends, bottom=-1e6):
    """Exact interval of each ray intersecting an extruded plan polygon."""
    gaps=[]
    for o,d in product(eyes,ends):
        line=sh.LineString([o[:2],d[:2]])
        overlap=poly.intersection(line)
        for part in sh.get_parts(overlap):
            if part.is_empty:
                continue
            f=[line.project(sh.Point(x))/line.length for x in sh.get_coordinates(part)]
            levels=o[2]+np.array(f)*(d[2]-o[2])
            lo,hi=levels.min(),levels.max()
            # Rays entirely below the lower slab are blocked if the
            # footprint is a full extrusion. Upper storey can be passed beneath.
            if hi < bottom-TOWER_MARG:
                continue
            gaps.append(lo-top)
    return dict(intersections=len(gaps), minGap_m=None if not gaps else rounded(min(gaps)),
                violations=int(sum(gap < TOWER_MARG-1e-6 for gap in gaps)))


def plot_receipt(g, used):
    return dict(original_m2=rounded(g.area), used_m2=rounded(g.intersection(used).area),
                remaining_m2=rounded(g.difference(used).area))


def inspect():
    prior = json.loads(RETURN.read_text())
    reported = json.loads(EAST.read_text())
    eye=np.array(reported['eye'])
    a,M,p,_=fold.frame(eye)
    deck=float(fold.terrain(*eye))
    scenes,mask,east=fold.screen()
    corner=json.loads(RETURN.with_name('corner.json').read_text())
    costs=json.loads(RETURN.with_name('cost.json').read_text())
    from merchant_corner import section
    _,controlRows=section(folded=True)
    assert controlRows==corner['layout']
    assert costs['hashes']['city.json']==corner['corner.jpg']['atlas']
    assert costs['hashes']['city0.bin']==corner['corner.jpg']['mesh']
    pieces=costs['pieces']
    assert sum(pieces[r[0]]['nearTriangles'] for r in controlRows)==corner['trianglesNearFar'][0]
    assert sum(pieces[r[0]]['collisionTriangles'] for r in controlRows)==corner['tests']['collision']['triangles']
    ownership=([r for r in controlRows if r[0] not in
             ('ThroughFlags','Flight','Landing','Runoff','Factor','Shutter')],pieces)

    body=sh.union_all([*fold.pieces(eye,True).values(),transform(mask,M,p(0,0))])
    turn=np.radians(reported['turnDelta_deg'])
    c,s=np.cos(turn),np.sin(turn)
    R=np.array([[c,s],[-s,c]])@M
    anchor=np.asarray(reported['localMiddle'])@M+p(0,0)
    front=transform(east.convex_hull,R,anchor-np.array([18.5,-9.6])@R)
    row=sh.union_all([front,*[transform(sh.box(0,axis-3.2,depth,axis+3.2),R,anchor)
            for axis,depth in zip([6.4,0,-6.4],reported['depthByBay_m'])]])
    used=body.union(row)
    assert fold.overlaps(used,fold.lots)==reported['combinedPlots_m2']
    assert fold.overlaps(used,fold.spaces)==reported['combinedSpaces_m2']
    for obstacle in (fold.hard,):
        assert obstacle.disjoint(used)

    offsets=np.arange(-.5,.5001,.05)
    heights=np.array([1.60,1.65,1.70])
    views={}
    for name,target,width,levels in (
          ('stair',fold.lower,1.,[2.575]),
          ('tower30',prior['frontTower'][:2],1.5,[30.,30.5,31.]),
          ('tower29_5',prior['frontTower'][:2],1.5,[29.5,30.,30.5,31.]),
          ('palace',fold.palace,1.5,[fold.upper_z+prior['palaceExtra_m']])):
        eyes,ends=all_points(eye,M[0],offsets,heights,target,np.linspace(-width,width,13),levels)
        hits,gaps,firstHits=trace(scenes,eyes,ends,eye,M,deck,row,ownership)
        bad=np.logical_or.reduce(list(hits.values()))
        good=~bad.reshape(len(offsets),len(heights),len(ends)).any((1,2))
        views[name]=(eyes,ends,hits,gaps,good,firstHits)
    both=views['stair'][-2]&views['tower30'][-2]
    groups=np.split(np.flatnonzero(both),np.flatnonzero(np.diff(np.flatnonzero(both))>1)+1)
    pick=max(groups,key=len)
    if not len(pick):
        raise ValueError("No shared viewing window. Review the actual arch first.")
    first,last=offsets[pick[[0,-1]]]
    assert last>first
    towerEyes,towerEnds=all_points(eye,M[0],offsets[pick],heights,prior['frontTower'][:2],
                                      np.linspace(-1.5,1.5,13),[30.,30.5,31.])
    stairEyes,stairEnds=all_points(eye,M[0],offsets[pick],heights,fold.lower,
                                      np.linspace(-1.,1.,13),[2.575])
    lowcorridor=envelope(stairEyes,stairEnds,0)
    taller=envelope(towerEyes,towerEnds,26.2)
    viewstats={}
    for name,(eyes,ends,hits,gaps,good,firstHits) in views.items():
        viewstats[name]=dict(targetXYZ=[ends.min(0).round(4).tolist(),ends.max(0).round(4).tolist()],
            count=int(gaps.size),blocked={k:int(v.sum()) for k,v in hits.items()},firstHits=firstHits,
            clearOffsets_m=fold.xy(offsets[good]),terrainMin_m=rounded(gaps.min()))
    records={}
    candidates={}
    # Preserve each intended use. Ground roofs are outer top elevations;
    # a 3.0m slab including roof/floor and a 0.3m wall leaves room height.
    caps={'Canal26':(deck,3.,deck+6.), 'Canal27':(10.8,3.,16.8),
          'Canal11':(10.8,3.,17.8),'Vicecanons':(19.2,3.,26.2)}
    for name,(base,height,top) in caps.items():
        plot=fold.lots[name]; residual=plot.difference(used)
        # Keep a 0.10m setback from the remaining neighbouring mass and
        # lower sight opening; protect two independent bands of sight.
        lower=residual.difference(lowcorridor.buffer(.15)).difference(
             envelope(towerEyes,towerEnds,base+height))
        upper=lower.difference(envelope(towerEyes,towerEnds,top))
        main=make_rectangles(lower)
        higher=make_rectangles(upper)
        # If a full-height occupied upper rectangle can be born directly
        # above the selected lower envelope, its roof clears the tower rays.
        stairTest=rounded(lower.distance(lowcorridor))
        lowerTest=clear_rays(lower,base+height,towerEyes,towerEnds)
        upperTest=clear_rays(higher,top,towerEyes,towerEnds,bottom=base+height) if higher is not None else None
        # The full cap is hypothetical. Sample grade under the surviving
        # envelopes to expose required excavation or foundations.
        x0,y0,x1,y1=residual.bounds; x,y=np.mgrid[x0:x1:.15,y0:y1:.15]
        keep=sh.contains_xy(residual,x,y)
        bed=fold.terrain(x[keep],y[keep])
        records[name]=dict(floorDatum_m=rounded(base),lowerCap_m=rounded(base+height),
            existingTop_m=rounded(sum(fold.plan['plots'][name][k] for k in ('z','height'))),upperCap_m=rounded(top),
            priorArea_m2=rounded(plot.area),residualArea_m2=rounded(residual.area),
            stairCut_m2=rounded(residual.intersection(lowcorridor.buffer(.15)).area),
            lowerEnvelopeArea_m2=rounded(lower.area),
            upperEnvelopeArea_m2=rounded(upper.area),upperRectangle=dimensions(higher),
            lowerRectangle=dimensions(main),towerLower=lowerTest,towerUpper=upperTest,stairPlanGap_m=stairTest,
            requiredCutFill_m=fold.xy([max(0,bed.max()-base),max(0,base-bed.min())]))
        candidates[name]=(lower,upper,main,higher)
        if stairTest < .15-1e-6 or lowerTest['violations'] or upperTest and upperTest['violations']:
            raise ValueError(('Envelope fails sample rays',name,lowerTest,upperTest))
    # Ground occupied whole hall (minus sight limits) vs actual room budget.
    # Quantify use displacement including conservatively blocked public space;
    # this envelope includes circulation and is not exclusively built mass.
    ledger={}
    proposal={
        'Canal26':'Private household retained in remainder, divided around a low sight corridor. Bind to new stair-side house, reserve bed and storage; room occupancy and its regraded access need proof.',
        'StoneMarket':'Public weighing hall and balance. Keep Cardruhn independent. Test freed old MerchantHall site for a balance pavilion; no residual plot large enough is assumed.',
        'Canal04Return1':'Keep attached return under Canal04 household identity. Test shared wall and independent entry if subdivided.',
        'Canal27':'Keep household in lower retained bay with upper storey set back. Verify entry and usable floors.',
        'Canal11':'Preserve household, terrace return and route. Cut/fill check below. Upper set back only where needed.',
        'Market':'Retain flowering stele, demonstration apron, sheltered scales and Cardruhn stall. Reauthor occupied court and prove public crossing.',
        'GableRow':'Retain covered bend, rill and connected paving; new market segment contributes but old and new walk seams need proof.',
        'Petitioners':'Retain shade and scrivener desk, bridge fragments into the hearing approach without a bottleneck.',
        'StepsWest':'Retain stair landing at correct grade. Reconstruct connection to ClaimsStair and neighbouring public paths.'
    }
    for k,g in {**{k:fold.lots[k] for k in reported['combinedPlots_m2']},
                **{k:fold.spaces[k] for k in reported['combinedSpaces_m2']}}.items():
        left=g.difference(used)
        minroom=make_rectangles(left)
        ledger[k]=dict(**plot_receipt(g,used),componentAreas_m2=sorted([rounded(t.area) for t in sh.get_parts(left)],reverse=True),
                     largestRect=dimensions(minroom),
                     sourceUse=fold.plan['plots' if k in fold.lots else 'spaces'][k].get('use',fold.plan['plots' if k in fold.lots else 'spaces'][k].get('role')),
                     proposedRetention=proposal[k],verifiedPlacement=False)
        if k in fold.spaces:
            inset=left.buffer(-.9)
            ledger[k]['residualClearComponents_m2']=sorted([rounded(t.area) for t in sh.get_parts(inset) if t.area>1e-5],reverse=True)
    freed=fold.lots['MerchantHall'].difference(used).difference(fold.hard.buffer(.52))
    pavilion=make_rectangles(freed)
    shared=sum(g.boundary.intersection(fold.lots['MerchantHall'].boundary).length for g in fold.spaces.values())
    reach=sh.union_all([v for v in fold.spaces.values()]).difference(used)
    receipt=dict(scope='L1 planning experiment. Actual folded core mesh rays, finite-width tower and stair target bands, conservative east frontage and rear envelopes, sampled terrain and extruded surrounding proposals. No district edit. Neither tower nor Vicecanons is a finished model.',
        meshHashes=costs['hashes'],eye=reported['eye'],eyeHeight_m=[1.6,1.65,1.7],offsetDirection=fold.xy(M[0]),spacing_m=.05,
        sharedViewingSpan_m=fold.xy([first,last]),sampledSpanWidth_m=rounded(last-first),
        fullJointSamples=int(len(pick)),rayViews=viewstats,
        rayMargin_m=TOWER_MARG,stairVisualBand=mapping(lowcorridor),
        towerVisualBandAt26_2=mapping(taller),activeMass=mapping(used),
        setbacks=records,
        protectedGaps_m={k:rounded(g.distance(used)) for k,g in fold.protect.items()},
        displacedUses=ledger,
        publicApproachWidthForInset_m=1.8,
        pavilionOption=dict(scope='Reassign former MerchantHall parcel only if grain balance, storage, yard traffic, stall relationship, entrances and distinct custody fit. No use removed.',
                           freeArea_m2=rounded(freed.area),rectangle=dimensions(pavilion),
                           oldParcelPublicFrontage_m=rounded(shared),
                           nearbyPublicBoundary_m=rounded(freed.distance(reach))),
        next='Model lower hall under a 3.0m roof cap and the free upper rectangle, using authored foundations on the real grade. Test the 3m crown and 2m stair bands against those actual meshes and new eastern shop backs. Prove the redirected balance pavilion, household doors, scrivener, rill and judges landing while keeping all public paths, original uses, and protected reserves explicit. Restore useful view width if the current narrow shared window proves unacceptable.',
        open=['Full palace centre view remains unproved. Front tower target at z31 is a distinct 1.8m uplift above nominal palace cap, not the full raised palace.',
              'No terrain changes or circulation checks on proposed setbacks. Cannot count existing envelopes or proxy sightlines as completed buildings.',
              'All five affected building plots and four outdoor spaces remain in the plan. Test public connectedness and each required function after allocation.'])
    return receipt, candidates, used, lowcorridor, taller, pavilion


def chart(receipt,candidates,used,lowcorridor,taller,pavilion,path):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.patches import Polygon
    fig,ax=plt.subplots(figsize=(9,8.8),layout='constrained')
    def draw(g,face,edge='#54716b',alpha=1,lw=.7):
        for p in sh.get_parts(g):
            if p.geom_type=='Polygon':
                ax.add_patch(Polygon(np.asarray(p.exterior.coords),closed=True,facecolor=face,edgecolor=edge,alpha=alpha,linewidth=lw))
    for g in fold.spaces.values():draw(g,'#e4dfce','#bfb9a7')
    for name,g in fold.lots.items():draw(g,'#c6c1b4','#888475')
    draw(used,'#527975','#244641',.62,1.0)
    draw(lowcorridor,'none','#346ab6',1,1.4)
    draw(taller,'none','#ab5330',1,1.5)
    for name,(lower,upper,main,higher) in candidates.items():
        draw(lower,'#a5bd8d','#6f8653',.7)
        if higher is not None:draw(higher,'#4e784e','#375d37',.8)
        pos=fold.lots[name].representative_point()
        ax.text(*pos.coords[0],name,fontsize=8,color='#162a20',ha='center',va='center')
    if pavilion is not None:
        draw(pavilion,'none','#6c4e81',1,2)
        ax.text(*pavilion.centroid.coords[0],'Balance pavilion\ntrial slot',fontsize=7,ha='center',va='center',color='#51355d')
    for name in ('Market','StepsWest','Petitioners','GableRow'):
        g=fold.spaces[name].intersection(sh.box(-103,-123,-46,-53)).difference(used)
        if not g.is_empty:
            q=max(sh.get_parts(g),key=lambda t:t.area).representative_point()
            ax.text(*q.coords[0],name,fontsize=8,color='#5f5040',ha='center')
    ax.scatter(*receipt['eye'],color='#172a38',s=20,zorder=10)
    ax.scatter(-66,-52,color='#ab5330',s=20,zorder=10)
    ax.text(-66,-51.2,'3m tower crown',fontsize=9,ha='center',color='#7b371a')
    ax.scatter(*fold.lower,color='#346ab6',s=20,zorder=10)
    ax.text(fold.lower[0]+3,fold.lower[1],'2m stair target',fontsize=8,color='#346ab6')
    ax.set(xlim=(-107,-42),ylim=(-127,-48),aspect='equal',xlabel='East datum (m)',ylabel='North datum (m)')
    ax.set_title('Thorn · provisional occupied setbacks\nTeal trial envelope · blue stair rays · rust tower rays\nGreen lower usable envelopes and dark green upper room rectangles',fontsize=11)
    fig.savefig(path,dpi=140)
    plt.close(fig)


if __name__=='__main__':
    import argparse
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--chart',type=Path)
    args=ap.parse_args()
    receipt,*draw=inspect()
    if args.chart:
        chart(receipt,*draw,args.chart)
    print(json.dumps(receipt,indent=1,allow_nan=False))
