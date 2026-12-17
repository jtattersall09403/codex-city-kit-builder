"""Fit a continuous metre-scale repeat chart on one carved height field.

Call only for an independent, connected relief with an unregistered repeat
texture. X and Z parameterize the original tablet, Y measures relief depth.
Keep authored paint UVs and adjoining matched surfaces on their existing charts.
"""
import numpy as np


def relief_chart(points, triangles):
    """Return one UV per point using area-weighted as-rigid-as-possible fitting."""
    from scipy.sparse import coo_matrix,diags
    from scipy.sparse.linalg import splu
    p=np.asarray(points,dtype=float)
    uv=p[:,[0,2]].copy()
    ids,local=np.unique(triangles,return_inverse=True)
    if not len(ids):
        return uv
    faces=local.reshape(-1,3)
    ref=uv[ids]
    heights=p[ids,1]
    edge=ref[faces[:,1:]]-ref[faces[:,:1]]
    area=np.linalg.det(edge)
    if not np.all(np.isfinite(area)) or not np.all(area*area[0]>0):
        raise ValueError('Relief needs a consistently wound nondegenerate chart')
    inv=np.linalg.inv(edge)
    rise=heights[faces[:,1:]]-heights[faces[:,:1]]
    gradient=(inv@rise[...,None])[...,0]
    slope=np.linalg.norm(gradient,axis=1)
    length=np.hypot(1.,slope)
    # A gently cut plate already uses the correct chart within ten percent.
    if length.max()<=1.1:
        return uv
    unit=gradient/np.maximum(slope[:,None],1.e-15)
    # Convert planar gradients to orthonormal surface gradients by dividing
    # only their uphill component by the local arc length factor.
    metric=np.eye(2)+(1/length-1)[:,None,None]*unit[:,:,None]*unit[:,None,:]
    basis=metric@inv@np.array([[-1.,1.,0.],[-1.,0.,1.]])
    rows=np.repeat(np.arange(2*len(faces)),3)
    cols=np.repeat(faces,2,axis=0).ravel()
    G=coo_matrix((basis.ravel(),(rows,cols)),shape=(2*len(faces),len(ids))).tocsr()
    # Pin translation only. A fixed outer boundary compresses the carving
    # back into the flat disc and transfers strain into the surrounding field.
    free=G[:,1:]
    rhs=free.T@diags(np.repeat(abs(area)*length,2))
    solver=splu((rhs@free).tocsc())
    origin=G@ref
    current=ref.copy()
    for _ in range(12):
        J=(G@current).reshape(-1,2,2)
        a=J[:,0,0]+J[:,1,1]
        b=J[:,0,1]-J[:,1,0]
        rot=np.column_stack((a,b,-b,a))/np.maximum(np.hypot(a,b)[:,None],1.e-15)
        current[1:]=ref[1:]+solver.solve(rhs@(rot.reshape(-1,2)-origin))
    # Spread the remaining strain on the steepest walls across the adjoining
    # relief. Limit principal lengths toward 3/4 to 4/3 of their metric size.
    # A 2D differential splits into conformal and reflected components with
    # lengths r and t. The signed singular values are r+t and r-t.
    for _ in range(24):
        a,b,c,d=(G@current).reshape(-1,4).T
        x,y,u,v=(a+d)*.5,(b-c)*.5,(a-d)*.5,(b+c)*.5
        r,t=np.hypot(x,y),np.hypot(u,v)
        hi=np.clip(r+t,.75,4/3)
        lo=np.clip(r-t,.75,4/3)
        ix=.5*(hi+lo)/np.maximum(r,1.e-15)
        iu=.5*(hi-lo)/np.maximum(t,1.e-15)
        target=np.column_stack((ix*x+iu*u,ix*y+iu*v,iu*v-ix*y,ix*x-iu*u))
        current[1:]=ref[1:]+solver.solve(rhs@(target.reshape(-1,2)-origin))
    change=current-ref
    change-=change.mean(axis=0)
    # Some height fields cannot unfold continuously. Back off to a consistent
    # chart instead of introducing a reversed tangent or a discontinuous cut.
    for _ in range(12):
        trial=ref+change
        determinant=np.linalg.det(trial[faces[:,1:]]-trial[faces[:,:1]])
        if np.all(determinant/area>.1):
            uv[ids]=trial
            break
        change*=.5
    return uv
