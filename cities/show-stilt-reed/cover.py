"""python cities/show-stilt-reed/cover.py     Counts what the scenes cover of what the 74 places ask, and writes docs/identities/stilt-reed/requirements.md.

One row a part: its name, how it is met (make, held, library, place), its scenes, the places that ask for it, and what it is. Change the rows here, not the page.
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
D = ROOT/"docs/identities/stilt-reed"
# id | how | scenes | places | what. Scenes: W weir, B bone post and ribs, C the coast's steps, H harbour corner, G burnt gallery, L lake table.
ROWS = """
round pile, single, leaning, rotted, with its tide line|make|WCHBG|lilmoth blackrose truowa archon soulrest yulca inoja umpholo delta-ferry karketa olvani nundi julo outpost-m18-m84 outpost-m14-m89 outpost-m25-m90 lujei lujei-ferry mine-5-m64 farm-6-m97 outpost-m2-m79 naxan salaxul xi-inou estate-16-m108 farm-15-m111 oju|posts of any length under anything, with braces
pile cluster and braced bent under a house|make|WC|lilmoth blackrose truowa yulca inoja nundi delta-ferry umpholo olvani farm-6-m97 mine-5-m64|four to nine posts tied with rails and braces
whole trunk post with bark, sound, wormed or fallen|make|HCL|truowa tribal-camp-4-m91 outpost-6-m65 logging-camp-m20-m107|thick as a person, the legs of a floor or a rack
carved post: grave-stake, house post, totem, oar|make|CB|nundi lujei-ferry outpost-m2-m79 outpost-6-m65 outpost-m7-m77 outpost-m21-m74 tribal-camp-28-m76 abandoned-village-m10-m100 abandoned-village-9-m97 abandoned-village-m4-m109 lilmoth jarecai|one post, its carving in bands down its length, in four lengths
deck, square and half, with an edge and joists|make|WCHBGL|lilmoth blackrose truowa archon yulca korydon gul-tej lujei outpost-m14-m89 outpost-m25-m90 outpost-m20-m77 karketa olvani nundi umpholo farm-6-m97 kharaxos salaxul abandoned-village-2-m104 inoja tribal-camp-m12-m74 naxan|boards on joists on a 2.4 m grid
deck round a post or a trunk, round deck|make|WB|korydon oju outpost-m13-m79 outpost-m15-m73 outpost-m15-m112 outpost-m21-m74 farm-15-m111 truowa|a ring of boards round a hole
deck with a hole: a hatch, a stair, a hoist|make|WCHL|truowa nundi lilmoth blackrose inoja outpost-m13-m79 tribal-camp-9-m83 lujei outpost-m25-m90 umpholo archon|the same deck with one square left out and trimmed
plank walk, straight and rising, with and without a rail|make|WCHBG|lilmoth blackrose yulca lujei umpholo nundi outpost-m14-m89 outpost-1-m67 sal-axan delta-ferry olvani karketa abandoned-village-m10-m100 outpost-m13-m96 farm-15-m111 farm-6-m97 lujei-ferry abandoned-village-2-m104 xi-inou fort-silvermoth korydon truowa|1.8 or 1.2 wide in lengths of 2.4 and 4.8
rope bridge, whole and cut|make|WB|fort-silvermoth oju tribal-camp-12-m71 lighthouse-9-m114 korydon lilmoth blackrose|a sagging walk hung on four ropes
broken and tipped deck and walk|make|C|lilmoth abandoned-village-m10-m100 abandoned-village-2-m104 korydon abandoned-village-m4-m109|the same pieces with boards gone, laid at a tilt
stair of planks between decks|make|WCHBGL|lilmoth truowa outpost-m13-m79 outpost-m15-m73 outpost-m21-m74 archon blackrose farm-6-m97 naxan korydon tribal-camp-9-m83 outpost-m15-m112 oju abandoned-village-2-m104 kharaxos|rises of 1.2 and 2.4
stair wound round a post or a mast|make|B|outpost-m13-m79 outpost-m15-m73 outpost-m15-m112 korydon oju outpost-m13-m96 oeneas|treads pinned into the post
ladder, and pegs up a post|library|WCB|lilmoth blackrose tribal-camp-9-m83 outpost-m16-m87 truowa outpost-m14-m89 yulca|works.ladder
landing and jetty with mooring posts|library|WCHB|karketa olvani salaxul naxan nundi xi-inou delta-ferry lujei-ferry outpost-1-m67 lighthouse-9-m114 farm-6-m97 fort-willowmoth inoja outpost-m15-m112 outpost-m11-m102 outpost-m18-m84 outpost-m25-m90 tribal-camp-9-m83 jarecai soulrest archon blackrose tei-kur oju myroleon kharaxos|works.jetty with our own mooring post
house shell with reed walls, square, with a hipped roof|make|C|lilmoth blackrose yulca karketa olvani umpholo nundi delta-ferry xi-inou naxan outpost-m21-m74 farm-6-m97 farm-22-m104 farm-14-m112 julo abandoned-village-9-m97 abandoned-village-m4-m109 abandoned-village-2-m104 estate-16-m108 mine-5-m64 outpost-m2-m79 logging-camp-m20-m107 yalugo hirecan|4.8 or 7.2 wide by 4.8 to 12 long
house shell, low and round-backed, roof nearly to the water|make|W|outpost-m18-m84 outpost-m14-m89 outpost-m25-m90 julo outpost-m16-m87 yalugo outpost-1-m67|an oval plan and a hull of thatch
round house shell of reed or wattle|make|WB|korydon oju farm-15-m111 oeneas outpost-m15-m112 umpholo tribal-camp-4-m91 abandoned-village-2-m104 blackrose|6.0 and 7.2 across
narrow tall house, a room to a floor|make|WCL|truowa outpost-m14-m89 blackrose lilmoth archon hirecan|five fronts with a shared stair, from 4.2 by 5.4
house shell with plaster, rose, white and ochre|make|CL|lilmoth truowa farm-15-m111 archon soulrest|the square shell with plastered walls and a shell band
round hut of hide on a frame|make|B|outpost-m13-m79 outpost-m15-m73 outpost-m13-m96 outpost-m15-m112 tribal-camp-9-m83|a drum, 5.4 across, set on a post or the ground
eel-skin, split bamboo and shell facings for the same frames|make|WB|lujei gul-tej sal-axan|the wall's facing is one setting of the shell
tiled hip roof with curling finial|make|L|truowa|lake.tiles, plain or striped, over matching rooms
crane house over the water|make|L|truowa|lake.crane_house with open trapdoor, working ledge and hoist
drinking house over a landing|make|L|truowa|lake.taproom with a counter, keg stands and a pair of benches
thatch roof: hipped, cone, hull, long and bent, with holes|library|WC|lilmoth naxan karketa outpost-m18-m84 toklea oeneas myroleon umpholo nundi olvani estate-16-m108 outpost-1-m67 farm-14-m112 tei-kur yalugo abandoned-village-m10-m100 abandoned-village-9-m97 delta-ferry|cover.thatch on our own shapes
smoke cap, smoke hole and stove pipe|make|WB|outpost-m18-m84 naxan outpost-m15-m73 outpost-m13-m96 toklea karketa|a small roof over a gap in the ridge
reed door, hide door flap, shutter, window with a reed blind|make|WCBHG|lilmoth blackrose outpost-m19-m103 karketa umpholo olvani nundi outpost-m15-m73 truowa yulca archon delta-ferry gul-tej naxan outpost-m2-m79 abandoned-village-m10-m100|one leaf, one opening size
floor hatch, open, shut and nailed|make|WC|nundi inoja outpost-m13-m79 tribal-camp-9-m83 outpost-m25-m90 lujei fort-silvermoth salaxul|1.2 square
room with a water floor: ledge, pool shut in by posts|make|W|outpost-m14-m89 lujei sal-axan outpost-m18-m84 korydon|a ledge round open water under a house
porch, gallery and eave post|make|WC|farm-15-m111 lujei tribal-camp-9-m83 lilmoth blackrose oju truowa xi-inou|a strip of deck under the eave
wattle weir and fish-maze, five heights|make|W|outpost-m14-m89 outpost-m18-m84 outpost-m25-m90 outpost-m20-m77 yulca abandoned-village-m4-m109 gul-tej|a curved fence in the water
pen of posts for gars and guar|make|W|gul-tej outpost-m14-m89 farm-15-m111 farm-14-m112 umpholo tribal-camp-m7-m80|the wattle fence in a ring
fish rack, net rack, smoke rack|make|WCB|karketa sal-axan salaxul outpost-m25-m90 outpost-m18-m84 outpost-1-m67 tribal-camp-9-m83 olvani outpost-m14-m89 lujei delta-ferry|poles in a frame with lines
eel trap, float, basket on a line|make|WC|abandoned-village-m4-m109 outpost-m20-m77 yulca outpost-m14-m89 outpost-m18-m84 lilmoth|a woven cone
net tent slung between masts|make|H|olvani soulrest yulca abandoned-village-9-m97 tribal-camp-19-m79|a net over any four corners
salt pan, dye line and long wet cloth|make||karketa|the coast's trade yard
rowing boat, canoe, reed boat|library|WCHBL|lilmoth blackrose truowa yulca archon oju lujei xi-inou delta-ferry estate-16-m108 lujei-ferry outpost-m15-m112 outpost-m7-m77 salaxul nundi|works.boat
hedge of sharpened stakes, burnt or bare|make|BG|outpost-m2-m79 outpost-m7-m77 jarecai kharaxos outpost-m15-m73 farm-15-m111 outpost-1-m67 tribal-camp-m7-m80 outpost-1-m75|straight, curved and leaning runs, with a gap that has to be stepped round
fence of spears, wicker and hide|make|B|tribal-camp-m9-m70 outpost-28-m86 tribal-camp-m12-m74 tribal-camp-m22-m83|spears in the mud with cloth and shields tied on
storm mast of black bone, five sizes of joint|make|B|outpost-m15-m73 outpost-m13-m79 outpost-m7-m77|tail bones pinned end to end, curled at the tip
bone post with a rubber collar, five heights|make|B|outpost-m13-m79 outpost-m15-m73|leg bones bound together
rib, five sizes, spine and jaw|make|B|tribal-camp-9-m83 karketa outpost-m13-m96 lighthouse-9-m114 tribal-camp-m12-m74|one curved bone at any size: a rib, a jaw, a tusk
hide room between ribs, hide shelter, lean-to tent|make|B|tribal-camp-9-m83 tribal-camp-12-m71 tribal-camp-m2-m71 tribal-camp-m7-m80 tribal-camp-m9-m70 tribal-camp-19-m79 outpost-1-m75 outpost-28-m86 tribal-camp-m22-m83 tribal-camp-m12-m74|hide laced over any frame
drying frame with a stretched hide|held|B|outpost-m20-m77 outpost-m13-m96 tribal-camp-19-m79 outpost-m16-m87 tribal-camp-m22-m83 lujei naxan|the table's hide frame
hanging trophies: arms, shields, bones on cords|make|B|tribal-camp-28-m76 tribal-camp-m12-m74 tribal-camp-m9-m70 tribal-camp-12-m71 outpost-1-m75|a bar with cords; the arms are held
trained willow hedge and willow warrior|make|B|outpost-m21-m74 fort-willowmoth|living withies trained between stakes
feathered pole, great wing|place||tribal-camp-12-m71|left for Winged Rock
gallery bay in burnt props, straight, turn, end, two high|make|G|jarecai abandoned-village-m10-m100 outpost-m19-m103 outpost-m16-m87 outpost-m11-m102 kharaxos outpost-m13-m96|slanting props with a cap, 2.4 m to a bay
reed panel between props|make|G|jarecai kharaxos outpost-m16-m87|the reed wall in a frame
winding stair in a timber casing|make|G|outpost-m15-m112 outpost-m11-m102 jarecai|a stair round a post inside boards
fire basket and headframe|make|G|jarecai kharaxos outpost-m11-m102|an iron basket hung over a shaft
great burnt wheel|place||kharaxos|the imperial-workings lane has the wheel
drowned villa: wall, column, upper window, broken roof|make|C|lilmoth umpholo estate-16-m108 archon soulrest outpost-1-m75 blackrose|a storey of rose plaster over brick, cut at any height
stair through a floor into a wet room|make|CHW|lilmoth archon blackrose estate-16-m108 umpholo salaxul|the hatch and the stair over water
brick arcade bay, with an upper and a lower door|make|H|archon estate-16-m108|4.8 m to a bay, a road on its roof
water stair and quay edge of white stone|make|H|archon soulrest lilmoth|steps that go on under the water
pale lamp stone under water, bench and shrine on the harbour floor|make|H|archon lilmoth|three small stones
upturned hull as a house|make|H|soulrest mir-xal salaxul yulca olvani|a boat of 9 to 14 m keel up on posts
hull side as a wall, ship's timber house|make|H|mir-xal soulrest yulca outpost-m20-m77|ribs and strakes in runs
mast with a yard, leaning|make|H|olvani outpost-m20-m77 soulrest yulca mir-xal|a tarred mast in three lengths
slipway of logs and winding-wheel|make|H|mir-xal soulrest estate-16-m108|logs on sleepers, a capstan with a walk
crane, hoist and hanging hook|library|HL|truowa inoja archon soulrest karketa|hoist.py and craft
white ruined column and plinth|make|HC|soulrest archon lilmoth umpholo mir-xal|drums, standing and fallen
burnt ground with fire in it|make|H|soulrest outpost-m11-m102 jarecai outpost-m19-m103|a bank of glowing peat
lamp post, lamp line, cage of torchbugs|make|WCHBL|outpost-m2-m79 truowa delta-ferry xi-inou outpost-m16-m87 lilmoth archon lujei-ferry oju|wares.lantern on our own pole
chimes, copper gutter, metal rope|make|W|korydon toklea oeneas myroleon outpost-m25-m90 outpost-m14-m89|copper tubes on a ring; the kothringi lane has the stone
fence across an opening, with a door from elsewhere|make|C|tribal-camp-m2-m71 tribal-camp-m7-m80 lighthouse-9-m114 abandoned-village-m10-m100 outpost-m11-m102|squatters' boards over a gap
cellar of baked clay, clay shaft|make|B|outpost-m13-m79 delta-ferry outpost-m15-m73 lujei outpost-m16-m87 tribal-camp-4-m91 korydon yalugo|a round room of ringed clay with a hatch in its roof
market stall and shop counter|library|WCHL|lilmoth blackrose truowa archon soulrest gul-tej karketa salaxul sal-axan naxan tribal-camp-9-m83 kharaxos mir-xal korydon inoja|works.canopy over a counter of ours
smithy: forge, anvil, benches|held|H|lilmoth truowa archon soulrest blackrose fort-silvermoth fort-willowmoth kharaxos korydon toklea jarecai mir-xal outpost-m7-m77|the held stations under any roof
hearth of clay and smoke hood|make|WCBG|delta-ferry tei-kur outpost-m15-m73 outpost-m13-m96 xi-inou farm-6-m97 naxan umpholo tribal-camp-9-m83 salaxul lujei|a clay tray on a floor of boards
hammock and hide sling bed|make|WBCH|tribal-camp-9-m83 oju naxan farm-14-m112 outpost-m15-m112 outpost-1-m67 blackrose|two posts and a net
bunk in a frame, berth|make|CBH|outpost-m2-m79 yulca xi-inou lujei-ferry fort-willowmoth logging-camp-m20-m107 lilmoth|a built ledge that takes the pallet
spear rack, bridle pegs, net wall|make|WB|outpost-m14-m89 outpost-28-m86 tribal-camp-m9-m70 outpost-m18-m84 outpost-m13-m79 delta-ferry|pegs in a rail; the arms are held
bench, seat and table of a people's own make|make|WCBHG|lilmoth blackrose outpost-m13-m79 tribal-camp-9-m83 outpost-m18-m84 archon soulrest jarecai|cut from the same boards, bone and hull timber
beds, tables, shelves, jars, baskets, lamps|held|WCBHGL|lilmoth blackrose archon soulrest truowa yulca umpholo delta-ferry nundi karketa naxan oju olvani outpost-m18-m84 outpost-m14-m89 outpost-m25-m90 outpost-m13-m79 outpost-m15-m73 tribal-camp-9-m83|kits/core/furnish/table.json
loose things on every top|held|WCBHGL|lilmoth blackrose archon soulrest truowa yulca umpholo delta-ferry nundi karketa naxan oju olvani outpost-m18-m84 outpost-m14-m89 outpost-m25-m90 outpost-m13-m79 outpost-m15-m73 tribal-camp-9-m83|kits/core/furnish/held.json
haj mota shell wall|place||abandoned-village-2-m104|left for Broken Shell
bell of shed skin|place||outpost-m16-m87|left for Standing Skins
hide lantern as large as a barn|place||xi-inou|left for Xi-Inou
wooden clam, frog chamber|place||farm-14-m112|left for Singing Farm
house on its side, earth slab|place||abandoned-village-9-m97|the square shell laid over; the slab is the place's
ship on a cradle|place||mir-xal|the wreck-timber lane has the ship
giant cypress foot with a sawn notch|place||logging-camp-25-m63|the spore-tree lane has the tree; a bunkhouse of ours stands in it
leaning giant trunk with huts|place||outpost-6-m65|the root lane has the trunk; our huts stand on it
sail of crocodile hides|make|B|outpost-m20-m77|the hide cloth between two masts
""".strip().splitlines()
NAMES = dict(W="the weir", B="the bone post and the ribs", C="the steps over the drowned town", H="the harbour corner", G="the burnt gallery", L="the lake table")
ROOMS = [
    ("living room of a house", "a family of three to six: sleep, eat, mend, keep the door", "hearth or lamp, berths, one table, stores, the thing they are proud of"),
    ("workroom over or under water", "whoever cuts, nets, tans or rears", "pool or trap, bench, pegs, racks, wet floor"),
    ("tavern and hostel", "travellers, crews, a cook", "counter, fire, long tables, bunks or hammocks"),
    ("shop and trader's store", "one trader and who buys", "counter with room before it, shelves, the trade's own signs"),
    ("smithy and yard", "a smith", "held stations under a roof, water, fuel"),
    ("round hut of a post", "one or two guards or hunters", "sling bed, spear rail, no metal among the Hutan-Tzel"),
    ("camp under something dead", "a band of six to eight", "hides, a fire, captured arms, a leader's place apart"),
    ("wet room in a drowned house", "divers, thieves, whatever came in", "tide line, what floats, one dry ledge with something on it"),
    ("vault and flooded store", "dockers, swimmers", "sealed jars above, live shellfish and metal below"),
    ("hull house", "one family in half a ship", "ribs overhead, lockers, a hammock, a stove"),
    ("gallery", "families along a covered street", "doors both sides, stripes of light, a fire basket"),
    ("cellar of clay", "nobody long", "jars, leeches, a box forgotten"),
    ("landing, yard and deck out of doors", "everyone", "racks, boats, stalls, a seat, a lamp"),
]


def main():
    P = {m[1] for m in re.finditer(r"^### .*\(`([^`]+)`\)(?! \(ALREADY)", (D/"places.md").read_text(), re.M)}
    rows, seen = [], set()
    for r in ROWS:
        name, how, sc, places, what = r.split("|")
        ids = places.split()
        if bad := set(ids)-P:
            raise SystemExit(f"{name}: no such place {bad}")
        seen |= set(ids)
        rows.append((name, how, sc, ids, what))
    asked = [r for r in rows if r[1] != "place"]
    a, b = sum(bool(r[2]) for r in rows), sum(len(r[3]) for r in rows if r[2])
    n, m = len(rows), sum(len(r[3]) for r in rows)
    T = ["# What the stilt-reed places ask for", "", "*Written by `python cities/show-stilt-reed/cover.py`. Change its rows, not this page.*", "",
         f"{len(P)} places were read whole (two more are already built). They ask for {n} kinds of part. The six scenes use {a} of them: **{100*a/n:.0f} in 100** of the kinds, and **{100*b/m:.0f} in 100** when each kind is counted once for every place that asks for it. {n-len(asked)} belong to one place alone and are left for it.", "",
         f"Places that no row here serves: {', '.join(sorted(P-seen)) or 'none'}.", "", "## Parts", "", "| Part | Places | Met by | Scenes | What it is | Which places |", "| --- | --- | --- | --- | --- | --- |"]
    W = dict(make="we make it", held="held already", library="the shared library", place="left for the place")
    for name, how, sc, ids, what in sorted(rows, key=lambda r: -len(r[3])):
        T.append(f"| {name} | {len(ids)} | {W[how]} | {', '.join(NAMES[c] for c in sc) or 'none'} | {what} | {', '.join(ids)} |")
    T += ["", "## Rooms and spaces", "", "| Kind | Who uses it | What makes it |", "| --- | --- | --- |", *(f"| {x} | {y} | {z} |" for x, y, z in ROOMS), ""]
    (D/"requirements.md").write_text("\n".join(T))
    print(f"{n} parts, {a} shown ({100*a/n:.0f}), weighted {100*b/m:.0f}; unserved: {sorted(P-seen)}")


if __name__ == "__main__":
    main()
