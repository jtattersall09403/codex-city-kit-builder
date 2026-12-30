# Handover of the Velothi lane

## 30 December 2026, after the change of builder

The old STOP note belongs to the earlier session. The later lead comment on PR 28 gives this lane to Codex. Read orders.md before continuing. The earlier handover is in git history.

The first complete assembly is High doors. The three comparisons in cities/show-velothi/progress/pairs belong to the street, the driver's house and the harness hall. There are twelve review views including four reverse angles in review.json. The captain's stair runs down to the shells and the burial chamber in one cell. The two landings, the street, the camp, house and hall are furnished. Only the kit's own models go into the export. Measured goods, furniture and plants remain references.

From the repository root, activate the environment printed by tools/codex_setup.sh. The following rebuild the first scene on its own in a fresh copy.

```sh
python cities/show-velothi/paint.py
python cities/show-velothi/rooms.py street
python cities/show-velothi/thresholds.py street
python cities/show-velothi/build.py street --clean
python tools/explore.py show-velothi --scenes high-doors --pictures --walk
python cities/show-velothi/inspect_views.py high-doors north
```

For a cumulative build pass every built module to build.py. Run record.py for new views. Add --refresh to update sight lines after a change. Existing rows keep their earlier reading through handover.py cured. Regenerate the furnishing groups with cities/show-velothi/sets.py and the coverage table with requirements.py.

The second assembly is Sea tombs. Build with `python cities/show-velothi/build.py street sea --clean` after running rooms.py for both. Explore sea-tombs and add `python cities/show-velothi/inspect_views.py sea-tombs tide` for the west face, reverse views, road and piers. Run loose.py to test for a group of goods that finds no room in preview.

The third assembly is Dralas Tomb. Build with `python cities/show-velothi/build.py street sea ash --clean` after rooms.py. Explore ash-street and add the mound views. The east door takes the visitor into AshWalk and the high wet sill leads to Founders. The three comparisons are ash-street, AshWalk and Founders. The bank returns use pairs of top points, one pair at each height. Keep the long shell cap off a stepped run.

The fourth assembly is Crooked Causeway. Run rooms.py farm, then build.py street sea ash farm --clean. Explore netch-farm and add the crop views. Use the doorway on the left at dusk for the Vandrels’ house, the next on the right for the brine room. Take the stairs in the last dome to Saveri’s bed. The bare barn is under lock round the bend. The branch includes both a single selection by group and furnish_many for distinct inventories. It tests a hundred choices apiece for the two houses, ash street and the harness hall. Run thresholds.py farm to check that the slabs stop at each foundation and carry the arrivals. Run loft_walk.py on a built draft to sample the farm floors and check the stair reaches the bed. Run budget.py for each light contact and inventory.py for the export list. The field rows carry rice locations and the explorer uses grass there. Add the herd and its behaviour at the place.

The fifth assembly is Virtluush. Start on the reed path. Take the south gate, the east gate and then the north gate. Beyond the bronze door the landing is 6.6 m above the feeding floor. Follow the rings to the two empty cages, keeper offerings and the apprentice’s bed. The kit demonstrates one stretch. Build the four halls, cistern and vault for the actual place.

## Rebuild all five

Run these from the root after setup. For a single assembly pass its module name to rooms.py and thresholds.py. Keep the cumulative list for build.py to preserve the other models.

```sh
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
python cities/show-velothi/inspect_views.py silk-courts web
```

The first four are on the review page. The command with --all includes the extra ruin. The additional camera groups in order are north, tide, mound, crop and web. For each of the 17 studies the paired right image is an explorer render of this kit. The water crew can take the six basin and shore records in water.json. The held furnishings, plants and goods remain measurement references. See viewer.md for the differences in preview. The lead handles merging into main.

All five assemblies cover the 51 requirements. The 17 reusable sets include single goods at an exact pose in room.held. Read their item once. The items list on that same row identifies the goods in the reusable set. Check takeable.json with `python tools/loose.py check show-velothi` and the placement links with `python -m pytest -q tests/test_velothi_sets.py`. The reader's terms describe the stand-ins. Each name and ID give what the player actually finds.

The first walkthrough cleared the twelve revised views of Virtluush. All 68 walkthrough readings are in draft/seen.json. The later study comparison is a separate check, still under way. For a new place start with the six outlines in kits/velothi-stone/USE.md and add the place-specific dressing in requirements.md. The export contains the kit’s own geometry and sheets. The lead can identify the corresponding source commit in its manifest.

## Review under the owner's new rule

Use the latest verdicts in studies/close, with the matching rows of studies/studies.json. Each of the 17 views needs both the whole and the mean of the counted squares at 95 or better. The earlier walkthrough and the original pairs alone cannot clear that check. Keep the original squares through revisions. The further groups in review.json include riders, porters, shoal, island, nets, coast and robbers. Each gives a closer view of the work behind another piece or below the edge of the main frame.

The new shared checker uses tools/loose.py during a build. The lane's own test of the placement of every goods row is now check_goods.py. Run both. The shelf's foot and board thickness now add up to its former elevation. Its head field gives the free space for the goods.

## Second sitting, around 19:35 UTC

HighHome has passed the independent scoring check on both measures. Keep the house and the positions of its lights. HarnessHall's last two weak details are the cracked bed of the road and the facing of the nearest fluted pier. Both read differently from the aisle and from the racks. In the street take the close views in porters as well as the avenue. Use the hall's own long view for the first comparison.

For Dralas read the sill, the ash under the fork, the joints at the feet of the walls and the stepped shoulders of the lintel. Look at AshWalk from both ends. The two duckboards at the entry have their own supports, under the loose pick, food and packing. For Bala Karag check the two stones at the near edge of the shaft at water level. The island tombs share the lamp and salt details. The first walk through the farm and silk courts is complete but those pairs still need their full art pass under the later rule.

Refresh the measured kit row and all five scene bounds after each full build. The old export is the earlier walkthrough. Update it only when the complete revised kit is ready. None of the later comparisons can be inferred from that export.
