"""Creek fishing fittings. Rack origin at deck level, trap at thwart top."""
import math
from lite import craft, works
from lite.mesh import Mesh
from stock import W as OAK, F


def rack(span=1.72, diamonds=10, rows=11):
    """A corked seine hung to dry. The bent foot line pulls the mesh sideways."""
    m = Mesh()
    for s in (-1, 1):
        x = s*span/2
        works.pole(m, (x,0,-.18), (x,0,1.21+.04*s), .055, OAK, seed=5+s)
        craft.member(m, (x,0,.36), (x-s*.31,0,-.02), .063,.064,
                     OAK,"beam0",up=(0,1,0),arris=.004)
        m.solid((x,0,.56),(.10,.10,1.16))
    m.solid((0,-.072,.59),(span,.054,.96))
    works.pole(m, (-span/2-.12,-.07,1.06), (span/2+.10,-.07,1.10),
               .042, OAK, seed=33)
    for s in (-1,1):
        x = s*span/2
        craft.bind(m,(x,0,1.08+.02*s),(0,0,1),.051,3,F,.013,6)
        craft.rope(m,[(x,-.06,1.10+.02*s),(x,-.13,1.08+.02*s),
                      (x,-.07,.98+.02*s),(x,.045,1.10+.02*s)],.014,F,sides=4)

    cols = diamonds*2

    def knot(i,j):
        u, v = i/cols, j/rows
        belly = 4*u*(1-u)
        return ((u-.5)*span*(1-.16*v)+.046*v,
                -.072-.062*belly*math.sin(v*math.pi)+.027*math.sin(9*u)*v,
                1.06+.04*u-.72*v-belly*(.18+.052*v)+.04*v*math.sin(7*u))

    for j,r in ((0,.017),(rows,.013)):
        craft.rope(m,[knot(i,j) for i in range(cols+1)],r,F,sides=5)
    for i in (0,cols):
        craft.rope(m,[knot(i,j) for j in range(rows+1)],.012,F,sides=4)
    for i in range(0,cols+1,2):
        for direction in (-1,1):
            if not 0 <= i+direction <= cols:
                continue
            path = [knot(i,0)]
            k = i
            for j in range(1,rows+1):
                if not 0 <= k+direction <= cols:
                    direction *= -1
                k += direction
                path.append(knot(k,j))
            craft.rope(m,path,.005,F,sides=3,tail=False,col=.83)
    for i in (1,3,5,7,9):
        x,y,z = knot(i*cols/10,0)
        dz = (i-5)*.0042+.001
        works.pole(m,(x-.05,y,z-dz),(x+.05,y,z+dz),.039,OAK,
                   seed=i,sides=5,col=1.19)
    return m


def pot(length=.74):
    """Thwart-mounted eel pot. Two saddles bridge the stowed oars."""
    m = Mesh()
    for s in (-1,1):
        y = s*.331
        craft.member(m,(0,y,-.008),(0,y,.122),.148,.06,OAK,
                     "beam0",up=(0,1,0),arris=.006)
        craft.member(m,(-.157,y,.114),(.157,y,.114),.064,.046,
                     OAK,"board1",arris=.004)
    def point(i,y,r=.16):
        a = i*math.tau/16
        return (r*math.sin(a),y,.30-r*math.cos(a))

    for i in range(16):
        craft.member(m,point(i,-length/2),point(i,length/2),.047,.015,
                     OAK,"board%d"%(i%4),up=point_axis(i),arris=0,
                     seed=i,col=.8+.08*(i%4))
        if i%2==0:
            craft.member(m,point(i,length/2-.02),point(i,.175,.055),.032,.012,
                         OAK,"beam1",up=point_axis(i),arris=0,col=.69)
    # Turns around each saddle keep the pot down when the punt rolls.
    for s in (-1,1):
        y = s*.331
        path = [(-.063,y,.091),(-.163,y,.09),(-.167,y,.155)]
        path += [point(i,y,.185) for i in range(-3,-14,-1)]
        path += [(.167,y,.155),(.163,y,.09),(.063,y,.091)]
        craft.rope(m,path,.011,F,sides=5,col=.82)
    for y in (-.29,0,.29):
        craft.bind(m,(0,y,.30),(0,1,0),.165,2,F,.013,12)
    craft.bind(m,(0,.175,.30),(0,1,0),.055,1,F,.009,8)
    for i in range(-2,3):
        h = math.sqrt(.158**2-(.052*i)**2)
        craft.member(m,(i*.052,-length/2+.019,.30-h),(i*.052,-length/2+.019,.30+h),
                     .045,.018,OAK,"board2",up=(0,1,0),arris=0)
    m.solid((0,0,.296),(.30,length,.30))
    return m


def point_axis(i):
    a = i*math.tau/16
    return (math.sin(a),0,-math.cos(a))


def fit(P):
    P.put("AySeineRack",rack,-10.548,-5.923,.75)
    # Three thwarts over 4.4 m, the stern seat is at -46% of half-length.
    yaw = 1.53
    P.put("AyPuntPot",pot,-13.41-1.012*math.cos(yaw),-8.5-1.012*math.sin(yaw),.170,yaw)
