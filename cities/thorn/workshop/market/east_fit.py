"""Screen an intact three-door Dres frontage against all folded merchant anchors.

From the project root, use the market workshop environment. This script writes
only its report to stdout. All transformations are provisional and metric.
"""
import json
from pathlib import Path

import numpy as np
import shapely as sh
from shapely.affinity import affine_transform

import fold_fit as fold


def transform(poly, matrix, offset):
    return affine_transform(poly, [*matrix.T.ravel(), *offset])


def grid(shell, east):
    # Rigid turns about the middle door jamb. Each row retains all three
    # factors, all three closed leaves and their party-plane spacing.
    x,y,turn = np.mgrid[18.5:22.51:.25, -7.:.01:.25, -44:22:2].reshape(3,-1)
    centers = np.stack([x,y],axis=1)
    c,s = np.cos(np.radians(turn)), np.sin(np.radians(turn))
    rot = np.array([[c,s],[-s,c]]).transpose(2,0,1)
    # Conservative hull of the whole screen, including canopies on either cut.
    rim = sh.get_coordinates(east.convex_hull) - [18.5,-9.6]
    def trial(coords):
        return sh.polygons(np.array(coords) @ rot + centers[:,None,:])
    screen = trial(rim)
    sh.prepare(shell)
    good = sh.disjoint(shell,screen)
    # Preserve a 1.04 m wide approach from each sill to 2.25 m out.
    for axis in (6.4,0,-6.4):
        clear = trial([[-2.77,axis-.52],[0,axis-.52],[0,axis+.52],[-2.77,axis+.52]])
        good &= sh.disjoint(shell,clear)
    return centers[good],rot[good],turn[good],screen[good]


def protected(rows):
    return ((sh.bounds(rows)[:,1] > -115) &
            sh.disjoint(fold.hard,rows) & sh.contains_properly(fold.CITY,rows)
            & sh.contains_properly(fold.terrain.land,rows))


def investigate():
    control, retained, lift, scenes = fold.run()
    if control['corePhysical'] != 24 or control['withEastRow'] or control['firstRiser'] != 24:
        raise ValueError('Updated anchors require a fresh control')
    eye,body,extras = retained[0]
    _,M,p,_ = fold.frame(eye)
    shell,east = [transform(poly,M.T,-p(0,0)@M.T) for poly in (body,extras)]
    centers,rot,turn,screen = grid(shell,east)
    outlines = sh.get_coordinates(east.convex_hull) - [18.5,-9.6]
    prior = json.loads(Path("cities/thorn/research/Physical/merchant/return/fit.json").read_text())
    best = []
    stats = []
    for i,(eye,body,extras) in enumerate(retained):
        a,M,p,_ = fold.frame(eye)
        to_world = rot @ M
        origin = centers @ M + p(0,0)
        panels = sh.polygons(outlines @ to_world + origin[:,None,:])
        good = protected(panels)
        good &= sh.disjoint(sh.LineString([eye,fold.lower]),panels)
        counts = {'eye':fold.xy(eye), 'screen':int(good.sum())}
        for depth in [3.2,6.4]:
            box = np.array([[0,-9.6],[depth,-9.6],[depth,9.6],[0,9.6]])
            back = sh.polygons(box @ to_world + origin[:,None,:])
            fitting = good & protected(back) & sh.disjoint(body,back)
            counts[str(depth)] = int(fitting.sum())
            if depth == 3.2:
                short = fitting
        stats.append(counts)
        if not np.allclose(eye,prior['eye']):
            continue
        for j in np.flatnonzero(short):
            boxes = []
            depths = []
            for axis in [6.4,0,-6.4]:
                for depth in np.arange(6.4,3.1,-.4).round(1):
                    rect = sh.box(0,axis-3.2,depth,axis+3.2)
                    block = transform(rect,to_world[j],origin[j])
                    if protected(np.array([block]))[0] and block.disjoint(body):
                        boxes.append(block)
                        depths.append(float(depth))
                        break
            if len(boxes) != 3:
                raise ValueError("Missing bay")
            row = sh.union_all([panels[j]]+boxes)
            gap = min(row.bounds[1]+115, row.distance(fold.hard),row.distance(body))
            # Hold back a hand's width at constraints, then maximise useful depth.
            rank = (gap>=.1, min(depths),sum(depths),gap)
            best.append((rank,int(j),row,depths))
    _,j,row,depths=max(best,key=lambda t:t[0])
    eye=np.asarray(prior['eye'])
    body, = [b for e,b,_ in retained if np.allclose(e,eye)]
    a,M,p,_=fold.frame(eye)
    R=rot[j]@M
    anchor=centers[j]@M+p(0,0)
    doors=np.array([[0.,6.4],[0.,0.],[0.,-6.4]])@R+anchor
    approaches=[sh.LineString([d,d-2.25*R[0]]).buffer(.52) for d in doors]
    if not protected(np.array(approaches)).all():
        raise ValueError("Selected approach crosses a protected feature")
    grade=fold.terrain(*eye)
    x0,y0,x1,y1=row.bounds
    x,y=np.mgrid[x0:x1:.1,y0:y1:.1]
    mask=sh.contains_xy(row,x,y)
    bed=fold.terrain(x[mask],y[mask])
    together=body.union(row)
    first=sh.LineString([eye,fold.lower])
    tower=sh.LineString([eye,prior['frontTower'][:2]])
    if not first.disjoint(row) or not tower.disjoint(row):
        raise ValueError("Selected return cuts a sightline")
    return dict(scope="L1 test only. Three linked Factor facades, closed Shutter leaves and provisional rear rectangles. No district edits. Convex hull over both mesh plans. All 24 prior anchors tested at quarter metre steps x 18.5..22.5, y -7..0 in the hall frame. Rotation delta -44..20 degrees in 2 degree steps. Depth measured from wall face. Counts are poses, not independent sites.",
        control=control, localAfterApproaches=len(screen), perEye=stats,
        total={k:sum(s[k] for s in stats) for k in ('screen','3.2','6.4')},
        choice="Retain the prior eye. Step each bay depth from 6.4 down to 3.2 by 0.4 m. Prefer >=0.1 m clearance then greatest minimum and total depth, then clearance.",
        eye=fold.xy(eye),localMiddle=fold.xy(centers[j]),turnDelta_deg=float(turn[j]),
        localYaw_deg=float(turn[j]-90),worldYaw_deg=round(float(turn[j]-90-np.degrees(a)),4),
        depthByBay_m=depths,doors=doors.round(4).tolist(),
        approachHardGaps_m=fold.xy([line.distance(fold.hard) for line in approaches]),
        groundAtDoors_m=fold.xy(fold.terrain(*doors.T)),deck_m=round(float(grade),4),
        eastBed_m=fold.xy([bed.min(),bed.max()]),eastCutFill_m=fold.xy([max(0,bed.max()-grade),max(0,grade-bed.min())]),
        eastBounds=fold.xy(row.bounds),eastSouthGap_m=round(row.bounds[1]+115,4),
        coreGap_m=round(row.distance(body),4),eastHardGap_m=round(row.distance(fold.hard),4),
        eastRayPlanGap_m=fold.xy([row.distance(first),row.distance(tower)]),
        combinedPlots_m2=fold.overlaps(together,fold.lots),combinedSpaces_m2=fold.overlaps(together,fold.spaces),
        open="Resolve the listed uses, Vicecanons skyline, actual rear walls and roof, foundations and walkable street links on the relief. The measured doorway sweeps assume level paving.",
        approaches=walk(centers[j],rot[j],turn[j]))


def walk(center,rot,turn):
    from tempfile import TemporaryDirectory
    import merchant_corner,roomkit,roomcheck,headroom
    lib,rows=merchant_corner.section(folded=True)
    rows=[r for r in rows if r[0] not in ('ThroughFlags','Flight','Landing','Runoff')]
    for r in rows:
        if r[0] in ('Factor','Shutter'):
            r[1:3]=(np.subtract(r[1:3],[18.5,-9.6])@rot+center).tolist()
            r[4]+=np.radians(turn)
    with TemporaryDirectory() as tmp:
        model,_=roomkit.bake(Path(tmp),lib,rows,roomkit.read(merchant_corner.MATS/'index.json'),interior=False)
        result={}
        for mode in ('render','collision'):
            shut=roomcheck.geometry(Path(tmp)/'atlas',model,mode)
            opened=roomcheck.geometry(Path(tmp)/'atlas',dict(model,layout=[r for r in rows if r[0]!='Shutter']),mode)
            checks=[]
            for axis in [6.4,0,-6.4]:
                points=np.array([[-2.25,axis],[-.62,axis],[1.13,axis]])@rot+center
                start,stop,inner=np.column_stack([points,np.zeros(3)])
                approach=headroom.test(shut,start,stop,bottom=.055)
                passage=headroom.test(opened,start,inner,bottom=.055)
                leaf=headroom.test(shut,start,inner,bottom=.055)
                if approach or passage or not leaf:
                    raise ValueError((axis,mode,approach,passage,leaf))
                checks.append(dict(clearToClosed=True,openPassage=True,closedStops=True))
            result[mode]=checks
    return result


if __name__ == '__main__':
    print(json.dumps(investigate(),indent=1))
