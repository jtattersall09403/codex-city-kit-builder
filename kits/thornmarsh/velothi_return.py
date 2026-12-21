"""Velothi pool edge and through portal. Metres, street at negative Y."""
from math import cos, sin, pi, hypot
import numpy as np


def build(f, width=4.0, height=4.0):
    """Preserve a 1.6 m throat and the floor while trimming the flanking wall."""
    if not 3.4 <= width <= 5.2 or not 3.8 <= height <= 4.8:
        raise ValueError('Outside the surveyed Velothi return')
    w=width/2
    spring=1.98
    peak=height-.97
    n=6 if f.lod else 12
    def edge(t,r):
        # Two tangent shoulders meet in a pointed mitre, with no flat lintel.
        return r*(1-t*t*(1.55-.55*t)),spring+(peak-spring+1.28*(r-.8))*t
    origin,rotation=f.org.copy(),f.R.copy()
    def bed(mat,before,packed):
        xyz=before.reshape(-1,3)
        local=(xyz-origin)@rotation
        keep=(abs(local[:,2])<1e-6)|(abs(local[:,2]-height)<1e-6)
        packed[keep,:3]=xyz[keep]
    vars(f).setdefault('normal_guides',[]).append(bed)
    for side in (-1,1):
        def section(x,y,z,X,Y,Z):
            return [(side*x,Y,z),(side*x,y,z),(side*X,y,Z),(side*X,Y,Z)][::side]
        # Full-depth wall closes around the opening, including its inner reveal.
        rings=[section(.80,0,0,w,.51,0)]
        for i in range(n+1):
            x,z=edge(i/n,.80)
            rings.append(section(x,0,z,w,.51,z))
        rings.append(section(0,0,height,w,.51,height))
        f.loft('ivory',rings,wrap=False)
        # Each stepped moulding is anchored into the masonry. Maintain the
        # same sill, spring, mitre and gold fillets at both cuts.
        for mat,a,b,depth in [('glaze',.80,.911,.105),('gilt',.911,.933,.115),
                              ('freestone',.933,1.048,.186),('patina',1.048,1.115,.222),
                              ('ivory',1.115,1.296,.306),('freestone',1.296,1.405,.37)]:
            run=[section(a,-depth,0,b,.026,0)]
            for i in range(n+1):
                x,z=edge(i/n,a)
                X,Z=edge(i/n,b)
                run.append(section(x,-depth,z,X,.026,Z))
            f.loft(mat,run,wrap=True)
        # Battered feet project beyond the arch. Keep the walking line inset.
        toe=min(1.63,w-.05)
        f.loft('patina',[section(1.088,-.612,0,toe,.063,0),
                         section(1.090,-.59,.42,toe-.03,.063,.42),
                         section(1.106,-.563,.466,toe-.046,.063,.466)],wrap=True)
        f.loft('freestone',[section(1.12,-.548,.452,toe-.06,.055,.452),
                             section(1.13,-.479,.74,1.455,.055,.74),
                             section(1.16,-.372,spring,1.396,.055,spring)],wrap=True)
        f.hit(side*(w+.80)/2,.201,spring/2,w-.80,.62,spring)
        f.hit(side*1.17,-.228,spring/2,.461,.295,spring)
        f.hit(side*(toe+1.09)/2,-.315,.34,toe-1.09,.575,.68)
        for i in range(4):
            x,z=edge(i/4,.8)
            X,Z=edge((i+1)/4,.8)
            f.hit(side*(w+x)/2,.18,(z+Z)/2,w-x,.662,Z-z)
    f.hit(0,.105,(height+peak)/2,width,.81,height-peak)
    f.socket('left',-w,0,0)
    f.socket('right',w,0,0)
    f.socket('passage',0,.255,0)
    pool(f)


def pool(f):
    """Curved glazed plinth, mitred stone coping and a repeating gilded arcade."""
    radius=1.24
    span=pi/2
    count=5
    def point(a,d,z):
        return (1.41+radius-(radius+d)*cos(a),-.46-(radius+d)*sin(a),z)
    def sweep(mat,profile,a,b,steps):
        f.loft(mat,[[point(t,d,z) for d,z in profile[::-1]]
                    for t in np.linspace(a,b,steps+1)],wrap=True)
    pieces=count*(2 if f.lod else 4)
    sweep('patina',[(-.14,0),(.14,0),(.14,.144),(-.14,.144)],0,span,pieces)
    sweep('glaze',[(-.115,.134),(.115,.134),(.115,.485),(-.115,.485)],0,span,pieces)
    for i in range(count):
        a,b=span*i/count,span*(i+1)/count
        sweep('freestone',[(-.164,.473),(.164,.473),(.164,.559),(.15,.579),
                           (-.15,.579),(-.164,.559)],a,b,2 if f.lod else 4)
        for j in (-1,1):
            u=(a+b)/2
            arc=[]
            for t in np.linspace(0,1,3 if f.lod else 6):
                x=u+j*(b-a)/2*(1-t*t)
                z=.217+.235*t
                arc.append([point(x,d,z+q) for d,q in
                            ((.094,-.021),(.14,-.021),(.14,.021),(.094,.021))][::j])
            f.loft('gilt',arc,wrap=True)
        with f.at(*point((a+b)/2,-.014,.29),a=(a+b)/2-pi/2):
            f.hit(0,0,0,2*radius*sin((b-a)/2)+.046,.314,.58)
    f.socket('pool_end',*point(span,0,0),pi/2)
