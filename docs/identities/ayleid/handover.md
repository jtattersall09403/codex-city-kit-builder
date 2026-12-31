# Ayleid kit · PR 26 · work in progress

Work on `kits/id-ayleid`. The lead merges. Read [orders](orders.md), the PR comments beginning with [lead], [requirements](requirements.md), [places](places.md), [USE](../../../kits/ayleid-white/USE.md) and the [work log](work.md). The evening order stops all new study and sculpt generation. Keep all twelve studies, including both Gandranen pictures. Build from the corrected place record where a picture makes no sense.

**Review build, 23:51 UTC on 30 December.** All six scenes and all six rooms are included. [Preview Aransel](../../../cities/show-ayleid/progress/aransel.md). All 60 cameras are in the default explorer selection. The owner requested the whole set for review even where the independent scores are short. This export is for review. The register stays in work.

Review source `0cefe2b61c132ce29a2ce67aed5b1d5315ef2f85` is on `kits/id-ayleid`. The matching `export/show-ayleid` commit is `d7a159de39cbeed7f61b20901a39be886bec05b6`. Downloaded all 852 files separately and verified their hashes. [Lead notification](https://github.com/jtattersall09403/codex-city-kit-builder/pull/26#issuecomment-8238520376). At the source commit run `python tools/export.py take show-ayleid 0cefe2b61` in a fresh checkout or use the refresh script below.

The joint build produced 737 models, 62 distant versions and 54 texture maps from 26 sheets. The worst view used 412,843 triangles, 46 joined draws, 14 sheets and three lights. The heaviest group of squares used 403,592 built triangles and 13,287 for furnishings. All 719 exterior and 2,746 interior placements match the model set. All seven door pairs, 9,985 outdoor and 8,290 indoor walk points, costs, emitters and plants passed. The shared walker's warning on infinite distances remains.

The new build includes the rain court paving, silver edge and broken stone, plus a clearer first view of the theatre. The 50 stock tests and both furnishing and route checks passed. All fourteen browser door directions passed individually on the first published version. The concurrent picture pass timed out. The serial pass found one dark view in Gemin. The revised falling water camera passed a separate browser check. The shared packer still writes Gemin but flags its lack of permanent lights. The room requests a visitor lamp as required by the place record. Keep the 23:51 pair until the next verification. The first review version at 28acb2849 and 5b9d40aef is still available.

Since that export the court has recessed silver flutes, chip bevels and a lotus cut at each slab. 50 stock tests, both furnishing checks and routes pass. Joint export passed. The sixth reading is below. Three more pictures cover the missing large pieces. The theatre picture passed. The second exterior review passed the stair after two changes to the shaft piers and new moulded step ends. The revised stakes have four eyelid cuts and different wraps. The remaining finding concerned grass and leaf stand-ins, recorded in seen.json. A new court revision opens the cornice, branches the cracks and darkens the inlay. The 51 stock tests, both furnishing checks and routes passed. The joint build passed with 853 files. The seventh court reading fell on the stark fracture lines and the ring planting.

## Independent readings

Scores give percentages of study quality and detail. Both the whole and the mean of the relevant squares must reach 95. Older entries marked equal without a close reading have no current score. The theatre pair passes. Both Aransel readings are now short.

| Space | Whole | Square mean | Status and next work |
|---|---:|---:|---|
| [theatre](studies/close/theatre.json) | 95 | 95.08 | Passed. C4 at 90 is the weakest for bends in the finest roots. Keep the graded wet joints, chased inlays, song door, arched rolls and fluted bases. |
| [KeystoneHall](studies/close/KeystoneHall.json) | 95 | 95.25 | Passed. Keep the sightline, pressed timber and wet flags. Weakest is C1 at 90 for press cracks and plate definition. |
| [sculptor](studies/close/sculptor.json) | 91 | 91.80 | New reading after changing the windings. C4 at 86 for stiff tails. Separate petal tiers and break up the moss. Previous version 95 and 95.50. |
| [SculptorsCourt](studies/close/SculptorsCourt.json) | 91 | 89.83 | Seventh reading. Tone down dark lines along fractures and vary the growth on the rim and plinths. |
| bath | — | — | Unread. Leaning columns, scaled rim, shell stair and rear arcade. |
| BathHalls | — | — | Unread. Roof grille, carved panels, bench and banded ledge. |
| library | — | — | Unread. Replace the book slope with fallen dome ribs, earth, stone and ferns. Build two galleries under the remaining half. |
| BookTunnels | — | — | Unread. Rebuild as three descending stone-vaulted levels of books, scrolls and tablets. Include the reading stand and tomb. |
| gemin | — | — | Unread. Leaning rock folds and moss. |
| VaultsOfGemin | — | — | Unread. Hollow the stone, curve the rail and bench, test the hand ridge and light with the visitor carrying it. |
| arches | — | — | Unread. Piers, arch bands, small panes, yard, porch and steps. |
| ArchHouse | — | — | Unread. Kitchen, shelves, textiles, stair posts, carved trim and titled goods. |

Continue the sculptor and its court. At every new scene pull, merge origin/main, check the orders and lead comments and run `python tools/register.py uptake ayleid-white`. Keep each pair together. Push after each finished scene and at least hourly, pulling first.

## Rebuild and draw

From the repository root run `bash tools/codex_setup.sh` and use its final line in each shell. A bare paint command fills missing sheets. Explicit names repaint changed sheets in a reused cache.

```bash
export OPENBLAS_NUM_THREADS=1
python kits/ayleid-white/sheets_ay.py
python kits/ayleid-white/sheets_ay.py AyBark AyFlood AyWelk AyQuartz AyRain AyShed AyLocks AyWash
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

## Results and failures

All 39 stock tests and the isolated theatre export passed. The trial produced 183 models, 16 distant versions, 16 sheets and 462 solids. The heaviest view had 411,464 triangles, 46 joined draws, 14 sheets and three lights. The theatre route is 57.9 m and the hall route 79.5 m. Their visible and solid clearances are 3.79 and 3.44 m outside, 2.35 and 2.95 m inside. All 3,705 outdoor and 1,845 indoor exported walk points passed. The checker still warns on subtracting two infinite ray distances where there is no ceiling. Furnishing checks passed for 41 hall pieces and five on stage. Moving the live stand inward failed the walk. Restoring it and widening the earlier gaps fixed that. The first root fan failed underfoot before fitting hulls along the runners. The export later counted palm fronds as stone. Giving the pure leaf cards the shared leaf shape name left all the solid wood and earth in the walk. The two ferns at the door are now 46 cm plant rows.

The Aransel revision passed 50 stock tests, both furnishing checks (89 pieces inside and three outside), and 20 moving water rows. The first indoor furnishing run had twelve faults around stone fragments and accessory geometry. See the [work log](work.md). The first export stopped when the room placement record and the revised workshop differed. Run the same commands as for theatre with `sculptor` in its place, including `python record.py sculptor` before exporting. Omit camera names to render all the close views as well. The latest isolated export passed with 207 models, two distant versions, 18 sheets and 255 solids. The heaviest group of squares used 396,069 building and 5,037 furniture triangles, 31 joined draws, 14 sheets and two lights. All 1,934 outdoor and 2,378 indoor exported walk points passed. The 37.8 m outer route has 2.24 m drawn headroom and 8.36 m solid. The 107.8 m route below has 2.35 m drawn and 2.95 m solid. Two shifted stands hit the broken stones. Moved the loose fall and checked again. The knife was counted as building over the worktop. The goods check now verifies the visible pickup against the actual top. Keep its pickup reference linked to the goods row at intake, with the base weapon's handling and the place's soul trap effect.

## Still owed

The older review pictures predate this work. Do not use them as sign-off. Apply [water](../../water.md) to [the recorded basins](water.json), check movement and dry routes, and audit pickups using the measured stock in `kits/core/furnish`. Choose at least 24 actual books by title for Gandranen, including the specified spell and skill books. Replace generic volumes in the yard and house. Keep game files, their geometry and pictures private. Held goods, bodies, interactions, swimming and final lighting need intake checks.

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

## Refreshing the owner's page

From the review checkout with its normal environment active, run the following to follow the newest published export. It fetches both refs, reads the exact source commit from the manifest and unpacks into a new folder under `work/scratch`. It leaves the current draft alone. The explorer writes to `work/explore/show-ayleid`. Use the same six scene and room IDs when replacing those assets on the page.

```bash
git fetch origin kits/id-ayleid:refs/remotes/origin/kits/id-ayleid
git show origin/kits/id-ayleid:cities/show-ayleid/refresh.sh | bash
```

To pin the first review version even after the next export, use `bash -s -- 5b9d40aef` at the end of the pipe. For packs without browser capture, use `PACK_ONLY=1 bash`. For files and hashes only, use `VERIFY_ONLY=1 bash`. The output includes the folder of the corresponding study scores and proofs. Read only the current close readings as scores.
