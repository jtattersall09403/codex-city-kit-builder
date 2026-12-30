"""Dralas Tomb. The high sill has kept the water out of the founders' vault."""
import math

from place import M, Room
import vs_hall as H
import vs_mound as D
import vs_dralas as V


def founders(s):
    r = Room("Founders", "The founders of Dralas", s, "temple", "the family of Dralas",
             "Seven names under red silk. The chief has taken the founder’s ring and left the first ship’s papers.",
             dict(who="the robbers’ chief", before="the wet landing in AshWalk", use="temple", open="always",
                  lock="none", gives=[dict(kind="treasure", new=True, at=["plunder"],
                      what="the founder’s black stone ring of magicka, in the chief’s pouch by the plunder")]),
             haze=.009, ambient=(.401, .367, .349))
    radius = 4.
    r.put("DralasCrown", lambda: H.round_room(radius, "duuupuuu", wall=3.4, high=2.65, seed=53), big=True)
    for i in range(8):
        a=(i+.5)*math.pi/4
        b=i*math.pi/4
        t=radius/math.cos(math.pi/8)-.08
        r.put("AncestorCapital",V.capital,t*math.sin(a),-t*math.cos(a),a+math.pi)
        r.put("AncestorFrieze",V.frieze,radius*math.sin(b),-radius*math.cos(b),b+math.pi,3.4)
    r.zone("A", (-radius, -radius, 0.), (radius, radius, 6.05))
    r.door("velothi/founders/in", 0., -radius-.48, 0., math.pi, "up the stair to AshWalk",
           "velothi/founders", kind="inside")
    # The chain enters the solid crown at 3.40 + 2.65 sin(1.45).
    r.put("DralasStar", V.star, 0., 0., 0., 6.04)
    r.fire("first-star", "lantern", (0., 0., 3.04), None, "DralasStar", colour=[1., .74, .49], light_at=[0., 0., 2.45])
    r.put("DralasSilk", V.cloth, 0., radius, 0., 3.24)
    for side in (-1, 1):
        r.lamp(f"ruby-{side}", "bracket", side*1.17, radius, 3.04, colour=(1., .43, .24))
        r.fires[-1]["light_at"]=[side*1.66, radius-.79, 2.31]
        r.fires[-1]["strength"]=.78

    # One long support for seven tablets. The two youngest names flank the oldest pair.
    r.put("DralasNames", lambda: M.slab(3., .68, .58, "scallop"), 0., 3.29)
    for i, height in enumerate((.64, .96, .79, 1.21, .79, .96, .64)):
        r.put(f"DralasTablet{i}", lambda i=i, h=height: V.tablet(i,h),
              (i-3)*.424, 3.18, 0., .58)

    r.put("DralasTable", V.altar, 0., 0.)
    r.put("DralasWaves", V.panels, 0., 0.)
    r.put("CrossingInlay", D.tide_ring, 0., 0.)
    r.put("CrossingTiles", V.crossing_tiles, 0., 0.)
    r.put("DralasApron", V.kneeling_stones, 0., 0.)
    r.put("ProcessionWay", V.ambulatory, 0., 0.)
    # A second strip of the household silk hangs from pins in the front stone lip.
    r.put("DralasFringe", lambda: V.cloth(runner=True), 0., -.58, 0., .61)
    for key, x in (("west-cup", -.91), ("east-cup", .91)):
        r.top(key, x, 0., .71, math.pi, (.82, 1.14, .72), "glazed bowl|ash salts|coin|beaker|nightshade|coin",
              "household", "a bowl for each shore, with ash and the fare for the crossing", amount="full")
    r.top("passage", 0., .02, .71, math.pi, (.98, 1.14, .65), "certificate|certificate|gem ruby|ink|pen|charcoal",
          "household", "two rolls recording passage for the living and the dead", amount="full")

    # Each recess is .98 deep. A seated .952 m urn clears the underside of the upper board by .108 m.
    bequests = (
        ("shipwright", "hammer|chisel|old velothi scrap|charcoal", "his tools and the last of the ship’s bronze"),
        ("pilot", "chart|horn|beaker|shell", "her horn and the chart of the southern passage"),
        ("scribe", "ink|pen|certificate|beaker|Skyrim.esm:0ED04F", "The Third Era Timeline beside the ink the scribe used to record the years"),
        ("guard", "chitin plate|leather strips|iron dagger|charcoal", "the guard’s knife and the ties of her armour"),
        ("healer", "nightshade|glazed pot|ash salts|beaker", "his medicines in a glazed pot"),
        ("child", "doll|shell|tern feathers|apple", "a shell and a doll that came all the way from home"),
    )
    # The two local stone cases are .44 x .69 and .38 x .86. Keep each
    # beside its own beaker, with the smaller ones pulled towards the lip.
    cases = (
        (1, "XanmeerResources.esp:000049", .38, .36),
        (2, None, .51, .55),
        (3, "XanmeerResources.esp:000048", .32, .31),
        (5, None, .55, .41),
        (6, "XanmeerResources.esp:000049", .46, .58),
        (7, "XanmeerResources.esp:000048", .35, .42),
    )
    tributes = {
        1: "glazed pot|nightshade|apple|bowl|shell",
        2: "beaker|glazed bowl|baked ash yam|ash salts|apple",
        3: "ewer|beaker|ink|certificate|shell",
        5: "glazed pot|shell|apple|leather strips|beaker",
        6: "bowl|ash salts|apple|nightshade|beaker",
        7: "glazed bowl|baked ash yam|apple|shell|nightshade",
    }
    for (i, stone, offset, depth), (person, gifts, why) in zip(cases, bequests):
        a = i*math.pi/4
        c, t = math.cos(a), math.sin(a)
        x, y = (radius+.184)*t, -(radius+.184)*c
        r.put("DralasSeat"+person.title(),lambda i=i: V.shrine(i),radius*t,-radius*c,a+math.pi)
        r.put(f"DralasSill{i%2}",lambda i=i: V.sill(i%2),radius*t,-radius*c,a+math.pi)
        side = 1 if i < 4 else -1
        ux = (radius+depth)*t + side*offset*c
        uy = -(radius+depth)*c + side*offset*t
        case = stone[-2:] if stone else None
        r.put("DralasCage"+(case or "Woven"),lambda case=case: V.mount(case),ux,uy,a,.28)
        if stone:
            r.hold(person+"-urn", stone, ux, uy, .28, a, f"the {person}’s ashes in a local stone jar")
        else:
            r.stand(person+"-urn", "woven urn", ux, uy, a,
                    why=f"the {person}’s ashes, tied into a travelling case", z=.28)
        r.top(person+"-foot", x+.09*t-side*.49*c, y-.09*c-side*.49*t, .28, a, (.91, .67, .94),
              tributes[i], "household",
              "the family’s fresh offering beside the funeral beaker", amount="full")
        r.top(person+"-crown", x, y, 1.46, a, (1.86, .538, .53), gifts, "household", why, amount="full")

    r.stand("plunder", "dunmer box", -2.98, .74, -math.pi/2+.16, "container",
            "the chief has slipped the black ring into his pouch and shut the box on the beakers",
            user="the robbers’ chief", contents="household", lock=1)
    r.stand("tools", "small chest", -3.29, -.65, -math.pi/2-.34, "container",
            "the robbers’ prying irons and a strip of silk to wrap them", user="the robbers", contents="tools")
    # The thieves have sorted the fittings on the pavement between the
    # two cases. Each can still be lifted away without touching a case.
    r.put("PackingSilk", V.wrap, -2.92, .046, -.24)
    r.top("sort", -2.92, .046, .009, -.24, (.76,.48,.32),
          "old velothi scrap|leather strips|coin|coin|gem ruby", "household",
          "bronze to melt, leather for packing and the chief’s share of the coin", "the robbers", "full")
    r.hold("helm", "Journey to Baan Malur.esp:29D415", -2.31, .38, .06, -.37, "the last of the plunder waits for a wrapping")
    # The jewels were sewn to the chief's new prize. Coin and one
    # garnet have rolled farther, just clear of the patterned stone.
    spill=(("chain","0877D5",-2.43,-.27,.007,.39),
           ("garnet","063B45",-2.28,-.52,.027,-.18),
           ("pearl","0854FE",-2.51,-.49,.027,-.15),
           ("first-coin","00000F",-2.32,-.15,.007,.17),
           ("second-coin","00000F",-2.34,-.32,.007,.84),
           ("third-coin","00000F",-2.39,-.63,.007,.34),
           ("fourth-coin","00000F",-2.45,-.73,.007,-.61),
           ("fifth-coin","00000F",-2.53,-.67,.007,-.32))
    for key,record,x,y,z,turn in spill:
        r.hold(key,"Skyrim.esm:"+record,x,y,z,turn,
               "the chief ripped the jewelled chain free and dropped his share of the fare")
    r.free("circuit", "a dry walk around the offering table to all six burials and back to the wet stair")
    r.views = {"the first crossing": ((.06, -3.92, 1.54), (0., 2.9, 1.59), 14)}
