# Studies: the pictures a place is modelled from

Everything that is modelled follows from the first few pictures, so they are made before any modelling and judged hard. A study is a generated picture of how the thing should look in the game. They are made with Fal, within [an allowance](#credit); Codex makes its own.

What a study shows is built from parts made for their general case, since no kit is made for one place alone ([use, extend or make new](light-kit.md#use-extend-or-make-new)).

## The owner's own art comes first

`cities/<place>/concept/` is where the owner's concept art for a place goes. Look there first. When there is a picture in it, it is the start and outranks every generated study: give it as the reference image of each study you make, and change the plan to suit it. An empty or missing folder means there is none.

## Which studies to make

**First, before any modelling: the key views.** The fewest pictures that between them cover every relevant area of the place or the kit: the whole from afar, where its outline against the sky is the point; its main approach from a walker's eye; its one great thing, close; and each further area that these leave out. For a kit: each people's own scenes. For rocks or dressing: each country or family of pieces.

**Then, as you come to each: up to one study for a room, and up to one for an outdoor scene or space.** A room or a space that a key view already shows needs none, and one with none is brought to the detail of its nearest neighbour that has one. A study shows a whole scene, never a single object.

There is no limit on how many that makes. The rule above is the measure: you never need two of the same thing, and you never go without one that would help.

Write the prompt from the brief: the opening "A Skyrim Special Edition in-game screenshot, HUD hidden, with the best high resolution mods", then where the eye stands and how far off, the large form, who built and mended it and how that shows, materials with their wear, six to eight fixed things, the plants, the light, and last what must not be there. Name shapes and joints, never moods.

## Judge each one in writing

Look at the picture large, then answer in two or three lines in `cities/<place>/studies/README.md`:

- By [what the owner likes](owner-taste.md), is it great, or only pleasant? Would you know the place by its black outline?
- What in it belongs to nobody but this place? What could stand in any fantasy game?
- Can it be built from the brief's plan? What do you take from it, and what do you leave out?

Not good enough: change the prompt at the fault you wrote down, or edit the picture (`google/nano-banana-3/edit`), and try again.

## When to stop trying

At most three tries for one study. `google/nano-banana-3` at 1K, 16 to 9, costs about 0.05 to 0.07 dollars a picture; a larger size is not needed. Write each picture in the work log with its price from the result's `usage.cost`, so that the spending can be seen.

**A key study that is still not good enough after its tries is dropped**, with one line saying why. You then design that part yourself from scratch, from the brief, the plan and what the owner likes. You never go on trying, and you never model from a picture you judged weak.

## Studies later on

For a room, a space or a hard corner that already stands in any form, make the study from your own picture of it. Study and render then share one plan and one eye, can be laid side by side, and what differs is the list of work. Eight kits made theirs so, and nearly every one was kept at the first try.

1. Draw the view with the explorer, or your own working renderer, from the eye you will be judged at.
2. Push the picture: this repository is public, so its raw address serves as `image_urls` and nothing has to be sent up.
3. Give it to `google/nano-banana-3/edit` with "keep its camera, layout and large shapes, and show it finished at the highest level of modelled detail", then the materials, the things, the wear and the light by name, and what must not be there.
4. Look in it for your own faults. What the study took over from a poor draft (a squared end, a boulder of a head) is yours to cure: name it under `leave`. A study is a guide to character and level of detail, never a list of objects to copy.

## Hold your render against it

The owner has ruled this several times, last on 30 December 2026: the judging is "done in part based on the whole image and in part by doing a grid-based zoom in across the whole thing to catch the fine detail. grid based zoom on the reference image, then an agent decides what it shows and which bit of the image of the thing we've built it is supposed to correspond to, then it zooms in on that bit of our image so as to be able to compare the two." It is done for every study, in every round, in this order:

1. **Draw** your own render from the study's height and angle, 2560 pixels wide, with closer ones for what is far off in it. `QUICK=1` before your `look.py` draws it in seconds (`lite/quick.py`). Choose the eye by drawing it: a picture with a post before the lens, or taken inside the thing, is moved, and you open every picture before a reader does. What the picture is about is seen from in front: a carving in a side wall from the far side of the room, never past its own frame. Look at a shelf or a board from the side too.
2. **A fresh reader** starts, a subagent that built nothing and is told nothing of what was hard. Its whole message (the row's "leave" is in the form it opens): "Hold RENDER against STUDY by `python tools/closeup.py --help`, steps 1 to 3, in the folder DIR, for the names NAME in STUDIES.json. Open every picture the tool makes. Return only what is short, worst first."
3. The reader judges **the whole** first, then goes over **the study square by square**: it says what each of the twelve squares shows, finds the place in your picture that is meant to be that thing, wherever it is, and compares the two enlarged. The pair must show the same thing: a tree in the study is held against our tree, or not counted, never against an arch.
4. The tool writes the verdict from the reader's scores: `equal` when the whole, and the mean of the squares that count, reach 95 per cent of the study's **quality and detail**. **You never write a verdict yourself.**
5. **Cure** what is short, at the lowest level that owns it, and draw and read again. Start at the sheets that the most surface wears: in the ship kit, one change to the planks brought the pictures nearer than any model did. Lay the study and your render one over the other at one size: that shows whether the surface, the shade in the corners or the fullness is the lack. Crop your picture to each thing the reader points out before you cure it: the cause is mostly one plain thing that the whole picture hides, such as a piece drawn inside out. Then one room at a time: small things added to every room at once moved no score in five kits. Only where the surfaces are the study's equal and the room is emptier than it, fill it: goods on every board, something in every niche, a store in each corner. Two readers of one picture differ by up to ten points, so a smaller change says nothing. What the squares show is remembered, so a later round only looks at the pairs.

**The score goes into the register of kits by itself.** `closeup.py keep` writes the kit's latest score, and what is short, into its row of `kits/register.json` ([how](../tools/scores.py)). Commit and push that with the reading: whoever comes to use the kit reads there how good it is and what it still needs.

`tools/studied.py check` refuses an `equal` that no reader's squares stand behind, and so do `tools/handover.py check` and with it every hand-over, of a kit or of a place.

**It need not look like the study.** The owner, the same day: "our images don't have to end up looking *exactly* like the reference images. The references are generated so they may have visual oddities or illogical/impossible things in them, and we may want to intentionally author our things to look a bit different anyway ... So they can be *slightly* different, as long as the overall *quality* and *detail* bar is met to like 95%". So another shape, colour or arrangement that is as well made and as rich scores full. What is odd or impossible in the study (books laid like masonry right round a ceiling, a stair to nowhere), and what you leave out on purpose, goes under "leave" in its row, is given to the reader, and is not counted.

## Look closely at your own

The owner, 1 January 2027: "Should also do grid zooming on their own stills to closely examine the look of everything they create, get that into the standard workflow going forward". The study only judges what it shows. So in every round, for every view of the scene or room and with no study beside it, a fresh reader goes over your own pictures square by square:

1. **Choose enough pictures, and no more.** Between them they show, large, everything that was built there: each face of a building a player walks past, each wall of a room, each thing with a shape of its own. A piece that stands in ten places is looked at closely once. What one picture already shows well needs no second. You judge how many that is, by the scene, and say in a line why they are enough; there is no set number. 2560 pixels wide each.
2. **Start a fresh reader** with this alone: "Go over RENDERS by `python tools/ownlook.py --help`, in the folder DIR, for NAME in STUDIES.json. Open every sheet. You are told nothing of what it should be. Return only what is short, worst first." It names what is wrong in each square, and then scores each picture against the study's level of detail, where 95 is the bar. So the sides that the study does not show are held to it too.
3. **Cure what is wrong**, in the shared code where others could have the same fault, draw again, and `cut` into the same folder: only the squares that changed are looked at again. Do this before the reading against the study: a fault found here costs less than a round there.

**It must end.** What a player who walks by would see is wrong is cured. What is found only by looking for it is written as small, and waits. Where a round finds as much as the one before, the cause is in a shared surface or piece: cure that once, and not the squares one by one. Do not draw more pictures of what has passed.

**Stand-ins.** Our renderer draws the game's own furniture, loose things, trees and plants as plain bodies of the right size, and the owner sees the real ones. Give the reader the list of them ("these are plain stand-ins for the game's own things: judge where they stand, lie and lean, their size and their reach, never how they look"). What it still says of their looks goes under `small`, beginning `stand-in:`. A wrong pose, a thing that floats or cannot be reached is `wrong` like any other. What the kit itself makes is never a stand-in.

**What has passed is not done again.** A scene or room that had reached its study by the end of 1 January 2027 owes no look of this kind and no score for each view: write `"passed": "<date>"` in its row of `studies.json`. Any that passes is looked at again only where something in it has changed.

For the rest it holds for whatever is made, a kit, a place, a room, a shared piece or a surface. `tools/studied.py check`, and with it every hand-over, refuses a scene or room that was not gone over so, or in which something is still wrong.

## What is kept

The kept pictures, and only those, go in `cities/<place>/studies/`, at most 1600 pixels wide, named for the view (`afar.jpg`, `approach.jpg`, `gate.jpg`, `inside.jpg`). The README beside them has for each: the prompt, the price, the judgement, what is taken from it and what is left out. The list beside them, `studies.json`, has a row for each ([its form](../tools/studied.py)).

## Credit

Nothing is generated, neither a picture nor a sculpt, unless the lane's `orders.md` has a line `Fal allowance: <n> pictures, <m> sculpts`, and never more than it says. On 30 December 20 dollars went in four hours: about 200 pictures, nearly all made once at the start, and 33 sculpts, which cost about eight times as much each. So:

- a study is made **once** for a scene or room. It is never made again because a round was read, or because our build has changed: it is the bar, and a bar stays where it is;
- a figure, a root or a hearth is carved in code (`kits/core/lite/carving.py`, `clay.py`, `hollow.py`). A sculpt is asked for only when a reader has called the carved one short twice, and it goes to the shared folder, so that no other kit buys the same thing;
- each one made is a line in `docs/identities/<lane>/fal.jsonl`: the time, what it is, its price from `usage.cost`, and the sum so far.

## Who makes them

The lead gives the allowance and attaches the Fal tools to a session only with one. Codex makes its own studies with its own picture maker, by the same rule of once. Nobody waits for a picture: a scene without a study is read against the nearest existing one of its kind.
