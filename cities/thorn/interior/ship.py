"""The inside of the Saltrice Queen, the one ship a player boards: hold and crew forward, stair, cabin under the
after deck. Its hull is SaltriceQueen in buildings.json; its door is `SaltriceQueen.door`, in the bulkhead that faces the
main deck. The ship outside is the exterior session's; sizes agreed on PR 6."""
import numpy as np
from shapely.geometry import Polygon
from lite.rooms import Room, Cell, Hole

AT = np.array([0., 0.]); LONG, WIDE, AFT = 17.2, 5.6, 6.2          # the exterior's hull: hold 17 by 5.4 m, cabin 5.4 by 5.6 m


def cell(stair_up, divide):
    b = dict(id='SaltriceQueen', style='timber', kind='ship', enter=True, lots=[]); c = Cell(b['id']); c.building = b; c.lots = ['SaltriceQueen.0']; c.links = []
    w = WIDE/2; hold = np.array([[-w+.35, 0], [w-.35, 0], [w, 2.6], [w, 10.5], [w-.5, 13.6], [1.1, LONG], [-1.1, LONG], [-w+.5, 13.6], [-w, 10.5], [-w, 2.6]])[::-1]+AT      # stern at y 0, bow at the far end
    aft = np.array([[-w+.35, 0], [w-.35, 0], [w, 2.6], [w, AFT], [-w, AFT], [-w, 2.6]])[::-1]+AT; rs = []
    for k, ring in enumerate((hold, aft)):
        if Polygon(ring).exterior.is_ccw is False: ring = ring[::-1]
        r = Room(f'SaltriceQueen.0.{k}', ring, [-1]*len(ring), 3.1*k, 2.8, 'SaltriceQueen.0', k); r.kind = ['street']*len(ring); r.src = list(range(len(ring))) if k else [-1]*len(ring); r.style = 'timber'; r.top = k == 1; r.roof = 'flat' if r.top else None; r.wall = [.3]*len(ring); r.lotdata = None; r.building = b['id']; rs.append(r)
    up = rs[1]; i = max(range(up.n), key=lambda i: np.mean([p[1] for p in up.ends(i)])); L = up.length(i)
    s = up.s_of(i, AT+np.array([1.55, AFT])); up.holes[i].append(Hole('door', s, 1.1, 0., 2.1, .3, 'SaltriceQueen.door')); up.claim(i, s-.7, s+.7, 'door'); up.solid.append(Polygon([up.spot(i, s-.6), up.spot(i, s+.6), up.spot(i, s+.6, 1.), up.spot(i, s-.6, 1.)]))
    for j in range(up.n):          # stern windows and one each side of the cabin
        a, e = up.ends(j); m = (a+e)/2-AT
        if m[1] < .1: hs = (up.length(j)*.27, up.length(j)*.73)
        elif abs(m[0]) > 2 and m[1] < 3: hs = (up.length(j)/2,)
        else: continue
        for q in hs: up.holes[j].append(Hole('window', q, .7, 1.05, .9, .25, '')); up.claim(j, q-.5, q+.5, 'window')
    stair_up(c, rs); c.rooms = divide(rs[0], 52)+divide(rs[1], 24); return c
