"""Three steps of Bala Karag, from the catchers' fire to the unfinished crown."""
import math
import requirements
from place import M, S, T, Room, Site, Yard
import vs_hall as H
import vs_tomb as B
import vs_wall as W
import vs_set as V
from land import CENTRE

s = Site("sea-tombs", CENTRE["sea"])
P = math.pi
z = 1.6


def landing():
    s.put("SeaRoad", lambda: W.paving([(-1.9,-45),(1.9,-45),(1.9,-21),(-1.9,-21)], z, thick=.31, gone=0, seed=67), 0, 0)
    for i in range(6):
        s.put("SeaPier", V.tide(lambda: W.pier(4.55,1.18,5.4,seed=12),z-5.74), 0,-45+i*4.8,0,z-5.74)
        if i:
            s.put("TideArc", V.tide(lambda: T.span(4.8,3.87,.36,1.18,walk=False),z-.24), 0,-45+(i-1)*4.8,P/2,z-.24)
    s.put("GateQuoin",lambda:W.pier(1.02,1.2,3.52,seed=4),-6.41,-20.26,0,z-.04)
    s.put("SeaRock", lambda: W.paving([(-7,-21),(4,-21),(5,-14),(2,-10),(1.6,-7),(-1.6,-7),(-2,-10),(-7,-12)], z+.036, thick=.75, gone=0, seed=76), 0, 0)
    s.put("Footing", lambda: W.run(7.4,3.6,"broken",gate=(4,2.2,2.8),seed=24,whole=.28),-6.6,-20.6,0,z)
    s.put("SeaStub", lambda: W.run(8,4,"stub",seed=15),-6.7,-20.6,P/2,z)
    s.put("SeaBack", lambda: W.run(5.2,3.6,"broken",seed=27,whole=.21),-6.7,-12.6,0,z)
    s.put("LowShore", lambda: B.low(seed=8,open_=True),2.65,-15.6,-.23,z)
    s.on("SeaFall", lambda: W.fall(1.8,14,21),4.5,-17.6)
    s.put("SeaRig", lambda: M.gallows(4.,2.15),-6.1,-13.3,P,z+.04)
    s.put("FireBowl", M.bowl,-2.1,-18.3,0,z+.04)
    s.fire("catchers", "brazier", (-2.1,-18.3,z+.84),.85,"FireBowl")
    s.plants = []
    rng=S.np.random.default_rng(375)
    for j in range(54):
        x,y=rng.choice([-1,1])*rng.uniform(3,24),rng.uniform(-55,-44)
        kind,lo,hi=[("fern",.46,1.18),("tree",8,13),("banana",5,8),("flowering",1,2.4)][j%4]
        s.plants.append(dict(id=f"sea-{j}",kind=kind,at=[70*(s.c[0]+x),70*y,70*s.g(x,y)],turn=rng.uniform(-3,3),tall=rng.uniform(lo,hi)))


def catchers():
    y=Yard(s,"Catchers","The catchers’ fire","the hackwing catchers","a wait for the birds to settle, beneath the fallen house",
           (-6.15,-20.1,-.5,-13.15),(-2.6,-19.8,0,z+.04),"the gap for carrying a full net",kind="works",z=z+.04,ground=False)
    for i,word,x,v,a,why in [
        ("nets","stack of crates",-5.35,-19.15,-P/2,"nets stored out of the spray"),
        ("twine","small crate",-4.2,-19.3,-.2,"twine and needles"),
        ("wash","store barrel",-1.3,-14.1,P,"water from the beach"),
        ("bait","tied sack",-4.3,-13.85,.2,"fish heads for bait"),
        ("strap","tied sack",-4.95,-15.15,-.55,"spare straps")]:
        y.stand(i,word,x,v,a,why=why,z=z+.04)
    y.stand("board","small table",-5.32,-16.9,-P/2,"table","a dry place for the hooks",z=z+.04)
    y.goods("hooks","tools","knife, wax, leather and a cup","iron dagger|wax|leather strips|beaker",on="board",amount="full")
    y.stand("watch","stool",-1.47,-16.35,P,"seat","watching the fire",z=z+.04)
    y.stand("box","dunmer box",-2.65,-13.86,P,"container","what they took from the first tomb",z=z+.04,contents="stock",lock=1)


def towers():
    for i,(y,width,rows,room) in enumerate([
        (-3.,8.8,["PPPP","AAAA","DAAA","WAAA"],"FirstTomb"),
        (14.5,9.6,["PPPP","AAAA","SSAA","AASA","DWAA","WAAA"],"SecondTomb"),
        (32.,10.4,["PPPP","AAAA","AAAW","AASS","AASW","WSAS","DAAA"],"BarredHall")]):
        count=len(rows)
        top="open" if i==2 else "shells"
        makers,refs=T.stack("Sea",width,rows,top,gap="n",seed=10+i,over=3.2+i*.6,hook=.68)
        for key,x,v,a,h in refs:
            s.put(f"Salt{i}"+key,V.tide(makers[key],h-6.4,seed=10+i),x,y+v,a,h-6.4)
        level=z+8*i
        sill=y-4
        s.put("SeaLip",lambda:T.lip(deep=1.55),0,sill,0,level)
        s.door(f"velothi/sea-{i}",room,0,sill+.34,level,0,says="into the tomb",out=1.4)
        s.lamp(f"shore-{i}","bracket",1.49,sill+.11,level+2.96)
        if i<2:
            # A low stairhead on each terrace, with the arch springing just beyond it.
            s.put("SeaHood",lambda:T.storey(3.6,"AADA","web"),0,y-.92,0,level+8)
            s.put("SeaCap",lambda:T.head(3.2,"dome"),0,y-.92,0,level+12)
            s.door(f"velothi/roof-{i}",room,0,y+.88-.34,level+8,P,says="down into the tower",out=1.55)
            s.put(f"SeaSpan{i}",lambda i=i:T.span(10.15,2.02,seed=i),0,y+3.5,P/2,level+8)


s.info=dict(title="The sea tombs",peoples=["velothi"],review=True,radius=59,start=(0,-43,1.63,0),
            line="Each lord built beyond his father’s grave. His door meets the last roof. The last lord never closed the crown.",
            stands_for=["bala-karag","velothi-ruin-28-m82","virtluush"],covers=[r[0] for r in requirements.R if len(r)>1 and "sea" in r[3].split()])
s.hour="dusk"
s.hours={"from the water":"day","the catchers":"day"}
s.views={"from the water":((34,1,2.2),(0,12,10),21),"the catchers":((-.65,-19.7,3.29),(-4.1,-14.7,2.65),16),
         "the unguarded arch":((1.1,-1.3,11.25),(0,11,11.8),19),"the unfinished crown":((-26,42,3.2),(0,20,12),17)}
landing()
catchers()
towers()


def tomb(name, title, slot, gift):
    return Room(name,title,s,"temple","the family of the drowned lord",slot,
                dict(who="the keepers of the tomb",before="the hackwing catchers",use="temple",open="always",lock="none",
                     gives=[dict(kind="treasure",what=gift,new=False,at=["heirloom"])]),haze=.012)


def offerings(r, key, x, y, z, angle, sign=1):
    r.stand(key+"-urn","woven urn",x,y+sign*.52,angle,why="the ashes of a member of the household",z=z+.28)
    r.top(key+"-foot",x,y-sign*.49,z+.28,angle,(.91,.8,.94),"bowl|beaker|nightshade","household",
          "the offering left beside the sealed urn","the family","some")
    high="bowl|horn|chitin plate|old velothi scrap|ewer" if sign>0 else "beaker|ash salts|nightshade|bowl|shell"
    why="burial gifts of the household"
    if key=="pilot":
        high="beaker|nightshade|bowl|shell|Skyrim.esm:0FF227"
        why="Atlas of Dragons, the pilot’s guide to the places she kept clear of"
    elif key=="son2":
        high="beaker|nightshade|bowl|shell|Skyrim.esm:083B3B"
        why="The Wispmother, the elder son’s story of strange lights over the water"
    r.top(key+"-crown",x,y,z+1.46,angle,(1.85,.8,.72),high,"household",why,"the family",
          "some" if key in ("pilot","son2") else "full")


def first():
    r=tomb("FirstTomb","The tomb at the rock","the first lord lies beneath the ruby lamp","the lord’s bronze and silver")
    a=3.
    r.put("RockVault",lambda:H.tower_room(6,"dupu",up=True,seed=18),big=True)
    r.put("RockLoft",lambda:H.tower_room(6,"gdpu",down=True,seed=19),z=4,big=True)
    r.zone("ashes",(-a,-a,0),(a,a,3.4))
    r.zone("loft",(-a,-a,4),(a,a,7.4))
    r.door("velothi/sea-0/in",-1.5,-3.48,0,P,"the island","velothi/sea-0")
    r.door("velothi/roof-0/in",3.48,-1.5,4,-P/2,"up to the arch","velothi/roof-0")
    r.put("FirstAsh",lambda:B.ash_pit(1.02,.44,warm=False),.25,-.34)
    r.put("LowName",lambda:M.tablet(.85,1.24),.25,.82)
    r.lamp("ruby","cage",.25,-.34,3.92,drop=1.85)
    r.lamp("loft","star",.65,.1,7.9,drop=1.5)
    r.ambient=(.095,.19,.29)
    r.day("island",-1.5,-2.84,6)
    for key,x,y,u,v in [("guard",-3.48,1.5,0,-1),("sailor",3.48,1.5,0,1),("wife",-3.48,-1.5,0,1),("kin",3.48,-1.5,0,-1),("tutor",-3.48,-1.5,4,1),("pilot",-3.48,1.5,4,-1)]:
        offerings(r,key,x,y,u,-P/2 if x<0 else P/2,v)
    r.stand("heirloom","fine chest",1.26,-2.48,0,"container","the lord’s share of the salt levy",z=4,contents="household",lock=2)
    r.stand("pour","tall jar",2.36,-2.48,0,why="water to pour at the shrine")
    r.stand("salt","dunmer urn",1.66,-2.48,0,why="salt from the crossing")
    r.stand("oil","tall jar",2.47,.68,P/2,why="scented lamp oil",z=4)
    r.stand("boatman","dunmer urn",2.38,1.32,P/2,why="the first boatman",z=4)
    r.stand("robes","dunmer box",-.55,-2.47,0,"container","the keeper’s linen",z=4,contents="household")
    r.free("walk","approach each burial with a bowl","zone:ashes")
    r.free("turn","turn from the stair into the roof passage","zone:loft")
    r.views={"the first ashes":((-.45,-2.87,1.48),(.2,.7,1.44),15),
             "the heirloom":((2.35,1.3,5.55),(-1.8,-1.9,5.1),17)}


first()


def second():
    r=tomb("SecondTomb","The navigator’s tomb","the navigator’s horn lies between the bowls","the pilot’s signet")
    r.put("PilotVault",lambda:H.tower_room(6.4,"dgwu",up=True,seed=21),big=True)
    r.put("PilotLoft",lambda:H.tower_room(6.4,"gdpu",down=True,seed=22),z=4,big=True)
    r.zone("altar",(-3.2,-3.2,0),(3.2,3.2,3.4))
    r.zone("loft",(-3.2,-3.2,4),(3.2,3.2,7.4))
    r.door("velothi/sea-1/in",-1.6,-3.68,0,P,"back to the first roof","velothi/sea-1")
    r.door("velothi/roof-1/in",3.68,-1.6,4,-P/2,"the last arch","velothi/roof-1")
    r.put("PilotAltar",lambda:M.altar(2.28,"ship"),.32,.87)
    r.ambient=(.088,.18,.29)
    for k,x,item in [("port",-.48,"bowl"),("horn",.32,"horn"),("starboard",1.12,"bowl")]:
        r.top(k,x,.42,.98,P,(.84 if k=="horn" else .68,.64,.68),item,"household","the navigator’s horn and tribute","the family","full")
    r.put("PrayerBench",lambda:M.bench(1.36),.52,-1.62)
    r.stand("rug","woven rug",.6,-1.73,0,"dressing","the line of the old coast",z=4)
    r.lamp("pilot","star",.32,.02,3.93,drop=1.)
    r.lamp("pilot-loft","cage",-.32,.14,7.91,drop=1.77)
    r.day("blue",3.02,-1.6,1.85,colour=(.42,.84,1.))
    r.day("roof",-1.6,-3.04,6.)
    for key,y,h,v in [("son",-1.6,0,-1),("father",1.6,0,1),("sister",-1.6,4,1),("son2",1.6,4,-1)]:
        offerings(r,key,-3.68,y,h,-P/2,v)
    for i in range(3):
        r.stand(f"oar-{i}","dunmer urn",2.65,-.62+i*.86,P/2,why="one of the three oarsmen")
    r.stand("heirloom","fine chest",1.15,-2.66,0,"container","the seal of a captain",z=4,contents="household",lock=2)
    r.stand("box","dunmer box",-.32,-2.6,0,"container","mouldering charts",z=4,contents="household")
    r.stand("water","tall jar",2.59,.42,P/2,why="wash the salt away",z=4)
    r.stand("grain","ashlander basket",2.59,1.31,P/2,why="spoiled tribute",z=4)
    r.free("offer","keep a line round the table for offerings","zone:altar")
    r.free("climb","clear route to the roof","zone:loft")
    r.views={"the navigator":((-1.04,-3.04,1.62),(.52,.85,1.34),14)}


second()


def barred():
    r=tomb("BarredHall","The barred hall","the flooded lower graves of the last three lords","the tide keeper’s ring")
    r.water=.43
    r.ambient=(.025,.15,.245)
    import vs_tide as D
    r.zone("tide",(-3.7,0,0),(3.7,12,3))
    r.put("TideArrival",lambda:H.end(7.4,"door",with_rib=False))
    r.door("velothi/sea-2/in",0,-.43,0,P,"up to the last bridge","velothi/sea-2")
    for j in range(4):
        def course(j=j):
            m=D.bay(seed=14+j,floor=j!=1,split=j in (1,2))
            return H.well_bay(lip=.78,seed=45,shell=m) if j==1 else m
        r.put("TideShaft" if j==1 else f"TideArcade{j}",course,0,3*j,big=True)
    r.put("TideWicket",D.grate,0,11.92)
    r.put("LastBay",lambda:S.Mesh().add(H.bay(7.4,"pp",32),scale=(1,3.8/3,1)),0,12)
    r.put("LastWall",lambda:H.end(7.4,"altar",36),0,15.8,P)
    r.put("LastName",lambda:M.tablet(1.4,2.25),0,16.2)
    for i in (-1,1):
        r.put("TidePanel",lambda:M.tablet(1.42,3.34,lean=.04),i*2.32,15.46)
    for i,(x,y,h,drop) in enumerate([(0,4.5,5.31,2.05),(-1.74,6,5.06,2.16),(1.74,6,5.06,2.16),
                                       (0,9,5.31,2.59),(-2.13,10.5,4.94,2.22),(2.13,10.5,4.94,2.22),
                                       (0,14.38,5.93,2.89)]):
        key=f"SaltRuby{i}"
        r.put(key,lambda d=drop:D.pendant(d),x,y,0,h)
        live=i in (0,1,3,6)
        r.fire(f"grate-{i}","lantern",(x,y,h-drop),None,key,light=live,
               colour=(1.,.31,.19),**({} if live else {"why":"the next chain lights this bay"}))
    r.day("sea",3.46,5.83,3.21,colour=(.4,.85,1.))
    for i in range(8):
        side=1 if i%2 else -1
        y=1.5+3*(i//2)
        k=f"{i//2}{'e' if side>0 else 'w'}"
        r.stand("urn-"+k,"dunmer urn",side*4.31,y-.51,side*P/2,why="the ashes below the bronze memorial",z=.08)
        r.top("bowl-"+k,3.466*side,y+.605,1.772,side*P/2,(.47,.47,.53),
              "apple|nightshade|coin" if i%2 else "apple|apple|gem ruby","household",
              "fruit laid on the bronze dish of the memorial","the family","full")
        r.top("tide-"+k+"-low",side*4.31,y+.5,.08,side*P/2,(1.,.85,.91))
        r.goods("tide-"+k,"household","a few heavy things that the sea has not taken",
                "old velothi ingot|chitin plate|bowl",amount="some",on="tide-"+k+"-low")
    r.stand("heirloom","fine chest",2.41,7.12,P/2,"container","a keeper’s strongbox below the tide",contents="household",lock=2)
    r.stand("lost","tall jar",-2.93,5.12,-P/2,why="part of the collapsed burial")
    r.stand("lost2","woven urn",-2.85,4.06,-P/2,why="a weighted urn fallen from the ledge")
    r.free("pit","the coping shows the mouth of the deeper shaft, pass to either side","zone:tide")
    r.views={"the lower water":((.04,.49,1.58),(0,9.75,1.79),17),
             "the shelf of the lord":((1.48,2.38,1.75),(3.53,4.59,1.84),23)}


barred()
