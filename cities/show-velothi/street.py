"""High doors: a street of black towers whose doors open on the air, the hall under them, and the men who are stripping it."""
import math
import requirements

from place import M, S, T, Mesh, Room, Site, Yard, flat, turned
import vs_hall as H
import vs_tomb as B
import vs_wall as W
from land import CENTRE

P2 = math.pi/2
s = Site("high-doors", CENTRE["street"])
Z0 = 1.4


def towers():
    q = T.stack("A", 9.6, ["AAAA", "AAAA", "WAAD", "SWSW", "AAAA", "WWWW"], "dome")
    s.many(*q, 12., 11., 0., Z0)
    q = T.stack("B", 8.0, ["AAAA", "SASA", "WDAA", "AWAW", "SASA"], "shells", seed=1, hook=.6)
    s.many(*q, -11., 4., 0., Z0)
    q = T.stack("C", 8.0, ["AAAA", "SSAA"], "fallen", gap="w", over=2.2, hook=.3, seed=2, claws=(0, 1, 3))
    s.many(*q, 11., -3.2, 0., Z0)
    q = T.stack("D", 6.4, ["AAAA", "SSSS", "AWAW", "SSSS"], "open", over=3.0, seed=3, claws=(0, 2, 3))
    s.many(*q, -10.6, -8.6, 0., Z0)
    q = T.stack("E", 6.4, ["AAAA", "ASAS", "SASA", "AWAW", "SASA", "WWWW"], "dome", seed=4, over=4.2)
    s.many(*q, -10.8, 17.5, 0., Z0)
    s.put("Chimney30", lambda: T.chimney(3.2, .9), -12.6, 5.6, 0., Z0+20.)


def street():
    s.put("StreetPaving", lambda: W.paving([(-6.6, -17), (6.6, -17), (6.6, 23), (-6.6, 23)], Z0+.06, seed=3, gone=.10), 0, 0)
    dz = lambda x, y: .05*(abs(x)/6.)**2+.16*S.np.exp(-((abs(x)-6.6)/.7)**2)*(1+.5*S.np.sin(y*.7))+.09*S.noise2(x, y, 4)-.05
    s.put("StreetSilt", lambda: H.drift([(-7.4, -18), (7.4, -18), (7.4, 24), (-7.4, 24)], dz, col=(.52, .44, .34), cell=.75, solid=False), 0, 0, 0, Z0+.06)
    # the block where riders got down, and the long stair up to it
    s.put("GreatBlock", lambda: W.stepped(3.2+2*.22*8, 9, .75, .22, climb=False), 0, 3, 0, Z0)
    s.put("GreatStair", lambda: W.stair(1.7, 27, .25, .30, seed=2), 0, 3-1.6-8.1, 0, Z0)
    # planks the hired men laid
    top = Z0+6.75
    def plank(k, x0, y0, z0, x1, y1, z1, **q):
        L = math.hypot(x1-x0, y1-y0)
        s.put(k, lambda: M.planks(L, w=1.4, rise=z1-z0, **q), x0, y0, math.atan2(y1-y0, x1-x0), z0)
    plank("PlankA", 1.3, 3.6, top, 6.9, 10.6, Z0+8., sag=.12, seed=1)
    plank("PlankB", -1.3, 3.4, top, -6.6, 4.0, Z0+8., sag=.06, seed=2)
    plank("PlankC", 1.3, 2.4, top, 7.5, -3.0, Z0+8.02, sag=.12, seed=3)
    for x, y, a in ((12-4.4, 11., -P2), (-11+3.6, 4., P2)):
        s.put("Lip", lambda: T.lip(deep=1.6), x, y, a, Z0+8.)
    s.door("velothi/high-home", "HighHome", -11+3.6-.34, 4., Z0+8., P2, says="the driver's house", out=1.38)
    s.door("velothi/harness-hall", "HarnessHall", 12-4.4+.34, 11., Z0+8., -P2, says="the captain's house", out=1.38)
    # lamps: at each door, at the stair's foot, down the street
    for i, (x, y, a, z) in enumerate(((-7.52, 2.45, P2, 11.), (7.72, 12.55, -P2, 11.),
                                      (-7.14, 7.15, P2, 3.45), (7.34, 7.4, -P2, 3.45)), 1):
        s.lamp(f"street-{i}", "bracket", x, y, Z0+z-.3, a)
    s.lamp("street-post-1", "post", 3.4, -4.8, Z0+.05, -P2)
    s.lamp("street-post-3", "post", 3.6, 20., Z0+.05, -P2)
    s.put("BannerRed", lambda: M.banner(1.25, 4.8), -11+3.46, 4+1.7, P2, Z0+10.9)
    s.put("BannerRed", None, 12-4.26, 11-1.75, -P2, Z0+10.9)
    s.put("BannerDark", lambda: M.banner(1.2, 1., "dark"), -10.6+3.05, -6.7, P2, Z0+7.4)
    # Silt holds reeds in the joints along the street edges.
    rng = S.np.random.default_rng(94)
    s.plants = []
    for sign, start, end in [(-1, -5, 19), (1, 1, 20), (1, -16, -10)]:
        for y in S.np.arange(start, end, .44):
            x = sign*rng.uniform(5.9, 6.7)
            s.plants.append(dict(id=f"street-margin-{len(s.plants)}", kind=rng.choice(["reed","fern","grass"]),
                                 at=[70*x, 70*y, 70*Z0], turn=rng.uniform(-3.,3.), tall=rng.uniform(.32,1.2)))
    # what has come down
    s.on("Fall2", lambda: W.fall(2.4, 18, 2), 6.2, -8.2)
    s.on("Fall1", lambda: W.fall(1.5, 11, 1), -6.4, -13.)
    s.on("Fall3", lambda: W.fall(3., 24, 3, 1.1), 14.5, -9.6)
    s.on("Run9broken", lambda: W.run(9., 5., "broken", seed=5, whole=.25, niches=3), 7.6, -13.5, 0.)
    s.on("Run7stub", lambda: W.run(7., 5., "stub", seed=6), -14.5, -16., 0.)
    s.on("Run8gate", lambda: W.run(8.5, 5.2, "broken", gate=(4.2, 2.4, 3.7), seed=8, whole=.3), -4.25, 24.2, 0.)
    s.on("Run6worn", lambda: W.run(6., 4.6, "broken", seed=9, whole=.5), 4.3, 24.2, 0.)
    s.on("LowTomb", lambda: B.low(seed=1), 16.8, 20.5, .2)
    s.on("LowTomb2", lambda: B.low(seed=2, h=1.15), 13.4, 21.6, -.1)
    s.on("Tablet", M.tablet, 10.6, 22.4, .1)


def camp():
    """Where the hired men have their fire, under the stair."""
    y = Yard(s, "StreetCamp", "The packers' fire", "House Cardruhn's hired men", "a fire bowl dragged out of the hall, and what is packed and waiting for the carts", (-6.4, -16.2, 3.0, -6.8), (1.4, -15.6, .3), "the street stays open for the carts", kind="works", use="street", z=Z0+.06, ground=False)
    s.put("FireBowl", M.bowl, -3.6, -11.2, 0., Z0+.08)
    s.fire("camp-bowl", "brazier", (-3.6, -11.2, Z0+.08+.80), .85, "FireBowl")
    y.stand("crates", "stack of crates", -5.3, -8.0, -P2, why="bronze, wrapped in sacking and nailed down", z=Z0+.1)
    y.stand("crate-b", "crate", -5.2, -9.8, -1.3, why="half packed: the lid is under the bench", z=Z0+.1)
    y.stand("chest", "dunmer box", -4.3, -12.6, -P2, "container", "the wages, and a list of who is owed", z=Z0+.12, contents="stock", lock=2)
    y.stand("seat", "dunmer bench", -3.4, -13.4, 0., "seat", "carried out of a house. It faces the fire", z=Z0+.08)
    y.stand("stool", "stool", -2.0, -10.4, 2.2, "seat", "whoever has the watch", z=Z0+.08)
    y.stand("urn", "ashlander urn", -5.0, -14.8, 0., why="water. Nobody asked what was in it before", z=Z0+.1)
    y.stand("sacks", "tied sack", -4.2, -7.6, 0., why="meal and salt", z=Z0+.1)
    y.stand("table", "small table", -1.6, -8.4, 0., "table", "where they play for the bronze", z=Z0+.08)
    y.stand("tarp", "tied sack", -3.2, -7.5, .8, why="bedding, rolled up by day", z=Z0+.1)
    y.stand("crate-d", "small crate", -2.4, -14.6, .5, why="nails and twine", z=Z0+.08)
    y.stand("casks", "stack of small casks", -.2, -7.6, math.pi, why="sujamma", z=Z0+.08)
    y.stand("barrel", "store barrel", 2.2, -8.0, 0., why="water from the marsh, with a cloth over it", z=Z0+.08)
    y.stand("crate-c", "crate", -.6, -15.4, .2, why="for the next cart", z=Z0+.08)
    y.goods("table-top", "household", "a cup, a bottle of greef and coin on the table: somebody was winning", "beaker|greef|baked ash yam|coin", on="table", amount="few")


def high_home():
    r = Room("HighHome", "The driver's house", s, "home", "the archer", "two floors entered from the air: a strider driver's house, where a hired archer sleeps now",
             dict(who="the archer", before="a walk along a plank", use="home", open="always", lock="none", gives=[dict(kind="treasure", what="the driver's boots and his chest", new=False, at=["b-west", "chest"])]), ["the archer"])
    w = 5.8
    a = w/2
    r.put("Home0", lambda: H.tower_room(w, "gdwu", up=True, seed=1), big=True)
    r.put("Home1", lambda: H.tower_room(w, "wgwg", down=True, seed=2), 0, 0, 0, 4., big=True)
    r.door("velothi/high-home/in", a+.48, -w/4, 0., -P2, "out on the stone lip, over the street", "velothi/high-home")
    r.zone("A", (-a, -a, 0), (a, a, 3.4))
    r.zone("B", (-a, -a, 4.), (a, a, 7.4))
    # The 1.06 m lower recess takes the .952 m woven urn. Reserve only the rest for bowls.
    r.stand("driver-urn", "woven urn", -a-.48, 1.99, -P2, why="water for the journey, still in its carrying case", z=.28)
    r.top("urns-low", -a-.48, .94, .28, -P2, (.96, .8, 1.), "bowl|beaker|dish|ewer", "household", "the driver's bowl and beaker beside her water jug", "the first household", "full")
    r.top("urns-high", -a-.48, 1.45, 1.46, -P2, (1.85, .8, .72), "beaker|old velothi scrap|horn|leather|chitin plate|wax", "household", "a horn to call the beast in, a chitin patch and waxed leather", "the first household", "full")
    r.top("low-low", -a-.48, -1.45, .28, -P2, (2., .8, 1.), "greef|baked ash yam|saltrice porridge|cheese|glazed pot|salt", "kitchen", "a pot of porridge beside the archer's greef, salt and yams", "the archer", "full")
    r.top("low-high", -a-.48, -1.45, 1.46, -P2, (1.85, .8, .72), "book|beaker|ink|pen|certificate|ewer", "household", "the archer's pay slip kept dry between a songbook and his ink", "the archer", "full")
    r.stand("table", "dunmer round table", .35, -1.0, 0., "table", "in the light of the red window")
    r.stand("chair", "dunmer chair", .35, -2.05, 0., "seat", "he sits with his back to the glass and his face to the door")
    r.stand("chair2", "dunmer chair", -.70, -1.0, -P2, "seat", "for whoever brings him his pay")
    r.goods("table-top", "household", "an apple cut in half, a cup, feathers and a dagger to trim them", "beaker|apple|tern feathers|iron dagger", on="table", amount="some")
    r.stand("rug", "woven rug", .1, -1.0, 0., "dressing", "hers, by the pattern: a net of red threads")
    r.rank(-a, -a+.42, P2, -P2, [("k-jar", "tall jar", "saltrice, a third full"), ("k-basket", "ashlander basket", "kindling and dry moss"), .05, ("k-urn", "dunmer urn", "water, carried up the planks"), ("k-sack", "tied sack", "meal")])
    r.stand("k-crate", "small crate", 2.45, .62, P2, why="arrows, by the bundle")
    r.goods("south-wall", "tools", "his spare quiver, a coil of rope and a hat", "hat|boot|basket", "the archer", "some", 1.2, hung="s", along=.86, height=1.55, **{"in": "zone:A"})
    r.day("driver-south", -w/4, -a+.15, 1.9)
    for side in (-1, 1):
        r.day(f"bed-{side}", side*(a-.15), -w/4, 5.9)
    r.lamp("home-lamp", "cage", .35, -1.0, 3.93, 0., 1.5)
    # above: where they slept
    r.stand("bed", "dunmer bed", 1.75, -1.35, 0., "bed", "the driver's own bed, new blankets", z=4., head="left", must=True, user="the archer")
    r.rank(-a, -a+.45, P2, -P2, [("chest", "fine chest", "the driver's: a coat of shell plates, a purse; the key is on a nail behind it", dict(contents="household", lock=1)), ("shelf", "dunmer short shelf", "hers: thread, a doll and little boxes")], z=4.)
    r.goods("shelf-top", "household", "a doll, a horn, a lump of clay with a thumb mark in it", "doll|clay|book|horn", on="shelf", amount="some")
    r.stand("night", "dunmer round table", .25, -2.1, 0., "table", "a lamp stood here; now his supper does", z=4.)
    r.goods("night-top", "household", "a candle, greef and half a bun", "candle|greef|bun", on="night", amount="some")
    r.stand("rug2", "woven rug", -.6, -.4, P2, "dressing", "the best of the house, folded once under the bed's foot", z=4.)
    r.goods("b-west", "clothes", "the driver's boots, a hat and clothes, where they were hung after the last ride", "boot|hat|clothes", "the first household", "some", 1.4, hung="s", along=.86, height=1.6, **{"in": "zone:B"})
    r.stand("b-basket", "ashlander basket", -1.0, -2.35, 0., why="wool", z=4.)
    r.stand("b-jar", "tall jar", 2.55, .55, P2, why="lamp oil", z=4.)
    r.lamp("bed-lamp", "cage", -.3, -.7, 7.93, 0., 1.4)
    r.free("floor", "the way from the plank to the stair")
    r.free("upper", "the way round the stair's rail", "zone:B")
    r.views = {"from the door": ((a-.5, -1.9, 1.7), (-2.2, 1.2, 1.2), 17), "the sleeping floor": ((-2.3, 1.0, 5.7), (1.6, -1.8, 4.7), 17)}


def harness_hall():
    r = Room("HarnessHall", "The harness hall", s, "hall", "House Cardruhn's hired men", "the long hall under all the houses, where the riding shells hang and the bronze is being packed; the captain lies at its far end",
             dict(who="the hired men's leader", before="the hired men and what nests in the shells", use="hall", open="always", lock="none", gives=[dict(kind="armour", what="bonemold armour on the racks", new=True, at=["rack-0-0"]), dict(kind="treasure", what="the leader's chest in the crypt", new=True, at=["coin"])]), ["the hired men's leader"], haze=.02)
    w, a = 7.2, 3.6
    r.put("Captain1", lambda: H.tower_room(w, "gupd", down=True, seed=3), 0, 0, 0, 4., big=True)
    r.put("Captain0", lambda: H.tower_room(w, "opwp", up=True, seed=4), big=True)
    r.door("velothi/harness-hall/in", -a-.48, -w/4, 4., P2, "out on the captain's lip", "velothi/harness-hall")
    r.zone("up", (-a, -a, 4.), (a, a, 7.4))
    r.zone("foot", (-a, -a, 0.), (a, a, 3.4))
    x, y0 = -w/4, -a-1.1
    r.hall("hall", "pp uw wp pp ww pp pb", 7.4, "open", "open", x, y0, math.pi, 0., 2, "hall")
    n = 7*3
    yc = y0-n-1.1-3.4
    r.put("Crypt34", lambda: H.round_room(3.4, "ouptatpu", 2.5, 3.0, 5), x, yc, math.pi)
    r.zone("crypt", (x-2.5, yc-2.5, 0), (x+2.5, yc+2.5, 3.))
    # silt from the street has come down the stair; it lies thick only at the broken bay and in the middle of the way
    dz = lambda u, v: .30*S.np.exp(-((v-19.6)/1.3)**2-((u+3.4)/1.5)**2)+.05*S.np.exp(-(u/1.6)**2)+.035*S.noise2(u, v, 3)-.03
    r.put("HallSilt", lambda: H.drift([(-2.4, 0), (2.4, 0), (2.4, 17.6), (3.7, 17.6), (3.7, 21), (-3.7, 21), (-3.7, 17.6), (-2.4, 17.6)], dz, col=(.42, .36, .29), cell=.6, solid=False), x, y0, math.pi, .012)
    for i, v in enumerate((4.6, 10.4, 16.4)):               # the riding hollows, hung down the middle
        r.put(f"Strider{i % 2}", (lambda i=i: M.strider(3.4-.5*(i % 2), 1.7, 1.3, 4.13-.25*(i % 2))), x+(.25, -.25, .1)[i], y0-v, P2+(.12, -.2, .06)[i], 5.93)
    for i, v in enumerate((1.7, 7.5, 13.4, 19.3)):
        r.lamp(f"hall-{i+1}", "cage", x+(1.5 if i % 2 else -1.5), y0-v, 5.27, 0., 1.9)
    r.day("captain-south", -w/4, -a+.15, 5.9)
    r.lamp("captain", "cage", .6, -.9, 7.93, 0., 1.5)
    r.lamp("foot", "cage", 1.4, -1.0, 3.93, 0., 1.4)
    r.lamp("crypt-star", "star", x, yc, 5.50, 0., 2.1)
    # the captain's room above
    r.rank(-1.5, -a, 0., 0., [("desk", "dunmer fine narrow table", "the packers' tally is kept here"), .3, ("cap-box", "dunmer long box", "reins of plaited hide")], z=4.)
    r.goods("desk-top", "papers", "the tally: a page for each cart, a pen and ink, a cup and a candle", "certificate|pen|ink|beaker|candle", on="desk", amount="some")
    r.thing("desk-chair", "dunmer chair", "seat", "the tally man's", at="desk", side="front")
    r.rank(-a, .3, P2, -P2, [("cap-urn", "dunmer urn", "for lamp oil"), ("cap-jar", "tall jar", "lamp oil, nearly out")], z=4.)
    r.stand("cap-rug", "woven rug", .2, .2, 0., "dressing", "the captain's: red, worn grey down the middle", z=4.)
    r.stand("cap-table", "dunmer round table", 1.6, .3, 0., "table", "a game has been left on it", z=4.)
    r.goods("cap-table-top", "household", "two beakers, a coin and a bottle of greef", "beaker|coin|greef", on="cap-table", amount="some")
    r.thing("cap-chair", "dunmer chair", "seat", "whoever keeps the tally man company", at="cap-table", side="left")
    r.stand("cap-grain", "woven urn", a+.48, 1.26, P2, why="wickwheat for the beasts in a travelling urn", z=4.28)
    r.top("cap-a-low", a+.48, 2.31, 4.28, P2, (.96, .8, 1.), "bowl|wickwheat|beaker|bantam guar egg", "household", "a cracked bowl, a beaker and a handful of grain", "the captain, long dead", "full")
    r.top("cap-a-high", a+.48, 1.8, 5.46, P2, (1.85, .8, .72), "old velothi scrap|horn|beaker|chart|book|chitin plate", "household", "drove books, a chart of the way south and the captain's horn", "the captain, long dead", "full")
    r.top("cap-b-low", a+.48, -1.8, 4.28, P2, (2., .8, 1.), "greef|saltrice flatbread|cheese|crock|glazed pot|apple", "kitchen", "the tally man's dinner and a pot of greef for his visitors", "the tally man", "full")
    r.top("cap-b-high", a+.48, -1.8, 5.46, P2, (1.85, .8, .72), "book|book|ink|certificate|ewer|pen|coin", "papers", "the captain's books among the tally man's ink, receipts and change", "the tally man", "full")
    # the foot of the stair
    r.rank(a, -a+.42, P2, P2, [("f-crates", "stack of crates", "ready to go up"), ("f-crate", "crate", "packed, not nailed"), ("f-sack", "tied sack", "straw for packing"), ("f-jars", "stack of jars", "oil, for the bronze"), ("f-nails", "small crate", "nails for the crate lids"), ("f-straps", "small lidded basket", "short straps for bundling loose blades")])
    r.rank(-a, -.6, P2, -P2, [("f-bench", "dunmer bench", "whoever waits to carry")])
    r.goods("f-south", "stores", "baskets and buckets for the small bronze", "basket|bucket|pot", "House Cardruhn", "some", 1.8, against="s", along=.78, **{"in": "zone:foot"})
    r.goods("f-pegs", "clothes", "the carriers' coats and hats", "clothes|hat", "House Cardruhn", "some", 1.2, hung="s", along=.95, height=1.6, **{"in": "zone:foot"})
    # the hall, down its two sides. v is how far down it; the west wall of the hall as it is walked is on the right hand
    at = lambda u, v: (x-u, y0-v)
    def side(q, v, pieces):                                 # q: +1 the wall on x-, -1 the wall on x+
        X, Y = at(q*3.7, v)
        r.rank(X, Y, -P2, -P2 if q > 0 else P2, pieces)
    bay = lambda i: 3*i+.36                                 # a bay's clear wall is 2.28 m, from rib to rib
    side(1, bay(0), [("h-stackA", "stack of crates", "marked with a hand and a number"), ("h-boxA", "dunmer box", "bronze greaves in straw", dict(role="container", contents="stock", lock=0))])
    side(1, bay(2)+.05, [("h-boxC", "dunmer long box", "bridles, stiff as wood")])
    side(1, bay(3), [("h-boxB2", "dunmer box", "nested bronze helms under lock. The tally man carries the key", dict(role="container", contents="stock", lock=1)), ("h-sackA", "tied sack", "straw"), ("h-wax", "murk jar", "resin for sealing the wrapping")])
    side(1, bay(5)+.08, [("h-shelfB", "dunmer mid shelf", "the mender's: awls, wax and bone needles")])
    side(-1, bay(0), [("h-tableA", "dunmer fine cabinet", "a packer's bench: straw and twine", dict(role="table"))])
    side(-1, bay(2), [("h-tableB", "dunmer fine cabinet", "the bronze is wiped here before it is wrapped", dict(role="table"))])
    side(-1, bay(3), [("h-urnC", "dunmer urn", "harness grease, gone to stone"), ("h-jarC", "tall jar", "wax"), ("h-crateC", "crate", "open")])
    side(-1, bay(4), [("h-stackC", "stack of small casks", "sujamma for eight men"), ("h-barrelC", "store barrel", "water", dict(role="container", contents="stock", lock=0))])
    side(-1, bay(5), [("h-basketC", "ashlander basket", "rings, sorted by size"), ("h-urnB", "ashlander urn", "it held feed for the beasts")])
    for i, (u, v, t) in enumerate(((1.9, 6.6, 2.2), (-1.9, 7.6, -2.0), (1.9, 12.4, 1.2), (-1.8, 13.8, .4), (2.0, 18.4, 2.8))):       # what stands out on the floor, beside the shells
        r.stand(f"h-out{i}", ("crate", "dunmer bench", "small crate", "stool", "stack of small casks")[i], *at(u, v), t, ("store", "seat", "store", "seat", "store")[i], ("half packed", "dragged out to sit on", "lids", "for whoever wipes", "empty, most of them")[i])
    r.goods("h-shelfB-top", "tools", "a hammer, tongs and a chisel, and netch leather cut in strips", "hammer|tong|chisel|netch leather", on="h-shelfB", amount="some")
    r.goods("h-tableA-top", "tools", "a hammer, nails and a cup", "hammer|nail|beaker", on="h-tableA", amount="some")
    r.goods("h-tableB-top", "for sale", "a cloth, wax and a beaker", "napkin|wax|beaker", on="h-tableB", amount="few")
    from vs_made import rack, stand as arm
    # Width, length and base offsets from measures.jsonl. The rack foot is 1.90 by .34 m.
    # Each pair fits below the hooks with its feet on the board at .16 + .035/2.
    for i, v, kit in (
        (0, 4.5, (("Journey to Baan Malur.esp:28DDA4", .035, .00), ("Journey to Baan Malur.esp:28DDA3", .00, .01))),
        (1, 13.5, (("Journey to Baan Malur.esp:29D416", .00, .00), ("BonemoldWeapons.esp:0120E8", -.145, .02))),
    ):
        X, Y = at(3.3, v)
        r.put("Rack", rack, X, Y, P2, 0.)
        for j, (item, centre, base) in enumerate(kit):
            r.hold(f"rack-{i}-{j}", item, X+.04, Y+(-.45, .45)[j]+centre, .1775+base, 0., "set on the board ready to wrap")
    for u, v in ((-3.1, 19.4), (-3.1, 20.3)):
        X, Y = at(u, v)
        r.put("ArmStand", arm, X, Y, (-P2 if u < 0 else P2), 0.)
    r.goods("h-hung1", "tools", "coils of rein, a bucket and a basket, on the drivers' own pegs", "basket|bucket|hat", "the drivers, long dead", "some", 1.2, hung="e", along=.36, height=1.75, **{"in": "zone:hall"})
    r.goods("h-hung2", "tools", "a basket and the packers’ spare clothes", "basket|hat|clothes", "the drivers, long dead", "some", 1.6, hung="e", along=.64, height=1.75, **{"in": "zone:hall"})
    r.goods("mending", "tools", "the last sound hide beside the wax and strips for mending it", "gwar hide|leather strips|wax|chitin plate|chisel", "House Cardruhn", "full", on="hall-1w-low")
    r.goods("salvage", "stores", "the drivers' cups and a horn among the scrap set aside for melting", "beaker|horn|bowl|old velothi ingot|old velothi scrap|ewer", "House Cardruhn", "full", on="hall-1w-high")
    # the crypt: the leader has shut himself in with the captain
    r.put("LowTomb0", lambda: B.low(2.4, 1.2, 1.2, seed=7), x+.0, yc-.3, 0.)
    r.stand("bed", "sleeping pallet", x+1.75, yc-.3, 0., "bed", "the leader sleeps beside the captain, with his boots on", must=True, user="the hired men's leader")
    r.stand("coin", "dunmer box", x-1.95, yc-.5, -P2, "container", "House Cardruhn's coin, black soul gems and a letter. The leader wears the key", contents="household", lock=3, user="the hired men's leader")
    r.stand("c-stool", "stool", x-1.2, yc+1.5, 2.5, "seat", "where he sits to read the letter again")
    r.stand("c-lampstand", "tall jar", x+1.5, yc-2.0, 0., why="oil for the captain's lamp")
    r.stand("c-basket", "ashlander basket", x-1.3, yc-2.1, 0., why="his food")
    r.free("hall-way", "the shells hang down the middle, and men walk both sides", "zone:hall")
    r.free("foot-way", "from the stair to the hall", "zone:foot")
    r.free("up-way", "from the door to the stair", "zone:up")
    r.free("crypt-way", "round the captain", "zone:crypt")
    r.views = {"down the hall": ((x-2.32, y0-.9, 1.68), (x-.55, y0-10.5, 1.85), 18),
               "the captain's crypt": ((x+.45, yc+2.7, 1.68), (x-.25, yc-.5, 1.05), 16)}


s.hour = "dusk"
s.info = dict(title="The street of high doors", peoples=["velothi"], review=True, radius=44, start=(2.6, -20., 1.5, 350), line="A Velothi family street with its doors three floors up, where riders stepped down from silt striders. Hired men have laid planks to the doors and are packing the bronze from the hall below.",
              stands_for=["balormaak", "kaochalit", "bala-karag", "yina", "velothi-ruin-28-m82"], covers=[row[0] for row in requirements.R if len(row)>1 and "street" in row[3].split()])
s.views = {"up the street": ((3.4, -21.5, 3.1), (-.6, 6., 8.6), 22), "from the marsh": ((-40., -25., 4.2), (0., 5., 14.), 20), "the planks": ((-3.6, 15.4, 3.1), (2.2, 2.6, 8.4), 20), "from the driver's door": ((-6.7, 5.0, 11.0), (8., -.6, 8.0), 20)}
s.stands = [(0, 3, Z0+6.75), (-6.3, 4, Z0+8), (6.5, 11, Z0+8), (11, -3.2, Z0+8)]
towers()
street()
camp()
high_home()
harness_hall()
