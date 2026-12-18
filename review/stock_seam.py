"""Directional coverage of narrow seams in an opaque triangle buffer.

For a stock_sight frame (row, packed, ids, stats, alpha), first exclude cutouts.
Use all the triangles in their original order. Never omit the surrounding stock.

    xyz = np.concatenate([v.reshape(-1,3,8)[:,:,:3] for v,_ in packed.values()])
    owner = np.concatenate([a for _,a in packed.values()])
    target = np.flatnonzero(owner == ids.index(family))
    result = probe(xyz, target, [0,1,0])

A witness is local to one ray. Occlusion applies to the stated projection
only. Neither implies a visible screen pixel or an accessible camera.
"""
import numpy as np
import shapely as sh


def _clip(poly, height):
    """Clip a convex polygon to the positive side of a linear function."""
    keep = []
    for i, b in enumerate(height):
        a = height[i-1]
        if (a > 0) != (b > 0):
            keep.append(poly[i-1] + a/(a-b)*(poly[i]-poly[i-1]))
        if b > 0:
            keep.append(poly[i])
    return np.asarray(keep)


def _remaining(target, blockers, top, tolerance):
    # Projected Z is affine over one triangle, including a tilted return.
    plane = np.linalg.solve(np.c_[target[:,:2], np.ones(3)], target[:,2])
    full = ((blockers[:,:,2].min(1) > target[:,2].max()+tolerance)
            & (blockers[:,:,2].max(1) < top))
    masks = list(sh.polygons(blockers[full,:,:2]))
    for block in blockers[~full]:
        cut = _clip(block, top-block[:,2])
        if len(cut) < 3:
            continue
        cut = _clip(cut, cut[:,2] - cut[:,:2] @ plane[:2] - plane[2] - tolerance)
        if len(cut) >= 3:
            masks.append(sh.Polygon(cut[:,:2]))
    masks = [m for m in masks if m.is_valid and m.area > 0]
    gaps = sh.Polygon(target[:,:2]).difference(sh.union_all(masks))
    # Near-coincident edges can confuse the union. Subtract the original
    # clipped shields again before calling a narrow remnant a candidate.
    for mask in masks:
        if gaps.is_empty:
            break
        if mask.intersects(gaps):
            gaps = gaps.difference(mask)
    return gaps


def _first(tri, eye, ray, wanted, tolerance):
    """Independent one-sided ray test in local XYZ, including target ties."""
    a,b,c = tri.transpose(1,0,2)
    u,v = b-a,c-a
    h = np.cross(ray,v)
    dot = lambda x,y: np.einsum('ij,ij->i', x,y)
    det = dot(u,h)
    rows = np.flatnonzero(det > 0)
    rel = eye - a[rows]
    q = np.cross(rel,u[rows])
    x = dot(rel,h[rows])/det[rows]
    y = (q @ ray)/det[rows]
    t = dot(q,v[rows])/det[rows]
    valid = (t >= 0) & (x >= -1e-11) & (y >= -1e-11) & (x+y <= 1+1e-11)
    subject = valid & wanted[rows]
    if not subject.any():
        return None
    n = np.argmin(np.where(subject,t,np.inf))
    other = t[valid & ~wanted[rows]].min(initial=np.inf)
    if other <= t[n] + tolerance:
        return None
    return dict(eye=eye.tolist(), aim=(eye+t[n]*ray).tolist(), triangle=int(rows[n]),
                marginMM=float((other-t[n])*1000) if np.isfinite(other) else None)


def probe(triangles, target_indices, toward_eye, setback=.56, *, tolerance=1e-6):
    """Probe small target groups in a shared opaque, front-face-only mesh.

    Give N x 3 x 3 local XYZ in metres and zero-based triangle indices.
    The parallel eye plane sits setback metres beyond the closest target.
    Tolerance is depth separation in metres. Areas sum per front triangle
    and may count overlaps. A depth tie or unverified gap remains unresolved.
    The reported radius is a local in-plane estimate, not a joint width.
    """
    tri = np.asarray(triangles,dtype=float)
    ids = np.asarray(target_indices)
    d = np.asarray(toward_eye,dtype=float)
    if tri.ndim!=3 or tri.shape[1:]!=(3,3) or not np.isfinite(tri).all():
        raise ValueError('Expected finite N x 3 x 3 triangles')
    if (ids.ndim!=1 or not ids.size or ids.dtype.kind not in 'iu'
            or ids.min()<0 or ids.max()>=len(tri)):
        raise ValueError('Expected nonempty zero-based target indices')
    if (d.shape!=(3,) or not 0 < np.linalg.norm(d) < np.inf
            or not np.isfinite(setback) or not 0<tolerance<setback):
        raise ValueError('Invalid view direction, depth tolerance or setback')
    wanted = np.zeros(len(tri),bool)
    wanted[ids] = True
    d = d / np.linalg.norm(d)
    across = np.cross(np.eye(3)[np.argmin(abs(d))],d)
    across /= np.linalg.norm(across)
    basis = np.column_stack([across,np.cross(d,across),d])
    centre = tri[wanted].mean((0,1))
    local = (tri-centre) @ basis
    lo,hi = local.min(1),local.max(1)
    top = hi[wanted,2].max()+setback
    u,v = tri[:,1]-tri[:,0], tri[:,2]-tri[:,0]
    normal = np.cross(u,v)
    # A rigid transform can leave tiny signed areas on edge-on faces.
    # Exclude these from the plane solve, keeping the full independent ray test.
    threshold = 1e-12*np.linalg.norm(u,axis=1)*np.linalg.norm(v,axis=1)
    front = normal @ d > threshold
    selected = np.flatnonzero(wanted & front)
    possible = front & ~wanted & (lo[:,2] < top)
    area = residual = 0.
    witness = None
    for j in selected:
        active = (possible & (hi[:,2] > lo[j,2])
                  & (lo[:,:2] <= hi[j,:2]).all(1) & (hi[:,:2] >= lo[j,:2]).all(1))
        area += (normal[j] @ d)/2
        gaps = _remaining(local[j], local[active], top, tolerance)
        residual += gaps.area
        for patch in sh.get_parts(gaps):
            if patch.area <= 0:
                continue
            line = sh.maximum_inscribed_circle(patch,tolerance=5e-6)
            point = sh.get_coordinates(line)[0]
            if witness and line.length*1000 <= witness['radiusMM']:
                continue
            eye = centre + basis @ [*point,top]
            hit = _first(tri,eye,-d,wanted,tolerance)
            if hit:
                witness = dict(hit,radiusMM=float(line.length*1000))
    state = ('edge-or-reverse' if not len(selected) else 'visible' if witness
             else 'unresolved' if residual>0 else 'occluded')
    return dict(status=state, towardEye=d.tolist(), setback=float(setback),
                tolerance=float(tolerance), front=len(selected), witness=witness,
                projectedMM2=float(area*1e6), residualMM2=float(residual*1e6))
