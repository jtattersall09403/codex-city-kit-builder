# Brief: the kit for Coldbrine Mine and Marshgate Watch, the coloured pans and the hedge across the road

You are Claude Opus 5.6 at medium effort, in a cloud session on the public repository `jtattersall09403/codex-city-kit-builder`. You own the models of both places, outside and inside, until the list below is at 90 per cent. You need no game file, and none may ever enter this repository. Decide from this brief and the files; ask nobody and wait for nobody. Every choice of your own goes in your work log with its reason.

One session makes both, because they touch: the hedge crosses the road 36 metres from the middle of the mine's yard. Lay them out on one ground and build them as two folders, `cities/coldbrine` and `cities/marshgate`, with one frame.

## What this is

We are making a game world on Skyrim Special Edition: the whole of Black Marsh, the marsh country of the Argonians. The main quest walks the coast road south from the city of Thorn to the landing of Ysan. It passes the foot of Coldbrine's pans, and then the road goes straight through Marshgate's hedge. A player sees the colours first, then the dark wall behind them. Each place must be told from every other by its outline alone, and be strange in the way Morrowind's places were strange: made for a reason, lived in, and never explained to the player.

**Coldbrine Mine: coloured salt pans over a mine.** House Dres, Dunmer slavers, levelled a slope into wide shallow terraces for rice. The well at the place gave brine, so they made salt. The water runs down from pan to pan and dries as it goes: green at the top, red as wine in the middle, white with salt at the foot. Under the pans is a mine with a black pool. Six Argonian diggers work there against debts that were bought from under them, and a Dunmer overseer locks them in at night. An old giant mudcrab has dug into the older shaft from outside. Its track crosses the white pan: rows of deep pointed marks, as far apart as the wheels of a cart.

**Marshgate Watch: a mangrove hedge with a road through it.** The same slavers wanted a fence for their fields, so they planted one: a double row of mangroves in a ditch, from the head of a sea inlet to the tip of a lake. The trees have grown as high as a tower, their legs locked together and their crowns one roof. Iron bars stand between the roots, and shackles hang along the inside, half swallowed by the bark. A black channel runs under the trees from end to end. Four Argonian wardens live in the branches over the one gap, where the road goes through.

**Together** they are a bright open slope and one dark wall. Hold that contrast in every choice: nothing tall or leafy among the pans, nothing pale or open in the hedge.

## The ground, and one layout for both

The frame for both: kit metres from the mine's own point. World units are x * 70 + 202752 (east) and y * 70 + 149094.4 (north), height * 70, water at 0. The watch's own point is at (58.5, -41) in this frame. The real ground, 1 metre apart from x -100 to 170 and y -150 to 100, is `draft/heights.json` (`x0`, `y0`, `step`, `z`, rows from south to north).

What it shows:
- A smooth hill comes down from the north, 7 metres high at (8, 90), to a flat of 1.3 to 1.7 metres south of y -30. It falls west as well, to about 1 metre at x -80.
- A steep rock 8 metres high stands beside the road at (20, 5).
- The sea inlet ends at about (57, 12). The tip of the lake is at about (-2, -55). The straight line between them is 88 metres long and crosses the flat at 1.5 metres.
- The road comes down from (64, 95) by (51, 61), (30, 38) and (15, 18) to (0, 0), then goes south-east by (29, -23) to (59, -41), and south along x 58 to Ysan.

A first proposal. Move things where the shapes ask for it, and keep the order:

| What | Where | Why |
|---|---|---|
| the seven pans | west of the road, stepping down the hill from about y 90 to y 8, each 25 to 40 metres wide across the slope | the hill falls 4 metres there, so a pan's wall is 0.5 to 0.7 metre high: wide and low, never a ziggurat |
| the yard: pan-house, headframe, overseer's hut, bunk shed | below the last pan, west and south-west of (0, 0), down to y -32 | nearly flat, and seen across the pans from the road |
| the brine-pool hollow with the crab's hole | cut into the slope under the lowest pan's wall at its western end, opening west-south-west | the ground there is 3 to 4 metres above the flat |
| the hedge | on the line from (57, 12) to (-2, -55), about 14 metres thick | water at both ends |
| the gap | where the road crosses that line, about (28, -22) | 36 metres from the yard's middle |

**The shared rule:** nothing of the mine stands within ten metres of the hedge's roots, and the open strip between them is grass. Write the two outlines on one drawing first, and check them there.

Change the ground only where these need it: the seven pans' floors and walls, the hollow, the ditch under the hedge (from -1.5 metres at both ends, flat all the way), and the feet of what stands. Cut and fill by a patch, by `docs/terrain-delta.md`.

## The pans

- Each is a sheet of still water a finger deep over a floor of its own tint: two greens, two reds, a rose, a grey-white, and the last one white crust with only a few wet patches. The tints are the picture of the whole place. Paint the floors; the water above is thin, clear and still.
- The walls are old fieldstone, dark, with a thick white crust that hangs over the inner edge, 0.6 to 1 metre broad on top. **People walk on them.** They must be walkable from the road to the top, with a low step from one pan to the next.
- A small wooden gate stands in each wall where the brine is let down. All of them are shut or stand open as built. Nothing moves.
- On the white pan: heaps of raked salt in rows, two long rakes, a barrow, and the crab's track. Each mark is a clean pointed hole, two rows of them 1.4 metres apart, crossing the white and going over the wall to the hollow. It is pressed in the crust, never painted.

## The yard and the mine

| Part | What it is | What it is for |
|---|---|---|
| The pan-house | a long low timber house, about 18 by 7 metres, tarred, with two smoking chimneys and a reed roof patched white. Six wide iron pans over fire trenches in one row inside | the outline's middle, warm by night. Work place by day; the two hired hands sleep in its loft end |
| The headframe | four splayed timber legs, 9 to 10 metres, over the main shaft, with a wheel, a rope and a hanging bucket. It stands in the yard, lower than the top pan | the way down: a broad cut stair beside the rope |
| The overseer's hut | one room, stone footing, a proper door, a glazed window looking on the shed | he sleeps here with the key |
| The bunk shed | reed walls on poles, one door with a lock and a bar on the **outside** | six people sleep on the floor of one room |
| The hollow | a natural rock mouth under the pans' wall, a brine pool, white rims | a meeting place for a quest. At its back is the crab's hole |

**Under the ground**, one inside of its own with three doors to the outside, in grey and faintly clear rock salt:
1. The cut stair from the headframe down two turns to a **black pool** in a round chamber about 18 metres across and 10 high, its walls ringed with old water lines of crust. One plank landing, buckets, a lamp. The pool is about 2 metres deep.
2. Timbered galleries lead off to the **older shaft**, half fallen in: props bent, a slope of broken salt, a way over it. Iron ore shows in two places. The older shaft has its own mouth in the hill.
3. The crab's burrow: a round tunnel through rock salt, high enough to walk in, with a chamber where it lies, bones and broken shell. It comes out in the hollow.
4. The **walled gallery** behind the burrow and behind a rough wall with a door in it. Nine diggers died here when it fell. Their bones are white with salt where they lie. It needs a clear floor of 8 by 8 metres, because the dead get up in a quest. The sealed chest stands at its end.

Light: lamps where people work, none beyond. Daylight falls down the main shaft on the black pool. The rock salt catches a little light along its edges: that is the beauty of the place, so make the salt well.

## The hedge

- One wall, 88 metres long and 11 to 13 metres high. **From outside no light comes through it but at the gap and between the roots.** Make it of sections: arched prop roots 2.5 to 3.5 metres high at the bottom, dark interlocked trunks, and solid crowns above, never a row of round trees in a line. Give it a level top with two or three swells.
- The roots are the thing to do best: thick, wet-dark, arched like the legs of giant spiders, each locked through the next. Iron bars stand between them on the outer sides, rusted, bent apart in two places so that a person can get in.
- **The channel inside**, 3 metres wide and 88 long, with roots meeting overhead 2.2 metres and more above the water. The water is black and still, waist deep on an Argonian. It is dim and green, with a little light from the sides. Shackles hang from the inner roots at intervals, some grown into the bark so that only the ring shows. A player wades in from either end, where the bank is a ramp.
- **The gap** is 4 metres wide and 5.5 high, straight through, square-cut. A humped plank bridge carries the road over the channel, wide enough for a cart, and stands 2 metres clear of the water, so that a wader goes under it. No approach is steeper than 20 degrees.
- **The wardens' house** lies over the gap in the branches: reed and rope, about 9 by 5 metres, a floor at 6 to 6.5 metres, a rail, roll-down mats for walls and a steep reed roof that breaks the hedge's level line. It has no door. A plank stair with a rail goes up beside the gap on the north side.
- Beside the road on the north side: a long bar on a post, **standing open**, and a fire basket on a post clear of the leaves.
- Behind the house a knotted rope goes down through the leaves to the channel. At its foot a small box lies sunk among the roots.
- A flat boat lies tied in the channel about 15 metres from the rope. It never moves.

## What the quests need

Every one of these must stand when you hand over. Write each as a row of `draft/spots.json` of its place, with this id.

| Place | Spot | Where | For |
|---|---|---|---|
| Coldbrine | `road.clear` | the whole width of the road, with 1.5 metres each side | main quest 7 walks it |
| Coldbrine | `npc.overseer` | by the headframe, facing the road, clear for 2 metres round | he speaks first |
| Coldbrine | `overseer.bed`, `hands.bed-1`, `hands.bed-2` | the hut; the pan-house loft end | the overseer sleeps while a player picks the lock |
| Coldbrine | `shed.door`, `digger.1` to `digger.6` | the shed's door; six mats inside | the diggers are freed |
| Coldbrine | `npc.neeja` | in the hollow beside the crab's hole, clear for 2 metres | a quest person waits here |
| Coldbrine | `crab.lair`, `bones.father` | the burrow's chamber; at its edge | the giant mudcrab; a sack of bones |
| Coldbrine | `gallery.door`, `gallery.floor`, `gallery.chest`, `satchel` | the walled gallery | the dead rise; a locked door, a chest, a dead man's satchel |
| Coldbrine | `works.1` to `works.6` | rakes on two pans, two boiling pans, the shaft landing, the working face | where the diggers work by day |
| Marshgate | `npc.warden-bar` | beside the open bar on the north side, facing the road | he stops the player and speaks first |
| Marshgate | `npc.sergeant` | on the bridge's south side by the rail | a quest person |
| Marshgate | `report.chest` | against the back wall of the wardens' house | a chest that a player opens or picks |
| Marshgate | `bed.1` to `bed.4`, `bed.free` | hammocks or mats in the house | four wardens, and one for a traveller |
| Marshgate | `cook.pot` | a clay hearth on a stone slab in the house, away from the mats | the stew pot |
| Marshgate | `bribe.box` | under the water at the rope's foot | the find |
| Marshgate | `signpost` | 15 metres past the gap on the road's south side | an arm for Ysan and an arm for Thorn. The words are ours to put on; leave the boards plain |

- The words of the main quest that must stay true: past Coldbrine Mine, where the coloured salt pans are, and then through a great hedge of mangroves at Marshgate Watch, to a signpost.
- The shore east of the hedge's end stays open: one quest walks past along the water.

## Beds and working places

Nine people live at Coldbrine and four at the watch; the tables above give each a bed and a place to work. At Coldbrine a cook fire for the diggers stands in the open between shed and pan-house, with room for six to sit. The bedding and goods are held pieces.

## What to reuse, and what is truly new

Read `docs/kits.md` first: levels a, b and c are shared by every kit; levels d and e are not.

| Needed | Take from | Why |
|---|---|---|
| mesh, sheets, shade, collision, fires, plants, viewer | `kits/core/lite`, `kits/core/sheets` | shared by every kit |
| headframe, wheel, ropes, ladders, lashings | `kits/core/lite/hoist.py`, `craft.py`, `parts.py` | the methods |
| cut rock and the hollow | "Rocks and cliffs" of `docs/kits.md` first. Where none looks right, `kits/core/lite/rock.py`, with a row of its own in the same push | the salt is a new rock: grey, bedded, faintly clear, with sharp cube-cornered breaks |
| root shapes | how `origin/build/teel-fen` makes root and `origin/build/highwater` makes a leaf's cut edge and hanging moss | the method; make new shapes |
| leaves, and plants from the earth | `kits/core/lite/leaves.py`, `docs/plant-kit.md` | held mangroves and reeds, as rows, stand at the hedge's two ends and on the lake shore, so that it passes into the country |
| weed, slime and wear at the waterline | `kits/core/lite/weather.py` | the roots and the hollow |
| how a dark room is measured and lit | `kits/core/lite/inside.py`, `docs/fire-kit.md` | the mine and the channel |
| boat, mats, hammocks, chests, buckets, barrows, rakes, pots, crates, lamps, ore veins, bones, shackles | held pieces, by their rows in `kits/core/furnish/table.json` | loose and household things are never modelled. Make a shackle only where it is grown into the bark |

**Truly new, with what was tried:** the pan with its crusted wall (no kit has shallow water on a tinted floor); the rock-salt set for the mine (Tsonac's cut rock is warm limestone); the boiling pans; the hedge's sections and its roots (single held trees leave light between them and cannot be waded through); the bark-grown shackle; the crab's track. If you find that you want another new piece, write in one line what you tried first.

## How to make it good

- Begin with the outline of each, black on white, from the road on the north, from the south and from the lake. Then the two together. A person should say "steps of coloured water" and "a wall of trees with a hole in it".
- Coldbrine's danger is that it looks like a tidy model. The walls sag, crust runs over them in tongues, no two pans have the same edge, and one wall is mended with timber.
- Marshgate's danger is that it looks like a box of leaves. Work from the roots up. Leave the outside ragged at the crown and the foot, and let the inside be a tunnel with ribs.
- The three great moments are: the first sight of the colours from the road; the light on the black pool under the ground; and the dim green tunnel inside the hedge. Spend there.

## Cost and rules

- **Looks come first.** The bar is the best of Skyrim's own places. Cost is brought down by Skyrim's own methods (`docs/cost.md`, `docs/skyrim-asset-methods.md`), never by making a thing plainer. Each place is a small place in `docs/cost.md`, The budget, and both are seen in one view: count them together. Sections of the hedge are used again and turned, and it needs a far model, as do the pans.
- **No long bakes.** A step takes seconds or a few minutes.
- **Doors.** Coldbrine: the hut, the pan-house, the bunk shed, the stair of the main shaft, the mouth of the older shaft, the crab's hole, and the walled gallery's own door inside. Each is made with its frame as one design, and has a slot in `interactions.json`; dark passages have no leaf. Marshgate has none.
- **Nothing Nordic. Nothing moves:** water, gates, wheel, bucket, boat and bar stand still. If you want a Hist, it is always the game's own model; these places have none.
- **Nothing about tallies, tolls, records, weighing or offices** in any shape, name or caption.
- Never write down in a caption or a carving why a wonder is so.
- Openings are a person high and wide enough to walk through: 2.2 by 1.1 metres at least. Nothing that a player must pass needs crouching, a ladder or a climb. No step over 0.4 metre on a way that people walk.
- What stands, stands on something: every piece is seated on real triangles, and nothing hovers.
- Place everything by finding the free space first from the real triangles and putting it there, never by choosing a pose and testing it.
- Never a game or mod file, converted or not. No picture from the game and no private name or detail in this repository: it is public.
- `kits/core` is used by every city. A fault you cure there is cured for all, in a small commit of its own; ask of each whether the others have it, and rewrite the step of the guide that led to it.

## Start

1. Branch `build/coldbrine-marshgate` from `origin/main`, or take it if it is there. It holds `cities/coldbrine/draft/heights.json`; if the file is missing, begin with the shapes and ask for it in the pull request. Open a pull request to `main` titled "Coldbrine and Marshgate: the pans and the hedge". Everything you say to us goes there.
2. Set up as `docs/handover.md` says, Prerequisites. Clone the public repository `jtattersall09403/skyrim-argonia` beside this one and link it at `work/project`. Change nothing there. The records are rows `mine-28-m65` and `outpost-29-m66` of `newworld/sources/research/places/eastcoast.json`, `newworld/sources/styles/place_designs.jsonl` and `newworld/sources/styles/place_checks.jsonl`.
3. Read `AGENTS.md`, `docs/studies.md`, `docs/owner-taste.md`, `docs/cost.md`, `docs/light-kit.md`, `docs/skyrim-asset-methods.md`, `docs/materials-and-methods.md`, `docs/kits.md`, `docs/furnish-while-building.md`, `docs/spaces-for-dressing.md`, `docs/rooms-for-furnishing.md`, `docs/handover.md`, `docs/when-to-stop.md`, then `cities/highwater` on `origin/build/highwater`: its `plan.py`, `scene.py` and `count.py` are the pattern to follow.

## The order, with a per cent for each

Keep `cities/coldbrine/progress/WORKLOG.md` for both places: one row for each item, the per cent it stands at against 90, what is missing in a few words and the commit. Update it in the commit that does the work. Push often.

1. The key studies, inside the fixed budget, and both outlines on the real ground.
2. The one layout, the road and the spots: exported first, so that the main quest can be built on them while you go on.
3. The hedge, its gap, bridge and house.
4. The pans.
5. The yard: pan-house, headframe, hut, shed, hollow, cook fire.
6. The mine, furnished as you build.
7. Every outdoor space furnished and dressed as you build it: heaps and working spots, never an even scatter.
8. Handover for each place: the files `docs/light-kit.md` lists, written to its `draft`, with `handover.md`. One clean picture of every district, outwork, outlying building and room, without stand-in trees, each read cold by a reader subagent of your own that is told nothing, and what it finds basic or broken is cured. `python tools/handover.py check coldbrine` and `check marshgate` pass. You wait for nobody's verdict.
