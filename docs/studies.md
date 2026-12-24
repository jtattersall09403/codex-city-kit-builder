# Studies: the pictures a place is modelled from

Everything that is modelled follows from the first few pictures, so they are made before any modelling and judged hard. A study is a generated picture of how the thing should look in the game. They are always made with Fal.

## The owner's own art comes first

`cities/<place>/concept/` is where the owner's concept art for a place goes. Look there first. When there is a picture in it, it is the start and outranks every generated study: give it as the reference image of each study you make, and change the plan to suit it. An empty or missing folder means there is none.

## The four key studies, before any modelling

1. The whole place from afar, from where most players first see it. Its outline against the sky is the point.
2. Its main approach, from a walker's eye.
3. Its one great thing, close.
4. One inside: the room or space that is most the place's own.

For a kit of rocks or of dressing: one picture for each country or family of pieces.

Write the prompt from the brief: the opening "A Skyrim Special Edition in-game screenshot, HUD hidden, with the best high resolution mods", then where the eye stands and how far off, the large form, who built and mended it and how that shows, materials with their wear, six to eight fixed things, the plants, the light, and last what must not be there. Name shapes and joints, never moods.

## Judge each one in writing

Look at the picture large, then answer in two or three lines in `cities/<place>/studies/README.md`:

- By [what the owner likes](owner-taste.md), is it great, or only pleasant? Would you know the place by its black outline?
- What in it belongs to nobody but this place? What could stand in any fantasy game?
- Can it be built from the brief's plan? What do you take from it, and what do you leave out?

Not good enough: change the prompt at the fault you wrote down, or edit the picture (`google/nano-banana-3/edit`), and try again.

## The budget

| | At most |
|---|---|
| Tries for each key study | 3 |
| Pictures for a place, everything counted | 8 |
| Money for a place | 0.50 dollars |

`google/nano-banana-3` at 1K, 16 to 9, cost 0.048 to 0.066 dollars a picture on 24 December 2026; the result's `usage.cost` gives the true price. A larger size costs more and is not needed. Write every picture in the work log with its price and the running sum. The budget is for the place, not for the session: a successor goes on from the sum it finds.

**A key study that is still not good enough after its tries is dropped**, with one line saying why. You then design that part yourself from scratch, from the brief, the plan and what the owner likes. You never go on trying, and you never model from a picture you judged weak.

## Studies later on

What is left of the budget is for particular views and smaller parts: a gate, a stall row, a family of rooms, a hard corner. Give the place's own built pictures as reference images, so that shape and layout stay as they are built and the study shows only what is missing: finish, depth, wear, what stands there. One picture serves a whole family of rooms or stalls. A study is a guide to character and level of detail, never a list of objects to copy.

## What is kept

The kept pictures, and only those, go in `cities/<place>/studies/`, at most 1600 pixels wide, named for the view (`afar.jpg`, `approach.jpg`, `gate.jpg`, `inside.jpg`). The README beside them has for each: the prompt, the price, the judgement, what is taken from it and what is left out. Put the kept study beside your own render at each hand-over and say what still falls short of it.

## A session without the Fal tools

It says so in one line on its pull request, on its first day, and goes on with what no study can change. The pictures are then made for it and pushed to `main` in the same folder.
