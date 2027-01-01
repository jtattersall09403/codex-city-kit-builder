"""Three turns round the old house. The archer watches the only clear way."""
import math
import numpy as np
from place import M, Site, Yard, spin
from land import CENTRE
import requirements
import feeding
import vs_tomb as B
import vs_green as G
import vs_overgrowth as O
import vs_crook as C
import vs_loom as L
import vs_wall as W

s = Site("silk-courts", CENTRE["silk"])
P = math.pi
z = 1.45


def courts():
    for ring, (r, h) in enumerate([(20., 5.25), (13., 9.25), (6.5, 11.85)]):
        for side in range(4):
            a = side*P/2
            x, y, _ = spin(a) @ [-r, -r, 0]
            gate = (r, 3.32, 4.08) if side == ring else None
            state = "whole" if gate or ring==2 else "worn"
            def run(r=r, h=h, gate=gate, state=state, ring=ring, side=side):
                return W.run(2*r, h, state, gate=gate, niches=2*int(r//5), seed=side+ring*4,
                             coping=state=="worn")
            s.put(f"SilkWall{ring}{side}", run, x, y, a, .96)
            for j in range(-int(r//5),int(r//5)+1):
                if j==0 and (gate or (ring==1 and side==0)):
                    continue
                px, py, _ = spin(a) @ [j*r/int(r//5), -r+.31, 0]
                s.put(f"SilkPier{ring}",lambda h=h:W.pier(1.3,1.54,h+.73),px,py,a,.94)
            if gate:
                for sign in (-1,1):
                    u,v,_=spin(a)@[2.32*sign,-r+.03,0]
                    s.lamp(f"guard-{ring}-{sign}","bracket",u,v,z+2.9,a,light=sign<0 and ring!=2,
                           colour=(1.,.24,.08),why="the nearest active bracket lights this turn")
    # Outer doors lie back against the rushes. The far ends clear
    # the watchman's table and keep the centre line open.
    for sign in (-1,1):
        s.put("SpinnerShutter"+str(sign+1),lambda sign=sign:M.reed_leaf(sign),
              1.63*sign,-20.46,-sign*1.66,z)
        s.put("SpinnerLock"+str(sign+1),lambda sign=sign:L.lock(sign),
              1.63*sign,-20.46,-sign*1.66,z)
        s.put("SpinnerRoots",lambda:O.foot(1.07,1.34,43),sign*4.97,-20.52,0,z-.13)
        s.put("SpinnerDrop",lambda:O.cascade(1.53,2.76,13),sign*5.,-20.56,0,6.86)
        s.put("SpinnerHead",lambda:O.locks(1.39,1.51,8),sign*2.47,-20.48,0,6.25)
    for j in range(5):
        s.put("RibRoots"+str(j%2),lambda j=j:O.foot(.87,1.04,105+j%2),
              3.68-.09*j,-29.49+2*j,-P/2,z-.17)
        s.put("RibWallClimber"+str(j%2),lambda j=j:O.locks(.68,1.89,16+j%2),
              3.86-.09*j,-29.49+2*j,-P/2,3.62 if j in (0,3) else 4.62)
    s.put("WatchNiche",lambda:B.niche(3.95,5.07),0,-14.36,0,z-.13)
    s.lamp("veil","cage",0,-13.96,z+4.45,drop=1.8,light=False,
           why="the outer bracket lights the path to the recess")
    s.put("WatchName",lambda:M.tablet(1.31,1.75),0,-13.89,0,z+.69)
    # The low covered descent has a pulley over its sealed roof.
    s.put("SpiderDoor",lambda:B.front(3.64,4.18,mark="web"),0,.54,P,z)
    s.put("TrapRoof",lambda:W.pier(4.1,3.94,4.01),0,-1.93,0,1.01)
    s.door("velothi/pit","FeedingPit",0,.15,z,P,says="down to the cages")
    s.put("Feeder",lambda:M.gallows(5.41,2.95),0,-.98,P,5.02)
    s.lamp("keeper","bracket",1.4,.58,z+2.57,P,colour=(1.,.39,.14))
    s.put("TabletBench",lambda:M.bench(2.5),4.67,1.,P/2,z)
    for i in range(7):
        if i!=2:
            s.put(f"SpiderName{i}",lambda i=i:M.tablet(.94,1.61+.2*(i%2),seed=i),5.22,3.94-i*1.21,-P/2,z)
    # The keepers set the names against the north wall. One plinth
    # stands empty between the low stones and the eldest of the house.
    for j in range(9):
        x = j*1.24-5.1
        s.put("KeeperPlinth",lambda:W.pier(1.21,.94,.87,cap=.15,ledge=.07),x,11.68,0,z-.44)
        if j != 5:
            s.put(f"KeeperName{j}",lambda j=j:M.tablet(1.06,1.52+.19*(j%4),seed=24+j),
                  x,11.49,0,z+.43)
    for j,x in enumerate((-6.45,6.45)):
        s.put("KeeperPier",lambda:W.pier(1.12,1.22,6.13),x,11.83,0,1.)
        s.put(f"KeeperGrowth{j}",lambda j=j:G.fringe(.91,2.73,38+j),x,11.18,0,7.11)
        s.lamp(f"line-{j}","bracket",x,11.33,z+3.44,light=j==0,
               why="the keeper’s row shares a light")
    for j in range(5):
        for sign in (-1,1):
            s.put(f"SpiderRib{j}{sign+1}",lambda j=j,sign=sign:L.rib_shell(j,sign),
                  6.34,-29.36,.045,z-.1)
    for j in (1,2,4):
        s.put("BrokenTendril"+str(j),lambda j=j:G.seam(.56,1.33+.26*j,77+j),
              4.21-.09*j,-29.65+2*j,-P/2,5.89)
    s.put("CourtRibs",lambda:B.ribs(8.,5.1,5.56,5,down=((0,-1),(2,1),(3,-1))),6.34,-29.36,.045,z-.1)
    s.put("CourtHouse",lambda:B.ribs(9.,5.4,4.88,5,roof=1.,seed=18),-9.8,-21.6,P,z-.13)
    for j,(x,y) in enumerate([(5.04,-28.74),(7.41,-24.5),(-12.9,-22.9),(7,-13.85),
                              (18.3,-8),(11.76,4.7),(-2.55,8.45),(-4.17,-2.41)]):
        s.put(f"WebFall{j%3}",lambda j=j:W.fall(1.05,12,32+j,spalled=True),x,y,j,z-.16,big=True)
    # Lay broken tread stones along the old path. Leave a turn into
    # the watch and a clear level threshold between the open leaves.
    for j in range(5):
        s.put("SpinnerJoint"+str(j),lambda j=j:L.joints(413+j),0.,-34.87+2.72*j,0,z)
        s.put("SpinnerTread"+str(j%3),lambda j=j:C.flags(246+j%3),0.,-34.87+2.72*j,0,z)
    for side in (-1,1):
        for j in range(3 if side>0 else 2):
            v=(j+side)%3
            s.put("SpinnerKerb"+str(v),lambda v=v:C.verge(91+v,rushes=True),
                  side*1.62,-35.25+j*3.64+(3.64 if side<0 else 0),side*P/2,z)
    for j in range(5):
        # Root mats descend from the outer crown into the broken sill.
        x=3.84-.09*j
        if j not in (0,3):
            s.put("RibBeard",lambda:O.cascade(.78,2.38,68),x+.43,-29.48+2*j,-P/2,5.67)
        s.put("RibLoss"+str(j%2),lambda j=j:W.fall(.78,9,68+j%2,big=.61,spalled=True),
              x-.94,-29.49+2*j,1.1*j,z-.21)
    s.put("SpinnerApproach",lambda:W.paving([(-2.,0),(2.,0),(2.,6.99),(-2.,6.99)],
          seed=319,gone=.07,kerb=True,thick=.61,cell=1.16),0,-35.39,0,z)
    for j,(x,y,w,d) in enumerate([(-6.8,-28.4,10.56,7.69),(-2.2,-20.71,4.4,3.9),
                                  (-3.7,-18.,22.,3.9),(14.36,-14.1,3.94,16.17),
                                  (8.04,-2.07,6.32,4.14),(7.82,2.07,3.95,9.98),
                                  (-1.88,7.46,9.7,4.59),(-2.13,5.4,4.26,2.06),
                                  (-5.53,-5.59,11.06,10.99)]):
        s.put(f"SpiderPath{j}",lambda j=j,x=x,y=y,w=w,d=d:W.paving(
            [(0,0),(w,0),(w,d),(0,d)],seed=32+j,gone=0,
            kerb=False,thick=.49,cell=1.62),x,y,0,z)


def silk():
    first=len(s.refs)
    def sheet(corners, sag=.62, thick=False, burnt=False):
        idx=len(s.refs)
        if idx-first<8:
            s.put(f"Veil{idx}",lambda:L.veil(corners,sag,idx,thick,burnt),big=True)
            return
        s.put(f"Veil{idx}",lambda:M.silk(corners,sag,"thick" if thick else "thin",
              idx,24 if burnt else 12,burnt=burnt,bound=True,gathered=True))
    # Gather each sheet on the wall or on a rib. The top line takes
    # the strain, with a second set of finer lines lower in the fold.
    # The old house and the second bare rib still carry a long,
    # unbroken strand. It falls in a point over the first approach.
    sheet([(-9.8,-26.1,6.78),(5.89,-25.39,7.12),(4.12,-25.39,6.12),
           (-7.89,-26.1,6.31)],1.06,True)
    sheet([(-9.3,-26.1,6.78),(6.16,-25.38,7.21),(4.62,-27.4,5.83),
           (-9.96,-28.36,6.81)],.56)
    sheet([(-5,-20.18,6.2),(4,-20.2,5.91),(4,-20.23,5.1),(-5,-20.21,4.69)],.49)
    sheet([(5,-20.2,6.32),(4.28,-25.53,5.96),(3.61,-25.45,1.5),(5,-20.11,2.5)],.76,True,True)
    sheet([(-10,-20.18,6.11),(-5,-20.24,6.57),(-5,-20.31,2.03),(-8.,-21.65,3.48)])
    sheet([(-5.,-20.2,4.54),(-2.48,-20.08,4.16),(-2.39,-24.89,3.88),(-6.4,-24.89,3.88)],.31,True)
    sheet([(-6.4,-24.89,3.88),(-2.39,-24.89,3.88),(-2.39,-24.89,3.55),
           (-6.4,-24.89,3.47)],.19,True)
    sheet([(-4.95,-20.4,6.97),(5.09,-20.38,6.96),(2.4,-20.37,5.73),
           (-3.98,-20.4,5.64)],.42)
    for j,(r,h,k) in enumerate([(20.,5.24,7.31),(13.,7.46,9.21)]):
        for i in range(4):
            for sign in (-1,1):
                q=spin(i*P/2)
                x=sign*(r-7.)*.7
                sheet([q@v for v in [(x,-r+.64,h),(x+sign*.7,7.-r,k),
                        (x+sign*2.,7.-r,k-2.73),(x,-r+.6,h-1.18)]],.69,(j+i+sign)%3==0)
            sheet([q@v for v in [(-r+1,-r+.66,h),(-r+1.,-r+6.,h-.21),
                  (-r+6.13,-r+5.95,k-.34),(-r+6.39,-r+.7,h-.27)]],.83,True)
    sheet([(-5.65,-1.65,11.88),(5.65,-2.22,12.13),(5.68,-5.36,10.7),(-5.68,-5.51,10.32)],1.38,True)
    sheet([(-5.65,2.5,8.9),(-5.65,-4.,9.27),(-5.45,-3.3,1.3),(-5.47,1.5,3.49)],.72,True)


def archer():
    y = Yard(s,"ReedGate","The archer’s watch","a bowman from Thorn",
             "the archer cuts clean lengths while the apprentice searches below",
             (-6.77,-27.5,1.73,-20.96),(.18,-26.4,0,z),"room for the bow on the reed path",z=z,ground=False)
    for j,x in enumerate([-6.4,-2.39]):
        s.put("FlyTie",L.tie_post,x,-24.89,0,3.84)
        s.put("FlyPost",lambda:W.pier(.37,.4,2.62,.14,.04),x,-24.89,0,z-.23)
    # The lamp sits in a recess carried on the projecting pier above the shelter.
    s.put("SpinnerWallLight",lambda:B.niche(2.46,2.74,.31,.79),-5.,-21.27,0,4.92)
    s.put("CopingSeat",L.coping,0,-20.06,0,6.16)
    s.put("WatchCornice",L.watch_cap,-5.,-21.27,0,7.61)
    s.lamp("watch-recess","cage",-5.,-20.94,7.25,0,drop=1.41,light=False,
           why="the same bracket lights the pier and the recess")
    s.put("KeeperCurtain",lambda:O.cascade(1.23,2.27,52),-5.99,-21.38,0,7.76)
    s.put("KeeperSpray",lambda:O.locks(.59,1.32,21),-4.02,-21.36,0,7.72)
    s.put("VaultGrowth",lambda:G.seam(1.53,1.35,516),-5.47,-21.48,0,7.77)
    s.put("BraceGrowth",lambda:G.seam(.83,.81,311),-5.82,-21.57,0,5.21)
    s.put("WatchStay",L.watch_stay,-6.4,-24.89,0,3.84)
    s.lamp("watch","cage",-6.4,-25.38,3.91,0,drop=.88,light=False,why="the bracket at the outer gate lights the reed shelter",colour=(1.,.27,.12))
    s.put("WebBoard",lambda:M.slab(2.62,1.04,.87,"web"),-4.36,-21.61,0,z)
    y.top("cutting",-4.36,-21.61,z+.87,0,(2.5,.92,.65),"iron dagger|leather strips|beaker|apple|bowl",
          "tools","binding and cutting clean lengths","the archer","full")
    for i,k,x,v,why in [("cord","tied sack",-2.22,-23.47,"coils for his traps"),
                        ("box","small crate",-6.15,-22.47,"linen for wrapping"),
                        ("pitch","tall jar",-6.1,-21.84,"pitch for a torch"),
                        ("basket","ashlander basket",-2.43,-21.54,"lengths ready to sell"),
                        ("sack","tied sack",-2.34,-22.58,"spare bindings"),
                        ("seat","stool",-4.74,-22.89,"the archer trims the edges here"),
                        ("case","dunmer box",-5.94,-23.51,"the apprentice’s payment"),
                        ("drink","woven urn",-5.23,-24.56,"water from the reeds"),
                        ("food","small crate",-3.32,-24.25,"food for the way back")]:
        y.stand(i,k,x,v,.12*x,why=why,z=z)


courts()
feeding.pit(s)
silk()
archer()


def green():
    for i,(x,y,h,a,w,d) in enumerate([
        (-5,-20.45,6.73,0,1.55,3.2),(5,-20.45,6.73,0,1.47,2.15),
        (1.78,-19.91,6.07,0,1.46,1.85),(-2.62,-19.9,6.11,0,1.6,2.76),
        (-4.74,-13.03,8.53,0,2.6,3.6),(0,-13.43,9.07,0,1.42,3.84),
        (13.46,6.5,9.02,P/2,1.27,3.),(13.46,-6.5,9.02,P/2,1.33,3.55),
        (6.98,0,10.97,P/2,1.55,4.1),(6.98,6.5,10.97,P/2,1.6,5.),
        (-6.5,6.94,10.97,P,1.63,2.67),(-3.6,6.43,10.32,P,2.3,3.8),
        (3.44,-27.5,3.96,-P/2,.6,1.85),(4.68,-27.5,6.31,-P/2,.52,2.12),
        (5.85,-29.49,7.09,0,.96,2.1),(8.32,-29.51,5.38,0,.74,2.1),
        (3.52,-23.52,4.58,-P/2,.55,2.4),(-8.53,-21.56,5.76,P,.83,2.),
        (0,-5.65,9.48,P,3.,3.6),(-1.36,.46,5.04,P,1.01,1.73)]):
        if i == 0:  # Keep the lamp recess open.
            continue
        s.put(f"SilkMoss{i}",lambda i=i,w=w,d=d:G.fringe(w,d,i),x,y,a,h)
    rng=np.random.default_rng(314)
    s.plants=[]
    def plant(x,y,kind,h):
        turn = rng.uniform(0,6)
        # Limit the spread of the understory at the ribs and put the
        # large palm crowns outside the high wall and clear of the corner.
        if kind in ("tallpalm", "tree", "banana"):
            if max(abs(x),abs(y)) < 21+.63*h or math.hypot(x-27.4,y-29.4) < 8:
                return
        elif 1.8 < x < 10.2 and -34 < y < -20:
            if y< -29 or not 5.37 < x < 7.48:
                return
            h = min(h, .93)
        if kind=="fern" and h>1.3:
            kind="leafy"
        if kind in ("reed","flowering"):
            h=max(h,.71)
        s.plants.append(dict(id=f"thicket-{len(s.plants)}",kind=kind,turn=turn,
                             at=[70*(x+520),70*(y+130),70*(s.g(x,y)-.09)],tall=h))
    for i in range(124):
        a=rng.uniform(0,2*P)
        d=rng.uniform(24,39)
        x,y=math.cos(a)*d,math.sin(a)*d
        if y<-18 and -17<x<20 or max(abs(x),abs(y))<23:
            continue
        if min(math.hypot(x-u,y-v) for u,v in [(-36,-20),(29,31),(16,-16)]) < 9:
            continue
        kind,lo,hi=(("tree",5.,13.),("banana",5.,10.),("tallpalm",6.,16.))[i%3]
        plant(x,y,kind,rng.uniform(lo,hi))
    for i in range(110):
        x,y= rng.uniform(-13,11),rng.uniform(-34,-20.9)
        if -7<x<3 and y>-28 or abs(x)<2.45 or -12<x<-7.65:
            continue
        plant(x,y,["reed","fern","flowering"][i%3],rng.uniform(.73,2.15))
    for i in range(28):
        plant(rng.uniform(3.8,5.05),rng.uniform(-29.6,-21.45),
              ["flowering","fern","reed"][i%3],rng.uniform(.57,1.46))
    for i in range(75):
        a=(i%4)*P/2
        x,y,_=spin(a)@[rng.uniform(-12,12),-rng.choice([18.64,13.91]),0]
        if (abs(x)>12 and abs(y)<2.83) or abs(x)<2.66:
            continue
        plant(x,y,["fern","reed","flowering"][i%3],rng.uniform(.76,1.84))


green()
s.info=dict(title="The silk courts",peoples=["velothi"],review=False,radius=44,start=(.1,-31.,1.6,0),
            line="The family fed spiders here. The hired bowman is cutting the last clean silk from the gate.",
            stands_for=["virtluush","kharraluhl"],
            covers=[q[0] for q in requirements.R if len(q)>1 and "silk" in q[3].split()
                    and not q[0].startswith(("Black tower","Storey","Claw","Tower heads","Stepped dome",
                                              "Outdoor stair","Hall in","Bay sides","Bars","Dunmer beds"))])
s.hour="day"
s.hours={"the burned veil":"dusk"}
s.views={"the burned veil":((-.68,-33.72,3.18),(.03,-20.,4.14),19),
         "the second wall":((15.85,-16.,3.08),(16.32,-4.,5.11),16),
         "the high court":((9.45,9.7,3.06),(-1.,9.,5.1),15),
         "the spider door":((-.97,7.96,3.07),(.14,-1.,5.2),15)}
