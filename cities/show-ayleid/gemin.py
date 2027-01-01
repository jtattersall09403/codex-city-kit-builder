"""Gemin: vaults cut by a people born without eyes. Two slabs lean together over a cleft; below, every wall has a groove for the hand and every floor a line for the foot."""
import math

import numpy as np

import ground
import bays
import works_ay as W
from halls import Halls, Place

FOOT = .14


def outside():
    import gemin_ay as G
    import sets
    P = Place("Gemin")
    soil = ground.sampler("gemin")
    P.put("AyGeminDark",G.dark,0,0,FOOT)
    P.put("AyGeminRecess",G.recess,0,0)
    P.put("AyGeminCap",G.cap,0,1.24,7.06)
    P.doors.append(dict(slot="ayleid/gemin", base="AyGeminDark", at=[0,0,FOOT],
                        turn=0., to="VaultsOfGemin", says="into the dark"))
    P.put("AyGeminLeanA",G.slab,0,0)
    P.put("AyGeminLeanB",lambda: G.slab(-1,8.8),0,0)
    # Long tilted beds disappear into the hillside on one side, into the
    # pool on the other. The far edge breaks up into water-worn shingle.
    for i,(x,y,z,w,d,h,t,a) in enumerate((
        (-6.4,2.4,1.,3.62,3.5,1.46,-.22,-.13),(-6.32,2.2,3.46,3.85,3.,1.36,-.24,-.12),
        (-6.35,1.,5.77,3.91,3.,1.36,-.17,-.12),(-5.8,-.3,7.63,3.76,2.8,1.,-.104,.18),
        (-10.6,3.53,2.3,3.52,3.15,2.22,.26,-.53),(-10.83,3.28,5.6,3.73,2.6,2.,.16,-.61),
        (-5.5,6.2,.12,2.57,2.3,.74,-.14,-.59),(-4.8,8.7,.12,2.27,1.75,.53,-.08,.14),
        (5.5,1.8,1.,2.97,2.8,1.66,-.45,.093),(4.9,.21,3.19,2.5,2.36,1.2,-.54,-.02),
        (4.41,-.85,5.21,2.7,2.14,1.03,-.52,.03),(7.62,2.9,.2,3.48,2.,.81,-.18,.021),
        (4.73,4.2,.036,2.25,1.53,.58,-.18,.22),(2.9,5.21,.06,1.21,.66,.35,-.03,-.38),
        (-3.92,10.6,.16,1.83,1.35,.41,-.064,-.37),
        (-4.88,5.44,1.68,1.98,1.33,.59,-.11,-.17),(-4.35,6.35,1.42,1.62,1.43,.41,-.06,-.38),
        (-3.54,6.91,.79,1.29,1.34,.44,-.052,-.11),(-5.28,8.13,1.08,2.95,1.46,.39,-.047,.19),
        (-12.48,3.25,1.31,2.81,3.09,2.59,.34,-.63),(-11.92,1.27,3.22,2.06,2.91,2.48,.37,-.48),
        (-8.52,.52,5.27,2.68,3.24,2.34,.26,-.44),(7.69,1.22,1.07,3.32,2.84,1.47,-.28,.07),
        (7.05,-1.08,2.01,2.97,2.48,1.69,-.32,-.23))):
        P.put(f"AyGeminBeds{i}",lambda i=i,w=w,d=d,h=h,t=t: G.strata(i,w,d,h,t),x,y,z,a)
        # Submerged faces keep their bearing stone and collision. No
        # detached flakes or root fans inside the neighbouring bank.
        if i in (6,20):
            continue
        if i!=7:
            P.put(f"AyGeminLips{i}",lambda i=i,w=w,d=d,h=h,t=t: G.strata(i,w,d,h,t,lip="edge"),x,y,z,a)
        if i!=19:
            P.put(f"AyGeminScales{i}",lambda i=i,w=w,d=d,h=h,t=t: G.strata(i,w,d,h,t,lip="top"),x,y,z,a)
        if i in (7,14,17,18):
            P.put(f"AyGeminWash{i}",lambda i=i,w=w,d=d,h=h,t=t: G.strata(i,w,d,h,t,lip="wash"),x,y,z,a)
        if h>.67:
            if i not in (3,4,9,10,19,20,21,22,23):  # exposed crests dry first
                P.put(f"AyGeminLedgeFringe{i}",lambda i=i,w=w,d=d,h=h,t=t: G.strata(i,w,d,h,t,lip="fringe"),x,y,z,a)
            P.put(f"AyGeminTails{i}",lambda i=i,w=w,d=d,h=h,t=t: G.strata(i,w,d,h,t,lip="roots"),x,y,z,a)
    for i in range(13):
        k = i%5
        P.put(f"AyGeminTread{k}" if i>1 else f"AyGeminLipStone{k}",
              lambda k=k,i=i: G.roundstone(k,.793,.637) if i>1 else G.roundstone(k),
              .127*math.sin(i*2.24),
              i*1.32,.014*math.sin(i*1.44),.13*math.cos(i*.91))
    for sign,side in ((-1,"West"),(1,"East")):
        P.put(f"AyGeminOutcrop{side}",lambda s=sign:G.outcrop(s),0,0)
        if sign<0:
            P.put("AyGeminBluff",lambda:G.outcrop(-1,True),0,0)
        for band in range(3):
            if sign<0 or band==0:
                P.put(f"AyGeminRoots{side}{band}",lambda s=sign,b=band:G.water_roots(soil,s,b),0,0)
                if band<2:
                    P.put(f"AyGeminOverhang{side}{band}",lambda s=sign,b=band:G.shade_ferns(soil,s,b),0,0)
            P.put(f"AyGeminFold{side}{band}",lambda s=sign,b=band:G.fold(s,b),0,0,0)
            if not band:
                face=P.PIECES[f"AyGeminFold{side}{band}"]
                P.put("AySplitScale"+side,lambda:G.cleft_weather(face,sign,7),0,0)
            P.put(f"AyGeminPits{side}{band}",lambda s=sign,b=band:G.fold(s,b,pits=True),0,0,0)
        beds=[P.PIECES[f"AyGeminFold{side}{b}"] for b in range(3)]
        P.put("AyRainSeam"+side,lambda:G.seam_roots(beds,114+sign),0,0)
        for j in range(2):
            P.put(f"AyGeminThreads{side}{j}",lambda j=j,sign=sign: G.ribs(sign,2.5+7*j,9.5+7*j),0,0)
        P.put(f"AyGeminShingle{side}",lambda sign=sign: G.shingle(soil,sign),0,0)
    for j in range(3):
        P.put(f"AyGeminSpur{j}",lambda j=j: G.roundstone(j,.91,.79),1.27*(1+j),10.56,(.055,.13,.252)[j],math.pi/2)

    P.put("AyGeminApron",G.apron,7.,9.5, .46)
    P.zones.append(dict(zone="warden",lo=[4.4,7.,.46],hi=[9.6,12.,3.46]))
    sets.warden(P,7.6,8.23,.46)
    P.free.append(dict(id="crossing",at="zone:warden",why="A clear space for travellers coming in from the ford."))
    G.dress_ford(P,soil)
    G.waterside(P,soil)
    return P


def vaults():
    """The first three levels meet at right angles. West through the double dive, then over the sill."""
    import gemin_ay as G
    import vaults_ay as V
    h = Halls("VaultsOfGemin", seed=1)
    p = math.pi
    h.put("AyGeminDark",G.dark,0,1.9,0,p)
    h.put("AyGeminEnd",lambda:V.face(mode="bare"),0,2.12,0,p)
    h.doors.append(dict(slot="ayleid/gemin/in",base="AyGeminDark",at=[0,1.9,0.],turn=p,to="outside",says="up into the light"))
    V.way(h,"AyGeminEntry",0,2.12,0,5.12,p)
    V.chamber(h,0,-7,0,"ne",dict(w="niche",s="echo"),voices=(0,3))
    V.way(h,"AyGeminDrop",4,-7,0,7.,-p/2,-3.,-.54)
    V.chamber(h,15,-7,-3,"ws",dict(n="niche",e="fall"),lift=2.25)
    V.way(h,"AyGeminDrop",15,-11,-3,7.,p,-3.,-.54)
    V.chamber(h,15,-22,-6,"nw",dict(s="niche",e="hum"),lift=.97,voices=(0,1))
    V.way(h,"AyGeminDrop",11,-22,-6,7.,p/2,-3.,-.54)
    V.way(h,"AyGeminLip",4,-22,-9,4.,p/2,warning_at=3.44)
    V.pool(h,0,-22,-9,-9.4)
    V.way(h,"AyGeminIsland",-6,-22,-9,3.,p/2,mode="niche",warning_at=2.44)
    V.pool(h,-9,-22,-9,-9.4)
    V.way(h,"AyGeminBank",-15,-22,-9,3.,p/2,warning_at=2.44)
    V.way(h,"AyGeminRise",-18,-22,-9,1.4,p/2,.6)
    V.way(h,"AyGeminSill",-19.4,-22,-8.4,1.,p/2)
    V.way(h,"AyGeminFoot",-20.4,-22,-8.4,1.75,p/2,-.75,-.54)
    V.chamber(h,-27.15,-22,-9.15,"e",dict(w="hum",n="niche",s="echo"),5.,3.1,(1,2))
    return h


def inside():
    import sets
    h = vaults()
    # Markers in room metres. The place author binds the sounds to these mouths.
    h.sound_sockets = [
        dict(at=[-2.79,-4.97,.79], cue="drip into the stone vessel"),
        dict(at=[18.86,-7.,-1.84], cue="falling water in the flutes"),
        dict(at=[18.88,-22.,-4.41], cue="low hum in the hollow behind the bars"),
    ]
    p = math.pi
    for name,x,y,z,r,why in (
            ("listening room",0,-7,0,3.28,"Only footpaths and the rings occupy the listening floor."),
            ("sleeping vault",15,-7,-3,3.28,"Keep a passage from the falling water past the beds."),
            ("humming vault",15,-22,-6,3.28,"The necks of the resonators open into the empty chamber."),
            ("cistern",-7.5,-22,-9,1.25,"A dry landing separates the two submerged reaches."),
            ("foot vault",-27.15,-22,-9.15,4.02,"Leave the coiled centipede room between the tablets and the chest.")):
        h.zones.append(dict(zone=name,lo=[x-r,y-r,z],hi=[x+r,y+r,z+(2.6 if name=="cistern" else 3.2)]))
        h.free.append(dict(id=name.split()[0],at="zone:"+name,why=why))
    position = (
        ("drip","empty_niche",-3.45,-7,0,-p/2),("comb","bars",0,-10.38,0,0),
        ("ear","bench",-2.62,-9.21,0,-p/4),("listener","feel",2.56,-9.32,0,p/4),
        ("drip-cup","feel",-2.79,-4.97,0,-3*p/4),
        ("falls","empty_niche",15,-3.58,-3,p),("supper","low_table",16.99,-6.25,-3,p/2),
        ("west-rest","bed",12.84,-4.6,-3,-3*p/4),("east-rest","bed",17.47,-9.19,-3,p/4),
        ("cup","feel",17.74,-5.12,-3,3*p/4),("shoes","niche",15,-25.44,-6,0),
        ("alto","bars",18.31,-22,-6,p/2),("hum","bench",12.8,-24.30,-6,-p/4),
        ("bass","feel",17.11,-24.72,-6,p/4),("breath","feel",17.84,-20.36,-6,p/2),
        ("fourth","empty_niche",-7.5,-22.91,-9,0),("fifth","empty_niche",-27.15,-17.65,-9.15,p),
        ("conclave","chest",-31.33,-22,-9.15,-p/2),("last-seat","bench",-30.15,-19.22,-9.15,-3*p/4),
        ("threshold-cup","feel",-24.11,-18.88,-9.15,3*p/4),
        ("measure","bars",-24.94,-25.57,-9.15,p/4),("chord","feel",-29.95,-25.47,-9.15,-p/4))
    for args in position:
        sets.furnish_orma(h,*args)
    h.held("missing-scholar","tied sack","store",{"at":"chord","side":"front"},
           "The missing scholar's pack where the water left it.",owner="the scholar",must=True)
    h.goods({"against":"s","in":"zone:foot vault","along":.45},
            [sets.CLAY,sets.CLAY,sets.CLAY,sets.NOTE],
            "The old clay tablets, including one lesson in silent walking, and the scholar's copy.",
            "stores","some",wide=1.55)
    return h


VIEWS = dict(outside={
    "at the cleft": ((.68,13.2,1.76),(.12,3.6,1.73),23),
    "two slabs on the marsh": ((11.2,14.4,2.06),(0,2.1,4.21),25),
    "under the slabs": ((.02,5.28,1.75),(0,0,1.44),20),
    "the warden's bank": ((4.74,11.79,2.09),(7.56,8.95,1.23),23),
    "the way out": ((0,1.32,1.79),(.32,12.,1.),21)},
             inside={"the listening room": ((.82,-1.83,1.38),(-.12,-8.75,1.10),18),
                     "falling water": ((15.18,-8.13,-1.43),(18.86,-7.,-1.84),19),
                     "the low hum": ((15.45,-18.69,-4.37),(15.32,-24.29,-4.92),15),
                     "the cistern": ((.99,-21.29,-7.52),(-3.71,-22.14,-9.47),16),
                     "the vault at the foot": ((-23.19,-22.6,-7.54),(-29.54,-21.96,-8.14),15)})
HOUR = "morning"
EXPOSURE = dict(outside=.66, inside=2.05)


CLOSE=dict(outside={
    "the-wardens-rest": ((6.36,10.1,1.72),(7.65,10.57,.91),32),
    "sound-the-stones": ((6.07,8.5,1.62),(7.6,8.23,.93),20),
    "the-crust": ((-1.42,8.41,1.07),(-2.58,7.33,.59),33),
    "the-loose-stones": ((-1.32,10.55,.92),(-2.04,10.25,.14),34),
    "the-rims": ((-.38,8.76,.44),(.26,7.69,.073),31),
    "below-the-bank": ((1.64,7.41,1.23),(4.89,4.21,1.08),35),
    "the-right-shelf": ((-1.09,8.89,1.19),(-4.15,6.33,2.89),33),
    "above-the-guides": ((-1.44,10.35,1.61),(-1.91,9.66,.048),30),
    "the-cords": ((.68,8.51,.63),(1.38,7.38,.02),29),
    "the-wash": ((-.65,10.32,1.24),(-2.26,9.14,.09),34),
    "the-runoff": ((1.96,8.46,1.69),(5.11,4.08,1.59),26),
    "root-hairs": ((-2.16,6.78,3.15),(-4.17,5.08,3.44),26),
    "the-stone-teeth": ((-.76,9.24,1.1),(.26,4.7,.13),29),
    "the-carved-bank": ((-.12,6.39,2.27),(-3.44,4.12,3.05),22),
    "leaning-bed": ((1.27,6.41,1.82),(2.39,4.24,4.72),21),
    "at-the-water": ((-1.58,8.16,.62),(-3.98,6.7,.35),24),
    "waterline": ((-.51,7.61,.53),(.26,5.12,.07),29),
    "among-the-ferns": ((1.23,6.76,2.19),(3.94,5.48,1.07),26),
    "tilted-courses": ((-1.59,10.16,3.72),(-6.88,3.82,5.07),22),
    "the-wet-flank": ((2.62,7.7,3.11),(5.43,3.24,2.7),26),
    "marks-on-the-tread": ((.29,10.98,1.37),(-.32,9.58,.138),33)},
    inside={
    "at-the-turn": ((.54,-2.26,1.22),(-.95,-7.6,1.29),18),
    "from-the-drop": ((5.42,-6.85,1.22),(-1.14,-8.81,1.45),19),
    "thumb-groove": ((.21,-1.66,1.35),(1.42,-3.03,1.17),30),
    "the-bend": ((-.13,-5.77,1.1),(-2.61,-9.2,.82),31),
    "the-guide": ((-.63,-1.54,1.42),(-1.31,-2.81,1.14),19),
    "listening": ((1.01,-4.89,1.62),(-1.08,-9.17,1.58),17),
    "the-pipes": ((-.67,-8.12,1.32),(.06,-10.56,1.19),24),
    "the-rest": ((-.89,-8.03,1.45),(-2.73,-9.37,.72),21),
    "the-hollows": ((-1.83,-7.85,1.58),(-2.61,-10.19,1.93),21),
    "grooved": ((.24,-3.71,1.44),(-.09,-5.95,.08),23),
    "the-foot-rings": ((-.84,-5.41,1.19),(.15,-7.31,.03),23),
    "turning": ((2.31,-7.02,1.49),(-.18,-7.4,.48),20),
    "the-cup": ((-1.52,-5.78,1.16),(-2.72,-4.92,.72),27),
    "the-warning": ((2.87,-22.,-7.4),(.34,-22.,-9.),23)})
