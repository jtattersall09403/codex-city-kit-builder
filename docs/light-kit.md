# The light kit: one export, one set of sheets, one intake

For every city built after Gideon, outside and inside. Owner of this page: the kits lane.

## Use, extend or make new

No kit is made for one place alone. The owner, 1 January 2027: "kits should never be developed exclusively for one place. They can sometimes be primarily for one place, like for one of the major cities, but they should also always be reusable and recombinable ... you can create an almost infinite number of combinations from even a moderate number of kit pieces".

Asked to build a place, settle this first. With skyrim-argonia beside you, `python3 -m tools.newworld.which_kit <place>` there answers most of it: the kits the place's design asks for, whether each exists and on which branch, what it gives and what this place asks of it. A kit still being made reads "planned" on main and is whole on its branch.

**Look at the kit's score first**: `python tools/register.py scores <kit>` (`which_kit` prints it too), or [the table](kits.md#how-good-each-kit-is). It is the latest reading of every scene and room against its study, out of 100, and lists what is short, poorest first. The owner, 1 January 2027: "If they're using a kit that scores less than 95, their job is to bring it up to 95 as well as use it (or extend it) to build whatever place they're building."
- **At the bar** (every scene and room passed at 95): use it. What passed is not gone over again.
- **Under 95**: bringing the whole kit to 95 is part of your work on the place. Start with the parts your place uses, then the rest of the list, by [Hold your render against it](studies.md). Cure the kit's own parts, never a copy for your place. A place already in the game stays as it is: the cured parts are for what is built from now on.
- **Never scored**: read it first. The reading is its first score.

The score writes itself: `tools/closeup.py keep` puts it into the kit's row of the register, and the hand-over check and the tests of main refuse a row that does not say its latest reading. Push the branch after each reading, so that the next agent sees it. A new kit needs its show's folder in `folders` of its row for that.

1. **Use**: the part is there, or comes from it by other sizes, colours, people, wear or seed. Most of a new place is this: known parts in a combination nobody has made. Look in the place's kits, then in what other kits lend ([every kit](kits.md)), then in the shared library.
2. **Extend**: the kit is of the right people, material or way of building, and lacks a part. Add the part to that kit, on its own branch while a lane works there. Never start a second kit beside it.
3. **Make new**: no kit has that people, material or way of building. Give it a row, and read every place that could want it before the first part.

**Whatever you add, ask what its general case is** before you model it: which other places have, or should have, something of this shape, this stuff or these people? Make the part that serves them all, and get this place's version by its arguments. So: sizes, colours, wear and seed are arguments; ends meet on the kit's snap rule; a building is put together from parts and is never one model; nothing of the place's name or story is in a part. Then show it: put the part to use in two unlike combinations, and say in `USE.md` and in the row's `lends` who else can use it. What makes the place itself (its plan, its landmark, its outline, its emblems) is the combination, and is never copied whole.

## Starting a kit
1. Find its row: `python tools/register.py show <kit>`, or [every kit](kits.md). No row: add one to `kits/register.json` (its look in one line, its family, its branch, its folders, the places it builds) and push that first, so nobody starts the same kit twice.
2. Take what each level gives. **a. Code**: all of `kits/core/lite`; a second mesh, model writer, packer, shade or viewer fails the check. **b. Solved materials**: [the library's call](solved-materials.md) for every surface it holds, before anything of your own, over a painter from `kits/core/sheets` for each material, with your own settings. **c. Methods**: joinery, gear, roofs, openings, rooms and weather. **d. Family**: the `parts` of a family your row lists. [Materials and methods](materials-and-methods.md) says which file does what.
3. Write in `own` what gives its first place its outline and character: the finished landmark, the plan, the emblems. No other place copies those whole. Write in `lends` what the rest of it can build elsewhere and for whom, and list in `parts` the files that others may call. Taking another kit's part is right when its maker lists it there; where it is useful and not listed, make it general and list it.
4. Use held pieces for what is held: every Hist tree, any other piece that already looks right, and nearly every loose thing a player can take. Whatever looks as if one could take it, one can: a held item, or now and then a new one ([the rule](identities/README.md#what-a-player-can-take)).
5. Rocks and cliffs: look in "Rocks and cliffs" of [every kit](kits.md) first. Where a kit there looks right for this country, use it. Where none does, you may make one: sculpt it with `kits/core/lite/rock.py`, by Skyrim's methods, and give it its own row (kind `rocks`, with a picture, the pieces, the measured cost and how to take it) in the same push.
6. Before each push: `python tools/register.py check <kit> --here` (seconds). It fails while a solved material is laid by hand (`tools/solved.py`) or a built space stands bare (`tools/furnished.py`), and the export writes nothing until both are cured. When a piece is exported, write its measured cost and `state` in the row.
7. `python tools/register.py uptake <kit>` lists what you still make yourself that a shared recipe does. When you make something that another city will want, put it in `kits/core` on main and say so in `lessons.md`.

## The order of work

1. **The plan and the outline, then each building finished in turn.** First the layout on the ground and the outline against the sky from its three main ways in, beside every other city at one scale, as plain massing in an outline drawing. If a stranger cannot tell them apart, change the plan now. Share out the view's triangles over the buildings on it ([cost](cost.md), "Before the first model") and write each one's figure in `order.json`: it is modelled to that figure the first time. Massing is a drawing: it is never exported and never shown as the place. Write `order.json` (every space, in the order you build them) and `materials.json` (every sheet, with the library painter that makes it). Then build one building or space at a time, whole: its shell from the library's materials ([solved materials](solved-materials.md)), its doors, its rooms, its furniture, its dressing and its loose things. Then the next. Every door is reached on foot and the cost is measured as each one is added.
2. **Make the list by code.** For each material, how many square metres a walker sees and from how near; for each kind of part, its count, its nearest eye and its share of the street views. Work from the top.
3. **Then rounds over the finished whole.** What a round finds is a fault to mend, never a first version to bring up. Level 1 is the material, level 2 the part, level 3 the building and street. Each owns its faults, and none waits for another. Draw the same twelve stands; take the worst few faults that share a level; mend them at the lowest level that cures them everywhere; remake only what they touch; draw the stands again; measure the cost; commit. When one subject comes back three times, change the method, not the setting.
4. **Then one reader, once, and stop at 90 per cent.** When the rounds have cured what you can see yourself, one reader subagent of your own, with no brief, looks at every subject in its street, one time (`docs/handover.md`). [When a piece of work is finished](when-to-stop.md) says what is cured from that and what is only written down. A part alone on a bench is never evidence. **The reader is shown everything**: one clean picture from eye height of every district, outwork and outlying building (a fort across the water, a jetty, a mill, a gate house), and of every room, with no stand-in trees in it. `python tools/handover.py add` writes each picture into `draft/seen.json`, `read` what the reader said of its form and its materials, `cured` what was done; `python tools/handover.py check <city>` says what is in no picture, unread or uncured. A hand-over it does not pass is sent back: tests, doors and triangle counts do not show that a building looks basic.
5. **An inside belongs to its building.** A room is built and furnished with the shell it lies in, not afterwards. Where another session has the insides, it starts from the first building that stands, and works in the same order.
6. **Keep a round short.** No bake. Any step over about 3 minutes remembers its work, or is cut up, or goes. Never run the whole city to look at one street. Small change, one look, commit.

## 1. The one mesh and the one export
- The mesh is `kits/core/lite/mesh.py` (Thorn's). `kits/core/lean.py` stays valid where it is used, because the export takes plain data and not a class: `{material: (P [n,3,3] metres, UV [n,3,2], RGB [n,3,3] 0 to 1, N [n,3,3])}`, boxes `(centre, size, yaw)`, and convex hulls as point lists.
- The export is `kits/core/lite/nif.py`. **[thorn-interior] writes it and puts it on main in a small commit today**, before anything else uses it. **[tsonac-interior] leaves `targets/skyrim-se/writer.cpp` as it is** (it belongs to Gideon's chain) and uses this one.
- **One name, one model, and a name says what the thing is.** Of two models under one name the first wins without a word, and stands in the other's place: collect them in `whole.Pieces()`, whose `make(name, build)` refuses the second. The checks read names: `reed` or `fern` is a plant, `hide` a thing to take, `kiln` or `lamp` a fire, `rack`, `shelf` or `table` a place for goods. Choose another word for what is none of these (`DoorFlap`, `KilnCold`).
- **A build is whole, or its pictures are not looked at.** A model over its cost or a surface laid by hand stops the write, and the models of the time before stay. `nif.write` marks such a folder, stops a second build in it, and `tools/explore.py` refuses to draw it. A build can also stop before it writes: start your round script with `set -euo pipefail`, build, read the last line, then draw. Run `tools/solved.py check` before the build: nothing is written while it finds a fault. A painter stopped by a time limit writes nothing and says nothing: give it none, and look for the file. A build of everything empties `draft/Data` and `cost.json` first, or pieces no longer made stay in the export.
- It takes: the output path, that data, the texture folder (`Argonia\Tsonac`, `Argonia\Thorn`), a table of material to (sheet, gloss, specular strength, cutout, two-sided, glow). It writes a BSFadeNode with one BSTriShape a material, vertex colours (second flag word bit 0x20), tangents, at most 65,535 corners a shape, 70 units a metre.
- Collision is boxes and convex hulls under one list shape, static layer. No triangle collision: it needs Havok's own tree, which none of our writers can make. A vault or a battered wall is a few hulls. A form with ledges, splits or hollows (a rock, a carved figure) gets its hulls from `collide.follow_form`, which halves the finished form until none spans a gap; a round step gets a block for each side or two that is drawn. Never set a solid from the measures of the form before it was cut: `walked.py` finds the floor nobody can see. It leaves out drawn faces under 6 square centimetres, so a round floor or a pool is cut in rings of equal area, never in even steps of the radius, whose middle is all crumbs. Stairs are boxes a tread or a hull ramp.
- `lean.shade` (ray-cast corner shade into vertex colour) is the one shade step. [tsonac-exterior] moves it to `kits/core/lite/shade.py` on main when convenient.

**How dressed a street is.** `kits/core/lite/dressed.py` measures it as it was measured on Riften, Windhelm, Solitude, Whiterun and Markarth: from a grid of
eyes, the share of each look that is plants, set-down things and street fittings. A street has a middle look of at least .102 and at most .28 of its looks blank;
a yard, square or quay .058 and .33. Mark what is dressing as it is made, before it is joined to a wall. Measure first, draw the blank looks on the plan, then put
beds at the feet of bare walls with creepers rooted in them (between piers a bed takes nothing from the street), ferns inside a kerb, and cloth over a working front.
Pots and goods hardly move it. Dress round what stands there already, and walk the place again after. Tsonac's `ts_dressed.py` and `ts_green.py` are the worked example.

**One side.** Skyrim draws a face from its front alone, unless its look says `two`. The previews (`lite/show.py`, `kits/materials/finish.py`)
do the same, so a face turned about shows as a hole; a preview of your own must too (`Stage.front`). The one check, run on the whole
city before a hand-over, is `lite.faces.backs(triangles, eyes)`: every face whose back somebody at `eyes` can see. Set eyes on every
street and floor and all round the outside, in the fields too. It has to come back empty but for leaves, cloth and sheets made double.

A doorway stands on the foot of its wall, so it is a notch in the wall's outline and never a hole inside it: `parts.panel` cuts both.
Look down each stair well with a ray through the drawn shell: a vault or a floor closed over a flight is found by no other check.
What `faces.repair` leaves, `faces.mend` and `faces.seal` cure. Give all of them, as `skip`, the sheets with holes and the paintings laid on a wall, or the wall behind is turned about and goes black.
Before a hand-over `lite.leaves.hidden(p.pieces, p.refs, lambda r: r[0].startswith('Door'))` must be empty: it lists every leaf that is not
seen from the step in front of it, with what stands before it.

## 2. The sheets
- The painters and shared sheets live in `kits/core/sheets/` on main. [Materials and methods](materials-and-methods.md) says which one to use for each material and what each city sets for itself. A city paints its own timber, stone and plaster from them, with its own colour, working and age, so no two cities share a wall.
- A sheet that carries a city's character (its stone, plaster, carved trim, painted bands) lives in `cities/<city>/sheets/` and is shared by that city's outside and inside. The two sessions of one city never paint the same material twice: read the other's list first.
- Format: colour BC1 (BC3 only with a cutout), normal BC3 with green running down (measured on 271 of Skyrim's own normal maps: 242 down, 23 up; `lite/dds.py` turns a sheet painted the other way) and **specular strength** in alpha (not gloss: gloss is a number in the shader), all smaller copies present.
- Size: one 2048 pair (colour and normal) costs 8 MB, a 1024 pair 2 MB. 2048 only for walls, floors, roofs and the main trim, at 450 to 650 pixels a metre (one repeat every 3 to 4.5 m). Everything else 1024.
- Budget: **a city has at most 24 pairs outside, 16 of them at 2048, and 10 more for its rooms, 4 of them at 2048.** That is about 145 MB outside and 45 MB for the rooms, and leaves the dressing its share of the 540 MB Skyrim's heaviest city square uses.

## 3. Where a plan can break the budget
- One mesh a building is right, but each sheet on it is one draw: 9 shapes at most, 15 for a landmark. With 17 to 24 sheets in the city, choose each building's 9 before modelling it.
- A merged mesh stays under about 20 m, or it is drawn whole when any corner is in view. Curtain walls and paving are cut into runs.
- At 1 m a repeat, a 2048 atlas sheet is 2,048 pixels a metre: four times too fine. Doors and windows go on a 1024 sheet at about 500 pixels a metre.
- The whole city: the budget in [cost](cost.md), counted by `python kits/core/lite/cost.py <city>` as you model. The export writes no model over the limit of its kind, and `tools/export.py push` sends no place over what one view may hold.

**4. What our intake reads from your branch** (a script writes it, seconds; path `cities/<city>/draft/`, json committed, game files not)
1. `bases.json`: key, model path, bounds, STAT or DOOR. Model files are unique by city prefix (`ARGTso`, `ARGTho`) under `meshes/Argonia/<City>/`.
2. `refs.jsonl`: id (the same on every rebuild for the same thing), key, position in our world units, turn, scale, section. The place's anchor is its `world_x`, `world_y` in our records.
3. `interactions.json`: each door's slot id (from `buildings.json`, never changed once out), building, kind (entry, trap, gallery, swing), position, turn, the leaf's key.
4. `rooms/<slot>/room.json`: its refs in the same form, arrival, room bounds, light spots, reserved spots (what stands there, height under it, turn, extent), headroom, and who lives or works there.
5. `fires.json`, and `fires` in each `room.json`: every hearth, fire bowl, forge, candle, lamp and chimney, each with its light ([fire](fire-kit.md)). `lights.json` and a room's `lights` hold only what is not a fire (daylight, a glow). No spot reached by more than six lights, fires counted, no shape by more than four.
   `moving_water.json`, and `moving_water` with `still_water` in each `room.json`: every fall, trickle, drip, spout, channel and run of sap, as rows that `kits/core/lite/water.py` gives with the hole your stone leaves ([water](water.md)).
   `plants.json`, and `plants` in each `room.json`: every plant that grows from earth, by kind, height and place ([plants](plant-kit.md)). It takes the place of `planting.jsonl`. No plant of the kit's own is exported except climbers, which are part of their wall.
6. `land.npz` (height, weight, x, y) or the patch over our heightmap, with the heightmap build it was cut from, and ground paint strokes.
7. `lod/`: an outside model over 512 units long has a far cut (about one seventh of its triangles or fewer).
8. `handover.md`: the commit, the commands, minutes, and the expected counts: placements, models, textures, doors, boxes, rooms. What is built that differs from our records, by thing, count and spot. Cost against the budget.
9. A Hist tree is a stand-in only, in `reservations` with role `hist`: position, footprint, height. Our intake places the held Hist model there. No kit Hist is exported or counted; roots and arches of the kit's own are not Hist trees.
10. Collision on every wall, floor, stair, bridge, quay and deck. Nothing Nordic. No held asset copied into the repository.
11. `serves`: a list on each building, each room and each row of `spaces.json`, with the ids of the needs it meets. The needs, the people who want a bed and the city's law are in `cities/<city>/PROGRAMME.md` and `programme.json` on main. Read them before you plan a room or a street, and again when main changes them: `git fetch`, then `git show origin/main:cities/<city>/PROGRAMME.md`. We write those two files and you never edit them. Whatever cannot fit your plan, say on your pull request.

Budgets by piece, building and room: `docs/skyrim-asset-methods.md` on main. Disagree here if a rule stops something you need.

## 5. The pieces every place needs: call them, do not model them again

`kits/core/lite/wares.py` holds the small ones and `kits/core/lite/works.py` the built ones, each the best that Thorn, Tsonac, the fort, Highwater, Ysan and Gideon had made. Each is one call with its measures and **your own sheets**, so two places that call the same function share its make and nothing of its look. A sheet goes in as a stock: `craft.Stock('coldbrine_wood', wood.rows(), 2.)`, the same with `fibre.rows()`, `metal.rows(0)` and a glass sheet; `wares.dyes(look, mat)` for a cloth sheet and `wares.shelf(look, mat)` for one of `sheets/goods.py` (pottery, sacking, heaps). Each returns a `Mesh` in metres with its collision; `seed` makes the next one differ. `tools/shared_proof.py` holds three calls of each to copy. Finished places are not changed.

| For | Call | You say | Triangles |
| --- | --- | --- | --- |
| Awning, hanging, sail cloth ([picture](images/shared/cloth.jpg)) | `wares.cloth(outline, stock, row, sag, hem)` | four corners; hem `swag`, `fringe`, `roll` or `raw`; a fibre stock gives a mat | 550 to 630 |
| Reed mat on a wall, a floor or a roof ([picture](images/shared/mat.jpg)) | `wares.mat(outline, stock, sag, fringe)` | how long the loose reed ends are, 0 for none | 240 to 290 |
| Shade on four posts ([picture](images/shared/canopy.jpg)) | `works.canopy(w, l, stock, row, wood, fibre, posts)` | posts `pole`, `sawn` or `bamboo`; the counter is your own | 1,540 to 2,660 |
| Cane or woven screen ([picture](images/shared/screen.jpg)) | `works.screen(w, h, fibre, wood, kind)` | `cane` or `weave`; the share that is `loose` and `broken`; the `gap` the light comes through | 810 to 1,660 for 2 m |
| Lamp on a rope, a bracket or a post ([picture](images/shared/lantern.jpg)) | `mesh, fires = wares.lantern(body, hang, metal, glass, fibre, wood)` | body `cage`, `box`, `gourd` or `bowl`; hang `rope`, `bracket` or `post`. `wares.burn(fires, id, at, yaw)` gives the rows for [fire](fire-kit.md) | 420 to 1,070 |
| Goods in a basket, sack, crate or barrel ([basket](images/shared/basket.jpg), [sack](images/shared/sack.jpg), [crate](images/shared/crate.jpg), [barrel](images/shared/barrel.jpg)) | `wares.basket(fill, fibre, goods)`, `sack(fill, goods)`, `crate(fill, wood, goods)`, `barrel(fill, wood, goods, hoop)` | what fills it, by the name of a heap on your goods sheet. Shut, tied or empty ones are the game's own: place those | 340 for a sack of grain to 1,480 for a barrel of salt |
| Your people's store jar ([picture](images/shared/jar.jpg)) | `wares.jar(goods, ware, h, r, lid=wood)` | which of your two wares, its height, a lid or none | 320 to 750 |
| Full sacks stacked ([picture](images/shared/pile.jpg)) | `wares.pile(goods, tie, rows, wide)` | courses, and sacks across the foot | 820 to 1,910 |
| Open boat with oars ([picture](images/shared/boat.jpg)) | `works.boat(l, b, d, wood, skin, fibre)` | `smooth` or `lapped` planks; the water is at z = 0; mast and cargo are your own | 1,670 to 1,960 |
| Jetty along any line ([picture](images/shared/jetty.jpg)) | `works.jetty(line, w, wood, fibre, z, water, foot)` | the points it runs through; `start=True` where its near end has no bank to lie on | about 340 a metre |
| Ladder ([picture](images/shared/ladder.jpg)) | `works.ladder(h, wood, fibre)` | the height of the floor it serves; `pole` or `bamboo` | 290 to 1,340 |
| Stair between two rooms ([picture](images/shared/stairs.jpg)) | `st = rooms.stairs(lower, upper)`, then `works.stairs(st, wood)` | the two rooms. `lite/rooms.py` finds a place with headroom over every tread, or returns None and there is no stair | 560 to 1,000 |
| A stair anywhere else: its well, headroom and landings come with it | `st = ways.Flight(foot, turn, rise, width)`, `st.lay(m, others)`; `ways.turned(...)` doubles back | foot, the way it climbs, floor to floor. It refuses a place where a wall, a floor or another flight leaves no room, and names what is in the way. Leave `st.well` open in the floor above; draw your own treads on `st.treads` | yours |
| A dug or built way whose coarse solids reach into it | `ways.clear(m, line, wide, high)` | the floor's line. It cuts the way's own room out of the solids and leaves the rest | 0 |
| A window frame, shutter, sign, bracket, pipe or creeper on any wall: round, leaning, lumpy | `seat.frame(m, made, wall, out)`; `seat.on(p, wall, out)` for a single foot | the thing made flat, and the finished wall's triangles. It is bent to the wall with its back in it | what you made |
| Anything of mud or clay in one swelling body, outside or as a room | `clay.Clay`: `add`, `dig`, `chart`, `band`, `mark`, `skin` | the shapes, how the sheet runs round each, the triangles; its painted bands and stains | as many as you say |
| A cave, shaft, drift, burrow or holed cliff | `hollow.Hollow` for a block of rock with its beds; `hollow.skin` for a small drift or room | the country's rock, or the empty space alone | as many as you say |
| A ship or boat, whole, broken, sawn or lived in | `hull.Lines`, then `planking`, `deck`, `ribs`, `beams`, `solids`, `pose` | her length, beam, depth and form once: outside and inside are cut from the same lines | 1,600 to 4,100 a hull |
| Bone, horn, hide in bands, shell plates | `beasts.bone`, `hide`, `skin`, `cutout`, `plate` | a path and its thickness; a surface and the way it faces | 16 a step of bone or a metre of band |
| Bundled reed, a mat or hide over any surface, shells in courses | `cover.bundle`, `cover.skin`, `cover.scales` | the same: for benches, arches, thatched rims, tents, roofs | 40 to 400 a metre |
| Withy, bent pole, cane, a woven face on a grid of points, thatch seen from the room | `strand.wand`, `strand.weave`, `strand.overhead` | points | 10 a length |
| One post, a boarded floor, a lashing on round wood | `works.pole`, `cover.boards_over`, `craft.bind` | what the rest is made of | 60 to 130 a post |

**Joints on round and leaning work.** What keeps these whole on every curve:

- Count a round house's ribs, skin panels and windows from its first door, and move each window to the middle of its bay. No rib then crosses a pane.
- Give a window the slope of its wall, inside and out. Cut the pane to the frame's own curve, and lay it in front of the wall's bulge. Cut an opening in the wall's own plane (round it and up it), and run its reveal back from the wall as it really is, its faces wound from the front edge to the back.
- A lashing goes round one timber at a time (`craft.bind`, a little over the radius): round the lintel on both sides of the post, then round the post's head under it. A loop round two poles passes through one or stands clear of both. Where two poles only cross, `craft.wrap` goes over the crossing both ways: one flat tie reads as a clip.
- Two lengths of one gallery or drift read the same path and end in the same ring. Their ends then meet without a slit. A made floor stays level right to the edge where a way goes out. Joint them only where neither wall is cut, or the next length walls up half of a window.
- Root each plant on a made bank by a ray down to the turf, and only where it is borne on every side. The edge rolls of a raft or an island take a solid of their own.
- What stands on a sloping floor, on natural ground or in a cave stands on a levelled pad: such ground is 3 to 10 cm off level.
