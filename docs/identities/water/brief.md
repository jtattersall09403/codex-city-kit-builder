# Water: the lane that makes it move, for every kit

30 December 2026, from the lead. Branch `kits/id-water`, with a pull request. You are Opus 5.6 at medium effort, and you have Fal. The owner: "waterfalls and anything else to do with water is going to need particular care in terms of how to implement and deliver in the Skyrim engine, and examination of like animation or movement beyond just stills ... basically we've had lots of trouble with water in the past. I imagine it will be more challenging than other building stuff, and more to it than just putting in a model."

This is a goal, not a recipe. How to reach it is yours to decide.

## The goal

Any kit can have a fall, a chute, a trickle, a drip, a spout, a channel, a pool, a cistern, a flooded room, a rising level, or thick sap that runs. It looks right standing still, looks right **moving**, and is made so that Skyrim's engine will draw it as we drew it.

## What you start from

- `docs/identities/water/measured/water-measured.md` and the tables beside it: how the game makes each kind, twelve of its falls taken apart piece by piece, the held pieces with the hole each needs, the rules (section D), the checks of movement (E) and our own past faults (A). Read it whole first. It is the only source for what the engine does. Where it says `not readable`, or says nothing, write the question in `docs/identities/water/questions.md` and push; the lead has it measured. Never fill the gap from memory. Two of its figures are starting points and not measurements: how closely touching sheets must agree, and the budget of 60 draws a fall.
- What it changes in how one works: a fall is a **group** of about nine pieces, never one model; its sheets run far under the pool, so the fall is chosen first and the lip and basin are cut to it; water is wet only where its model has a wet box; the speed seen is the mesh's stretch times the texture's slide; and a loop closes only on a whole tile.
- The rows of `docs/identities/*/water.json` on the lanes' branches, and until those stand, the words water, fall, weir, sluice, cistern, spring, spout, flooded and drowned in each lane's `requirements.md`. Ayleid, wild-deep, stilt-reed, xanmeer, imperial-workings and red-clay need the most.

## What you make

1. **The held piece first.** Where the game or a mod we hold has the water, the kit makes only what holds it. Give the builders the hole: code in `kits/core/lite/` that shapes a lip, a chute, a splash basin, a cistern and a flooded room to the measured size of each held piece, and writes that piece's row (its id, place, turn and scale) into the export.
2. **Our own moving pieces** only for what nobody holds, by the measured blocks, flags and numbers.
3. **The movement, to be seen.** In a file of your own in the explorer, `viewer/explorer/water.js`, which `explorer.js` calls (take the water that is in `explorer.js` now into it first, and change nothing else there): falls, runs, foam, drips, spray and ripples as stand-ins of our own drawing, at the size and the **speed** measured of the held piece, so that where water goes, how wide it is and how fast it moves is what the game will do. Not its shine, colour, mist or mirror: the owner does not want time spent on how the explorer's water, light and haze look, because the game's own will differ. No game texture or model.
4. **A check of movement.** A tool that draws one view at a run of moments (choose them from the loop's length) as a strip, and one that works out from the file whether a sheet closes on itself, whether sheets that touch run at one speed, and whether anything jumps when the loop begins again. A reader judges the strip, never one still: what moves, which way, how fast, where it stops or slides.
5. **`docs/water.md`**: the clean recipe a kit builder follows, one page, on main as early as it is useful, then each kind added as it is proven.
6. **One review scene**, `cities/show-water`, that has each kind in a place it would really be, built from the other kits' parts, with one interior; in the form of the brief, `docs/identities/README.md`.
7. **`docs/identities/water/trials.md`**: what only the game can settle, from the eight trials of section D and what you add, as few small trials as cover it: what to place, where to stand, what to see over how many seconds, and what answer would change what we do.

## The order

`docs/water.md` and the code that shapes the holes come first, within your first hour, because twelve lanes build basins and lips now. Then the movement in the explorer, the check, the scene.

What stands loose in your scene follows "What a player can take" in the README.

## The bar

Every kind is in the scene, and a reader of the strips alone, told nothing, says of each that it is water (or sap), that it falls or flows the right way at a believable speed, and finds no seam, jump, slide, hard edge or sheet through a wall. Every number in it comes from the measured page. `docs/water.md` is on main, and two lanes have used it. Then the comment `Finished: nothing owed`.

Read `docs/identities/README.md`, `docs/identities/rulings.md` and `docs/studies.md` whole first. Never put a game file, or a picture or shape of one, in the repository. Run `python tools/spent.py water` after each part and push what it writes. Never stop to ask or to wait: decide, write down why, and go on.
