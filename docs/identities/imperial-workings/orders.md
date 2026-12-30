# Orders from the lead

Read this, then go on with your work. Nothing here asks you to stop or to begin again.

- **30 December 2026: more studies can be made.** Where a picture would settle something the words do not, write one line a picture in `docs/identities/imperial-workings/studies/wanted.md` (a file name, then the whole prompt), push it and carry on. The lead makes them with Fal and pushes them to this branch in the same folder. Up to six more for this lane.
- **30 December 2026: withdrawn.** An earlier version of this page told you to rework your table and parts around the Gideon kit. That was the lead's mistake and not an order of the owner's. Go on exactly as your brief and your own plan say.
- **30 December 2026, about 13:35: hand over to a new session of your own kind.** Your session was started without the Fal tools, so it cannot make its own studies, which the owner wants it to. They cannot be added while it runs. Finish the piece in your hands, no more than about ten minutes of it, and begin nothing after it. Then: pull, commit and push everything that stands, unfinished files too; write `docs/identities/imperial-workings/handover.md` (done; half done and in which file; not begun, in the order you would do it; how to build and draw it; what you learned; which rooms and scenes a study would help most); run `python tools/spent.py imperial-workings` and push that; comment `Handed over at <sha>` on the pull request; end. Do not write `Finished`, and do not merge into main. An earlier line here about `wanted.md` no longer holds.

## 30 December, 16:15Z: merge main now, three rules of the owner's

Merge main, then read again in `docs/identities/README.md` the sections named here. Nothing you have built is thrown away.

1. **"What a player can take".** What lies loose and looks as if one could take it is an item laid by a `goods` row, never part of a model. Hung herbs, garlic, fish and game are harvested where they hang. Tools, rope and nets that hang may stay part of the room. New items are allowed now and then, with weight and value inside their kin's (`python tools/loose.py like WORD`); a new weapon only on purpose, working as a held one; no armour. Go once through what you have already modelled, put right what lies loose in it, and pass `python tools/loose.py check show-<lane>`.
2. **"What the study is held against".** The explorer's light, haze, sky and water are not part of the bar and never a reason for `short`. Judge form, detail, depth, material, wear, growth and fullness. Take the verdicts again by that.
3. **"Water, and anything that moves".** Build only what holds the water, and write each fall, pool or run as a row in `docs/identities/<lane>/water.json`. A lane of its own makes the water and its recipe.
