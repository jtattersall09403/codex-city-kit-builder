# Root-canopy: handed over, 30 December 2026

The kit is **not finished**. The code, the furnishing, the doors, the cost and the three register rows pass their checks. The look does not: every scene and room now has a Fal study, and none of our pictures is yet its equal. `tools/handover.py check show-root-canopy` and `tools/studied.py check show-root-canopy` fail on that, so nothing is exported or merged into main, and the register's rows stay `in work`.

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

- **Requirements** ([requirements.md](requirements.md)): 45 places read, 37 shared parts, all used by the five scenes.
- **Studies**: 16 (14 made here for 0.73 dollars, two the lead's), prompts and judgements in [studies/README.md](studies/README.md), the verdict of each in `studies/studies.json`. `cities/show-root-canopy/pairs.py` sets each beside our picture.
- **Kit code** as each kit's USE.md lists it. New since the first session: `hang.py` (all that is hung, laid down or left lying, and the undergrowth), `trunk.porthole` and `plates`, `fungus.ceiling` and `threads`, the `wicker` sheet.
- **Five scenes, ten rooms**: 234 things placed, 131 models, 828,000 triangles before the far cuts; the explorer walks 20 doors with no fault.

## The look, as last read

A fresh sitting of 40 pictures, two readers: **14 good, 14 basic, 12 broken** (this session began at 0, 20 and 20; Thorn and Tsonac, set among them unnamed, read good). A third reader, shown only the 16 pairs: **0 equal, 4 near** (egg-bank, egg-gallery, hung-guest, minder-lodge), **12 short**. Three rounds of cures moved the sitting and hardly moved the pairs. Their words are in `draft/seen.json` and `studies/studies.json`.

A warning on the way these were recorded: a commit of this session holds, for a while, the first sitting's rows under the second's name, because the file was read before the readers had written it. The rows there now are the last sitting's.

## What is left, by what owns it

| Fault | Owner |
|---|---|
| Hewn wood in the fallen trunk reads as smeared stripes, on the ribs too: it needs planks, joints and tool marks in the mesh, or a second sheet for the ribs | `rooms.trunk_hall`, `sheets/root.py` heart |
| Pools of sap are a flat bright shape; the wall of sap has a cut edge | `sap.pool`, `sap.glaze` |
| Wicker is flat: the study's withies stand out from the wall | `hung.py`, the wicker sheet's relief |
| Bracket fungi are plates with a painted rim; gills are sheets with no ribs | `fungus.shelf`, `fungus.ceiling` |
| Banks are bare smooth earth; little moss and few vines on trunks | `hang.undergrowth`, `crown.py`, and the preview's own ground |
| Rooms hold far less than their studies: tools, cloaks, pots, baskets, pelts | the `furnish.json` sets and each room's rows |
| A plank from the roof of the white hall ends in the air; hammock cords and a string of beads end on nothing | `rooms.gill_hall`, `stem_lodging`, `egg_gallery` |
| Solids a little wider than what is drawn at the hung rooms and the egg-minders' ball | `hung.py`; the walk's lines of `handover.py check` |

The flat rugs, blank loom cloth and hide frame, smooth bed covers, two-box clay stove, pale hanging disc and eggs with stalks are the explorer's stand-ins for held pieces. They take marks in nearly every room. They are not answered with `meant` yet: do that picture by picture, once what is ours in it is cured.

## Next, in order

1. Change the method, not the numbers: three rounds of adding things have stopped paying. Take one room (TrunkHall, the worst) to its study by itself, with relief in the mesh and twice the held goods, and learn from it what the others need. 2. The table above. 3. A sitting and the pairs again. 4. Only when both checks pass: `tools/export.py push`, the register's rows, the merge into main, the closing comment.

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
- A panel of herbs is worth more than ten tassels: leaf cards tied by their stalks (`hang.bunch`) read as herbs, repeated cones do not.
- A curtain with folds needs at least four points to each fold, or its hem is a row of torn points.
- Give each reading a new file name: an old file is easily taken for the new one.
