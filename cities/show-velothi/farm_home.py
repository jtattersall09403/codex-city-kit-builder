"""Two skins beside the causeway. The Vandrels eat together before the morning round."""
import math

from place import M, Room, TABLE
import vs_hide as H
import vs_home as V

P = math.pi
Q = P/2
FAMILY = "the Vandrels"
FARMER, WIFE, MOTHER = "the Dunmer farmer", "his Argonian wife", "the farmer’s mother"


def _skin(r, slot, radius, height):
    r.put(r.name+"Skin", lambda: H.hide_room(radius, height, 1.1, clear=slot=="home"), big=True)
    for k in range(3):
        r.put(r.name+"InsideSeam"+str(k),lambda k=k:H.joins(radius,height,1.1,k,True))
    if slot in ("home","cure"):
        for j in range(14):
            r.put(("HomeSinew" if slot=="home" else "BrineSinew"),lambda:V.seams(radius,height),0.,0.,-P-P/14+j*P/7)
            if j:
                for k in (1,3,6):
                    r.put(("VandrelHem" if slot=="home" else "BrineHem")+str(k),lambda k=k:V.hem(radius,height,1.1,k),0.,0.,-P+j*P/7)
    r.zone("A", (-radius, -radius-1.4, 0.), (radius, radius, height+1.1))
    r.door("velothi/"+slot+"/in", 0., -radius-1.16, 0., P, "back to the flooded fields", "velothi/"+slot)
    if slot == "home":
        r.day("morning", .61, -2.31, 4.02, 7., 2.45, (1., .83, .6))
        return
    # Sun through the eastern skins and a weaker wash over the opposite low wall.
    r.day("morning", radius*.72, -.82, 3.18, 6.4, 1.68, (1., .77, .48))
    r.day("rice", -radius*.68, 1.36, 2.82, 5.6, 1.43, (1., .83, .60))


def home(s):
    r = Room("FarmHouse", "The Vandrels’ farmhouse", s, "home", FAMILY,
             "The rice pot simmers under the vent. A fourth place waits at breakfast for Saveri.",
             dict(who=FAMILY, before="the raised causeway", use="home", open="day", lock="none",
                  gives=[dict(kind="station", what="cook over the farmhouse hearth", new=False, at=["pot"])]),
             [FARMER, WIFE, MOTHER], ambient=(.34, .29, .24), haze=.008)
    _skin(r, "home", 4.6, 4.3)
    import vs_farm as F
    r.put("HearthRing",V.smoke_ring,0,0,0,5.4)
    r.put("WarpTails",V.hung_spools,4.12,-.52,-Q)
    # Behind the bedside stands, in the gaps between the testers.
    for j in (-1,1):
        a=j*P/7
        x,y=.4*math.sin(a),-.4*math.cos(a)
        r.put("CalfLight",F.calf_light,x,y,a)
        r.put("CalfSill",F.calf_sill,x,y,a)
    r.put("RiceHearth", lambda: M.bowl(.72, .59, rolled=True))
    r.put("RiceBand",V.rice_band)
    r.put("HearthBlocks",V.stove_foot)
    r.put("PotHook",V.hook)
    r.put("BlackClinker",V.clinker)
    r.put("CookFrame",V.tripod)
    r.fire("coals", "cook", (0., 0., .45), .61, "RiceHearth",colour=(1.,.54,.22))
    r.res.append(dict(id="light-hearth", role="light", position=[0., 0., 0., P], extent=[1.46, 1.46, .59], built=True))
    r.thing("pot", "iron cooking pot", "station", "a pot of saltrice for the family", WIFE, on="light-hearth")
    # A link at the sixth joint of each bent hoop takes the weight of the cage.
    u = P/3
    for side in (-1, 1):
        d = 4.6/math.cos(P/14)*math.cos(u)**.8 - .043*math.cos(u)
        r.lamp(f"hoop-{side}", "cage", side*d*math.cos(2*P/7), d*math.sin(2*P/7),
               1.1+(4.3-.043)*math.sin(u), drop=2.4, colour=(1., .49, .26))

    for key, who, turn in (("farmer", FARMER, .83), ("wife", WIFE, 0.), ("mother", MOTHER, -.83)):
        r.put("BedCloth"+key.title(),lambda key=key:V.backcloth(len(key)+23),
              -3.31*math.sin(turn),3.31*math.cos(turn),turn)
        r.put("BedHood"+key.title(),lambda key=key:V.tester(len(key)+11),
              -3.31*math.sin(turn),3.31*math.cos(turn),turn)
        r.stand(key, "narrow bed", -3.31*math.sin(turn), 3.31*math.cos(turn), turn,
                "bed", "the dry end of the dome, away from the wet boots", must=True, user=who, head="left" if key=="wife" else None)
    for side, key, things in ((-1, "drink", "beaker|bottle"), (1, "remedy", "mortar|herb|bottle")):
        r.stand(key, "saxhleel small table", side*1.47, 3.72, P, "table", "a low table between beds")
        r.goods(key+"-top", "household", "within reach from either pillow", things, on=key)
    r.stand("mat", "rush rug", -.06, 1.61, 0., "dressing", "a dry step out of bed")
    r.stand("red", "woven rug", .30, -1.92, Q, "dressing", "the red rug saved from the first house")
    r.stand("rush", "rush rug", 0., -3.28, 0., "dressing", "take the mud off boots at the door")

    r.put("RushEdging",lambda:V.rim(1.97,1.011),-.06,1.61)
    r.put("RushEdging",None,0.,-3.28)
    r.put("MadderEdging",lambda:V.rim(2.062,1.379),.30,-1.92)
    r.stand("meal", "dunmer square table", -2.16, -1.53, 0., "table", "the four eat here before work")
    for key, side, who, piece in (("her", "front", WIFE, "dunmer chair"), ("his", "right", FARMER, "stool"),
                                  ("old", "left", MOTHER, "dunmer chair"), ("loft", "back", "Saveri", "stool")):
        r.thing(key+"-seat", piece, "seat", "a place for "+who, who, at="meal", side=side)
    r.goods("breakfast", "kitchen", "saltrice porridge and sliced yam for four with a jug of milk",
            "saltrice porridge|saltrice porridge|baked ash yam|milk|beaker|beaker|saltrice flatbread|glazed bowl",
            on="meal", amount="full")
    r.thing("cups","cup rack","dressing","the breakfast cups stay above the porridge shelf",hung="w",along=.49,height=1.83,**{"in":"zone:A"})
    r.stand("bolts","rack of cloth bolts",3.44,-1.83,Q-.53,why="dry cloth and binding behind the sewing bench")
    r.thing("salt-board","narrow wall shelf","dressing","spices and dry salts behind the cook",hung="w",along=.49,height=1.27,**{"in":"zone:A"})
    r.goods("season","kitchen","the stocks used every morning","salt|bowl|beaker|salt",on="salt-board",amount="full")
    r.stand("pantry", "dunmer short shelf", -3.91, .44, -Q, why="bowls on the low shelf for family meals")
    r.goods("pantry-top", "kitchen", "salt, crockery and the last of the flatbread",
            "bowl|salt|glazed pot|saltrice flatbread|crock|ladle", on="pantry", board=1, amount="full")
    r.goods("tableware", "kitchen", "spare bowls and cups for another sitting",
            "bowl|glazed bowl|beaker|glazed pot|crock|beaker|bowl",on="pantry",board=0,amount="full")
    r.stand("sew", "work table", 2.24, -1.77, Q, "table", "fitting armoured collars to the leather", user=WIFE)
    r.goods("mending", "tools", "a leather patch and resin to mend a collar", "leather strips|resin|blade|leather|dye", on="sew",amount="full")
    r.thing("sew-seat", "woven chair", "seat", "the weaver’s place", WIFE, at="sew", side="front")
    r.put("TensionComb",V.warp,4.12,-.52,-Q)
    r.put("WarpingFrame",V.warping_rack,4.12,-.52,-Q)
    r.stand("loom", "loom", 3.68, -.52, Q, why="weaving the cloth between the plates", user=WIFE)
    r.stand("shrine", "dunmer short shelf", 3.75, 1.16, Q+.33, why="the family’s little altar")
    r.goods("garnet", "offerings", "a garnet, flowers and a daily bowl for the first Vandrel",
            "gem garnet flawless|mountain flower red|bowl|beaker|mountain flower purple", on="shrine",board=1,amount="full")
    r.goods("dyework","tools","resins, hide thongs and a spare cutting edge stored below the votives",
            "resin|leather strips|netch leather|dye|blade|dye",on="shrine",board=0,amount="full")
    for key, piece, x, y, why in (
            ("kindling", "short firewood", -3.81, -1.44, "dry wood for the rice pot"),
            ("catch", "deep basket", -2.99, -2.88, "this morning’s catch"),
            ("eggs", "lidded basket", -2.63, -3.21, "eggs kept under a lid"),
            ("fibre", "wicker basket", 2.48, -2.95, "cut rushes to mend the mats"),
            ("wool", "deep basket", 1.73, -3.5, "thread for the loom"),
            ("dyes", "stack of jars", 1.58, -2.89, "red and yellow dyes"),
            ("oil", "murk jar", 2.97, -2.57, "oil for the loom"),
            ("wick", "small lidded basket", 2.86, 1.73, "wicks in a covered basket"),
            ("seed", "small wide basket", -1.6, -3.76, "seed for the lower field")):
        r.stand(key, piece, x, y, math.atan2(x, -y), why=why)
    r.free("way", "bring water from the fields past the pot to the beds on either side")
    r.views = {"breakfast": ((.36, -4.24, 1.49), (-.16, 1.83, 1.33), 15)}


def cure(s):
    r = Room("CuringHouse", "The brine room", s, "works", FAMILY,
             "Green hides come off the scraping table and go straight onto the drying frames.",
             dict(who=FAMILY, before="the rice fields", use="works", open="day", lock="none",
                  gives=[dict(kind="ingredient", what="netch jelly, both cure and poison", new=False, at=["samples"])]),
             ambient=(.38, .341, .286), haze=.013)
    _skin(r, "cure", 3.95, 3.9)
    r.lamp("vat-light", "cage", 0., .43, 4.85, drop=2.3, colour=(1., .59, .31))
    r.lamp("rack-light","bracket",-3.81,.86,1.96,Q,colour=(1.,.54,.23))
    # Splay the feet into three bays, with the shorter middle frame between batches.
    for i, (a, w, h) in enumerate(((.91, 1.55, 2.46), (0., 1.25, 1.83), (-.87, 1.5, 2.35))):
        r.put(f"BrineFrame{i}", lambda w=w, h=h, i=i: M.hide_rack(w, h, 1, seed=21+i, empty=(i==1), wet=(i!=1), curing=(i!=1)),
              -2.91*math.sin(a), 2.91*math.cos(a), a, big=i!=1)
    r.put("BrineFull", lambda: M.vat(.78, .89, .93), -1.48, -1.92)
    r.put("BrineHalf", lambda: M.vat(.74, .98, .73), -1.53, -.04)
    for tag,rad,high,x,y,seed in (("Full",.78,.89,-1.48,-1.92,71),("Half",.74,.98,-1.53,-.04,56)):
        r.put("VatRim"+tag,lambda rad=rad,high=high,seed=seed:V.stave_tops(rad,high,seed),x,y)
        r.put("VatCrust"+tag,lambda rad=rad,high=high,seed=seed:V.crystals(rad,high,seed),x,y,big=True)
        r.put("VatBands"+tag,lambda rad=rad,high=high:V.hoops(rad,high),x,y)
        r.put("VatLifting"+tag,lambda rad=rad,high=high:V.vat_ropes(rad,high),x,y)
        r.put("VatLime"+tag,lambda rad=rad,high=high,seed=seed:V.spill(rad,high,seed),x,y)
    r.stand("salt", "low crockery shelf", -3.57, -.65, -Q, why="dry salt above the wet floor")
    r.goods("pickling", "stores", "a fresh bowl of coarse salt by the ladle", "salt|salt|bowl|ladle|glazed pot|bottle",
            on="salt", board=3, amount="full")
    r.goods("flasks","stores","clean flasks for the measured cure","bottle|bottle|beaker|bottle",on="salt",board=1,amount="full")
    r.stand("scrape", "dunmer short table", 2.04, -1.12, Q, "table", "an edge to soften the skins against")
    r.put("ScrapingFeet",lambda:V.scraping_legs(*TABLE["dunmer short table"]["size"]),2.04,-1.12,-Q)
    r.put("JawThongs",lambda:V.thongs(*TABLE["dunmer short table"]["size"]),2.04,-1.12,-Q)
    r.put("ScrapingJaw",lambda:V.draw_edge(*TABLE["dunmer short table"]["size"]),2.04,-1.12,-Q)
    r.goods("knife", "tools", "a broad knife for scraping and a cured netch hide ready to cut",
            "netch leather|Skyrim.esm:104B40|leather strips|salt|blade|resin", on="scrape", amount="full")
    r.stand("cure", "small table", 1.27, .80, Q, "table", "the mother’s mixing table", user=MOTHER)
    r.goods("samples", "stores", "a dose of netch jelly and bottles for carrying it out to the fields",
            "netch jelly|netch jelly|bottle|mortar|salt", on="cure", amount="full")
    for key, piece, x, y, why in (
            ("brine", "dunmer urn", -.89, 1.72, "the day’s brine in a sealed jar"),
            ("bark", "wide jar", .62, 1.83, "bark liquor to darken the leather"),
            ("offcuts", "deep basket", 1.62, -2.79, "the little scraps fit an archer’s glove"),
            ("straps", "tied sack", 3.23, -1.17, "sorted straps"),
            ("sand", "wide jar", 3.19, -.43, "grit to hone the long blade"),
            ("wax", "murk jar", 3.09, .21, "wax to dress the cut edges"),
            ("lime", "tied sack", -2.69, .63, "lime to scour the staves")):
        r.stand(key, piece, x, y, math.atan2(x, -y), why=why)
    r.hold("pail", "Skyrim.esm:0747FB", -.17, 1.77, .0, .48, "to measure brine for each frame")
    r.hold("rinse", "Skyrim.esm:0747FE", 1.04, -2.66, .0, -.12, "wash the blade before cutting a fresh skin")
    r.free("carry", "two hands on a wet skin between the vats and the frames")
    r.views = {"from the causeway": ((.07, -4.31, 1.75), (0., 2.14, 1.44), 17)}
