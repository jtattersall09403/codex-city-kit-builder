# Stilt-reed handover

All six outdoor scenes and nineteen interiors passed their studies. The kit scored 96.2. The latest checks gave the quilts 95 and 96, chart 96, awning 98, shade sail 96, villa wall 96, plaster 96 and back channel 95.

The complete source and measured costs are on kits/id-stilt-reed. The rebuilt bank trunks are in lake.py. All 55 pictures have readings in draft/seen.json. The handover, main check and matching export are the release checks for this commit. Intake and shared changes are listed below.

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
| Lake table | lake-table | 96 / 95.1 | all eight views at 95 to 98 |
| Lake taproom | AleHouse | 96 / 96.2 | both angles and zooms passed |
| Pearl buyer | PearlHouse | 96 / 96.4 | loft and rail passed |
| Herbalist | ReedHouse | 96 / 96.1 | loft and rail passed |
| Sail loft | SailHouse | 96 / 96.1 | guard and chart clearance passed |
| Salt shop | SaltHouse | 96 / 96 | stair and desk checked |
| Ink shop | InkHouse | 95 / 95.7 | newel and chart checked |
| Crane house | CraneHouse | 96 / 95.8 | guarded hatch checked |
| Bone post | skull | **97 / 97.0, passed** | none |
| Skull room | SkullRoom | **97 / 97.2, passed** | none |

Every square's own words are in `studies/close/<name>.json`, the pairs in the `.jpg` beside it.


## Cold review

The second reading found two small differences after repair. In bone-post-8 the crown looks radial, but both the dome and its loose clay use the same planar map in bone.DOME_UV, x/4 and y/4 with a constant offset. No strip converges at the pole. In lake-table-10 the reader would prefer a side bench. I kept the selling counter on the same joists as the rest of the row for the clear path at the foot of the stair. The two added drying rails, one on the west wall and one above the rear shutter, are the herbalist’s working stock. These fittings and mats scored 97, 97 and 96 in their separate review.

The final bank reading found no fault at walking distance. Small differences include sparse moss and a symmetrical fork in C3. A round plaster chip still recurs under some windows despite the staggered rear sheet origins. The plaster itself scored 96. The walk sampled 4,614 outdoor points and all nineteen rooms.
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

## What was learned this time

- **A change can make a picture worse.** SkullRoom went from 94 to 88 when its bone took a sheet with a direction in it, which reads as fur. Hold each new picture beside the last one as well as beside the study.
- Readers differ by 3 to 5 points on one picture; their concrete remarks are what to go by.
- One shared cause moves several pictures: the thatch sheet stands in seven of them.
- Growth at the water line wants a painted film that goes to nothing (`sheets/tide.py`), never a relief with an edge.
- A net is let go and settled (`lite/netting.py`), never drawn on a formula.
- Hearths, roof ties and coils are what takes a shell over 40,000 triangles: count with every merge.
- Two lanes gave one name to two different models (`Y_Mire00`) and to two sheets (`SrMire`): a name carries its scene.
- The rest is in [lessons.md](../../../cities/show-stilt-reed/lessons.md).

## Checks

The six scenes have 40 door crossings. The last walks found no faults after moving the start on the quay, giving Vault a clear arrival and guarding the hoist hatch. The layout check found no blocked paths or misplaced fittings. The measured cost includes the new tree posts and reduced twine on the quay nets. All 49 stilt tests passed. The comparison sheets, cold readings and loose item answers live under studies, draft/seen.json and takeable.json respectively.

## What others owe or should know

- **Water lane:** the spots are in [water.json](water.json). Nothing here models water.
- **Intake (skyrim-argonia):** makes the records for `kits/argonian-stilt-reed/items.json`.
- What belongs to the explorer is in [viewer.md](viewer.md). Its water is opaque from above, so the drowned walls were judged in a picture from under the water.
- `room.json` is in metres with yaw counter-clockwise; `refs.jsonl` is in game units and its `turn` is minus the yaw.
- Two flames nearer than 8.5 m share one light (`place.py`).
- The kind of a model for the cost count (ware, plant, furniture) comes from its name, in `place.py` SORTS.
