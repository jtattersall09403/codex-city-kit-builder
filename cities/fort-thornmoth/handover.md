# Fort Thornmoth, outside and inside: hand-over

Commit: the one this file is in, on `build/fort-thornmoth`. Everything is made by code; the models are not committed.

## Make the files

Prerequisites as in [docs/handover.md](../../docs/handover.md). `NIFLY` names the folder with `build/libnifly.a`.

```
cd cities/fort-thornmoth/build
python records.py --models      # records, models, sheets, far models: 1 min 40 s; the first run also paints and shades the sheets
python outdoors.py             # the dressing of the five outdoor spaces: 8 s
cd ../interior
python make.py check           # every room's ways, doors and fullness: 11 s
python ../build/buildings.py   # ../buildings.json: the four houses and their nine doors, in Thorn's form
python make.py export          # the rooms' records and models: 42 s
```

Models and sheets go to `work/Thornmoth/Data`, in `Argonia\Thornmoth`, named `ARGFtm...`.

## What to expect

| | Outside | Rooms |
| --- | --- | --- |
| Placements | 201, and 24 dressed things in `draft/outdoors` | 243 in four cells |
| Models | 85, and 46 far models | 126, among them the pike stand and the oar rack of the yards |
| Triangles | 148,769, and 952 in the yards' three made racks | 166,189 in the models; 69,211 to 76,183 a cell |
| Texture files | 25 for 12 sheets | none of their own: all are the outside's sheets |
| Doors | 11: 9 entries and 2 gates that stand open | 12: the 9 entries' other sides and 3 iron gates |
| Model files | 85 in `work/Thornmoth/Data`, 46 far ones in `work/Thornmoth/LOD` | 126 in `work/Thornmoth/Data`, folder `rooms` |
| Collision | 305 boxes, 914 hulls, laid under the drawn faces | 190 solids of the shells, and each piece's own |
| Lamps | 12 and the forge fire; 8 cast light; 4 rows of chimney smoke | 22, one light a fixture; 4 hearths among them |
| Rooms | | 5 in 4 cells: the captain's house and the room over the gate share `MothCaptain` |
| Plants | 885 rows for the game's own | |

Exact figures are in `draft/counts.json` and `draft/rooms/counts.json`.

## What is built that differs from the records

| Thing | Count | Spot |
| --- | --- | --- |
| New door slot `MothCaptain.gate.door`, from the wall walk into the room over the east gate | 1 | outside in `draft/interactions.json`, inside in `draft/rooms/interactions.json` |
| A passage in the wall joins the captain's house and the gate room, so both are one cell | 1 | `MothCaptain` |
| New spots: `fort-toll.night-cart`; `fort-garrison.captain, .pupil, .west-night, .lookout, .shelf, .walk, .bell` | 8 | `draft/spots.json` |
| Spots with their ids kept but their place changed: `fort-jetty.watchman` (1.4 m along the new jetty), `fort-services.workbench, .shrine, .grindstone` | 4 | `draft/spots.json`. The bench and the stone are at the smithy between the south ranges |
| Not ours, left with Thorn: `fort-road.city-end`, `fort-road.south-end` | 2 | Thorn's draft |
| Thorn's own fort (`cities/thorn/build/fort.py`) is replaced whole by this one. Nothing in `cities/thorn/` was changed | | Take Thorn's fort out of its draft when this goes in, or both stand in one place |
| The land inside the box | 1,755 changed heights | `draft/land.npz`, laid over Thorn's land inside x -292 to -176, y -92 to 24 |
| `buildings.json` of the fort's own, in the form of Thorn's, which leaves the fort out | 4 houses, 9 doors | written by `build/buildings.py`; `tests/test_fort_thornmoth.py` holds rooms, doors and furniture to it |
| A hearth in every house, a chimney over each, racks and stands in rooms and yards | 7 kinds of piece | rows in `furnish.json`; flames and smoke in `fires` |
| Three garrison banners held | 3 | `draft/reservations.json`; a reed pennant hangs there until the banner is made |

The wall's outer foot, the yard at 10.29, the outlines, floors and door ids of the ranges, the road's line, the quay and the mooring stand where the brief has them.

## Cost against the budget

| | Has | May have |
| --- | --- | --- |
| Outside, triangles | 149,721 with the yards' made racks | 150,000 |
| Sheets | 12, four its own (`bond`, `court`, `reed`, `spar`) | 12, six its own |
| Draws of the fort, once joined | 66 | 200 |
| Lamps outside | 12, and the forge fire | 12 |
| Largest model | under 6,000 triangles and 9 sheets | 6,000 and 9 |

`python kits/core/lite/cost.py fort-thornmoth` says "inside the limits". The fort is close to its triangle limit: a later addition needs something taken out.

## The studies beside the build

| Study | Build | What still falls short |
| --- | --- | --- |
| [From a boat](studies/afar.jpg) | [boat](progress/seen/boat.jpg) | The hive, the unlike towers, the covered stair, the quay and the shed are there. The crag is lower and broken by turf, where the study has one sheer rock face; the south-east tower is square where the study's is round. The heights are fixed by the brief. The jungle is the game's own plants and is not in these pictures |
| [Up the jungle road](studies/approach.jpg) | [jungle](progress/seen/jungle.jpg) | The road is tidy setts where the study has mud, ruts and puddles, and no cart stands on this side. The bank is boulders, with no wattle |
| [The toll gate](studies/gate.jpg) | [toll](progress/seen/toll.jpg) | The room over the gate is stone on corbels, not a timber room that leans out. The wall is more even than the study's, with fewer patches and stains |
| [The arms store](studies/inside.jpg) | [arms store](progress/seen/MothArms_counter.jpg) | The racks are full, as asked. The daylight in stripes through the reed screen is missing from this view, and the floor is cleaner than the study's |

Every part has one picture in [progress/seen](progress/seen), and what the readers said of each is in `draft/seen.json`.

## Left at 90

Small faults, none of them broken:

- **Cliffs and land**: small triangles of turf show at the foot of the rock; the cut edge of the road is too straight in places.
- **Quay and shed**: the slip timbers stop just short of the rollers; the mud panels are plain.
- **Thatch**: the lips of the courses are even, seen close.
- **Beams**: the adze marks repeat at one step along the longest ties, and the beam beside each stair opening ends in a plain cut.
- **Racks**: the swords and spears hang in one pose, as an issue rack does; the blades look dull in the preview's light.
- **Floors**: clean, with no worn track where people walk or drill, and wide stretches stay open in the lofts.
- **Lanterns**: the panes and the base are blank white in the preview; the game's own lamp is meant to stand there.
- **Arches between the rooms**: the inside face is flat beside the deep-cut ring.
- **Beds**: the drop of a blanket is straight, with no hem.

## Not checked here

The made models are on two branches, each with the commit it was made at and the hash of every file: `export/fort-thornmoth` has the outside, its far models (`Data/LOD`) and all sheets; `export/fort-thornmoth-rooms` has the rooms, which use the outside's sheets. Both are sent by `tools/export.py push`.

The wall walk is open all round for a body of .22 m radius, by measure; it is 0.44 m wide at its narrowest.

Nothing has been loaded in the game: collision, the ways of people, doors in both directions, light and frame time are for the intake to see. The pictures are the preview's.
