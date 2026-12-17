"""Cut horizontal stone stock before shared relief. All dimensions in metres.

Fabric.box has already recorded collision and chosen its texture phase.
Return False without consuming state for ordinary blocks or distant geometry.
"""
from math import sin, cos, ceil, dist, pi

STONE = frozenset(('freestone', 'ivory', 'patina', 'basalt'))


def eligible(m, w, d, h):
    length, breadth = max(w, d), min(w, d)
    return (m in STONE and .048 <= h <= .39 and .075 <= breadth <= .95
            and length >= max(.48, 2.12 * breadth, 3.25 * h))


def course(f, m, x, y, z, w, d, h, bevel, shift, *, drip=False):
    """A closed stringcourse. The local length can follow either plan axis.

    The end beds, lower centreline and crown centreline retain the authored
    dimensions at source. The normal welded material relief follows as usual.
    A constant developed section keeps grain continuous across the arrises.
    On an exposed cap request drip=True for a cut under the -Y nose
    (+X for a long Y-axis block). Omit on flat bearing stock.
    """
    if f.lod or not eligible(m, w, d, h):
        return False
    along_y = d > w
    length, breadth = max(w, d), min(w, d)
    half, B, H = length * .5, breadth * .5, h * .5
    radius = min(.145 * min(h, breadth), max(.0064, bevel*1.19))
    # Never draw from the assembly random stream. Adjacent stones generally
    # have different weather, including repeated instances in one static.
    a, b, c = f.org + f.R @ [x, y, z]
    seed = (a*7.351 + b*19.63 + c*31.977 + shift[0]*3.78 + shift[1]*4.15) % (2*pi)
    def point(t, u, v):
        return (x-u, y+t, z+v) if along_y else (x+t, y+u, z+v)

    # Shorter stations pick out a broken lip between the longer tool runs.
    allowance = radius * .68
    n = max(8, ceil((length-2*allowance)/.032))
    corners = ((-1, -1), (1, -1), (1, 1), (-1, 1))
    # Leave a bearing behind the deepest possible broken lip.
    if drip and B < max(.08,6.8*radius):
        raise ValueError('drip requires a broader cap')
    tracks = None
    for j in range(-1, n+2):
        end = j in (-1, n+1)
        s = (j + (.127*sin(j*2.39+seed) if 0 < j < n else 0)) / n
        t = (-half if j < 0 else half) if end else (length-2*allowance)*(s-.5)
        arm = min(1., max(0., min(s, 1-s)*length/.094))
        # Leave a flat pad at either eighth point on long courses. Wall
        # fittings and iron socket plates seat against this part of the face.
        pad = min(1., max(0., (abs(abs(t)-length*.375)-.154)/.091)) if length>=2.8 else 1.
        edge = []
        dense = set()
        for k, (p, q) in enumerate(corners):
            phase = seed + k*2.127
            # A wandering broad cut, shorter strokes and occasional spalls.
            # A flake eats two adjacent facets of the same solid.
            slow = .55*sin(9.72*t+phase) + .45*cos(18.45*t-phase)
            tool = .57*cos(41.1*t+phase*2.11) + .43*sin(72.4*t-phase)
            scar = max(0., .71*sin(18.6*t+phase)+.51*cos(27.5*t-phase*1.3)-.69)
            chip = min(1., 2.2*scar) * arm
            # The upper weather edge suffers more loss than the lower bed.
            loss = (1. if q > 0 else .67)*chip
            depth = radius * (1.08+arm*(.23*slow+.21*tool)+.94*loss)
            width = radius * (1.11+arm*(.27*tool-.17*slow)+1.30*loss)
            inset = allowance if end else arm*radius*pad*(.135+.085*tool+.039*slow+.75*loss)
            drop = allowance if end else arm*radius*(.092-.051*tool+.035*slow+.34*loss)
            if pad<1:
                depth = min(depth, H*(.324+.42*pad))
            # Two facets carry the highlight around the lip. Drift the tangent
            # point towards the fresh exposed fracture at an isolated chip.
            miter = .286 + arm*.042*sin(39.5*t+phase) + .128*loss
            contour = [(0., depth), (miter*width, miter*depth), (width, 0.)]
            if k == 0 and drip:
                # Keep consecutive turns small enough to share a highlight
                # around the lower quarter. Retain the fractured shoulders.
                knee = .5*miter
                arc = .49+.088*loss
                contour = [(0.,depth), (knee*width,arc*depth),
                           (arc*width,knee*depth), (width,0.)]
            if k in (0,3) or along_y:
                dense.update(range(len(edge),len(edge)+len(contour)))
            for du, dv in (contour if p*q>0 else reversed(contour)):
                edge.append((p*(B-inset-du), q*(H-drop-dv)))
            if k == 0 and drip:
                # The back of the eased lip rises to a shallow throat and
                # then returns to the bed. Fade that cut at both end beds.
                setback = inset+width
                land = max(.055,setback+min(.04,2.9*radius))
                throat = setback + .43*(land-setback)
                depth_cut = min(.006,.46*radius)
                dense.update((len(edge),len(edge)+1))
                edge.extend([(-B+throat,
                              -H+drop+arm*depth_cut*(1+.17*slow)),
                             (-B+land,
                              -H+(allowance if end else arm*radius*(.088+.074*tool)))])
            if k in (2,3) or along_y or (k == 0 and not drip):
                dense.add(len(edge))
            if k % 2 == 0:
                edge.append((0., q*(H-(allowance if end else 0.))))
            else:
                # Bias the chisel stroke across the face, preserving the bed.
                groove = max(0., cos(53.7*t+phase+.57*slow)-.35)
                back = allowance if end else arm*radius*pad*(.142+.124*slow+.465*groove)
                edge.append((p*(B-back), .16*H*tool*arm))
        # Accumulate independent longitudinal tracks. The underside,
        # backing and crown carry fewer stations than the weather lip.
        if tracks is None:
            tracks = [[] for _ in edge]
            run = [0.]
            for i, pos in enumerate(edge):
                run.append(run[-1] + dist(edge[i-1], pos))
        ring = [point(t, u, v) for u, v in edge]
        for i, pos in enumerate(ring):
            # Horizontal courses face the street at local -Y. If the axis
            # is turned, retain both lip profiles on potentially free sides.
            step = 1 if i in dense else 4
            if j in (-1,0,n,n+1) or (j % step == 0 and n-j >= (step+1)//2):
                tracks[i].append((t,pos))
        if end:
            sign = -1 if j < 0 else 1
            for i, pos in enumerate(ring):
                f.face(m, (point(t,0,0), ring[i-1], pos)[::sign], shift,
                       uv=((0.,0.), edge[i-1], edge[i])[::sign])
    # Triangulate each pair by its next station. Both neighbours refer
    # to the same points even across the texture seam.
    for i, right in enumerate(tracks):
        left=tracks[i-1]
        u,v=run[i:i+2]
        l=r=0
        while l+1<len(left) or r+1<len(right):
            a=left[l+1][0] if l+1<len(left) else float('inf')
            b=right[r+1][0] if r+1<len(right) else float('inf')
            face=[left[l][1],right[r][1]]
            uv=[(u,left[l][0]),(v,right[r][0])]
            if b<=a:
                r+=1
                face.append(right[r][1])
                uv.append((v,b))
            if a<=b:
                l+=1
                face.append(left[l][1])
                uv.append((u,a))
            f.face(m,face,shift,uv=uv)
    return True
