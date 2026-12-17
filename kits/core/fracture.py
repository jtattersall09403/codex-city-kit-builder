"""Split round masonry. The bearing, supports and collision belong to the caller."""
from math import tau, pi, sin, cos, hypot, atan2, tanh, ceil


def wrap(f,material,rows,radius,angles):
    """Develop a stack of irregular round courses onto a single sheet.

    The first station is the back seam. Developed vertical distances include
    the cut of each spall. Reusing a from-scratch projection on each facet
    would repeat a narrow strip of the same stone around the whole drum.
    """
    n=len(rows[0])
    def ring(row):
        return row+[row[0]]
    prior=ring(rows[0])
    height=[p[2] for p in prior]
    distance=[radius*(a-angles[0]) for a in angles]+[radius*tau]
    for row in rows[1:]:
        current=ring(row)
        level=[h+hypot(*(q[j]-p[j] for j in range(3))) for h,p,q in zip(height,prior,current)]
        for i in range(n):
            a,b=distance[i:i+2]
            f.face(material,[prior[i],prior[i+1],current[i+1],current[i]],
                   uv=[(a,height[i]),(b,height[i+1]),
                       (b,level[i+1]),(a,level[i])])
        prior,height=current,level


def drum(f,stone,core,z0,r0,z1,r1,*,phase=0.,seam=1.25*pi):
    """Tapered remnant split obliquely through the core. Dimensions in metres.

    z0/r0 fix the lower bearing. z1/r1 give the centre and nominal radius
    of the fracture. Rotate the bedding plane with phase, independent of UVs.
    """
    from polish import circle
    if min(r0,r1,z1-z0)<=0:raise ValueError('invalid broken drum dimensions')
    n=max(16,ceil(tau*max(r0,r1)/.14)) if f.lod else circle(max(r0,r1),64,stone)
    r=min(r0,r1,(z1-z0)*.59)
    # Include both walls of an opened fissure in the angular sampling.
    # The fissure dies within the crown. It never splits the bearing.
    crack=phase+.42
    def angle(a):
        return abs(atan2(sin(a-crack),cos(a-crack)))
    angles=[seam+tau*i/n for i in range(n)]
    if not f.lod:
        angles=[a for a in angles if angle(a)>.094]
        angles.extend(seam+(crack+d-seam)%tau for d in (-.061,-.022,0,.016,.052))
        angles.sort()
        n=len(angles)
    def plane(x,y):
        u=(x*cos(phase)+y*sin(phase))/r1
        v=(y*cos(phase)-x*sin(phase))/r1
        return z1+r*(.17*u+.41*v+.091*tanh(37*(u-.36*v+.21))
                 -.062*tanh(62*(v+.18*u-.17))+.033*sin(8*v+3*u)
                 +.016*sin(23*u-11*v)+.011*cos(37*u+29*v))
    def loss(a):
        # Flakes struck off along the fracture. Narrow secondary
        # bites break the leading lip without serrating the whole profile.
        value=0.
        for at,w,depth in [(1.18,.29,.37),(.42,.15,.17),(2.6,.22,.24),
                            (4.47,.38,.33),(4.94,.15,.24),(5.84,.17,.27)]:
            d=abs(atan2(sin(a-at),cos(a-at)))
            value+=max(0.,1.-d/w)*depth
        return value
    layers=[(0,0),(.46,0),(.78,.13),(.92,.4),(1.,1.)] if f.lod else [
        (0,0),(.16,0),(.36,0),(.57,.02),(.76,.08),(.87,.19),
        (.93,.39),(.974,.72),(.993,.91),(1.,1.)]
    rows=[[] for _ in layers]
    for i in range(n):
        a=angles[i]
        b=a-phase
        chip=loss(b)
        bite=r*(.058+.023*cos(5*b)+.017*sin(16*b)+.012*cos(29*b)+.39*chip)
        cut=.21*max(0.,1.-angle(a)/.021)
        bite+=r*cut*.08
        top=plane(r1*cos(a),r1*sin(a))-r*(chip+cut+.026*sin(21*b)-.018)
        for row,(t,w) in zip(rows,layers):
            radius=r0+(r1-r0)*t-bite*w
            z=z0+t*(top-z0)
            row.append((radius*cos(a),radius*sin(a),z))
    wrap(f,stone,rows,(r0+r1)*.5,angles)
    lower=rows[0]
    upper=rows[-1]
    def flat(material,poly):
        f.face(material,poly,uv=[(p[0],p[1]) for p in poly])
    for i in range(n):flat(stone,[(0,0,z0),lower[i],lower[i-1]])
    last=upper
    for t in ((.79,.46,.15) if f.lod else (.965,.908,.838,.719,.585,.452,.32,.188,.085)):
        inside=[]
        for a,(x,y,z) in zip(angles,upper):
            u,v=x*t,y*t
            # A low step where the side flake meets the older stone.
            h=plane(u,v)+(z-plane(x,y))*t**6+.018*r*sin(16*u/r1+7*v/r1)*(1.-t)
            h-=r*.18*max(0.,1.-angle(a)/.021)*(1.-t**6)*min(1.,max(0.,(t-.29)/.31))
            inside.append((u,v,h))
        for i in range(n):
            flat(core,[last[i-1],last[i],inside[i],inside[i-1]])
        last=inside
    for i in range(n):flat(core,[last[i-1],last[i],(0,0,plane(0,0))])
