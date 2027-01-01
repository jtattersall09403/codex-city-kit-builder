# Ayleid kit · PR 26 · work in progress

Work on `kits/id-ayleid`. The lead merges. Read [orders](orders.md), the PR comments beginning with [lead], [requirements](requirements.md), [places](places.md), [USE](../../../kits/ayleid-white/USE.md) and the [work log](work.md). The evening order stops all new study and sculpt generation. Keep all twelve studies, including both Gandranen pictures. Build from the corrected place record where a picture makes no sense.

**Review handover, 1 January.** All six scenes and all six rooms are included. [Visit Loriasel](../../../cities/show-ayleid/progress/loriasel.md). [Preview Aransel](../../../cities/show-ayleid/progress/aransel.md) and [Vanua Nen](../../../cities/show-ayleid/progress/vanua.md). [Visit Gandranen](../../../cities/show-ayleid/progress/gandranen.md). [Visit Gemin](../../../cities/show-ayleid/progress/gemin.md). All 60 cameras are in the default explorer selection. The owner requested the whole set for review even where independent scores are short. The register stays in work.

The latest matching source and export are in the [PR 26 handover](https://github.com/jtattersall09403/codex-city-kit-builder/pull/26) and the published export manifest. Use the refresh script below to select them automatically. An earlier verified pair for rollback is source `7bdaa86fa47941eec20ca21c22ccc8eab6c9cdce` and export `cad2bcb666b55b0cd45e976fa253eb1a1715ad72`. Pin the export with the script. The ordinary take command only follows the current export head.

**Verified for review on 1 January, 17:35 UTC.** Source `f6b472207ca9ee97725b7e6d504e3ae83383acd8` and export `2bb711f608f8f463d6ba11550e81fe3180e044a4` matched all 1,421 files by hash on download. The 330 MB build was sent to the lead on PR 26. The current branch adds the occupied porch and cellar, clay pan repairs, Gemin slate and deposits, library slope, silver vessels and theatre verge. Use the matching published source until the next export.

**Prior review on 1 January, 15:16 UTC.** Source `fd82e65782a94bf5e64a57168593353181197c20` and export `ba4f81ba3dbc9e46f55f177ee3ee74ad18eef7b5` matched all 1,417 hashes on download. The 330 MB build was sent to the lead on PR 26. The pinned refresh exited successfully with 24 packs, six scenes, six rooms, 60 cameras and 14 door directions.

The latest joint build produced 1240 models, 116 distant versions and 65 texture maps from 31 sheets. The worst view used 410,040 triangles, 47 joined draws, 14 sheets and 3 lights. The heaviest group of squares used 413,779 built triangles and 5,043 for furnishings. All 1,004 exterior and 3,084 interior placements match the model set. All seven door pairs, 9,892 outdoor and 8,187 indoor walk points, costs, emitters and plants passed. The shared walker's warning on infinite distances remains.

Earlier routes, furnishings, water and pickup checks passed. The updated shared material check now requires hewn wood, a bare fibre declaration, shared roots and a shared hearth. The combined source now passes this material check. The two half piers changed reference IDs at export. Recomputed both reviewed sight lines from their original cameras against the new bases and kept the reader's findings. Both Vanua walk-up views passed. The arcade reader saw light at several joints. All three meshes passed the added edge check.

The clean build and full test suite passed at 612cf7b2f after the ledge name correction. All 14 browser door directions passed across serial walks. Both library directions passed in Chromium on 127a6880d. The final refresh of 7cef6a1c5 verified both Gemin directions in Chromium with zero faults and produced 24 pack files, six scenes, six rooms and 60 cameras. On the 13:51 pair the packer accepted the visitor’s lamp in VaultsOfGemin and exited successfully. Both Gemin door directions passed in Chromium. The earlier 60-view picture pass found a dark frame at the falling water. Its revised camera passed separately. See the tables below for outstanding inspections. The latest independent inspection table below includes views from the ongoing trials.

**1 January 01:26 UTC.** Both Gandranen spaces passed the earlier study comparison at 2,560 px. The subsequent individual inspections below found further work. The new vault, returning side arch and higher broken courses connect the entrance and dome. All 112 tests and both routes passed. The six-scene build passed its walker with the new arch. The verified build is posted above.

**14:01 UTC.** All 211 stock tests passed on the new source. The published pair has five physical findings addressed in this source, and two underwater reports now cleared by the shared diving check. On the updated checker the two inaccessible vault backs in BookTunnels no longer register as stair crossings.

## Independent readings

Scores give percentages of study quality and detail. Both the whole and the mean of the relevant squares must reach 95. Older entries marked equal without a close reading have no current score. The nine dated passes stand under the 1 January order. Only Gemin, arches and ArchHouse still need study comparisons. Resolve physical faults across all spaces and inspect the spots that change.

| Space | Whole | Square mean | Status and next work |
|---|---:|---:|---|
| [theatre](studies/close/theatre.json) | 96 | 95.75 | All 13 views clear on the new verge. Stretched bark, sparse root tips and smooth seat bevels are minor findings. |
| [KeystoneHall](studies/close/KeystoneHall.json) | 96 | 96.00 | All 13 views passed. The weakest square is C4 at 89. Check the moss attachment on the fallen pier. |
| [sculptor](studies/close/sculptor.json) | 97 | 96.80 | All 19 individual views clear. Fine pitting and angular chips in A2 and A3 reached 95. |
| [SculptorsCourt](studies/close/SculptorsCourt.json) | 97 | 96.92 | Recessed sockets clear. All 26 views pass. A3 at 92 for the angular underside of the well rim, A1 at 94 for a green tip at the collar. |
| [bath](studies/close/bath.json) | 96 | 96.33 | Passed both inspections. The altar paving has quite regular joints, and the column roots still have angular bends. |
| [BathHalls](studies/close/BathHalls.json) | 95 | 95.55 | Tenth reading. Passed. B2 at 88 for repeated lilies on the silver. A1 at 90 for thin trails below the wheel. |
| [library](studies/close/library.json) | 96 | 96.375 | Passed. Keep the stair hood, raised courses, exposed roots and carved banks. Door metalwork (92) and path centre (94) are the remaining weak points. |
| [BookTunnels](studies/close/BookTunnels.json) | 96 | 95.7 | All 18 views clear. Keep the vault grain, fallen blocks and bindings. The capitals, page tears and mushroom caps have minor regularities. |
| [gemin](studies/close/gemin.json) | 93 | 91.82 | The shelf and wet ledges clear. Both returns show streaks in grazing light. Close the gap on the leaning bed. |
| [VaultsOfGemin](studies/close/VaultsOfGemin.json) | 95 | 95.83 | Passed both checks after the grip, rail and bed changes. The guide nicks and channel grain remain minor details. |
| arches | — | — | Ten of 24 clear on the second trial. Recheck the weathered tile repairs, tackle, stair planting and occupied porch. |
| ArchHouse | — | — | First inspection complete. Recheck the cellar, kitchen, shelf goods, stairs, jambs, walls and hung furnishings. |

The combined build includes the sixth crossing, new banks, revised pillar heads and seat roots, opened tomb footing, shared materials and ArchHouse hearth. The 22 bath views include two names for the same wide view. Keep one in the comparison. The latest joint build includes contact fixes, Gemin shelf, rain roots, new niche figures, silver work and coffer. The new rear column, shorter theatre roots and passage trials follow it. The last Gemin study reading preceded the trial shelf correction. Individual inspections below refer to the latest trials, which may run ahead of the published pair. Pull before pushing. At every new scene check the orders and lead comments, merge origin/main and run `python tools/register.py uptake ayleid-white`.

## Rebuild and draw

From the repository root run `bash tools/codex_setup.sh` and use its final line in each shell. A bare paint command fills missing sheets. Explicit names repaint changed sheets in a reused cache.

```bash
export OPENBLAS_NUM_THREADS=1
python kits/ayleid-white/sheets_ay.py
python kits/ayleid-white/sheets_ay.py AyBark AyFlood AyWelk AyQuartz AyRain AyShed AyLocks AyWash AySlate AyChased
python -m pytest -q tests/test_ayleid_stock.py
cd cities/show-ayleid
python plan.py
python record.py theatre
python route.py theatre
python prove.py theatre --build
export QUICK_OUT=/tmp/ayleid-review THREADS=3 SIZE=2560x1568 AO=1
CLEAN=1 python quick_ay.py theatre outside in-the-fork at-the-bronze under-the-roots along-the-seats from-the-top-row at-the-broken-door from-the-stage at-the-socket inside-the-throat behind-the-quill at-the-crown at-the-pier-foot
python quick_ay.py theatre inside among-the-keystones ascending-the-stair below-the-breach at-the-fallen-pier across-the-break at-the-vise before-the-witnesses hands-of-the-witness at-the-last-stone under-the-vault on-the-scree above-the-break the-split-yoke in-the-empty-ring
```

The drawer writes under `$QUICK_OUT/theatre`. CLEAN drops large held plant proxies for the architecture comparison. Use `python look.py theatre outside` and `python look.py theatre inside` for the regular views. Substitute another scene name and its own cameras for a different pair. At the root use `python tools/closeup.py --help` and the fresh-reader procedure in [studies](../../studies.md). Give the reader every relevant full render and the corresponding study. Open all six pairs, keep the tool's result in [studies.json](studies/studies.json) and use the same comparison folder for the next reading.

## Earlier isolated builds and failures

All 39 stock tests and the isolated theatre export passed. The trial produced 183 models, 16 distant versions, 16 sheets and 462 solids. The heaviest view had 411,464 triangles, 46 joined draws, 14 sheets and three lights. The theatre route is 57.9 m and the hall route 79.5 m. Their visible and solid clearances are 3.79 and 3.44 m outside, 2.35 and 2.95 m inside. All 3,705 outdoor and 1,845 indoor exported walk points passed. The checker still warns on subtracting two infinite ray distances where there is no ceiling. Furnishing checks passed for 41 hall pieces and five on stage. Moving the live stand inward failed the walk. Restoring it and widening the earlier gaps fixed that. The first root fan failed underfoot before fitting hulls along the runners. The export later counted palm fronds as stone. Giving the pure leaf cards the shared leaf shape name left all the solid wood and earth in the walk. The two ferns at the door are now 46 cm plant rows.

The Aransel revision passed 50 stock tests, both furnishing checks (89 pieces inside and three outside), and 20 moving water rows. The first indoor furnishing run had twelve faults around stone fragments and accessory geometry. See the [work log](work.md). The first export stopped when the room placement record and the revised workshop differed. Run the same commands as for theatre with `sculptor` in its place, including `python record.py sculptor` before exporting. Omit camera names to render all the close views as well. The latest isolated export passed with 207 models, two distant versions, 18 sheets and 255 solids. The heaviest group of squares used 396,069 building and 5,037 furniture triangles, 31 joined draws, 14 sheets and two lights. All 1,934 outdoor and 2,378 indoor exported walk points passed. The 37.8 m outer route has 2.24 m drawn headroom and 8.36 m solid. The 107.8 m route below has 2.35 m drawn and 2.95 m solid. Two shifted stands hit the broken stones. Moved the loose fall and checked again. The knife was counted as building over the worktop. The goods check now verifies the visible pickup against the actual top. Keep its pickup reference linked to the goods row at intake, with the base weapon's handling and the place's soul trap effect.

## Still owed

The older review pictures predate this work. Do not use them as sign-off. Apply [water](../../water.md) to [the recorded basins](water.json), check movement and dry routes, and audit pickups using the measured stock in `kits/core/furnish`. Gandranen has 36 loose copies of 35 chosen titles. Eleven have individual measurements. Verify the other 24 against the owned assets because the viewer uses a generic book size. Review the yard and house volumes when reaching ArchHouse. Keep game files, their geometry and pictures private.

When building the game plugin, resolve placed IDs against the owned assets. The silver garnet ring (`Skyrim.esm:0877AB`) hangs on the eye in BathHalls. The plugin still needs to give the Bather’s Ring its faster healing effect. Check that the knife can be picked up once, and test equipment, bodies, interactions, swimming and lighting in game. The browser walks cannot confirm these.

After all six pairs pass, run from `cities/show-ayleid`:

```bash
names="theatre sculptor bath library gemin arches"
python plan.py
python profiles.py
python record.py $names
for scene in $names; do python route.py "$scene" || exit 1; done
python export_ay.py $names
python prove.py $names
```

Refresh the register, proof counts, page pictures and [seen.json](../../../cities/show-ayleid/draft/seen.json) without erasing previous findings. At the root check `python tools/studied.py check show-ayleid`, `python tools/loose.py check show-ayleid`, `python tools/shared.py owed`, `python tools/explore.py show-ayleid --walk --pictures`, `python tools/handover.py check show-ayleid` and `python tools/main_check.py`. Verify the original model and texture manifest before `python tools/export.py push show-ayleid`. Record the matching source and export on PR 26 for each review delivery. Leave the lane open until cleared.

## Separate inspections after 11:30 UTC

These are inspection records, including earlier results for spaces that have passed. Under the 1 January order, do not rescore a passed space or its other views. Look only at a changed spot. Gemin, arches and ArchHouse still require both inspections. For the loose items and held furniture check the position, size and reach using the measured stand-ins.

| Space | Clear views | Lowest score | Findings at last inspection |
| --- | ---: | ---: | --- |
| [ArchHouse](studies/own/ArchHouse.json) | 5 / 30 | 84 | at the fire irons, beneath the west light, the beds to let, the blanket chest, the cellar arch, the cellar grate, the cellar threshold, the cheese press, the common room, the cradle wall, the dish rails, the east niche, the elves' cellar, the gallery door, the kitchen arch, the kitchen, the kneading board, the landing shelf, the loft, the stair, the stone descent, the store wall, the upper flight, the wedding star, through the high pier |
| [BathHalls](studies/own/BathHalls.json) | 20 / 22 | 90 | rolled silver, worked silver |
| [BookTunnels](studies/own/BookTunnels.json) | 18 / 18 | 95 | Clear |
| [KeystoneHall](studies/own/KeystoneHall.json) | 13 / 13 | 95 | Clear |
| [SculptorsCourt](studies/own/SculptorsCourt.json) | 26 / 26 | 95 | Clear |
| [VaultsOfGemin](studies/own/VaultsOfGemin.json) | 15 / 15 | 95 | Clear |
| [arches](studies/own/arches.json) | 15 / 24 | 88 | along the loft eaves, at the door, at the spring, at the west shutters, at the yard fire, from the creek, from the yard, under the mat, up the flight |
| [bath](studies/own/bath.json) | 22 / 22 | 95 | Clear |
| [gemin](studies/own/gemin.json) | 12 / 16 | 91 | at the cleft, the way out, the cords, leaning bed |
| [library](studies/own/library.json) | 19 / 25 | 85 | along the worn edge, from the split, over the key, the east return, the rib, where the rib fell |
| [sculptor](studies/own/sculptor.json) | 19 / 19 | 95 | Clear |
| [theatre](studies/own/theatre.json) | 13 / 13 | 95 | Clear |

## Refreshing the owner's page

From the review checkout with its normal environment active, run the following to follow the newest published export. It fetches both refs, reads the exact source commit from the manifest and unpacks into a new folder under `work/scratch`. It leaves the current draft alone. The explorer writes to `work/explore/show-ayleid`. Use the same six scene and room IDs when replacing those assets on the page.

```bash
git fetch origin kits/id-ayleid:refs/remotes/origin/kits/id-ayleid
git show origin/kits/id-ayleid:cities/show-ayleid/refresh.sh | bash
```

To pin the 1 January delivery, use `bash -s -- 73c080bd929c6b5167682315469b641f4ed97096` at the end of the pipe. For packs without browser capture, use `PACK_ONLY=1 bash`. For files and hashes only, use `VERIFY_ONLY=1 bash`. The output includes the folder of the corresponding study scores and proofs. Read only the current close readings as scores.
