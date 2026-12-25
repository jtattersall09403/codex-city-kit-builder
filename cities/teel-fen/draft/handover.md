# Teel-Fen: handover

Everything here is on the branch `build/teel-fen`, pull request 13. Build from the newest commit of that branch.

## Commands, from the root of the repository

| Command | Seconds | What it writes |
|---|---|---|
| `python kits/root-and-sap/sheets.py cities/teel-fen/draft/maps` | 45 | the five painted sheets as pictures; once |
| `python cities/teel-fen/plan.py` | 20 | `refs.jsonl`, `heights.json`, `LAND.npz` |
| `python cities/teel-fen/doors.py` | 1 | `interactions.json` |
| `python cities/teel-fen/build.py` | 400 | the models, `bases.json`, `lod/`, the game's sheets and `rooms/RoomOfHands` |
| `python cities/teel-fen/walk.py` | 1 | `walk.json`, the way along the line |
| `python cities/teel-fen/yards.py` | 10 | `spaces.json`, `spots.json`, `held.json`, `fires.json`, `reservations.json`, `outdoors/` |
| `python cities/teel-fen/grow.py` | 120 | `plants.json`: what grows by the walks and in the spaces. Run it after `yards.py` |
| `python kits/core/lite/dressed.py cities/teel-fen` | 10 | nothing: how dressed each street and space is, and which fall short |
| `python cities/teel-fen/check.py` | 15 | nothing: it looks for faces seen from behind, and for things that stand in the walk |

`NIFLY` is the folder of nifly, as `docs/handover.md` says. A model that has not changed is not made again. No image is baked.
The made models stand on the branch `export/teel-fen`, with the commit they were made at: with those, none of this has to be run.

## What to expect

| Thing | Count |
|---|---|
| Placements outside | 40, the last figure twice among them (one is switched off), and the gap in the slump |
| Placements in the room of hands | 8, and the gap |
| Models | 49, and 3 far models (crocodile, egg, mouth of the slump) |
| Sheets | 5 pairs, in `Argonia/RootAndSap`: one at 2048, three at 1024 (the hanging moss is a cut-out, drawn from both sides), one at 512 with a glow |
| Plants | 647 rows in `plants.json` |
| Doors | 1 with its partner: `teel-fen/slump` and `teel-fen/hands/gap`. Neither has a leaf |
| Rooms | 1: `RoomOfHands` |
| Furnished outdoor spaces | 6: the egg, its lip, the mat by the tree, the creek, the north and south ends of the crocodile |
| Spots | 42, each id of the brief among them |

## Cost

| What | Triangles | Limit | Draws |
|---|---|---|---|
| All of it, outside | 245,539 | 250,000 | 68 of 220 |
| A figure, the heaviest | 5,928 | 6,000 | 1 or 2 |
| The last figure, and with her face | 18,679 and 18,310 | a landmark | 2 and 3 |
| The beast, and its far model | 36,478 and 3,537 | 40,000 | 4 |
| The egg with its inside, and its far model | 37,059 and 481 | 40,000 | 2 |
| The slump's mouth, and its far model | 16,582 and 90 | 20,000 | 2 |
| The room of hands, 121 hands, in 8 models | 218,587 | 40,000 a model | 22 |

## What is still to be put in from the game's own pieces

- The tree with its pool, eggs and nests, at `tree.hist`. Two places are left free for them in `reservations.json`. The nearest thing of ours is more
  than 6 metres from the tree's middle.
- The last figure stands in `refs.jsonl` with `switch: figure.last`. `ARGTeelLastFaced` goes to the same spot, `figure.last.faced`.
- The body of a dead man, a ready-made piece, at `body.wall`, 0.45 metres under the two sockets, with 1.6 metres of clear floor before it.
- Eight small ready-made things at `hand.a` to `hand.h`. Each spot is the middle of the empty place in a shut hand; `out` is the way that the palm faces, and
  `size` is the most room there is.
- The straw hat, the scarf, the bowl and the spears have a spot each marked `ours: held`, which means a ready-made piece from the game or its mods; no number was found for these.
- The lantern in the egg is the one light there; the hearth is a `fires.json` row with `light: false` and only glows.
- The light from above in the room of hands is a `daylight` row with the foot of its beam; the beam itself is the game's own piece.
- Two more lights there have rows in `room.json`: `gap`, the daylight that comes in with a person, and `amber`. Without `gap` the hands by the way in are hard to see.
- The plants of `plants.json`, 647 of them: ferns, broad leaf and bushes in groups along the walks. Each foot is on the marsh's own earth. The ferns and leaves in the
  pictures are drawn for the pictures alone, by `shown.py`; the game puts its own there.
- The world's road passes the slump. Its line is known here at one point only, so nothing grows within 4.6 metres of that line for 30 metres. If the road bends more than that, take
  out the plants that stand on it.
- Ground cover: the marsh's own. The tufts in the pictures are for the pictures alone.

## What differs from the [brief](../../../docs/briefs/teel-fen.md)

- The line has 34 figures and ends at x -60, y -6.5. The slump lies behind the twentieth figure from the tree, at x -2.7, clear of the world's road.
- The three sap-takers, who are the enemies here, and their fire are in the south half of the hollow crocodile, 171 metres or more from the tree, the mat and the egg. None of
  them can be seen from there or from the end of the line, by rays against the real ground.

## What is left

See "Left at 90" in the [work log](../progress/WORKLOG.md).

## Its pictures

`seen.json` says which pieces stand in each picture of the gallery, and what a reader who was told nothing said of it. Check it with
`python3 tools/handover.py check teel-fen`.
