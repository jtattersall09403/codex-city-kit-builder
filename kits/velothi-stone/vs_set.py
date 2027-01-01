"""Finish any piece or whole assembly. Native dimensions stay in metres.

Use the maker's span and height arguments for occupied parts. Uniform scale
is for fittings and fragments without a fixed doorway or stair pitch.
"""
import numpy as np
from vs_stock import ASH, FLOOR, TRIM, WALL, Mesh, OWN, unit


def part(make, *args, scale=1., colours=None, **kwargs):
    """Call a maker with its own measures. Tint by sheet, e.g. {WALL: (.7,.8,1.)}."""
    m = make(*args, **kwargs)
    if not np.isfinite(scale) or scale <= 0:
        raise ValueError("positive finite scale required")
    result = Mesh()
    for mat, rgb in (colours or {}).items():
        if mat not in OWN or np.shape(rgb) != (3,) or not np.isfinite(rgb).all() or np.min(rgb) < 0:
            raise ValueError(f"unknown sheet or invalid RGB multiplier for {mat}")
    for mat, rows in m.parts.items():
        rgb = (colours or {}).get(mat, 1.)
        result.parts[mat] = [(p*scale, uv, c*rgb, n) for p, uv, c, n in rows]
    for b in m.boxes:
        result.solid(np.asarray(b[:3])*scale, np.asarray(b[3:6])*scale, b[6])
    for h in m.hulls:
        result.hull(np.asarray(h)*scale)
    return result


def finish(prefix, assembly, colours):
    """Return a new set of named makers with all snaps and placements unchanged."""
    makers, refs = assembly
    if not prefix:
        raise ValueError("name the finish so its parts can stand beside the originals")
    return ({prefix+k: lambda maker=maker: part(maker, colours=colours)
             for k, maker in makers.items()},
            [(prefix+k, *pose) for k, *pose in refs])


def tide(make, z=0., seed=0, *, inland=False, coastal=False):
    """Wrap a maker. z is the origin's height above the sea in metres.
    Use inland for freshwater stains alone. Salt crust below the wrack line, orange lichen on the drier courses.
    Use coastal on exposed basalt to carry the tide sheet across the whole face and its returns.
    """
    def make_worn():
        m = make()
        result = Mesh()
        result.boxes, result.hulls = m.boxes.copy(), m.hulls.copy()
        rng = np.random.default_rng(seed)
        phase = rng.uniform(0, 6.28)
        stone = []
        for mat, (p, uv, c, n) in m.merged().items():
            if mat in (WALL, TRIM, FLOOR):
                stone.append(p)
                x, y, h = np.moveaxis(p, -1, 0)
                height = h+z+.09*np.sin(x*3+y*4+phase)
                wet = np.clip((1.85-height)/1.45, 0, 1)[..., None]
                if inland:
                    stain = np.clip((.62-height)/.65, 0, 1)[..., None]
                    c = c*(1-stain*[.46, .29, .43])
                    result.parts.setdefault(mat, []).append((p, uv, c, n))
                    continue
                salt = np.clip(1-abs(height-.53)/.40, 0, 1)[..., None]
                c = np.minimum(1., c*(1-wet*[.42, .32, .58])+salt*[.49, .49, .46])
                if coastal:
                    # The tide sheet already contains the broken salt line.
                    # Let it run around the stones without cutting ribbons
                    # out of the walls where two coarse triangles meet.
                    _shore(result, mat, p, uv, c, n, z, phase)
                else:
                    _salt(result, mat, p, uv, c, n, z, phase)
            else:
                result.parts.setdefault(mat, []).append((p, uv, c, n))
        if stone and not inland:
            _colonies(result, np.concatenate(stone), z, rng)
        return result
    return make_worn


def _shore(m, mat, p, uv, c, n, z, phase):
    from vs_stock import LITTORAL, BRINE
    normals = unit(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]))
    low = (p[...,2].min(1)+z < 1.44) & (p[...,2].max(1)+z > -.5)
    flank = low & (abs(normals[:,2]) < .72)
    for mask, sheet in ((~low,mat),(flank,LITTORAL),(low & ~flank,BRINE)):
        if not mask.any():
            continue
        a = p[mask]
        if sheet == mat:
            tex, tint = uv[mask], c[mask]
        elif sheet == LITTORAL:
            direction = unit(np.cross([0.,0.,1.], normals[mask]))
            u = np.sum(a*direction[:,None],axis=2)
            h = a[...,2]+z
            tex = np.stack([u/3+phase,.24+(h+.047*np.sin(6*u+phase))/3],2)
            tint = np.clip(.32+.62*c[mask],.37,1.12)
        else:
            tex, tint = a[...,:2]*.54, c[mask]
        m.tris(sheet,a,tex,tint,n[mask])


def _split(poly, level):
    """Cut a convex polygon, interpolating every channel at each crossing."""
    low, high = [], []
    a = poly[-1]
    for b in poly:
        if (a[-1] < level) != (b[-1] < level):
            joint = a+(b-a)*((level-a[-1])/(b[-1]-a[-1]))
            low.append(joint)
            high.append(joint)
        (low if b[-1] < level else high).append(b)
        a = b
    return np.asarray(low), np.asarray(high)


def _salt(m, mat, p, uv, c, n, z, phase):
    """Replace the wetted strip in place. No second skin over the masonry.
    Let the crust thin at its two broken edges, especially on carved ribs.
    """
    # Split the coarsest triangles near the water. Otherwise a whole
    # storey shares two samples of the waterline, making the salt ruler straight.
    for _ in range(3):
        cross = np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
        lo = p[...,2].min(1)+z
        hi = p[...,2].max(1)+z
        large = (lo < .89) & (hi > .08) & (np.linalg.norm(cross,axis=1) > .48)
        if not large.any():
            break
        def refine(q):
            a,b,c0 = np.moveaxis(q[large],1,0)
            ab,bc,ca = (a+b)*.5,(b+c0)*.5,(c0+a)*.5
            return np.concatenate([q[~large],np.stack([a,ab,ca],1),np.stack([ab,b,bc],1),
                                   np.stack([ca,bc,c0],1),np.stack([ab,bc,ca],1)])
        p,uv,c,n = map(refine,(p,uv,c,n))
        n = unit(n)
    x, y, h = np.moveaxis(p, -1, 0)
    level = h+z+.085*np.sin(7*x+5*y+phase)+.06*np.cos(13*y-11*x)
    cross = np.cross(p[:, 1]-p[:, 0], p[:, 2]-p[:, 0])
    normal = unit(cross)
    cut = (level.min(1) < .565) & (level.max(1) > .365) & (abs(normal[:, 2]) < .76)
    # Rain shadows leave patches of the joint visible all the way down.
    pools = np.sin(3.7*x+phase)*np.cos(4.1*y-phase)+.42*np.cos(7*x-9*y)
    cut &= pools.mean(axis=1)>.07
    # Salt in a reveal darkens the stone instead of bleaching the whole arch.
    cut &= abs(normal[:,2])<.28
    if mat == TRIM:  # leave the narrow carved arrises visible through the salt
        cut &= np.linalg.norm(cross, axis=1) > .095
    if (~cut).any():
        m.parts.setdefault(mat, []).append(tuple(q[~cut] for q in (p, uv, c, n)))
    if not cut.any():
        return
    data = np.concatenate((p[cut], uv[cut], c[cut], n[cut], level[cut, :, None]), axis=2)
    dry, crust = [], []
    for face in data:
        below, rest = _split(face, .365)
        belt, above = _split(rest, .565)
        # Leave the original joints above and below the narrow chalk rim.
        # Brine darkens the stone nearly to green below it.
        if len(below):
            below[:,5:8]*=[.41,.78,.51]
        if len(above):
            t=np.exp(-3.4*(above[:,-1:]-.565))
            above[:,5:8]+=t*[.18,.19,.08]
        for q in (below, above):
            dry.extend(q[[0, j-1, j]] for j in range(2, len(q)))
        if mat == TRIM or len(belt) == 3:
            crust.extend(belt[[0, j-1, j]] for j in range(2, len(belt)))
        else:
            mid = belt.mean(axis=0)
            crust.extend([mid, a, b] for a, b in zip(np.roll(belt, 1, axis=0), belt))
    if dry:
        q = np.asarray(dry)
        m.tris(mat, q[..., :3], q[..., 3:5], q[..., 5:8], unit(q[..., 8:11]))
    q = np.asarray(crust)
    p = q[..., :3]
    # Project across the dominant wall plane at the ash sheet's native scale.
    a = np.cross(p[:, 1]-p[:, 0], p[:, 2]-p[:, 0])
    u = unit(np.cross([0., 0., 1.], a))
    v = np.cross(unit(a), u)
    uv = p @ np.stack((u, v), axis=2)/2.5
    x, y, h = np.moveaxis(p, -1, 0)
    grit = .21*np.sin(17*x-11*y+phase)+.16*np.cos(23*y+13*x+h*7)
    core = 1-abs(q[..., -1]-.465)/.1
    chalk = np.clip(.32+.37*core+grit, .12, .86)
    m.tris(ASH, p, uv, chalk[..., None]*[1., .97, .88], unit(q[..., 8:11]))


def _colonies(m, p, z, rng):
    """Sample exposed stone by area. Each frilled crust stays within its
    host triangle, with the rim bedded in the stone and a raised centre."""
    cross = np.cross(p[:, 1]-p[:, 0], p[:, 2]-p[:, 0])
    area = np.linalg.norm(cross, axis=1)*.5
    height = p[..., 2].mean(axis=1)+z
    weight = area*(unit(cross)[:, 2] > -.25)*(height > .08)*np.clip(5/height.clip(.1), .12, 1)
    count = min(47, round(weight.sum()/1.48))
    if not count:
        return
    hosts = rng.choice(len(p), count, p=weight/weight.sum())
    # Each colony has one large rosette and smaller scattered lobes.
    a = p[hosts]
    centre = rng.dirichlet([2., 2., 2.], count)[:, None] @ a
    normal = unit(cross[hosts])
    u = unit(a[:, 1]-a[:, 0])
    v = np.cross(normal, u)
    axes = np.stack((u, v), axis=1)
    # Work in the triangle's tangent plane with the colony as origin.
    corners = (a-centre) @ axes.transpose(0, 2, 1)
    radius = rng.uniform(.031, .087, (count, 1, 1))
    for size in (1., .67, .46, .28, .20):
        offset = rng.normal(0, 1-size, (count, 1, 2))*radius*1.9
        angles = np.arange(7)*np.pi*2/7+rng.uniform(0, 1, (count, 1))
        ring = np.stack((np.cos(angles), np.sin(angles)), axis=-1)
        ring *= radius*size*rng.uniform(.45, 1.35, (count, 7, 1))
        # Shorten each ray at the first edge. Reject centres outside.
        edge = np.roll(corners, -1, axis=1)-corners
        inward = unit(np.stack((-edge[..., 1], edge[..., 0]), axis=-1))
        room = np.sum((offset-corners)*inward, axis=-1)
        scale = room[:, None]/np.maximum(-ring @ inward.transpose(0, 2, 1), 1e-9)
        ring *= np.clip(scale.min(axis=2, keepdims=True), 0, 1)
        xy = offset+np.concatenate((np.zeros_like(offset), ring), axis=1)
        q = centre+xy @ axes
        valid = (room.min(axis=1) > .022) & (q[:, 0, 2]+z > .12)
        if not valid.any():
            continue
        q[:, 0] += normal*(.012+.012*size)
        q[:, 1:] -= normal[:, None]*.002
        col = np.where(q[:, :1, 2]+z < .84, [1., .96, .86], [1.21, .47, .084])
        colour = col[:, None]*rng.uniform(.55, 1., (count, 8, 1))
        colour[:, 0] = col
        fan = np.array([(0, k, k % 7+1) for k in range(1, 8)])
        m.tris(ASH, q[valid][:, fan], xy[valid][:, fan]/2.5, colour[valid][:, fan])


def section(make, along, *, far, axis=1):
    """Sort whole triangles and collision blocks into adjacent lighting sections.

    Call twice at the same origin, once for each side. A deterministic maker
    keeps the same triangulation, UVs and normals along the irregular joint.
    """
    m, result = make(), Mesh()
    for material, data in m.merged().items():
        mask = (data[0][...,axis].mean(1) >= along) == far
        if mask.any():
            result.parts[material] = [tuple(x[mask] for x in data)]
    result.boxes = [b for b in m.boxes if (b[axis] >= along) == far]
    result.hulls = [p for p in m.hulls if (np.mean(p[:,axis]) >= along) == far]
    return result
