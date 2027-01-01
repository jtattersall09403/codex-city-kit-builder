"""python cities/show-stilt-reed/scenes.py     Writes scenes.json: the six scenes for the owner's page, in the show's own metres."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
AT = dict(lake=(400, 200), weir=(0, 0), spike=(200, 0), steps=(0, 200), harbour=(200, 200), gallery=(400, 0))


def o(name, x, y, *r):
    return [round(x+AT[name][0], 2), round(y+AT[name][1], 2), *r]


def scene(name, id, title, peoples, line, radius, rooms, start, hour, views, stands, covers, review=True, names=None):
    V = []
    for v in views:
        if len(v) == 4:
            n, eye, look, lens = v
            V.append(dict(name=n, eye=o(name, *eye), look=o(name, *look), lens=lens))
        else:
            n, room, eye, look, lens = v
            V.append(dict(name=n, room=room, eye=list(eye), look=list(look), lens=lens))
    return dict(id=id, title=title, peoples=peoples, review=review, line=line, centre=o(name, 0, 0), radius=radius, rooms=rooms, start=o(name, *start), hour=hour, water=0., views=V, stands_for=stands, covers=covers, names=names or {})


S = [
    scene("weir", "weir-house", "The weir of the Riverbacks", ["naka-desh"], "A family rears gars in a river-wide fish-maze. Their house stands over its own pool, and two brothers watch the maze from a room on one post.", 32, ["WeirHouse", "PostHouse"], (19.2, -4.2, 2.25, 270), "day",
          [("From the water", (-1.5, -21, 1.6), (-2, 2, 3.4), 24), ("From the east bank", (20.2, -8.4, 3.9), (0, 1, 2.8), 24), ("The cutting deck", (-4.0, -3.0, 3.9), (-9, -4.6, 3.0), 18), ("The fish-maze", (8.8, -4.4, 3.9), (1.4, 3, 2.0), 20), ("From upstream", (-1, 19, 1.6), (-1, 2, 3.4), 24),
           ("In the weir-keepers' house", "WeirHouse", (-1.2, -4.0, 1.7), (.8, 1.8, .8), 16), ("The pool under the floor", "WeirHouse", (-1.7, 3.3, -.45), (.9, -1.6, -2.1), 14), ("In the house on one post", "PostHouse", (-.9, -1.75, 1.7), (.4, 1.4, .8), 14)],
          ["outpost-m14-m89", "outpost-m25-m90", "outpost-m18-m84", "outpost-m20-m77", "umpholo", "delta-ferry", "lujei", "gul-tej", "oju"], ["wattle weir and fish-maze", "low round-backed house", "narrow house on one post", "room with a water floor", "walks, stairs, landing", "racks, traps and nets"], names=dict(WeirHouse="The weir-keepers' house", PostHouse="The house on one post")),
    scene("spike", "bone-post", "The bone post and the ribs", ["hutan-tzel", "naga"], "Two peoples face each other across a channel. The Hutan-Tzel live up on black bone behind a hedge of stakes. A Naga band has moved in under a dead leviathan.", 42, ["HutLow", "HutHigh", "ClayCellar", "SkullRoom"], (-24.5, 22.5, 1.8, 160), "dusk",
          [("Up the channel", (4.0, -21, 1.8), (-9, 3, 4.6), 19), ("The mast and the huts", (-3.2, -9, 1.9), (-18, 2, 6), 20), ("The gate that does not welcome", (-23.5, 24.0, 3.0), (-18, 4, 4.6), 22), ("Under the spine", (24.0, 6.8, 2.3), (24, -8, 2.0), 18), ("The leviathan's skull", (14.5, -17, 1.8), (24, -10, 2.4), 24),
           ("The naheesh's hut", "HutLow", (.0, -1.9, 1.7), (.1, 1.4, .8), 13), ("The guards' hut", "HutHigh", (.0, -1.9, 1.7), (.2, 1.4, .8), 13), ("The clay cellar", "ClayCellar", (.3, -2.2, 1.65), (.0, 1.6, .8), 13), ("In the leviathan's head", "SkullRoom", (-3.0, -.2, 1.65), (.6, .2, .9), 13)],
          ["outpost-m13-m79", "outpost-m15-m73", "outpost-m21-m74", "outpost-m7-m77", "tribal-camp-9-m83", "tribal-camp-m12-m74", "tribal-camp-m9-m70", "tribal-camp-m2-m71", "tribal-camp-m7-m80", "tribal-camp-19-m79", "outpost-m2-m79"], ["storm mast", "bone posts and hide huts", "stakes, totems, willow", "ribs, spine, skull and jaw", "hide shelters, spears and trophies", "clay cellar"],
          names=dict(HutLow="The naheesh's hut", HutHigh="The guards' hut", ClayCellar="The clay cellar", SkullRoom="The leviathan's head")),
    scene("steps", "drowned-steps", "New houses on the old town", ["murkmire-coast", "outlaws"], "People of the Lilmoth coast build upward from the walls of drowned villas. A tavern stands on one and an antiquary lives above it. Squatters have the last villa with a dry floor.", 40, ["StiltHall", "RoseHouse"], (12.6, -9.0, 1.25, 320), "dusk",
          [("From the sea", (3, -25, 1.8), (0, 0, 4.4), 21), ("From the west", (-24, -6, 3.0), (-4, 1, 5.4), 21), ("The square before the tavern", (1.3, -9.1, 5.3), (-2.6, -3.4, 5.5), 17), ("The merchant's deck", (-6.1, -1.0, 7.7), (-10, 5, 8), 17), ("The squatters' villa", (9.3, 6.0, 2.9), (13.2, 9.8, 1.9), 16),
           ("In the tavern", "StiltHall", (-.6, -4.2, 1.7), (.8, 1.8, 1.), 15), ("The wet room under it", "StiltHall", (2.7, 3.9, -2.3), (-1.4, -3.6, -3.2), 15), ("In the antiquary's shop", "RoseHouse", (.95, -2.38, 1.7), (-.45, 1.4, .92), 14), ("The drowned street, from under the water", (-9.0, -18.6, -1.05), (-5.3, -14.6, -1.5), 18), ("The fallen wall", (-12., -22., -1.35), (-9., -16., -2.85), 20)],
          ["lilmoth", "blackrose", "truowa", "yulca", "umpholo", "karketa", "olvani", "nundi", "sal-axan", "naxan", "farm-6-m97", "abandoned-village-m4-m109", "abandoned-village-2-m104"], ["square house, reed and rose plaster", "decks at three heights", "drowned villa and columns", "stair through a floor into a wet room", "cut bridge and tipped deck", "squatters' fence and fire"],
          names=dict(StiltHall="The stilt-hall tavern", RoseHouse="The antiquary's house")),
    scene("harbour", "two-harbours", "Two harbours", ["archon-harbour", "soulrest-coast"], "On one side is Archon: a brick arcade with doors on the quay and more doors under the water. On the other the people of the Topal coast live in half a ship and work under the other half.", 42, ["Vault", "RoofHouse", "HullHouse"], (-29.5, -2.2, 1.25, 90), "dusk",
          [("Between the two harbours", (-1, -20, 3.2), (1, 4, 3.0), 14), ("The arcade", (-1.5, -9, 1.8), (-17, 1, 2.8), 19), ("Along the quay", (-29.5, -3.2, 2.9), (-14, -.6, 2.4), 18), ("The haulers' shore", (8.6, -10.2, 2.6), (22, -3.2, 2.0), 17), ("The smith under the hull", (22.4, 2.6, 2.7), (27.0, 10, 2.2), 18),
           ("In the warehouse", "Vault", (.9, -3.8, 1.7), (-.6, 2.6, .9), 14), ("Under water in the lower store", "Vault", (.9, 3.4, -.80), (-.4, -3.6, -1.35), 14), ("The pilot's house on the roof", "RoofHouse", (-1.75, -2.0, 1.7), (.7, 1.2, .8), 13), ("In half a ship", "HullHouse", (-2.7, .35, 1.7), (1.4, -.1, 1.), 13)],
          ["archon", "soulrest", "mir-xal", "salaxul", "olvani", "estate-16-m108", "yulca"], ["arcade bay with an upper and a lower door", "quay and water stairs", "house on the arcade's roof", "hull as a house and as a roof", "mast, net tent, slip and haul-wheel", "burning peat"],
          names=dict(Vault="A warehouse", RoofHouse="A pilot's house", HullHouse="Half a ship")),
    scene("gallery", "burnt-gallery", "A street of burnt galleries", ["mine-burners"], "A covered street two storeys high, built from the props of mines that its people burned. A smith who splits black glass lives off it.", 36, ["BurntRoom"], (3.2, -12.6, .6, 0), "dusk",
          [("From the water", (2, -26, 1.8), (6, 0, 3.6), 22), ("The yard", (-3, -11, 2.3), (8, -2, 3.4), 18), ("The lower street", (2.3, .2, 2.6), (12, -.2, 2.2), 16), ("The upper street", (11.0, -.6, 5.2), (0, .1, 4.8), 16), ("Over the shaft", (16.5, -14, 2.4), (8, -6, 3), 20), ("In the glass-splitter's room", "BurntRoom", (-.3, 1.5, 1.7), (.3, -1.4, .8), 13)],
          ["jarecai", "kharaxos", "outpost-m15-m112", "outpost-m16-m87", "outpost-m19-m103", "outpost-m11-m102", "outpost-m13-m96", "abandoned-village-m10-m100"], ["gallery bays", "reed panels", "casing with a stair", "headframe and fire basket"], review=False, names=dict(BurntRoom="The glass-splitter's room")),
]
SHOPS = ["SaltHouse","InkHouse","SailHouse","ReedHouse","PearlHouse"]
LAKE = dict(zip(SHOPS+["CraneHouse","AleHouse"],["The salt factor","The copyist","The sailmaker","The herbalist","The pearl buyer","The council winch","The lantern taproom"]))
S.append(scene("lake","lake-table","The town on one floor",["murkmire-coast"],
               "Merchants live above a wood of lamps. Porters carry rice up the front stair and stop at the taproom on the turn.",42,
               list(LAKE),(-2.4,-5.4,.65,0),"day",
               [("From the ferry",(1,-29,2.),(.8,2,6.25),25),
                ("Through the piles",(5.95,-6.8,1.44),(.2,8,2.7),21),
                ("The turning stair",(-2.54,-5.51,2.23),(-2.93,1.18,4.18),17),
                ("The five shops",(-11.84,3.63,7.63),(1.8,7.76,8.52),18),
                ("The hoist from the east",(23.8,-6.6,7.5),(9.6,-.8,7.7),20),
                ("From the back channel",(13.3,23.8,3.6),(-4.2,8.2,6.1),19)]
               +[(LAKE[k],k,(.15,-2.33,1.66),(-.32,1.27,1.18),14) for k in SHOPS]
               +[(LAKE["CraneHouse"],"CraneHouse",(.02,-1.83,1.65),(-.1,.86,1.15),13),
                 (LAKE["AleHouse"],"AleHouse",(3.03,.06,1.65),(-1.32,.12,1.16),16)],
               ["truowa"],["whole trees and fallen timber","braced street","hoist and light well","five tiled fronts","drinking house on the stair"],names=LAKE))

if __name__ == "__main__":
    (HERE/"scenes.json").write_text(json.dumps(dict(kit="stilt-reed", scenes=S), indent=1)+"\n")
    print(len(S), "scenes,", sum(s["review"] for s in S), "for review")
