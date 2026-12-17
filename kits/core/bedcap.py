"""Explicit planar charts for settled, nearly horizontal filled rims."""
import numpy as np

def fill(f,material,rings,shift=(0,0),*,period=None):
    """Wrap the skirt and carry the material's metre register over the top.

    The rim must wind counter-clockwise in local XY and admit a fan from
    its first vertex, just as for Fabric.loft. Mild differences in rim
    height must not turn any one facet into its own chart. Keep the
    underside and side panels on the existing cuts.
    """
    points=np.asarray(rings,dtype=float)
    if (points.ndim!=3 or points.shape[0]<2 or points.shape[1]<3 or
            points.shape[2]!=3 or not np.isfinite(points).all()):
        raise ValueError('Expected rings with at least three XYZ stations')
    top=points[-1]
    spans=top[1:,:2]-top[0,:2]
    if not np.all((spans[:-1,0]*spans[1:,1]-spans[:-1,1]*spans[1:,0])>1.e-9):
        raise ValueError('Top rim must admit a positive XY fan')
    f.face(material,rings[0][::-1],shift)
    f.face(material,top,shift,uv=top[:,:2])
    f.loft(material,rings,shift,cap=False)
    if period is None:return
    # Smooth the exposed fill separately. At the rim the wrap and the
    # skirt share XYZ with the fill, so position alone cannot label it.
    origin=f.org.copy()
    frame=f.R.copy()
    def guide(mat,before,v):
        if mat!=material:return
        from tooling import smooth
        local=(before.reshape(-1,3)-origin)@frame
        low=top.min(axis=0)-1.e-5
        high=top.max(axis=0)+1.e-5
        rim=np.all((local>=low)&(local<=high),axis=1)
        register=np.all(abs(local[:,:2]/period+shift-v[:,6:])<1.e-5,axis=1)
        take=np.repeat((rim&register).reshape(-1,3).all(axis=1),3)
        cap=v[take]
        smooth(cap,95)
        v[take,3:6]=cap[:,3:6]
    vars(f).setdefault('normal_guides',[]).append(guide)
