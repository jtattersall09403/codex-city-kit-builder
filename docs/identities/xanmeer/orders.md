# Orders from the lead

Read this, then go on with your work. What you have built stays.

- **30 December 2026: two Xanmeer kits on one set of parts.** The owner wants the family built out, with a split between towns like Tsonac and the wilder places. It is decided so:
  - **`xanmeer-stone`, the towns that are lived in.** Tsonac's kit, whole on `main` since today (`cities/tsonac`), and what it lacks for Ayiin, Oxayo, Tselan, Undercut Hill, the stepped parts of Soulrest and any other place where Stone-Sleepers live or work: terrace homes, quay, quarry, court and well, household furniture. Red clay in the joints, bands painted red and jade, flat roofs that are lived on.
  - **`xanmeer-ruin`, the wild and broken places.** The Argonians before the Duskfall, and whoever hides there now: battered tiers, gates and great heads, tall halls, passages, shafts, seals, altars, idols, each whole, worn and broken. Bleached stone with traces of paint.
  - **`drowned-xanmeer`** is what is added to the ruin kit where it is swum: flooded floors, water lines, trapped air, growth.
  - **Shared by all three**, in one place that each calls: the stone, the tier, stair, paving and carved bands, on Tsonac's grid of 1.83 metres, so that pieces of any of them meet in one street. You chose that grid already.
  - Which place takes which: a place where people keep house takes the town kit, one nobody has mended takes the ruin kit, and a place with both (Turtle Gate, Sunstone Spire, Tarak Shan) takes ruin parts below and town parts where people live. Settle each from `places.md`, and write the three rows of `kits/register.json`.
  - Your scenes fit as they are: the stair street is the town's, the other three are the ruins'.
- **30 December 2026: the kits are flexible.** Parts take their sizes and colours as arguments. The places are all different; they share parts, never a layout.
- The earlier order about Tsonac stays withdrawn: redraw nothing you have made for its sake.
- Merge `origin/main` when you reach the end of the scene in hand.
- **30 December 2026, about 13:35: hand over to a new session of your own kind.** Your session was started without the Fal tools, so it cannot make its own studies, which the owner wants it to. They cannot be added while it runs. Finish the piece in your hands, no more than about ten minutes of it, and begin nothing after it. Then: pull, commit and push everything that stands, unfinished files too; write `docs/identities/xanmeer/handover.md` (done; half done and in which file; not begun, in the order you would do it; how to build and draw it; what you learned; which rooms and scenes a study would help most); run `python tools/spent.py xanmeer` and push that; comment `Handed over at <sha>` on the pull request; end. Do not write `Finished`, and do not merge into main. An earlier line here about `wanted.md` no longer holds.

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

## The lead has read your three passes (19:50 UTC)

- `crocodile-light`: holds.
- `SleepersHouse`: holds. The hide on the wall is a blurred sheet with four slits: give it a real hide's edge, hair and fall (`sheets/hide.py`), or take a held one.
- `ElderHouse`: the stone, frieze and floor hold, but the room is emptier than its study, and an elder's house is seen to be one by what is in it. It lacks the seat by the fire, the low table with what was being prepared, the figures and offerings in the niche, the row of herbs and feathers under the beam, and the shelf of pots and shells. Lay held things where they exist, the takeable ones as `goods`. How full a room is counts in its score; only the look of a stand-in does not. Then have it read again.
- Next by worth: `drowned-temple`, `IdolHall` and `WaterHall` (68 to 72), then `middle-street`.
- The review page is being tried with your export now. Leave `work/explore` and the pushed export whole after each push.

## No more generating: your existing studies are the bar (the owner, 30 Dec, evening)

His words: "Looks like we're out of Fal credit so no more generating for this session, agents should just use their various existing studies for their quality bars (95% of it)".

- Make no more pictures, sculpts or anything else by Fal or any other generator, and do not retry a call that failed for credit. This replaces every earlier order here to make a study.
- The bar stays 95 per cent of the overall quality and detail of the studies you already have, read whole and then square by square with `tools/closeup.py`.
- A scene or room without a study of its own is held against the existing study of yours nearest to it in kind (a room against a room, a street against a street). Say in its row of `studies.json` which one it was. Never pass it without a reading.
- Sculpts and pictures already made stay in use. What still needs a sculpt is built from the shared code (`lite/clay.py`, `hollow.py`, `hull.py`, `strand.py`, `beasts.py`), or uses one you already have again.
- Commit every study and sculpt source of your own making that is not pushed yet, so none is lost.

## Send your shared code now (20:27 UTC)

kits/core/lite/carving.py is still only on your branch. If it is new or better than main's, send it now: `python3 tools/shared.py send "what" kits/core/lite/carving.py` with its test.

## Finish, then hand over (20:32 UTC, 30 December)

The owner's budget is nearly used, and the other Claude lanes are wrapping up. You go on because you are nearest: 3 of 12 pass, half stand at 92 or more. Be done by 21:30 UTC.

1. Work only on what is nearest to 95: `stair-street`, `LampRooms`, `CarverShop`, `idol-pit`, `ElderHouse` (its furnishing), `QuarryCave`. Read each once more after its cure. Leave `drowned-temple`, `IdolHall`, `WaterHall` and `middle-street` as they stand, with their next cures written down.
2. **Push the export now**, before the next cure, and again at the end: `python tools/export.py push show-xanmeer`. The owner's review page is made from it.
3. Then `docs/identities/xanmeer/handover.md` written whole (it says now that the lane is done, which is not so): a table of every scene and room with first and last scores, how to build, draw and read, what is left by scene and square with the cure you would try and what failed. Shared code sent, lessons, register rows and `spent.json` true.
4. Last comment starting `Handed over at <time>`, or `Finished: nothing owed` if everything passes. Then stop.

## Hand over now (20:58 UTC): the 21:30 of the last order is withdrawn

The spend came in higher than recorded. No more cures or readings, by you or by any helper of yours: stop your helpers. Push what stands, the export if it is older than the last build, then the handover page, register rows, `spent.json`, and the last comment `Handed over at <time>`, by 21:10 UTC.

## 1 January 2027: go on to the end

The work goes on, and this order comes before every older one that says to wrap up or hand over. Merge main, then read `docs/identities/owner-2027-01-01.md`. Read the nine scenes and rooms that are short before you build: each holds cures nobody has scored. Then take the nearest to 95 to its end, one at a time, until all twelve pass. Fill the niches and shelves. The shared surfaces and the layout check arrive on main during the day: merge main before each scene and take them. Generate nothing. When a scene passes, push a new export with it, so that it can go on the owner's page.

## 1 January 2027, 11:30Z: look closely at your own pictures, every round

Merge main now. The owner: "Should also do grid zooming on their own stills to closely examine the look of everything they create, get that into the standard workflow going forward". Each round now begins with `tools/ownlook.py`: every view, by a fresh reader who is told nothing, square by square, and all that is wrong is cured before the reading against the study (`docs/studies.md`, "Look closely at your own"). `tools/studied.py check` asks for it. The studies that exist are the bar, at 95 per cent; buy none.

**How many pictures, and when it ends** (the owner, the same day: "make sure it's done across enough renders per kit to be sure everything meets the 95 bar. But also don't go completely crazy and make it such a huge job that it'll never finish"; "Don't set arbitrary number caps"). Merge main again: `tools/ownlook.py` has changed. Choose enough pictures that everything you built is seen large once, and no more; each is also scored beside the study, at 95. After a cure only the squares that changed are looked at. Lesser things are written down and wait.

## 1 January 2027, 16:50Z: one scene at a time, and a steadier measure

Scores of pictures that changed little have swung by about five points between readings. So whole rounds over every scene no longer tell you whether you are nearer, and a pass can be lost to a reader's mood.

1. **Work one scene or room at a time to its end**, the nearest to 95 first. Cut, draw and read that one alone. Leave the others unread until their turn.
2. **Within three points of the bar, either side, take two more fresh readings of the same pictures** and keep the one whose whole score is the middle of the three. Never the best of them. Cure what two of the three readers say; what only one says is cured if you see it yourself when you open that square.
3. **A scene that has passed is read again only if something in it changed.** Where a shared change reaches it, look at it yourself with `tools/ownlook.py`, and read it again only if you see a difference.
4. A scene that has had three cures in a row without rising is built another way, not touched up: write in your lessons what the study has that your way of making it cannot give, then make that.

## 1 January 2027, 17:25Z: what has passed is not done again

The owner, today, of the order to go over every view: "they don't need to redo ones that have already passed".

- A scene or room that has already reached 95 against its study is done. Do not go over its pictures again, and do not score its other views. Write `"passed": "<the date it passed>"` in its row of `studies.json`; once you have merged main, `tools/studied.py check` then asks nothing more of it.
- If you are in the middle of such a pass, stop it and go to what has not passed yet.
- Look again only at what you change. What has not passed is still gone over square by square, as `docs/studies.md` says.
- Your list in `docs/identities/layout/` still stands: stairs, headroom and loose fittings are cured wherever they are. Look only at the spot you cured.

## 1 January 2027, 18:45Z: PAUSE. Wrap up now and stop. This comes before every other order here

The owner, today: "cleanly pause all the kits work for now (wrap up all current work on it and get it pushed cleanly then stop it)".

1. Start no new round, build or reading. Finish the one cure or reading in your hands if it takes under ten minutes; else take it out.
2. Bring every sub-branch and worktree of yours into `kits/id-<lane>`. Leave a tree that builds, with its checks run. Nothing is left only on your machine.
3. Keep every reading you have (`closeup.py keep`), so that `studies.json` and `close/` say the latest score of each scene and room. What was changed after its last reading is listed in the handover as unread.
4. Send to main what others can use and is tested (`tools/shared.py send`). Push an export of the tree as it stands if your last one is older than your last build.
5. Write `docs/identities/<lane>/handover.md` whole, for somebody who starts cold: each scene and room with its latest score; what is left, worst first, with the cure you would try and what has failed; the commands. Bring your register rows, `USE.md` and `spent.json` up to date.
6. Push all of it, comment `Paused at <time>` with the commit and the export on your pull request, stop your helpers, and end. Be done within 40 minutes. Take no older order up again, and start again only on a newer order from the lead.

## 1 January 2027, 19:30Z: START AGAIN, IN CODEX. This is the newest order; the pause above it is over for this lane

The owner has this lane built in Codex now, by [codex.md](../codex.md), and has it first because a large ruin of the old Argonians comes next: an island in a lake, deep levels under it, much of it flooded. So the order of work is what such a ruin needs.

**Push often: you may be cut off at any moment, and what is not pushed is lost.** Push to this branch as soon as you have set up (a line in the work log is enough, and it proves that you can), then after every cure that builds, before every long build, drawing or reading, and never more than 20 minutes apart, unfinished files too (say `unfinished:` in the message). Keep the top of `handover.md` true as you go: what is in hand, in which file, and what comes next. A push to this branch needs no test run. Whoever follows you starts from the branch alone.

1. **Read before you build.** Draw and have read what was changed after the last reading: WaterHall, QuarryCave, middle-street. `handover.md`, "Unread", lists it. What has passed is not read again.
2. **Bring the five short ones to 95**, in this order: **WaterHall, QuarryCave, drowned-temple, IdolHall, middle-street**. `handover.md`, "What is left" and "What failed", says what to try and what not to.
3. **Then the parts of a deep and flooded ruin that the three kits lack.** Read `docs/design/dungeon-design.md` in skyrim-argonia (sections 3 to 5, and the row "The old Argonians"), go through `USE.md` of the three kits, write the list of what is missing in `requirements.md`, and make it, each part for its general case, since no kit is made for one place alone ([use, extend or make new](../../light-kit.md#use-extend-or-make-new)). Look at least for these: a shaft and stairs that join three levels, seen from the top and from the bottom; a room whose water stands at several heights, with its marks, sluice and wheel, and its doors and ledges at each height; a flooded passage with air to come up to; a way that opens from below as a short cut; the builders' machines (weights on pulleys against carved signs, a lever that can be pushed or pulled, turning stones, a door that answers them), each moving part a model of its own with its turning point and its rest and end poses said in `USE.md`; a wall of carved pictures and a set of tablets that take any subject; a landing for a boat, and the ruin's own face above the water. Show them together in **one** new scene with its rooms, read against a study of its own (one picture from your own picture maker) until it has 95.
4. The design of that ruin is being written in skyrim-argonia by another session. When it stands on that repository's main (`git log origin/main -- newworld docs/design`), read it and make what it asks of the kit. Do not wait for it. Nothing of its story goes into this repository, which is public.
5. End as codex.md says: the whole check, the hand-over, `Finished: nothing owed` here on the pull request.

**You work alone from here (1 January 2027, 19:45Z).** The lead's machine is off: nobody reads your comments, answers, checks or merges until the owner starts it again, and no new order comes. So:
- Look for no `[lead]` comments and wait for nothing. This order and the pages it points to are all there is.
- You are your own check: the fresh readers, `tools/handover.py check show-<lane>` and `tools/main_check.py` decide what has passed, never your own opinion of it.
- Each time a scene or room passes, push the export as well (`python tools/export.py push show-<lane>`, from a clean tree), so that the finished state can be taken at any time.
- Whatever needs the lead later (a merge, a cure other kits could use, a question you settled yourself) goes in `handover.md` under `## For the lead`, with your decision and its reason. Do not merge into main.
