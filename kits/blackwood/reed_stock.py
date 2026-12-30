"""Closed cuts for bound roof sheaves. Preserve end datums and host RNG."""
from math import tau, cos, sin


def sheaf(f, a, b, width):
    if f.lod or f.profile != 'game':
        return f.beam('rush', a, b, width, rounds=5)
    from polish import rolled_normals
    p, span, axes = f._beam_frame(a, b)
    phase = 14.21*p[0] - 8.671*p[1] + 19.18*p[2]
    r = width*.5
    if f.lean:
        # One of a row of bunches: five sides, a cut end drawn to a point, the head under the mat.
        with f.at(*p, axes=axes):
            ring = lambda q, h: [(q*cos(k*tau/5+phase), .8*q*sin(k*tau/5+phase), h+.3*r*sin(2*k+phase)*(h == 0)) for k in range(5)]
            low, high = ring(1.08*r, 0.), ring(r, span)
            rolled_normals(f, 'rush', [low, high])
            f.loft('rush', [low, high], (phase*.747 % 1, phase*.113 % 1), cap=False)
            f.face('rush', low[::-1])
        return
    rows = []
    count = 9
    # Fan out across the weather face, then draw the stalks back into
    # the mat. The pressed throat sits at a different depth on each sheaf.
    for j, h in enumerate((0., span*(.34+.104*sin(phase)), span)):
        row = []
        for k in range(count):
            u = tau*k/count
            fan = sin(3*u+phase)+.53*sin(4*u-2*phase)
            rho = r*(1+(.148,.064,.022)[j]*fan)
            x = rho*cos(u)*(1.14 if not j else .995)
            y = rho*sin(u)*(.764 if not j else .932)
            if j == 0:
                h = r*(.392*sin(3*u+phase) + .269*sin(4*u-1.73*phase))
            elif j == 1:
                x += r*.241*cos(phase)
                y += r*(.141+.151*sin(phase*.73))
            row.append((x, y, h))
        rows.append(row)
    # Four unequal blades grow out of the same broken end. Each fold
    # shares the complete perimeter of its sector, without doubled faces.
    core = (r*.066*sin(phase), r*.135*cos(phase), r*.273)
    shift = ((phase*.747)%1, (phase*.113)%1)
    with f.at(*p, axes=axes):
        rolled_normals(f, 'rush', rows)
        for i in range(count):
            h, k = rows[0][i-1], rows[0][i]
            if (i+int(phase)) % count in (0, 2, 4, 7):
                q = .22+.142*sin(phase+i*5)
                # A positive barycentric combination keeps each tip over its
                # own cut. Give every unfolded triangle a real axial depth.
                toe = min(-r*(.832+.543*cos(phase+i*3.48)), min(h[2], k[2])-.09*r)
                tip = (*(q*(h[j]+k[j]) + (1-2*q)*core[j] for j in (0, 1)), toe)
                for a0, a1 in ((k, h), (h, core), (core, k)):
                    length = sum((a1[j]-a0[j])**2 for j in (0, 1))**.5
                    f.face('rush', [a0, a1, tip], shift, [(0, a0[2]), (length, a1[2]), (.5*length, tip[2])])
            else:
                f.face('rush', [k, h, core], shift, [k[:2], h[:2], core[:2]])
            u, v = r*tau*(i-1)/count, r*tau*i/count
            for low, high in zip(rows, rows[1:]):
                ps = [low[i-1], low[i], high[i], high[i-1]]
                f.face('rush', ps, shift, [(t, q[2]) for t, q in zip((u, v, v, u), ps)])
        f.face('rush', rows[-1], shift)


def splint(f, material, a, b, width):
    if f.lod or f.profile != 'game':
        return f.beam(material, a, b, width)
    p, span, axes = f._beam_frame(a, b)
    r = width*.5
    phase = 6.32*p[0] - 9.2*p[1] + 15.3*p[2]
    if f.lean:
        with f.at(*p, axes=axes):
            tri = [(r*cos(k*tau/3+phase), r*sin(k*tau/3+phase)) for k in range(3)]
            f.loft(material, [[(x, y, r*(x+y)/r) for x, y in tri], [(x, y, span) for x, y in tri]], (phase % 1, .331*phase % 1), cap=False)
        return
    # The culm breaks diagonally. Preserve its broad flats at the
    # tucked end and the full centreline reach of the exposed fibre.
    with f.at(*p, axes=axes):
        rows = []
        for j, z in enumerate((0., span*(.42+.13*sin(phase)), span)):
            row = []
            for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                if not j:
                    row.append((x*r*.71, y*r*.47, z+r*(x*cos(phase)+y*sin(phase))))
                elif j == 1:
                    row.append((r*(x*.89+.65*cos(phase)), r*(y*.89+.53*sin(phase)), z))
                else:
                    row.append((x*r, y*r, z))
            rows.append(row)
        f.loft(material, rows, shift=(phase%1., (.331*phase)%1.), wrap=True)
