"""python cities/show-wild-deep/coverage.py     The table of requirements and the share of it the scenes cover: writes docs/identities/wild-deep/requirements.md.

PARTS below is the one list. (id, group, what it is, the places that ask, what is held or already in a library, how we meet it.) how: make, library, held, left.
A part's id stands in a scene's `covers` in scenes.json."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE.parents[1] / "docs/identities/wild-deep/requirements.md"
CAVES = ("Seafalls, Badal, Sawbeak Cliff, Echo Deep, Gemin, Hirecan, Kornakim, White Pits, Bamboo Den, Rormasu-Tzel, Turtle Gate, Wamasu-Uxith, Percar Scar, Renhu, Southwatch Keep, Vorannuhl, Maren Tomb, Kelp-Mouth Cave, "
         "Toppled Tower, Mudmoth, Karketa, Kharraluhl, Quarry of Faces, Mistfall Light, Lujei, Tenmal Pits, Old Goldseam, Natai, Oeneas, Hollow Tide Camp, Snakeskin Hollow, Medusa Fig, Sunken Grove, Shellcutters' Landing, Glasswood, "
         "Leaning Stakes, Sal-Axan, Long Blind, Broken Shell, Hanging Paddies, Flintvine Halls, Capstan House, Ninth Shaft, Ashfall Cut, Black Mouths, Tusk Bend, The Grey Tooth, Aunike Crown, Red Chimney, Tydeos, Loriasel, Orestheia, Inoio, Tall Sedge, Fort Swiftmoth")
PARTS = [
    # the rock itself
    ("way", "The hollow", "Passage in three widths (2.4, 4.8, 9.6 m): straight, bend, rise, fork, dead end", CAVES, "Skyrim's cave sets are grey rock and Nordic ice: tried by size, wrong country", "make"),
    ("chamber", "The hollow", "Chamber, from a room of 6 m to a cavern of 60 m, domed, low or tall", CAVES.replace("Inoio, ", ""), "the same", "make"),
    ("shaft", "The hollow", "Shaft or sinkhole open to the sky, with a ledge winding round its wall", "Sawbeak Cliff, Hirecan, Sunken Grove, Gemin, White Pits, Bamboo Den, Ninth Shaft, Aunike Crown, Ashfall Cut, Capstan House, Fort Reedmoth, Orestheia", "Highwater's cavern was carved by the same method", "make"),
    ("ledge", "The hollow", "Dry ledge or shelf on a wall, wide enough to walk, sleep or store on", "Echo Deep, Wamasu-Uxith, Renhu, Kornakim, Toppled Tower, Medusa Fig, Karketa, Sal-Axan, Hirecan, Sunken Grove, Sawbeak Cliff, Ka-Asei, Tall Sedge, Lujei, Maren Tomb, Tydeos, Ninth Shaft, Southwatch Keep", "", "make"),
    ("ramp", "The hollow", "Ramp or stair of fallen rock from one level to the next", "Echo Deep, Tydeos, Orestheia, Capstan House, Sawbeak Cliff, Badal, Medusa Fig, Ninth Shaft, Loriasel, Aunike Crown", "", "make"),
    ("bridge", "The hollow", "Rock arch or bridge over a drop or a river", "Loriasel, Orestheia, Maren Tomb, Capstan House, Mudmoth, Ninth Shaft", "rocks-black-coast has an arch for outside", "make"),
    ("river", "Water", "Channel with a running river, its banks and its bed", "Loriasel, Mudmoth, Turtle Gate, Kharraluhl, Sawbeak Cliff, Ninth Shaft, Orestheia, Oeneas", "rivers' banks outside: banks-river", "make"),
    ("pool", "Water", "Still pool or lake with a shelving shore", "Seafalls, Badal, Sawbeak Cliff, Wamasu-Uxith, Medusa Fig, Kelp-Mouth Cave, Toppled Tower, Sunken Grove, Quarry of Faces, Orestheia, Ninth Shaft, Hanging Paddies, Shellcutters' Landing, Tusk Bend, Red Wallow, Lujei, Tall Sedge, Glasswood", "", "make"),
    ("dive", "Water", "Flooded passage with a lip to swim under, and an air space beyond", "Seafalls, Gemin, Hirecan, Kelp-Mouth Cave, Karketa, Lujei, Sal-Axan, Renhu, Maren Tomb, Red Wallow, Tenmal, Ninth Shaft", "", "make"),
    ("fall", "Water", "Waterfall: the lip, the wall behind it and the basin, with a way behind the water", "Seafalls, Gemin, Sunken Grove, Loriasel", "the game's own falling water (fixed pieces) is laid by the intake; banks-river has a fall outside", "make"),
    ("mouth", "The hollow", "Way in from outside: cleft, slot, hole in a bank, round tunnel, with its dark door", CAVES, "", "make"),
    ("breakdown", "The hollow", "Fallen blocks, talus and shingle at a wall's foot and in water", CAVES, "rocks kits' boulders are for outside colours", "make"),
    ("cliff", "The cliff", "Cliff front that takes holes, doors, ledges and houses against it", "Sawbeak Cliff, Seafalls, Maren Tomb, Tydeos, Kelp-Mouth Cave, Winged Rock, Red Chimney, Hirecan, Quarry of Faces, Southwatch Keep, The Grey Tooth", "rocks-mesa, rocks-ridge, rocks-black-coast: plain runs, no holes", "make"),
    ("stack", "The cliff", "Rock stack or pillar standing alone, its top flat enough to live on", "Winged Rock, Sawbeak Cliff, The Grey Tooth, Mistfall Light, Tydeos", "rocks-mesa's leaning pillar 18.6 m", "make"),
    ("lime", "What grows on it", "Dripstone: icicles, curtains, pillars, terraces", "Medusa Fig, Mudmoth, Loriasel, Orestheia, Ninth Shaft, Vorannuhl, Kharraluhl, Badal", "Skyrim's are for grey caves", "make"),
    ("limed", "What grows on it", "Person crusted in lime, several poses, three thicknesses", "Medusa Fig", "", "make"),
    ("rootroof", "What grows on it", "Roots through a roof and down a wall, as a curtain, a pillar and a mat", "Turtle Gate, Orestheia, Medusa Fig, Leaning Stakes, Flintvine Halls, Oeneas, Snakeskin Hollow, Hanging Paddies, Sunken Grove, Natai, Echo Deep, Bamboo Den", "King of the Murkmire's Hist roots, 2 to 44 m long, are Hist roots: used where a Hist is near", "make"),
    ("glowcap", "What grows on it", "Glowing caps: standing, shelved on a wall, and tiny ones in a crack", "Kharraluhl, Vorannuhl, Wasp Comb, Shellcutters' Landing, Bamboo Den, Orestheia, Sawbeak Cliff, Flintvine Halls", "glowing mushroom clusters under 1.2 m are held and used; none of a man's height that glows", "make"),
    ("mould", "What grows on it", "Glowing mould on a wall, whole and rubbed dark", "Bamboo Den, Shellcutters' Landing, Vorannuhl, Kharraluhl", "", "make"),
    ("greenery", "What grows on it", "Ferns, moss, creepers and small trees where day comes in", "Sunken Grove, Ninth Shaft, Bamboo Den, Hirecan, Turtle Gate, Kharraluhl", "ferns and trees: rows of `plants`; creepers: lite/climber.py", "library"),
    # fire-vein
    ("vein", "Fire-Vein", "Glowing seam in baked rock: in a wall, a floor and a bank of peat", "Percar Scar, Glasswood, Black Mouths, Ashfall Cut, Fort Reedmoth", "", "make"),
    ("vent", "Fire-Vein", "Vent, crack or ledge with a flame standing in it", "Percar Scar, Glasswood, Black Mouths, Ashfall Cut, Fort Reedmoth", "the game's own flames, by `fires` rows", "make"),
    ("baked", "Fire-Vein", "Burnt hollow: baked black peat striped brown, hard as brick, on wall, roof and floor", "Percar Scar, Black Mouths, Ashfall Cut, Glasswood, Leaning Stakes, Black-Bone Ferry", "", "make"),
    ("plates", "Fire-Vein", "Cracked black ground in plates, and a lifted slab of crust", "Percar Scar, Glasswood, Ashfall Cut", "", "make"),
    ("saltcrust", "Fire-Vein", "Crystal crust, in clusters, coloured by its salt", "Ashfall Cut, Percar Scar, Badal, Tenmal Pits, Oeneas", "Dragonborn's geodes: one shape, wrong scale for a crust", "make"),
    ("blades", "Fire-Vein", "Standing crystal blades, wall and pillar", "Tenmal Pits, Ashfall Cut, Oeneas", "Azura's crystals: far too large", "make"),
    ("glasstrunk", "Mine-Burners", "Hollow trunk of black glass, its bark printed inside, in five heights, and the cast roots", "Glasswood", "", "make"),
    ("claychimney", "Mine-Burners", "Baked clay hill with hollow necks for smoke and air, a stair inside one", "Black Mouths, Jarecai", "red-clay-mound's hill, in its own colours", "make"),
    ("headframe", "Mine-Burners", "Charred headframe with its wheel, and galleries raised above the ground on it", "Jarecai, Kharaxos, Ninth Shaft, Old Goldseam", "Gideon's hoists (lite/hoist.py) for wheel and rope", "make"),
    ("beamhouse", "Mine-Burners", "House between burnt posts: reed and hide between the beams, slag at the foot", "Jarecai, Kharaxos, Black Mouths, Glasswood, Tusk Bend", "", "make"),
    ("everfire", "Mine-Burners", "Kiln or hearth whose fire is never let go out", "Jarecai, Kharaxos, Glasswood, Black Mouths", "", "make"),
    ("salvage", "Mine-Burners", "Salvage yard: rusted cart, rail, wheels, slag heap, smelter", "Jarecai, Kharaxos, Black Mouths, Old Goldseam, Tenmal Pits, Ashfall Cut", "smelter and carts are held", "make"),
    ("mineshrine", "Mine-Burners", "Old mine mouth kept as a shrine", "Jarecai, Kharaxos, Black Mouths, Old Goldseam", "", "make"),
    ("caughtmen", "Mine-Burners", "Figure caught in the glass of a wall", "Glasswood", "", "left"),
    # Spray-Folk
    ("clamhouse", "Spray-Folk", "Giant clam standing open on its hinge as a house, three sizes", "Seafalls", "clams of under a metre are held", "make"),
    ("hullhouse", "Spray-Folk", "Piece of a ship as a house: stern, bow, cabin", "Seafalls, Capstan House, Ka-Asei, Hollow Tide Camp", "wreck-timber owns the whole ships; ours are the Spray-Folk's cut pieces", "make"),
    ("plankwalk", "Spray-Folk", "Plank walk and steps on props against a cliff, with rope rail", "Seafalls, Tydeos, Ka-Asei, Maren Tomb, Sunken Grove", "works.jetty for the flat", "make"),
    ("earshells", "Spray-Folk", "Hundreds of ear-shells hung on cords", "Seafalls, Kelp-Mouth Cave, Capstan House", "", "make"),
    ("chartwall", "Spray-Folk", "Chart scratched inside a great shell", "Seafalls", "", "make"),
    ("capstan", "Spray-Folk", "Capstan, anchors and runners for a house or a hull", "Capstan House, Seafalls, farm-28-m87", "", "make"),
    ("netdrying", "Spray-Folk", "Nets, kelp and fish hung to dry", "Seafalls, Capstan House, Kelp-Mouth Cave, Karketa, Hollow Tide Camp, Shellcutters' Landing", "net basket, fish frame and drying net are held", "held"),
    ("seacave", "Water", "Sea cave: an arch to the sea, a landing ledge, jammed timber", "Kornakim, Southwatch Keep, Toppled Tower, Maren Tomb, Kelp-Mouth Cave, Renhu, Capstan House, Mistfall Light, Seafalls", "", "make"),
    ("coral", "Water", "Leaning coral and eel's jaspers", "Echo Deep", "Depths of Skyrim's coral, 5 to 17 m", "held"),
    # Sarpa
    ("roost", "Sarpa", "Roost of poles and hung hide on something tall, entered from above", "Winged Rock, Vorannuhl", "", "make"),
    ("deadwings", "Sarpa", "Great wing on a timber frame, sewn of feathers", "Winged Rock", "", "make"),
    ("featherpole", "Sarpa", "Feathered pole and bone standard", "Winged Rock, Vorannuhl, Sawbeak Cliff", "feather hangings are held, for walls", "make"),
    ("perch", "Sarpa", "Perch rail and hanging ladder", "Winged Rock, Vorannuhl", "", "make"),
    ("ropebridge", "Sarpa", "Rope bridge from rock to rock", "Winged Rock, Sunken Grove, Natai, Mistfall Light", "", "make"),
    # beasts
    ("sticknest", "Beasts", "Stick nest in two sizes, with what was stolen in it", "Sawbeak Cliff, Ninth Shaft, The Grey Tooth, Shellcutters' Landing", "skeever nests: straw, low", "make"),
    ("stormeggs", "Beasts", "Wamasu egg, lit and dark, and the pool they lie in", "Wamasu-Uxith", "the Argonian eggs held are .45 m", "make"),
    ("burrow", "Beasts", "Round burrow in clay or earth, ribbed by claws, with its den", "Inoio, Fort Swiftmoth, Long Blind, Broken Shell, Lujei, Snakeskin Hollow, Rormasu-Tzel, White Pits, Tusk Bend", "", "make"),
    ("trodden", "Beasts", "Floor of trodden bones and gear", "Long Blind, Broken Shell, Snakeskin Hollow, Inoio, Rormasu-Tzel", "bone piles are held", "held"),
    ("castskin", "Beasts", "Long cast snakeskin, hung and trodden flat", "Snakeskin Hollow, Inoio", "", "make"),
    ("silt", "The hollow", "Walls of banded silt or clay; wet sand; a soft floor", "Turtle Gate, Natai, Rormasu-Tzel, Hanging Paddies, Broken Shell, Sal-Axan, Black-Bone Ferry, Leaning Stakes, Flintvine Halls, White Pits", "", "make"),
    # people who use a cave
    ("camp", "People below", "Camp or cache of a band on a dry floor: beds, fire, crates, a chest", "Percar Scar, Kelp-Mouth Cave, Toppled Tower, Hollow Tide Camp, Kornakim, Maren Tomb, Mistfall Light, Ninth Shaft, Fort Swiftmoth, Southwatch Keep", "all held", "held"),
    ("hoardspot", "People below", "Hidden dry spot for a strongbox", CAVES, "strongboxes are held", "held"),
    ("landdress", "People below", "Fire, seats, rack and stores before a house or a cave mouth", "Seafalls, Glasswood, Black Mouths, Tusk Bend, Snakeskin Hollow, Winged Rock, Capstan House, Hollow Tide Camp, Long Blind", "held furniture; canopy from lite/works.py", "held"),
    # one place alone
    ("queencomb", "One place", "Wasps' comb with six-sided cells", "Wasp Comb", "", "left"),
    ("skullcave", "One place", "Skull as large as a headland", "Mistfall Light", "", "left"),
    ("crocspine", "One place", "Crocodile's backbone as a roof", "Rormasu-Tzel", "", "left"),
    ("tuskstair", "One place", "Tusk with a stair inside it", "Tusk Bend", "", "left"),
    ("beads", "One place", "Wall set with glass beads", "Aunike Crown", "", "left"),
    ("bodyhollows", "One place", "Hollows in the shape of bodies", "Leaning Stakes", "", "left"),
]
ROOMS = [
    ("Beast's den", "wamasu, snakes, haj mota, crocodiles, dreugh, hackwings, centipedes", 27), ("Cave nobody lives in", "water, roots, fungus and what they have taken", 20), ("Band's lair or cache", "smugglers, outlaws, wreckers, scavengers", 14),
    ("Burnt gallery", "Mine-Burners above, diggers or megalania below", 5), ("Home in glass, clay or burnt timber", "Mine-Burner families", 5), ("Home in a hull or a shell", "Spray-Folk", 3), ("Cave kept by a people", "the ear-shell cave, a mine-mouth shrine, a dyers' cavern", 5),
    ("Roost on a rock", "Sarpa", 2), ("Outdoor yard or landing", "whoever lives at the mouth", 12)]


def main():
    S = json.loads((HERE / "scenes.json").read_text()) if (HERE / "scenes.json").exists() else {"scenes": []}
    by = {}
    for s in S["scenes"]:
        for c in s["covers"]:
            by.setdefault(c, []).append(s["title"])
    known = {p[0] for p in PARTS}
    if bad := set(by) - known:
        raise SystemExit(f"covers names no part: {bad}")
    want = [p for p in PARTS if p[5] != "left"]
    have = [p for p in want if p[0] in by]
    uses = lambda p: len([q for q in p[3].split(", ") if q])
    a, b = sum(uses(p) for p in have), sum(uses(p) for p in PARTS)
    T = ["# Wild Deep: what the 64 places ask, and how the kit answers", "",
         "*Written by `python cities/show-wild-deep/coverage.py` from the table in that file and from `scenes.json`. Change those, not this page.*", "",
         f"**{len(have)} of {len(want)} parts stand in a scene: {100*len(have)/len(want):.0f} in 100.** Counted by how often places ask, {a} of {b} asks: {100*a/b:.0f} in 100, with the parts left for one place counted as not covered.", ""]
    for g in dict.fromkeys(p[1] for p in PARTS):
        T += [f"## {g}", "", "| Part | Places | Which | Held or in a library already | We | Scene |", "| --- | --- | --- | --- | --- | --- |"]
        for p in PARTS:
            if p[1] == g:
                w = p[3] if uses(p) < 22 else f"nearly every place with an underground: {', '.join(p[3].split(', ')[:6])} and {uses(p)-6} more"
                T.append(f"| {p[2]} (`{p[0]}`) | {uses(p)} | {w} | {p[4] or 'nothing'} | {dict(make='make it', library='call the library', held='use the held pieces', left='left for the place')[p[5]]} | {'; '.join(by.get(p[0], [])) or ('' if p[5] == 'left' else 'none yet')} |")
        T.append("")
    T += ["## Rooms and spaces, and who uses them", "", "| Kind | Who | Places |", "| --- | --- | --- |", *[f"| {a} | {b} | {n} |" for a, b, n in ROOMS], ""]
    OUT.write_text("\n".join(T))
    print(f"{len(have)}/{len(want)} parts, {a}/{b} asks")
    return 100*len(have)/max(len(want), 1) >= 85


if __name__ == "__main__":
    sys.exit(not main())
