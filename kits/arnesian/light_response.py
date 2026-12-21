"""Offline light trials on the packed, linear colour of the Arnesian lintel."""
import numpy as np

Y = np.array([.2126,.7152,.0722],'f')


def brightness(xyz,rgb,*,front=False):
    """Integral of a linearly interpolated vertex colour per unit surface area."""
    cells = np.asarray(xyz,float).reshape(-1,3,3)
    tone = np.asarray(rgb,float).reshape(-1,3,3)
    if cells.shape!=tone.shape or not np.isfinite(cells).all() or not np.isfinite(tone).all():
        raise ValueError('Expected one vertex colour per triangle corner')
    u,v = (cells[:,1:]-cells[:,:1]).transpose(1,0,2)
    crosses = np.cross(u,v)
    area2 = np.maximum(-crosses[:,1],0) if front else np.linalg.norm(crosses,axis=1)
    if not area2.sum()>0:
        raise ValueError('Surface has no area')
    return float(np.average(tone.mean(axis=1)@Y,weights=area2))


def balance(near,mid,*,front=False):
    """Limit large changes. Keep the dark score and unpainted bosses unchanged."""
    gains = {}
    for key in ('patina','ironred','malachite'):
        light = brightness(*near[key],front=front and key=='patina')
        dark = brightness(*mid[key],front=front and key=='patina')
        if min(light,dark)<=0:
            raise ValueError('Black material')
        gains[key] = float(np.clip(light/dark,.92,1.08))
    return gains


def wash(rgb,key,gains,*,oxide=1.):
    """Bake the trial directly at the 8-bit linear vertex boundary before interpolation."""
    rgb = np.asarray(rgb)
    scale = gains.get(key,1.)*np.asarray(oxide if key=='ironred' else 1.)
    if rgb.dtype!=np.uint8 or rgb.shape[-1]!=3 or scale.shape not in ((),(3,)) or not ((scale>0)&(scale<=1.5)).all():
        raise ValueError('Expected linear RGB bytes and a bounded gain')
    return np.clip(np.rint(rgb.astype(float)*scale),0,255).astype('u1')


def axes(xyz,uv,split,tangent):
    """Compare the stored vectors to increasing packed U and V on each triangle."""
    def direction(v):
        return v/np.maximum(np.linalg.norm(v,axis=1,keepdims=True),1e-10)
    p = np.asarray(xyz,float).reshape(-1,3,3)
    st = np.asarray(uv,float).reshape(-1,3,2)
    a,b = (p[:,1:]-p[:,:1]).transpose(1,0,2)
    u,v = (st[:,1:]-st[:,:1]).transpose(1,0,2)
    hand = np.sign(u[:,0]*v[:,1]-u[:,1]*v[:,0])[:,None]
    if (hand==0).any():
        raise ValueError('Collapsed UV triangle')
    U = direction((a*v[:,1:]-b*u[:,1:])*hand)
    V = direction((b*u[:,:1]-a*v[:,:1])*hand)
    def cosine(v,axis):
        return np.sum(direction(v.reshape(-1,3,3).mean(1))*axis,axis=1)
    result = np.column_stack((cosine(split,U),cosine(tangent,V)))
    if np.min(np.median(result,axis=0))<.95:
        raise ValueError('Unrecognised packed frame')
    return np.percentile(result,[5,50],axis=0).round(4).tolist()


def islands(xyz,uv):
    """Group triangles joined at a corner with the same position and UV."""
    cells = np.column_stack([xyz.reshape(-1,3),uv.reshape(-1,2)])
    parent = list(range(len(cells)//3))
    def root(i):
        while i!=parent[i]:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i
    seen = {}
    for j,corner in enumerate(cells):
        a = root(j//3)
        b = root(seen.setdefault(tuple(corner),a))
        parent[a] = b
    return np.array([root(i) for i in range(len(parent))])


def area(uv):
    delta = uv[:,1:]-uv[:,:1]
    return delta[:,0,0]*delta[:,1,1]-delta[:,1,0]*delta[:,0,1]


def register(near,mid,*,front=False):
    """Fit one translation per connected chart by projecting mid faces onto near.

    Coordinates in metres. Compare packed binary16 UVs. Retain every edge,
    triangle winding and seam. Fit once per shape without any camera inputs.
    """
    from embreex.rtcore_scene import EmbreeScene
    from embreex.mesh_construction import TriangleMesh
    def unit(v):
        return v/np.maximum(np.linalg.norm(v,axis=1,keepdims=True),1e-10)
    xyz0,uv0 = near
    xyz1,uv1 = mid
    a,b = [np.ascontiguousarray(p.reshape(-1,3,3),'f') for p in (xyz0,xyz1)]
    source,uv = [p.reshape(-1,3,2).astype(float) for p in (uv0,uv1)]
    charts = islands(b,uv)
    scene = EmbreeScene()
    hold = TriangleMesh(scene,a)
    # Sixteen interior quadrature samples, area-weighted across each chart.
    weights = np.array([(u+.333,v+.333,4-u-v-.666) for u in range(4) for v in range(4-u)]
                      +[(u+.667,v+.667,4-u-v-1.334) for u in range(3) for v in range(3-u)],'f')/4
    normal = np.cross(b[:,1]-b[:,0],b[:,2]-b[:,0])
    w = np.linalg.norm(normal,axis=1)
    n = np.repeat(unit(normal),len(weights),axis=0)
    p = (weights@b).reshape(-1,3)
    hits = scene.run(p+.022*n,-n,output=1)
    valid = ((hits['geomID']>=0)&(hits['tfar']<=.044)&
             ((unit(hits['Ng'])*n).sum(1)>.85))
    tri = np.flatnonzero(valid)//len(weights)
    u,v = hits['u'][valid],hits['v'][valid]
    ref = np.einsum('ij,ijk->ik',np.column_stack((1-u-v,u,v)),source[hits['primID'][valid]])
    delta = ref-(weights@uv).reshape(-1,2)[valid]
    adjusted = uv.copy()
    count = focused = 0
    for k in np.unique(charts):
        group = charts==k
        mask = group[tri]
        if mask.sum()<6:
            continue
        diffuse = delta[mask]
        scale = w[tri[mask]]
        z = np.average(np.exp(2j*np.pi*diffuse),axis=0,weights=scale)
        use_front = False
        if min(np.abs(z))<.85 and front:
            # A single wrap on mid can span four independent maps on near.
            # Fit the principal face at -Y and measure the unfit sides separately.
            face = unit(normal)[tri[mask],1]<-.95
            if face.sum()<6 or scale[face].sum()<scale.sum()*.125:
                continue
            scale,diffuse = scale[face],diffuse[face]
            z = np.average(np.exp(2j*np.pi*diffuse),axis=0,weights=scale)
            use_front = True
        if min(np.abs(z))<.85:
            continue
        offset = np.angle(z)/(2*np.pi)
        def error(x):
            return np.average(np.linalg.norm(x-np.rint(x),axis=1),weights=scale)
        if error(diffuse-offset)>=.8*error(diffuse):
            continue
        chunk = uv[group]
        trial = (chunk+offset).astype('f2').astype(float)
        # Half conversion can collapse a short edge or change its texel density.
        ratio = area(trial)/area(chunk)
        edge = np.roll(chunk,1,axis=1)-chunk
        after = np.roll(trial,1,axis=1)-trial
        change = np.linalg.norm(after-edge,axis=2)/np.linalg.norm(edge,axis=2)
        if np.max(np.abs(ratio-1))>.025 or np.max(change)>.025:
            continue
        adjusted[group] = trial
        count += 1
        focused += int(use_front)
    return adjusted.reshape(uv1.shape),dict(islands=len(np.unique(charts)),moved=count,principalFace=focused,
                probes=int(valid.sum()),areaRatioRange=np.percentile(area(adjusted)/area(uv),[0,100]).round(5).tolist())
