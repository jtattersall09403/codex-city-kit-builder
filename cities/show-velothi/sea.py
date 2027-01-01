"""Three steps of Bala Karag, from the catchers' fire to the unfinished crown."""
import math
import requirements
from place import M, S, T, Room, Site, Yard
import vs_hall as H
import vs_tomb as B
import vs_wall as W
import vs_set as V
import vs_shore as F
from land import CENTRE

s = Site("sea-tombs", CENTRE["sea"])
P = math.pi
z = 1.6


def landing():
    for side in (-1,1):
        s.put("SeaKerb"+str(side+1),lambda side=side:F.causeway(982+side),side*1.97,-44.42,0,z)
        for j in range(5):
            s.put("WashPier"+str(j),V.tide(lambda j=j:F.stumps(72+j),0,coastal=True,seed=17+j),
                  side*(3.26+.7*math.cos(j*3.7)), -41+j*4.65,.46*j,0)
        for j,v in enumerate((-38.4,-31.05,-26.72)):
            s.put(f"DetachedPier{j}",lambda j=j:F.wrack(81+j),side*(5.33+.54*j),v,.46*j+side*.34,-.057*j)
    # Outcrops pin the landing. The causeway and the foot of the tower stay open.
    for j in range(22):
        angle = math.tau*j/22
        if abs(math.cos(angle)) < .24 or j in (2,3,9,13,15,19,20):
            continue
        distance = 9.15+.61*math.sin(7*angle+.31)
        x,y = 1.25*distance*math.cos(angle),-15+distance*math.sin(angle)
        s.on("BankTeeth"+str(j%5),lambda j=j:F.bank(72+j%5),x,y,angle+P/2+.41*math.sin(8*angle),down=.24+.38*math.sin(j*1.84))
    s.put("ShoreNet",F.net,3.14,-18.86,P/2,z+.036)
    s.put("FowlingCreel",F.fowling_creel,2.44,-20.14,0,z+.036)
    s.put("ShoreHawser",F.hawser,3.51,-19.43,P/2,z+.036)
    s.put("SeaRoad", lambda: W.paving([(-1.9,-45),(1.9,-45),(1.9,-21),(-1.9,-21)], z, thick=.31, gone=0, seed=67), 0, 0)
    for i in range(5):
        s.put("WetFlags"+str(i),lambda i=i:F.flags(471+i),0,-45+i*4.8,0,z)
    for i in range(6):
        s.put("SeaPier", V.tide(lambda: W.pier(4.55,1.18,5.4,seed=12),z-5.74,coastal=True), 0,-45+i*4.8,0,z-5.74)
        if i:
            s.put("TideArc", V.tide(lambda: T.span(4.8,3.87,.36,1.18,walk=False),z-.24,coastal=True), 0,-45+(i-1)*4.8,P/2,z-.24)
    s.put("GateQuoin",lambda:W.pier(1.02,1.2,3.52,seed=4),-6.41,-20.26,0,z-.04)
    s.put("SeaRock", lambda: W.paving([(-7,-21),(4,-21),(5,-14),(2,-10),(1.6,-7),(-1.6,-7),(-2,-10),(-7,-12)], z+.036, thick=.75, gone=0, seed=76), 0, 0)
    s.put("Footing", F.catcher_gate,-6.6,-20.6,0,z)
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

    # The walled yard and the approach are trampled. Outside them the
    # quay shelves and the lee of the gallows still hold a fringe of scrub.
    for i,(x,y) in enumerate([(-8.3,-16.4),(-8.62,-14.1),(-6.1,-10.9),
                              (-4.5,-10.7),(7.5,-16.6),(6.2,-18.3),
                              (6.9,-12.8),(4.5,-10.3),(-6.3,-21.25),(-4.2,-21.5)]):
        for j in range(6):
            xx,yy = x+rng.uniform(-.59,.59),y+rng.uniform(-.54,.54)
            kind = ("palm" if i in (0,2,6) else "flowering") if not j else ("leafy" if j==1 else "fern")
            high = rng.uniform(2.05,2.6) if kind=="palm" else rng.uniform(.67,1.29)
            s.plants.append(dict(id=f"landing-{i}-{j}",kind=kind,at=[70*(s.c[0]+xx),70*yy,70*s.g(xx,yy)],
                                 turn=rng.uniform(-3,3),tall=high))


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
        (-3.,8.8,["PPPP","PPPP","DASP","WWAW"],"FirstTomb"),
        (14.5,9.6,["PPPP","PPPP","SSAS","APSP","DWAA","WWAW"],"SecondTomb"),
        (32.,10.4,["PPPP","PPPP","AAAW","PASP","AASW","WSAS","DWAW"],"BarredHall")]):
        for k in range(4):
            s.put("ScouredToe"+str(i),lambda width=width,i=i:F.returns(width,i+1,71+i),
                  0,y,k*P/2,0)
            s.put("Revetment"+str(i),lambda width=width,i=i:F.sea_courses(width-.64,41+i),
                  0,y,k*P/2,0)
            s.put("SaltSkirt"+str(i),V.tide(lambda width=width,i=i:F.batter(width,i+1,4+i),0,coastal=True,seed=i),
                  0,y,k*P/2,0)
        top="open" if i==2 else "shells"
        makers,refs=T.stack("Sea",width,rows,top,gap="n",seed=10+i,over=3.2+i*.6,hook=.68)
        for key,x,v,a,h in refs:
            s.put(f"Salt{i}"+key,V.tide(makers[key],h-6.4,coastal=True,seed=10+i),x,y+v,a,h-6.4)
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
            s.put(f"SeaSpan{i}",lambda i=i:F.sea_arch(10.15,i),0,y+3.5,P/2,level+8)


s.info=dict(title="The sea tombs",peoples=["velothi"],review=True,radius=59,start=(0,-43,1.63,0),
            line="Each lord built beyond his father’s grave. His door meets the last roof. The last lord never closed the crown.",
            stands_for=["bala-karag","velothi-ruin-28-m82","virtluush"],covers=[r[0] for r in requirements.R if len(r)>1 and "sea" in r[3].split()])
s.hour="dusk"
s.hours={"from the water":"day","the catchers":"day"}
s.views={"from the water":((-44.,-10.,4.26),(0.,8.,8.54),21),"the catchers":((-.65,-19.7,3.29),(-4.1,-14.7,2.65),16),
         "the unguarded arch":((1.1,-1.3,11.25),(0,11,11.8),19),"the unfinished crown":((-26,42,3.2),(0,20,12),17)}
landing()
catchers()
towers()


def tomb(name, title, slot, gift):
    return Room(name,title,s,"temple","the family of the drowned lord",slot,
                dict(who="the keepers of the tomb",before="the hackwing catchers",use="temple",open="always",lock="none",
                     gives=[dict(kind="treasure",what=gift,new=False,at=["heirloom"])]),haze=.012)


def offerings(r, key, x, y, z, angle, sign=1):
    import vs_island as I
    import vs_tide as D
    side=1 if x>0 else -1
    edge=x-side*.48
    sea_chart=r.name=="SecondTomb"
    seed=sum(map(ord,key))
    r.put("Lords"+key.title(),lambda:I.tier(seed,sea_chart,washed=not sea_chart and not z),edge,y,-angle,z)
    if sea_chart:
        lamp="ChartLamp"
        xx,yy=edge+.706*side,y+.565*side
        r.put(lamp,lambda:V.part(D.pendant,.87,scale=.47),xx,yy,angle,z+2.56)
        live=key=="son"
        r.fire("pilot-"+key,"lantern",(xx,yy,z+2.151),None,lamp,light=live,
               colour=(1.,.38,.21),**({"light_at":[edge-.72*side,y+.19*side,z+1.29]} if live else {"why":"the high window lights the loft" if z else "the paired lamp lights the ledge"}))
    if r.name=="FirstTomb" and z==0:
        # A lower register for the smaller names. Depth keeps the
        # fixed memorial clear of gifts on the first .80 m of board.
        r.put("FirstNames"+key.title(),lambda seed=seed,hand=side*sign:I.kin(seed,hand),edge,y,-angle)
        for j in range(2):
            r.put("RockJoint"+key.title()+str(j),lambda j=j:I.rock_joint(seed,j),edge,y,-angle)
        r.put("Brine"+key.title(),lambda:I.brine_fingers(seed),edge,y,-angle)
        r.put("RockKeeper",I.keeper,x,y+sign*.47,angle,z+.28)
    r.put("FamilyCage",lambda:I.urn_mount(True),x,y+sign*.47,angle,z+.28)
    r.stand(key+"-urn","woven urn",x,y+sign*.47,angle,why="the ashes of a member of the household",z=z+.28)
    r.top(key+"-foot",x,y-sign*.49,z+.28,angle,(.91,.8,.94),"bowl|beaker|nightshade|apple|gem ruby","household",
          "the offering left beside the sealed urn","the family","full")
    high="bowl|horn|chitin plate|old velothi scrap|ewer" if sign>0 else "beaker|ash salts|coin|bowl|shell"
    why="burial gifts of the household"
    if key=="pilot":
        high="beaker|gem ruby|bowl|shell|Skyrim.esm:0FF227"
        why="Atlas of Dragons, the pilot’s guide to the places she kept clear of"
    elif key=="son2":
        high="beaker|gem ruby|bowl|shell|Skyrim.esm:083B3B"
        why="The Wispmother, the elder son’s story of strange lights over the water"
    r.top(key+"-crown",edge+side*.184,y,z+1.46,angle,(1.86,.538,.53),high,"household",why,"the family",
          "some" if key in ("pilot","son2") else "full")


def first():
    import vs_island as I
    r=tomb("FirstTomb","The tomb at the rock","the first lord lies beneath the ruby lamp","the lord’s bronze and silver")
    a=3.
    r.put("RockVault",lambda:I.chamber(6,"dupu",18,loft=False),big=True)
    r.put("RockLoft",lambda:I.chamber(6,"gdpu",19,loft=True),z=4,big=True)
    r.zone("ashes",(-a,-a,0),(a,a,3.4))
    r.zone("loft",(-a,-a,4),(a,a,7.4))
    r.door("velothi/sea-0/in",-1.5,-3.48,0,P,"the island","velothi/sea-0")
    r.door("velothi/roof-0/in",3.48,-1.5,4,-P/2,"up to the arch","velothi/roof-0")
    r.put("FirstAsh",I.basin,.25,-.34)
    r.put("StairSeep",I.stair_salt)
    r.put("DrainedWall",I.salts_on_wall,0,3.)
    r.put("BurntIncense",I.residue,.25,-.34)
    for i in range(8):
        a=i*P/4
        r.put("TideFoot"+str(i),lambda i=i:I.tidemark(144+i,.866,.183),
              .25+1.049*math.sin(a),-.34-1.049*math.cos(a),a)
    for side in (-1,1):
        for j in range(4):
            u=side*2.974
            y=-2.22+1.47*j
            r.put("RockSalt"+str(j),lambda j=j:I.tidemark(52+j,1.47,.236),u,y,-side*P/2)
        for j,(x,z) in enumerate(((-1.55,2.65),(-.48,3.51),(.87,1.61))):
            r.put("StairMoss"+str(j),lambda j=j:I.green.seam(.71,.32+j*.15,119+j),
                  x+side*.16,2.91,0,z)
    r.put("LowName",lambda:M.tablet(.85,1.24),.25,.82)
    from vs_tide import pendant
    r.put("IslandRuby",lambda:pendant(1.87,.191),.25,-.34,0,3.92)
    r.fire("ruby","lantern",(.25,-.34,2.05),None,"IslandRuby",light_at=(.25,-.63,1.77),colour=(1.,.46,.27))
    r.lamp("loft","star",.65,.1,7.9,drop=1.5,light=False,why="the high glass fills the loft with daylight")
    r.ambient=(.32,.355,.39)
    for side in (-1,1):
        r.lamp("gallery"+str(side),"bracket",side*3.006,-.013,2.93,side*(-P/2),
               colour=(1.,.647,.398))
        r.fires[-1]["light_at"]=[side*2.18,-.52,1.92]
    r.day("island",-1.5,-2.84,6)
    for key,x,y,u,v in [("guard",-3.48,1.5,0,-1),("sailor",3.48,1.5,0,1),("wife",-3.48,-1.5,0,1),("kin",3.48,-1.5,0,-1),("tutor",-3.48,-1.5,4,1),("pilot",-3.48,1.5,4,-1)]:
        offerings(r,key,x,y,u,-P/2 if x<0 else P/2,v)
    r.stand("heirloom","fine chest",1.26,-2.48,0,"container","the lord’s share of the salt levy",z=4,contents="household",lock=2)
    r.stand("pour","tall jar",2.36,-2.48,0,why="water to pour at the shrine")
    r.stand("salt","dunmer urn",1.66,-2.48,0,why="salt from the crossing")
    r.stand("oil","tall jar",.96,.93,.18,why="scented lamp oil",z=4)
    r.stand("boatman","dunmer urn",.17,.96,-.19,why="the first boatman",z=4)
    r.stand("robes","dunmer box",-.55,-2.47,0,"container","the keeper’s linen",z=4,contents="household")
    r.free("walk","approach each burial with a bowl","zone:ashes")
    r.free("turn","turn from the stair into the roof passage","zone:loft")
    r.views={"the first ashes":((-.23,-2.94,1.41),(.12,.76,.943),13),
             "the heirloom":((2.35,1.3,5.55),(-1.8,-1.9,5.1),17)}


first()


def second():
    import vs_island as I
    r=tomb("SecondTomb","The navigator’s tomb","the navigator’s horn lies between the bowls","the pilot’s signet")
    r.put("PilotVault",lambda:I.chamber(6.4,"dgwu",21,loft=False),big=True)
    r.put("PilotLoft",lambda:I.chamber(6.4,"gdpu",22,loft=True),z=4,big=True)
    r.zone("altar",(-3.2,-3.2,0),(3.2,3.2,3.4))
    r.zone("loft",(-3.2,-3.2,4),(3.2,3.2,7.4))
    r.door("velothi/sea-1/in",-1.6,-3.68,0,P,"back to the first roof","velothi/sea-1")
    r.door("velothi/roof-1/in",3.68,-1.6,4,-P/2,"the last arch","velothi/roof-1")
    r.put("PilotAltar",I.chart,.32,.87)
    r.ambient=(.303,.338,.365)
    for k,x,item in [("port",-.53,"bowl"),("horn",.32,"horn"),("starboard",1.17,"bowl")]:
        r.top(k,x,.42,1.201 if k=="horn" else 1.21,P,(.9,.65,.61) if k=="horn" else (.47,.47,.5),item,"household","the navigator’s horn and tribute","the family","full")
    r.put("PrayerBench",I.seat,.52,-1.064)
    r.put("PrayerCompass",I.mariner_floor,.52,-1.73)
    r.stand("rug","woven rug",.6,-1.55,P/2,"dressing","the line of the old coast",z=4)
    r.lamp("pilot","star",.32,-.21,3.93,drop=1.13,upright=True,colour=(1.,.76,.49))
    r.fires[-1]["light_at"]=[.32,-.26,2.39]
    r.lamp("pilot-loft","cage",-.32,.14,7.91,drop=1.77,light=False,why="lit by daylight through the gallery glass")
    r.day("blue",3.02,-1.6,1.85,reach=1.88,colour=(.42,.84,1.))
    r.day("roof",-1.6,-3.04,6.42,reach=2.27)
    for key,y,h,v in [("son",-1.6,0,-1),("father",1.6,0,1),("sister",-1.6,4,1),("son2",1.6,4,-1)]:
        offerings(r,key,-3.68,y,h,-P/2,v)
    r.put("MeridianLamp",lambda:V.part(M.lamp,"cage",.99,scale=.48),2.82,2.11,0,2.244)
    r.fire("meridian","lantern",(2.82,2.11,1.855),None,"MeridianLamp",light_at=[2.22,1.88,1.48],colour=(1.,.58,.26))
    r.put("RowersSteps",I.oarsmen,2.65,.24)
    for i,h in enumerate((.139,.218,.166)):
        r.put("OarsmanCage",I.urn_mount,2.65,-.62+i*.86,P/2,h)
        r.stand(f"oar-{i}","dunmer urn",2.65,-.62+i*.86,P/2,why="one of the three oarsmen",z=h)
    r.stand("heirloom","fine chest",1.15,-2.66,0,"container","the seal of a captain",z=4,contents="household",lock=2)
    r.stand("box","dunmer box",-.32,-2.6,0,"container","mouldering charts",z=4,contents="household")
    r.stand("water","tall jar",1.03,1.05,-.27,why="wash the salt away",z=4)
    r.stand("grain","ashlander basket",.12,1.09,.16,why="spoiled tribute",z=4)
    r.free("offer","keep a line round the table for offerings","zone:altar")
    r.free("climb","clear route to the roof","zone:loft")
    r.views={"the navigator":((-.75,-2.91,1.44),(.32,.72,.91),10.5)}


second()


def barred():
    r=tomb("BarredHall","The barred hall","the flooded lower graves of the last three lords","the tide keeper’s ring")
    r.water=.43
    r.ambient=(.28,.323,.37)
    import vs_tide as D
    r.zone("tide",(-3.7,0,0),(3.7,12,3))
    r.put("TideArrival",lambda:H.end(7.4,"door",with_rib=False))
    r.door("velothi/sea-2/in",0,-.43,0,P,"up to the last bridge","velothi/sea-2")
    for j in range(4):
        def course(j=j):
            m=D.bay(seed=14+j,floor=j!=1,split=j in (1,2),broken_pier=j in (2,3))
            return m
        r.put(f"TideArcade{j}",course,0,3*j,big=True)
        r.put(f"SaltTeeth{j}",lambda j=j:D.underside(301+j),0,3*j)
    r.put("TideShaft",lambda:H.well_bay(lip=.78,seed=45,shell=H.Mesh()),0,3,big=True)
    for j in (1,2):
        r.put("SeaBreach"+str(j),lambda j=j:D.broken_spring(seed=613+j),0,3*j)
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
               colour=(1.,.42,.27),**({"light_at":[x,y,round(h-drop-.83,3)]} if live else {"why":"the next chain lights this bay"}))
    r.day("sea",3.39,5.83,2.76,strength=1.32,colour=(.4,.85,1.))
    for i in range(8):
        side=1 if i%2 else -1
        y=1.5+3*(i//2)
        k=f"{i//2}{'e' if side>0 else 'w'}"
        r.stand("urn-"+k,"dunmer urn",side*4.31,y-.51,side*P/2,why="the ashes below the bronze memorial",z=.08)
        r.top("bowl-"+k,3.466*side,y+.605,1.772,side*P/2,(.47,.47,.53),
              "apple|beaker|coin|nightshade|shell" if k=="3e" else "apple|apple|shell|nightshade|coin" if i%2 else "apple|apple|baked ash yam|gem ruby|shell","household",
              "fruit laid on the bronze dish of the memorial","the family","full")
        r.top("tide-"+k+"-low",side*4.31,y+.5,.08,side*P/2,(1.,.85,.91))
        r.goods("tide-"+k,"household","a few heavy things that the sea has not taken",
                "old velothi ingot|chitin plate|bowl",amount="some",on="tide-"+k+"-low")
    r.stand("heirloom","fine chest",2.41,7.12,P/2,"container","a keeper’s strongbox below the tide",contents="household",lock=2)
    r.stand("lost","tall jar",-2.93,5.12,-P/2,why="part of the collapsed burial")
    r.stand("lost2","woven urn",-2.85,4.06,-P/2,why="a weighted urn fallen from the ledge")
    r.free("pit","the coping shows the mouth of the deeper shaft, pass to either side","zone:tide")
    r.views={"the lower water":((.04,.49,1.58),(0,9.75,1.79),17)}



barred()
