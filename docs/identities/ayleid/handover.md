# Ayleid kit · PR 26 · paused

Follow the owner’s [pause order](orders.md) of 1 January, 18:45Z. Resume only on a newer lead order. Check [PR 26](https://github.com/jtattersall09403/codex-city-kit-builder/pull/26) for comments beginning with `[lead]`. The lead merges. The only work branch is `kits/id-ayleid`. Read [requirements](requirements.md), [places](places.md), [kit use](../../../kits/ayleid-white/USE.md) and the [work log](work.md).

## Explorer and source

The lead took source `f6b472207ca9ee97725b7e6d504e3ae83383acd8` and export `2bb711f608f8f463d6ba11550e81fe3180e044a4` into Explorer. That pair verified all 1,421 files by hash, six scenes, six rooms and 14 door directions. The Gemin browser walk passed in both directions. Keep it for rollback. Read the pause comment for the latest source and export pins. All the geometry and art here are original. Use the held measurements in `kits/core/furnish`. The pack draws plain substitutes for held assets and loose goods. The game plugin resolves the recorded IDs against the owned assets.

The last successful joint build produced 1240 models, 116 distant versions and 65 texture maps from 31 sheets. The worst view used 410,040 triangles, 47 joined draws, 14 sheets and 3 lights. The heaviest group of squares used 413,779 built triangles and 5,043 for furnishings. All 1,004 exterior and 3,084 interior placements match the model set. All seven door pairs have reciprocal slots.

## Source ahead of the published build

The export that was running when the pause arrived stopped before writing models. The long `AyLipFigT0` had no structural surface for its distant model. The fix in `15c6fc3b5` splits both roof colonies at bare stretches. The geometry test confirms that each span is below 7 m and their combined triangles, UVs, colours and normals are identical. The table runner now also sits at the measured bearing. Both changes are unread. No new build was started after the order.

The current Python source includes the occupied porch, carved arches, creek kitchen, cellar fittings and ford changes. Generated room records and profiles were returned to the verified export in `ef98eab66` because mixing a new room with the old placement list failed the manifest check. All placements now match. The unexported room records are preserved at `15c6fc3b5`. Recreate them from source using the commands below before any future export. Do not publish the existing Data folder under the newer source hash.

## Independent study readings

The whole and the mean of the counted squares must each reach 95. Nine spaces have dated passes. Leave them closed. The separate picture inspections further down are diagnostic and do not supersede those passes. The five earlier physical findings were addressed at their locations. Recheck the new layout report after the next export. The earlier page pictures are historical.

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
| [gemin](studies/close/gemin.json) | 93 | 91.82 | The newer individual reading still finds streaks below the shelf and clipped roots. See the recovery notes below. |
| [VaultsOfGemin](studies/close/VaultsOfGemin.json) | 95 | 95.83 | Passed both checks after the grip, rail and bed changes. The guide nicks and channel grain remain minor details. |
| [arches](studies/close/arches.json) | 94 | 95.45 | All 24 individual pictures clear. The worn approach remains too regular. Improve the jointing of the bench shelf and the upper glazing. |
| ArchHouse | — | — | 20 of 30 clear. Check the hearth, window hanging, cupboard racks, arch trim and sorting table against the current bearings. |

## Remaining work, worst first

The paused experiments are preserved in commit `82083514cad0cbd1abc840f6d6df582457f5e6e0` on this branch. Its immediate revert keeps these trials out of the production sources. When work is authorized again, inspect `git show 82083514c` and apply the desired changes with `git cherry-pick -n 82083514c` on a clean checkout. Rebuild the corresponding records before drawing. No scratch files are needed.

1. **Gemin outside**. The last whole comparison predates the recess and mineral changes. The later experiment has a separate own reading, 11 of 16 clear. The slope cuts through roots near the right shelf and exposes pegs. Seat each root on the exposed triangles, reproject the underside of the shelf, round the spur and break the flat face on the nearest cord. Merely adding chips and hanging branches left those defects. The trial narrows the horizontal foliage, limits stretched UVs and keeps the walk clear. It is unread against the whole study.
2. **ArchHouse**. No complete study score yet. The source includes four cellar shelves with measured bearings. The 20 of 30 inspection used a preview missing the new sorting table entry. Its 0.50 m fallback suspended food under the 0.82 m board. Use the current made table for the render. The trial corrected this in a spot check, loaded the dish racks, shortened the skirting, shifted the window hanging and rail ends, changed the lime wash and added soot, split fire stones and tufted cushions. Unread as a full set. The trial furnishing check cleared 77 pieces and the route cleared 16 goods groups. Check the wall attachments and the seat wear first.
3. **Arches outside**. The whole is one point short. C3 was 88. Extra chips made the straight pavement border more obvious. The unread trial staggers and bends the paving, rounds the gravel, beds silt into the real terrain, supports the shelf on bronze knees, varies roof repairs and seats the lattice. Tall ferns caused a 0.304 m step. Shortening only the new verge did not help. Reducing the older brake at the bend brought it to 0.287 m. The 74.7 m yard and 71.5 m home routes pass on both surfaces. Recheck the walk after any further planting.

The last source also has targeted changes at the theatre verge, bath jar bearing and library slope. No fresh full reading is due on those accepted spaces. The Codex exemption in [codex.md](../codex.md) applies to cost reporting. The earlier builder’s recorded USD 11.12 remains unchanged. No shared component was outstanding at pause.

## Reproduce after release from pause

Run `bash tools/codex_setup.sh` at the repository root and run its last printed line in every new shell. Keep the original studies. Do not use Fal. Do not publish owned meshes, images or extracted shapes.

```bash
export OPENBLAS_NUM_THREADS=1
python kits/ayleid-white/sheets_ay.py
python kits/ayleid-white/sheets_ay.py AyBark AyFlood AyWelk AyQuartz AyRain AyShed AyLocks AyWash AySlate AyChased
python -m pytest -q tests/test_ayleid_stock.py
cd cities/show-ayleid
names="theatre sculptor bath library gemin arches"
python plan.py
python record.py $names
python profiles.py
for scene in $names; do python route.py "$scene" || exit 1; done
python export_ay.py $names
python prove.py $names
export QUICK_OUT=/tmp/ayleid-review THREADS=2 SIZE=2560x1568 AO=1 CLEAN=1 DRESSED=1
python quick_ay.py gemin outside at-the-cleft under-the-slabs the-right-shelf root-hairs the-cords
cd ../..
python tools/register.py check ayleid-white --here
python tools/loose.py check show-ayleid
python tools/furnished.py check show-ayleid
python tools/solved.py check show-ayleid
python kits/core/lite/water.py check cities/show-ayleid/draft
python tools/shared.py owed
python tools/handover.py check show-ayleid
python tools/main_check.py
```

Use [studies.md](../../studies.md) for independent readers. Use `tools/ownlook.py` for individual views and `tools/closeup.py` for paired sheets. Keep each verdict. Update the register, counts and camera evidence before publication. Pull before each push. Publish with `python tools/export.py push show-ayleid` on the clean pushed source, then verify with `python tools/export.py take show-ayleid "$(git rev-parse HEAD)" /tmp/ayleid-check/Data`. Send both pins to the lead.

## Separate inspections after 11:30 UTC

These are inspection records, including earlier results for spaces that have passed. Under the 1 January order, do not rescore a passed space or its other views. Look only at a changed spot. Gemin, arches and ArchHouse still require both inspections. For the loose items and held furniture check the position, size and reach using the measured stand-ins.

| Space | Clear views | Lowest score | Findings at last inspection |
| --- | ---: | ---: | --- |
| [ArchHouse](studies/own/ArchHouse.json) | 20 / 30 | 90 | at the fire irons, the beds to let, the cellar threshold, the common room, the dish rails, the east niche, the gallery door, the kitchen arch, the stair, the store wall |
| [BathHalls](studies/own/BathHalls.json) | 20 / 22 | 90 | rolled silver, worked silver |
| [BookTunnels](studies/own/BookTunnels.json) | 18 / 18 | 95 | Clear |
| [KeystoneHall](studies/own/KeystoneHall.json) | 13 / 13 | 95 | Clear |
| [SculptorsCourt](studies/own/SculptorsCourt.json) | 26 / 26 | 95 | Clear |
| [VaultsOfGemin](studies/own/VaultsOfGemin.json) | 15 / 15 | 95 | Clear |
| [arches](studies/own/arches.json) | 24 / 24 | 95 | Clear |
| [bath](studies/own/bath.json) | 22 / 22 | 95 | Clear |
| [gemin](studies/own/gemin.json) | 11 / 16 | 88 | the right shelf, root hairs, the crust, the cords, tilted courses |
| [library](studies/own/library.json) | 19 / 25 | 85 | along the worn edge, from the split, over the key, the east return, the rib, where the rib fell |
| [sculptor](studies/own/sculptor.json) | 19 / 19 | 95 | Clear |
| [theatre](studies/own/theatre.json) | 13 / 13 | 95 | Clear |

## Refreshing the owner's page

From the review checkout with its normal environment active, run the following to follow the newest published export. It fetches both refs, reads the exact source commit from the manifest and unpacks into a new folder under `work/scratch`. It leaves the current draft alone. The explorer writes to `work/explore/show-ayleid`. Use the same six scene and room IDs when replacing those assets on the page.

```bash
git fetch origin kits/id-ayleid:refs/remotes/origin/kits/id-ayleid
git show origin/kits/id-ayleid:cities/show-ayleid/refresh.sh | bash
```

To pin the known Explorer build, replace the last command after the pipe with `PACK_ONLY=1 bash -s -- 2bb711f608f8f463d6ba11550e81fe3180e044a4`. Use `VERIFY_ONLY=1` for files and hashes alone.
