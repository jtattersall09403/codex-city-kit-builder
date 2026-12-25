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
    n=5 if f.lod else 10
    def edge(t,r):
        # Two tangent shoulders meet in a pointed mitre, with no flat lintel.
        return r*(1-t*t*(1.55-.55*t)),spring+(peak-spring+1.20*(r-.8))*t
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
        # Keep the reveal blue right around the jamb. The thin inner lip and
        # the recessed gold line between stone ridges follow the same mitre.
        # Both arch halves meet at x=0. Avoid coplanar closing caps there.
        courses=[('gilt',.800,.822,.159),('glaze',.822,1.002,.155),
                 ('freestone',1.002,1.095,.211),('ivory',1.095,1.196,.282),
                 ('freestone',1.196,1.383,.239),('ivory',1.383,1.463,.319)]
        for mat,a,b,depth in courses:
            run=[section(a,-depth,0,b,.014,0)]
            for i in range(n+1):
                x,z=edge(i/n,a)
                X,Z=edge(i/n,b)
                run.append(section(x,-depth,z,X,.014,Z))
            f.loft(mat,run,cap=False,wrap=True)
        # Inlay in the recessed voussoirs. Drop the fine line on the mid cut.
        if not f.lod:
            run=[]
            for i in range(n+1):
                x,z=edge(i/n,1.271)
                X,Z=edge(i/n,1.293)
                run.append(section(x,-.251,z,X,-.224,Z))
            f.loft('gilt',run,cap=False,wrap=True)
        # Three spreading steps on the approach. The curved coping lands
        # against the right foot. The first tread is clear of the blue lining.
        toe=min(1.855,w-.035)
        for i,(z,top,front) in enumerate(((0,.202,.755),(.19,.362,.638),(.35,.49,.544))):
            inner=1.083+.016*i
            outer=toe-.05*i
            f.loft('patina' if i==0 else 'freestone',[
                section(inner,-front,z,outer,.043,z),
                section(inner+.002,-front+.012,top-.017,outer-.008,.043,top-.017),
                section(inner+.009,-front+.026,top,outer-.021,.043,top)],wrap=True)
        f.loft('freestone',[section(1.132,-.503,.476,toe-.123,.035,.476),
                             section(1.153,-.419,.62,1.514,.035,.62),
                             section(1.177,-.365,.855,1.467,.035,.855),
                             section(1.193,-.349,spring,1.458,.035,spring)],wrap=True)
        f.hit(side*(w+.80)/2,.201,spring/2,w-.80,.62,spring)
        f.hit(side*1.17,-.228,spring/2,.461,.295,spring)
        f.hit(side*(toe+1.09)/2,-.332,.276,toe-1.09,.656,.552)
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
    pieces=count*(2 if f.lod else 3)
    sweep('patina',[(-.14,0),(.14,0),(.14,.144),(-.14,.144)],0,span,pieces)
    sweep('glaze',[(-.115,.134),(.115,.134),(.115,.485),(-.115,.485)],0,span,pieces)
    for i in range(count):
        a,b=span*i/count,span*(i+1)/count
        sweep('freestone',[(-.164,.473),(.164,.473),(.164,.559),(.15,.579),
                           (-.15,.579),(-.164,.559)],a,b,2 if f.lod else 3)
        for j in (-1,1):
            u=(a+b)/2
            arc=[]
            for t in np.linspace(0,1,3 if f.lod else 5):
                x=u+j*(b-a)/2*(1-t*t)
                z=.187+.253*t
                arc.append([point(x,d,z+q) for d,q in
                            ((.082,-.024),(.147,-.024),(.147,.024),(.082,.024))][::j])
            f.loft('gilt',arc,wrap=True)
        with f.at(*point((a+b)/2,-.014,.29),a=(a+b)/2-pi/2):
            f.hit(0,0,0,2*radius*sin((b-a)/2)+.046,.314,.58)
    f.socket('pool_end',*point(span,0,0),pi/2)
