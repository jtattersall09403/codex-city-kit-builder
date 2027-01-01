# Orders from the lead

Read this, then go on with your work. Nothing here asks you to begin again.

- **30 December 2026: studies, a correction.** `codex.md` gave a limit of 8 pictures. There is none. Make them yourself: the fewest key views that cover every relevant area, then up to one for each room and each outdoor scene as you come to it ([studies.md](../../studies.md) on `main`). At most three tries for one.
- **30 December 2026: the kit is flexible.** Parts take their sizes and colours as arguments, so that other places can combine them in new ways. Take what a finished kit already does well (Tsonac's is on `main` now, whole). Say in `USE.md` which places could borrow which parts.
- Merge `origin/main` when you reach the end of the scene in hand.
- **30 December 2026: studies are the critical part of your loop, by the owner's word.** Merge `origin/main` now and read "The loop of a scene" in `docs/identities/README.md`. Every scene and every room gets its own study, made by you before you model it; your own render is then set beside it, cut in tiles and cured, round after round, until it is the study's equal in detail, depth, material, wear and light. What the session before you built without a study gets one now and goes through the same rounds. `python tools/studied.py check show-ayleid` lists what is owed, and the hand-over fails on it. You have no limit of money.

## 30 December, 16:15Z: merge main now, three rules of the owner's

Merge main, then read again in `docs/identities/README.md` the sections named here. Nothing you have built is thrown away.

1. **"What a player can take".** What lies loose and looks as if one could take it is an item laid by a `goods` row, never part of a model. Hung herbs, garlic, fish and game are harvested where they hang. Tools, rope and nets that hang may stay part of the room. New items are allowed now and then, with weight and value inside their kin's (`python tools/loose.py like WORD`); a new weapon only on purpose, working as a held one; no armour. Go once through what you have already modelled, put right what lies loose in it, and pass `python tools/loose.py check show-<lane>`.
2. **"What the study is held against".** The explorer's light, haze, sky and water are not part of the bar and never a reason for `short`. Judge form, detail, depth, material, wear, growth and fullness. Take the verdicts again by that.
3. **"Water, and anything that moves".** Build only what holds the water, and write each fall, pool or run as a row in `docs/identities/<lane>/water.json`. A lane of its own makes the water and its recipe.

## 30 December, 17:05Z: the verdicts are too kind; what each picture is short of

All 12 rows of `studies.json` say `equal`. Set side by side, none is. The plan of each scene is good. What is short is form, depth and richness; the explorer's light, haze, sky, water, trees and stand-ins are not counted here.

**The builder never gives the verdict.** A fresh reader does, who is shown the pair and asked only: "Which of the two is richer in form, depth, detail, material, wear, growth and things made for the place, and where?" `equal` is written when it cannot say which, or says yours. What the reader said goes in `says`.

**What is wrong in many pictures**
1. **Ayleid stone is carved, not laid.** Yours is square masonry with one grey print. The studies have pale smooth marble that flows: columns that open into petals, ribs that spring from them and meet in fans, pointed arches with several mouldings, vines and leaves in relief on wall panels, coffers with flowers. Model these; they are the kit. Joints are fine and few.
2. **Capitals, arches and vaults are blunt.** Every capital is a flower with separate curled petals; every arch has a deep moulded edge that dies into its column.
3. **Growth and age**: roots over the walls, moss in the carving and on ledges, stains below, broken pieces lying where they fell, in every outdoor scene and wherever a roof is open.
4. **Colour**: marble is warm white to cream, not blue-grey.

**One by one**
- `theatre`: the back wall is a run of tall arches with flowing piers and bronze trees in them; seats curve right round; the white feather stands in the middle.
- `KeystoneHall`: the two hooded women are tall and slender with folds in their robes; yours are squat blocks. The fan vault runs the whole length.
- `sculptor`: the two horns are one smooth fluted sweep each, with leaves at the foot, not stacked drums.
- `SculptorsCourt`: flower columns round an open ring with green hanging in; rods on their blocks; the niches with their skeletons.
- `bath`: leaning columns of different heights, the scaled rim, the carved shell stair, the arcade behind.
- `BathHalls`: the pierced leaf grille in the roof, carved panels between the columns, the bench and the ledge with its band.
- `library`: the broken shell open to the front with its ribs, shelves and gallery inside; the skin of the dome carved and split.
- `BookTunnels`: single thick books with bands and page edges at all angles, and scrolls that are round; yours read as planks.
- `gemin`: rock in long leaning folds with moss down it, not smooth lumps.
- `VaultsOfGemin`: a cave worn smooth, round hollows of many sizes, the long bench and rail in one curve; the ridged path. It also has no `fires`, `lights` or `windows` row and is black.
- `ArchHouse`: fuller: shelves, kitchen beyond, carved band on both arches, stair with posts, cushions, plants.
- `arches`: carved arch bands and clustered piers, small panes, porch and yard with their things, a stair, the green over it all.

**How to go on.** Merge main (it has the water's page `docs/water.md` for your basins). Take one outside (`theatre`) and one room (`KeystoneHall`) right up to their studies first, find what made the difference, then carry it to the rest. You are finished when a fresh reader calls every pair `equal` and all the checks pass; only then write `Finished: nothing owed`.

## 30 December 2026, 18:00 UTC: how a render is judged, from now on

The owner, today: the judging "should be done in part based on the whole image and in part by doing a grid-based zoom in across the whole thing to catch the fine detail. grid based zoom on the reference image, then an agent decides what it shows and which bit of the image of the thing we've built it is supposed to correspond to, then it zooms in on that bit of our image so as to be able to compare the two." He asks that it always happens. So:

1. `git fetch && git merge origin/main`. It brings `tools/closeup.py` and "Hold your render against it" in `docs/studies.md`: read that section.
2. For every scene and room, a fresh reader holds your newest render (2560 pixels wide, closer ones for what is far off) against its study with that tool: the whole, then each of the study's twelve squares beside the same thing in yours. Start several readers at once.
3. The tool writes the verdict. A row you or an earlier reader wrote as `equal` without it no longer counts, and `handover.py check` says so. What stands is not made again: only what a square shows to be poorer is cured.
4. Cure by what comes up most often across the squares, in the shared parts first, so one cure lifts many. Then read those pairs again.

**Books**, where any of your rooms or scenes has them. The owner: "it will be impractical for them *all* to be loose items, but we should definitely have some proper loose books (appropriate specific books intentionally chosen, a variety) scattered throughout." Choose real ones by title from `kits/core/furnish/books.jsonl` for that room and its people, and lay them by `goods` rows. The README's "What a player can take" has the rule. Books are never a building material: no wall, hill or ceiling of them.

## The library at Gandranen, changed

The owner has seen the studies: "That reference image for the hallway made of books and scrolls going all round the ceiling looks a bit odd. And the whole hill made of books is a bit insane." The place's record is rewritten; read it again in `docs/identities/ayleid/places.md` after merging main. In short:

- **Outside**: half a white dome on a reed island. The slope before it is the dome's own fallen half: white blocks, ribs and earth, grown over with ferns, with a trodden path up to the gap. Under the dome the shelves still stand, two galleries high, with books in drifts at their feet. Only a few wet books lie among the fallen stones. Take the hillside of books away.
- **`BookTunnels` becomes book stacks**: white vaulted Ayleid aisles, three levels down, lined with shelves and niches: books, then scrolls, then clay tablets. The vault, ribs and floor are stone. Some bays stand full, some are half empty, some have given way into a heap with a narrow path trodden through it. A reading stand holds the one Alteration tome. Behind the tablets is the tomb's door.
- **Studies**: make `library` and `tunnels` anew from these words, and drop the old two. Judge them for sense before you build from them.
- **Books**: single thick books with bands and page edges at all angles, scrolls that are round. Most are part of the shelf or heap. Lay at least two dozen real ones through the dome and the stacks, chosen by title: books from every land and age, since the library calls them, and the spell tomes and skill books of Alteration, Enchanting and Illusion that the record gives.

## The bar against a study is quality and detail, not likeness (changes the order above)

The owner: "our images don't have to end up looking *exactly* like the reference images. The references are generated so they may have visual oddities or illogical/impossible things in them, and we may want to intentionally author our things to look a bit different anyway ... So they can be *slightly* different, as long as the overall *quality* and *detail* bar is met to like 95%".

1. Merge `origin/main` again: `tools/closeup.py` now takes a score for each square, not a word. It passes at 95 per cent of the study's quality and detail, for the whole and for the mean of the squares that count. One weaker square no longer fails a picture.
2. Another shape, colour or design that is as well made and as rich scores full. What is odd or impossible in the study, or that you leave out on purpose, goes under "leave" in its row and to the reader, and is not counted.
3. A pair must show the same thing. A square of trees is held against our trees or not counted, never against a wall.
4. Do not change a design to look more like its study. Raise what is poorer made.

## The theatre, read square by square (a trial by a fresh reader, 18:10 UTC)

Ours was drawn only 680 pixels wide, so its scores are rough: about a third of the study's quality and detail. Draw it 2560 wide and have it read again. What came up, by how many squares it touches:

- **The arcade** (5 squares): the scallops over the arches are scratched lines, the pilasters and mouldings nearly flat, the grilles lost in the dark. Give the scallops, ribs and arch mouldings real depth, and the bronze a worn bright edge that catches light. Your pointed arches and fluted pilasters are a design of your own and stay.
- **The seats and steps** (3): plain blocks with clean edges and the same tuft of grass repeated. Worn lips, chipped and sunk stones, moss in the joints, growth that differs.
- **The floor's inlay** (2): reads as painted lines. A raised metal fillet set in a cut groove.
- **The centrepiece and the blue passage** (2): a thin hoop on a block, and a flat glowing opening. The one needs a sculpted form, the other a depth that one looks into.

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

## The Claude lanes are wrapping up; you carry on (20:32 UTC, 30 December)

You run on another allowance, so go on to the bar as ordered. From now on keep `docs/identities/<lane>/handover.md` whole and true at every push (scores of each scene and room, how to build and draw, what is left and what failed), so that you can stop at any time and lose nothing. If your own allowance runs out, the last comment starts with `Handed over at <time>`.

## 1 January 2027, 11:30Z: look closely at your own pictures, every round

Merge main now. The owner: "Should also do grid zooming on their own stills to closely examine the look of everything they create, get that into the standard workflow going forward". Each round now begins with `tools/ownlook.py`: every view, by a fresh reader who is told nothing, square by square, and all that is wrong is cured before the reading against the study (`docs/studies.md`, "Look closely at your own"). `tools/studied.py check` asks for it. The studies that exist are the bar, at 95 per cent; buy none.

**How many pictures, and when it ends** (the owner, the same day: "make sure it's done across enough renders per kit to be sure everything meets the 95 bar. But also don't go completely crazy and make it such a huge job that it'll never finish"; "Don't set arbitrary number caps"). Merge main again: `tools/ownlook.py` has changed. Choose enough pictures that everything you built is seen large once, and no more; each is also scored beside the study, at 95. After a cure only the squares that changed are looked at. Lesser things are written down and wait.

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
