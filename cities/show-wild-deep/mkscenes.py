"""python cities/show-wild-deep/mkscenes.py     Writes scenes.json, order.json and materials.json from the spaces, so that no view is written twice."""
import json

import numpy as np

from base import CENTRES, HERE
import scenes

DEEP = {("UnderJungle", "river"): 1.8, ("LimeGallery", "lime-pool"): 1., ("StormPool", "pool"): 3.6, ("NestShaft", "pool"): 2.6, ("EarCave", "pool"): 4., ("FallStacks", "sea"): 6., ("JungleMouth", "river"): 2.4, ("BurnerYard", "rain-1"): .2, ("BurnerYard", "rain-2"): .2, ("BurnerYard", "rain-3"): .2}      # metres at the deepest
ROWS = [
    dict(id="great-wheel", scene="burnt", title="The yard under the great wheel", peoples=["mine-burners"], outside="BurnerYard", rooms=["GalleryHall", "GlassHome", "FireGalleries"], radius=36, start=[1.5, -25.0, .4, 355], hour="dusk",
         line="Families whose people burned the Empire's mines live in what they took from them: a gallery hung in a headframe and hollow trunks of black glass. Under the hill the old mine still burns, and coloured salts grow on its walls.",
         stands_for=["jarecai", "kharaxos", "outpost-m19-m103", "outpost-m11-m102", "percar-scar", "mine-m22-m103", "mine-5-m64", "outpost-m13-m96", "mine-m12-m107", "fort-reedmoth"],
         covers=["way", "chamber", "mouth", "breakdown", "ramp", "vein", "vent", "baked", "plates", "saltcrust", "blades", "glasstrunk", "claychimney", "headframe", "beamhouse", "everfire", "salvage", "mineshrine", "camp", "hoardspot", "landdress"],
         pick=[("BurnerYard", "the yard at dusk"), ("BurnerYard", "among the glass trunks"), ("BurnerYard", "the lifted crust"), ("GalleryHall", "from the stair"), ("GlassHome", "from the door"), ("FireGalleries", "the burnt hollow"), ("FireGalleries", "the salt gallery"), ("BurnerYard", "the old mouth and the hill")]),
    dict(id="stacks-by-the-fall", scene="falls", title="The stacks by the fall", peoples=["spray-folk"], outside="FallStacks", rooms=["ClamHouse", "SternCabin", "EarCave"], radius=38, start=[-2.0, -9.0, 1.5, 0], hour="dusk",
         line="A village of giant shells and ships' ends hangs on a sea cliff on both sides of a waterfall. A pilot, a landlady and their neighbours live here, and behind the water is the quiet cave where they hang a shell for each of their dead.",
         stands_for=["seafalls", "homestead-29-m88", "farm-28-m87", "farm-28-m89", "southwatch-keep", "velothi-ruin-28-m92", "cave-m32-m92", "tydeos", "renhu", "karketa"],
         covers=["cliff", "fall", "pool", "dive", "clamhouse", "hullhouse", "plankwalk", "earshells", "chartwall", "capstan", "netdrying", "ropebridge", "river", "greenery"],
         pick=[("FallStacks", "from the sea"), ("FallStacks", "on the landing"), ("FallStacks", "the right stack from the jetty"), ("FallStacks", "on the bridge"), ("ClamHouse", "from the door"), ("SternCabin", "from the door"), ("EarCave", "at the pool"), ("EarCave", "the chart cave")]),
    dict(id="rock-of-wings", scene="feather", title="The rock of wings", peoples=["sarpa"], outside="FeatherRock", rooms=["RoostHouse", "NestShaft"], radius=36, start=[1.8, -14.0, .0, 350], hour="17",
         line="A band of the winged people nests on a pillar of white rock beside a cliff full of birds. A ledge winds up inside the cliff past the nests to its head, and a rope bridge leads to a woven house whose only way in is a hole at the top.",
         stands_for=["tribal-camp-12-m71", "cave-11-m71", "velothi-ruin-23-m73", "peak-39-m79", "outpost-7-m69", "hirecan", "peak-m4-m90"],
         covers=["shaft", "ledge", "stack", "roost", "deadwings", "featherpole", "perch", "ropebridge", "sticknest", "cliff", "pool", "greenery"],
         pick=[("FeatherRock", "from the path"), ("FeatherRock", "the pillar from the cliff's head"), ("FeatherRock", "the pierced cliff"), ("FeatherRock", "the camp on the head"), ("RoostHouse", "from the pole's foot"), ("RoostHouse", "looking up"), ("NestShaft", "from the foot"), ("NestShaft", "looking down")]),
    dict(id="wood-under-the-ground", scene="jungle", title="The wood under the ground", peoples=["nobody"], outside="JungleMouth", rooms=["UnderJungle", "LimeGallery", "StormPool"], radius=34, start=[-9.0, 1.0, -1.7, 280], hour="16",
         line="Nobody built this. A cleft between roots leads down to a cavern where a jungle has grown beside a river, under a hole in the roof. Lime has covered the dead in a side gallery, and a deep pool is lit by the eggs of storm beasts.",
         stands_for=["outpost-6-m77", "outpost-m7-m77", "loriasel", "mine-m17-m112", "kharraluhl", "lilmothiit-ruin-19-m110", "outpost-12-m63", "inoio", "imperial-ruin-2-m109", "outpost-m1-m61", "abandoned-village-m11-m107", "echo-deep"],
         covers=["way", "chamber", "shaft", "ledge", "ramp", "bridge", "river", "pool", "dive", "fall", "mouth", "breakdown", "lime", "limed", "rootroof", "glowcap", "greenery", "stormeggs", "burrow", "mould", "castskin", "trodden", "silt", "hoardspot"],
         pick=[("JungleMouth", "the cleft"), ("JungleMouth", "the river bank"), ("UnderJungle", "from the landing"), ("UnderJungle", "from the bridge"), ("UnderJungle", "from the bank"), ("LimeGallery", "among the limed dead"), ("StormPool", "at the water"), ("UnderJungle", "the beast's den")]),
]
NEW = dict(
    WilSeam=("burnt rock split by cracks with fire in them, a pillar, a mine's mouth, a thin place in black glass, baked from sculpts", "cracks laid as ribbons on carved rock: they stood off it and read as lightning"),
    WilCold=("WilSeam where the fire has gone out", "WilBurn carved: smooth between its beds, and this breaks in blocks"),
    WilStep=("lime pools in steps, a mound of stalagmites, a mossy bank, a bridge of rock, baked from sculpts", "carved ledges with WilFlow and WilJungle on them: too smooth"),
    WilCove=("a shore of bones and pebbles, an altar under wax, an abalone, a ship's stove, baked from sculpts", "boxes and scattered stones: they read as boxes"),
    WilVault=("half a giant clam from inside, baked from a sculpt", "a drawn fan with WilShell on it: its flutes were a picture"),
    WilStove=("a ship's iron stove, baked from a sculpt on a sheet of its own", "a quarter of a sheet: blurred at arm's length"),
    WilBunk=("a ship's bunk with its curtain, baked from a sculpt on a sheet of its own", "a quarter of a sheet: blurred at arm's length"),
    WilFig=("a great fig, a woven hut, a ship's bunk, a hide in its frame, baked from sculpts", "tubes and drawn cloth: they read as pipes and cards"),
    WilKiln=("a forge of slag and clay, salt pans over coals, a chimney of shore stones, a fall of burnt rock, baked from sculpts", "boxes and lathes with rock laid on them: they read as boxes"),
    WilRoots=("roots braided and spread, a nest of sticks, river stones under moss, a trunk of black glass, baked from sculpts", "tubes and hulls with bark and rock laid on them: they read as pipes and wedges"),
    WilDrips=("a dripstone column, a cluster of dripstone, a storm beast's nest, half a clam in its cradle, baked from sculpts", "carved pillars and drawn cones: smooth, with no skirts of drips"),
    WilInk=("a pilot's chart cut out of its ground", "WilChart: its own pearl lay flat over a pearl with ribs"),
    WilDead=("four travellers under lime, their folds baked from sculpts", "WilCrust over a drawn figure: it read as a doll, with no folds or face"),
    WilEgg=("a storm beast's egg from pole to pole, alive and dead", "a row of WilGrow stretched seven times over an egg's height and read as pleats"),
    WilCrust=("lime laid smooth over whatever stood in its way: floors, rims, the dead", "WilFlow's folds run in stripes over a figure and hide its shape"),
    WilNet=("a knotted net, and blades of kelp hung to dry", "WilFibre has no net, and a net of drawn cords costs thousands of triangles"),
    WilChart=("mother of pearl with a coast, its depths and soundings inked on it", "lines laid as thin tubes over WilShell read as a scrawl"),
    WilCrack=("one crack with fire in it, cut out along its burnt lips, laid as a ribbon that forks", "WilVein tiled over a wall read as a net of lightning"),
    WilThin=("a thin place in black glass with the sun behind it", "red glow in the glass sheet itself came out as blotches all over"),
    WilEar=("an ear-shell cut in its own shape, rough outside and blue-green within", "WilShell's ribs read as a scallop"),
    WilPaint=("wreck boards with flaked ship's paint", "WilDrift is bare everywhere"),
    WilStraw=("trodden litter of straw and sticks", "WilFibre's mat rows read as a woven rug"),
    WilFired=("clay fired pale, its bands laid at the corners", "WilBurn is too dark to carry red"),
    WilFlow=("stone laid down by drops", "cliff.face: it breaks in blocks, and this runs in folds"), WilAsh=("ground baked by fire, in plates", "masonry slabs: they are cut, and these have shrunk apart"), WilVein=("crust with fire in its cracks", "cliff.face with a glow: its cracks follow beds and do not branch"),
    WilGlass=("black glass cast in bark", "glass.window: flat panes behind bars"), WilGrow=("glowing caps, gills and shells of eggs", "leaf.leaf: flat green cards, with no gills and no light"), WilCrystal=("crystal, coloured at its corners", "glass.window: flat panes, no growth lines along a blade"), WilShell=("giant shell, both sides", "plaster.plaster: a flat skin with no ribs and no pearl inside"),
    WilPane=("a pane with a lamp behind it, and the sky in a hole", "glass.window: its bars are part of the picture, and these panes are set in real frames"),
    WilHide=("scraped hide sewn in panels", "cloth.cloth: its weave shows at a step, and scraped hide has none"), WilFeather=("feathers, cut out", "leaf.leaf: leaves with a stalk and veins, no quill"), WilBark=("bark of roots", "fibre's bark row: a hand wide, for poles"), WilMould=("rock furred with light", "moss.moss: it hangs in locks and gives no light, and mould lies close on rock"))
STRIPS = {                                                             # rows of a sheet laid otherwise than the library lays them, and why
    "kits/wild-deep/growth.py": {"thatch": "single blades of long grass and sedge that wear the reed's picture: nothing here is laid as a roof"},
    "kits/wild-deep/peoples.py": {"thatch": "dark reed packed behind a round wall of sticks, seen through its gaps only; cover.thatch lays courses that lap down a roof", "woven mat": "the round floor under a roost's straw, bent up at its rim and covered by litter; cover.mat_over lays a flat mat with a hem", "boards": "slivers that close the gap between a scalloped shell and a wall: each has another length and slope, so no board run fits"},
}
BY = dict(WilJungle="cliff.face", WilLime="cliff.face", WilSea="cliff.face", WilBurn="cliff.face", WilSilt="cliff.face", WilShingle="cliff.face", WilLoam="cliff.face", WilChar="wood.timber", WilDrift="wood.timber", WilFibre="fibre.sheet", WilIron="metal.pair", WilCover="cliff.cover", WilLeaf="leaf.leaf", WilMoss="moss.moss")


def main():
    out = []
    for r in ROWS:
        r = dict(r)
        cx, cy = CENTRES[r.pop("scene")]
        o, V = r.pop("outside"), []
        for n, v in r.pop("pick"):
            s = scenes.space(n)
            e, a, lens = s.views[v]
            if s.inside:
                V.append(dict(name=v, room=n, eye=[round(q, 2) for q in e], look=[round(q, 2) for q in a], lens=lens))
            else:
                V.append(dict(name=v, eye=[round(e[0]+cx, 2), round(e[1]+cy, 2), e[2]], look=[round(a[0]+cx, 2), round(a[1]+cy, 2), a[2]], lens=lens))
        s = r.pop("start")
        out.append(dict(id=r["id"], title=r["title"], peoples=r["peoples"], review=True, line=r["line"], centre=[cx, cy], radius=r["radius"], rooms=r["rooms"], start=[round(s[0]+cx, 2), round(s[1]+cy, 2), s[2], s[3]], hour=r["hour"], views=V, stands_for=r["stands_for"], covers=r["covers"], props="arg"))
    (HERE/"scenes.json").write_text(json.dumps(dict(kit="wild-deep", scenes=out), indent=1, ensure_ascii=False)+"\n")
    water = []                                                         # what the water lane makes: every pool, run and fall, in the metres of its scene or room
    for r in ROWS:
        for n in (r["outside"], *r["rooms"]):
            s = scenes.space(n)
            at = dict(scene=r["id"], room=n if s.inside else None)
            r2 = lambda p: [round(float(v), 2) for v in p]
            for w in s.water:
                q = np.array(w["outline"], float)
                c = q.mean(0)
                water.append(dict(at, id=w["id"], kind="channel" if w["id"] in ("river", "stream") else "pool", top=r2((*c, w["level"])), foot=r2((*c, w["level"])), wide=round(float(np.ptp(q, axis=0).min()), 2), deep=w.get("deep", DEEP.get((n, w["id"]), 1.)), colour=w["what"], outline=[r2(p) for p in q], why=w["what"]))
            for f in s.falls:
                water.append(dict(at, id=f["id"], kind=f.get("kind", "fall"), top=r2(f["top"]), foot=r2(f["foot"]), wide=f["wide"], deep=f.get("deep", .3), colour=f.get("colour", "clear, white where it breaks"), why=f["what"]))
    (HERE.parents[1]/"docs/identities/wild-deep/water.json").write_text(json.dumps(water, indent=1, ensure_ascii=False)+"\n")
    (HERE/"order.json").write_text(json.dumps([dict(space=n, made_by=v.split(":")[0]+".py:"+v.split(":")[1], **{"for": scenes.space(n).about}) for n, v in scenes.SPACES.items()], indent=1, ensure_ascii=False)+"\n")
    (HERE/"materials.json").write_text(json.dumps({"strips": STRIPS, **{k: {"by": v} for k, v in BY.items()}, **{k: {"new": a, "tried": b, "since": "2026-12-30", "only_here": "the kit's own sheet: any kit may call kits/wild-deep/paint.py for it"} for k, (a, b) in NEW.items()}}, indent=1)+"\n")


if __name__ == "__main__":
    main()
