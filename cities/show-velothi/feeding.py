"""Virtluush. The family died in the Flu. A Cardruhn apprentice camps by the feeding altar."""
import math

from place import M, Room, S
import vs_set as V
import vs_pit as well


def pit(s):
    apprentice = "the apprentice of House Cardruhn"
    r = Room("FeedingPit", "The feeding pit of Virtluush", s, "temple", apprentice,
             "An empty cage hangs over the last household offerings. The apprentice has made his bed beside them.",
             dict(who=apprentice, before="the inner court of Virtluush", use="temple", open="always",
                  lock="none", gives=[dict(kind="treasure", new=False, at=["case"],
                                            what="the apprentice’s locked case of salvaged offerings")]),
             haze=.012, ambient=(.24, .235, .247))
    radius, depth = 6.15, 6.6
    # A square bounding box has corners outside this shaft. An eye
    # there sees only the backs of the walls and can turn their faces.
    r.inside = lambda x,y: math.hypot(x,y)<radius-.3
    r.put("WebWell", lambda: well.well(radius, depth, 2.25, 58), big=True)
    # One removable saddle per five capstones, centred on the chord.
    for j in range(2,56,5):
        i=-.5+(j+.5)/4
        x,y,_=well.ray(i)*(radius-2.25)*math.cos(well.STEP/8)
        r.put("WellTether",well.tether,x,y,i*well.STEP,depth*min(1.,(13.5-i)/13))
    for j in range(3):
        r.put(f"WellCorbels{j}",lambda j=j:well.brackets(j),big=True)
    for j in range(4):
        r.put(f"PitTread{j}",lambda j=j:well.tread(j))
    r.zone("A", (-7., -7., 0.), (7., 7., depth))
    r.zone("lip", (-7., -7., depth), (7., 7., depth+4.48))
    r.door("velothi/pit/in", 0., -radius-.16, depth, math.pi, "back to the inner court", "velothi/pit")
    y, z = .08, 8.94
    xs = (-1.84, 2.14)
    r.put("FeedingBeam", lambda: well.hoist(radius, y, xs), z=z)
    for j, (drop, height) in enumerate(((2.38, 1.92), (3.56, 1.68))):
        r.put("WinchReturn",well.windlass,xs[j]+.37,y,0,z)
        r.put("CageDoor"+str(j),lambda d=drop,h=height,j=j:well.wicket(d,h,j==1),
              xs[j],y,-1.61-.75*j,z)
        r.put("WinchBearing",well.bearing,xs[j]+.37,y,0,z)
        r.put("CageCollars"+str(j),lambda d=drop,h=height,j=j:well.collars(d,h,j==1),
              xs[j],y,-1.61-.75*j,z)
        r.put("FeedingCage"+str(j), lambda d=drop, h=height, j=j: well.captive(d, h, j == 1),
              xs[j], y, -1.61-.75*j, z,big=True)

    # Two webs gathered to the upper timber, a third spanning the cold throat above them.
    spans = [
        [(-4.8, 3.9, 10.48), (3.7, 4.95, 10.48), (3., y, z+.83), (-2.9, y, z+.83)],
        [(-4.2, y, z+.8), (.94, y, z+.8), (2.3, -5.5, 10.48), (-4.3, -4.3, 10.48)],
        [(-2.8, 2.3, 10.86), (2.7, 2.5, 10.86), (2.2, -3., 10.86), (-3.3, -1.7, 10.86)]]
    for i, outline in enumerate(spans):
        r.put("WellWeb"+str(i), lambda p=outline, i=i: well.gossamer(p,(1.11,.62,.42)[i],114+i))
    r.day("mouth", -.47, 1.67, 9.05, 9.45, 3.25, (.66, .84, 1.))
    for i, gifts in zip(well.NICHES, ("beaker|bowl|coin", "glazed pot|ash salts|shell",
                                      "bowl|gem garnet flawless|coin", "glazed bowl|old velothi scrap",
                                      "beaker|bowl|shell", "glazed bowl|coin|ash salts", "glazed pot|coin")):
        a = i*well.STEP
        vx, vy, _ = well.ray(i)
        h = well.sill(i, depth)
        x, yy = vx*(radius+.41), vy*(radius+.41)
        r.put(f"KeeperLedge{i}",lambda i=i:well.well_lip(i),vx*radius,vy*radius,a+math.pi,h)
        r.put("KeeperRuby",lambda:V.part(M.lamp,"cage",1.2,colours={S.LAMP:(1.,.095,.072)}),
              x,yy,0,h+2.16)
        centre = (x,yy,h+2.16+M.LIGHT["cage"](1.2)[2])
        r.fire(f"ruby-{i}", "lantern", centre, None, "KeeperRuby", light=i==2,
               colour=(1.,.22,.11), **({"why":"the well mouth lights the other niches through silk"} if i!=2 else {}))
        r.top(f"keeper-{i}", x, yy, h, a, (1.04,.70,.58), gifts, "household",
              "the keeper’s payment left beneath the red lamp", amount="some")

    r.put("FeedingAltar", lambda: M.altar(2.12), -.23, 4.89)
    r.top("vow", -.23, 4.42, .98, math.pi, (1.93,.74,.78),
          "glazed bowl|nightshade|ash salts|coin|gem ruby|beaker|glazed pot",
          "offerings", "a cup for the last of the household and a ruby for Mephala", amount="full")
    for i, (x, yy) in enumerate(((-1.98, 3.02), (1.34, 4.23), (4.85, 1.12))):
        r.put("FeedingBrazier", lambda: M.bowl(.36, .87), x, yy)
        r.fire(f"offering-{i}", "brazier", (x, yy, .73), .59, "FeedingBrazier",
               light=i != 1, colour=(1.,.54,.19),
               **({"why": "the western bowl lights both ends of the altar"} if i == 1 else {}))
    r.stand("bed", "sleeping pallet", 3.29, 2.71, -.45, "bed", "a portable pallet carried down the ramp",
            user=apprentice, must=True)
    r.stand("rug", "woven rug", 1.83, 1.97, -.45, "dressing", "red wool to keep bare feet off the stone")
    r.stand("case", "small chest", 2.41, 4.05, math.pi, "container",
            "the apprentice packs the last salvage beneath his pillow", contents="household", lock=1)
    r.stand("writing", "saxhleel small table", 4.48, -1.94, 1.57, "table", "a folding board to record his finds")
    r.goods("list", "household", "his inventory of the keeper lamps", "certificate|ink|pen|beaker", on="writing")
    for name, key, x, yy, why in (
            ("first", "dunmer urn", -2.97, 3.41, "ashes of the first keeper"),
            ("last", "painted urn", -2.48, 1.78, "the last keeper died in the Flu"),
            ("salt", "wide jar", -2.66, 2.69, "a jar of salt to clean the bronze"),
            ("clothes", "tied sack", 3.73, 1.32, "a dry change of robes"),
            ("food", "lidded basket", 4.44, .31, "rice kept sealed from spiders"),
            ("water", "wide jar", 4.95, -.23, "drinking water from the court"),
            ("fuel", "short firewood", 4.26, -3.18, "fuel brought down with the bedding")):
        r.stand(name, key, x, yy, math.atan2(x, -yy), why=why)
    r.free("way", "leave the spiral and the turn below its foot open for the cages")
    r.free("headroom", "clear the heads of the wall recesses for the chain and the swing of the cages", "zone:lip")
    r.views = {
        "past the cages": ((1.43,-4.42,7.99), (-.49,2.48,4.66), 15),
        "from the pallet": ((3.32,-.92,1.61), (-1.64,.06,5.19), 15),
        "the apprentice": ((-1.28,-1.81,1.62), (1.33,3.71,1.15), 18),
        "back to the door": ((-4.84,1.14,2.86), (.31,-4.67,6.05), 16)}
    return r
