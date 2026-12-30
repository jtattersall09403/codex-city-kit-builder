# Root-canopy: handed over, 30 December 2026

Written by the first session of this lane, which had no Fal tools, on the lead's order of about 13:35. The kit is **not finished**: no scene has been held against a study, and main's brief now asks that of every scene and room.

## Start here

```
pip install -r requirements.txt bpy                       # bpy only for a look in Cycles; the explorer needs none
git clone https://github.com/ousnius/nifly (at 108d7d6), build libnifly.a as targets/skyrim-se/compile.sh does
NIFLY=<nifly> python cities/show-root-canopy/build.py [village rootroad eggbank caps fallen]     # about 25 s for all; a scene named is made again, the rest is remembered
python tools/explore.py show-root-canopy --scenes crown-village --pictures --walk                 # run the five side by side: about 90 s in all
python cities/show-root-canopy/seen.py                    # the explorer's pictures, small, into progress/pictures and seen.json
python cities/show-root-canopy/rooms.py trunk_house       # one room and its furnishing check: 2 s
```

A scene's code changed and nothing moved: name the scene, or `build.py` uses what it remembers (`work/root-canopy/*.pkl`). `draft/Data` is ignored by git on purpose; `tools/export.py` sends it.

## Done

- **Requirements** ([requirements.md](requirements.md)): 45 places read, 37 shared parts, 12 left to one place each. The five scenes use all 37: 95 in 100 of the needs, counted by use.
- **The kits' code.** `kits/root-and-sap`: `trunk.py` (standing, broken, fallen), `roots.py` (great root, arch, ramp, cage, disc, curtain, stilts), `road.py` (tunnels and chambers that all end in one ring), `sap.py`, `cell.py` (rooms cut from a trunk, stairs, the door leaf), `grown_furniture.py`, `dress.py`, `rootkit.py` (sheets, looks, stocks). `kits/canopy`: `decks.py`, `hung.py`, `lodge.py` (Sedge-Wardens), `crown.py`, `lamp.py`. `kits/spore-tree`: `fungus.py`.
- **In the library:** `kits/core/lite/strand.py` and `kits/core/sheets/root.py`, eleven rows in `solved.json`. `tools/solved.py` now reads a kit's own folders as well as its city's, for painters and for rows laid by hand.
- **Five scenes, ten rooms, seven outdoor spaces**, furnished and lit; every door walked both ways by the explorer without a fault. 115 models, 394,000 triangles; heaviest view 102,000 triangles in 28 draws.
- **Furnishing sets**: `furnish.json` in each of the three kits, for Root-Folk, Sedge-Wardens and the boatmen of Three Caps.

## Half done

| What | Where | State |
|---|---|---|
| The reader's sitting | `cities/show-root-canopy/draft/seen.json` | see "The reader" below |
| The register's check | `kits/register.json`, state `in work` | It fails on four models whose names say Tree or Hist (`VilWestTree`, `VilEastTree`, `FalLeaningTree`, `EggHistPool`): "a plant the kit modelled". They are trunks that decks stand on, and a pool of sap. I did not rename them to get past it: the check wants an exception for a trunk that carries something. `cost`, `own` and `models` are not filled in |
| The walk's lines in `handover.py check` | `hung.py`, `roots.py`, `cell.py` | Solids a little wider than what is drawn at the hung rooms, the egg-minders' ball and the root by the egg passage; about 0.3 m of unseen floor at the head of the trunk house's stair well |
| Pictures | `scenes.json` | Two background trees and one stake stand in no picture |

## Not begun, in the order I would do it

1. Merge main (it has moved a long way: the studies, Tsonac). 2. Studies, `studies.json` and the loop of steps 4 to 6 for each scene and room. 3. `kits/<id>/USE.md` for the three kits. 4. `tools/export.py push`, the register's rows, the merge into main, the closing comment.

## Where a study would help most

1. `TrunkHouse`, top floor and lowest floor: the walls are the barest thing here. 2. `GillHall`: what gills from a roof look like from below. 3. `RootRoad`, the hall of the braid: its light. 4. The Wardens' camp: what makes it theirs beyond the lodge. 5. The head of the tapped root. `TrunkHall`, the hung rooms and the village from the landing are the nearest to right.

## Decisions, and why

- **One trunk for three kits, eight sides, one storey of 3.2 m**: any deck, stair, door or floor fits any trunk, and a round room has flat walls that furniture stands against.
- **Every piece of the root road ends in the same ring** (3.5 m wide, 3.05 high), so any piece follows any other.
- **The egg-minders live in a woven ball and the Wardens in a long thatched lodge.** Both lived in lodges at first, and the two peoples could not be told apart.
- **The Wardens' roof ends in an upright sheaf.** It was a bent horn first, which read as Nordic.
- **Outdoors, a lamp within 8.4 m of a lit fire or lamp glows and gives no light** (`build.py` does it).

## Learned, and not in a shared page yet

- A lamp's own body throws a disc of shadow: give its fire row a `light_at` under the lamp.
- A built shelf's reserve has its `position` at the floor and its height in `extent[2]`; with the height in `position`, goods float.
- `boards_over` takes the height of the boards' top.
- A chamber's floor must not turn up at its edge where a way goes out: it reads as a black line across the door.
- The ground is packed on a one-metre grid: with two metres, a bank fills the mouth of a tunnel.
- `room.json` wants `mesh`, `position` and `yaw` in each of its `refs`, or the explorer draws an empty room.

## Note

One command of this session was stopped by its permission check: a listing of the function signatures in `kits/core/lite` and two painters. It was not run another way; the library's pages and `tools/shared_proof.py` gave what was needed. Nothing is missing for it.
