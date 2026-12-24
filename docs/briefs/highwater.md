# Brief: the kit for Highwater, the water lilies left in the air

You are Claude Opus 5.6 at medium effort, in a cloud session on the public repository `jtattersall09403/codex-city-kit-builder`. You own Highwater's models, outside and inside, until the list below is at 90 per cent. You need no game file, and none may ever enter this repository. Decide from this brief and the files; ask nobody and wait for nobody. Every choice of your own goes in your work log with its reason.

## What this is

We are making a game world on Skyrim Special Edition: the whole of Black Marsh, the marsh country of the Argonians. Highwater is the first place on the first road. The player has just been set free from a slave barge, 380 metres to the south-west, at level 1, with nothing. This is the first strange thing that he meets, and it has to tell him what kind of country he is in. It must be told from every other place by its outline alone, and be strange in the way Morrowind's places were strange: with its own logic, lived in, and never explained.

**The one odd thing.** The lake at Highwater drained away in one night, and its giant water lilies are still standing at the height where the water used to be.

**Why it is there.** The lilies grew as tall as the lake was deep. Their stalks had set as hard as horn, so when the water went down a hole twenty years ago the leaves stayed up. Three wardens of the lake live on them. To them the ground is still the bottom of the lake. (Argonians breathe under water: nothing here turns on holding a breath.)

**The outline.** From the road and the barge: a dead flat line drawn across the sky on thin bent legs. At its western end stands one ragged flower as big as a hut, glowing pink at night. A small boat with a mast sits on the line, as if on water. At the east the last leaf droops and trails a beard of moss. **The leaves are all at exactly one height.** That is the whole picture: the eye must put the water back.

## The leaves

Nine, each 15 to 18 metres across, round with one deep notch, green above, dark red below. The rim turns straight up, 0.9 to 1.1 metres high, and serves as the railing. Beneath, ribs as deep as roof beams run out from the stalk and branch, and sun comes red through the leaf between them: walking under one is like walking under the roof of a hall. Model that underside with as much care as anything in the kit, because every player sees it first. The deck of a leaf is at **6.4 metres over the water**. A stalk is 0.7 to 0.9 metre thick, bent as a stalk under water bends, horny and banded, and flares where it goes into the mud.

A first proposal, in metres on your ground file. Move them where the shapes ask for it, and keep the order:

| Leaf | Middle (x, y) | What it is |
|---|---|---|
| 1 | -50, -16 | the flower stands on it, and the wardens live there |
| 2 | -32, -8 | it has lost its footing: its northern rim lies on the grass, its southern rim leans against leaf 1's stalk side at deck height. The wardens' ramp. No steeper than 25 degrees where feet go, ribs across it for steps |
| 3 | -14, -4 | the boat. The player's |
| 4 | 10, 17 | its northern rim meets the top of the north bank (5.8 metres high at 10, 34). The rim is broken down here and you step across from the grass |
| 5 to 8 | 22, -2; 40, -12; 58, -16; 75, -10 | bare leaves with a rain pond, frogs' spawn, a drying line, an old net. Split planks with a rope from leaf to leaf |
| 9 | 91, 1 | its stalk is broken. It slopes down eastward to a rim about 1.6 metres over the end of the pool |

The pool below is what is left of the lake: a new moon 160 metres long, 1 to 2 metres deep, its middle at (15, -35), its ends at (-60, -7) and (98, 5). The ground is true. Change it nowhere but at the stalks' feet and the hole.

## What the player gets from each part

| Part | What it is | What it is for |
|---|---|---|
| The flower | a dried water lily, 9 metres across and 7 high, petals like old paper, pale and ribbed, half closed. **A room open between two petals, no door.** A lamp inside, so that the whole flower glows pink at night and is seen from the barge | the wardens' home: three sleeping mats, a chest, a low table, clothes on the stamens. The landmark that brings the player here |
| Leaf 1 outside the flower | the eel smoke rack, a cook fire on a stone in a clay tray with one hanging pot, the edge where Nur-daro sits with a long line | the warm meal and the fishing |
| The boat | a held boat moored by its rope to a knot of the leaf, dry, with a tilt over the stern | the player's first home: a bunk, a chest and a lantern. A find for a person who owned nothing an hour ago |
| Leaves 4 to 8 | the walk above the lake that is not there | views, frogs, and the archer's place: leaf 8 looks straight down on the pool's end |
| Leaf 9 and its moss | the broken leaf with a curtain of grey moss along its low rim, 1 to 2.5 metres long, thick as fur. The moss is warm to the hand | the main quest: the player comes for one hank of it |
| The pool's end | shallows with a few white bones and a grassy bank to the north | two young crocodiles and two mudcrabs. **Three ways past them:** fight on the grass; shoot down from leaf 8; or walk softly down the sloping leaf and pick the moss over their backs. All three must work |
| The hole | in the foot of the north bank under leaf 4, about (14, 26): a smooth stone throat wound like a snail shell, 3 metres wide | the way to the lake |

**Where the lake went** is an inside of its own, and the great surprise. The throat winds down one and a half turns to a stone beach in a cavern about 70 by 45 metres and 16 high. **The lake lies there, black and quite calm.** The stalks of the nine lilies come down through the roof and go on into the water in the same curve as above. Young leaves are floating, 1 to 4 metres across, some flat and some still rolled and red, faintly lit from beneath. **A house is afloat among them with a lamp in its window**: a small reed and timber house on a raft of logs, moored to a stalk, which went down with the lake. An old woman lives in it: one room open to a porch, with a bed, a stove, a shelf and a fishing rail. She will not come up. The way to it is a short swim of about 20 metres, or a line of leaves that hold a person's weight for a clever eye; build both. On the bottom, 4 metres down: an anchor, a cradle, a strongbox and a scatter of clay floats, with room for two small fish of prey. Above the beach a basket hangs down out of the dark on a line: the daughter lets it down each evening.

## What the quests need

Every one of these must stand when you hand over. Write each as a row of `cities/highwater/draft/spots.json` with this id.

| Spot | Where | For |
|---|---|---|
| `arrive.road` | (-42, 15) or near, on the road's side, where flower, boat and the line of leaves are seen together | the player's arrival |
| `road.clear` | the ground from (-60, 40) to (-42, 15) and the road's side of the north bank | nothing of yours stands on the road |
| `thing.mn02.sithis-beard` | one hank of the moss, apart from the rest, at the low rim of leaf 9 | main quest 2. Within reach of a hand from the leaf, and of a hand from the shallows |
| `npc.mn02.crocodile-1` | in the shallows under the low rim, 0.8 metre of water | main quest 2; it faces away from the rim |
| `npc.mn02.crocodile-2` | in the shallows further out, facing east | main quest 2 |
| `npc.mn02.mudcrab-1`, `npc.mn02.mudcrab-2` | the grass at the pool's north-east bank | main quest 2 |
| `bow.leaf8` | leaf 8's eastern rim, with a clear line to all four | the archer's way |
| `home.bed`, `home.chest`, `home.lantern` | in the boat | the player's home |
| `basket` | in the cavern over the beach, and its line at the mouth of the hole | a thing that a sharp player works out |
| `strongbox`, `fish.a`, `fish.b` | the cavern's floor under the water | the find below |

The beasts at leaf 9 stay 100 metres and more from the flower and the boat: nothing that attacks may be near a place where people live. The proposal above gives 141 and 105.

## Beds and working places

| Who | Sleeps | Works |
|---|---|---|
| Zee-nassa, who leads | in the flower | a watch place on leaf 1 with a view of the road; the basket's line by the hole's mouth at dusk |
| Nur-daro | in the flower | the southern rim of leaf 1, sitting with his feet over, a long line down to the pool |
| Dee-kai | in the flower | the ground: a gutting stone at the foot of leaf 2, and the way to the pool's far end with the leavings |
| Sinks-Slowly, the old woman | the floating house below | her porch, with a rail and a line |

There is a small shrine at the foot of leaf 2: a cut shoot of a Hist bound to a post, held, not made.

## What a hand-over carries

One clean picture of every district, outwork, outlying building and room, without stand-in trees, each read by a reader subagent of your own that is told nothing (`docs/handover.md`), and what it finds basic or broken is cured. `python tools/handover.py check highwater` passes. You wait for nobody's verdict: hand over and take your next item.

## What to reuse, and what is truly new

Rocks and cliffs: look in "Rocks and cliffs" of [every kit](../kits.md) first. Where a kit there looks right for this country, use it. Where none does, you may make one: sculpt it with `kits/core/lite/rock.py`, by Skyrim's methods, and give it its own row (kind `rocks`, with a picture, the pieces, the measured cost and how to take it) in the same push.

Read `docs/kits.md` first: levels a, b and c are shared by every kit; levels d and e are not.

| Needed | Take from | Why |
|---|---|---|
| mesh, sheets, shade, collision, fires, plants, viewer | `kits/core/lite`, `kits/core/sheets` | shared by every kit |
| leaf sheet, veins, light through a leaf | `kits/core/lite/leaves.py` and its recipes | the method for leaf colour and the cut edge; a lily leaf is a solid shell, not a card |
| planks, ropes, lashings, the smoke rack, the raft and frame of the floating house | `kits/core/lite/craft.py`, `parts.py`, `hoist.py` | methods; make plain Argonian work: round poles, cord, reed, no carving |
| weed, slime and stone worn by water | `kits/core/lite/weather.py`, and what `origin/build/wreck` did for things long under water | the cavern and the stalks' feet |
| water-worn stone and the cave's walls | the stone recipes, `kits/core/lite/inside.py` for how a dark room is measured | nothing from a city's masonry: this is natural rock |
| moss | the hanging grey moss that the game holds, for the one hank that is picked and for loose tufts; the curtain is made by the method of `docs/plant-kit.md` for hanging plants | the picked piece must be the game's own |
| boat, mats, chests, pots, crates, nets, lanterns, fish, frogs, bones, stove | held pieces, by their rows in `kits/core/furnish/table.json` | loose and household things are never modelled |

**Truly new, with what was tried:** the giant leaf in three sizes, its stalk in four bends, the leaning leaf and the broken one (no kit or held piece has a leaf that a person can walk on; the largest held pad is a pond plant); the dried flower with its room (held flowers are the size of a hand); the rolled young leaf; the snail-wound throat (the held cave pieces are straight and square to a grid). If you find that you want another new piece, write in one line what you tried first.

## How to make it good

- **Flat, flat, flat.** One height for every whole leaf, to the hand. The eye reads a lake's surface from it.
- Draw the outline first, black on white, from the barge's side (south-west), the road and the south. A person should say "lilies" and then "but where is the water?"
- Each leaf has its own damage, pond, tint and tear. No two stalks bend alike.
- Under the leaves it is red, dim and dappled; on top it is bright. Make the step from one to the other felt.
- Below, hold back. Black water, a few stalks, one lamp. The house should be seen from the foot of the throat, small and far, before anything else is.

## Cost and rules

- **Looks come first.** The bar is the best of Skyrim's own places. Cost is brought down by Skyrim's own methods (`docs/cost.md`, `docs/skyrim-asset-methods.md`), never by making a thing plainer. Hold the outside under 90,000 triangles, 200 draws and 6 sheets of its own, the flower and the floating house under 6,000 triangles each and the cavern under 12,000. Give the row of leaves with its flower one far model: it is a landmark. **Raised since this brief was first written:** the outside may take up to 250,000 triangles and 12 sheets of its own, and each of its great things up to 40,000 (`docs/cost.md`, The budget). Spend it on form and material.
- **No long bakes.** A step takes seconds or a few minutes.
- **Doors.** One only: the way from the hole into the cavern, at the end of the throat, with its partner inside. It is a dark passage and has no leaf. The flower, the boat and the floating house are open.
- **Nothing Nordic. Nothing moves:** water, leaves, boat, basket and house stand still. Frogs, smoke and the lamp's flame are the game's own. Every Hist is the game's own model, held, never made.
- **Nothing is changed by a player's act** unless this brief says which piece is switched.
- **Nothing about tallies, tolls, records, weighing or offices** in any shape, name or caption, and nothing with the word weir.
- Never write down in a caption or a carving why a wonder is so. Its people take it for granted.
- Flames are the game's own (`docs/fire-kit.md`). Plants from earth are rows (`docs/plant-kit.md`).
- Openings are a person high and wide enough to walk through: 2.2 by 1.1 metres at least. Nothing a player must pass needs crouching, a ladder or a climb. No step over 0.4 metre on a way that people walk.
- What stands, stands on something: every piece is seated on real triangles, and nothing hovers. A stem is made at its true length and is never stretched to reach the ground.
- Place everything by finding the free space first from the real triangles and putting it there, never by choosing a pose and testing it.
- Never a game or mod file, converted or not. No picture from the game and no private name or detail in this repository: it is public.
- `kits/core` is used by every city. A fault you cure there is cured for all, in a small commit of its own; ask of each whether the others have it, and rewrite the step of the guide that led to it.

## Start

1. `git switch build/highwater` and pull; merge `origin/main` into it. The branch holds one file for you, `cities/highwater/draft/heights.json`: the real ground, 1 metre apart, from x -120 to 130 and y -80 to 80. If the branch is not there, make it from `origin/main`, begin with the shapes, and ask for the file in the pull request. Open a pull request to `main` titled "Highwater: the lilies in the air". Everything you say to us goes there.
2. Set up as `docs/handover.md` says, Prerequisites. Clone the public repository `jtattersall09403/skyrim-argonia` beside this one and link it at `work/project`. Change nothing there. This place's record is row `outpost-m11-m63` of `newworld/sources/research/places/northwest.json` and of `newworld/sources/styles/place_designs.jsonl`.
3. Read `AGENTS.md`, `docs/light-kit.md`, `docs/skyrim-asset-methods.md`, `docs/kits.md`, `docs/furnish-while-building.md`, `docs/spaces-for-dressing.md`, `docs/rooms-for-furnishing.md`, `docs/when-to-stop.md`, then `cities/ysan` on `origin/build/ysan`: another tiny place with one large wonder, built this way. Its `plan.py`, `scene.py` and `count.py` are the pattern to follow.
4. Python needs `mapbox_earcut`, `scipy` and `embreex`.

Kit metres become world units by x * 70 - 112000 (east) and y * 70 + 166185 (north); height * 70, water at 0. Keep this frame and the names of the draft files: our side takes them in as they stand.

## The order, with a per cent for each

Keep `cities/highwater/progress/WORKLOG.md`: one row for each item, the per cent it stands at against 90, what is missing in a few words and the commit; the count at 90 or over at the top. Update it in the commit that does the work. Push often.

1. The outline as plain masses on the real ground, black on white from three sides, beside Ysan's, Gideon's, Thorn's and Tsonac's.
2. Leaves 8 and 9 with the moss, the pool's end and its spots: exported first, so that the main quest can be set on them while you go on.
3. The other leaves, the planks, the ramp and the step from the bank, walked from end to end.
4. The flower and its room.
5. The boat and the player's home.
6. The hole, the cavern and the floating house, furnished as you build.
7. Every outdoor space furnished and dressed as you build it: a record for each in the room's form with `world`, `people`, `furnish.json` and `solids.json` (Ysan's `yards.py` shows how). How full: heaps and working spots, never an even scatter.
8. Handover: the files `docs/light-kit.md` lists, written to `cities/highwater/draft`, with `handover.md`: the commit, the commands, the counts, the cost and what is left.

**When to stop.** `docs/when-to-stop.md`: one sitting by a reader who has had no brief, once the whole stands. Cure what is plainly broken, what stops a player, what breaks a rule here and what does not read as what it is. Write the rest under "left at 90" and hand over.
