"""python cities/show-woven-floating/needs.py     The parts the lane's 34 places ask for, who asks, where each comes from and which scene shows it. Writes docs/identities/woven-floating/requirements.md and prints the share covered."""
from pathlib import Path

OUT = Path(__file__).resolve().parents[2]/"docs/identities/woven-floating/requirements.md"
SCENES = dict(R="reed-island", B="book-bells", L="leviathan-camp", N="lantern-inn", T="tower-and-shell")
# part | from: make, library, held | how | scenes | places
P = [
 ("Building", [
  ("long house of bent poles under thatch, in bays, straight", "make", "`woven.run`", "R", "uluo luntoc outpost-1-m67 outpost-m14-m89 outpost-m3-m60 siluo seafalls hixinoag"),
  ("the same bent round a curve, or growing wider and taller along its length", "make", "`woven.run`, a path and a width at each point", "L", "siluo amalaja outpost-1-m67 inoio"),
  ("round house: dome", "make", "`woven.round`, profile `dome`", "R", "uluo outpost-7-m69 tribal-camp-4-m91 outpost-9-m85 korydon siluo"),
  ("round house: steep cone", "make", "profile `cone`", "T", "uluo surkina xibcan fort-gysilla tapauo"),
  ("round house: upturned basket, wide at the shoulder", "make", "profile `basket`", "T", "outpost-m22-m98 korydon outpost-7-m69 outpost-9-m85"),
  ("slender tower that flares or leans", "make", "profile `quill`, with a lean", "B", "icalca outpost-m23-m80 uluo"),
  ("round lantern of lit hide", "make", "profile `lantern`, skin `hide`", "N", "xi-inou"),
  ("steep dome scaled with shell, going down into the water", "make", "profile `dome`, skin `shell`", "T", "sal-axan seafalls shalaia"),
  ("low cone of thatch on a foot of stone, clay or stakes", "make", "profile `cone` on `woven.stakes` or the other lane's plinth", "T", "surkina siluo tribal-camp-4-m91"),
  ("thatch that runs down into the water, or a slumped mouth", "make", "`woven.run` with a half section and state `rotted`", "L", "outpost-m18-m84 siluo fort-gysilla"),
  ("skin of hide stretched over ribs, seams and lashings", "make", "skin `hide`", "L N", "inoio xi-inou tribal-camp-m16-m82"),
  ("skin of turf over wattle, one side only", "make", "`woven.bank`, skin `turf`", "L", "tribal-camp-m16-m82 farm-28-m89"),
  ("skin of woven panels in two colours, folded or flat", "make", "skin `woven`, pleated by a setting", "B", "outpost-m23-m80 tei-kur icalca outpost-7-m69"),
  ("ribs of giant bone in place of poles", "make", "`woven.run` with `ribs='bone'`", "L", "inoio amalaja karketa"),
  ("frame of bundled reed or bent pole seen inside, with purlins and lining", "make", "`woven.inside`", "R T L", "uluo luntoc outpost-1-m67 outpost-m22-m98 surkina siluo sal-axan outpost-7-m69 amalaja"),
  ("ring of sleeping shelves or ledges up a round wall", "make", "`fittings.ring_shelf`", "T", "surkina xibcan outpost-m22-m98 outpost-m23-m80 tapauo"),
  ("stair or ramp winding round a round wall, inside or outside", "make", "`fittings.round_stair`", "T", "surkina fort-gysilla xibcan outpost-m23-m80 korydon outpost-9-m85"),
  ("door mouth: hood, jambs, woven leaf, round or square", "make", "`woven.mouth`, `woven.leaf`", "R B L N T", "uluo siluo shalaia luntoc surkina icalca xibcan outpost-m22-m98 outpost-m23-m80 tribal-camp-m16-m82"),
  ("window of open weave, a slit with a flap, a smoke hole with a cap", "make", "`woven.window`, `woven.cap`", "R B T L", "icalca uluo surkina tribal-camp-m16-m82 korydon outpost-m18-m84 tapauo"),
  ("legs of slanting stakes under a house", "make", "`woven.stakes`", "T", "siluo outpost-m22-m98 outpost-m18-m84 surkina"),
  ("leaf-shaped vane or finial over a hall", "make", "`woven.vane`", "R", "uluo siluo surkina"),
  ("open screen of cane, weave or painted hide", "library", "`works.screen`; painted: `paint.panel`", "B R", "yina icalca seafalls karketa uluo xibcan"),
  ("wall of standing sedge with corners, doorways, cut ends", "make", "`fields.sedge`", "T", "outpost-m3-m60 outpost-1-m67 uluo"),
  ("curved fence or two arms of stakes and wattle in the water", "library", "`cover.wattle` along a curve, by `fields.weir`", "T", "outpost-m14-m89 outpost-m22-m98 amalaja sal-axan outpost-1-m67"),
 ]),
 ("Afloat", [
  ("ground of cut reed with a curled edge, any outline: new, old, wet", "make", "`afloat.ground`", "R", "uluo luntoc tapauo outpost-9-m85"),
  ("raft of poles or bundles in five sizes, round or square", "make", "`afloat.raft`", "B N", "icalca yina xibcan xi-inou hixinoag tapauo inoio lujei-ferry xi-inou"),
  ("well through the floor, seen from above and below, with a lid and a ladder", "make", "`afloat.well`", "R B", "uluo outpost-m22-m98 xi-inou sal-axan outpost-m14-m89 icalca truowa"),
  ("arched reed bridge, and planks from raft to raft", "make", "`afloat.bridge`", "R B", "uluo icalca nemeon outpost-7-m69 korydon"),
  ("landing or slip cut into the edge", "library", "`works.jetty`; `afloat.ground` with a notch", "R N", "uluo xi-inou inoio lujei-ferry truowa outpost-m18-m84 sal-axan"),
  ("mooring: stake, rope, stone anchor, long root", "make", "`afloat.moor`", "R B N", "uluo outpost-9-m85 xi-inou icalca nemeon yina"),
  ("underside: ropes, hung nets and jars, trailing roots", "make", "`afloat.under`", "R", "uluo outpost-9-m85 xibcan"),
  ("floating bed of rice or herbs", "make", "`afloat.bed`, the plants by `plants` rows", "R", "uluo tapauo surkina yina"),
  ("reed boat with curled ends, whole and rotten", "make", "`afloat.boat`", "R N", "uluo amalaja truowa xi-inou nemeon hixinoag"),
  ("plank boat, punt, ferry raft", "library", "`works.boat`, `afloat.raft` with a sweep", "N", "inoio lujei-ferry truowa xi-inou hixinoag"),
  ("house on a raft with a hooped cabin", "make", "`woven.run` on `afloat.raft`", "N", "nemeon yina hixinoag xi-inou"),
  ("lamp low on the water: on a float, a stake, a mast", "make", "`fittings.float_lamp`", "R N", "uluo xi-inou lujei-ferry sal-axan"),
  ("tall mark to steer by: a mast with hung shell and cloth", "make", "`fittings.mast`", "R", "uluo luntoc lujei-ferry"),
 ]),
 ("Under the water and the ground", [
  ("clay bell full of air, outside and inside, one with an open foot", "make", "`bells.bell`", "B", "icalca"),
  ("woven sleeve stair sealed with sap, whole and torn", "make", "`bells.sleeve`", "B", "icalca outpost-m23-m80"),
  ("dry ledge round open water in a room", "make", "`fittings.ledge`", "T", "sal-axan outpost-m14-m89 amalaja outpost-9-m85"),
  ("earth burrow or pit with a trodden floor", "library", "the wild-deep lane's cave; the joint is `woven.mouth` on a bank", "L", "tribal-camp-m16-m82 inoio tribal-camp-4-m91 outpost-m3-m60 siluo tei-kur"),
 ]),
 ("Colour and marks", [
  ("painted planes in a people's colours, on hide, reed or board", "make", "`paint.planes`", "B", "icalca yina xibcan tei-kur hixinoag"),
  ("razor raft: a rider's painted blade, on the water or stood on end", "make", "`paint.blade`", "B", "xibcan yina"),
  ("painted figure panel, lit from behind", "make", "sheet `WrSkin`, five figures", "N", "xi-inou tei-kur"),
  ("strings of shell, bone, bells", "make", "`fittings.strings`", "R B L", "seafalls uluo korydon icalca shalaia outpost-m18-m84"),
 ]),
 ("Work and living", [
  ("fish rack, from a man's height to a tree's, in rows", "make", "`fittings.rack`; the held rack is 2 m and Nordic", "R L", "uluo luntoc outpost-m18-m84 outpost-m14-m89 outpost-m25-m90 karketa sal-axan outpost-1-m67 tribal-camp-4-m91 outpost-m22-m98 yina"),
  ("hide rack and stretched hides", "held", "`tanning rack`, `hide frame`; hung hide `wares.cloth`", "L", "tribal-camp-m16-m82 inoio farm-28-m89 tribal-camp-4-m91"),
  ("clay hearth in a reed floor, with its smoke hole", "make", "`fittings.hearth`", "R L N T", "luntoc xi-inou surkina tei-kur uluo outpost-m22-m98 outpost-1-m67 inoio nemeon"),
  ("hammock between two poles", "make", "`fittings.hammock`; the held one is 3.84 m long and has its own frame", "R N", "tapauo yina outpost-1-m67 nemeon outpost-7-m69"),
  ("mat bed on a reed or cane bench; bunk between two ribs", "make", "`fittings.berth`", "R L N T", "luntoc siluo inoio xi-inou outpost-m14-m89 uluo sal-axan outpost-m3-m60 outpost-m22-m98"),
  ("counter of bundled reed or cane", "make", "`fittings.counter`", "R N", "uluo xi-inou outpost-m18-m84 yina siluo nemeon"),
  ("shelf hung on ropes, book shelf that fits a round wall", "make", "`fittings.hung_shelf`, `fittings.round_shelf`", "B T", "icalca xibcan uluo sal-axan"),
  ("reading seat and desk", "make", "`fittings.round_desk`; `woven chair` is held", "B", "icalca yina"),
  ("table low to the floor, seats on the floor", "make", "`fittings.low_table`; the held tables are 0.8 m", "R N", "uluo siluo xi-inou tei-kur luntoc"),
  ("jars, baskets, sacks, nets, floats", "held", "`table.json`: murk jar, wicker basket, net basket, rope coil", "R B L N T", "uluo luntoc siluo surkina tapauo outpost-m22-m98 inoio xi-inou"),
  ("loose things to take: darts, poisons, fish, shells, books, tools", "held", "`held.json`, `measures.jsonl`", "R B L N T", "uluo luntoc icalca xi-inou sal-axan tribal-camp-4-m91 siluo outpost-m22-m98 yina"),
  ("eel trap, fish basket, creel", "make", "`fittings.creel`", "R N T", "xibcan siluo tapauo outpost-9-m85 outpost-m22-m98"),
  ("net hung to dry on poles", "make", "`fittings.net`", "R T", "uluo truowa sal-axan seafalls outpost-1-m67"),
  ("curtain or partition of hide or mat", "library", "`wares.cloth`, `cover.mat_over`", "L R", "tribal-camp-m16-m82 uluo inoio"),
  ("leaning rack of whole trunks hung with meat; smoke pots", "make", "`fittings.rack`, kind `trunk`", "L", "tribal-camp-4-m91"),
 ]),
 ("Set pieces", [
  ("leviathan's or serpent's skull", "make", "`bones.skull`", "L", "inoio tribal-camp-m16-m82"),
  ("whale's jaw set up as an arch; street-long wet cloth", "make", "`bones.jaw`; cloth `wares.cloth`", "", "karketa inoio"),
  ("rack or arm in twelve rows round a hearth", "make", "`fittings.rack` set in a ring", "", "luntoc tapauo"),
  ("drowned house of another people used by this one", "library", "velothi, kothringi and Imperial lanes; ours is the raft over it", "", "yina luntoc nemeon outpost-m22-m98"),
 ]),
]
ALONE = [("Seafalls", "ship's stern, bow and cabin as houses (wreck-timber); giant clam house in three sizes"), ("Shalaia", "the hill of shell itself and its striped wall; its rooms are a dome with skin `shell` seen from inside"),
 ("Lujei Ferry", "the seventeen carved oars"), ("Tapauo", "the straw figure's hat, arms and coat of a hundred garments; its body is `woven.round`"), ("Ropewalk", "the wall of coiled cable"),
 ("Siluo", "the centipede's head with its lamps and feelers"), ("Hixinoag", "half houses of four other towns"), ("Tei-Kur", "the standing loom with a wall growing from it"), ("Basket Willow", "the living willow (root-canopy)"),
 ("Fort Gysilla", "the mountain of thatch: many coats of `woven.round`, and the ramps through it"), ("Truowa", "the wooden table over the harbour (stilt-reed)"), ("Korydon", "the pillars, the metal rope and the hung decks (kothringi)"), ("Fly Racks", "the red haze (an effect of the game's side)"), ("Amalaja", "the three rings of inward poles")]
ROOMS = [("hall where a people meets", "Uluo's moot hall, Thatched Reach, Xibcan, Creel Ford", "elder, council, whoever comes", "tunnel or cone; open middle, hearth, seats along both walls, a well"),
 ("home of one family", "Uluo, Siluo, Sunken Grove, Surkina, Fly Racks, Luntoc", "2 to 6 sleepers", "dome or hump; berths along the wall, hearth or lamp, a low table, stores"),
 ("inn or travellers' house", "Xi-Inou, Uluo, Surkina, Seafalls", "keeper, cook, guests", "bunks round a lamp, counter, pot"),
 ("reading room and library", "Icalca, Yina, Xibcan's loft", "one scholar", "round shelves, one seat, one lamp"),
 ("shop at a door or a landing", "Uluo, Yina, Nemeon, Shellcutters' Landing", "one trader", "counter of reed, wares behind"),
 ("workshop over or in the water", "Sal-Axan, Shellcutters' Landing, Gar Pens", "jewellers, cutters, fishers", "ledge round open water, benches, clam baskets"),
 ("hunters' long gallery", "Long Blind, Inoio, Fly Racks", "a family of hunters", "berths between ribs, curtains, racks, hides"),
 ("cook-house", "Uluo, Amalaja, Tall Sedge", "a cook", "hearth under a smoke hole, racks, jars"),
 ("landing", "Uluo, Xi-Inou, Lujei Ferry", "raft-masters, fishers", "boats, mooring stakes, nets, creels, a stall"),
 ("drying yard", "Luntoc, Tall Sedge, Uluo", "the whole people", "racks, stooks, mats, smoke"),
 ("garden afloat", "Uluo, Tapauo", "the whole people", "beds, planks between them, a seat"),
 ("under the town", "Uluo, Icalca, Basket Willow", "swimmers", "ropes, anchors, hung jars and nets")]


def main():
    from collections import Counter
    rows = [(g, *r) for g, R in P for r in R]
    wide = [r for r in rows]
    shown = [r for r in wide if r[4].strip()]
    by = Counter(s for r in shown for s in r[4].split())
    ask, met = (sum(len(set(r[5].split())) for r in q) for q in (wide, shown))
    o = ["# Woven reed and floating villages: what the kits must hold", "", "*Written by `python cities/show-woven-floating/needs.py`. Change that, not this page.*", "",
         f"The places ask for {len(wide)} parts that more than one place, or one of the owner's named set pieces, needs. The five scenes show {len(shown)} of them, **{100*len(shown)/len(wide):.0f} in 100**; counted by how often a place asks for one, {met} of {ask}, {100*met/ask:.0f} in 100.", "",
         "Scenes: "+", ".join(f"**{k}** `{v}` ({by[k]} parts)" for k, v in SCENES.items())+".", ""]
    for g, R in P:
        o += [f"## {g}", "", "| Part | Places | From | How | Shown in | Which |", "| --- | --- | --- | --- | --- | --- |"]
        for part, src, how, sc, pl in R:
            pl = sorted(set(pl.split()))
            o.append(f"| {part} | {len(pl)} | {src} | {how} | {sc or 'none'} | {', '.join(pl)} |")
        o.append("")
    o += ["## Left for the place", "", "Asked by one place, and nothing else will use it.", ""]+[f"- {a}: {b}." for a, b in ALONE]
    o += ["", "## Rooms and spaces", "", "| Kind | Where | Who | What it holds |", "| --- | --- | --- | --- |"]+[f"| {' | '.join(r)} |" for r in ROOMS]
    OUT.write_text("\n".join(o)+"\n")
    print(len(wide), "parts;", len(shown), "shown;", round(100*len(shown)/len(wide)), "in 100;", dict(by))


if __name__ == "__main__":
    main()
