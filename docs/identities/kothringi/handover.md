# Kothringi: handed over, 30 December 2026

The kits are **not finished**. The code, the furnishing, the doors and the register rows pass their checks. The look does not: the bar is 95 for the whole and for the mean of the squares, and no scene or room is there. It has not been exported with `tools/export.py`, and nothing of this branch was merged into main.

## How far it is

Whole picture / mean of its squares, each reading by fresh readers with `tools/closeup.py`. From the third on, the old scores were emptied first: readers who saw them repeated them.

| Scene or room | First | Fourth | Fifth, the last |
|---|---|---|---|
| ChimeGallery | 52 / 44.4 | 58 / 55.8 | 52 / 48.7 |
| Mine | 60 / 48.2 | 62 / 56.2 | 62 / 53.6 |
| HillHouse | 52 / 49.1 | 74 / 71 | 65 / 63.6 |
| NeighbourHouse | 66 / 55.8 | 77 / 76 | 70 / 70.4 |
| WetCellar | 66 / 59.4 | 70 / 64.3 | 76 / 70.5 |
| pool | 76 / 76.5 | 83 / 81 | 78 / 77.2 |
| Barracks | 68 / 59.3 | 82 / 77.1 | 80 / 76.5 |
| hill | 74 / 68.4 | 85 / 84.8 | 79 / 78.9 |
| deep | 74 / 74.3 | 80 / 84.7 | 78 / 83.1 |
| knights | 72 / 69.1 | 82 / 84.2 | 80 / 82.1 |
| seam | 70 / 69.4 | 82 / 82 | 82 / 81.5 |
| CaptainsTomb | 72 / 63.2 | 81 / 86.1 | 82 / 81.7 |
| FounderHouse | 68 / 65.4 | 86 / 84.9 | 82 / 83.0 |
| CairnHall | 74 / 72.2 | 89 / 87.9 | 83 / 84.0 |
| RelicSmith | 72 / 71.1 | 89 / 89.8 | 89 / 89.9 |
| GuestHouse | 82 / 74.6 | 94 / 93.8 | 90 / 89.5 |
| Mean of all | 68.6 / 63.8 | 79.6 / 78.7 | 76.8 / 75.9 |

Two readers of the same thing differ by up to nine points: nothing was changed between the fourth and fifth readings but rubble, lashings, straw and a rail, and the guest house went from 94 to 90. Read a change of less than ten as no change.

Nothing was changed after the last reading. The last sitting for faults is only half recorded: its reader got no picture for the first sixteen of 23, so those rows were left out, and `tools/handover.py check` lists those pictures as unread.

## Start here

```
pip install -r requirements.txt scikit-image fast-simplification
git clone https://github.com/ousnius/nifly work/scratch/nifly      # commit 108d7d61; compile src/*.cpp into build/libnifly.a (docs/site-kit.md)
export NIFLY=$PWD/work/scratch/nifly
python kits/kothringi-stone/ko_paint.py cities/show-kothringi/draft/maps [KoField ...]     # the sheets; draft/maps is not committed
python cities/show-kothringi/rec.py [scene | scene:Room]             # rooms and their faults, under a minute
python cities/show-kothringi/bench/limits.py                         # models over their size; bench/flat.py: solids with no thickness. Both before a build
bash cities/show-kothringi/bench/full.sh                             # all: build, pack, draw at 1600 and at 2560 (into work/explore/show-kothringi/big). 13 to 15 minutes: in the background
python tools/explore.py show-kothringi --all --walk                  # 22 door crossings, no fault on the last build
```

`bench/part.sh` builds only the scenes in its `--only=`. To read: `bench/close.txt` has a line for each study (folder, study, renders, names) and `bench/ask.txt` is the reader's brief. Four readers with four lines each take three minutes. Empty the scores in `work/closeup/kothringi/*/form.json` first.

`bench/full.sh` and `part.sh` were moved here from a scratch folder at the end and only checked for syntax.

## What is left, worst first

1. **ChimeGallery**: chimes A3, A4: tubes need chain links and bead strings between them; wall A1, C2: one polygon sheet, wants coursed split stone modelled in relief; graves B3, B4, C4: block piers and coursed sills, not long bars; put skulls and urns where the view sees them.
2. **Mine**: rock at arm's length B4, A4, C4: the sheet is stretched and smooth there. Try `lite/hollow.py`'s `skin` and `beds` for the whole gallery instead of `ko_deep.gallery(mat=ROCK)`; the round pegs are `stick` stones: take those out; lamp ledge at B1; patina on the near tubes.
3. **HillHouse**: roof roots and the smoke hole A3, chime A4 (cast bells, not tubes), lashings A1, A2, moss and grit C2.
4. **NeighbourHouse**: shelves and table B3: canes, spools, tools; roof A1 to A3; hanks differ too little; coils A4, B4 stiff; weave in the cloth B1.
5. **WetCellar**: plank floor C2 to C4: separate boards with open joints (`cover.boards`), moss; roots A4 sit off the wall; walls A1 to A3 want damp and slime (`sheets/stains.py`).
6. **pool**: sunk ring C1, C2: `drum` with a broken head reads as cubes; hung huts B2 all alike; cloth and pots on the hung street; reeds on the bank C4.
7. **Barracks**: windows B4, B1; moss and cobweb in the vault; straw and leaves C1; the band on the rack is flat green.
8. **hill**: way C2, wall foot C1, cairn C3: litter, loose stones, moss; black slot in the great dome B2 where two sectors meet; tower stump.
9. **deep**: bank B1, B4: bare earth. Two ways failed: climbers in rows (curtains), rock and roots with short spills (bare). Try `lite` shaped earth with a mossed ledge; hoist wheel A3.
10. **knights**: pillar heads B4, B1: still read as slabs and a log. One carved capital, sculpted, would do it; ribs A1 to A4 want worn edges and moss.
11. **seam**: ivy and roots on the cliff A1, A2; shelves and a lantern in the forge B2; cart wheels are the explorer's.
12. **CaptainsTomb**: lid B2, B3: read as roundels, no effigy. The sculpted effigy scored 38, the carved lid 58 to 65: a proper sculpt is what is missing; hanging lamps A1, A4; wax drips C2.
13. **FounderHouse**: curtain B2 (weave, softer folds), fire C3, bells and a mould on the shelf B1.
14. **CairnHall**: vault A2, A3: an open skylight with roots and moss; stalactites are smooth cones.
15. **RelicSmith**: rack B4: heavier, jointed, with a base; crossed laths tied in red A1 to A4.
16. **GuestHouse**: herb rail B4: garlic and chillies between the bunches; the blue cloth B1. It is the nearest: 94 and 93.8 in the reading before.

Everywhere: the fieldstone is one sheet with real stones standing out here and there. It lifted every room by ten points or more, and it is now what holds them: the readers want stones with faces of their own. That is geometry near the eye or a sculpted, baked wall panel.

## What was tried and failed

- Adding more small things to every room at once: the fourth and fifth readings did not move. Take one room by itself. The gallery gained 13 points when one real fault was found by looking at one picture at full size.
- The captain as a sculpted effigy: a lump on any stone. Beads each in a cobble of its own: read as floating.
- `lessons.md` in `cities/show-kothringi` has the rest.

## Owed to others, or by them

- The explorer draws books, cloaks, skulls, bedding, chests and arms on racks as plain stand-ins or not at all. Each study's `leave` says so.
- The intake lays the held Ayleid pieces where the joint in the cairn hall has its stand-in wall (`draft/reservations.json`), and moving water by `docs/identities/kothringi/water.json`.
- No Fal: there is no credit. The sixteen studies made for 0.88 dollars are the bar.
- In a full run of the tests, `test_pack.py` and `test_profile_lod.py` failed 20 times, and passed when run alone. Whether main does the same was not settled. `test_tsonac_rooms.py` (needs `bpy`) and one test of `test_tsonac_exterior.py` fail on main too. The tests were not run again after the later changes to the kit.
