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
             haze=.009, ambient=(.235, .218, .21))
    radius = 4.
    r.put("DralasCrown", lambda: H.round_room(radius, "duuupuuu", wall=3.4, high=2.65, seed=53), big=True)
    for i in range(8):
        a=(i+.5)*math.pi/4
        b=i*math.pi/4
        t=radius/math.cos(math.pi/8)-.08
        r.put("AncestorCapital",D.capital,t*math.sin(a),-t*math.cos(a),a+math.pi)
        r.put("AncestorFrieze",V.frieze,radius*math.sin(b),-radius*math.cos(b),b+math.pi,3.4)
    r.zone("A", (-radius, -radius, 0.), (radius, radius, 6.05))
    r.door("velothi/founders/in", 0., -radius-.48, 0., math.pi, "up the stair to AshWalk",
           "velothi/founders", kind="inside")
    # The chain enters the solid crown at 3.40 + 2.65 sin(1.45).
    r.lamp("first-star", "star", 0., 0., 6.04, drop=3.2, upright=True, colour=(1., .72, .39))
    r.put("DralasSilk", lambda: M.banner(1.54, 1.83, torn=True, frayed=True), 0., radius, 0., 3.24)
    for side in (-1, 1):
        r.lamp(f"ruby-{side}", "bracket", side*1.17, radius, 3.04, colour=(1., .34, .16), light=False, why="one lamp over the table lights both tablets and silk")

    # One long support for seven tablets. The two youngest names flank the oldest pair.
    r.put("DralasNames", lambda: M.slab(3., .68, .58, "scallop"), 0., 3.29)
    for i, height in enumerate((.64, .96, .79, 1.21, .79, .96, .64)):
        r.put(f"DralasTablet{i}", lambda i=i, h=height: V.tablet(i,h),
              (i-3)*.424, 3.18, 0., .58)

    r.put("DralasTable", V.altar, 0., 0.)
    r.put("CrossingInlay", D.tide_ring, 0., 0.)
    # A second strip of the household silk hangs from pins in the front stone lip.
    r.put("DralasFringe", lambda: M.banner(.85, .625, torn=True, frayed=True, gather=True), 0., -.58, 0., .61)
    for key, x in (("west-cup", -.91), ("east-cup", .91)):
        r.top(key, x, 0., .71, math.pi, (.82, 1.14, .72), "glazed bowl|ash salts|coin|beaker|nightshade|coin",
              "household", "a bowl for each shore, with ash and the fare for the crossing", amount="full")
    r.top("passage", 0., .02, .71, math.pi, (.98, 1.14, .65), "certificate|certificate|gem ruby|ink|pen|wax",
          "household", "two rolls recording passage for the living and the dead", amount="full")

    # Each recess is .98 deep. A seated .952 m urn clears the underside of the upper board by .108 m.
    bequests = (
        ("shipwright", "hammer|chisel|old velothi scrap|wax", "his tools and the last of the ship’s bronze"),
        ("pilot", "chart|horn|beaker|shell", "her horn and the chart of the southern passage"),
        ("scribe", "ink|pen|certificate|beaker|Skyrim.esm:0ED04F", "The Third Era Timeline beside the ink the scribe used to record the years"),
        ("guard", "chitin plate|leather strips|iron dagger|wax", "the guard’s knife and the ties of her armour"),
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
    for (i, stone, offset, depth), (person, gifts, why) in zip(cases, bequests):
        a = i*math.pi/4
        c, t = math.cos(a), math.sin(a)
        x, y = (radius+.184)*t, -(radius+.184)*c
        r.put("DralasSeat"+person.title(),lambda i=i: V.shrine(i),radius*t,-radius*c,a+math.pi)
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
        r.top(person+"-foot", x-side*.49*c, y-side*.49*t, .28, a, (.91, .538, .94),
              "beaker|bowl|nightshade" if i%2 else "beaker|ash salts|apple|bowl", "household",
              "the family’s fresh offering beside the funeral beaker", amount="full")
        r.top(person+"-crown", x, y, 1.46, a, (1.86, .538, .53), gifts, "household", why, amount="full")

    r.stand("plunder", "dunmer box", -2.98, .69, -math.pi/2, "container",
            "the chief has slipped the black ring into his pouch and shut the box on the beakers",
            user="the robbers’ chief", contents="household", lock=1)
    r.stand("tools", "small chest", -3.04, -.52, -math.pi/2, "container",
            "the robbers’ prying irons and a strip of silk to wrap them", user="the robbers", contents="tools")
    r.hold("helm", "Journey to Baan Malur.esp:29D415", -2.31, .38, .06, -.37, "the last of the plunder waits for a wrapping")
    r.free("circuit", "a dry walk around the offering table to all six burials and back to the wet stair")
    r.views = {"the first crossing": ((.06, -3.92, 1.54), (0., 2.9, 1.71), 17)}
