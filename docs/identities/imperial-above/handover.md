# Imperial above ground: handover

Paused on 1 January 2027 by the order of 18:45Z in [orders.md](orders.md). Nothing is owed to main: every shared cure of this lane is there. The kit is not merged, and is not finished: three of its nine scenes and rooms have passed.

## Where it stands

Scores are out of 100, the whole and then the mean of the squares; the bar is 95 for both. Each was given by a fresh reader, and is saved in `studies/studies.json` and `studies/close/`. Where there were three readings the middle one is kept.

| Scene or room | Kept score | Read on | State |
| --- | --- | --- | --- |
| `drowned-street` | 97 / 97.5 | round 13 | Passed. Later shared changes were looked at, not read again |
| `LampTower` | 95 / 96.3 (others: 96 / 97.3, 94 / 96.6) | round 16 | Passed. Its corbels and wall facets changed in round 17: looked at, no worse |
| `GateBarracks` | 95 / 95.4 (others: 96 / 97.5, 95 / 95.0) | round 17 | Passed |
| `VillaRooms` | 95 / 92.8 (others: 97 / 92.5, 95 / 93.8) | round 17 | Short by its squares only |
| `GateRoom` | 91 / 90.8 (one reading; 80 three rounds before) | round 17 | Short, and rising |
| `BeastPit` | 88 / 85.3 (one reading) | round 17 | Short |
| `flooded-fort` | 92 / 90.5 | round 12 | **Changed since and unread** |
| `reef-light` | 91 / 91.9 | round 12 | **Changed since and unread** |
| `cage-watch` | 87 / 89.3 | round 12 | **Changed since and unread** |

Our own pictures were gone over square by square (`tools/ownlook.py`) in rounds 11 and 12, never to an end: no scene has an `own/` record. The lowest levels then: reef 58 to 70, street's pipes 64, villa's stair 66, lamp tower 74 to 82, barracks 76 to 82, cage 82 to 89. What has passed needs no such look (order of 17:25Z); the other six do.

## Checks, on round 17

| Check | Result |
| --- | --- |
| Doors walked | 10, no fault |
| `lite/cost.py` | Inside the limits on round 16; round 17's export passed the same limits |
| `tests/test_imperial_above.py`, `test_lite_ways.py`, `test_shared_pieces.py` | Pass |
| `shared.py owed`, `furnished.py check` | Nothing owed |
| `solved.py check` | Fails, on other folders (`cities/dressing`, `cities/rocks`, `cities/tsonac` among them); it names no file of this kit |
| `register.py check --here` | 5 faults, all `fort-thornmoth`'s |
| `lite/layout.py` | 1 finding: the rails of the scaffold's lookout are taken for a frame off its wall. Three cures of the rails and the tent did not clear it |
| `studied.py check`, `loose.py check` | Fail: six scenes are short, and no reader has yet said what a player would take (`takeable.json` is not begun) |
| `handover.py check`, the whole test suite | Not run |

## What is left, worst first

1. **BeastPit.** Coping and bench show the same dents on every stone and lie as thin slabs: lay them with `stone.faced`'s way of carrying the sheet on, in longer and thicker stones. The great rings read as having no plate: make the plate larger and darker. Cage hoops are polygons: more sides. The pens are black: their glows were raised to 11 watts and it is not enough. Their vaults are still painted brick.
2. **cage-watch.** Read it first. The worst square was the paving at the stair's foot (70); since then it has larger flags, a wider landing, braziers, a jib on straps and heavier corbels.
3. **flooded-fort.** Read it first. Since its reading: larger slates on the lean-to, a hurdle of withies, mortar joints, stones right through the openings, rubble on the banks. Not touched: the blocked culvert's flat back (82) and growth on the torn tower (84).
4. **GateRoom.** Its ceiling (80): set the joists closer and let them show under the boards. The hearth's fire dogs read as paddles. Floorboards still look even.
5. **reef-light.** Read it first. Since its reading: the stair is built anew, the shed has a plinth and buttresses. The sail's inside is still one weave.
6. **VillaRooms.** Pale slabs on the floor by the back room's wall read as paper: they are the skirting of the partition seen from above (`stone.skirting` in `street.py`). The arch's stones show slits. The alcove's shelves want more goods and a patterned back. The net's floats are faceted lumps.
7. Then the end of the work: `takeable.json`, one cold sitting (`handover.py reader show-imperial-above`), the register row's state, merge to main.

## What was learnt

- **Look for the shared owner.** Most gains came from one fault in the kit that readers named differently in every room: joints that showed more stone instead of mortar, a sheet smeared down the sides of arch stones, bricks never laid because a check looked for stone first.
- **What failed.** A tint of green on whole stones (reads as paint; `growth.tufts` in the joints does not). Creepers indoors (read as potted bushes). A corbel of five thin slabs, then one in a single twisted surface; the one in five close courses holds. Straw strewn on a floor (reads as needles). A shallow strongroom: only a real way on behind it (`stone.passage`) gave depth.
- **Readers differ by five points and more** on the same pictures. Near the bar take three and keep the middle one.

## Start here

Python is `.venv-bpy/bin/python` (Blender inside, no pytest); tests run with the system's `python3 -m pytest`. Builds need `export NIFLY=` the folder of the model writer ([the writer](../../site-kit.md)).

| To | Run |
| --- | --- |
| See one view in seconds | `QUICK=1 .venv-bpy/bin/python cities/show-imperial-above/look.py fort 6 7` (views count from 1; modules `cage`, `fort`, `light_`, `street`) |
| See one piece | `QUICK=1 .venv-bpy/bin/python kits/imperial-above/look.py "stone.corbel()@-60,.3,1"` |
| Furnish and check a module | `QUICK=1 .venv-bpy/bin/python cities/show-imperial-above/furn.py fort`. Never while a round builds: both write the draft |
| Build and draw all, 8 to 10 minutes | `WALK=1 cities/show-imperial-above/tools/round.sh "cage fort light_ street" cage-watch flooded-fort reef-light drowned-street`. It ends with ROUND DONE or BUILD STOPPED |
| Cut pictures for readers | `cities/show-imperial-above/tools/cut.sh r18 cage-watch` |
| Brief a reader | `tools/close-one.txt` beside it for one of three readings, `tools/close.txt` to keep the verdict at once, `tools/own.txt` for our own look |

The pictures of each round were on the session's machine only. `round.sh` draws them again from this tree.
