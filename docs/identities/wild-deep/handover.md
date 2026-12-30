# Wild Deep: handed over to a session with the Fal tools

30 December 2026. Four scenes stand whole: built, furnished, lit, exported here and walked in the explorer. **None has a study made for it.** The README's loop of a scene now asks for one for each scene and room, and that is what comes next. The kit's register row still says `in work`.

## Done

- **Requirements**: `requirements.md`, written by `cities/show-wild-deep/coverage.py`. 54 of 56 parts stand in a scene. Not in one: a sea cave with an arch to the sea and jammed ships, and coral. The table is my own reading of places.md; the count is of claims in `scenes.json`, not of a picture check.
- **The carver**: `kits/core/lite/hollow.py`, with `tests/test_hollow.py`. It is not on main yet, and other lanes with caves (kothringi, imperial-workings, xanmeer) would want it.
- **The kit**: `kits/wild-deep/`: `stock.py` and `paint.py` (27 sheets), `deep.py` (five countries of rock and the pieces that snap), `growth.py`, `peoples.py`, `households.py` with `furnish.json` (the furnishing sets), `USE.md`.
- **The scenes**: `cities/show-wild-deep/`: `burnt.py` (yard, gallery hall, glass home, burning galleries), `falls.py` (stacks, clam house, stern cabin, ear cave), `feather.py` (rock, shaft, roost), `jungle.py` (dell, cavern, lime gallery, storm pool). Furniture is in `furnishing.py`.

## Half done, and where

- **Furniture check** (`write.py`): small faults remain. SternCabin `barrel` wants a longer spot; FeatherRock `bed-1` stands 5 cm off level; RoostHouse `nest-bed` cannot be got onto; BurnerYard `sale` has no room before it; GalleryHall `sacks` goes into `settle`. All are numbers in `furnishing.py`. `write.py` leaves out the count of pieces for caves, yards and the temple: `check.py` has no measure for those kinds, so how full they are has been judged by nobody.
- **`deep.run`, `fork`, `end` and `chamber`** are written and have never been drawn, exported or used in a scene. Only the ring where they meet is tested.
- **Pictures**: read by me alone. No reader subagent has seen anything, nothing is in `draft/seen.json`, and `tools/handover.py check` has not been run.
- **Export**: made on this machine only (`draft/Data`, not committed). `tools/export.py push` has not been run.
- **Register row**: the picture is still the old one, and the taking-in line is missing.

## Not begun, in the order I would do it

1. Studies for the four scenes and eleven rooms, then the README's rounds against them.
2. The explorer's remaining faults (below), and the furniture faults above.
3. One picture of every standard piece in `deep.py`.
4. The reader's sitting, its cures, `tools/handover.py check`, the export push, the row, the merge.

## How to build and draw it

```
pip install -r requirements.txt bpy==5.1.2 scikit-image fast-simplification      # Python 3.13 has no bpy 4.3
git clone https://github.com/ousnius/nifly work/scratch/nifly                    # then build libnifly.a as targets/skyrim-se/compile.sh does
python kits/wild-deep/paint.py                                                   # sheets, a minute
JOBS=4 python cities/show-wild-deep/look.py OUT FallStacks all                    # a space by Cycles, furniture as blocks
python cities/show-wild-deep/write.py ClamHouse --plan OUT                        # the furniture check and its plan
python cities/show-wild-deep/mkscenes.py && python cities/show-wild-deep/build.py # everything, about 5 minutes
python tools/explore.py show-wild-deep --pictures --walk                          # the best judge: real furniture stand-ins and light, 5 minutes
```

Carved rock is kept in `work/wild-deep/cache` by the text of the function that carves it, so a change of dressing costs seconds.

## The explorer's last walk

The rock of wings, the great wheel and the stacks by the fall: 6 doors each, no fault. The wood under the ground: 8 doors, 3 faults.

- `jungle/west`: whoever comes through is shut in, with 0.41 m to move. The arrival in `JungleMouth` stands in the cleft.
- `jungle/river` and `storm/north`: whoever comes through stands about 1.25 m from where the door says, at -7.1, 24.2, -1.15. The arrival in `StormPool` is at the bed's height and the walker floats at the water's.

In its pictures these still look weak: the red patches in the black glass are too loud, the storm eggs are nearly white, the sea and the river are pale, the chart shells look like fans, the dell is bare, and the fall is ragged close to.

Not run: `tools/furnished.py check`, `tools/handover.py check`, `tools/register.py check`, a reader's sitting, `tools/export.py push`.

## What I learned

- **Judge in the explorer, not in Cycles.** A glow sheet shows there at full strength whatever the corner's colour. Black doors, tinted crystal and coloured panes came out white until each had a sheet without a glow, or one with its own colour (`WilPane`).
- A plane across a hole in a roof is needed (`growth.skylight`), or the sky is black from inside.
- The game's falling water is not on the page, so the fall is a still body of strands (`growth.waterfall`) that the game's own is laid over.
- An arrival is at the floor's height, under water too, and within 2.8 m of its door.
- `H.pad` under every piece of furniture outdoors and in caves: natural ground is 3 to 10 cm off level.
- A room has one level of water, so a pool at another height wants a room of its own.
- Far cuts lose cut-out sheets on purpose.

## Where a study would help most

1. The mouth of the old mine and the clay hill: the weakest view of the yard.
2. The glass home: how light should come through black glass. The red patches are still loud.
3. The jungle cavern from the landing: how much green, and how the day falls in.
4. The chart shells in the ear cave: they stand like fans, and should look propped and used.
5. The storm pool: how an egg gives light without turning white.
6. The dell over the cavern, which is bare next to the other three outsides.
