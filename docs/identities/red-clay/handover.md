# Handover of the red-clay lane

30 December 2026, by the lead's order in [orders.md](orders.md). Branch `kits/id-red-clay`, pull request 29. Nothing is merged into main.

## Done

- [requirements.md](requirements.md): all 27 places read, 50 parts counted, 49 shown in the scenes.
- **The kit**, `kits/red-clay-mound/`: `clay.py` (the operator), `stock.py` (sheets, looks, each people's set), `paint.py` (23 sheets), `earth.py` (terraces, stairs, ramps, walls, fins, bridges, broken edges, glaze), `houses.py`, `kilns.py`, `yard.py`, `rooms.py`, `border.py` (Stormhold's stone), `fit.py` (free wall first, then the piece).
- **Four scenes**, `cities/show-red-clay/`: `hill.py`, `lakewall.py`, `wallow.py`, `border_foot.py`. **Eight rooms** in `insides.py`, their owners and goods in `goods.py`, **five yards** through `outdoors.py`. All are furnished.
- The export writes with no refusal: 74 models, 488,379 triangles, 34 far models. Every model is inside its kind. The explorer walks all 16 door sides and says "nothing wrong".
- `scenes.json`, `order.json`, `materials.json`; the explorer's 32 pictures in `progress/gallery/`, listed in `draft/seen.json`.

## Half done

- **The furniture check**: every space has 0 faults but `MouthYard`, 2, both of basket `b2` (last line of `goods.py`): move it off the causeway's edge.
- **The reader's sitting**: see "What the reader said" below. Nothing in it is cured yet.
- **`goods.py` has grown by additions at its foot** that change rows above. It works. Fold them into the tables when you next change a room.
- **`draft/seen.json`** has the first pictures only.

## Not begun, in the order I would do it

1. The studies, and the loop of each scene and room against its study (the brief as it stands on main since this afternoon).
2. Cure what the reader found.
3. `kits/red-clay-mound/furnish.json`: the furnishing set of each people, as groups. Its matter is in `goods.py`.
4. `kits/red-clay-mound/USE.md`. The six outlines and the snap rule are in requirements.md, section 3; each file's head shows its calls.
5. `python tools/export.py push show-red-clay`; the register's row (state `exported`, pieces, cost, places, how to take it, picture); the checks `register`, `solved`, `furnished`, `studied`, `handover`.
6. Lessons into the shared pages (below). Then merge, and `Finished: nothing owed`.

## How to build and draw it

`pip install -r requirements.txt fast_simplification bpy==5.2.6`. nifly at `108d7d6168aae5dbbc4bd7169b70fbdc8fa5f515`, built as `targets/skyrim-se/compile.sh` does, its folder in `NIFLY`. Then `bash cities/show-red-clay/make.sh look`. For a quick look at one thing without an export: `python cities/show-red-clay/look.py OUT hill front` and `room_look.py OUT PotterHouse in`, about 30 seconds. Judge by the explorer: it draws the furniture.

## What I learned that is in no shared page yet

- A colour that changes across a smooth body needs its faces cut along the line (`Clay.rule(..., edge=)`), or its edge is a row of teeth.
- Round a body the sheet runs by angle, along a tunnel by its length. Wherever that would smear it, `Clay.uv` lays it from the side.
- The solids of a crooked room are cut from its drawn walls, course by course (`Room._solid`), so a niche is a hole in them without being told.
- The furniture check takes a door to stand at the edge of the nearest zone: give each room a small zone at its door (`record.py` does), or beds far away are said to lie in its swing.
- It reads floors less than 2 m apart as one storey, and wants the room's first floor at 0 (`insides.lifted`).
- A reserve something lies on: `position` is its foot and `extent[2]` its height. For a niche that height is next to nothing, or its goods float.
- `land.npz` is read as rows of y, then x. Turned about, a lake becomes a meadow and nothing complains.
- Two scenes of one city may not call two models by one name: `build.py` renames the second.

## Where a study would help most

1. The buried street: the barest of the rooms, and its half-silted doors read weakly.
2. The Paatru burrow and its last room with the figure: finger-marked mud, wet to dry.
3. The back of the lake wall: a great plain face, its stair hard to see.
4. The Dunmer hall: a plain square room so far.
5. The potters' hill from the road at dusk, against `mound-village.jpg`: ours has less smoke, moss and age.
6. The inside of the kiln: how a fired chamber's wall looks, glazed and slagged.

## What the reader said

One sitting, 32 pictures of ours: **24 broken, 8 basic, none good.** The kit is far from its bar of 90. Each picture's own words are in `cities/show-red-clay/draft/seen.json`. The reader says that many of its tiles of the hill, the lake wall and the mud mouth were not shown to it, and that it looked at those 21 again at full size only: a second sitting on the cured pictures should cut them smaller. Of the two finished cities set among them it called Thorn basic and Tsonac good.

What comes back most, with where I would look first. The causes are my reading of the code and are not yet proved:

| Fault | Pictures | Look first at |
| --- | --- | --- |
| Flat shards and hard triangles in vaults, jambs, broken lips, cliffs | about 20 | `Clay.uv`: neighbouring faces change between the round and the side laying one by one, so a face stands out as a patch. Choose it by region, not by face. Then `Clay.faces`: too few triangles where a body bends; and `ragged` at the grid's own size |
| Friezes cut into teeth or drawn straight over openings | hill 6, lake 7, stormhold 6 | `Clay.skin`: a band is kept or dropped by whole faces; cut along its ends as `edge` does for a rule |
| The totem is a mass of facets | mud 8 | give it a body of its own, as the houses have |
| Stair on the back of the lake wall reads as a broken sliver | lake 4 | `earth.stair(lip=)`: a wider step, a landing that shows, windows on that face |
| Balcony struts end in air | lake 1, 2 | `yard.balcony`: the wall leans in, so the struts miss it: read the wall's face |
| Shelf boards stand out of their niches | hill 6, stormhold 6 | `rooms.niche(board=True)`: cut the board to the arch |
| Root ends cut off flat at the wall | hill 8 | start them a metre deeper in the clay |
| Cloth runs up through the tower | hill 2 | `hill.py`, the fourth pole |
| Falling water is torn sheets | stormhold 1, 5 | leave it out and mark the spot: the game's own takes its place |
| Bare great faces: counter, causeway, plinth, kilns | many | an edge, a coping, wear, coils that show: this is what the studies are for |
| Lights with no lamp, candle through a shelf, hides and frames that float, reeds in the causeway | 8 | the explorer's own stand-ins and its scatter, or our `fires` rows with no lamp in `held`: look at each before curing |
