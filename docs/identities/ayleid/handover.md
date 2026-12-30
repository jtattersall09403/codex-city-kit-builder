# Ayleid kit · PR 26

The working branch is `kits/id-ayleid`. The lead merges it. See [requirements](requirements.md) for the demand schedule, [USE](../../../kits/ayleid-white/USE.md) for joints and borrowers, and [work](work.md) for the decisions and the study comparisons.

## Rebuild

From the repository root run `bash tools/codex_setup.sh` and use its last line in each new shell. Then run

```bash
python kits/ayleid-white/sheets_ay.py
cd cities/show-ayleid
names="theatre sculptor bath library gemin arches"
python plan.py
python profiles.py
python record.py $names
python export_ay.py $names
python prove.py $names
```

For a change to one place, run `python route.py arches` and `python prove.py --build arches`, substituting the scene name. The latter builds in scratch. Keep all six names together when writing the final draft. Use `python look.py arches outside` and `python look.py arches inside` for the working pictures. The kept studies and the corresponding pairs have their own directories.

## Reading the show

* The theatre rises away from the marsh. Find the pierced bronze leaf behind the stage and take the stair to the last keystone.
* Follow the light well down to the sculptor’s work. Leave room for the posed dead at their pins.
* In the bath, find the ledge under the carved flower. Hold Q to swim below the flooded opening and release it to surface.
* At the broken dome, take the opening in the spill down to the three deposits and the half-cut tomb.
* In Gemin follow the hand ridge. The visitor carries the only light. Swim under the two low places.
* The family on the causeway has a second front door in the loft. Try both entrances, the weighing yard and the elven cellar below the storeroom.

The first, third, fifth and sixth walks are on the review page. Pack the other two with `python tools/explore.py show-ayleid --all` from the repository root. The ground is shared at 220 m centres.

## At intake

The public art shows the made stone, timbers, vegetation, furniture and fittings. Held furniture, loot, the books a reader can take, the ring and the posed dead are reservations by measurement or attachment. Check their actual placement, interactions, swimming and light in the game at intake. Keep those files and pictures private. Leave named rewards and puzzles, living Hist, trade ownership and the full extent of each place to its builder.

## What was measured

The [proof table](requirements.md#proof-by-scene) links all 28 kit parts to rooms and yards. The six layouts place 62 groups of loose things, with 173 individual item reservations. The seven pairs of doors include both approaches to the river house. The show uses 59 named cameras, of which the first eight per review scene are drawn for the owner’s page.

## Progress

Six layouts are built and the twelve study comparisons have been made. The first joint export exposed a light-spacing error and five spots on the causeway edge with no solid underfoot. Both are corrected in source. The new light and fire rows pass, and the new supports pass 1,546 points on the last scene. Finish the second joint export and walks, the independent picture reading and cures, the checks and the export branch.
