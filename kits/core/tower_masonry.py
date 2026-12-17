"""Closed stone newels and engaged tower spurs. Dimensions in metres."""
from math import ceil, cos, dist, floor, pi, sin
import numpy as np
from courses import bond
from quoin import _normals

def _beds(low,high,datum,pitch,core,far):
    # The painted beds share world height across all connected wall panels.
    # Break the long highlight at each course of a stair-facing arris.
    # Deep cuts occur only at selected bearing courses. On a distant
    # silhouette retain just the junctions between lifts.
    step=5 if far else (1 if core else 3)
    lip=0. if far else .007
    yield low,lip
    if lip:yield low+.027,0.
    for i in range(ceil((low+datum+.1)/(pitch*step)),floor((high+datum-.1)/(pitch*step))+1):
        z=i*step*pitch-datum
        if far or i%6:
            yield z,0.
            continue
        yield z-.029,0.
        yield z,.007
        yield z+.028,0.
    if lip:yield high-.027,0.
    yield high,lip

def _offset(chart,heads,period):
    # Select a starting stone long enough to turn the exposed corners.
    # A seam at the very edge would read like a cut veneer. Try the
    # closest alternative to the wall chart before shifting a whole stone.
    joints=np.sort(((heads.ravel()[:,None]-chart)%period).ravel())
    gaps=np.diff(joints,append=joints[0]+period)
    mid=(joints+.5*gaps+.5*period)%period-.5*period
    choices=np.where(gaps>=min(.098,gaps.max()))[0]
    return mid[choices[np.argmin(abs(mid[choices]))]]

def pier(f,x,y,z,w,d,h,b,*,core=False,landing=0.):
    """A walk-around square shaft (solid hull) or a spur engaged at +Y.

    Keep the stock rectangle and height as bearings. The stone repeat
    continues round the worn arris, with the spur chart cut at its hidden
    back corner. Widths near a multiple of the period can close exactly.

    Optional landing is rise per counterclockwise quarter-turn. Flight
    zero starts at (+X,-Y), height zero in the local frame. Leave the
    seating at the inside of each landing full for the adjoining treads.
    """
    if min(w,d)<.38 or h<.36 or not .006<=b<=.024 or landing<0.:
        raise ValueError('tower masonry section outside dressable dimensions')
    if core:f.hit(x,y,z,w,d,h)
    repeat,heads=bond('splash')  # identical twelve-course bond to oldstone
    datum=f.org[2]
    shift=(((f.org@f.R[:,0])+.359*f.org[1])/repeat%1,datum/repeat%1)
    if not core:shift=((shift[0]+(x-.5*w)/repeat)%1,shift[1])
    phase=x*7.53+y*2.61+f.R[0,0]*1.7+f.R[1,0]*3.18
    span=2*(w+d)
    closed=round(span/repeat)*repeat
    if core and abs(closed-span)<.10*span:span=closed
    scale=span/(2*(w+d))
    corners=np.array([0.,w,w+d,2*w+d])*scale
    chart=(corners if core else corners[:2])+shift[0]*repeat
    shift=((shift[0]+_offset(chart,heads,repeat)/repeat)%1,shift[1])
    marks=[]
    low,high=z-h/2,z+h/2
    def section(t,seat):
        rows=[]
        for i,(sx,sy) in enumerate(((-1,-1),(1,-1),(1,1),(-1,1))):
            a=phase+i*1.732
            run=sin(t*6.46+a)
            chip=max(0.,sin(12.92*t-a)+.54*cos(8.27*t+a)-.61)
            q=.38*seat+.00028*(1.+run) if core else seat+.0016+.0013*run+.0043*chip
            bearing=core and landing and abs((t-(i-1)*landing+2*landing)%(4*landing)-2*landing)<.58
            if bearing:q*=.14
            cx=x+sx*(.5*w-q)
            cy=y+sy*(.5*d-q)
            u=corners[i]
            if not core and i==3:u-=span
            if f.lod or (not core and i>=2):
                rows.append(((cx,cy,t),u))
            else:
                # Thin the shoulder on the spalled side, vary the cutting
                # angle, then develop each facet by its actual chord.
                radius=b*(1.64+.32*run+1.66*chip)+1.6*seat
                if bearing:radius=min(radius,.014+.0015*run)
                start=pi+i*pi/2
                facet=pi/4+.12*sin(t*9.7+a)
                pts=[]
                for angle in (start,start+facet,start+pi/2):
                    p=(cx+radius*(cos(angle)-sx),cy+radius*(sin(angle)-sy),t)
                    pts.append(p)
                    turn=angle+(.166*run+.088*chip)*(angle==start+facet)
                    marks.append((p,(cos(turn),sin(turn),.033*run)))
                rows.extend(((pts[0],u-dist(*pts[:2])),(pts[1],u),(pts[2],u+dist(*pts[1:]))))
            if core and not f.lod:
                p=(cx,y,t) if i%2 else (x,cy,t)
                rows.append((p,u+.5*(d if i%2 else w)*scale))
        return rows
    ring=None
    for t,seat in _beds(low,high,datum,repeat/len(heads),core,f.lod):
        prev,ring=ring,section(t,seat)
        n=len(ring)
        for i in range(n):
            j=(i+1)%n
            if prev:
                a,b0,c,e=prev[i],prev[j],ring[j],ring[i]
                wrap=span if (j==0 if core else j==n-1) else 0.
                f.face('oldstone',[a[0],b0[0],c[0],e[0]],shift,
                       uv=[(a[1],a[0][2]),(b0[1]+wrap,b0[0][2]),(c[1]+wrap,t),(e[1],t)])
            if t in (low,high):
                cap=[(x,y,t),ring[i][0],ring[j][0]]
                f.face('oldstone',cap if t==high else cap[::-1],shift)
    if marks:_normals(f,'oldstone',marks)
