# The layout lane: every stair walked, every fitting on its wall

You are Claude Opus 5.6 at medium effort, in a cloud session on this repository, with skyrim-argonia beside it to read only. Branch `kits/id-layout` from `origin/main`, with a draft pull request. Read [what the owner said](../owner-2027-01-01.md), [rulings](../rulings.md), [the explorer](../../explorer.md), `kits/core/lite/walked.py` and its tests, `tools/handover.py`, and in skyrim-argonia `docs/design/dungeon-design.md` with the measured page it points to. Decide from the files and wait for nobody.

It is decided that this is the kits' work: a stair that has no headroom has none in every place built from it. Place designers choose between arrangements that all work.

## What you make

1. **A walk of every stair, ramp, ladder, door, arch and passage** in every scene and room of a kit, up and down, with the body of Skyrim's player: take its height, width and step from a measurement in the two repositories, and say which. Headroom is taken along the whole flight and its landings, not at its ends alone. It names the scene, the piece, the spot in metres and what is in the way.
2. **Stairs that meet**: flights that cut one another, a flight that ends in a wall or in the air, a landing too small to turn on, a stair that leads nowhere.
3. **Fittings on their walls**: whatever is fixed to a surface (window frames, shutters, signs, brackets, lamps, pipes, creepers) touches it along its back, from the real triangles and not from boxes. On a curved or leaning wall a flat frame stands off: the cure is a frame bent to the wall or a wall with a flat seat for it, in the shared code.
4. **Spatial sense**: each room is reached, each upper floor has its stair, no door opens onto furniture, no post stands in a walk.

Put these in one check that `tools/handover.py check` runs, each finding with its cure in words. A whole kit takes about a minute: run its scenes side by side, and ask again only for what changed. Prove that it finds the faults the owner saw (red-clay's knocking staircases and floating window frames; stairs without headroom in several kits) before you trust it, and that it is silent on a stair you know to be good.

Then **cure the shared pieces**: a stair call whose well, headroom and landings come with it, so that a builder cannot lay one without them, and a window call seated on any wall.

Run it over all twelve kits' branches and write each lane's list to `docs/identities/layout/<lane>.md`. Cure red-clay's yourself, on your own branch, as the proof. The other lanes cure their own.

## What you leave alone

The places already taken into the game (Gideon, Thorn, Tsonac, Ysan, Fort Thornmoth, Coldbrine and Marshgate, Teel-Fen, Highwater, Helstrom) stay exactly as they are: you read them and borrow from them. A cure in shared code comes in under a new call or a new argument whose default gives what it gave before, so that none of their models changes. Your check is for the twelve new kits alone, and fails only what stops or squeezes a player, or is plainly broken to the eye. Every measure is from the real triangles in their real pose. The Velothi and Ayleid kits are built in Codex: write their lists, and do not touch their branches.

## Bar

The check finds every fault named above, each false finding is understood and gone, red-clay is clean by it, and twelve lists are written. Send the check to main by `tools/shared.py` as soon as it is sound, and the shared stair next. Push hourly, run `python tools/spent.py layout`, generate no picture and no sculpt, and end with the comment `Finished: nothing owed`.
