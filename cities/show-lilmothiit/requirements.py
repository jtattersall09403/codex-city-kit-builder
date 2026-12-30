"""python cities/show-lilmothiit/requirements.py     Writes docs/identities/lilmothiit/requirements.md from the table here and scenes.json, and counts what the scenes cover."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE.parents[1]/"docs/identities/lilmothiit/requirements.md"
P = dict(BR="Blackrose", BP="Blackrose Prison", WP="White Pits", KB="Kitsa Burrow", BD="Bamboo Den", RT="Rormasu-Tzel", CM="Coiled Mound", SH="Shalaia", KH="Kite Hollow", BM="Brushmound", TH="Tailhollow", RD="Ra'tal Den",
         LU="Lujei", KA="Ka-asei", AM="Amalaja")
# id: (the part, places, where it comes from: make / held / library / other, how)
T = {
 "dome": ("Turf dome in four sizes, whole, sunk and fallen in", "WP KB CM KH RD BM", "make", "one dome with a size, a sink and a ruin setting"),
 "leaf-crown": ("Leaf roof laid in a spiral, with a curled tail at the crown", "RD KH CM KB", "make", "big dry leaves; nothing held or in the library is a leaf roof"),
 "mouth": ("Den mouth: carved posts with a ring of tails, a bent lintel, an earth reveal", "CM RD KH WP BM RT SH TH", "make", "posts from the library's timber, carving our own"),
 "den-door": ("The leaf that shuts a mouth", "CM RD KH WP BM RT SH TH KB", "make", "withies on a bent hoop; the held doors are square"),
 "vent": ("Clay vent or pipe out of the turf, smoking or cold", "KB KH RD", "make", "library pottery"),
 "ridge": ("Turf ridge that winds or runs over a passage, split or whole", "CM RT KB", "make", "the dome's own turf along a line"),
 "chamber": ("Round dug room in four sizes with openings at any angle", "WP KB BD RT CM SH KH BM RD TH", "make", "one function, six skins"),
 "run": ("Passage in four widths, straight, bending, climbing, narrowing", "WP KB BD RT CM SH KH BM RD", "make", "one function along any line, the same end at each width"),
 "coil": ("Passage that winds inward and narrows", "CM KH RD", "make", "the run with a width at each end"),
 "hoops": ("Bent ribs and props that hold a dug roof, and a cracked roof on props", "CM KB KH RD BM", "make", "library timber"),
 "ramp": ("Ramp down the wall of a great round hall", "KH WP", "make", "a ledge of the chamber's own earth"),
 "holes": ("Sleeping-holes in a wall, in rows", "KH WP RD CM", "make", "niches cut in any chamber"),
 "false-wall": ("False wall of woven roots, or a worn post, with a way behind", "RD CM KB", "make", "library wattle on a frame that turns"),
 "kit-cache": ("Hidden room or hiding place, too small to stand in, with something in it", "RD KB CM", "make", "the smallest chamber, a niche with a lid"),
 "hearth": ("Hearth in the middle of a round room, with its hood of bent withies and clay", "RD SH KH TH KB", "make", "no held hearth is round and dug in"),
 "clay-shelf": ("Clay shelf cut in the wall, in three lengths, some with a sword's print", "BM KH WP SH RD", "make", "a niche with a sill; the sword is held"),
 "pit": ("Store pit with a lit mouth and layered shell walls", "WP SH", "make", "the chamber in the shell skin, its crown open"),
 "shell-bank": ("Bank of shell with raised lips, a ramp cut in it", "WP SH", "make", "library bank with our shell sheet"),
 "shell-wall": ("Striped shell wall, round shell doorway, pearl-shell room", "SH WP", "make", "new material: nothing in the library is shell in layers"),
 "neck-jars": ("Jars bedded to the neck, whole, open and smashed", "WP CM KB", "make", "library jar in the fox-folk's clay"),
 "charms": ("Strings of orange paper charms at mouths and in passages", "RD KH KB TH", "make", "paper on a library cord; no held charm is paper"),
 "kites": ("Fox-kite in three sizes, hung on a line, with its bent pole", "KH RD", "make", "nobody holds one"),
 "murals": ("Painted wall: foxes, sky, the fox by the hearth, stories in ash", "KH SH KB", "make", "one painted sheet laid on the wall"),
 "map-wall": ("Coast and dens cut in the clay", "BD", "make", "the same sheet"),
 "mould": ("Wall furred with glowing mould, whole and rubbed dark", "BD RD", "make", "a skin with its own light"),
 "flood": ("Rooms and passages flooded to the ankle, the waist or the roof", "BD KH TH BP RD BR", "make", "a water level on any warren"),
 "bamboo": ("Clump of giant bamboo in three heights", "BD", "make", "the held bamboo is a hand thick at most and stands alone"),
 "bone-roof": ("Backbone roof in sections, ribs down the walls", "RT", "make", "vertebra and rib on any run"),
 "plates": ("Black back-plates in three heights along a ridge", "RT", "make", "one plate, three sizes"),
 "skull": ("Skull of a giant crocodile as a chamber, and its nest", "RT", "place", "one place alone will ever use it"),
 "fox-bed": ("Small round bed, a row of them, and a pallet nest a grown player can use", "KH WP RD KB CM", "make", "held beds are all man-long and square; the sleeping pallet goes in the big one"),
 "low-set": ("Low table and floor seats for people a head shorter", "KH RD SH CM", "make", "held low tables are Nordic or Khajiit"),
 "toys": ("Carved toys, masks and bells of the fox-folk", "RD KH WP KB", "make", "fixed on pegs and shelves; what is taken is a held thing"),
 "store-jars": ("Store jars, baskets and lidded boxes that stand on a floor", "KH WP CM RD SH KB", "library", "wares.jar, wares.basket in fox-folk clay"),
 "smugglers": ("Square cut door shored with ship's timber, crates under sailcloth, a counting table", "KB CM BR", "library", "library timber and cloth, held crates and tables"),
 "stone-dome": ("Round grey stone room, whole, cut in half, sunk to its crown", "BR BP LU", "make", "the chamber and the dome in the stone skin"),
 "half-front": ("Front of plank, reed or skin that shuts a half room, four makes", "BR LU AM", "make", "library boards, reed wall, mat, skins"),
 "stone-door": ("Low round stone doorway, dry or under water, whole or half buried in a later wall", "BR BP SH", "make", "the mouth in dressed stone"),
 "stilts": ("Tall thin stilts, braced and lashed, to any floor height", "BR LU KA AM", "library", "works.pole and craft.bind"),
 "lake-house": ("High thin house over the water with a skin roof on hoops", "BR LU AM", "make", "one frame with a length, a floor height and a storey count"),
 "deck": ("Boardwalk, landing, ladder and stair at any height", "BR LU KA AM", "library", "works.jetty, ladder, cover.boards_over"),
 "floor-hatch": ("Way down through a timber floor into an older room", "BR LU SH", "make", "a stair and its rail in a round well"),
 "far-lamps": ("Lamps far apart on tall poles over water", "BR LU KA", "library", "wares.lantern"),
 "drying": ("Racks of hide and eel skin, nets", "BR LU AM", "make", "library poles, our skins"),
 "bar": ("Tavern counter, benches, tables, casks", "BR", "held", "the table's own counter, benches and barrels"),
 "bastion": ("Split bastion with its floors showing", "BP", "other", "imperial-workings and the Gideon kit's fort set"),
 "bramble": ("Bramble with walk-in arches and blades in it, sword points in a ceiling", "BM", "place", "one place alone; its hall is this kit's"),
 "willow": ("Tower of plaited willows, grown beds and shelves", "TH", "other", "root-and-sap, by the root-canopy lane"),
}
ROOMS = [("Hearth chamber", "a clan eats, sleeps and talks round it", "RD KB SH TH KH"), ("Sleeping hall or sleeping-holes", "children and guards sleep in the wall", "KH RD WP"), ("Store pit", "jars and boxes; robbers and crabs now", "WP CM KB"), ("Kitchen", "one hearth, dye, pots", "KH"),
         ("School", "a teacher and small seats", "KH"), ("Sickroom", "small beds, masks, medicine", "KH WP"), ("Guard passage", "a warden at a worn post", "CM"), ("Hidden kit-room", "children while there is danger; the best thing in the den now", "RD KB CM"),
         ("Meeting hall", "clans round a map", "BD"), ("Sword hall", "nobody: arms laid by", "BM"), ("Smugglers' hall", "seven outlaws, a headman's table and strongbox", "CM KB"), ("Beast's lair", "crocodile, crab or snake in a room it did not dig", "RT BD RD WP"),
         ("Timber room over a stone one", "a tavern, shop or home of the lake", "BR LU"), ("Half-round shop", "one keeper behind a plank front", "BR BP"), ("Drowned room", "nobody dry: what sank with it", "BR BP KH"), ("Dome field or bank", "outdoors: paths, a pool, strings of charms, drying lines", "RD WP KB"), ("Landing and boardwalk", "outdoors: boats, racks, lamps", "BR LU KA AM")]


def main():
    f = HERE/"scenes.json"
    S = json.loads(f.read_text())["scenes"] if f.exists() else []
    ours = [k for k, v in T.items() if v[2] in ("make", "library", "held")]
    by = {k: [s["title"] for s in S if k in s["covers"]] for k in T}
    stray = {c for s in S for c in s["covers"]}-set(T)
    assert not stray, stray
    got = [k for k in ours if by[k]]
    n = lambda q: [P[i] for i in q.split()]
    L = ["# What the places ask of the Lilmothiit den kit", "", "*Written by `cities/show-lilmothiit/requirements.py` from [places.md](places.md), read whole. Change the table there.*", "",
         f"The scenes cover **{len(got)} of the {len(ours)} parts** the kit answers for: {100*len(got)//len(ours)} in 100. A part asked by one place alone, which nothing else will use, is left for that place.", "", "## Parts", "",
         "| Part | Places | Which | From | How | Shown in |", "| --- | --- | --- | --- | --- | --- |"]
    word = dict(make="made", library="the library", held="held pieces", place="left for the place", other="another kit")
    for k, (a, q, w, h) in T.items():
        L.append(f"| {a} (`{k}`) | {len(q.split())} | {', '.join(n(q))} | {word[w]} | {h} | {', '.join(by[k]) or ('' if w in ('place', 'other') else 'not shown')} |")
    L += ["", "Lujei, Ka-asei and Amalaja are places of the lake people whose own kit is `argonian-stilt-reed`. They are counted here because the lake people are this lane's.", "", "## Rooms and spaces", "", "| Room or space | Who uses it | Places |", "| --- | --- | --- |"]
    L += [f"| {a} | {b} | {', '.join(n(q))} |" for a, b, q in ROOMS]
    OUT.write_text("\n".join(L)+"\n")
    print(len(got), "of", len(ours), "parts;", "not shown:", [k for k in ours if not by[k]])


if __name__ == "__main__":
    main()
