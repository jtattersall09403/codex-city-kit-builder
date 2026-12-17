"""Game silhouette stock. Mean profile stays aligned to authored contact rings."""
from math import cos,sin,ceil,pi,tau,acos

def stations(radius):
    # Preserve all four bearing axes. A percentage error alone leaves
    # broad footings unsupported beneath the outer tesserae of a floor.
    allowed=.003 if radius<1 else .0045
    return min(128,max(12,4*ceil((pi/4)/acos(1-min(.15,allowed/radius)))))

def stone_turn(f,mat,x,y,profile,angle):
    if len(profile)<2:return
    radius=max(r for _,r in profile)
    if radius<=0:raise ValueError('Missing radius')
    rings=section(mat,profile)
    n=stations(radius)
    # A centre fan keeps long, narrow wedges off the outer shoulder.
    pts=[(cos(j*tau/n+angle),sin(j*tau/n+angle)) for j in range(n)]
    rows=[[(x+r*c,y+r*s,z) for c,s in pts] for z,r in rings]
    for row,side in ((rows[0],-1),(rows[-1],1)):
        centre=(x,y,row[0][2])
        for i in range(n):f.face(mat,[centre,row[i-1],row[i]][::side])
    f.loft(mat,rows,cap=False)

def section(mat,profile):
    """Keep the master's broad beads at the break in the highlight.
    Add one extra circumferential band only when the master turns onto
    a visibly different face. Narrow ledges retain the authored section.
    """
    from polish import cut_profile
    from math import hypot
    rings=[profile[0]]
    for left,middle,right in zip(profile,profile[1:],profile[2:]):
        z,r=middle
        if r<.135:
            rings.append(middle)
            continue
        u,v=z-left[0],r-left[1]
        h,k=right[0]-z,right[1]-r
        if u>0 and h>0 and abs(u*k-v*h)<.00085*(u+h):continue
        if min(hypot(u,v),hypot(h,k))>.016 and (u*h+v*k)<.82*hypot(u,v)*hypot(h,k):
            turn=cut_profile((left,middle,right),mat)[1:-1]
            if len(turn)>=3 and hypot(turn[0][0]-z,turn[0][1]-r)>.005:
                # Bisect the tangent arms. Their chord passes through the
                # mid-point of the master quadratic.
                rings.extend(((z+a)*.5,(r+b)*.5) for a,b in (turn[0],turn[-1]))
                continue
        rings.append(middle)
    return rings+[profile[-1]]
