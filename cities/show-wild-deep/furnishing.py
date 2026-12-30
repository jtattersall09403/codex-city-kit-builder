"""What stands and lies in each space. Each function gets its Space and adds rows by the kit's sets (kits/wild-deep/households.py) and by hand; the check places them. Not kept with the space: a change here costs seconds."""
import math

import numpy as np

import base  # noqa: F401  (sets the paths)
import households as F
from stock import rand

T = F.SETS["things"]


def ids(*names):
    return [T[n] for n in names]


def put(s, z, *rows):
    """Pieces on spots of the builder's: (id, piece, role, x, y, turn, long, deep, why, more)."""
    for i, piece, role, x, y, turn, w, d, why, *more in rows:
        s.reserve(i+"-at", dict(bed="berth", container="chest", store="store", seat="seat", table="table", station="station").get(role, "floor"), (x, y, z), turn, (w, d, 1.))
        s.thing(i, piece, role, dict(fills=i+"-at"), why, **(more[0] if more else {}))


def over(s, *rows):
    """Held things tied up overhead: (id, piece, over what, (where in shares), foot, why)."""
    for i, piece, what, where, foot, why in rows:
        s.thing(i, piece, "dressing", dict(over=what, where=list(where), foot=foot), why)


def GlassHome(s):
    k = "the knapper"
    s.goods("shelf-jars", dict(on="shelf-1"), "stores", ids("crock", "crock-small", "bottle", "salt"), "oil, resin and salt in jars", owner=k)
    s.goods("shelf-high", dict(on="shelf-2"), "household", ids("bottle", "turtle doll", "bone flute"), "a flute and what the child made", "few", k)
    s.goods("shelf-glass", dict(on="shelf-3"), "tools", ids("obsidian", "glass ingot", "chisel", "leather strips"), "raw glass sorted by its colour", owner=k)
    s.goods("shelf-top", dict(on="shelf-4"), "kitchen", ids("bowl", "cup", "gourd", "crock-small"), "bowls, cups and gourds", owner=k)
    over(s, ("herbs-1", "broad-leaved herb bunch", "board", (.2, .5), 1.95, "leaves for tea"), ("herbs-2", "seed-head bunch", "board", (.9, .3), 1.45, "seed heads, for the smell"), ("net", "hanging basket", "jars", (.5, .4), 1.05, "roots out of the mice's reach"))
    for i, piece, role, why, more in (
            ("bench", "narrow workbench", "table", "blades are finished here, a step from the coals", dict(user=k, must=True)), ("jar", "tall jar", "store", "water to cool the glass", {}), ("sack", "tied sack", "store", "rice", {}), ("jars", "stack of jars", "store", "lamp oil and resin", {}),
            ("board", "small table", "table", "eaten at in turns", dict(user=k, must=True)), ("mat", "rush rug", "dressing", "hot shards are swept off it each evening", {}), ("bed-a", "sleeping pallet", "bed", "over the hearth, where the floor is warm", dict(user=k, must=True)),
            ("bed-b", "sleeping pallet", "bed", "by the wall that takes the last of the sun", dict(user="the knapper's mate", must=True)), ("chest", "small chest", "container", "between the beds: clothes, coins and one good blade", dict(owner=k, contents="household", lock=1)),
            ("basket", "small lidded basket", "container", "a child's things", dict(owner=k, contents="household", lock=0)), ("rug", "small rug", "dressing", "dyed with rust", {}), ("up-jar", "wide jar", "store", "washing water", {}), ("up-crate", "low shelf" if False else "small table", "table", "blades wrapped in reed for the next boat", {}),
            ("coil", "rope coil", "store", "for the hides on the roof", {})):
        s.thing(i, piece, role, dict(fills=i+"-at"), why, **more)
    s.thing("seat", "stool", "seat", dict(at="bench", side="front"), "she sits to it all day", user=k)
    s.thing("board-a", "stool", "seat", dict(at="board", side="front"), "a place at the table", user="the knapper's mate")
    s.goods("blades", dict(on="bench"), "for sale", ids("dagger", "knife", "obsidian", "glass ingot", "chisel", "leather strips"), "a dagger, a knife and raw glass set out in the order they were struck", owner=k)
    s.goods("hot-glass", dict(on="hearth"), "tools", ids("tongs", "obsidian"), "tongs and a lump of glass left to heat", "few", k)
    s.goods("meal", dict(on="board"), "kitchen", ids("bowl", "bread", "cup", "snail meat", "bog brew"), "bread, snails and a cup", owner=k)
    s.goods("small", dict(on="up-crate"), "household", ids("lantern", "turtle doll", "book"), "a lantern and a child's turtle", "few", k)
    s.free("a-n", "zone:A", "the ladder and the way to it", "n")
    s.free("a-e", "zone:A", "the way in, and the glass itself, which is the thing to look at", "e")
    s.free("a-w", "zone:A", "the hearth is built there", "w")
    s.free("a-s", "zone:A", "bare glass over the table", "s")
    for w in "nesw":
        s.free("b-"+w, "zone:B", "bare glass: the light comes through it in the evening, and hides hang from the roof", w)
    s.extra["fixed"] = {"ARGWilHideTrunkIn": "it is the door: a hide laced to the pole over the way in"}
    s.gives = [dict(kind="trader", what="blades of black glass, sharper than steel", at=["bench"]), dict(kind="treasure", what="the chest between the beds", at=["chest"])]


def GalleryHall(s):
    s.extra["fixed"] = {"ARGWilHideHall": "it is the door: a hide laced to the lintel"}
    s.thing("table-1", "long table", "table", dict(against="n", **{"in": "zone:A"}, along=.68), "a boiler door for a top: the yard eats here", user="the yard", must=True)
    s.thing("table-1-seat", "bench", "seat", dict(at="table-1", side="front"), "the yard's bench", user="the yard")
    s.goods("meal-1", dict(on="table-1"), "kitchen", ids("bread", "bowl", "cup", "crocodile meat", "bog brew", "saltrice flatbread", "knife"), "supper for six, half eaten", owner="the yard")
    s.thing("mend", "work table", "table", dict(against="s", **{"in": "zone:A"}, along=.385), "under the open bay, where the light is", user="the smith", must=True)
    s.thing("mend-seat", "stool", "seat", dict(at="mend", side="front"), "the smith mends harness here when it rains", user="the smith")
    s.goods("mend-top", dict(on="mend"), "tools", ids("hammer", "nails", "hinge", "leather strips", "bog iron"), "a hinge in two halves, nails and a hammer", owner="the smith")
    s.thing("stores", "low shelf", "shelf" if False else "store", dict(against="n", **{"in": "zone:A"}, along=.14), "what is shared", user="the yard")
    s.goods("stores-top", dict(on="stores"), "stores", ids("crock", "crock-small", "gourd", "salt", "root", "charcoal"), "salt, roots and oil for anybody", owner="the yard")
    s.goods("sacks", dict(against="s", **{"in": "zone:A"}, along=.80), "stores", ids("crock", "root", "gourd", "charcoal"), "sacks of rice and of coal", owner="the yard", wide=1.0)
    s.goods("fuel", dict(against="s", **{"in": "zone:A"}, along=.92), "fuel", ids("charcoal"), "charcoal by the kiln", owner="the yard", wide=.6)
    s.reserve("settle-at", "seat", (10.0, -2.05, 0), 0., (2.4, .8, .6))
    s.reserve("rug-2-at", "floor", (5.4, -1.15, 0), .04, (2.05, 1.05, .1))
    s.reserve("t1", "table", (10.4, 2.05, 0), math.pi, (2.6, .9, .9))
    put(s, 0., ("jar", "tall jar", "store", 1.15, 2.1, math.pi, .6, .6, "water, by the door"), ("wood", "firewood", "store", 11.4, 2.05, math.pi, 1.1, .5, "old props, sawn"), ("basket", "wicker basket", "store", 13.0, 2.0, math.pi, .9, .8, "reed cut for the walls"), ("lamp", "lamp stand", "light", 11.7, -2.1, 0., .4, .4, "for the old ones' eyes"))
    s.thing("settle", "bench", "seat", dict(fills="settle-at"), "the old ones sit here, close to the fire", user="the elders")
    s.thing("chest", "household chest", "container", dict(against="n", **{"in": "zone:A"}, along=.40), "the yard's coin for tools, under the irons where all can see it", owner="the yard", contents="stock", lock=2)
    s.thing("rug", "rush rug", "dressing", dict(at="settle", side="front", gap=.3), "for whoever tells the story")
    s.thing("rug-2", "rush rug", "dressing", dict(fills="rug-2-at"), "under the shelves, where jars are filled and spilled")
    s.thing("shelf-s", "rough open shelf", "store", dict(against="s", **{"in": "zone:A"}, along=.57), "gourds, roots and salt, open to all", user="the yard")
    s.goods("shelf-s-top", dict(on="shelf-s"), "stores", ids("gourd", "root", "crock-small", "salt", "crock", "gourd"), "gourds and roots, jars of salt", "plenty", "the yard")
    s.thing("ropes", "rope coils on a rail", "dressing", dict(hung="s", **{"in": "zone:A"}, along=.31, height=1.95), "winding rope from the shaft, still good")
    s.thing("snares", "net and snare rail", "dressing", dict(hung="n", **{"in": "zone:A"}, along=.10, height=1.75), "snares and nets for the marsh")
    over(s, *[(f"bunch-{i}", k, w, (a, b), f, y) for i, (k, w, a, b, f, y) in enumerate((("broad-leaved herb bunch", "shelf-s", .2, .5, 1.95, "leaves drying in the smoke"), ("long-stemmed herb bunch", "shelf-s", .55, .4, 1.95, "sedge for plaiting"), ("seed-head bunch", "shelf-s", .85, .5, 1.95, "seed heads for the pot"), ("hanging fish", "stores", .5, .5, 1.70, "marsh fish in the smoke"), ("seed-head bunch", "mend", .1, .3, 1.80, "against flies"), ("hanging basket", "wood", .5, .5, 1.75, "eggs, out of reach")))])
    s.goods("pegs", dict(hung="w", **{"in": "zone:A"}, along=.14, height=1.7), "clothes", ids("cloak", "clothes", "leather", "boots-high"), "wet cloaks", owner="the yard", wide=1.0)
    s.free("walls-n", "zone:A", "reed between burnt sets, the open bay and the wall of irons", "n")
    s.free("walls-s", "zone:A", "two open bays: the evening is what hangs there", "s")
    s.free("walls-w", "zone:A", "the hide door", "w")
    s.free("walls-e", "zone:A", "the kiln", "e")
    s.free("middle", "zone:A", "the gallery's old track way stays open from the door to the kiln")
    s.gives = [dict(kind="treasure", what="the yard's chest under the irons", at=["chest"]), dict(kind="knowledge", what="which mines were burnt, and what still lies in them", at=["settle"])]


def FireGalleries(s):
    F.lay(s, "mine-burners", "camp", "camp", "salt", who="the salt-gatherers", bed_a="bed-a", bed_b="bed-b", box="box", chest="chest")
    s.made("shrine", "a table of sleepers and boiler plate for the fire dish, 2.3 by .95 m; the held offering stands are carved stone and new wood", "table", dict(fills="shrine-top"), "every guest of the yard has pressed clay on its edge", fixed="part of the building")
    s.goods("offerings", dict(on="shrine-top"), "offerings", ids("garland", "bog iron", "candle", "skull", "resin", "torch"), "iron from the first mine, a wreath, somebody's skull", owner="the yard")
    more(s, ("sack-1", "tied sack", "store", "salt, boiled and dried"), ("sack-2", "tied sack", "store", "salt for the landing"), ("salt-1", "deep basket", "store", "yellow salts, against fire"), ("salt-2", "flat basket", "store", "green salts, not yet sorted"), ("salt-3", "wide basket", "store", "violet salts"), ("crate-f", "small crate", "store", "empty flasks in straw"), ("coal", "short firewood", "store", "props that the fire missed"), ("roll", "sleeping pallet", "bed", "the third of them watches", dict(user="the salt-gatherers")))
    s.goods("salts", dict(on="salt-stone"), "offerings", F.things("mine-burners", "salts", 5, "gallery"), "coloured salts picked and left to dry", owner="the salt-gatherers")
    s.gives = [dict(kind="treasure", what="the salt-gatherers' chest", at=["chest"]), dict(kind="take", what="coloured salts in the last gallery, one against fire, one against frost, one against shock", at=["salt-stone"])]
    s.free("rest", "zone:C", "a cave: rock, fire and what people carried in")


def BurnerYard(s):
    F.lay(s, "mine-burners", "smithy", "smithy", "yard", who="the smith", anvil="anvil", wheel="wheel", top="slab")
    s.thing("rack", "hide frame", "store", dict(fills="hides"), "crocodile hides for the doors", user="the tanner")
    s.thing("bench", "short street bench", "seat", dict(fills="bench"), "for the evening, facing the fire", user="the yard")
    s.thing("jars", "stack of jars", "store", dict(fills="jars"), "water from the river, carried up each morning")
    s.thing("wood", "firewood", "store", dict(fills="wood"), "old props sawn for the kiln, which burns coal and does not care")
    s.thing("sale", "work table", "table", dict(fills="sale"), "the knapper's stall: a hatch on two trestles", user="the knapper")
    s.goods("sale-top", dict(on="sale"), "for sale", F.things("mine-burners", "black-glass", 5, "stall"), "arrows, knives and raw glass for whoever comes up from the landing", owner="the knapper")
    more(s, ("bench-2", "short street bench", "seat", "facing the other, with the fire between", dict(user="the yard")), ("barrel", "store barrel", "store", "rain off the gallery's roof"), ("crates", "stack of crates", "store", "blades and ingots for the boat"), ("sacks", "tied sack", "store", "coal from the hill"), ("line", "clothes line with washing", "store", "it dries in an hour over warm ground"), ("basket", "wicker basket", "store", "reed for the walls"), ("urn", "tall jar", "store", "wet clay, for guests' hands"))
    s.goods("supper", dict(on="pot-stone"), "kitchen", ids("bowl", "ladle", "metal pot", "bread", "gourd"), "supper is cooked at the ever-fire: a pot, bowls, bread", owner="the yard")
    s.goods("mouth", dict(on="shrine-stone"), "offerings", F.things("mine-burners", "offerings", 5, "mouth"), "iron, a candle and a wreath at the old mouth", owner="the yard")
    s.gives = [dict(kind="station", what="an anvil and a grindstone", at=["smithy-anvil"]), dict(kind="trader", what="black glass blades", at=["sale"])]


def more(s, *rows):
    for spot, piece, role, why, *k in rows:
        s.thing(spot+"-more", piece, role, dict(fills=spot), why, **(k[0] if k else {}))


def ClamHouse(s):
    k = "the pilot-elder"
    put(s, 0., ("desk", "work table", "table", 1.2, -4.55, .32, 1.5, .9, "by the panes, where the sea can be seen from the seat", dict(user=k, must=True)), ("board", "small table", "table", 2.15, -.95, math.pi/2, 1., .9, "for one, or for two who sit close", dict(user=k, must=True)),
        ("net", "net basket", "store", -2.35, -3.7, 1., .6, .6, "she still mends for the divers"), ("coil", "rope coil", "store", -2.0, -4.5, 0., .5, .5, "a line for the ladder"), ("mat", "rush rug", "dressing", -.5, -4.0, .1, 2., 1.05, "wet feet stop here"), ("jar", "tall jar", "store", -2.35, -2.3, -1.4, .6, .6, "sweet water from over the fall"),
        ("bed", "sleeping pallet", "bed", 1.35, 2.55, math.pi/2, 2.1, .95, "in the rock, where the fall is only a hum", dict(user=k, must=True)), ("rug", "small rug", "dressing", .45, 2.4, 0., 1., 2.2, "woven of kelp cord"), ("chest", "household chest", "container", -1.55, .95, -math.pi/2, 1.2, .7, "clothes, the boat's coin and a tome of her own", dict(owner=k, contents="household", lock=2)),
        ("basket", "small lidded basket", "container", 1.7, 1.1, 2., .6, .6, "needles, pearls to be drilled", dict(owner=k, contents="household", lock=0)), ("jars", "stack of jars", "store", 1.95, .6, math.pi/2, 1., .4, "potions for divers, stoppered with wax"), ("lamp", "lamp stand", "light", .75, 4.3, math.pi, .4, .4, "by the ledge, for reading shells"),
        ("crate", "crate", "store", .9, -.4, .3, .7, .5, "off the last wreck"), ("stool", "stool", "seat", -.95, -1.1, math.pi/2, .5, .5, "before the hearth", dict(user=k)), ("mug", "murk jar", "store", -.2, 3.9, 0., .5, .5, "lamp oil"), ("fish", "fish basket", "store", -.95, 2.8, -1., .9, .9, "salt fish"))
    s.thing("desk-seat", "stool", "seat", dict(at="desk", side="front"), "whoever is learning the shoals sits here", user="a pilot's pupil")
    s.thing("board-a", "stool", "seat", dict(at="board", side="front"), "she eats looking at the great chart", user=k)
    s.goods("desk-top", dict(on="desk"), "papers", ids("chart", "chart-sea", "charcoal", "shell", "ink"), "two charts, a shell and a stick of charcoal", owner=k)
    s.goods("plank-jars", dict(on="plank-1"), "stores", ids("bottle", "crock-small", "brandy", "salt"), "bottles, wax and salt", owner=k)
    s.goods("plank-high", dict(on="plank-2"), "household", ids("shell", "small turtle shell", "shell dish"), "shells still to be scratched", "few", k)
    s.goods("plank-cups", dict(on="plank-3"), "kitchen", ids("shell bowl", "shell cup", "bottle", "gourd"), "bowls and cups of shell", owner=k)
    s.goods("ledge-top", dict(on="ledge"), "household", ids("turtle doll", "small turtle shell", "bone flute", "candle", "shell dish"), "what her mother left: a flute, a turtle and a candle to them", owner=k)
    s.goods("meal", dict(on="board"), "kitchen", ids("shell bowl", "clam meat", "shell cup", "snapper cooked", "brandy"), "clams, a fish and a mouthful of brandy", owner=k)
    put(s, 0., ("pail", "wicker basket", "store", -1.6, -3.1, .4, .9, .8, "kelp for the pot"), ("spool", "small crate", "store", 1.9, -2.15, 1.4, .6, .5, "wax and stoppers"), ("mat-2", "hanging basket", "store", 99, 99, 0., .6, .6, "") if False else ("tub", "small firewood stack", "store", -1.3, 1.85, 1.6, .9, .6, "driftwood, dry"), ("lid", "deep basket", "store", -.1, -1.9, .4, .6, .6, "shells still to be scratched"))
    for z, w, y in (("A", "n", "it is open to the rock behind"), ("A", "s", "the door and the panes"), ("A", "e", "the great chart shell"), ("A", "w", "the hearth"), ("B", "n", "the ledge cut in the rock"), ("B", "e", "bare rock over the bed"), ("B", "s", "open to the front"), ("B", "w", "her kin's shells hang before it")):
        s.free(f"{z}-{w}", "zone:"+z, y, w)
    s.gives = [dict(kind="trader", what="a tome of Waterbreathing, potions and scrolls for swimmers", at=["desk"]), dict(kind="treasure", what="the chest in the rock", at=["chest"])]


def SternCabin(s):
    A, k = {"in": "zone:A"}, "the landlady"
    put(s, 0., ("barrel", "stack of small casks", "store", 1.60, -.62, math.pi, 1.24, .5, "kelp beer"), ("bunk-1", "sleeping pallet", "bed", -1.45, -2.5, -math.pi/2, 2.1, .95, "the captain's side", dict(user="a guest", must=True)), ("chest", "small chest", "container", -1.35, -4.05, -math.pi/2, .9, .6, "for whoever pays for the night", dict(owner="free", contents="household", lock=0)),
        ("bunk-2", "sleeping pallet", "bed", -1.0, -5.95, -math.pi/2+.05, 2.1, .95, "the mate's side", dict(user="a guest", must=True)), ("jar", "tall jar", "store", -1.7, -.75, 2.6, .6, .6, "sweet water"), ("crate", "crate", "store", 1.8, -1.5, math.pi/2, .7, .5, "stew-roots and dried kelp"), ("till", "household chest", "container", 1.45, -3.7, math.pi/2, 1.2, .7, "the lodging's coin, chained to a rib", dict(owner=k, contents="stock", lock=3)),
        ("board", "small table", "table", 1.05, -5.4, math.pi/2, 1., .9, "by the windows, under the lamp", dict(user="a guest", must=True)), ("rug", "small rug", "dressing", .15, -3.3, 0., 1., 2.2, "sailcloth plaited with rope"), ("net", "net basket", "store", 1.0, -7.3, .4, .6, .6, "somebody's, left for a debt"), ("coil", "rope coil", "store", -.75, -7.2, 0., .5, .5, "in case the cabin has to be lowered"))
    s.thing("board-a", "stool", "seat", dict(at="board", side="left"), "a place at the table", user="a guest")
    s.thing("board-b", "stool", "seat", dict(at="board", side="right"), "a place at the table, facing the other: talk is with the hands", user=k)
    s.goods("meal", dict(on="board"), "kitchen", ids("shell bowl", "fish soup", "shell cup", "ale", "clam meat"), "two bowls of stew and a beer", owner=k)
    s.goods("sill", dict(on="seat"), "household", ids("bottle", "shell", "lantern", "book", "cushion"), "an empty bottle, a shell and a book left by a guest", owner=k)
    for w, y in (("n", "the door"), ("s", "the four windows and the seat under them"), ("e", "a ship's side: ribs and planks are its dressing"), ("w", "a ship's side, the bunks along it")):
        s.free("wall-"+w, "zone:A", y, w)
    s.gives = [dict(kind="bed", what="a bunk for the night", at=["bunk-1"]), dict(kind="treasure", what="the landlady's chest", at=["till"])]


def EarCave(s):
    s.made("bowl", "a clam's half on a post of driftwood, .86 m, for oil and wicks; the held offering stands are new carved wood", "table", dict(fills="bowl-top"), "a wick is lit for each of the newly dead", fixed="its post is let into the rock")
    s.goods("offer", dict(on="bowl-stone"), "offerings", F.things("spray-folk", "offerings", 5, "ear"), "shells, a coin and the candle ends of a hundred evenings", owner="the village")
    s.goods("pilots", dict(on="pilot-stone"), "papers", ids("charcoal", "chart-sea", "shell", "knife"), "what the charts are scratched with", owner="the pilots")
    s.goods("case", dict(on="case-stone"), "household", ids("coin", "sapphire", "brandy", "letter"), "a dead pilot's things, never fetched", "few", "nobody")
    s.gives = [dict(kind="knowledge", what="the charts of the shoals, which put wrecks on the reader's map", at=["pilot-stone"]), dict(kind="treasure", what="the dead pilot's things", at=["case-stone"])]
    s.free("rest", "zone:A", "a cave kept by a people: the shells are its furniture")


def FallStacks(s):
    F.lay(s, "spray-folk", "catch", "catch", "landing", who="the divers", net="net", frame="frame", top="slab")
    s.thing("ropes", "rope coil", "store", dict(fills="ropes"), "for the capstan")
    s.thing("bench", "short street bench", "seat", dict(fills="bench"), "round the fire, facing one another, so that hands can be read", user="the village")
    s.thing("barrel", "store barrel", "container", dict(fills="barrel"), "salt fish for the winter", owner="the village", contents="stock", lock=0)
    s.thing("crates", "stack of crates", "store", dict(fills="crates"), "off the last wreck, not yet shared out")
    s.goods("salvage", dict(on="salvage-stone"), "for sale", F.things("spray-folk", "salvage", 5, "landing"), "lanterns, a bottle and a pot: the diver sells what she found", owner="the divers")
    more(s, ("bench-2", "short street bench", "seat", "facing the other across the fire", dict(user="the village")), ("jars", "stack of jars", "store", "oil for the lamps on the walks"), ("coil-2", "rope coil", "store", "the boat's line"), ("net-2", "net basket", "store", "to be mended"), ("fish-2", "fish basket", "store", "the last of the morning"))
    s.goods("supper", dict(on="pot-stone"), "kitchen", ids("metal pot", "shell bowl", "ladle", "clam meat", "shell dish"), "a pot of clams that everybody eats from", owner="the village")
    s.gives = [dict(kind="trader", what="pearls and salvage", at=["salvage-stone"]), dict(kind="travel", what="the pilots' boat", at=["jetty"])]


def FeatherRock(s):
    F.lay(s, "sarpa", "hearth", "head", "head", who="the band", mat="mat", top="meal-stone")
    F.lay(s, "sarpa", "hoard", "raid", "head", who="the band", spot="hoard", top="hoard-stone", basket_role="container")
    s.thing("bed-1", "sleeping pallet", "bed", dict(fills="bed-1"), "under the fly: the one who watches the road", user="the watcher")
    s.thing("frame", "hide frame", "store", dict(fills="hides"), "hackwing hide, scraped and stretched")
    s.goods("war", dict(on="war-stone"), "tools", F.things("sarpa", "war", 5, "head"), "an axe, straps and a drum for the signal", owner="the band")
    more(s, ("jar", "tall jar", "store", "water, carried up the rock"), ("wood", "firewood", "store", "broken branches"), ("bed-2", "sleeping pallet", "bed", "the watcher's relief", dict(user="the second watcher")), ("basket-3", "small lidded basket", "store", "feathers sorted by length"))
    s.gives = [dict(kind="treasure", what="what the band took from the road", at=["raid-basket"])]


def NestShaft(s):
    for i in range(4):
        s.made(f"nest-{i+1}", "a hackwing's nest of sticks, 1.7 to 2.7 m; the held nests are straw and lie flat", "dressing", dict(fills=f"nest-top-{i+1}"), "stolen things lie in it", fixed="woven into the rock")
        s.goods(f"nest-{i+1}-loot", dict(on=f"nest-top-{i+1}"), "household" if i % 2 else "offerings", F.things("sarpa", "nestloot", 4, i), ("silver and a strip of red cloth", "eggs and a candle", "a ring's stone among feathers", "a coin and a blue stone")[i], "few", "nobody")
    s.goods("lost", dict(on="foot-stone"), "household", F.things("sarpa", "lost", 4, "shaft"), "what fell from the nests", "few", "nobody")
    s.gives = [dict(kind="treasure", what="silver, cloth and stones in the nests", at=["nest-top-1"]), dict(kind="take", what="shed hackwing hide on the lower ledge", at=["foot-stone"])]
    s.free("rest", "foot-stone", "a shaft of rock and birds")


def RoostHouse(s):
    s.extra["fixed"] = {"ARGWilRoostHatchIn": "it is the way out: a flap of hide laced to the ring", "ARGWilKeptWings": "sewn to the poles in their order"}
    F.lay(s, "sarpa", "hearth", "hearth", "roost", who="the band's eldest", mat="mat", top="meal-top")
    F.lay(s, "sarpa", "hoard", "hoard", "roost", who="the band's eldest", spot="hoard", top="hoard-top", basket_role="container")
    F.lay(s, "sarpa", "kept", "kept", "roost", who="the band's eldest", top="kept-top")
    s.thing("rug", "small rug", "dressing", dict(fills="rug"), "off a merchant's cart")
    s.thing("nest-bed", "sleeping pallet", "bed", dict(fills="nest-bed"), "for the young one, who still falls out of a hammock", user="the eldest's grandchild", must=True)
    s.thing("basket-2", "small lidded basket", "container", dict(fills="basket-2"), "needles, sinew and good feathers for the great wings", owner="the band's eldest", contents="household", lock=0)
    s.thing("jar-2", "wide jar", "store", dict(fills="jar-2"), "honeyed gourds")
    s.thing("coil", "rope coil", "store", dict(fills="coil"), "for the ladder down the rock")
    s.thing("jar", "murk jar", "store", dict(fills="jar"), "rain off the hides")
    s.goods("keep", dict(on="keep-top"), "household", F.things("sarpa", "keepsakes", 5, "roost"), "a claw, a flute and teeth on a string", owner="the band's eldest")
    for w in "nesw":
        s.free("wall-"+w, "zone:A", "it is a nest: woven sticks and lit hide, with the kept wings on the north-east", w)
    s.free("pole", "zone:A", "the middle stays clear for whoever comes down the pole")
    s.gives = [dict(kind="treasure", what="the raiders' basket", at=["hoard-basket"])]


def UnderJungle(s):
    s.made("roots", "roots that hang to the floor in bundles, 7 to 14 m; the held roots are a Hist's and stay with Hists", "dressing", dict(fills="bank-top"), "the way the jungle came down", fixed="grown into the rock")
    s.goods("growth-1", dict(on="bank-top"), "offerings", F.things("sarpa", "cave", 5, "bank"), "mushrooms and pods for whoever gathers them", owner="nobody")
    s.goods("growth-2", dict(on="ledge-top"), "offerings", F.things("sarpa", "cave", 4, "ledge"), "more, where the light is less", "few", "nobody")
    s.goods("den", dict(on="den-top"), "household", F.things("sarpa", "snake", 5, "den"), "what is left of a hunter", "few", "nobody")
    s.goods("cache", dict(on="cache-top"), "household", ids("lantern", "bread", "coin", "letter", "torch"), "a gatherer's bundle on the south ledge, dry and never fetched", "few", "nobody")
    s.gives = [dict(kind="treasure", what="the gatherer's bundle and the hunter in the den", at=["cache-top", "den-top"]), dict(kind="take", what="fungus and moss an alchemist wants", at=["bank-top"])]
    s.free("rest", "bank-top", "a jungle under the ground: rock, water, root and leaf")


def LimeGallery(s):
    s.made("dead", "nine people crusted in lime, in three thicknesses; no held body is covered in stone", "dressing", dict(fills="dead-top"), "hunters, a boatman and shapes nobody could name", fixed="grown to the floor")
    s.goods("fallen", dict(on="dead-top"), "household", ids("coin", "knife", "boot", "garnet"), "fallen from the dead", "few", "nobody")
    s.gives = [dict(kind="treasure", what="rings, coins and a knife fallen from the dead", at=["dead-top"])]
    s.free("rest", "dead-top", "a gallery that a spring made")


def StormPool(s):
    s.made("eggs", "eggs of the wamasu, .9 to 1.3 m, alive or dark; the held Argonian eggs are .45 m", "dressing", dict(fills="shelf-top"), "they light the cave", fixed="set in the silt")
    s.goods("hunter", dict(on="shelf-top"), "household", F.things("sarpa", "eggs", 5, "shelf"), "the last hunter's things, and scale the beasts have shed", "few", "nobody")
    s.goods("shed", dict(on="shore-top"), "offerings", ids("wamasu scales", "great wamasu scales", "bone meal"), "scale in the shallows", "few", "nobody")
    s.gives = [dict(kind="take", what="wamasu scale for armour that resists shock", at=["shore-top", "shelf-top"])]
    s.free("rest", "shelf-top", "a beasts' cave")


def JungleMouth(s):
    s.made("totem", "a rune totem of charred timber split from top to foot, 5 m; the held totems are whole and carved for other peoples", "dressing", dict(fills="totem-top"), "it turned beasts away until the storm split it", fixed="its foot is in the bank")
    s.goods("post", dict(on="totem-top"), "offerings", ids("skull", "garland", "claw", "candle"), "what the hunters laid at its foot", "few", "nobody")
    s.goods("dell", dict(on="dell-top"), "offerings", F.things("sarpa", "cave", 5, "dell"), "fungus in the shade of the roots", owner="nobody")
    s.gives = [dict(kind="take", what="mushrooms and moss", at=["dell-top"])]


# built or natural tops that loose things lie on, and level spots for furniture: name, role, x, y, a height to look down from, turn, size, built
SPOTS = dict(
    GlassHome=[("bench-at", "table", -1.55, 1.55, None, 2.36, (1.2, .7, 1.), 0), ("jar-at", "store", -2.55, .55, None, 1.4, (.6, .6, 1.1), 0), ("sack-at", "store", 1.75, 1.95, None, -2.4, (.6, .5, .7), 0), ("jars-at", "store", 2.35, 1.05, None, 2., (1., .4, .8), 0), ("board-at", "table", -.35, -2.35, None, 0., (1., .9, .9), 0),
               ("mat-at", "floor", .1, .25, None, .2, (2., 1.05, .1), 0), ("coil-at", "store", 1.65, -2.05, None, 0, (.5, .5, .2), 0), ("bed-a-at", "berth", 1.95, -.95, "up", math.pi/2+.12, (2.1, .95, 1.), 0), ("bed-b-at", "berth", -2.05, -.75, "up", -math.pi/2-.1, (2.1, .95, 1.), 0), ("chest-at", "chest", -.15, -2.65, "up", 0., (.9, .6, .8), 0),
               ("basket-at", "store", 1.05, -2.45, "up", .3, (.6, .6, .6), 0), ("rug-at", "floor", -.1, -.9, "up", 0., (1., 2.2, .1), 0), ("up-jar-at", "store", -1.95, 1.05, "up", -2., (.6, .6, .8), 0), ("up-crate-at", "table", 1.95, 1.0, "up", 2.1, (1., .9, .9), 0)],
    LimeGallery=[("dead-top", "top", 8.2, -28.9, 4.6, 0, (1.2, .8, .8), 1)],
    UnderJungle=[("bank-top", "top", 8.6, 11.0, 3., .3, (1.4, 1., .8), 1), ("ledge-top", "top", -17.4, 9.6, 6., 1., (1.2, .9, .8), 1), ("den-top", "top", 15.6, 34.0, 1.4, .4, (1.1, .8, .8), 1), ("cache-top", "top", 6.4, -14.6, 5., 0, (1.0, .7, .8), 1)],
    StormPool=[("shelf-top", "top", 3.4, 9.7, 5., .2, (1.2, .8, .8), 1), ("shore-top", "top", -13.2, -1.6, 2.4, 1.5, (1.2, .8, .8), 1)],
    JungleMouth=[("totem-top", "top", 14.8, -12.4, 2., 0, (1.2, .8, .8), 1), ("dell-top", "top", -13.6, 6.4, 1., .5, (1.4, 1., .8), 1)],
    EarCave=[("bowl-top", "top", -3.4, 3.0, 3., 0, (.8, .7, .5), 1), ("bowl-stone", "top", -4.6, 3.8, 3., .6, (1.2, .8, .8), 1), ("pilot-stone", "top", 21.6, 3.8, 2.8, -1.2, (1.2, .8, .8), 1), ("case-stone", "top", 20.2, 6.4, 2.8, .2, (.9, .6, .7), 1)],
    NestShaft=[*[(f"nest-top-{i+1}", "top", q*math.cos(a), q*math.sin(a), z+1., a, (1.1, .8, .7), 1) for i, (a, z, q) in enumerate(((2.0, 4.0, 7.7), (5.0, 7.4, 7.7), (.6, 9.4, 7.7), (3.6, 11.6, 7.6)))], ("foot-stone", "top", -4.4, -4.0, 1.8, .7, (1.2, .9, .8), 1)],
    FireGalleries=[("shrine-top", "top", 9.1, 3.7, None, -.65, (2.2, .9, .7), 1), ("salt-stone", "top", 22.6, 12.2, -.6, .2, (1.3, .9, .8), 1), ("bed-a", "berth", 17.4, 17.0, -.6, .4, (2.1, .95, 1.), 0), ("bed-b", "berth", 21.0, 17.4, -.6, -.2, (2.1, .95, 1.), 0), ("box", "table", 18.6, 13.4, -.6, .3, (1., .9, .9), 0), ("chest", "chest", 14.2, 11.8, -.6, -1.2, (1.2, .7, .8), 0), ("sack-1", "store", 19.7, 15.5, -.6, .2, (.6, .5, .7), 0), ("sack-2", "store", 20.5, 15.7, -.6, -.5, (.6, .5, .7), 0), ("salt-1", "store", 22.4, 14.6, -.6, .3, (.7, .7, .6), 0), ("salt-2", "store", 19.2, 11.6, -.6, 0., (.8, .8, .3), 0), ("salt-3", "store", 23.0, 13.6, -.6, .8, (.9, .9, .5), 0), ("crate-f", "store", 21.0, 11.2, -.6, .5, (.6, .5, .5), 0), ("coal", "store", 22.2, 11.6, -.6, 1.4, (1.1, .6, .5), 0), ("roll", "berth", 17.6, 10.6, -.6, .9, (2.1, .95, 1.), 0)],
    RoostHouse=[("mat", "floor", .95, .1, None, .2, (1.1, 2.3, .1), 0), ("meal-top", "top", .55, .5, None, .4, (.9, .6, .6), 1), ("hoard", "store", 2.05, -.75, None, 1.9, (1., .9, 1.1), 0), ("hoard-top", "top", 1.75, -1.55, None, 1.9, (.7, .5, .6), 1), ("kept-top", "top", -.35, 2.15, None, .1, (1.4, .5, .6), 1), ("rug", "floor", -.45, .1, None, 0., (1., 2.2, .1), 0), ("nest-bed", "berth", .35, -2.0, None, 0., (2.1, .95, 1.), 0), ("basket-2", "store", 2.2, .35, None, 1.6, (.6, .6, .6), 0), ("jar-2", "store", 1.35, 2.0, None, .4, (.6, .6, .8), 0), ("coil", "store", -2.3, -.85, None, 0., (.5, .5, .2), 0), ("jar", "store", -1.6, -1.6, None, .8, (.6, .6, .8), 0), ("keep-top", "top", -1.45, 1.95, None, 1.2, (.6, .4, .5), 1)],
    BurnerYard=[("anvil", "station", .4, -11.6, 3., .6, (1., .9, 1.), 0), ("wheel", "station", 6.6, -10.9, 3., -.5, (.8, 1.9, 1.), 0), ("slab", "top", 1.0, -8.6, 3., -.5, (1.2, .7, .6), 1), ("hides", "store", -9.6, -5.6, 3., 1.0, (1.7, 1.6, 2.3), 0), ("bench", "seat", -1.4, -8.2, 3., -2.2, (1.6, .5, .6), 0), ("jars", "store", -10.6, -3.6, 3., .4, (1., .4, .9), 0), ("wood", "store", 6.0, -8.2, 3., .8, (1.1, .5, .6), 0), ("sale", "table", -12.4, -7.8, 3., -.6, (1.5, .9, .9), 0), ("bench-2", "seat", 1.6, -6.6, 3., .2, (1.6, .5, .6), 0), ("barrel", "store", -10.0, -1.6, 3., 0, (.7, .7, 1.), 0), ("crates", "store", -14.6, -8.6, 3., .7, (1., .5, .8), 0), ("sacks", "store", 7.6, -7.4, 3., 0., (.6, .5, .7), 0), ("line", "store", -4.6, -9.6, 3., .9, (3., .8, 2.), 0), ("basket", "store", -3.2, -15.6, 3., .4, (.9, .8, 1.), 0), ("pot-stone", "top", 1.9, -11.9, 3., 0., (.9, .7, .6), 1), ("urn", "store", 13.6, -3.4, 3., 0., (.6, .6, 1.1), 0), ("shrine-stone", "top", 10.2, -4.6, 3., -.3, (1.1, .7, .6), 1)],
    FallStacks=[("net", "store", -10.6, -6.2, 4., .4, (.6, .6, .5), 0), ("frame", "store", -17.8, -5.6, 4., .2, (2.6, 2.7, 2.6), 0), ("slab", "top", -12.2, -7.6, 4., .3, (1.3, .8, .6), 1), ("ropes", "store", -5.6, -7.6, 4., 0, (.5, .5, .2), 0), ("bench", "seat", -14.4, -4.8, 4., 3.1, (1.6, .5, .6), 0), ("barrel", "store", 13.4, -4.4, 4., 0, (.7, .7, 1.), 0), ("crates", "store", 15.2, -4.6, 4., .2, (1., .5, .8), 0), ("salvage-stone", "top", 6.4, -6.4, 4., .3, (1.3, .8, .6), 1), ("bench-2", "seat", -15.0, -8.2, 4., .2, (1.6, .5, .6), 0), ("jars", "store", 16.8, -4.4, 4., .1, (1., .4, .9), 0), ("coil-2", "store", 10.0, -6.2, 4., 0., (.5, .5, .2), 0), ("net-2", "store", 9.4, -4.8, 4., .8, (.6, .6, .5), 0), ("fish-2", "store", -11.6, -5.0, 4., .3, (.9, .9, .6), 0), ("pot-stone", "top", -13.4, -7.4, 4., 0., (.9, .7, .6), 1)],
    FeatherRock=[("mat", "floor", -2.0, 13.2, 21., .4, (1.1, 2.3, .1), 0), ("meal-stone", "top", -1.9, 13.0, 21., .4, (1., .7, .6), 1), ("hoard", "store", 3.6, 16.4, 21., 0., (1., .9, 1.1), 0), ("hoard-stone", "top", 2.2, 16.6, 21., 0., (.9, .6, .6), 1), ("bed-1", "berth", .3, 15.7, 21., .1, (2.1, .95, 1.), 0), ("hides", "store", -6.6, 14.8, 21., .5, (1.7, 1.6, 2.3), 0), ("war-stone", "top", 4.2, 14.2, 21., 1.2, (.9, .6, .6), 1), ("jar", "store", 4.4, 15.4, 21., 0., (.6, .6, 1.1), 0), ("wood", "store", -4.9, 13.4, 21., .7, (1.1, .5, .6), 0), ("bed-2", "berth", 1.6, 13.9, 21., .05, (2.1, .95, 1.), 0), ("basket-3", "store", -1.0, 16.4, 21., .3, (.6, .6, .6), 0)])


FIXED = {"ARGWilShellBowl": "its post is let into the rock", "ARGWilShedHide": "a beast's cast skin, stuck to the ledge", "ARGWilBoilingPans": "built over the fire", "ARGWilTrunkHide": "laced over the way in", "ARGWilCastSkin": "trodden into the clay"}


def fill(s):
    """The space with its furniture. Spots are let down on the ground that is there; H is the carved hollow, kept by its own cut."""
    from base import carved
    import importlib
    cuts = dict(UnderJungle=("jungle", ("cavern", "den"), ("cavern", "burrow")), LimeGallery=("jungle", ("limes",), ("lime",)), StormPool=("jungle", ("storm",), ("storm",)), JungleMouth=("jungle", ("mouth",), ("mouth",)), EarCave=("falls", ("ear",), ("ear",)), NestShaft=("feather", ("shaft",), ("shaft",)), FireGalleries=("burnt", ("galleries",), ("galleries",)),
                BurnerYard=("burnt", ("yard",), ("yard",)), FallStacks=("falls", ("cliffside",), ("cliffside",)), FeatherRock=("feather", ("white_cliff",), ("whitecliff",)))
    H = [carved(n, getattr(importlib.import_module(cuts[s.name][0]), f))[0] for f, n in zip(*cuts[s.name][1:])] if s.name in cuts else []
    for k, role, x, y, z, turn, size, made in SPOTS.get(s.name, ()):
        if k == "shrine-top":
            zz = .92
        elif z is None:
            zz = .0
        elif z == "up":
            zz = 3.05
        else:
            h = [q for q in H if all(a[0]+.3 < v < a[-1]-.3 for a, v in zip(q.ax[:2], (x, y))) and q.at((x, y, z)) < 0]
            c, q_ = math.cos(turn), math.sin(turn)
            foot = [(x+u*size[0]*.42*c-v*size[1]*.42*q_, y+u*size[0]*.42*q_+v*size[1]*.42*c) for u in (-1, 0, 1) for v in (-1, 0, 1)]
            Z = [d for a, b in foot if (d := min((e for q in h if (e := q.drop((a, b, z))) is not None), key=lambda v: abs(v-z), default=None)) is not None]
            zz = float(np.median(Z))+.012 if Z else 0.
            if k == "bowl-top":
                zz += .92
        s.reserve(k, role, (x, y, zz), turn, size, bool(made))
    globals()[s.name](s)
    if s.kind in ("lair", "temple") or not s.inside:
        for w in "nesw":
            s.free("rock-"+w, "zone:A" if s.name != "FireGalleries" else "zone:C", "bare rock, root and water: nobody hangs anything here", w)
    s.extra["fixed"] = {**FIXED, **s.extra.get("fixed", {})}
    return s
