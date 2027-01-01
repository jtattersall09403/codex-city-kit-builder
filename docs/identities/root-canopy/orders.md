# Orders from the lead

Read this, then go on with your work. Nothing here asks you to stop or to begin again.

- **30 December 2026: more studies can be made.** Where a picture would settle something the words do not, write one line a picture in `docs/identities/root-canopy/studies/wanted.md` (a file name, then the whole prompt), push it and carry on. The lead makes them with Fal and pushes them to this branch in the same folder. Up to six more for this lane.
- **30 December 2026, about 13:35: hand over to a new session of your own kind.** Your session was started without the Fal tools, so it cannot make its own studies, which the owner wants it to. They cannot be added while it runs. Finish the piece in your hands, no more than about ten minutes of it, and begin nothing after it. Then: pull, commit and push everything that stands, unfinished files too; write `docs/identities/root-canopy/handover.md` (done; half done and in which file; not begun, in the order you would do it; how to build and draw it; what you learned; which rooms and scenes a study would help most); run `python tools/spent.py root-canopy` and push that; comment `Handed over at <sha>` on the pull request; end. Do not write `Finished`, and do not merge into main. An earlier line here about `wanted.md` no longer holds.

## 30 December, 16:15Z: merge main now, three rules of the owner's

Merge main, then read again in `docs/identities/README.md` the sections named here. Nothing you have built is thrown away.

1. **"What a player can take".** What lies loose and looks as if one could take it is an item laid by a `goods` row, never part of a model. Hung herbs, garlic, fish and game are harvested where they hang. Tools, rope and nets that hang may stay part of the room. New items are allowed now and then, with weight and value inside their kin's (`python tools/loose.py like WORD`); a new weapon only on purpose, working as a held one; no armour. Go once through what you have already modelled, put right what lies loose in it, and pass `python tools/loose.py check show-<lane>`.
2. **"What the study is held against".** The explorer's light, haze, sky and water are not part of the bar and never a reason for `short`. Judge form, detail, depth, material, wear, growth and fullness. Take the verdicts again by that.
3. **"Water, and anything that moves".** Build only what holds the water, and write each fall, pool or run as a row in `docs/identities/<lane>/water.json`. A lane of its own makes the water and its recipe.

## 30 December 2026, 18:00 UTC: how a render is judged, from now on

The owner, today: the judging "should be done in part based on the whole image and in part by doing a grid-based zoom in across the whole thing to catch the fine detail. grid based zoom on the reference image, then an agent decides what it shows and which bit of the image of the thing we've built it is supposed to correspond to, then it zooms in on that bit of our image so as to be able to compare the two." He asks that it always happens. So:

1. `git fetch && git merge origin/main`. It brings `tools/closeup.py` and "Hold your render against it" in `docs/studies.md`: read that section.
2. For every scene and room, a fresh reader holds your newest render (2560 pixels wide, closer ones for what is far off) against its study with that tool: the whole, then each of the study's twelve squares beside the same thing in yours. Start several readers at once.
3. The tool writes the verdict. A row you or an earlier reader wrote as `equal` without it no longer counts, and `handover.py check` says so. What stands is not made again: only what a square shows to be poorer is cured.
4. Cure by what comes up most often across the squares, in the shared parts first, so one cure lifts many. Then read those pairs again.

**Books**, where any of your rooms or scenes has them. The owner: "it will be impractical for them *all* to be loose items, but we should definitely have some proper loose books (appropriate specific books intentionally chosen, a variety) scattered throughout." Choose real ones by title from `kits/core/furnish/books.jsonl` for that room and its people, and lay them by `goods` rows. The README's "What a player can take" has the rule. Books are never a building material: no wall, hill or ceiling of them.

## The bar against a study is quality and detail, not likeness (changes the order above)

The owner: "our images don't have to end up looking *exactly* like the reference images. The references are generated so they may have visual oddities or illogical/impossible things in them, and we may want to intentionally author our things to look a bit different anyway ... So they can be *slightly* different, as long as the overall *quality* and *detail* bar is met to like 95%".

1. Merge `origin/main` again: `tools/closeup.py` now takes a score for each square, not a word. It passes at 95 per cent of the study's quality and detail, for the whole and for the mean of the squares that count. One weaker square no longer fails a picture.
2. Another shape, colour or design that is as well made and as rich scores full. What is odd or impossible in the study, or that you leave out on purpose, goes under "leave" in its row and to the reader, and is not counted.
3. A pair must show the same thing. A square of trees is held against our trees or not counted, never against a wall.
4. Do not change a design to look more like its study. Raise what is poorer made.

## What you find is everyone's, the hour it works

The owner, today: "Keep getting the skills and reusable codebase stuff updated throughout ... having agents proactively update the stuff that is shareable and reusable (at the various levels of 'shareable' that are defined somewhere) within and between lanes". Eight branches each hold their own cure of the same fault in `tools/solved.py`, and two have each written a `hollow.py`. So:

1. **What you hold now** in `kits/core`, `tools` and the shared pages is being joined onto main by the lesson keeper, together with the other lanes'. Do not send that yourself. When a `[lead]` comment says it is there, merge main, take main's copy and call it.
2. **What you make from now on**: decide its level by `docs/kits.md`. Levels a, b and c (code, painters and coverings, methods, checks) go to main the hour they work: `python tools/shared.py send "what it is" FILE...`. Family parts (d) stay in `kits/<kit>` with their use page. A session that cannot push to main opens a pull request titled `[shared] ...`.
3. **Before you write a method, a painter or a check, look**: merge main before each scene, then `python tools/register.py uptake <kit>` and the other lanes' use pages. Ready to borrow soon: beasts and hides, bundled reed, roots and strands, hulls and nets, caves, stains, fieldstone.
4. **Better ways of working too**: where a step of a page or a skill led you wrong, rewrite that step and send it.
5. Keep `cities/show-<lane>/lessons.md`: a row when something works after it first failed. No lane has one yet: write yours now from what you remember, ten rows at most.

`tools/handover.py check` now fails while `tools/shared.py owed` lists anything. The recipe: the last section of `docs/materials-and-methods.md`.

## No more generating: your existing studies are the bar (the owner, 30 Dec, evening)

His words: "Looks like we're out of Fal credit so no more generating for this session, agents should just use their various existing studies for their quality bars (95% of it)".

- Make no more pictures, sculpts or anything else by Fal or any other generator, and do not retry a call that failed for credit. This replaces every earlier order here to make a study.
- The bar stays 95 per cent of the overall quality and detail of the studies you already have, read whole and then square by square with `tools/closeup.py`.
- A scene or room without a study of its own is held against the existing study of yours nearest to it in kind (a room against a room, a street against a street). Say in its row of `studies.json` which one it was. Never pass it without a reading.
- Sculpts and pictures already made stay in use. What still needs a sculpt is built from the shared code (`lite/clay.py`, `hollow.py`, `hull.py`, `strand.py`, `beasts.py`), or uses one you already have again.
- Commit every study and sculpt source of your own making that is not pushed yet, so none is lost.

## Wrap up now (20:32 UTC, 30 December). This replaces every earlier order here

The budget the owner set is nearly used. Start no new round and no new reading. Be done by 21:05 UTC.

1. Finish the one cure in your hands if it takes under ten minutes, else take it out. Leave a tree that builds: one last build, checks run, everything committed and pushed.
2. Send what others can use: `python3 tools/shared.py send "what" FILE...`. Lessons in `cities/show-<lane>/lessons.md`.
3. Write `docs/identities/<lane>/handover.md` whole, for somebody who starts cold: how far it is (say plainly that it is not finished, and never call it so); a table of every scene and room with its first and last score, whole and mean of squares; what was changed after the last reading; the commands to build, draw and read it; what is left, worst first, by scene and square, with the cure you would try and what already failed; what another lane or the intake owes. The one root-canopy wrote is a good pattern: `git show origin/kits/id-root-canopy:docs/identities/root-canopy/handover.md`.
4. Every study and sculpt source of your own making pushed. Your rows in the register of kits true (`in work`, with what they hold). `spent.json` up to date.
5. Last comment on the pull request, starting with `Handed over at <time>`, then the commit and one line on how far it is. Then stop: wait for nothing, merge nothing of your branch into main.

## 1 January 2027, 12:15Z: go on to the end

This order comes before every older one that says to wrap up or hand over. Merge main, then read `docs/identities/owner-2027-01-01.md`: he walked the kits and was happy with the direction, and found thatch, sacking, wood, joinery, roots and plants basic and blocky, stairs without headroom, and fittings that float off their walls.

1. **Take the shared surfaces first**, by `docs/identities/surfaces/take.md`: a word or a line each, and `python tools/solved.py check show-root-canopy` names every place that still lacks one. Keep your people's own colours and shapes. Then draw every scene and room, and read: this may lift many at once.
2. **Each round** begins with your own pictures gone over square by square (`tools/ownlook.py`: enough pictures to show everything built, and no more), then the reading against the study (`tools/closeup.py`). The studies that exist are the bar, at 95. Generate nothing.
3. **Walk your stairs, doors and passages** for headroom, and seat every frame and fitting on its wall. The shared check comes to main today (`docs/identities/layout/`): take it with the next merge.
4. **Furnish and dress every room and outdoor space completely.**
5. You have no export: push one as soon as the surfaces are in. The root road is the farthest from its study: after the shared roots are in, take it by itself.
6. Finish what is nearest to 95 first, one scene or room at a time. Push a new export whenever a scene passes, or twice a day, so that the owner's page shows it. He sees the game's real furniture there, at your poses.

## 1 January 2027, 16:50Z: the root road and the gill hall are built another way

The root road reads 51.5 (55 at 14:00Z) and the gill hall 73: touching them up does not raise them. Every one of the road's squares says the same: near walls of one stretched, striped grain, flat where the study has furrows a hand deep; upright slabs cut off at the base where the study has buttresses running out into the floor; flat orange sap.

1. Take the root road by itself, before anything else. The walls, arches and pillars a player stands beside are solids with the furrows, ridges and forks in their shape, not a grain on a smooth wall: start from `grown.py` and `root.cushion` on main and your own buttress roots, and make the strand or plate the wall is laid from. Each pillar is two strands wound tight, its foot running out along the floor. Moss stands off the bark in the wet places, hair roots hang in quantity, and the floor is earth and moss with roots crossing it.
2. Sap is clear and wet, thick where it gathers and in strings where it drips, over a worn rim: look at how the other kits on main draw glass and water before making a new surface.
3. Judge the first stretch of wall alone against squares B1, B4 and C1 before you build the rest from it. Then do the gill hall the same way.
4. For every scene: within three points of the bar, either side, take two more fresh readings of the same pictures and keep the one whose whole score is the middle of the three, never the best. A scene that has passed is read again only if something in it changed.

## 1 January 2027, 17:25Z: what has passed is not done again

The owner, today, of the order to go over every view: "they don't need to redo ones that have already passed".

- A scene or room that has already reached 95 against its study is done. Do not go over its pictures again, and do not score its other views. Write `"passed": "<the date it passed>"` in its row of `studies.json`; once you have merged main, `tools/studied.py check` then asks nothing more of it.
- If you are in the middle of such a pass, stop it and go to what has not passed yet.
- Look again only at what you change. What has not passed is still gone over square by square, as `docs/studies.md` says.
- Your list in `docs/identities/layout/` still stands: stairs, headroom and loose fittings are cured wherever they are. Look only at the spot you cured.

## 1 January 2027, 17:25Z: a lighter wicker wall, and what readers are given

1. **Take `cover.osiers` and `cover.rushes` from main** (`docs/identities/surfaces/take.md`). In the surfaces lane's trial the wall of the hung house went from 41,300 triangles to 29,500 and the minder's from 46,600 to 33,300, both inside the limit of 40,000, and three of four readings rose. Still over, and not cured by it: the egg-minder's ball (42,119) and the inside of the trunk house (45,042). They do not export until they are lighter.
2. **Give every reader the list of stand-ins**, for the study reading as well as for your own pictures, as you found at 17:13Z. Then do not read all the scenes again: finish the root road, then the gill hall, then the scene nearest to 95, one at a time, the middle of three readings once it is within 3 points.
3. Push at least every half hour, readings included.

## 1 January 2027, 18:45Z: PAUSE. Wrap up now and stop. This comes before every other order here

The owner, today: "cleanly pause all the kits work for now (wrap up all current work on it and get it pushed cleanly then stop it)".

1. Start no new round, build or reading. Finish the one cure or reading in your hands if it takes under ten minutes; else take it out.
2. Bring every sub-branch and worktree of yours into `kits/id-<lane>`. Leave a tree that builds, with its checks run. Nothing is left only on your machine.
3. Keep every reading you have (`closeup.py keep`), so that `studies.json` and `close/` say the latest score of each scene and room. What was changed after its last reading is listed in the handover as unread.
4. Send to main what others can use and is tested (`tools/shared.py send`). Push an export of the tree as it stands if your last one is older than your last build.
5. Write `docs/identities/<lane>/handover.md` whole, for somebody who starts cold: each scene and room with its latest score; what is left, worst first, with the cure you would try and what has failed; the commands. Bring your register rows, `USE.md` and `spent.json` up to date.
6. Push all of it, comment `Paused at <time>` with the commit and the export on your pull request, stop your helpers, and end. Be done within 40 minutes. Take no older order up again, and start again only on a newer order from the lead.
