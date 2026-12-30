# Orders from the lead

Read this, then go on with your work. Nothing here asks you to begin again.

- **30 December 2026: studies, a correction.** `codex.md` gave a limit of 8 pictures. There is none. Make them yourself: the fewest key views that cover every relevant area, then up to one for each room and each outdoor scene as you come to it ([studies.md](../../studies.md) on `main`). At most three tries for one.
- **30 December 2026: the kit is flexible.** Parts take their sizes and colours as arguments, so that other places can combine them in new ways. Take what a finished kit already does well (Tsonac's is on `main` now, whole). Say in `USE.md` which places could borrow which parts.
- Merge `origin/main` when you reach the end of the scene in hand.
- **30 December 2026: studies are the critical part of your loop, by the owner's word.** Merge `origin/main` now and read "The loop of a scene" in `docs/identities/README.md`. Every scene and every room gets its own study, made by you before you model it; your own render is then set beside it, cut in tiles and cured, round after round, until it is the study's equal in detail, depth, material, wear and light. What the session before you built without a study gets one now and goes through the same rounds. `python tools/studied.py check show-velothi` lists what is owed, and the hand-over fails on it. You have no limit of money.

## 30 December, 16:15Z: merge main now, three rules of the owner's

Merge main, then read again in `docs/identities/README.md` the sections named here. Nothing you have built is thrown away.

1. **"What a player can take".** What lies loose and looks as if one could take it is an item laid by a `goods` row, never part of a model. Hung herbs, garlic, fish and game are harvested where they hang. Tools, rope and nets that hang may stay part of the room. New items are allowed now and then, with weight and value inside their kin's (`python tools/loose.py like WORD`); a new weapon only on purpose, working as a held one; no armour. Go once through what you have already modelled, put right what lies loose in it, and pass `python tools/loose.py check show-<lane>`.
2. **"What the study is held against".** The explorer's light, haze, sky and water are not part of the bar and never a reason for `short`. Judge form, detail, depth, material, wear, growth and fullness. Take the verdicts again by that.
3. **"Water, and anything that moves".** Build only what holds the water, and write each fall, pool or run as a row in `docs/identities/<lane>/water.json`. A lane of its own makes the water and its recipe.
