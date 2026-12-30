# Studies: the pictures a place is modelled from

Everything that is modelled follows from the first few pictures, so they are made before any modelling and judged hard. A study is a generated picture of how the thing should look in the game. They are made with Fal; Codex makes its own.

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

For a room, a space or a hard corner, give the place's own built pictures as reference images, so that shape and layout stay as they are built and the study shows only what is missing: finish, depth, wear, what stands there. A study is a guide to character and level of detail, never a list of objects to copy.

The surest way, for a scene or a room that already stands in any form: draw it with the explorer, upload that picture and give it to `google/nano-banana-3/edit` with "keep its camera, layout and large shapes, and show it finished at the highest level of modelled detail", then the materials, the things and the light by name. Study and render then lie edge on edge, and what differs is the list of work. Look for your own faults in it too: what the study took over from a poor draft (a squared end, a boulder of a head) is yours to cure.

## What is kept

The kept pictures, and only those, go in `cities/<place>/studies/`, at most 1600 pixels wide, named for the view (`afar.jpg`, `approach.jpg`, `gate.jpg`, `inside.jpg`). The README beside them has for each: the prompt, the price, the judgement, what is taken from it and what is left out. Put the kept study beside your own render at each hand-over and say what still falls short of it.

## Who makes them

The builder does, itself, when it needs them: in a Claude session with the Fal tools, in Codex with its own picture maker. Nobody asks the lead for a picture or waits for one. A lead who starts a session attaches the Fal connector to it.
