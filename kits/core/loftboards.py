"""Inside boarding for open hipped roofs. All dimensions in metres."""
from math import hypot,sin,cos

def lining(f,width,slope,top,rise,thickness,station,*,bay=3.2):
    """Line the sheltered roof behind the eave. X parallel to the eave.
    Keep the weather bed intact. Clip the ends of the boards to the hip
    arrises at each section height. End joints sit on the truss centres.
    """
    if f.lod:return
    if not (0<rise<slope and 0<=top<width and width>1.6 and thickness>.08 and bay>0):
        raise ValueError('pitched hip required')
    run=(slope*slope-rise*rise)**.5
    # Board ends meet an adjacent hip. Offset the saw cut at each
    # section by the projected face thickness to avoid overshooting.
    def half(y,z):
        return width/2-(width-top)*.5*(y*run-z*rise)/(slope*run)-.004
    start=.823
    finish=slope-(thickness+.030)*rise/run-.015
    if finish-start<.11:return
    n=max(1,round((finish-start)/.285))
    def edge(i):
        delta=.012*sin(4.32*i+station) if 0<i<n else 0.
        return start+(finish-start)*(i/n)+delta
    # Divide long faces at the supporting ties. Single unbroken boards
    # are appropriate on a square turret or the short return of a hip.
    count=round((width-1.16)/bay)
    if getattr(f,'lean',False):
        # One face a board, the gap between two drawn by the change of grain.
        z=-thickness-.02
        for i in range(n):
            lo,hi=edge(i),edge(i+1);uv=[(-half(lo,z),lo),(half(lo,z),lo),(half(hi,z),hi),(-half(hi,z),hi)][::-1]
            f.face('cedar',[(x,y,z) for x,y in uv],((i*.413+station*.831)%1,(i*.719+station*.313)%1),[(y,x) for x,y in uv])
        for y,back in ((edge(0),1),(edge(n),-1)):f.face('cedar',[(-half(y,z),y,z),(half(y,z),y,z),(half(y,z),y,-thickness+.012),(-half(y,z),y,-thickness+.012)][::back])
        return
    for i in range(n):
        lo,hi=edge(i)+.0028,edge(i+1)-.0028
        phase=i*3.143+station*1.13
        root=-thickness-.020-.0027*sin(i*2.35+station)
        shoulder=.0075+.0018*cos(i*1.17+station)
        yz=[(lo,-thickness+.012),(lo,root+.005),(lo+shoulder,root),
            (hi-shoulder,root+.002*cos(phase)),(hi,root+.007),(hi,-thickness+.012)]
        reach=min(half(*q) for q in yz)
        cuts=[(m-count/2)*bay for m in range(1,count)
              if width>6.4 and abs((m-count/2)*bay)<reach-.22]
        path=[0.]
        for a,b in zip(yz,yz[1:]+yz[:1]):
            path.append(path[-1]+hypot(b[0]-a[0],b[1]-a[1]))
        for part in range(len(cuts)+1):
            left=cuts[part-1]+.002 if part else None
            right=cuts[part]-.002 if part<len(cuts) else None
            A=[(left if left is not None else -half(y,z),y,z)for y,z in yz]
            B=[(right if right is not None else half(y,z),y,z)for y,z in yz]
            shift=((i*.413+station*.831+part*.17)%1,(i*.719+part*.521+station*.313)%1)
            # Grain follows the run, with one developed section across
            # the eased leading and trailing edges. Separate end cuts.
            rings=[A]
            length=min(b[0]-a[0] for a,b in zip(A,B))
            stations=1 if length>2.04 else 0
            bend=station*2.14+i*2.61+part*4.19
            for d in range(stations):
                t=(d+1)/(stations+1)+.067*sin(d*3.38+bend)
                bias=4*t*(1-t)
                ring=[]
                for j,(a,b) in enumerate(zip(A,B)):
                    x=a[0]+t*(b[0]-a[0])
                    # Neighbouring edges move together. Vary the arris
                    # cut independently while keeping narrow joints open.
                    wave=3.82*x+2.28*(i+(j>2))+station
                    y=a[1]+bias*(.00076*sin(wave)+.00027*cos(2.2*wave))
                    if j in (2,3):
                        y+=bias*.00096*sin(wave+1.27)
                    bow=.0029+.0013*sin(2.16*bend)+.00076*sin(2.77*x+bend)
                    twist=.00116*cos(1.35*x+bend)*(1 if j>2 else -1)
                    z=a[2]-bias*(bow+twist)
                    if j in (1,4):z+=.00083*bias*cos(wave+.18)
                    ring.append((x,y,z))
                rings.append(ring)
            rings.append(B)
            for first,last in zip(rings,rings[1:]):
                for j in range(6):
                    k=(j+1)%6
                    s,t=path[j:j+2]
                    f.face('cedar',[first[j],first[k],last[k],last[j]],shift,
                           [(s,first[j][0]),(t,first[k][0]),(t,last[k][0]),(s,last[j][0])])
            for pts in (A[::-1],B):
                f.face('endgrain',pts,(.5,.5),[(y-(lo+hi)*.5,z+thickness)for x,y,z in pts])
