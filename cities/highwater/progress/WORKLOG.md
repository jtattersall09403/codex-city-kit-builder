# Highwater: work log

At 90 or over: 8 of 8

By the builder's own mark against `docs/when-to-stop.md`. Four readers who had been told nothing have looked: the first at 29 pictures (27 basic, two broken), the second at 29 drawn again (20 basic, nine broken), the third at those nine after their cures (five basic, four broken), the fourth at the five cured after that (five basic, none broken). What the last one found is under "Left at 90".

| Item | Per cent | What is missing | Commit |
|---|---|---|---|
| 1. The outline | 90 | | fedea227 |
| 2. Leaves 8 and 9, the moss, the pool's end and its spots | 90 | | 0ec72d69 |
| 3. The other leaves, the planks, the ramp, the step from the bank | 90 | | a99ada1b |
| 4. The flower and its room | 90 | | fedea227 |
| 5. The boat and the player's home | 90 | the boat's own hull is not in the pictures: it is a held piece | fedea227 |
| 6. The hole, the cavern, the floating house | 90 | | a99ada1b |
| 7. Outdoor spaces furnished | 90 | | a4bab2f3 |
| 8. Handover | 90 | | b1aafb85 |

## Choices, with reasons

- **Leaf 2 lies uphill to the south, not towards leaf 1's stalk.** Its two shoulders lie against the rims of leaves 1 and 3 at deck height, so the one ramp serves both the wardens' leaf and the boat's. Leaf 1 is at (-46.6, -17.2), leaf 2 at (-33, -8), leaf 3 at (-19.4, -16.7). Its folded stalk still props its middle. Slope 20 degrees.
- **Leaf 3 is not joined to leaf 4.** The proposal leaves 19 metres between them. Leaf 4 is reached from the bank, and the gap keeps the wardens' side and the wild side apart.
- **Leaf 4 is at (10, 19) and its north side has been trodden down.** At the proposal's place its rim ends where the ground is 5.1 metres high, 1.3 below the deck. The torn north side now sinks 0.75 metre onto the grass at 5.5.
- **Leaf 9 slopes to the north-east, not due east.** From leaf 8's eastern rim an archer then sees past its southern side to both crocodiles; sloping east, the leaf itself hides them. Its low rim is at (94.6, 3.2), 1.6 metres over the pool, and the leaf is 15.8 metres across.
- **The hole is at (14, 12.6), under leaf 4's southern rim.** At (14, 26) the ground is 5.3 metres high and the leaf 6.4: a person could not stand. At the foot of the bank there are 3 metres of headroom.
- **One model a leaf, nine in all.** Each has its own tears, pond, notch and tint; a repeated leaf is known at once from the road. A leaf is about 17,000 triangles, by the second budget below.
- **The ribs are a tree: 13, then 26, then 52.** It is how a real giant lily is built, and it gives the red panes of light their shape.
- **Outline seen from inside the ground file.** The barge lies outside it and a hill 6.4 metres high stands between, so from the barge the flower alone is seen over the hill. The first picture is taken from this side of the hill.
- **The boat's bed.** The held boat `ArgoniaOwn.esp:00C014` lies at 0.85 of its size, so that it fits the leaf with a way round it. It rests on reed bundles, since a hull on a flat leaf would roll. The tilt stands on its own four poles on the leaf and not on the boat, whose rails are not known here to the centimetre.
- **Held pieces are not drawn.** No stand-in may be in a picture, and no game file may be here. The rooms look emptier in the gallery than they will be: `furnish.json` and `held.json` say what goes in.
- **The hole's mouth.** Its floor is at 2.45 metres. The ground is worn down round it at 190 corners, the edges with it, because the game's own ground has a corner only every 1.83 metres and would otherwise come up through the stone.
- **The gutting stone and the basket's stake stand on trodden, level ground.** A basket or a stool cannot stand on the slope that was there.
- **The way down is dark stone at both ends.** The pair of doors is a dark end wall that the passage turns away from. Nobody sees a flat black sheet from the mouth.
- **The cavern's light.** Day comes in round each of the nine stalks, weed glows on the bottom in nine places, and one window is lit. No spot is reached by more than three lights. The red glow under the leaves is now the leaf's own sheet and needs no lamp.
- **Young leaves lie rim to rim in the line that holds a person.** The gaps are a hand wide, so that the way is a walk and never a jump.
- **The floating house has a dead leaf for a roof.** Its builder had leaves to hand and no straw. It is told from every reed house by that.
- **The old anchor, the cradle and the net floats lie on the lake's floor.** Tried first for the cradle: the held baskets. None can be read as a cradle under four metres of water.
- **Rain ponds are rows of water, not models.** A modelled pond would be a flat colour.
- **Two sheets are shared.** Timber is Tsonac's and fibre is Ysan's. Twelve are Highwater's own, as many as the second budget allows.
- **The moss has a painter of its own.** Tried first: the shared leaf painter's beard, whose blades read as grass.
- **The flower glows low by day.** The game adds a glow at every hour. It is set so that by day it reads as sun through a petal, and the lamp does the rest at night.
- **The smoke rack gives smoke and no light.** The cook fire is three metres away, and two fires' lights would run into one.
- **Leaf 1's notch looks south, away from the flower's doorway.** Its first place cut through the flower's room, its second stood beside the doorway.
- **`plants.json` is empty.** `docs/plant-kit.md` leaves reed and grass on open ground to the game side.
- **The furnishing check's kinds.** The outdoor spaces are read as `works` and the boat's leaf and the cavern as `ring`: they are open floors where a few people live, and a home's fullness would crowd them.

- **The great ribs stand up from the leaf's top.** Thirteen leave the pale seat over the stalk, fork, and run to the rim. The sheet is laid along the leaf's own growth, so its side veins start at a rib wherever one looks.
- **The cavern's rock is beds, not noise.** The sheet is now a scanned cliff (CC0) by the shared painter `kits/core/sheets/cliff.py`, with the pale rings of the old water exactly level. Each bed stands out by its own amount and that changes from block to block; between two beds is a ledge. The picture is laid flat on each face with its beds level. In the throat it runs along the passage, so that nothing winds.
- **The hole and its blocks are one bedded rock, cut through by the way in.** Tried first: a rolled lip, which read as a trumpet, then separate blocks round it.
- **The treads are two pieces of their own.** With them in it, a leaf was over the 6,000 triangles that `docs/cost.md` allows one piece. By `kits/core/lite/cost.py` the place is inside every limit: the heaviest view is 35 draws once joined.
- **The cavern's own bound is 125,000 triangles, 40,000 for one model.** `docs/cost.md` gives a small place 250,000 outside and names none for a room. The cavern is a cell to itself with nothing else in it. It stands at 112,279.
- **The black strip beside the planks to the broken leaf is open air.** A line drawn through it from the eye meets no model: it is the shaded water under the gap between two leaves. Nothing there is hollow, and it stays.

## Found and cured by the check for faces seen from behind

- The floating house's roof had both its sheets turned about. It looked right in every picture, because the far sheet showed.
- Thin petals crossed themselves where the two sides were cut along different corners. The rule is now in `docs/light-kit.md`.
- Stalks ended a hand under their leaf, and one stood through it. Each is now cut level with the leaf's under side.

## The second reading, with `tools/handover.py`

The lead sent the work back for four materials: the rock, the leaf's top, the petals, and the things people made. All four were made again. Then one reader who had been told nothing looked at 29 pictures. They called 27 basic and two broken, and none good. The two interiors of the house came nearest. Every row, with what was cured and what was left, is in `draft/seen.json`.

Cured from it:

- **The rain's shore had long spikes.** The leaf swells between its ribs, and the water cut each swelling. The leaf now lies smooth under and round its rain.
- **A black gap in a leaf's notch.** The rim's outer skin came through the inner one. They are set apart.
- **The boards to the broken leaf ended in the air.** A log now lies under both ends of every crossing. This one has posts and a rope on both sides.
- **The rims read as printed fences.** They now rise, dip and nod in and out, and no two panes side by side carry the same veins.
- **Square patches low on the flower's wall.** They were corners of one petal through the next. A row of scales covers every petal's foot.
- **A dark square in the boat's awning.** The mat's lower skin came through the upper one on the steep slope. The shared `Mesh.grid` turned a sheet about on its other diagonal, so the two crossed; cured there for every kit, and the mat's edge now has a hem.
- **The house's openings had no frames.** Each has jambs, a head and sills on both sides of the wall.
- **The gutting stone's picture was stretched** down its sides, and so was every small stone's.
- **The throat was a regular tube.** Its walls go in and out at every corner.

Several findings are of things the pictures leave out on purpose: the ground, the pot, the net, the basket, the boat and the house's furniture are the game's own.

## After the four key studies

The lead made the studies (`cities/highwater/studies/`) and they are kept: five pictures, 0.318 dollars. None was made here. Three pictures and 0.182 dollars are left of the place's budget.

| Study | What was built from it | What still falls short |
|---|---|---|
| Where the lake went | an opening in the roof round each stalk with day in it; ledges, flowstone, pillars, hanging stone; level rings of the old water; shingle and silt on the floor; weed that glows and shows the bottom | its pillars are bolder than ours, and the drips are the game's |
| Under the leaves | ribs that fork three times and are pale enough to read; a web of veins with light through the panes; mussels and dry weed on every stalk, ending at one exact level | the leaves of this place stand further apart, so it is less of a dark hall |
| The flower | petals with a middle vein, side veins and cross threads; tears sewn with cord; two petals tied together over the way in | the study's petals close further over the room; ours stay open so that the way in is wide |
| The line of leaves | the leaves, planks, ladder of treads and moss were already so | the wood, the reeds and the mud are the game's |

More choices, with reasons:

- **The rim's outer face has a sheet of its own.** It wore the leaf's under side, which made every leaf a dark red disc from the road. It now goes from red through ochre to green at the lip, with thorns, as the study of the outline has it.
- **Stalks stand on roots.** Eight to ten buttresses leave each stalk up to a metre high and go into the mud three metres out. Where the foot is in the pool they start higher, so that they show over the water.
- **Four more sheets: the rock again, flowstone, shingle and the petal's outside.** One stone sheet bent round floor, wall and drip was what the lead and the reader both called basic.
- **The old level is 2.55 metres on every stalk.** The lake stood there for a year on its way down. Shells end at one line, so the eye puts water back a second time.
- **`big` is carried by the leaves, the flower, the house, the hole, the boat's bed and the cavern's six large models.** `docs/cost.md` allows it for a place's few great things. The leaves are the ground of this place.
- **Each dark is modelled about the foot of its opening and looks out along +y.** Its arrival is 103 units in front below the bank and 110 in the cavern. Rays from one to the other meet no stone, drawn or solid.
- **Every crossing's boards run past a log and are tied down to it, and pegs through the leaf hold the log.** This is done for all seven, not only for leaf 9's.
- **A thin steam is drawn in the cavern's pictures**, and `room.json` says it as `fog`. The water in them is a clear sheet in place of the game's.
- **The crocodile on the bank moved.** The higher rim of leaf 9 stood in an archer's line to its first place.
- **The house afloat by its kind's measures.** Floor covered 36 per cent, walls used 72, hung things 2.6 for each 10 metres of wall, measured from the pieces' own sizes. The middle of its kind is 28, 73 and 2.4. A second bench, open shelves with goods, a net and drying fish were added.

## Left at 90

- The reed bundles are alike. Most lie under the boat.
- The shrine's post is bare until the held shoot is bound to it.
- The rope's round post on the boat's leaf, which is the leaf's own knot, reads as a pot until the boat is there.
- The ramp's low lip hangs over the bank at its two ends. Its middle, where people walk, lies on the grass.
- The raft's logs under the porch come close to the last young leaf. Two thin logs lie on that leaf as a step.
- From the last reading, 25 December, all small and none broken:
  - Under the leaves, two lengths of a rib meet in a step in places.
  - The broken stone round the hole is sharp and flat, one shape too often. A smooth round end of rock stands out to the right of the mouth.
  - The mussels on the stalks are square at the corners from close by.
  - The moss on the stalks and under leaf 9 hangs in strips with an even lower edge.
  - The water's edge is the game's own ground and water, and is seen here without its shore plants.

## After the second reading (24 December)

- **Scraps of leaf hung in the air.** Each corner of a scrap now takes its height from the leaf's own skin. `check.py` fails on any part of a leaf that is joined to nothing; 0ec72d69 had 34.
- **The notch ran in to a spike, then to a dark bar.** Its edge sinks level with the leaf and is green there. What is left is a slit.
- **The rock at the cave's mouth ended in a thin lip.** Broken stone is bedded all along it.
- **A lump through a leaf below.** The two half leaves there are flat ones now.
- **Rope stood off round posts at four corners.** `craft.lashing` in the shared core takes `sides`.
- **The ramp's treads lay loose.** A pole runs over their ends on both sides, tied down.
- **The cavern's 170 hanging and standing stones were inside out.** No picture showed it plainly. `backs.py` now fails on a piece that is turned about, and `build.py` runs it.
- **`fine` of the shared cliff painter is off here.** It lays a second, finer scan over sheets eight metres wide; ours are three and four.

## After the third reading (24 December)

A third reader saw the nine cured pictures: five were read as basic and four as broken. These are the cures.

- **The leaves have no rotted holes any more.** Tried: thicker edges, darker edges, a sloped edge, no rib across. A hole still read as a fault from below, and from above it was a dark smudge. The brief asks each leaf for damage of its own, and they have it: rims broken low in different places, notches, brown wear, ponds, two leaves that hang. It saves 10,000 triangles.
- **Thin ribs under the leaves stopped short of each other.** Each now begins where the last one ends.
- **The rock at the hole ended in blades, with seams where its picture changed direction.** It has 12,000 triangles instead of 7,000, and a ledge carries the wall's picture on.
- **Broken stone stood hollow on the slope.** Each stone lies by the lowest ground under it.
- **Dry weed stood off the stalks as loose hairs.** It lies close on them.
- **The old leaf in the cavern met its stalk in a plain dark ring.** The collar there was inside out. It is the leaf's own skin now, drawn up the stalk in uneven tongues. The mooring rope is tied with a knot. The leaf stays bare: the moss-cutter's camp stands on it.
- **`seen.py` wiped what readers had said.** It wrote each row anew. It carries their words and the cures over now; the rows were put back from 3d3767cb.
- **Two readings of the same nine pictures.** The game's side had them read as well, and its reader found eight good and one basic. The stricter reading stands in `seen.json`, because its faults were there when looked at closely.

- **`CaveDrops` and `CaveStalks` are `big` too** (25 December). They are the whole roof's stones and all nine stalks, each one model and one draw; cut up they would only cost more draws. `build.py` stops now at any model over 6,000 triangles that is not in `BIG`.

## Solid where it is drawn, and nowhere else (25 December)

Found by the walk check main now holds (`kits/core/lite/walked.py`), run on the built models. Outside it finds nothing now.

- **Five leaves carried a foot over their open notch**, 2.6 to 4.4 square metres each. The floor's solid was joined by area alone, and a notch is 1 in 100 of a leaf. `collide.convex_parts` never reaches more than 15 cm past a floor now, for every kit; every kit's tests pass.
- **What lies on a leaf was drawn and not solid**: the flower's fallen petals, the boat's reed bundles, the stalks' roots, the moss over the broken leaf's edge, the treads. New shared call `collide.underfoot` lays a block under each drawn floor that has none.
- **The cavern's floor was a flat slab over a bed that rises and falls**, up to half a metre off, and the throat's floor ran on, unseen, over the beach. Both follow what is drawn.
- **Leaves were solid deeper than they are thick**, so a man under one struck his head on nothing. They are 15 cm now.
- **The leaf's ribs came up through the ramp's logs**, seen by three readers of a new picture. The ribs are pared down along the way and the logs are 16 cm thick. Leaves that lean keep no dead scraps, which read as slits.

Left as it is, with the reason:

- **14 rows of "a bank where people walk"** (over 2.5 square metres), all meant, none a way: the standing rim beside the ramp (Leaf2); the rock the hole is worn through (Hole); the flower's petals (8 rows); the roots at the feet of four stalks (1, 2, 5, 7). The ways up are the ramp, the bank's step and the planks.
- **In the cavern**: 19 points of the lake's edge and 59 under its overhanging wall, all two metres or more under water. Eight points on one of the small leaves that bear nobody: only the line of leaves to the house does, and a swimmer passes through the others.
- **Two pictures of this are in `progress/solids/`**, apart from the gallery. Four readers called the ramp's broken and two the notch's. What was right in it is cured. The rest is answered: the brown strip is a petal curled up off the leaf; the logs stand 5 to 9 cm deep in the leaf, measured.

Two pictures of it joined the gallery the same day: the leaning leaf's skin (h36) and the moss from its side (h37); the ramp there is h07. Readers call both new ones basic. A third, `progress/solids/steps.jpg`, is kept apart: readers call it broken because the logs look to hang over the leaf. Measured under every log, they stand 1 to 14 cm deep in it along their whole length, so nothing was changed.

## From under the water (25 December, found by the game's side)

- **No whole leaf on the lower lake had an under side.** A swimmer looked through it at whoever stood on it. All have one now, below the water line all over; the broad leaf's shows its ribs.
- **Six boulders in the lake ended one to two metres above its floor, hollow.** They were cut for eyes over the water. Each block has a foot that stands on the floor now.
- **Cords under the roof ended in open tubes.** They run to a point.
- **The leaves' under sides shone like lava in the dark.** The models were written at the day's glow, 1.3, while the pictures were drawn at .10. The cavern's models are written at .10 now, and `below.py` and `build.py` read that one number from `stock.DARK`.
- **`backs.py` looks with a swimmer's eyes too**, under and beside every leaf and all about the lake, and from the beach's ends.

### The moss of main quest 2 moves below (24 December, asked by the owner)

- **Asked:** the moss should take a real exploration to find, with a fighting, a speech and a sneaking way; to be settled with the lead (asked on the pull request, comment 8046127304).
- **Answered by the lead (comment 8046329400):** the place is taken; the one who has the moss is a moss-cutter on the leaf behind the house, his basket behind the stalk; Sinks-Slowly stays friendly.
- **Built to it:** one flat leaf 8 m across that has grown about the stalk; boards over every joint from the beach to the porch and on to it; young tufts over head height on every stalk, cut stubs under them on this one; the day's shaft beside this stalk moved to its far side, so that the satchel stands dim. The curtain on leaf 9 is dead, its gap closed.
- **Measured:** the whole way is dry (lowest step 0.05 m over the water); he sits 3.5 m from the satchel; from a seated eye none of it is seen, from a standing eye 13 of 15 points are hidden.
- **Spots, as the lead corrected them (8046463745):** `npc.mn02.moss-cutter` and `thing.mn02.moss-satchel` (Skyrim's own satchel: the game has no basket that opens); no markers of ours; `thing.mn02.sithis-beard` gone; the beasts and `bow.leaf8` unchanged.
- **The ramp could not be walked in the game (8046507255):** a tilted floor whose top has more than three corners is left out of the walking mesh. `collide.level_or_three` in the shared core cuts every such block into prisms; `check.py` fails on one, and `tests/test_tilted_floor.py` holds the rule.
- **The hollow floods every season and the flood is down now** (lead's correction to the brief): no text of the kit says any more that a lake left in one night.
- **The cavern's own bound** goes from 125,000 to 135,000 triangles: draws bind, not triangles (lead, 8044332437).
