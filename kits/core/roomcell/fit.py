"""Take a building's doors and windows from the exterior's record and mark them on a room's walls."""
from math import ceil
from .mesh import U


def seat(c, n, d):
    """First cell of a feature n cells long centred at c, for a run that reads left to right from inside."""
    return round(c - n / 2) if d in 'nw' else round(c + n / 2) - 1


def spots(b, storey=0, wall=.6):
    """Doors and windows of one storey in cells from its inside south west corner."""
    s = b['storeys'][0]
    o = s.get('outline') or b['footprint']
    x0, y0 = min(p[0] for p in o) + wall, min(p[1] for p in o) + wall
    up = b['storeys'][storey]
    for kind in ('doors', 'windows'):
        for q in b[kind]:
            if kind == 'windows' and bool(q.get('upper')) != (storey > 0):
                continue
            if kind == 'doors' and storey:
                continue
            d = q['wall'].lower()
            c = (q['centre'][0 if d in 'ns' else 1] - (x0 if d in 'ns' else y0)) / U
            yield kind[:-1], d, c, q, up['floor']


def fit(r, b, *, windows=True, doors=True, storey=0, shift=(0, 0)):
    """Mark what the building has. A window that meets a feature already drawn gives way to it; what found no wall is listed."""
    W, H = r.size
    r.lost, r.doors = getattr(r, 'lost', []), getattr(r, 'doors', [])
    from .plan import RUN, STEP
    taken = set()
    for (i, j, d), (_, _, n, _) in r.feat.items():

        taken |= {(i + RUN[d][0] * k, j + RUN[d][1] * k, d) for k in range(n)}

    for kind, d, c, q, zf in spots(b, storey):
        if kind == 'door' and not doors or kind == 'window' and not windows:
            continue
        c -= shift[0] if d in 'ns' else shift[1]
        wide = kind == 'door' or q.get('arched')
        most = 2 if wide else ceil((q['width'] + .05) / U) if kind == 'window' else 2
        far = {'n': H - 1, 's': 0, 'e': W - 1, 'w': 0}[d]
        # A window too wide for the wall that is left is drawn in a cell less, about the same middle.
        for n, k in [(n, k) for n in range(most, 0 if not wide else most - 1, -1) for k in sorted(range(-2, 3) if kind == 'door' else (0, 1, -1), key=abs)]:
            a = seat(c, n, d)
            i, j = (a + k, far) if d in 'ns' else (far, a + k)
            # Follow the wall in from the edge of the map where the plan is stepped.
            for _ in range(6):
                if (i, j) in r.cell:
                    break
                i, j = i - STEP[d][0], j - STEP[d][1]
            run = [(i + RUN[d][0] * m, j + RUN[d][1] * m) for m in range(n)]
            ok = all(p in r.cell and r.cell[p] == r.cell.get(run[0]) and (p[0] + STEP[d][0], p[1] + STEP[d][1]) not in r.cell and (*p, d) not in taken for p in run)
            if ok:
                taken |= {(*p, d) for p in run}
                if kind == 'door':
                    r.mark(i, j, d, 'door', n=2, w=q['clear_width'], h=q['clear_height'])
                    r.doors.append(dict(id=q['id'], hinge=q['hinge'], at=[i, j, d], wall=q['wall'], centre=q['centre'], yaw=q['yaw'], leaves=q['leaves']))
                else:
                    r.mark(i, j, d, 'light', 'lattice' if q.get('arched') else 'slot', n=n, w=round(min(q['width'], n * U - .30), 2), z0=round(q['sill'] - zf, 2), h=round(q['head'] - q['sill'], 2))
                    if q['width'] > n * U + .2:
                        r.narrow = [*getattr(r, 'narrow', []), f"{q['wall']} {q['width']} in {n}"]
                break
        else:
            r.lost.append(f"{kind} {q['wall']} at {c:.1f}")
    if doors and not r.doors:
        raise ValueError(f'{r.name}: no wall for its door')
