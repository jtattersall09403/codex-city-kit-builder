# Brief: the kit for Ysan, the landing where a stone giant is being put back together

You are Claude Opus 5.6 at medium effort, in a cloud session on the public repository `jtattersall09403/codex-city-kit-builder`. You own Ysan's models, outside and inside, until the list below is at 90 per cent. You need no game file, and none may ever enter this repository. Decide from this brief and the files; ask nobody and wait for nobody. Every choice of your own goes in your work log with its reason.

## What this is

We are making a game world on Skyrim Special Edition: the whole of Black Marsh, the marsh country of the Argonians. Ysan is a tiny landing on its east coast, on a sand spit in a wide bight, a short walk south of the city of Thorn. Seven people live there. The main quest passes through it: the player comes down the road, walks out along its jetty, talks to a diver and swims out to a wreck. It must be a find in its own right, told from every other place by its outline alone, and strange in the way Morrowind's places were strange: made from what this people has, with its own logic, and never explained to the player.

**The one odd thing.** The people of Ysan are putting a stone giant back together on the beach, and its head is still waiting beside the jetty with a house in it.

**Why it is there.** Before the Argonians stopped building in stone, a colossal seated figure stood over a stepped temple (a xanmeer). Both went under the bight. The Stone-Sleepers, the one people who never stopped building in stone, dive for the blocks and bring them up. They sort them by size along the shore, burn lime to set them, and build the figure again. They say that it asked to sit up. To them it is ordinary work, and nobody at Ysan will tell a stranger that it is odd.

**The outline.** From the road, the sea and the island opposite there are two masses with a wide gap between them. One is a seated stone Argonian about 22 metres high, with its knees up, its back straight and **no head**. The other is its head, 9 metres high, resting on its chin on the shore beside the jetty and looking out to sea with one eye missing. Beside them stand the smoke of a lime kiln, a tall timber hoist and square piles of cut blocks. A dead straight pale jetty runs out past the head's chin. As it was built, the giant stands 24 metres high and faces east over the water: from the road you see its back, and from the jetty its knees and belly. The head faces north-east over the water, turned half away from the road and the jetty, so that from both you see its snout and its open jaw from the side.

## What the player gets from each part

| Part | What it is | What it is for |
|---|---|---|
| The figure | knees, lap, trunk, shoulders and one hand set; the other arm is a stump with bare block ends; scaffold and ramps on the unfinished side | climbed by a stair of block courses, over the knee, along the arm, to the open neck: the view over the bight, and a hidden shelf for a small find |
| The hand | the open palm lies on the ground, wide enough for a deck of 6.7 by 6.8 metres, fingers half curled | the stone-seller's tent and shop stand in it |
| The lap | a flat place 5 metres up, out of the wind | the mason's tent and a lookout |
| The seat | under the figure at the back, a square shaft with a stone lid | the dry way out of the drowned hall; its lid opens from below only |
| The head | a carved Argonian head lying on its chin; the mouth is open | **a room you walk into through the mouth**, no door. The divers' home: two sleeping mats, their finds, a table and seats, and a hanging lamp whose light shows through the one open eye at night |
| The other eye socket | empty, big enough to crawl through from the hall | a way out over the brow, and the seat of the missing eye |
| The piles | five or six square piles, each of one size of block, 3 to 9 metres high, in lanes along the shore | cover, short climbs, the lanes people live in |
| The lime kiln | a fat round kiln with a fire mouth and smoke | the landmark by night; the lime-burner's work |
| The loading shed | a reed roof on six posts, open on every side, by the kiln | a mat, a chest and two lanterns: a quest of the band that frees held workers meets its keeper here |
| The hoist | the tallest timber thing at Ysan, a leaning pair of legs with a rope and a slung block, standing still | how it is all done; part of the outline |
| The jetty | dry-stone, pale, dead straight, about 38 metres long, 5 wide, deck 1.25 above the water, with water steps | the main quest's walk. It is the old temple's causeway, which is why it is so straight |
| The hollow | a low cave in the jetty's south side just over the water, about 1.7 metres wide | smugglers' locked chest, found from a boat or by swimming |
| The last arch | an old arch in the jetty's side at its outer end, older and darker than the stone round it, with water to the waist inside it and **a door** at its back | the way into the drowned hall |

**The drowned hall** is an inside of its own (the surprise under a small place): the temple the giant sat on. Three rooms, a different kind of space from all that shows above.
1. A flooded stair and passage behind the door, partly swum in the dark, 12 to 15 metres long. A swimmer with no gift of breathing water must do it easily on one breath: 12 metres under water at most, or an air pocket half way.
2. The sleepers' hall, flooded to the waist: two rows of seated stone figures, each a small copy of the giant, all looking at an empty block. Tide-worn, with a wash of green light from one shaft. Over three of its doorways lie **fresh-carved lintels, pale and sharp among the dark old stone, set exactly in their old places**. They are a load that vanished between the quarry and the jetty this spring. Nobody knows who set them there. Never explain it in any caption or carving.
3. A dry upper chamber up a short stair, with trapped air: the block on which the giant's other eye lies, and the foot of the shaft that climbs to the giant's seat. The eye is an item of ours. Leave its place empty and write the spot.
The danger here is ours to place: write one spot in the flooded hall for a beast of the water, and one on the dry chamber's floor.

## What the quests need

Every one of these must stand when you hand over. Write each as a row of `cities/ysan/draft/spots.json` with this id.

| Spot | Where | For |
|---|---|---|
| `arrive.road` | on the road from the north-west, where the giant is first seen whole | the player's arrival |
| `arrive.jetty` | the jetty's shore end, clear for 2 metres round | main quest 7, the arrival on the jetty |
| `jetty.end` | the outer end of the jetty, clear for 2 metres round | main quest 7's marker |
| `diver.cords` | by the rail, beside the cords, facing the shore | main quest 7: the diver Tsatva-Ru, who stands here day and night while the quest runs. Room for one to stand and one to sit |
| `cords` | a rail 3.5 metres long on the south side of the jetty's end, hung with knotted cords for sailors lost at sea | named in her lines: it must be plain to see what they are |
| `buyer.jetty` | half way along the jetty, by the water steps | a pirate quest: a buyer takes a cargo |
| `keeper.shed`, `keeper.mat`, `keeper.chest` | under the shed | the freed workers' quest: the keeper Oleeta tells the player a signal |
| `berth.a`, `berth.b` | flat jetty side with a mooring post, 7 metres of clear water each | the boats for Thorn |

- The words of the main quest that must stay true: "a pale stone jetty below a smoking lime kiln, with blocks stacked by size along the shore". The kiln stands above the jetty's root, and both are seen together from the road.
- From the jetty's end the player sees a low green island 139 to 218 metres due east. Leave everything on that side open: no pile, boat or mole between.
- All nineteen quests of the main story were searched to the last. Only the seventh comes to Ysan, so nothing later asks more of it than this.
- A swimmer must be able to climb out at the water steps and on the spit's shore.

## Beds and working places

Seven people, each with a place to sleep and a place to work. Leave the room for each and write the spot; the bedding and goods are held pieces.

| Who | Sleeps | Works |
|---|---|---|
| the stone-seller | the tent in the hand | her deck in front of it |
| the mason, her husband | the tent in the lap | his bench at the foot of the unfinished arm |
| the lime-burner, with a spare bed any traveller may use | a tent between the piles by the kiln | the kiln's mouth |
| Tsatva-Ru the diver, and a boatman | the hall in the head | the jetty's end; the water steps |
| a second boatman, who looks after the goods | the mat under the shed | the shed |
| the buyer from Thorn, a Dunmer who wants to buy the head and has been refused | a tent apart, in the lane furthest from the head | a table before the tent |

A cook fire with a bar for one hanging pot and room for four to sit stands in the open ground between hand, kiln and head: the middle of the place, seen from the road.

## What a hand-over carries

One clean picture of every district, outwork, outlying building and room, without stand-in trees, each read by a reader subagent of your own that is told nothing (`docs/handover.md`), and what it finds basic or broken is cured. `python tools/handover.py check ysan` passes. You wait for nobody's verdict: hand over and take your next item.

## What to reuse, and what is truly new

Rocks and cliffs: look in "Rocks and cliffs" of [every kit](../kits.md) first. Where a kit there looks right for this country, use it. Where none does, you may make one: sculpt it with `kits/core/lite/rock.py`, by Skyrim's methods, and give it its own row (kind `rocks`, with a picture, the pieces, the measured cost and how to take it) in the same push.

Read `docs/kits.md` first: levels a, b and c are shared by every kit; levels d and e are not. Ysan is of the xanmeer stone family (its people are the Stone-Sleepers of Tsonac), so its stone, cut and carving are cousins of Tsonac's, older and sea-worn. It must not look like Tsonac: no terraces, no stepped pyramid above ground, no painted bands.

**Start from what stands.** Branch `build/ysan` already has these, each 84 to 4,004 triangles:

| Piece there | Use |
|---|---|
| `stock.py`, `sheet.py` (its own pale limestone sheet, reed and rope settings) | as it is; add a sea-worn, weeded variant for stone that has been under water |
| `works.py`: jetty in four lengths with the hollow, water steps, hoist, and the end with its cords, bench and lantern | as it is, plus the last arch and its door |
| `works.py`: kiln, shed, lime heap, platform for a tent, cook hearth, mason's bench, loose blocks | as they are |
| `stacks.py`: square piles of one size of block, a pile with a stair | fewer and lower (3 to 9 metres), so that nothing but the giant is tall |
| `yards.py`: each tent and yard furnished by relation, with the free space proved | the pattern for the new positions |
| `plan.py`: the pieces on the measured ground, in metres from the place's pin | the list to change. `draft/heights.json` is the real ground, 1 metre apart: the land and sea bed on it are true. The sea bed is 3 metres down at the middle of the jetty and 4 at its end |

**From the held kits:**

| Needed | Take from | Why |
|---|---|---|
| mesh, sheets, shade, collision, fires, plants, viewer | `kits/core/lite`, `kits/core/sheets` | shared by every kit |
| hoist, ropes, scaffold poles, ladders, lashings | `kits/core/lite` (`hoist.py`, `craft.py`, `parts.py`) | the method; Tsonac's own cranes stay Tsonac's |
| carved scale and face work | the way Tsonac's carved faces are made (`origin/build/tsonac-exterior`), and `origin/kits/thorn-faces` for how a large face is shaped and lit | the same people's carving; make new faces, never copy one |
| the drowned hall's walls, stair, vault and light shaft | Tsonac's inside, `origin/build/tsonac-interior` | the same temple builders. Family parts (level d) may be used with Ysan's own sheet; Tsonac's own pieces (level e) may not |
| weed, silt, barnacles and wear under water | `kits/core/lite/weather.py`, and what `origin/build/wreck` made for the wreck in this same bight | already right for these waters |
| tents, mats, chests, tables, pots, crates, nets, lanterns, fish racks, boats | held pieces, by their rows in `kits/core/furnish/table.json` | loose and household things are never modelled. The tent is a held woven reed tent; its deck is 6.7 by 6.8 metres |
| Gideon, Calvian and the other ruins' work | nothing but the shared code | Imperial brick is another people's building |
| Thorn | the shared code, and the face method above | painted timber and gilt are another people's building |

**Truly new, with what was tried:**

| New piece | Tried first |
|---|---|
| The seated figure, in block courses (knees, lap, trunk, shoulders, arm, hand, neck) | no kit here has a figure of this size, or one that is unfinished and can be climbed |
| The head, with its room and open mouth | the carved faces of Tsonac are ornaments on a wall, with no inside |
| The scaffold and ramps on the unfinished side | the shared poles and lashings give the parts; the shape follows the figure |
| Two or three small seated figures, set twelve times, and the empty block in the drowned hall | nothing in Tsonac's rooms is a copy of this giant |
| The last arch with its stone door | Tsonac's doors are dry and painted. This one is a plain dark slab with a worn face, made with its arch as one design |

If you find that you want another new piece, write in one line what you tried first.

## How to make the giant good

- **It is built, not sculpted.** Draw the figure as a few large plain masses first and judge the outline, black on white, from the road, the jetty's end and the sea. Then cut those masses into courses 0.9 to 1.4 metres high whose blocks are the sizes that lie in the piles. The carving (scale rows, claws, collar, the folds of the lap) runs across the block joints.
- Where the work is unfinished it ends in toothed courses, with the next blocks on the ramp.
- Old parts from the sea are dark, pitted and weeded to a height; new-cut mending blocks are pale and sharp. From far off a player can see which stones came back.
- The head is a proper face: a long jaw, a brow, spines broken short, one round eye still in its socket. A stranger must say "a lizard's head" at once.
- Lap, arm and neck are walked and climbed: solid, no edge where a player sticks, no step over 0.4 metre on the way up.

## Cost and rules

- **Looks come first.** The bar is the best of Skyrim's own places. Cost is brought down by Skyrim's own methods (`docs/cost.md`, `docs/skyrim-asset-methods.md`), never by making a thing plainer. Hold the outside under 120,000 triangles, 250 draws and 6 sheets of its own, the room in the head under 6,000 triangles, and each drowned room under 7,000. Give the figure and the head a far model. **Raised since this brief was first written:** the outside may take up to 250,000 triangles and 12 sheets of its own, and each of its great things up to 40,000 (`docs/cost.md`, The budget). Spend it on form and material.
- **No long bakes.** A step takes seconds or a few minutes.
- **Doors.** Two only: the slab in the last arch, and the lid of the shaft in the giant's seat, each with its partner inside. Each is made with its frame as one design, and has a slot in `interactions.json`. The head, the tents and the shed are open and have none. No door lies on the sea bed.
- **Nothing Nordic. Nothing moves:** hoist, boats, water and blocks stand still. If you want a Hist, it is always the game's own model; Ysan has none.
- **Nothing about tallies, tolls, records, weighing or offices** in any shape, name or caption. The branch still calls one pile `Tally`: rename it.
- Never write that the giant was woken: it is being put back together. What its people believe is theirs to tell.
- Flames are the game's own (`docs/fire-kit.md`). Plants from earth are rows (`docs/plant-kit.md`).
- Place everything by finding the free space first from the real triangles and putting it there, never by choosing a pose and testing it.
- Never a game or mod file, converted or not. No picture from the game and no private name or detail in this repository: it is public.
- `kits/core` is used by every city. A fault you cure there is cured for all, in a small commit of its own; ask of each whether the others have it, and rewrite the step of the guide that led to it.

## Start

1. `git switch build/ysan` and pull; merge `origin/main` into it. Open a pull request to `main` titled "Ysan: the giant on the shore". Everything you say to us goes there.
2. Set up as `docs/handover.md` says, Prerequisites. Clone the public repository `jtattersall09403/skyrim-argonia` beside this one and link it at `work/project`. Change nothing there.
3. Read `AGENTS.md`, `docs/light-kit.md`, `docs/skyrim-asset-methods.md`, `docs/kits.md`, `docs/furnish-while-building.md`, `docs/spaces-for-dressing.md`, `docs/rooms-for-furnishing.md`, `docs/when-to-stop.md`, then `cities/ysan`.
4. Python needs `mapbox_earcut`, `scipy` and `embreex`. `python cities/ysan/count.py` builds each piece and prints its triangles; `python cities/ysan/build.py` writes the models.

Kit metres become world units by x * 70 + 224378.9 (east) and y * 70 + 134717.4 (north); height * 70, water at 0. Keep this frame and the names of the draft files: our side takes them in as they stand.

## The order, with a per cent for each

Keep `cities/ysan/progress/WORKLOG.md`: one row for each item, the per cent it stands at against 90, what is missing in a few words and the commit; the count at 90 or over at the top. Update it in the commit that does the work. Push often.

1. The outline: figure, head, kiln, hoist and piles as plain masses on the real ground, black on white from four sides, set beside the outlines of Gideon, Thorn and Tsonac.
2. The jetty, its spots and the shore: exported first, so that the main quest can be built on them while you go on.
3. The figure.
4. The head and its room.
5. Piles, kiln, shed, hoist, scaffold and cook fire, placed again round the giant.
6. The drowned hall, three rooms, furnished as you build.
7. Every outdoor space furnished and dressed as you build it: a record for each in the room's form with `world`, `people`, `furnish.json` and `solids.json` (`yards.py` shows how; `turn` in `room.json` is 0). How full: heaps and working spots, never an even scatter.
8. Handover: the files `docs/light-kit.md` lists, written to `cities/ysan/draft`, with `handover.md`: the commit, the commands, the counts, the cost and what is left.

**When to stop.** `docs/when-to-stop.md`: one sitting by a reader who has had no brief, once the whole stands. Cure what is plainly broken, what stops a player, what breaks a rule here and what does not read as what it is. Write the rest under "left at 90" and hand over.
