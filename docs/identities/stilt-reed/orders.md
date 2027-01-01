# Orders from the lead

Read this, then go on with your work. Nothing here asks you to stop or to begin again.

- **30 December 2026: more studies can be made.** Where a picture would settle something the words do not, write one line a picture in `docs/identities/stilt-reed/studies/wanted.md` (a file name, then the whole prompt), push it and carry on. The lead makes them with Fal and pushes them to this branch in the same folder. Up to six more for this lane.
- **30 December 2026, about 13:35: hand over to a new session of your own kind.** Your session was started without the Fal tools, so it cannot make its own studies, which the owner wants it to. They cannot be added while it runs. Finish the piece in your hands, no more than about ten minutes of it, and begin nothing after it. Then: pull, commit and push everything that stands, unfinished files too; write `docs/identities/stilt-reed/handover.md` (done; half done and in which file; not begun, in the order you would do it; how to build and draw it; what you learned; which rooms and scenes a study would help most); run `python tools/spent.py stilt-reed` and push that; comment `Handed over at <sha>` on the pull request; end. Do not write `Finished`, and do not merge into main. An earlier line here about `wanted.md` no longer holds.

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

## Push after every round

Nothing of yours has been pushed for about an hour. Commit and push what stands now, faults and all, then after each round of cures: a session that ends takes unpushed work with it. Merge main in the same step (the joined shared code, and new: `lite/sculpt.py`, `lite/winding.py`), and build only the scenes a cure touches.

## No more generating: your existing studies are the bar (the owner, 30 Dec, evening)

His words: "Looks like we're out of Fal credit so no more generating for this session, agents should just use their various existing studies for their quality bars (95% of it)".

- Make no more pictures, sculpts or anything else by Fal or any other generator, and do not retry a call that failed for credit. This replaces every earlier order here to make a study.
- The bar stays 95 per cent of the overall quality and detail of the studies you already have, read whole and then square by square with `tools/closeup.py`.
- A scene or room without a study of its own is held against the existing study of yours nearest to it in kind (a room against a room, a street against a street). Say in its row of `studies.json` which one it was. Never pass it without a reading.
- Sculpts and pictures already made stay in use. What still needs a sculpt is built from the shared code (`lite/clay.py`, `hollow.py`, `hull.py`, `strand.py`, `beasts.py`), or uses one you already have again.
- Commit every study and sculpt source of your own making that is not pushed yet, so none is lost.

## Send your shared code now (20:27 UTC)

You have shared code the others cannot see yet: kits/core/lite beasts, cover, craft, works; sheets beast, glass, strand; the solved rows and pictures; test_beast_fittings. Merge main, then send what is truly new with `python3 tools/shared.py send "what" FILE...`; drop what main already has.

## Wrap up now (20:32 UTC, 30 December). This replaces every earlier order here

The budget the owner set is nearly used. Start no new round and no new reading. Be done by 21:05 UTC.

1. Finish the one cure in your hands if it takes under ten minutes, else take it out. Leave a tree that builds: one last build, checks run, everything committed and pushed.
2. Send what others can use: `python3 tools/shared.py send "what" FILE...`. Lessons in `cities/show-<lane>/lessons.md`.
3. Write `docs/identities/<lane>/handover.md` whole, for somebody who starts cold: how far it is (say plainly that it is not finished, and never call it so); a table of every scene and room with its first and last score, whole and mean of squares; what was changed after the last reading; the commands to build, draw and read it; what is left, worst first, by scene and square, with the cure you would try and what already failed; what another lane or the intake owes. The one root-canopy wrote is a good pattern: `git show origin/kits/id-root-canopy:docs/identities/root-canopy/handover.md`.
4. Every study and sculpt source of your own making pushed. Your rows in the register of kits true (`in work`, with what they hold). `spent.json` up to date.
5. Last comment on the pull request, starting with `Handed over at <time>`, then the commit and one line on how far it is. Then stop: wait for nothing, merge nothing of your branch into main.

## Hand over now (20:58 UTC): the 21:30 of the last order is withdrawn

The spend came in higher than recorded. No more cures or readings, by you or by any helper of yours: stop your helpers. Push what stands, the export if it is older than the last build, then the handover page, register rows, `spent.json`, and the last comment `Handed over at <time>`, by 21:10 UTC.

## 1 January 2027, 12:15Z: go on to the end

This order comes before every older one that says to wrap up or hand over. Merge main, then read `docs/identities/owner-2027-01-01.md`: he walked the kits and was happy with the direction, and found thatch, sacking, wood, joinery, roots and plants basic and blocky, stairs without headroom, and fittings that float off their walls.

1. **Take the shared surfaces first**, by `docs/identities/surfaces/take.md`: a word or a line each, and `python tools/solved.py check show-stilt-reed` names every place that still lacks one. Keep your people's own colours and shapes. Then draw every scene and room, and read: this may lift many at once.
2. **Each round** begins with your own pictures gone over square by square (`tools/ownlook.py`: enough pictures to show everything built, and no more), then the reading against the study (`tools/closeup.py`). The studies that exist are the bar, at 95. Generate nothing.
3. **Walk your stairs, doors and passages** for headroom, and seat every frame and fitting on its wall. The shared check comes to main today (`docs/identities/layout/`): take it with the next merge.
4. **Furnish and dress every room and outdoor space completely.**
5. The harbour has not been drawn since its last cures: draw it first. Hang a real hearth (`hearth.fire`) in every room that has a fire.
6. Finish what is nearest to 95 first, one scene or room at a time. Push a new export whenever a scene passes, or twice a day, so that the owner's page shows it. He sees the game's real furniture there, at your poses.

## 1 January 2027, 14:20Z: two surfaces that are yours to cure for everybody

The surfaces session has ended with every shared surface ahead of what we had, and four still weak against the studies. Two are at the heart of your kit, so you make them: nets that do not sag, and timber at the water line, bare where the studies have moss, weed and shell. As the surfaces session worked (its `worklog.md`, which also says what it tried and dropped): a call in `kits/core/lite`, read blind beside the old one and the study, sent to main with its line in `docs/identities/surfaces/take.md` once it ranks first. Fit it in where your own scenes need it; your order of work stays as it is.

## 1 January 2027, 17:25Z: what has passed is not done again

The owner, today, of the order to go over every view: "they don't need to redo ones that have already passed".

- A scene or room that has already reached 95 against its study is done. Do not go over its pictures again, and do not score its other views. Write `"passed": "<the date it passed>"` in its row of `studies.json`; once you have merged main, `tools/studied.py check` then asks nothing more of it.
- If you are in the middle of such a pass, stop it and go to what has not passed yet.
- Look again only at what you change. What has not passed is still gone over square by square, as `docs/studies.md` says.
- Your list in `docs/identities/layout/` still stands: stairs, headroom and loose fittings are cured wherever they are. Look only at the spot you cured.

## 1 January 2027, 17:40Z: bring the sub-branches together and push an export

Your last export is of 30 December, so the owner's page shows none of today's work. Merge what stands on the house, stone, ship and bone branches into yours now, passed or not, check that it builds, and push an export. Then do so again whenever a scene passes, or at least every four hours. Nothing is read again for this.

## 1 January 2027, 18:45Z: PAUSE. Wrap up now and stop. This comes before every other order here

The owner, today: "cleanly pause all the kits work for now (wrap up all current work on it and get it pushed cleanly then stop it)".

1. Start no new round, build or reading. Finish the one cure or reading in your hands if it takes under ten minutes; else take it out.
2. Bring every sub-branch and worktree of yours into `kits/id-<lane>`. Leave a tree that builds, with its checks run. Nothing is left only on your machine.
3. Keep every reading you have (`closeup.py keep`), so that `studies.json` and `close/` say the latest score of each scene and room. What was changed after its last reading is listed in the handover as unread.
4. Send to main what others can use and is tested (`tools/shared.py send`). Push an export of the tree as it stands if your last one is older than your last build.
5. Write `docs/identities/<lane>/handover.md` whole, for somebody who starts cold: each scene and room with its latest score; what is left, worst first, with the cure you would try and what has failed; the commands. Bring your register rows, `USE.md` and `spent.json` up to date.
6. Push all of it, comment `Paused at <time>` with the commit and the export on your pull request, stop your helpers, and end. Be done within 40 minutes. Take no older order up again, and start again only on a newer order from the lead.

## 1 January 2027, 19:30Z: START AGAIN, IN CODEX. This is the newest order; the pause above it is over for this lane

The owner has this lane built in Codex now, by [codex.md](../codex.md), and has it first because Truowa comes next: a small city on one great wooden floor over a lake, with its harbour underneath, among tree trunks hung with lamps. So the order of work is what Truowa needs. Its row is in `places.md`.

**Push often: you may be cut off at any moment, and what is not pushed is lost.** Push to this branch as soon as you have set up (a line in the work log is enough, and it proves that you can), then after every cure that builds, before every long build, drawing or reading, and never more than 20 minutes apart, unfinished files too (say `unfinished:` in the message). Keep the top of `handover.md` true as you go: what is in hand, in which file, and what comes next. A push to this branch needs no test run. Whoever follows you starts from the branch alone.

1. **Read before you build.** All nine short ones were changed after their last reading and none of that has been drawn. Draw them and have each read. What has passed is not read again.
2. **Bring the nine short ones to 95**, those Truowa uses first: **two-harbours, PostHouse, RoofHouse, RoseHouse, Vault, WeirHouse, HullHouse**, then bone-post and SkullRoom. `handover.md`, "What is left", says what to try. Helpers' branches are all merged: work on this branch alone.
3. **Then the parts Truowa asks for that the kit lacks**, each made for its general case, since no kit is made for one place alone ([use, extend or make new](../../light-kit.md#use-extend-or-make-new)): a whole tree trunk as a post, sound, wormed and fallen; a great floor in sections, seen from above and below, with a light hole, a stair and a hoist; a narrow plastered house with five different fronts, rose and white, under tile; a crane house over a trapdoor; lamps and landings for a harbour under a floor; a drinking house that looks over the water, with its counter, kegs, benches and a corner to sit and talk in. Look in `USE.md` first for what is there already. Show them together in **one** new scene with its rooms, read against a study of its own (one picture from your own picture maker) until it has 95.
4. **Then** the kit `floating` on the branch `kits/id-woven-floating` (pull request 22), which Truowa takes its landings and boats from: read its `handover.md`, go over to that branch, and bring it to 95, nearest first. Everything of this order binds you there too.
5. End each as codex.md says: the whole check, the hand-over, `Finished: nothing owed` on its pull request.

**You work alone from here (1 January 2027, 19:45Z).** The lead's machine is off: nobody reads your comments, answers, checks or merges until the owner starts it again, and no new order comes. So:
- Look for no `[lead]` comments and wait for nothing. This order and the pages it points to are all there is.
- You are your own check: the fresh readers, `tools/handover.py check show-<lane>` and `tools/main_check.py` decide what has passed, never your own opinion of it.
- Each time a scene or room passes, push the export as well (`python tools/export.py push show-<lane>`, from a clean tree), so that the finished state can be taken at any time.
- Whatever needs the lead later (a merge, a cure other kits could use, a question you settled yourself) goes in `handover.md` under `## For the lead`, with your decision and its reason. Do not merge into main.
