# Stilt-reed: handed over, 30 December 2026

The kit is **not finished**. Its code, furnishing, five scenes and 12 rooms build and pass the checks named below. The look does not meet its bar: all 17 pictures have a study, and none of ours is its equal at 95 yet. The register's row stays `in work` and the show is not merged into main. The export `show-stilt-reed` (996 models, 160 MB, made at 64825b25) holds the last build as a draft to look at, **not for taking in**. The shared code this lane made is on main (0d467232).

## Start here

`docs/handover.md` lists what is needed: Blender and the NIF writer.

```
export NIFLY=<nifly>
python cities/show-stilt-reed/rooms.py [Room ...]    # each room and its furnishing check: must say 0 faults
python cities/show-stilt-reed/yards.py               # the outdoor spaces, the same
python tools/solved.py check show-stilt-reed         # place.py writes nothing while this finds a fault
python cities/show-stilt-reed/paint.py [name ...]    # the sheets, once in a fresh clone: without them place.py packs none and the explorer draws them plain
python cities/show-stilt-reed/scenes.py              # views, hours, starts
python cities/show-stilt-reed/place.py [--quick]     # the build, about 4 minutes; --quick writes changed models only and no far cuts
python cities/show-stilt-reed/draw.py [scene] --pack [--only n]    # views, into work/draw
python cities/show-stilt-reed/wide.py [study ...]    # the picture a study is held against, with its left and right, into work/wide
python tools/closeup.py cut work/close/X docs/identities/stilt-reed/studies/X.jpg work/wide/X.jpg work/wide/X-left.jpg work/wide/X-right.jpg
python kits/core/lite/cost.py show-stilt-reed
```

After `cut`, a **fresh** reader fills in the form and runs `keep`. The builder never writes a score. What is held stand-in or left out on purpose is in each row's `leave` in [studies.json](studies/studies.json).

## Every scene and room: first and last score

Whole, then the mean of the counted squares. The bar is 95 for both. No reading was made after the changes listed under the table.

| Scene or room | Study | First | Last | Worst squares at the last reading |
|---|---|---|---|---|
| Drowned steps | steps | 75 / 70 | 90 / 90.5 | C2 60, C1 68 |
| Vault | Vault | 82 / 78 | 90 / 89.9 | B3 78, A2 80, C3 80 |
| Clay cellar | ClayCellar | 86 / 86 | 90 / 88.8 | A3 65, B1 70 |
| Burnt gallery | gallery | 88 / 88 | 87 / 84.5 | C1 72, C4 72 |
| Weir house | weir | 75 / 73 | 86 / 86.9 | C1 80, B2 83 |
| Post house, inside | PostHouse | 60 / 60 | 85 / 82.5 | B4 70, A2 72 |
| Upper hut | HutHigh | 72 / 64 | 84 / 83.4 | B2 68, C2 68 |
| Rose house | RoseHouse | 62 / 58 | 82 / 78.9 | B1 65, B2 65 |
| Stilt hall | StiltHall | 72 / 67 | 82 / 80 | A1 68, A3 70 |
| Lower hut | HutLow | 70 / 66 | 80 / 78.1 | B2 45, C2 55 |
| Hull house | HullHouse | 76 / 71 | 80 / 77.7 | A3 60, C1 62 |
| Two harbours | harbour | 65 / 73 | 78 / 85.1 | B3 45, B4 72 |
| Burnt room | BurntRoom | 65 / 63 | 78 / 77.1 | A1, A2, B2 65 |
| Weir house, inside | WeirHouse | 60 / 59 | 76 / 72.9 | C2 58, A1, B2 65 |
| Roof house | RoofHouse | 62 / 52 | 76 / 71.5 | C4 45, A1 to A4 60 |
| Bone post | skull | 58 / 55 | 75 / 73.6 | B3 55, A2 60 |
| Skull room | SkullRoom | 55 / 53 | 75 / 72.1 | A3 55, C1 55 |

Every square's own words are in `studies/close/<name>.json`, the pairs in the `.jpg` beside it. Fal's credit is used up: the studies that are there are the bar.

## Changed after the last reading, and scored by nobody

| Where | What | Seen by the builder |
|---|---|---|
| Lower hut, Upper hut, Roof house, Stilt hall | hearths with field stones, coals and irons; hung fish and herbs with leaves; curtains, patches, chart, mask, drum, bench goods, model boat | yes: much nearer the studies |
| Bone post, Skull room, Clay cellar | lit sewn hides in the sockets, round lashings on the ribs, carved vertebrae; creased leather, plaited mats, a new stool; roots grown out of the clay, carved hands | yes: the cellar and the leather are clearly better |
| Weir house, Post house, Burnt room, and the two outside | rope round every roof joint, thicker thatch, rolled blinds, mud and mats at the pool, a goods shelf, a rack of five heads, pots seated on the chest, a stave tub; round wattle, pile ties and growth, charred pales, a chimney | in quick renders, not after the last edits |
| Two harbours | the floating ribs are gone; a planked slip, a jib crane, two flues, mangrove roots, net heaps made of net | **no: nothing drawn** |

So the first thing to do is to draw all 17 wide views and have a fresh reader score them. Drowned steps, Rose house, Hull house and Vault have no change of their own since their reading, but their cloth and hung goods come from the shared files above and have moved too.

**The last build** (20:58 UTC): `place.py` whole, 845 models, 62 far cuts. `cost.py` says inside the limits: heaviest view 234,519 triangles, heaviest 25 squares 259,914, twelve and thirteen sheets, at most four lights. That is above the 250,000 `docs/cost.md` gives a small place outside, and the rooms have grown too (WeirHouse 109,609 and StiltHall 171,211 with all they hold): trim before the export. The biggest are the great skull (34,378) and the hung fish (11,956). After that build `fit.py` became `fittings.py`, a change of name alone; rooms and yards were made again with 0 faults.

## What is left, worst first

The words are those of the last reading. Rows marked * have had a cure since, which nobody has scored.

| Where | Short of the study in | Owner | Cure to try |
|---|---|---|---|
| Drowned steps C1, C2 | round boulders and loose equal blocks stand clear of the water | `steps.py`, `mason.py` | jointed footings of walls at or under the surface |
| * Hearths and stoves: Roof house C4, Lower hut C2, Upper hut C2, Skull room, Hull house C1, Burnt room C3 | no embers, or glowing prisms; stones like balls; no wood, irons, hob | `gear.py`, `fittings.py` | broken charcoal with glow in its cracks and ash, split wood, irregular stones: one hearth for all |
| * Lower hut B2, Burnt room B1, Post house B4 | bare table, bare bench, gaff rack with few heads | `dress.py`, `furnish.json` | goods rows and a full rack |
| * Thatch from below: Roof house, Stilt hall, Weir house, Burnt room, Post house | thin sheets, black slits, comb edges, few lashings | `house.py`, `cover.soffit` | one thick coat between the laths, `craft.wrap` at the crossings; boards in the burnt room |
| * Bone post B3, A2, B2, B4; Skull room A3, A1, A2 | flat hide in the sockets, a spine that ends in a log, saucer vertebrae, a smooth ceiling | `leviathan.py`, `bone.py` | vertebrae with their processes; `sheets/hide.py` lit hide; ribs into the ceiling |
| * Cloth: Skull room C1, Burnt room B2, Weir house B2 and B3, Hull house B2 and B3 | blankets as blocks, curtains as pleated slats | `hang.py`, `weave.py` | `hang.blanket` on `cover.woven`, fitted to each bed |
| Rose house B1, B2, A2, A3 | the bust's face, near-empty shelves, hung goods as cones | `sculpt.py`, `fittings.py`, `dress.py` | as listed in its close file |
| * Clay cellar A3, B1 | roots hang from pads that look broken; hands are blobs | `bone.py`, `beasts.dipped` | roots grown out of the clay itself |
| Vault B3, A2 | desk goods; a barred lantern on a chain | `dress.py`, `fittings.py` | scales, ledger, oil lamp |
| * Weir house C1, B2; Burnt gallery C1, C4 | growth and rope ties on piles; flat bands in the pen walls; thin reeds | `riverside.py`, `water.py` | `cover.withy`, thicker clumps rooted in the mud |

## Tried, and did not work

- A bust built from balls stayed a lump at any count. `sculpt.py` lets a grid down on one distance field instead.
- Brighter coals do not show: the explorer's halo washes out a fire wider than about 0.4 m. That is in the viewer, which is not ours to change.
- Piers deeper than .45 m in the arcade strike QuaySide's casks: move the casks first. Chimneys behind the hull's ridge are lost against the trees.
- Carved figures under about 2,000 triangles have no face. A net over a solid body reads as a cushion.
- Clay lumps with cut flats, for hearth stones, read as sacks. Radial grain on patches and pull lines in rawhide read as fur. Root pads laid under a roof floated.
- Full rope turns with fine thatch took StiltHall to 55,894 triangles. Closed withy panels in the burnt walls fail the wall check.
- A hanging fringe under thatch broke into crumbs seen on edge.
- A net drawn as a flat lattice read as wire.
- Adding goods room by room moved the readers little. Curing one shared cause (reed blinds, thatch from below, cloth in relief) moved several rooms at once.
- The rest is in [lessons.md](../../../cities/show-stilt-reed/lessons.md).

## Checks owed

- **Door walk on the last build:** every door passes but `harbour/vault-under`, a door on the harbour floor: the explorer's walker cannot dive. That is 4 faults, always the same.
- **Outdoor walk:** see what `python tools/explore.py show-stilt-reed --walk` lists besides that door. StiltHall and DeckFront had points that were never cured, and WeirHouse and Hull are reported inside shells nobody enters.
- **Cold reading:** the last sitting is older than today's rounds and none of its rows is entered in `seen.json`.
- **`takeable.json`** was written by hand from the goods as they were this afternoon. Goods have moved since: have a fresh reader list what they would take, and answer by hand.
- **Tests:** `test_a_house_and_its_room_agree` fails when it runs after `test_thorn_reeds.py` in one process, because both kits have a module called `house`. Alone it passes.
- `tools/handover.py check show-stilt-reed` and `tools/studied.py check show-stilt-reed` cannot pass until the look does.

## What others owe or should know

- **Water lane:** the spots are in [water.json](water.json). Nothing here models water.
- **Intake (skyrim-argonia):** makes the records for `kits/argonian-stilt-reed/items.json`, four hung bunches and one sheet of raw rubber.
- **Roof house:** its blanket is fitted to the held bed's table size and was never tried on the real bed.
- What belongs to the explorer is in [viewer.md](viewer.md). The show stands at a made-up spot, (140000, 140000), because the explorer cannot place outdoor spaces whose anchor is 0.
- `room.json` is in metres with yaw counter-clockwise; `refs.jsonl` is in game units and its `turn` is minus the yaw.
- Two flames nearer than 8.5 m share one light (`place.py`); coals keep theirs 1.15 m up, or pale clay burns white.

