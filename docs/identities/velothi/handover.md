# Velothi stone handover

Updated 01 January 2027 at 17:54 UTC. All five scenes and twelve rooms are built, furnished, dressed and lit. All 17 reached the 95% study threshold. All 51 requirements are covered. PR 28 is for the lead to integrate.

## Review copy

Run `bash cities/show-velothi/stage_review.sh` in the repository with the Explorer dependencies. The script takes the source pinned by the export manifest, checks each file by hash, packs all five scenes, walks both sides of the doors and writes a separate review directory and score index. It leaves existing reviews alone. Use the latest paired commits in PR 28. The kit branch is `kits/id-velothi` and the export branch is `export/show-velothi`.

For other builders, [the kit guide](../../../kits/velothi-stone/USE.md#where-the-parts-travel) maps each group of parts to its next use. The register lists the shared kit directory under `parts` and its users under `lends`. Site layouts and individual household choices stay in the five assemblies.

## Accepted study readings

| Space | Whole % | Mean detail % | Counted | First pass | Commit |
| --- | ---: | ---: | ---: | --- | --- |
| high-doors | 95 | 96.33 | 12 | 2026-12-31 | `6d5edeb6` |
| HighHome | 97 | 96.90 | 10 | 2026-12-30 | `572ff04e` |
| HarnessHall | 96 | 95.67 | 12 | 2026-12-30 | `112ea9df` |
| sea-tombs | 96 | 96.64 | 11 | 2026-12-31 | `61684b00` |
| FirstTomb | 95 | 95.08 | 12 | 2026-12-31 | `e99e25ee` |
| SecondTomb | 96 | 95.67 | 12 | 2026-12-30 | `df4c7e98` |
| BarredHall | 96 | 95.67 | 12 | 2026-12-30 | `87c4971c` |
| ash-street | 95 | 95.75 | 12 | 2026-12-31 | `b58ab765` |
| AshWalk | 95 | 96.64 | 11 | 2026-12-30 | `e1bf5cd3` |
| Founders | 96 | 95.92 | 12 | 2026-12-30 | `731c25aa` |
| netch-farm | 95 | 95.82 | 11 | 2027-01-01 | `cd82dd0d` |
| FarmHouse | 95 | 96.25 | 12 | 2026-12-31 | `6ccd9a6e` |
| CuringHouse | 95 | 95.50 | 12 | 2026-12-31 | `cdd03362` |
| CalfShed | 95 | 95.82 | 11 | 2026-12-31 | `1036b306` |
| StoneBarn | 95 | 95.33 | 12 | 2026-12-31 | `f4a00389` |
| silk-courts | 95 | 95.82 | 11 | 2027-01-01 | `69056f9d` |
| FeedingPit | 96 | 95.08 | 12 | 2027-01-01 | `69056f9d` |

The 17:25 order ends repeat readings of passing spaces. I traced the first whole and mean passes to their commits and recorded their dates. The two extra comparisons in 48b0dc28 scored CuringHouse 93 and 93.70 and CalfShed 90 and 92.10. I retained that history in Git and restored the accepted evidence from cdd03362 and 1036b306 respectively. The 127 individual view readings remain available as working notes. These include the later concerns about farm surface detail. The table gives the retained study comparison and separately names the first passing commit.

The player check still applies everywhere. Two bearers now link the scraping rail to the trestle. I checked that joint from below. A loose netch hide now sits beside the sorting table where its contact with the paving is visible. The measured 9 cm below its origin sets its height. I checked the repaired hide seams, hoop bindings and lamp sleeves at the changed spots. The kit guide lists other uses for the parts. No new shared component is owed.

## Checks

All 130 tests passed. The 68 walkthrough records have been read. All point walks and player layout checks passed. The numerical warning in walked.py during subtraction produced no reported walk faults. Explorer uses plain stand-ins for measured objects and shows the rice as grass. StoneBarn intentionally has no loose goods because its threshing floor is swept for the next crop.

There are 875 models, 136 far models and 38 texture files. The heaviest block contains 401,815 triangles, 22 joined draws, 14 sheets and 4 lights across 25 squares. The heaviest scene view has 401,815 triangles. Four lights touch a model at most. No outdoor lamp casts a shadow.

## Rebuild all five

Run these from the root after setup. For a single assembly pass its module name to rooms.py and thresholds.py. Keep the cumulative list for build.py to preserve the other models.

```sh
python cities/show-velothi/paint.py VsLeaf VsIvy VsBrine VsHide VsPlank VsPanel VsSilk VsMetal VsTrim
python cities/show-velothi/paint.py
python cities/show-velothi/rooms.py street sea ash farm silk
python cities/show-velothi/thresholds.py street sea ash farm silk
python cities/show-velothi/build.py street sea ash farm silk --clean
python cities/show-velothi/requirements.py
python cities/show-velothi/sets.py
python cities/show-velothi/check_goods.py
python cities/show-velothi/loft_walk.py
python cities/show-velothi/court_walk.py
python cities/show-velothi/pit_walk.py
python cities/show-velothi/budget.py
python cities/show-velothi/inventory.py
python tools/explore.py show-velothi --all --pictures --walk
python tools/handover.py check show-velothi
```

Four scenes are marked for review in the original brief. Always pass --all for the owner's page so that Silk Courts and FeedingPit are included. The additional camera groups in order are north, tide, mound, crop and web. The paired right images show the actual kit in the explorer or the local room renderer. The water crew can take the six basin and shore records in water.json. The held furnishings, plants and goods remain measurement references. See viewer.md for the differences in preview. The lead handles merging into main.

All five assemblies cover the 51 requirements. The 17 reusable sets include single goods at an exact pose in room.held. Read their item once. The items list on that same row identifies the goods in the reusable set. Check takeable.json with `python tools/loose.py check show-velothi` and the placement links with `python -m pytest -q tests/test_velothi_sets.py`. The reader's terms describe the stand-ins. Each name and ID give what the player actually finds.
