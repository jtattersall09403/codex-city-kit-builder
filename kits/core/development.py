"""Continuous metre-scale UVs for a stack of closed sections, starting at point zero."""
import numpy as np

def sheet(rings):
    """Return UVs in original facet order. No duplicate endpoint on a section."""
    p=np.asarray(rings,dtype=float)
    if p.ndim!=3 or p.shape[2]!=3 or p.shape[0]<2 or p.shape[1]<3 or not np.isfinite(p).all():
        raise ValueError("Expected two or more matching finite closed sections")
    rise=np.diff(p,axis=0)
    travel=np.linalg.norm(rise,axis=2)
    # An oblique cut adds height along the stock. The two triangles in each
    # panel have different bases. Measure the area perpendicular to each.
    across=p-np.roll(p,1,axis=1)
    areas=np.linalg.norm(np.cross(across[:-1],rise),axis=2)
    other=np.roll(rise,1,axis=1)
    upper=np.linalg.norm(np.cross(across[1:],other),axis=2)
    area=areas+upper
    # Effective width of each end, ignoring coincident apex positions.
    floor=(areas/np.maximum(travel,1.e-12)).sum(axis=1)
    roof=(upper/np.maximum(np.roll(travel,1,axis=1),1.e-12)).sum(axis=1)
    cone=np.maximum(floor,roof)>1.9*np.minimum(floor,roof)
    length=travel+np.roll(travel,1,axis=1)
    perimeter=(area/np.maximum(length,1.e-12)).sum(axis=1)
    out=np.empty((*length.shape,4,2))
    # Give each profile its actual slant length. Fix one U per station
    # throughout a chart to avoid a seam at every change of radius. Divide
    # a strongly tapered piece when the effective perimeters depart by 60%.
    start=0
    while start<len(length):
        end=start+1
        if cone[start]:
            # Develop a steep taper as an annular sector, including cones.
            h=travel[start].mean()
            d=floor[start]-roof[start]
            theta=np.minimum(abs(d)/max(h,1.e-10),np.pi*2.)
            widths=area[start]/np.maximum(length[start],1.e-12)
            t=(widths.cumsum()-widths[0])/perimeter[start]*theta
            a=np.roll(t,1)
            t[0]=theta
            for indices,radius in (((0,1),floor[start]),((3,2),roof[start])):
                for k,angle in zip(indices,(a,t)):
                    out[start,:,k,0]=np.sin(angle)*radius/theta
                    out[start,:,k,1]=-np.sign(d)*np.cos(angle)*radius/theta
            start=end
            continue
        lo=hi=perimeter[start]
        while end<len(length) and not cone[end]:
            lo=min(lo,perimeter[end])
            hi=max(hi,perimeter[end])
            if hi>1.6*lo:break
            end+=1
        span=slice(start,end)
        # Weight the transverse steps by triangle area. Keep the seam
        # on section index zero regardless of slope.
        w=area[span].sum(0)/np.maximum(length[span].sum(0),1.e-12)
        u=w.cumsum()-w[0]
        v=np.vstack((np.zeros(len(w)),travel[span].cumsum(0)))
        # On a curved rail the outside of a bend is longer than the
        # inside. Keep the V gradient consistent with the transverse slope.
        along=travel[span]
        A=rise[span]/np.maximum(along[:,:,None],1.e-12)
        slope=v-np.roll(v,1,axis=1)
        residual=along-along.mean(axis=1)[:,None]
        weight=(residual**2).sum()
        numerator=weight+(slope[:-1]*(across[start:end]*A).sum(axis=2)).sum()
        numerator+=(slope[1:]*(across[start+1:end+1]*np.roll(A,1,axis=1)).sum(axis=2)).sum()
        denominator=weight+(slope[1:]**2).sum()+(slope[:-1]**2).sum()
        if denominator>1.e-20:
            blend=max(0.,min(1.,numerator/denominator))
            v=blend*v+(1-blend)*v.mean(axis=1)[:,None]
        t=out[span]
        t[:,:,0,0]=t[:,:,3,0]=np.roll(u,1)
        t[:,:,1,0]=t[:,:,2,0]=u
        t[:,0,1,0]=t[:,0,2,0]=w.sum()
        t[:,:,0,1]=np.roll(v[:-1],1,axis=1)
        t[:,:,1,1]=v[:-1]
        t[:,:,2,1]=v[1:]
        t[:,:,3,1]=np.roll(v[1:],1,axis=1)
        start=end
    return out


def panels(rings):
    """Batched equivalent of Fabric.face with a local planar UV basis."""
    p=np.asarray(rings,dtype=float)
    uv=sheet(p)
    prev=np.roll(p,1,axis=1)
    poly=np.stack((prev[:-1],p[:-1],p[1:],prev[1:]),axis=2).reshape(-1,4,3)
    flat=np.zeros_like(poly)
    flat[:,:,:2]=uv.reshape(-1,4,2)
    # Pinched ends can have repeated points. Keep a planar map on the
    # isolated panel if a visible triangle loses its UV area in this chart.
    a,b,c,d=flat.transpose(1,0,2)
    def area(x,y):
        return x[:,0]*y[:,1]-x[:,1]*y[:,0]
    r=area(b-a,c-a)
    s=area(c-a,d-a)
    bad=(r<1.e-12)|(s<1.e-12)
    if bad.any():
        a,b,c,d=poly[bad].transpose(1,0,2)
        unsafe=(((r[bad]<1.e-12)&(np.linalg.norm(np.cross(b-a,c-a),axis=1)>1.e-9))|
                ((s[bad]<1.e-12)&(np.linalg.norm(np.cross(c-a,d-a),axis=1)>1.e-9)))
        which=np.flatnonzero(bad)[unsafe]
        flat[which]=poly[which]
    return poly,flat


def cap_profile(outline):
    """Choose a common seam for two opposed triangle fans on a simple CCW cut.

    The near end starts at vertex zero. The reversed cap starts at the final
    vertex. Preserve both the outline and a valid existing seam. A deep pocket
    without two adjacent valid pivots requires a split into several sections.
    """
    points=list(outline)
    if len(points)<3 or any(not np.isfinite(p).all() or len(p)!=2 for p in points):
        raise ValueError('Expected finite 2D profile')
    def fan(i):
        ring=points[i:]+points[:i]
        x,y=ring[0]
        return min((u-x)*(b-y)-(v-y)*(a-x)
                   for (u,v),(a,b) in zip(ring[1:],ring[2:]))
    if min(fan(0),fan(-1))>1e-9:
        return points
    scores=[fan(i) for i in range(len(points))]
    score,index=max((min(value,scores[i-1]),i) for i,value in enumerate(scores))
    if score<=1e-9:
        raise ValueError('Split the section or correct its winding before capping')
    return points[index:]+points[:index]
