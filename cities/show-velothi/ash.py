"""Dralas Tomb. Carry offerings down one bank of the ash street."""
import math
import numpy as np
from place import M, S, T, Room, Site, Yard
import requirements
from land import CENTRE
import vs_tomb as B
import vs_wall as W
import vs_hall as H
import vs_set as V
import vs_root as R
import vs_green as G
import vs_mound as D
from founders import founders

s=Site("ash-street", CENTRE["ash"])
P=math.pi
z=1.38


def east():
    s.put("SplitDome",lambda:V.part(B.shell,r=7.,h=6.,crack=0.,colours={S.WALL:(.72,.87,.65)}),0,0,0,5.45)
    s.put("SplitRoot",R.crown,0,0,0,5.45)
    s.put("SplitMantle",D.drum,0,0,0,5.45)
    s.put("RootCurtain",R.curtain,0,0,0,5.45)
    s.put("AshThroat",lambda:D.spill(6.78),7.54,-.24,0,z)
    for j,a in enumerate((-.96,-.39,.39,.96)):
        def radial(r):
            return r*math.cos(a),r*math.sin(a)
        s.put("KeeperHood",D.light_house,*radial(7.40),a+P/2,7.12)
        s.lamp("crown-"+str(j),"cage",*radial(7.21),8.94,a,drop=1.1,light=False,
               colour=(1.,.21,.12),why="sealed votive glass in the upper drum")
    for j,(r0,h) in enumerate(((7.54,6.50),(7.24,6.91),(7.14,7.75),(6.88,8.9),(6.26,9.73))):
        for i,a in enumerate(np.linspace(-1.46,1.46,13)):
            a+=.038*math.sin(j*8+i)
            if abs(a)<.12 or j in (2,3) and min(abs(abs(a)-q) for q in (.39,.96))<.13:
                continue
            v=(i+3*j)%6
            s.put("MoundMoss"+str(v),lambda v=v:G.fringe(1.13+.105*v,.42+.112*v,87+v),
                  *radial(r0-.065),a+P/2,h)
    for i,(x,y,a,h) in enumerate([(7.56,.83,P/2,5.62),(7.31,-1.13,P/2,5.83),
                                    (7.41,-3.,P/2,5.48),(7.51,2.44,P/2,5.58),
                                    (8.86,-3.75,P,4.83),(10.18,3.16,0,3.88),
                                    (10.15,-3.78,P,3.9),(12.,3.16,0,2.93)]):
        v=i%4
        s.put("AshSeam"+str(v),lambda v=v:G.seam(1.4,.46+v*.13,51+v),x,y,a,h)
    for i,side in enumerate((-1,1)):
        s.put("AshPost"+str(i),lambda i=i:D.stepped_jamb(76+i),7.69,-2.15+1.21*side,P/2,z)
        s.put("AshTrail"+str(i),lambda i=i:D.trail(73+i),7.59,-3.83 if side<0 else 1.9,
              .048 if side<0 else -.073,z)
    s.put("ShipGate",lambda:B.front(3.56,4.05,mark="ship"),7.55,-2.15,P/2,z)
    s.put("Crossing",D.crossing,7.724,-2.15,P/2,z+3.03)
    s.put("Fresh",lambda:B.niche(3.5,4.12),7.55,1.67,P/2,z)
    s.put("FreshSilk",lambda:M.banner(1.13,2.08,torn=True,frayed=True,gather=True),7.78,2.82,P/2,z+3.32)
    s.put("OfferingBowl",lambda:M.bowl(.43,.75),7.19,1.67,0,z+.82)
    s.fire("blessing","brazier",(7.19,1.67,z+1.5),.7,"OfferingBowl",light=False,why="the entrance lantern lights both sides of the split")
    s.door("velothi/mound","AshWalk",7.40,-2.15,z,P/2,says="the ship door",out=1.6)
    s.put("Pilgrim",lambda:W.paving([(6.1,-4.3),(12,-4.3),(19,-3.1),(19,.7),(13,3.5),(6.1,3.5)],z,seed=14,gone=0,thick=.59,cell=1.41),0,0,0)
    def ash(x,y):
        ripple=.065*np.sin(6*x+3*y)+.074*np.sin(12*y-x)
        run=y+.22+.11*np.sin(x*2.7)
        foot=.94*np.exp(-(run*1.53)**2-((x-7.72)/1.76)**2)
        tail=.29*np.exp(-((y+.62)*2.7)**2-((x-9.13)/1.27)**2)
        spill=3.04*np.exp(-((y+.22+ripple*.35)*4.73)**2-((x-7.42)/.43)**2)
        edge=np.minimum(.96-y,y+1.45)
        return np.maximum(-.1,np.minimum(edge*.65-.10,foot+tail+spill+ripple*.44+.049*np.sin(17*x-10*y)-.058))
    s.put("Powder",lambda:H.drift([(6.2,-1.45),(11,-1.45),(11,.96),(6.2,.96)],ash,cell=.075,solid=False,grit=450),0,0,0,z+.012)
    s.put("MoundBed",lambda:W.run(8.3,4.67,thick=2.56,cap=False),6.32,-4.35,P/2,1.)
    for i,side in enumerate((-1,1)):
        yy=4.03*side+.32
        def cheek(reverse=i):
            top=[(x,h) for a,b,h in [(0.,1.,4.56),(1.,2.3,3.9),(2.3,3.8,2.89),(3.8,5.25,1.91),(5.25,7.1,.86)] for x in (a,b)]
            if reverse:
                top=[(7.1-x,h) for x,h in reversed(top)]
            return W.run(7.1,4.56,thick=1.12,top=top,coping=True)
        for k,(xx,h) in enumerate(((.54,4.56),(1.58,3.9),(2.93,2.89),(4.52,1.91),(6.06,.86))):
            v=(k+2*i)%6
            s.put("MoundMoss"+str(v),lambda v=v:G.fringe(1.13+.105*v,.42+.112*v,87+v),
                  7.3+xx,-yy+.55*side,P if side==1 else 0,h+1.03)
        for k,x in enumerate((9.06,11.94,14.22)):
            s.put(f"BankShoots{k}",lambda k=k:D.reach(21+k),x,-yy+.66*side,P if side==1 else 0,z)
        s.put(f"MoundCheek{i}",cheek,7.3 if not i else 14.4,-yy,0 if not i else P,1.)
        s.put("MoundFall"+str(i),lambda i=i:W.fall(.9,9,10+i),13.16,-yy*.84,.83*i,z-.09)
    for i,(x,y) in enumerate([(-6,5),(4,-7)]):
        s.on("BankFall"+str(i),lambda i=i:W.fall(1.18,12,9+i),x,y,.84*i,.25)
    rng=np.random.default_rng(29)
    s.plants=[]
    for j in range(158):
        a=rng.uniform(-P,P)
        d=rng.uniform(7.9,34)
        x,y=d*math.cos(a),d*math.sin(a)
        if (0<x<26 and -5.2<y<4.7) or math.hypot(x+15,y-10)<5 or math.hypot(x-11,y+14)<5:
            continue
        kind,lo,hi=[("fern",.48,1.55),("banana",3,6),("tree",8,15),("flowering",.64,1.45)][j%4 if d>13 else j%2*3]
        s.plants.append(dict(id=f"mound-{j}",kind=kind,at=[70*x,70*(y+260),70*s.g(x,y)],turn=a,tall=rng.uniform(lo,hi)))
    for j in range(56):
        side=(-1)**j
        x=rng.uniform(6.4,15.4)
        y=side*rng.uniform(5.17,6.8)-.32
        kind="banana" if j in (0,1,2,5) else ("fern","flowering","fern")[j%3]
        h=4.1 if kind=="banana" else rng.uniform(1.1,2.14)
        s.plants.append(dict(id=f"bank-{j}",kind=kind,at=[70*x,70*(y+260),70*(s.g(x,y)-.45)],turn=j,tall=h))
    s.lamp("mound","bracket",7.91,-3.43,z+2.68,P/2,light=True,colour=(1.,.77,.53))


def gifts():
    y=Yard(s,"Mound","The family offering","the family from Archon","fresh fruit and the old lamp above the ash",
           (7.64,-4.,13.6,3.25),(13.4,-2.15,0,z),"the way up to the ancestor door",kind="temple",z=z,ground=False)
    y.top("fruit",7.856,1.67,z+.82,-P/2,(2.16,.56,.65),"apple|baked ash yam|nightshade|bowl|apple|beaker|apple|apple|baked ash yam|nightshade|apple|apple","offerings","fruit on the brow of the ledge","the family","full")
    for i,k,x,v,why in [("oil","tall jar",8.52,2.72,"oil for the lamps"),("vase","dunmer urn",9.25,2.72,"the old flowers"),("alms","ashlander basket",10.18,2.72,"a basket of petals"),("seat","stool",11.36,2.56,"the old woman rests before going home"),("case","dunmer box",10.5,-3.51,"a dry box for the tapers"),("bag","tied sack",11.45,-3.54,"ash yams")]:
        y.stand(i,k,x,v,P if v>0 else 0,why=why,z=z)


s.info=dict(title="The street of ash",peoples=["velothi"],review=True,radius=41,start=(18.,-2.16,z,270),
            line="The family carried ash south for the dead. The living keep one path clear of it.",
            stands_for=["velothi-ruin-23-m97","velothi-ruin-28-m92","kornakim","kaochalit"],
            covers=[q[0] for q in requirements.R if len(q)>1 and "ash" in q[3].split()])
s.hour="day"
s.views={"the ship":((17.8,-.32,3.0),(6,0,5.2),19),"the offerings":((11.42,.44,3.24),(7,.15,3.10),16),
         "the breach":((9.24,-4.59,6.59),(6.3,.1,7.85),17),"the old crown":((-15,10,5.5),(0,0,7.3),25)}
east()
gifts()


def ash_floor():
    from vs_bank import level
    def grey(x,y):
        mud=np.clip((y-6.+np.sin(x*1.7))/7.,0,1)[...,None]
        return (1-mud)*[.96,.96,1.]+mud*[.34,.27,.21]
    return H.drift([(-4.55,0),(4.55,0),(4.55,15.5),(-4.55,15.5)],level,col=grey,cell=.21)


def street():
    import vs_bank as bank
    r=Room("AshWalk","The street of the dead",s,"temple","the family of Dralas","ash gives way to mud and then to water",
           dict(who="the tomb robbers",before="the family from Archon",use="temple",open="always",lock="none",
                gives=[dict(kind="treasure",what="funeral beakers and bonemold",new=False,at=["robbery"])]),
           ambient=(.21,.235,.24))
    r.water=.44
    r.hall("street","gg gg ww bg uu ta uu pp",9.,None,None,seed=27)
    r.put("AshEnd",lambda:H.end(9.,"door",with_rib=False),0,0,0,1.15)
    r.put("OldEnd",lambda:H.end(9.,"door"),0,24,P,.68)
    r.put("ShipSill",lambda:W.stair(2.54,4,.17,.37,cheeks=False),0,21.22)
    r.put("OldLanding",lambda:W.paving([(-1.3,22.68),(1.3,22.68),(1.3,24.55),(-1.3,24.55)],.68,kerb=False,thick=.8,gone=0),0,0)
    r.put("OldFace",lambda:B.front(3.5,4.56,door=False,mark="ship"),0,23.91,0,.68)
    r.put("Crossing",D.crossing,0,23.79,0,3.71)
    r.door("velothi/mound/in",0,-.41,1.15,P,"to the mound","velothi/mound")
    r.door("velothi/founders",0,24.4,.68,0,"down to the first graves","velothi/founders/in",kind="inside")
    for far in (False,True):
        r.put("AshStreetNorth" if far else "AshStreet",lambda far=far:V.section(ash_floor,8.,far=far),big=True)
    for i,(y0,y1) in enumerate(((.92,4.14),(4.14,8.5),(8.5,13.5))):
        r.put(f"BankGrit{i}",lambda i=i,a=y0,b=y1:bank.scree(133+i,a,b,225))
    for y in range(3,25,3):
        r.put("BankKeystone",bank.vault_key,0,y)
    r.put("BankRoot",R.breach,-4.04,10.5,0,.58)
    r.put("BankReveal",bank.reveal,-4.5,10.5)
    r.put("BankShade",bank.shade,-4.5,10.5)
    for j,(side,along) in enumerate([(-1,1.5),(1,1.5),(-1,4.5),(1,4.5),(1,10.5)]):
        r.put("MoundMoss"+str(j),lambda j=j:G.fringe(1.13+.105*j,.42+.112*j,87+j),
              side*4.41,along,-side*P/2,2.89)
    r.day("breach",-3.92,10.5,1.9,reach=4.6,strength=.93,colour=(.50,1.,.63))
    for i,(x,y,drop) in enumerate([(-1.31,2.66,2.1),(1.82,4.7,1.7),(-.49,6.45,2.4),(-2.17,8,1.6),
                                    (1.15,11.7,2.6),(2.33,14.6,2.),(-1.55,16.35,2.55),(-.6,19.2,1.8),(.85,21.5,2.8)]):
        top=float(np.interp(x,*H.profile(9.,6.6).T))+.05
        r.put("BankScreen",bank.star_screen,x,y,0,top-drop+.16)
        r.lamp(f"stars-{i}","star",x,y,top,drop=drop,upright=True,light=i%2==0,why="several stars share a pool of lamplight",colour=(1.,.69,.36))
    for i,(sign,y,h,angle) in enumerate([(-1,5,1.35,0),(1,4.7,1.46,0),(1,8.6,1.13,0),
                                         (-1,13.92,.34,.12),(1,13.43,.48,-.14),(-1,17.38,.02,-.2),
                                         (1,17.2,.03,.29),(-1,20.86,0,.17),(1,20.68,0,-.18)]):
        x=sign*2.58
        grave=lambda i=i,angle=angle,sign=sign:bank.burial(angle,i,sign)
        if i>=3:
            grave=V.tide(grave,h-r.water,seed=i,inland=True)
        r.put(f"StreetTomb{i}",grave,x,y,sign*P/2,h)
        q=(1.61+.1*(i%3))*.72-.28
        r.fire(f"ruby-{i}","lantern",(x+sign*(.34*math.cos(angle)+q*math.sin(angle)),y-1.43,h+q*math.cos(angle)-.34*math.sin(angle)),None,f"StreetTomb{i}",light=i==6,colour=(1.,.16,.05),why="the stars light the graves")
    r.top("opened",-2.58,5,1.77,-P/2,(1.86,.74,.68),"beaker|bowl|coin|chitin plate","household","the half-cleared burial","the family","full")
    for q in r.res.copy():
        if q["id"].startswith("street-"):
            if q["id"] in ("street-6w-high","street-6e-high"):
                q["position"][1]=20.
                q["extent"][:2]=[.86,.75]
                q["head"]=.64
            r.goods("g-"+q["id"],"household","what the tide leaves in the shelf","beaker|old velothi ingot|bowl|nightshade",on=q["id"],amount="full")
    r.top("haul",-2.57,2.86,1.15,-P/2,(1.06,.65,.41),"glazed bowl|coin|beaker|coin|gem ruby|coin|shell|leather strips","household","the beakers and small change left over after the first division","the tomb robbers","full")
    r.top("wrap",2.37,1.59,1.15,.35,(1.,.62,.48),"beaker|coin|chitin plate|wax|leather strips|coin","household","a plate and silver to wrap before the journey","the tomb robbers","full")
    r.stand("robbery","dunmer box",-3.39,2.59,-P/2,"container","the first sale of the day",z=1.15,contents="household",lock=1)
    r.stand("bag","tied sack",-3.52,1.59,.4,why="the new beakers",z=1.15)
    r.stand("pail","ashlander basket",-2.68,1.79,.25,why="ash to sift",z=1.15)
    r.stand("tools","small crate",2.45,2.4,.17,why="wrapped chisels",z=1.15)
    r.stand("leather","tied sack",3.26,2.25,.4,why="packing leather",z=1.15)
    r.stand("drink","tall jar",3.51,1.03,.4,why="clean water",z=1.15)
    r.hold("pick","Skyrim.esm:0E3C16",-2.02,2.51,1.2,why="to lever up the lids")
    for i,(side,v) in enumerate([(-1,15.76),(1,14.86),(-1,18.46),(1,19.05),(-1,22.6),(1,22.58)]):
        r.stand("jar"+str(i),"tall jar" if i%3 else "woven urn",side*(3.82-.09*(i%3)),v,.32*i,why="burial oil sealed against the flood")
    for i,side in enumerate([-1,1]):
        r.stand(f"urn{i}","dunmer urn",side*5.,19.08,side*P/2,why="an older burial",z=1.46)
    r.free("road","the dry way down to the flooded passage","zone:street")
    r.views={"the constellation":((.37,.19,3.04),(-.42,10.2,2.63),14),
             "the broken wall":((-.73,11.58,2.35),(-3.68,10.31,1.42),20),
             "the oldest grave":((-.45,16.1,1.54),(.21,23.91,2.28),20)}


street()
founders(s)
