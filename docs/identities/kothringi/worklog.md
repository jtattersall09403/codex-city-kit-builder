# Work log of the Kothringi lane, second session

30 December 2026. Decisions with their reasons; the pictures are in `cities/show-kothringi/progress/pairs/`.

## The studies

Sixteen pictures, one for each outside and each room, 0.88 dollars in all. Each was made with `google/nano-banana-3/edit` from the first session's own render of that view, so that the study and our picture share one plan and one eye and can be laid side by side. `studies/studies.json` has for each the prompt, the price, what was taken, what was left and the judgement. None was dropped. Two came with a thing the words forbid and it was left out: ribs like a Gothic nave in the hall of swords, and strips of tin for chimes.

## What the studies changed

- **The stone.** It was a flat sheet with a few raised stones. It is now a laid fieldstone sheet of our own with real joints, stones that stand out of the wall over it, dressed courses, and arches whose stones spring from their jambs.
- **Growth.** Nothing grew on the pieces. `ko_green` gives creepers up and down a wall, roots of the trees above and roots under a roof.
- **What hangs and what is worn.** `ko_dress` gives herbs, cloth, rope on pegs, shutters, wax; roofs have holes with day through them.
- **Metal** has its patina by height and by touch; bells, tubes and lamps are round from below.
- **Carving.** The figures were lumps. Head, hands and robe are now cut at three different steps, and hollows are shaded from the solid itself.

## Decisions

- Beads are pressed into faces that are built, and drawn with: threefold spirals on a wall, drifts in a cavern. Set on the planned face, or each in a cobble of its own, they were read as floating in four sittings.
- The captain's effigy was taken out for a coped lid cut with his sword: the sculpt read as a lump on every stone it was tried in. A sculpted knight is still what his tomb asks for.
- Herbs hang as items to harvest. Cloth, rope and tools that hang stay in the model, by the rule in the README.
- Moulds are bound shut. A bar in an open one looked like something to take.
- Outdoors the greater of two fires closer than 8.4 metres gives the light and the lesser burns without one: the limit is in `docs/cost.md`. Smoke gives none.
- The old white wall by the joint stays a plain stand-in: the held Ayleid pieces take its place in the game.
- The gallery of eye-windows behind faces is not shown as such: its two parts are, separately. It is not counted as covered.

- The fieldstone is dark in its joints and uneven in size. The first sheet, even and pale, was read as crazy paving in every room, and nothing else could lift a room above it.
- Loose books are chosen by title for who lives there: Chimes of Silver and Songs of the Stone-Nest People at the bell-founder's, Rhymes and Chimes in an opened grave, Heavy Armor Forging on the smith's bench, The Seasons of Argonia and the first Lusty Argonian Maid in the guest house. The dead Kothringi house has none: nothing written by them is held.
- What the explorer draws as a plain stand-in is named in each study's `leave`, so that no reader takes it for ours.

## Readings

Four sittings for faults by fresh readers. The fourth called even the two finished pictures of Thorn and Tsonac basic, so its marks are lower than the others'; its faults were cured all the same.

Square by square, against the studies (bar: 95 for the whole and for the mean of the squares):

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

The rest is in [handover.md](handover.md).

## 1 January 2027, from 12:18Z

- The shared surfaces taken in; stones in relief (`kits/core/lite/relief.py`) made for the walls a player walks beside and sent to main, with curtains tied back in round folds (`lite/drape.py`).
- Living rock is beds, not noise: `Q.beds` lays slabs that dip with the strata on a mine's walls, `cavefloor(slabs=)` splits a cave's floor. Both because the readers found painted rock washed out from near by.
- The room records are written by `rec.py`, not by `build.py`. Until 14:53Z the pictures showed rooms with the records of 13:19Z, so new pieces and goods were not in them. `bench/full.sh` now writes them in every build.
- Two readings a round from now on: our own pictures (`tools/ownlook.py`), then the studies (`tools/closeup.py`), one reader a scene with its rooms (`bench/ask.txt`, `bench/ownready.py`, `bench/ready.py`).
- The third house hung under the street is gone: it hid every house front on the quay.
- First export pushed at 15:05Z from 44a4eb99.

### Readings of 1 January, whole / mean of squares

| | 15:00Z | 15:50Z | 16:35Z | 18:10Z, with stones that are bodies |
|---|---|---|---|---|
| hill | 68 / 76.9 | 73 / 80.3 | 77 / 77.7 | 77 / 82 |
| HillHouse | 78 / 75.2 | 80 / 79.4 | 73 / 73.7 | 89 / 91 |
| deep | 82 / 86.0 | 76 / 83.0 | 80 / 82.7 | 78 / 82.1 |
| ChimeGallery | 73 / 73.3 | 66 / 61.4 | 73 / 72.9 | 66 / 65.9 |
| CairnHall | 88 / 88.2 | 86 / 85.2 | 87 / 87.4 | 80 / 78.2 |
| pool | 76 / 76.9 | 82 / 83.2 | 85 / 86.8 | 85 / 88.4 |
| RelicSmith | 78 / 76.2 | 80 / 74.2 | 82 / 82.8 | 86 / 88.8 |
| WetCellar | 79 / 80.1 | 82 / 80.1 | 87 / 88.0 | 87 / 88.0 |
| GuestHouse | 88 / 88.3 | 85 / 82.5 | 87 / 90.6 | 87 / 88.6 |
| NeighbourHouse | 81 / 83.8 | 86 / 84.9 | 83 / 87.6 | 90 / 90.1 |
| knights | 85 / 83.6 | 85 / 84.6 | 86 / 86.5 | 82 / 83.9 |
| Barracks | 87 / 86.4 | 76 / 83.3 | 86 / 87.1 | 85 / 86.4 |
| CaptainsTomb | 83 / 82.3 | 76 / 82.6 | 84 / 86.1 | 87 / 89.4 |
| seam | 74 / 75.0 | 86 / 85.0 | 78 / 78.4 | 81 / 83.3 |
| FounderHouse | 86 / 85.1 | 88 / 88.8 | 80 / 74.6 | 86 / 85.7 |
| Mine | 74 / 69.5 | 72 / 68.7 | 72 / 61.6 | 80 / 78.1 |

Three readers of one picture of the hill house gave 89, 86 and 83: take the middle of three. Exports were pushed at 15:05Z, 16:25Z and 18:06Z.
