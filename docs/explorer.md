# The explorer: your review scenes, walked in a browser

`tools/explore.py` turns each scene of `cities/<city>/scenes.json` marked `"review": true` into at most five files for the owner's page, with up to twelve pictures, in the order of its `views`. The page is `viewer/explorer/explorer.js`. You run it on your own export and look at the result; you change nothing in it. The owner's page has one copy of it, this repository's main, for every kit, so a pack made earlier must go on working with it. On his page each scene and room stands with its score, which is read from `docs/identities/<lane>/studies/` on your branch: the `close` file of each row of `studies.json`.

```
python tools/explore.py show-<lane> --pictures --walk      # pack, draw, open every door both ways: about a minute a scene
python tools/explore.py show-<lane> --scenes weir-house    # one scene, marked or not; --all for all of them
python tools/explore.py show-<lane> --drawn --pictures     # draw again without packing
python -m http.server                                      # then open viewer/explorer/try.html?at=/work/explore/show-<lane>/weir-house/
```

It writes `work/explore/<city>/<scene>/` (`scene.json`, `world.bin`, `rooms.bin`, `sheets.bin`) and `work/explore/<city>/pictures/<scene>-<n>.jpg`. Open the pictures. Nothing it writes is committed. The first view is the scene's picture on the owner's page, so put the one that shows most of it first, and of the rest those he should see before the thirteenth. Pictures with the game's own furniture are drawn on our side from the views that have a `room`, three a room: give each room at least two.

## What it reads

| File | For |
| --- | --- |
| `scenes.json` | The form in [the brief](identities/README.md). `centre`, `start` and outdoor `views` are in the city's own metres; a view with a `room` is in that room's metres |
| `draft/Data/**` | The made models and sheets. Without a build on this machine: `python tools/export.py take <city> <commit>` |
| `draft/refs.jsonl`, `bases.json` | What stands where. A far cut in `Data/LOD` is used beyond the radius |
| `draft/counts.json` | `"anchor": [x, y]`, the world units where your metres begin. Or one row of `spots.json` with both `at` and `metres`, or `"anchor"` in `scenes.json` |
| `draft/interactions.json`, `rooms/*/room.json` | The doors. The two sides are joined by the same `slot`, or by `partner`. An outdoor row says where it goes in `leads_to`: one with a `room` is taken for an indoor door. An `arrival` on each side is used when it is there |
| `draft/fires.json`, `lights.json`, and `fires`, `lights`, `windows` of a room | All the light. A light row with `strength` gives it as a number about 1; one of the kind `daylight` goes down with the sun |
| `furnish.json` of rooms and `outdoors/*` | Furniture with its `pose` (run the furnish check first) and goods rows |
| `draft/land.npz`, `water.json`, `plants.json`, `reservations.json` | The ground, water by outline and level, plants, and a stand-in Hist for a row of the role `hist`. The land's `height` is rows of y, then x, on a grid of one metre: on a wider one a bank fills the mouth of a tunnel, and pokes through a wall cut into it. Trees and ferns round a scene that belong to the show and not to the kit are rows of `plants.json` marked `"setting": true` |

The ground is packed on the grid you give: one metre, or a bank fills the mouth of a tunnel in it. Each row of a room's `refs` has `mesh`, `position` and `yaw`, or the room is drawn empty.

More that a scene in `scenes.json` may say: `"water": 0.4`, the marsh's level in metres where `water.json` has none (without either, land that dips below 0 gets water at 0); `"names": {"WeirLoft": "The loft"}`, what a door is called; `"props": "arg"` (or `imp`, `dun`, `poo`), the make the stand-in things wear; `"hour"` on one view; `"at": [180, 0]`, where this scene's own metres begin, when its `centre`, `start` and outdoor `views` are written from its own nought.

World turns are clockwise, as the game keeps them, and so are those of `interactions.json`; turns in a room are counter-clockwise: change the sign where one is written from the other. Each row of a room's `refs` has `mesh`, `position` and `yaw`, or the room is drawn empty. The models of a room may be placed in metres with their turns counter-clockwise, or wholly in the game's form, in its units with their turns clockwise; its `bounds`, always in metres, say which. In metres, write `"ref_frame": "metres-ccw"` in the room too, and keep every `yaw` of its `refs` counter-clockwise like the rest of the room: the walk over its solids (`lite/walked.py`) goes by that field, and without it reads game units and clockwise turns. A room's water is `water`, one level, or `waters`, each with `outline` and `level` in metres.

## Held things

No file or picture of the game is in this repository, and none on a page made with this command alone: each held piece stands as our own model of its kind (`viewer/explorer/props.py`) at its measured size. So judge a room's arrangement and light here, never the look of a held piece. A thing nobody drew yet is listed as `no prop of its own` with what stands for it: that is no fault of yours.

`--library DIR` takes the models of the held things from a folder outside this repository, for one who owns them and shows them to nobody else (`viewer/explorer/library.py` says its form). Each thing then stands as the library's model, at the pose the room gives it. What the library has no model of is a plain grey block of the measured size, and the packer counts both. Nothing of such a folder, nor a picture drawn with it, may be committed here.

Goods with `items` lie as those things. Without `items`, the words of `why` choose them.

## The visitor

He is the game's own player, in metres of 70 units: eyes 1.72 m above the feet, 1.707 m tall, 0.59 m wide, and he steps up 0.45 m. So a way he cannot pass here is one the player cannot pass in the game, and the cure is a higher lintel. `node viewer/explorer/low.js work/explore/show-<name> <scene>,<scene>` floods every space of a packed scene with that body and with one of chest height, and tells each way that only the low one gets through: where, how much is clear under the solids, and how much floor is shut off.

In water deeper than 1.15 m he swims where he looks. Space and Q, or the buttons `Up` and `Down`, take him up and down, and a door under water opens like any other.

## What a complaint means

| It says | Do |
| --- | --- |
| `no anchor` | Give `"anchor"` in `draft/counts.json` |
| `lie on one another` | Two scenes have one centre: give the city's metres, or each its `at` |
| `nothing placed stands within ...` | `centre` is not in metres from the anchor, or the anchor is wrong |
| `the build of ... stopped before it was done` | The last build wrote nothing or half: read its last lines, cure it, build again |
| `placed, but no model of that name` | The build is older than `refs.jsonl`: build again |
| `no door of X is joined` | The slot in `room.json` is not in `interactions.json`: make it the same, or write `partner` |
| `leads out of the scene, so it stays shut` | Add the room it leads to to `rooms`, if a visitor should go there |
| `nobody can stand there` | No solid under the arrival: a floor without collision |
| `one falls through` | A gap in the floor's solids near that door |
| `one is shut in` | Something solid stands in the doorway: a leaf's own box, a wall, a piece of furniture |
| `it is not offered to one who stands before it` | The arrival is over 2.8 m from the door or on another level |
| `one comes to stand ... m from where the door says` | The arrival's height is not the floor's. Under water one stays at the depth the door gives |
| `goods ... gives no place here` | `on` names a piece or a reserve that is not in this room |
| `has no light of any kind` | Give the room its `fires`, `lights` or `windows`: nowhere a player walks is black. Where the dark is meant and the visitor brings his own torch, write `"visitor_light": true` in the room |
| `the view ... is ... black` | The eye stands in a wall, the room's models are not where its `bounds` say, or no fire, lamp or daylight row reaches it |
| `the sheet ... is not in draft/Data` | Pack the sheets again |
| `MB, over the 30` | Make the radius smaller, or show fewer rooms |

## The walk on a phone, a tablet and a computer

The owner walks these scenes on a folding Android phone and on a Mac, and the picture is the same on both: the same sheets, maps, shadows, mirror and distance. Nothing in `explorer.js` asks what machine it is on to draw less, and nothing lowers the picture by itself when frames come slowly. What it may do is let go of what is not needed: a sheet's unpacked copy as soon as the card has it, the models' copy in memory, and everything of a scene when he leaves it. A change that makes it faster is held against the old picture, view by view, at one moment of the water (`waterClock(12)`).

- **Pixels**: one and a half for each of the page's, and on a small screen up to the screen's own, as long as the whole picture stays within 3.3 million.
- **Hands**: the stick, the round buttons and `More` come with the first touch and go with the first key or mouse button, so a machine that has both works by both. Each target is 44 pixels or more. Every finger is followed by itself: one walks, another looks or jumps.
- **A fold, a turn, a new window size** changes the canvas in the same frame, with nothing loaded again and the thumb still on the stick. An upright screen sees higher and lower, so that it is not a slit.
- **The card lost** (the device has taken its graphics back): a message and a button that loads the scene again where he stood. The object that `open` gave goes on working.
- **Left while loading**: `signal` ends the loading.
- Pointer lock and full screen may be refused in the frame the page lives in: dragging always turns the view.
