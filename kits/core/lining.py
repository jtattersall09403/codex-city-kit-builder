"""Extrude a continuous half-elliptical masonry lining in local X/Z.

Course boundaries share the inner and outer surfaces. Return panels close
the two springings. The end cheeks preserve the material of each course.
"""
import math

def _course(f,material,outline,depth,start,finish):
    high=[(x,depth*.5,z) for x,z in outline]
    low=[(x,-depth*.5,z) for x,z in outline]
    f.face(material,high[::-1])
    f.face(material,low)
    for i in range(4):
        if i==1 and not start:continue
        if i==3 and not finish:continue
        f.face(material,[high[i-1],high[i],low[i],low[i-1]])

def barrel(f,x,spring,radius,rise,thickness,depth,materials,*,right_bed=None):
    """Use at least two courses listed from the positive X springing."""
    if not math.isfinite(x) or not math.isfinite(spring):raise ValueError('Invalid lining centre')
    materials=tuple(materials)
    n=len(materials)
    if n<2 or any(not math.isfinite(v) or v<=0 for v in (radius,rise,thickness,depth)):
        raise ValueError('Invalid barrel lining')
    # Fit only the outer bearing behind the receiving masonry. A thinner
    # crosswall must not expose the vault depth on its finished face.
    if right_bed is not None and not 0<right_bed<=thickness:
        raise ValueError('Invalid right springing bed')
    def station(i):
        t=i*math.pi/n
        inner=(x+radius*math.cos(t),spring+rise*math.sin(t))
        edge=x+(radius+thickness)*math.cos(t)
        if right_bed is not None:edge=min(edge,x+radius+right_bed)
        return inner,(edge,spring+(rise+thickness)*math.sin(t))
    prev=station(0)
    for i,m in enumerate(materials):
        curr=station(i+1)
        _course(f,m,[*prev,*curr[::-1]],depth,i==0,i+1==n)
        prev=curr
