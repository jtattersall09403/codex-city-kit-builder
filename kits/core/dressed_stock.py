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


def _trim_cap(tracks,radius):
    """Shorten game drip strips between eased beds, keeping the lip profile.

    Preserve short strokes along both exposed shoulders. The recessed
    land after the throat and the rear bevels can span farther when
    their geometry and chart remain straight. Keep the three end
    stations carrying the tangent walk, plus every break that moves the
    cross-section or the developed chart beyond the chord tolerance.
    """
    if len(tracks)!=14:
        return
    # The 20 mm seed pitch is already sampled every fourth cut away
    # from the ends. Leave room for station jitter, but do not combine
    # adjacent strokes on the nose just because the local chord is flat.
    for band,pitch in ((tracks[:5],.088),(tracks[5:6],.22),
                       (tracks[6:10],.22),(tracks[10:],.088)):
        stations=[row[0] for row in band[0]]
        if len(stations)<7 or any([row[0] for row in c]!=stations for c in band[1:]):
            continue
        limit=min(.0014,.135*radius)
        end=len(stations)-3
        keep={0,1,2,end,end+1,end+2}
        segments=[(2,end)]
        while segments:
            a,b=segments.pop()
            if a+1>=b:continue
            span=stations[b]-stations[a]
            cut=None
            worst=limit*limit
            for i in range(a+1,b):
                t=(stations[i]-stations[a])/span
                for c in band:
                    lo,mid,hi=c[a],c[i],c[b]
                    movement=sum((v-u-t*(w-u))**2 for u,v,w in zip(lo[1],mid[1],hi[1]))
                    chart=max(abs(mid[j]-lo[j]-t*(hi[j]-lo[j])) for j in (2,3))
                    error=max(movement,.25*chart*chart)
                    if error>worst:
                        worst,cut=error,i
            if cut is None:
                if span<=pitch:continue
                cut=(a+b)//2
            keep.add(cut)
            segments.extend(((a,cut),(cut,b)))
        for c in band:
            c[:]=[row for i,row in enumerate(c) if i in keep]


def course(f, m, x, y, z, w, d, h, bevel, shift, *, drip=False, exposed=False):
    """A closed stringcourse. The local length can follow either plan axis.

    The end beds, lower centreline and crown centreline retain the authored
    dimensions at source. The normal welded material relief follows as usual.
    The standard member uses a single developed section along the stock.
    On an exposed cap request drip=True for a cut under the -Y nose
    (+X for a long Y-axis block). Omit on flat bearing stock.

    Exposed members use a separate hand-distance profile with developed
    texture coordinates measured along every cut. A vertical stone uses
    its full height as the axis and keeps the local -Y face forward.
    """
    upright = exposed and h > max(w,d)
    if upright:
        w,h = h,w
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
        if upright:return (x-v, y+u, z+t)
        return (x-u, y+t, z+v) if along_y else (x+t, y+u, z+v)

    # Shorter stations pick out a broken lip between the longer tool runs.
    allowance = radius * .68
    pitch = .020 if drip and exposed else .124 if upright else .032
    n = max(8, ceil((length-2*allowance)/pitch))
    game = getattr(f,'profile','source')=='game'
    lip = game and drip and exposed and not upright
    if game and not lip:
        n=max(2,ceil(length/(.44 if exposed else .79)))
    corners = ((-1, -1), (1, -1), (1, 1), (-1, 1))
    # Leave a bearing behind the deepest possible broken lip.
    if drip and B < max(.08,6.8*radius):
        raise ValueError('drip requires a broader cap')
    tracks = None
    stations = (-1,-.5,*range(n+1),n+.5,n+1) if exposed and not upright and (not game or lip) else range(-1,n+2)
    for j in stations:
        end = j in (-1, n+1)
        s = (j + (.127*sin(j*2.39+seed) if 0 < j < n else 0)) / n
        t = (-half if j < 0 else half) if end else (length-2*allowance)*(s-.5)
        # Tangent step before each exposed end bed. The cap plane and its
        # clearance remain at the original station.
        eased = j in (-.5,n+.5)
        offset = allowance if end else 0.
        if eased:
            offset=allowance*(1-2**-.5)
            t=offset-half if j<0 else half-offset
        arm = min(1., max(0., min(s, 1-s)*length/.094))
        # Leave a flat pad at either eighth point on long courses. Wall
        # fittings and iron socket plates seat against this part of the face.
        pad = min(1., max(0., (abs(abs(t)-length*.375)-.154)/.091)) if length>=2.8 else 1.
        edge = []
        dense = set()
        medium = set()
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
            if exposed and not upright and k in (0,3):
                # Reserve heavy chips for the projecting lip. Light wear
                # along the back of the crown keeps its raised land intact.
                tool *= .59
                loss *= .185 if k == 3 else .75
            depth = radius * (1.08+arm*(.23*slow+.21*tool)+.94*loss)
            width = radius * (1.11+arm*(.27*tool-.17*slow)+1.30*loss)
            inset = offset if end or eased else arm*radius*pad*(.135+.085*tool+.039*slow+.75*loss)
            drop = offset if end or eased else arm*radius*(.092-.051*tool+.035*slow+.34*loss)
            if pad<1:
                depth = min(depth, H*(.324+.42*pad))
            # Two facets carry the highlight around the lip. Drift the tangent
            # point towards the fresh exposed fracture at an isolated chip.
            miter = .286 + arm*.042*sin(39.5*t+phase) + .128*loss
            contour = [(0., depth), (miter*width, miter*depth), (width, 0.)]
            if k == 0 and drip and not exposed:
                knee = .5*miter
                arc = .49+.088*loss
                contour = [(0.,depth), (knee*width,arc*depth),
                           (arc*width,knee*depth), (width,0.)]
            if k in (0,3) and exposed and not upright:
                # Blend the front shoulder into the flat with a continuous
                # tangent. The measured radius still varies with the chip.
                count = 4 if k == 3 and drip else 3
                contour=[(width*(1-cos(i*pi/(2*count))), depth*(1-sin(i*pi/(2*count)))) for i in range(count+1)]
            if game:
                if not exposed or k in (1,2):contour=[contour[0],contour[-1]]
                elif not lip or k==3:contour=[contour[0],contour[len(contour)//2],contour[-1]]
            if k in (0,3) or (along_y and not exposed):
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
                              -H+(offset if end or eased or lip else arm*radius*(.088+.074*tool)))])
            if k == 0 and exposed and not drip and not upright and not game:
                # Sample the weathered soffit from the nose to the seat.
                for frac in (.33,.67):
                    medium.add(len(edge))
                    edge.append(((-B+inset+width)*(1-frac),-H+drop*(1-frac)))
            if k == 1:seam = len(edge)
            if k in (2,3) or (along_y and not exposed) or (k == 0 and not drip):
                dense.add(len(edge))
            # The crown of a bearing course stays on its datum beneath
            # the cap. Keep the dropped throat and its flat land separate.
            if game and exposed and not upright and k==2 and not drip:
                edge.append((0.,q*(H-offset)))
                continue
            if game and not (lip and k==3):continue
            if k % 2 == 0:
                edge.append((0., q*(H-offset)))
            else:
                # Bias the chisel stroke across the face, preserving the bed.
                groove = max(0., cos(53.7*t+phase+.57*slow)-.35)
                if exposed and not upright:groove *= .42
                back = offset if end or eased else arm*radius*pad*(.142+.124*slow+.465*groove)
                v = .16*H*tool*arm
                if k==3 and drip and exposed:
                    # Round the broad face between the front arrises.
                    u0,v0=edge[-1]
                    u1,v1=edge[0]
                    belly=min(.84*back,.0014*arm*(.68+.32*slow))
                    if lip:
                        dense.add(len(edge))
                        edge.append((-B+back-belly,v))
                        continue
                    dense.update((len(edge)+1,len(edge)+2))
                    edge.extend([((u0-B+back)/2-.6*belly,(v0+v)/2),
                                 (-B+back-belly,v),
                                 ((u1-B+back)/2-.6*belly,(v1+v)/2)])
                else:edge.append((p*(B-back),v))
        # Accumulate independent longitudinal tracks. The underside,
        # backing and crown carry fewer stations than the weather lip.
        if tracks is None:
            tracks = [[] for _ in edge]
            run = [0.]
            for i, pos in enumerate(edge):
                run.append(run[-1] + dist(edge[i-1], pos))
        chart = run
        if exposed:
            # Develop the current section at each cut. Anchor the face to
            # the signed mid-height, and put the UV split against the wall.
            chart = [-edge[-1][1]]
            for i, pos in enumerate(edge):
                chart.append(chart[-1]+dist(edge[i-1],pos))
            perimeter=chart[-1]-chart[0]
        ring = [point(t, u, v) for u, v in edge]
        for i, pos in enumerate(ring):
            # Exposed returns use the specified face. If the default axis
            # is turned, retain both lip profiles on potentially free sides.
            step = 1 if i in dense else 2 if i in medium else 4
            if eased or j in (-1,0,n,n+1) or (j % step == 0 and n-j >= (step+1)//2):
                low,high=chart[i+1],chart[i+1]
                if exposed:
                    if i>=seam:high-=perimeter
                    if i>seam:low-=perimeter
                elif i==len(edge)-1:high=0.
                tracks[i].append((t,pos,low,high,t))
        if end:
            sign = -1 if j < 0 else 1
            for i, pos in enumerate(ring):
                f.face(m, (point(t,0,0), ring[i-1], pos)[::sign], shift,
                       uv=((0.,0.), edge[i-1], edge[i])[::sign])
    if lip:
        # Preserve the two tangent beds. Retreat by shorter steps across
        # the weathered return before allowing a long unbroken face.
        for i,track in enumerate(tracks):
            tracks[i]=[row for j,row in enumerate(track)
                       if j<6 or j>=len(track)-6 or (j-5)%4==0]
    # Carry the grain over the two eased end beds. The last station
    # advances more around the section than it does along the stone.
    # Project on the local tangent and measure the perpendicular walk.
    if exposed and not upright and (not game or lip):
        from math import sqrt
        for stop,direction in ((2,-1),(-3,1)):
            for i,track in enumerate(tracks):
                t,origin,left,right,_=track[stop]
                a=tracks[i-1][stop][1]
                b=tracks[(i+1)%len(tracks)][stop][1]
                before=dist(origin,a)
                after=dist(origin,b)
                tangent=[(u-v)/before+(w-u)/after for u,v,w in zip(origin,a,b)]
                width=sqrt(sum(k*k for k in tangent))
                for j in (stop+direction,stop+2*direction):
                    station,pos,*_=track[j]
                    delta=[u-v for u,v in zip(pos,origin)]
                    along=sum(k*v for k,v in zip(tangent,delta))/width
                    advance=sqrt(max(0.,sum(v*v for v in delta)-along*along))
                    track[j]=(station,pos,left+along,right+along,t+direction*advance)
    if lip:
        _trim_cap(tracks,radius)
    # Triangulate each pair by its next station. Both neighbours refer
    # to the same points even across the texture seam.
    for i, right in enumerate(tracks):
        left=tracks[i-1]
        l=r=0
        while l+1<len(left) or r+1<len(right):
            a=left[l+1][0] if l+1<len(left) else float('inf')
            b=right[r+1][0] if r+1<len(right) else float('inf')
            face=[left[l][1],right[r][1]]
            uv=[(left[l][3],left[l][4]),(right[r][2],right[r][4])]
            if b<=a:
                r+=1
                face.append(right[r][1])
                uv.append((right[r][2],right[r][4]))
            if a<=b:
                l+=1
                face.append(left[l][1])
                uv.append((left[l][3],left[l][4]))
            f.face(m,face,shift,uv=uv)
    return True
