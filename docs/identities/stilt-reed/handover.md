# Stilt-reed in progress

All 19 rooms and five inherited exteriors have passed. The new lake-table exterior remains at 83 to 95, awaiting the new draw. Check the guard in CraneHouse before handover.

In hand, The exporter held the snapshot at 489484 built triangles. The new trunk keeps the dressed seat and uses 2156 triangles. Recalculation exposed 500 excess ware triangles at the quay, now projected at 124780 after the seine change. Both trunk tests pass. Next build again and run actual cost checks before sending both owed snapshots. Verify the guard and lake views.

## For the lead

The new item toy-sailboat uses the existing DRoofHouseBoat model with collision. Make its item record alongside the rubber sheet and four harvests. The pilot’s model is not the held turtle doll.

In kits/core/lite/cover.py, sarking picks a fresh board row for every UV corner. That drags grain across several rows on one plank. Keep one row per plank in the shared producer. The lake roofs supply one consistent stock row per face until then.

Share clone_lane.sh, README.md and .gitignore after review. For the export improvement, take only tools/export.py and tests/test_export.py from c41f17d050698ad6fcd0214e152470088093eccf. It requests only the old trees and commit on push. Six successive exports passed. I restored the shared files to main’s version on the lane because handover requires shared changes on main and the owner reserved that step.
Export branches alone took 4.33 GB packed. Ordinary fetches can skip them because
export.py fetches its own snapshot. For bounded server storage, move future export
payloads to versioned artifact storage, keep their manifests in Git, and retain
each latest verified build and every pinned intake until its consumer releases it.
No published branch or old snapshot has been removed.

## Every scene and room, with its last score

Whole, then the mean of the counted squares, each from a fresh reader on 1 January. The bar is 95 for both. What has passed is not read or scored again (order of 17:25Z), only looked at where something in it is changed.

| Scene or room | Study | Last score | Changes since last comparison |
|---|---|---|---|
| Upper hut | HutHigh | **98 / 97.0, passed** | ties and lashings thinner, to keep the shell under its limit |
| Lower hut | HutLow | **98 / 96.8, passed** | the same |
| Weir house, outside | weir | **97 / 97.5, passed** | thatch sheet; the landing's stair |
| Stilt hall | StiltHall | **97 / 96.5, passed** | thatch sheet; column sides and rubble behind the view |
| Clay cellar | ClayCellar | **97 / 97.1, passed** | nothing |
| Burnt gallery | gallery | **96 / 95.9, passed** | ramp and headframe ties; hung fish and herbs |
| Burnt room | BurntRoom | **96 / 95.9, passed** | hung fish and herbs |
| Drowned steps | steps | **95 / 97.7, passed** | a door under water into the villa; the loft's rail |
| Two harbours | harbour | **96 / 97.4, passed** | none |
| Post house, inside | PostHouse | **97 / 96.9, passed** | none |
| Vault | Vault | **97 / 95.9, passed** | none |
| Rose house | RoseHouse | **97 / 96.8, passed** | none |
| Roof house | RoofHouse | **96 / 96.9, passed** | none |
| Weir house, inside | WeirHouse | **97 / 96.9, passed** | none |
| Hull house | HullHouse | 96 / 96.25 | line moved off the meal, both zooms passed |
| Lake taproom | AleHouse | 96 / 96.2 | both angles and zooms passed |
| Pearl buyer | PearlHouse | 96 / 96.4 | loft and rail passed |
| Herbalist | ReedHouse | 96 / 96.1 | loft and rail passed |
| Sail loft | SailHouse | 96 / 96.1 | guard and chart clearance passed |
| Salt shop | SaltHouse | 96 / 96 | stair and desk checked |
| Ink shop | InkHouse | 95 / 95.7 | newel and chart checked |
| Crane house | CraneHouse | 95 / 95.8 | changed chain checked |
| Bone post | skull | **97 / 97.0, passed** | none |
| Skull room | SkullRoom | **97 / 97.2, passed** | none |

Every square's own words are in `studies/close/<name>.json`, the pairs in the `.jpg` beside it.


## Start here

`docs/handover.md` at the root says what is needed: Blender and the NIF writer.

```
export NIFLY=<nifly>
python cities/show-stilt-reed/paint.py                # every sheet, 2 to 4 minutes; a round does not notice a changed painter: name the sheet and paint it again
bash cities/show-stilt-reed/round.sh Vault harbour    # one round: rooms and yards checked, changed models, pack, pictures in work/wide, work/close/NAME cut for a reader
python cities/show-stilt-reed/rooms.py [Room ...]     # must say 0 faults; so must yards.py
python cities/show-stilt-reed/place.py                # the whole build with its far models, before an export (about 5 minutes alone)
python cities/show-stilt-reed/draw.py weir-house bone-post drowned-steps two-harbours burnt-gallery lake-table --pack --only 99
python kits/core/lite/layout.py show-stilt-reed [space]
python tools/export.py push show-stilt-reed           # needs a clean tree
```

The scene names are `weir`, `skull`, `steps`, `harbour`, `gallery` and `lake`, and the rooms by name. For the lake use lake, SaltHouse, InkHouse, SailHouse, ReedHouse, PearlHouse, AleHouse or CraneHouse. A reader keeps a scene under its own id: weir-house, bone-post, drowned-steps, two-harbours, burnt-gallery, lake-table. Always read what `place.py` prints: when it finds a model over its limit it writes nothing, and the pictures then show the old models.

## Earlier suggestions before the first redraw (historical)

| Where | Short of the study in | Cure to try | Owner |
|---|---|---|---|
| Bone post C1, C2 to C4 | a boulder that is a smooth lump on a beige slab; near-black planks; one even brown ground | the slab is the jaw's hinge end: pull the jaw back 2.2 m; a stone from `lite/fieldwall.py` or `SrPitted` with `root.cushion` on it; broad planks worn pale; pools with a dark wet rim, ruts, pale crust, reeds .6 to 1.1 m; the ground half as bright again | `extra.py`, `spike.py`, `slough.py` |
| Bone post B4, B3, C3, C4, A2 | round black pits strewn evenly, teeth all alike in polygon collars, plain socket hides, blocky vertebrae | irregular pits in groups with worn rims; fluted teeth of many lengths in swollen sockets; sewn hides with a torn foot; joints and ridged spikes. First drafts, never built: [bone-drafts.txt](bone-drafts.txt) | `leviathan.py`, `bone.py` |
| Skull room | hide without grain or gathers, flat mask and helms, thin table, few embers | pores and creases of 2 to 5 mm; folds running to each lashing point (`beasts.pelt` pins, pull); a carved mask; goods on the table | `bone.py`, `pelt.py`, `dress.py` |
| Hull house | food, nets, pipe, brick, runner | worked through, not drawn: read it first | `handworn.py`, `dress.py` |
| Weir house, inside | thatch, mud, rack | the same. If the rack's lower shelves still look empty, see how the goods settle; if the mud looks flaky from low down, raise it and lower its gloss | `lodge.py`, `house.py` |
| Roof house C4 | the stove | the same. Log ends want a paler row; bricks still bar-like | `riverside.py`, `mason.py` |
| Rose house B1, C3 | the bust, the cushion | the same. The cushion is still plain deep red: raise its colour in `finery.bench` to about (.72, .74, .78); stair treads paler, `trod` in `dress.py` from .66 to .85 | `carved.py`, `finery.py` |
| Vault C2 to C4 | floor, bench, brick sides | the same | `dress.py`, `mason.py` |
| Two harbours, the whole | near bank, water stair | the same. The hull house's door is not done | `harbour.py`, `shore.py` |
| Post house A4, B2 | gaff heads, blanket | the same. If the blanket is still boardy, one layer with deeper pleats | `lodge.py` |

## Original layout findings before repairs

Built whole on 1 January, about 18:50Z: 1,153 models, far cuts with them, rooms and yards 0 faults, `solved.py check` clean, every model and every view inside `docs/cost.md`. Nothing was drawn from it. `layout.py` says:

| Where | Spot | What is wrong | Cure to try |
|---|---|---|---|
| Weir house | (-7.2, -7.0, 2.0) | `Stair12` ends 0.2 m short of the deck, or its rail stands in the way | let its head touch the deck's edge at y = -6.6; a wider gap in the rail did not cure it |
| Drowned steps | (-1.1, 217.6, 6.2) and (0.9, 217.6, 8.2) | `Y_StairHigh` joins no floor at foot or head, though the loft's rail now has a gap there | see whether the loft's and the look-out's decks are floor for the check at all (their solids) |
| Two harbours | (189.6, 200.9, -2.4) and (191.9, 200.9, -2.4) | drowned floor behind the quay's arches that a swimmer sees and cannot enter | an opening 0.9 m wide in `BayW1`, or close the sight behind it |
| Two harbours | (189.5, 199.8, 1.2) | 4.9 m2 of the quay by `BayW1` is left behind a way 0.4 m wide | move the cargo beside it |
| Hull house | (1.8, 0.4, 2.6) | a part of `DHullHouseBagB` hangs 0.09 m from anything | tie it to its hook |
| Stilt hall | (3.2, 0.2, -1.9) | `DStiltHallWetCoil` stands 0.09 m off | lower it onto its floor |

## What was learned this time

- **A change can make a picture worse.** SkullRoom went from 94 to 88 when its bone took a sheet with a direction in it, which reads as fur. Hold each new picture beside the last one as well as beside the study.
- Readers differ by 3 to 5 points on one picture; their concrete remarks are what to go by.
- One shared cause moves several pictures: the thatch sheet stands in seven of them.
- Growth at the water line wants a painted film that goes to nothing (`sheets/tide.py`), never a relief with an edge.
- A net is let go and settled (`lite/netting.py`), never drawn on a formula.
- Hearths, roof ties and coils are what takes a shell over 40,000 triangles: count with every merge.
- Two lanes gave one name to two different models (`Y_Mire00`) and to two sheets (`SrMire`): a name carries its scene.
- The rest is in [lessons.md](../../../cities/show-stilt-reed/lessons.md).

## Checks owed

- **After the lake block passes:** the door walk and outdoor walk (`python tools/explore.py show-stilt-reed --walk`), the cold reading (`tools/handover.py reader`), `takeable.json` read again by a fresh reader and answered by hand, `tools/studied.py check` and `tools/handover.py check show-stilt-reed`.
- A picture that passes after 1 January owes a look over its own pictures (`tools/ownlook.py`, `docs/studies.md`); the eight that have passed do not.
- Targeted tests for skull openings, house imports, hearth, trunk, hull backing and stair nosings pass. Recheck with the complete suite.

## What others owe or should know

- **Water lane:** the spots are in [water.json](water.json). Nothing here models water.
- **Intake (skyrim-argonia):** makes the records for `kits/argonian-stilt-reed/items.json`.
- What belongs to the explorer is in [viewer.md](viewer.md). Its water is opaque from above, so the drowned walls were judged in a picture from under the water.
- `room.json` is in metres with yaw counter-clockwise; `refs.jsonl` is in game units and its `turn` is minus the yaw.
- Two flames nearer than 8.5 m share one light (`place.py`).
- The kind of a model for the cost count (ware, plant, furniture) comes from its name, in `place.py` SORTS.
