# Furnish a room while you build it

**A space is finished before the next one is begun.** Built, furnished, dressed, its loose things in place, looked at: then the next row of `order.json`. `python tools/furnished.py check <city>` fails on a space that is built and bare, and so do the export, the viewer of rooms, the hand-over and the check before a push.

An outdoor space is written about the world's own axes: `turn` in its `room.json` is 0, and a thing that stands askew has a turn of its own.

You write `furnish.json` beside `room.json`: the furniture that makes the room what it is, each piece placed by what it stands by. You never write a position. `kits/core/furnish/put.py` works out every position from the room's solids, and `check.py` says in a few seconds what is wrong. skyrim-argonia then works the same positions out again on the drawn triangles, lets each piece down until it touches, proves the room once, lays out the small goods and writes the game's rows. A fault found there comes back to you as one line.

All sizes are metres. Left and right on a wall are yours as you look at that wall.

## Before the room: what it gives the player

Before you build a room, write what it gives the player: a thing got, a service used or knowledge acted on, never scenery. Read what the city's `PROGRAMME.md` says of the room. Where it says nothing of a give, decide it yourself from who lives there.

- About a fifth of a city's rooms are plain homes, and four homes in five still give something: a locked chest, a book on its shelf, a teacher, a spare key. Most doors open by day.
- Build the give first, where a visitor finds it: a counter with room in front, a clear floor to teach on, a bed apart from the keeper's.
- Write it in `gives` in the room's record. The form to copy is Thorn's, one table in code written into every room's record (`cities/thorn/interior/uses.py`, on `build/thorn-interior` until that branch is merged).
- Invent no new people and add no signs.

## What to do

1. Read who lives and works in the room, whose room it is, and the needs it serves. `PROGRAMME.md`'s table of rooms gives the owner in its "Whose" column, with "front" or "inner" where the owner has something to hide, and the owner's look below the table. Decide what a visitor should notice first, and what each person does there from morning to night. A stranger should be able to tell the owner from the door.
2. Write `solids.json` once, from the solids your own room check already has:
   `furnish.check.write_room(folder, room)` for a `roomcell` room. It also writes `shell.npy`, the room's drawn triangles, which git ignores: with it the check meets jambs, skirtings and carving as the game does. Another kit writes the same two: `write_solids(path, rows of (middle, size, turn matrix))` and an array of N x 3 x 3 corners in metres. Do it again whenever the room changes.
3. Write `furnish.json`. Move a wall, a window or a reserve where the furniture asks for it: the room is still yours to change.
   Keep `furnish.json` where an export does not delete it.
4. Run `python kits/core/furnish/check.py ROOM_FOLDER --plan plan.png`. Read the lines and the drawing. Cure each fault by changing the relation, the piece or the room.
   A large room goes faster a zone at a time: settle each zone by itself, then check the room once whole.
5. Look at the room with its furniture in it. `furnish.check.shapes(room)` gives every piece as plain upright blocks for your own renderer. Judge it from the eyes in `views` as a stranger would.
6. Push `room.json`, `furnish.json` and `solids.json` together, and the shell they were made with.

The check writes `pose` and `form` into each row. They are its results: a pose you type is replaced.

## One row

```json
{"room": "PotterEast", "kind": "home",
 "things": [
  {"id": "bench", "piece": "work table", "role": "table", "put": {"against": "e", "in": "craft", "along": "middle"},
   "user": "the potter", "serves": ["pottery"], "must": true, "why": "under the window, where the light is"},
  {"id": "store", "piece": "household chest", "role": "container", "put": {"against": "n", "in": "sleep", "beside": "bed", "to": "right"},
   "owner": "the potter", "contents": "household", "lock": 0, "must": true, "why": "clothes and money, within reach of the bed"},
  {"id": "ware", "role": "goods", "put": {"on": "bench"}, "goods": "for sale", "owner": "the potter", "amount": "some", "why": "this week's cups"}],
 "left_free": [{"id": "wedging", "at": "craft", "why": "she kneels here to work the clay"}]}
```

| Field | What it says |
| --- | --- |
| `id` | Your own short word for it. Other rows are placed by it |
| `piece` | A word from `kits/core/furnish/table.json`. `python kits/core/furnish/table.py bed --culture imperial --wealth 2 --wide 2.2` lists what fits: `suits` says whose taste it is, `wealth` runs from 1 (poor) to 4 (rich) |
| `role` | `bed`, `seat`, `table`, `station`, `container`, `store`, `light`, `dressing` or `goods` |
| `put` | How it stands to the room or to another piece (below) |
| `user`, `serves` | Who uses it, and which of the room's needs it meets, in the words of `room.json`'s `serves` |
| `must` | `true` where the room fails without it. A piece without it is left out, and said, when the real shape does not fit |
| `why` | One line. It is what whoever reviews the room reads |
| `made` | In place of `piece`, for something the table does not have: one line on what it is, its size, and what was tried first. It is not checked or placed until it is made and in the table, so do not hang a room on it without asking |

**Whose room it is.** Beside `room` and `kind` the file says `"whose": "<the owner's id>"` and, where the programme gives one, `"side": "front"` or `"side": "inner"`. Pick the two or three signature things of the owner's look that this room's use calls for and give them the best places: the wall seen from the door, the desk, the head of the hall. Furniture among them is a row with a `piece`. A small thing (an urn, a book, a soul gem, a grave-stake) is a `goods` row on the table, shelf or floor spot you leave for it, with the thing's words from the look in `why`; it comes from the game and is never modelled. A `front` room is honest furniture with room for two or three small wrong things, and shows nothing the look lists as "inner rooms only". An `inner` room shows the owner's work plainly. Two rooms of one owner share one signature thing and differ in the rest. A room with no owner in the table is its household's. Add no sign and no banner: those are hung by us.

A bed's row in the table has `lie`: `z`, the height of the surface a person lies on; `size`, its width and length; `head`, the end the head goes; `at`, where each sleeper lies; and `bedding`, what the model already carries (lay none of yours on it). A seat has `sit`: `z`, `at`, and `faces`, the way a sitter looks. A bed or seat you make says the same in its row, a bed with `pillow` (the middle of the pillow) in place of `at`: a raised bed's surface is 0.50 to 0.57 over the floor, a mat's 0.10 to 0.15, a seat's 0.42 to 0.46. From that, `enter` and a simple solid of the piece, our intake makes it something a person can lie or sit on; the model carries no marker.

## The words of `put`

A row has exactly one of the eight words in bold.

| Word | Also takes | Where it comes to stand |
| --- | --- | --- |
| **`against`**: `n`, `e`, `s`, `w`, or the `use` of a wall kept bare | `in`: a part of the room (needed with n, e, s, w). `along`: `left`, `middle`, `right` or a share from 0 to 1. Or `beside`: a piece or part, with `to`: `left` or `right`, and `gap` | Its back to that wall, facing the room, on the part's free length |
| **`corner`**: `ne`, `nw`, `se`, `sw` | `in`, `back`: which of the two walls is behind it, `gap` | In that corner |
| **`fills`**: a reserve's `id` | `head`: `left`, for a bed's head on the left of someone standing at its wall and looking into the room; without it the head is on the right. `back`: up to 0.3, nearer the wall behind it, for the way past. `slide`: up to 0.3 along the wall, off a post that stands into the spot | On the reserved spot, facing as it does. A bed's way: `berth` |
| **`at`**: a piece, a reserve or `door-1` | `side`: `front`, `back`, `left`, `right`. `gap`. `slide`: -1 to 1 along that side. `faces`: `it`, `away`, `same` | Beside it. A seat faces what it is at unless you say otherwise |
| **`on`**: a piece with a top, or a reserve with something built on it | `where`: two shares, left to right and front to back. `board`: which shelf, from 0 at the foot. `turn` in degrees | On its top. A cooking pot goes `on` the fire's `light` |
| **`hung`**: as `against` | the same, and `height`: its middle over the floor | On the wall. It is moved along to where wall is behind all of its back: an arch, a window bay or a corner behind part of it is a fault, so ask for a length that has whole wall |
| **`over`**: a piece or a part | `where`: two shares of the part or piece below, west to east and south to north, however it is turned: `{"over": "counter-1", "where": [0.9, 0.5]}` hangs above the counter, nine tenths of the way to its east end and half way across it. `foot`: how high its lowest point is. `turn` | Tied to the lowest pole, beam or ceiling above that spot. Over a floor people walk its foot stays 1.95 up |
| **`middle`**: a part, or a list of parts and pieces | `faces`: `n`, `e`, `s`, `w` | In the middle of it, or midway between them |

`along` is where you want it on the wall. Where a post, a lamp or an oven is in the way it takes the nearest free length.

The parts of a room are the `use` words in `uses`, the `id` of each reserve (a built counter, ledge, shelf or table is a reserve of the role `top`), `zone:A` and so on for its zones, and `door-1` and on for its doors. If you want something in a place that no word here reaches, say so instead of finding numbers that happen to work.

## What the check proves

- The step in from each door is clear. Its middle is 0.86 in from the door and it is 1.22 across. Within the swing of the leaf, 1.48 from the door, nobody gets onto a bed or a seat, or works at or opens a thing. With all the furniture solid, someone who comes in still has a way 1.0 wide to every use, every check and every other door that had one before (0.6 where the bare room itself has no more).
- No piece goes into another or into the building at any height. A piece on the floor has level floor under it, and a piece on a table stands level there: `bears` in the table lists what each table takes. An alchemy set needs the work table or a built ledge.
- Every bed and seat can be got onto from one side at least. Every table, station, container and shelf has 0.91 by 0.91 clear before it for whoever works there, and a chest's lid has its swing. People sit at a table instead of standing at it when a seat is `at` it.
- Hung things leave windows clear, and no spot has more than six lights with yours counted.
- Whoever gets onto a bed or a seat does so beside its own marker (`enter` in the table), so a second bed across its end can shut the first.
- Every need of the room is served, and every sleeper has a bed.
- The room is not bare, no wall is blank and nowhere people are is dark at night (below).

How it reads what you give it:

- A zone reaches the wall itself, or nothing can stand against that wall. A door stands at the edge of the nearest zone: give each door a small zone of its own, or a bed across the room is said to lie in its swing.
- Floors less than 2 m apart are one storey, and the first floor is looked for at height 0.
- The board of a shelf, a counter or a niche is a reserve, written as [rooms made to be furnished](rooms-for-furnishing.md) says: its foot in `position`, its height in `extent[2]`. With the height in `position` the goods float. A stretch of bare floor for goods is 0.02 high.
- The free floor is read off the mesh. Loose reed or rubble over 3 cm high, and a kerb over 16 cm round a fire, take the standing room away.
- What you hang on a wall (strings, bunches, creepers) stays a mesh of its own while the room is checked and is joined to the shell after. Joined before, the check finds no flat wall behind a peg rail. Before a front where someone stands, it hangs above 2.1 m.
- A held piece is laid level. On a slope or in a wreck it stands on a small level frame of yours.
- Run the check after each thing you add for dressing: the thing in the way is then the last one.

## Rules

**Owners.** Every container and every lot of goods has an `owner`: the person or household whose it is, in the word `room.json` uses for them. What a customer may take without theft has the owner `free`, and that is rare.

**Containers.** A home has one main chest with `contents` `household`. A shop has one for its trade (`stock`), away from the customers and behind the counter where there is one. Add a barrel or a second chest only for someone who would have one. `lock` is 0 (open) to 5; most are 0, and a locked one says in `why` who has the key. Place it for its open lid and for whoever stands before it together; in a tight aisle slide it along the wall, not away from it. Pieces of the kind `store` look like stores and do not open.

**Small things.** You choose them. Look them up by name in the list of the game's own loose things, `python tools/furnished.py held [WORD] [--kind food] [--wide .3]`, and put the ids of what lies there in `items`: `"items": ["Skyrim.esm:0B9BDC", "Skyrim.esm:064B2E"]`. The list has each thing's name, kind and true size (`kits/core/furnish/held.json`). A thing that must be there for the story of the room is on it once; a kind of which there are many is on it once and `amount` says how many. For a board between uprights, a niche or a locker, try each thing's three sizes against the clear width, the depth and the height to the board above, and for things that must all be there add their widths with a finger between. A word such as `bowl` or `beaker` covers very different sizes, so choose by id. A shelf has a place for goods on every board, and one full of ruined stock leaves a board clear for what can be taken. You never write a position. Write one `goods` row for each surface or stretch of wall that has any: what kind, whose, and `few`, `some` or `full`. The code lays them out on the real tops, on the floor or on the wall:

- `put: {"on": "bench"}` fills a top, every board of a shelf.
- `put: {"against": "e", "in": "zone:A", "along": 0.2}` with `wide: 1.5` fills a metre and a half of floor along that wall with jars, baskets, sacks and crates.
- `put: {"hung": "n", "in": "zone:A", "along": 0.6, "height": 1.7}` with `wide: 1.0` fills a metre of wall with tools, baskets, clothes on pegs.

| Kind | Where it lies |
| --- | --- |
| `for sale`, `household`, `kitchen`, `tools` | a top, the floor, a wall |
| `stores` | a top, the floor |
| `papers`, `offerings` | a top |
| `fuel` | the floor |
| `clothes` | a wall |

**Whose room it is shows in the words of `why`.** The code lays what `items` lists, then reads the `why` of the row and lays the things it speaks of, in sight along the top, with fewer of the general kind beside them. "Two knives, a boot and an apple by the lamp" puts those there; "what is left of the week" puts only the general kind. So a room's story is told in plain things: write three or four on each row, others on the next row, and let no two rooms tell the same. `kits/core/furnish/words.json` lists the words: `held` are laid, `none` have no loose piece, and the check says which rows speak of one. Where such a thing makes the room (a carter's collars, a weaver's yarn), make it as a fixed thing: hung, stacked or tied, with `made` and `fixed`.

**What the code adds, so that you never write it.** Before each who has a seat at a table, a dish and a cup, and food in the middle they share. By each bed, a basket or a box of the sleeper's, a light and a small thing of theirs. Pieces of one word in more than one shape, so that two jars side by side differ, and no two of the same goods side by side on a top.

**What you write, and the check sends the room back without.** Each line of the check says where.

- Something on every table and shelf: a `goods` row, or in `left_free` why it is empty.
- Stores and goods along the walls, until the room has as much in it as Skyrim's own rooms of its `kind` (the table below). `kind` stands at the head of `furnish.json`; without it the room is read as a home.
- Something on each wall: more than 2.4 m of blank wall at eye height is sent back. That length is ours, from walls a stranger called blank. A wall meant to be bare is `{"id": "...", "at": "zone:A", "wall": "e", "why": "..."}` in `left_free`.
- A lamp or a fire wherever people are at night.
- Nothing asks you for the trade's own signs, and the room is not that person's without them: herbs, strings of resin or fish overhead, the still, the loom, the thing on the wall they are proud of.

**Within reach.** Whoever uses a bed, a seat or a work place stands on the floor it stands on and came there on foot. The check refuses a bed on a plinth, and anything on a dais with no step up to it. A person steps up 0.30 m and no more. Draw a berth on the floor, or make the raised part a floor of its own: deep enough to stand on beside the bed, with a step of 0.23 to 0.30 m before it.

**How full.** Pieces of furniture, stores, rugs and hangings to a square metre of the floor people walk, counted in Skyrim's own rooms. A metre of goods along a wall counts as two pieces.

| `kind` | The check asks for | Loose goods beside them | Counted in |
| --- | --- | --- | --- |
| `home`, `shop` up to 80 m² | 0.5 to 0.75 | 0.6 to 1.15 | 31 homes, middle half 0.52 to 0.74; shops and apothecaries 0.45 to 0.86 |
| the same, 80 to 150 m² | 0.45 to 0.65 |  | every lived-in room of that size, 0.47 to 0.67 |
| the same, larger | 0.35 to 0.45 |  | Battle-Born 0.44, Gray-Mane 0.39, Black-Briar Lodge 0.34 |
| `inn` | 0.3 to 0.45 | 0.5 to 0.6 | 15 inns without their cellars, middle half 0.31 to 0.41: Bannered Mare 0.47, Candlehearth Hall 0.31 |
| `hall` up to 600 m² | 0.25 to 0.45 | 0.25 to 0.5 | 11 halls: White Hall 0.36, Mistveil Keep 0.38, Castle Dour 0.30, Highmoon Hall 0.28, Falkreath 0.25 |
| the same, larger | 0.13 to 0.26 | 0.15 to 0.3 | Dragonsreach 0.13, Palace of the Kings 0.14, Blue Palace 0.22, the jarl's rooms in Dragonsreach 0.26 |
| `office` | 0.2 to 0.55 | 0.1 to 0.2 | three company houses, 0.18 to 0.56 |
| `guard` | 0.2 to 0.4 | 0.1 to 0.4 | 11 barracks and jails: Mistveil 0.33, Falkreath 0.32, Dawnstar 0.36; jails 0.18 to 0.19 |
| `temple` | 0.1 to 0.3 | 0.15 to 0.4 | the Divines in Solitude 0.39, Mara 0.26, Dibella 0.21, Kynareth 0.11, Talos 0.09 |
| `store`, `works` | 0.2 to 0.6, 0.15 to 0.55 | 0.1 to 0.8 | four warehouses, seven mills and breweries |
| `hold` | 0.6 to 1.0 |  | the Katariah 0.66, the Red Wave 1.05 |
| `ring` | 0.05 to 0.15 | 0.1 | Cragslane Cavern 0.10: pit wolves in cages, a crowd that watches, a bar |

Loose goods are cups, food, books, tools and the like, to a square metre: our code lays them from your `goods` rows, so write enough of those.

A great room is full where people are and bare between. Put the pieces at its walls, its tables and its high seat, and say in `left_free` what the open floor is for.

**Stations.** What people use must be the usable piece: the table's `station` kind. A still or an empty pot is dressing beside it. A visitor reaches a shop's alchemy set without going behind the counter.

**Seats.** Everyone who lives in a home has a seat at the table, and whoever waits has one.

**Wealth and taste.** Cloth, mats, hangings and lights are furnishing, so the shell has no dyed cloth, mat or wall hanging of its own. Who the people are and what they can afford decides what is there and how much. Two rooms of one trade differ because two different people work in them: say what is different about this one before you start.

**Left free.** A large bare floor reads as unfinished unless there is a reason. Give the reason in `left_free`.

**Beds.** The sleeping pallet is 2.0 by 0.82 with its blanket, so a berth is 2.1 by 0.95. A shorter reserve takes no bed. It brings its own bedding: a built bunk that takes a pallet has no mat of its own, and one that takes none has its mat.

## The table

`table.json` holds our own measurements of each piece: its outline between a few heights, drawn one to four centimetres outside the shape, never inside it; its flat tops with the room over each; the side it is used from and where a person stands; a chest's lid. It is written by skyrim-argonia (`python -m tools.places.placing table`) and never by hand. Its `digest` is written into your file, and the check says so when the table has changed since. Ask there for a piece you miss.

`loose.json` gives the size of every held food, ingredient, hide, gem, ingot and piece of clutter a player can take, by kind: how many there are, the middle size, the largest, and each one. Use it to give a stall top, a shelf or a rack its depth and the room over it. A `goods` row says the kind, how full, and in `items` which things.

**May I use Skyrim's and the mods' pieces? May I make new ones?** Yes to both. A word in the table is a piece the game already has, a mod's or our own ware, and you use it by its word alone: the model stays with skyrim-argonia. Ask for any other held piece on your pull request and it is measured into the table. Where nothing held looks right, make it: write the row with `made` (what it is, its size, what was tried first), model it in your kit like any other kit piece, and export it with the kit. A loose thing a player can take is a held one, or now and then a new item of the kit's `items.json` ([the rule](identities/README.md#what-a-player-can-take)); it is never part of a model.

## A piece you make

A built shelf, bench or bunk gives a reserve: its `position` is on the floor under it and its height is `extent[2]`. With the height in `position` the goods float.

What you hang on a wall (strings, bunches, creepers) goes into a mesh of its own while the room is checked and is joined to the shell after, as `Room.deco` does in `cities/show-root-canopy/rooms.py`: joined before, the check finds no flat wall behind a peg rail.

A piece of furniture is seen from an arm's length, longer than any wall. It gets the same care as the building.

1. **Look for a held piece first.** Search the table by word, culture and width. Ask on your pull request for a held piece you know of. Write in `made` which ones were tried and what was plainly wrong with them.
2. **Fixed things only.** A counter, an oven, a loom, an awning, a stone seat. A cup, a jug, a tray, a tool, a hide, a book or food is an item, laid by a `goods` row: nobody can pick up a model that is part of the room. The check sends back a `made` row, or a model of the room, that names such a thing. Where one is truly part of the building, `fixed` says what holds it.
3. **A study for each family of rooms.** Inside the place's budget ([studies](studies.md)), generate a picture of the room as it should look, furniture and all, from the room's own words; at most one a room. Take from it how the pieces are made: joints, thickness, wear, how cloth falls. Copy no object from it outright.
4. **Model how it was made.** Boards have thickness, gaps and ends. Joints have pegs or lashings. Dressed stone has chamfered, chipped edges, tool marks and shaped feet, and a seat worn hollow. Cloth sags between its supports, folds over a rail, has a hem and lashings, and no two lengths are the same. A piece someone stands beside takes 600 to 2,500 triangles; one that reads as a box is not done however few it costs.
5. **Look at it enlarged.** Draw it from standing eyes at 1 m, on four sides, cut each picture into a grid and read every tile: flat faces, sharp edges, stretched grain, floating parts, two pieces through each other. Model again what fails, then look at it in its room.

**Plants.** Never model a plant in a pot: build the pot with bare earth and write a `plants` row, as `docs/plant-kit.md` says.

**Fires.** Never model a flame: write a `fires` row, as `docs/fire-kit.md` says.
