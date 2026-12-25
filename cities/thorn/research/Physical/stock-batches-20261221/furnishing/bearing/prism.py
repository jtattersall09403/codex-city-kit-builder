"""Clip all triangles to a physical clear prism including vertical faces."""
import numpy as np


def intersect(triangles,low,high):
    lo=np.array(low)
    hi=np.array(high)
    possible=((triangles.max(1)>=lo)&(triangles.min(1)<=hi)).all(1)
    for i in np.flatnonzero(possible):
        poly=list(triangles[i])
        for axis in range(3):
            for sign,k in ((1,lo[axis]),(-1,hi[axis])):
                if not poly:break
                out=[]
                a=poly[-1]
                for b in poly:
                    side_a=sign*(a[axis]-k)
                    side_b=sign*(b[axis]-k)
                    if (side_a<0)!=(side_b<0):
                        out.append(a+(b-a)*(side_a/(side_a-side_b)))
                    if side_b>=0:
                        out.append(b)
                    a=b
                poly=out
        if poly:
            yield int(i),np.array(poly)


def obstruction(materials,rect,height,limit=.31):
    x0,x1,y0,y1=rect
    low=(x0,y0,height+.0015)
    high=(x1,y1,height+limit)
    result={}
    for m,tri in materials.items():
        points={}
        for i,p in intersect(tri,low,high):
            side='left' if p[:,0].mean()<0 else 'right'
            points.setdefault(side,[]).append((i,p))
        for side,rows in points.items():
            p=np.concatenate([q for i,q in rows])
            inset=(p[:,0].max()-x0 if side=='left' else x1-p[:,0].min())*1000
            result[m+'/'+side]=dict(triangleIDs=[i for i,q in rows],
                 lo=p.min(0).tolist(),hi=p.max(0).tolist(),intrusionMM=float(inset))
    return result
