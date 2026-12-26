# Build at Skyrim's cost: one page for builders

How it looks comes first. Cost is met by where the triangles go, never by a plainer thing. The full tables are in [Skyrim asset methods](skyrim-asset-methods.md).

## What costs frame time

Gideon was walked in the game at the same spots before and after its streets were joined and cut. Milliseconds a frame at 1080p. A fault in one of the game's own shader files, cured since, added about 11 ms to every frame of this table: read the differences, not the figures. Draws and triangles are the city's own in that view, counted from the files.

| View | Before: draws, triangles, ms | After: draws, triangles, ms |
|---|---|---|
| Coach Gate, looking in | 10,252, 46.5 M, 50 | 626, 4.3 M, 27 |
| Castle court | 10,313, 46.0 M, 40 | 665, 4.2 M, 27 |
| River side | 10,731, 46.3 M, 65 | 664, 4.2 M, 29 |
| Outside, south | 12,644, 56.1 M, 71 | 680, 4.7 M, 36 |
| Blackwood Way, day | 5,354, 25.8 M, 44 | 372, 2.6 M, 31 |
| Blackwood Way, night | 5,354, 25.8 M, 34 | 372, 2.6 M, 34 |
| South spot, back turned to the city | 162, 0.5 M, 25 | not walked again |

- Measured: after the cut the graphics card was 41 to 56 in 100 busy in every street, so it is not the limit there. A draw costs up to 3.6 ms a thousand, a triangle up to 0.85 ms a million. **Draws, materials and lamps are what to save. Triangles that show are cheap.**
- Measured: with the city behind you 25 of those milliseconds are still spent, so the city adds 2 to 11 ms.
- Measured: at night the cut saved nothing. A joined block is touched by 8 lamps on average, where a single piece was touched by 2, and 48 in 100 of the block shapes are touched by more than 4.
- Measured: Skyrim's five walled cities have 2,099 to 2,890 draws, 0.54 to 0.92 M triangles, 280 to 364 textures and 20 to 34 lights in their heaviest view, with everything in it, and no lamp outdoors that casts a shadow.

## The budget

**Every place runs as well as the two best places we have walked: Jal-Veesa and Helstrom, at 60 frames a second.** Measured there with the frame cap off: 12.4 ms a frame in the middle of a walk through Jal-Veesa, 15.4 through Helstrom, where 16.7 is 60 frames a second. At the cap, facing Jal-Veesa's heaviest view, the thread that pays for draws was 85 to 88 in 100 busy and the graphics card 67 to 68. So the budget is that view with the room left over, and Helstrom's lamps (61 in one of its views) and leaves as they are:

| In the heaviest view | Everything placed | Of that, your kit |
|---|---|---|
| Draws, once we have joined what stands close together | 1,750 | 750 |
| Triangles | 1.45 M | 1.0 M |
| Lit lamps | 60 | 40 |
| Lamps outdoors that cast shadows | none | none |
| Layers of leaves, cloth and other cut-out cards over the picture | 90 | |
| Textures | 330, 2048 at most | 90 |

Counted on 25 December with everything in them, dressing, lamps and the world's own plants included, as our side builds them:

| Place | Draws | Triangles | Lamps | Layers |
|---|---|---|---|---|
| **Jal-Veesa, the bar** | 1,516 | 1.00 M | 12 | 7 |
| **Helstrom, the bar** | 1,740 | 0.97 M | 40 | 89 |
| Tsonac | 1,634 | 1.42 M | 29 | 33 |
| Ysan | 657 | 0.39 M | 10 | 1 |
| Gideon, over it in triangles | 1,619 | 2.34 M | 58 | 3 |

`python tools/handover.py check <city>` fails while an export is over the budget, so that a place is inside it when it is handed over and never cut afterwards.

**A small place has room to spare, and spends it on its looks.** A hamlet, a landing or a camp stands alone in its view: up to 250,000 triangles outside and 12 sheets of its own cost it less than a quarter of a millisecond. Its few great things (a giant, a flower, a house, a cave's walls) carry `big` and may take up to 40,000 each, as Skyrim's own largest buildings do. A smaller figure in an older brief gives way to this. A thing that reads as basic is never left so to save triangles.

## What you do while modelling

| | Skyrim | Gideon now | Your rule |
|---|---|---|---|
| Triangles, whole city, heaviest 25 cells | 0.91 to 0.98 M, everything in it | 4.97 M, kit alone | 1.0 M for the kit |
| Draws, the same | 2,778 to 3,477 | 914, kit alone | 1,500 for the kit before we join it, 750 after |
| One building from outside | 5,091 at the middle, 39,493 at most | up to 610,083, one roof | 5,000 to 15,000; a landmark 40,000 |
| One kit piece | 284 to 1,583 | 9,740 at the middle | 300 to 1,500, never over 6,000 |
| Paving, for each m2 seen from above | 1.0 in Solitude, 3.3 in Whiterun; its steps 7.8 | 18.1 | 4; steps 8 |
| City wall, for each metre of its run | 52 to 60, towers and caps in it | 432 | 60 |
| A tower on the wall | 1,564 | 14,287 | 1,600 |
| Timber docks, for each m2 of all surface | 7 to 10 | 19.1, the whole port | 9 |
| Stone quay, terrace, platform, bridge, for each m2 of all surface | 0.9 to 2.6 | | 2.6 |
| Shapes on a building, one a material | 9 at the middle | 4 to 14 a piece | 9, a landmark 15 |
| Textures, whole city | 304 to 338, 437 to 540 MB with dressing | 84, 576 MB | 24 pairs outside, 10 more inside; 2048 at most |
| Texture pixels a metre | 481 to 644 | 1,170 | 450 to 650 |
| Street lamps with a light | 24 to 30 a city, never nearer than 8.4 m | 102, two of them 2.2 m apart | model any number; mark the glass (below) |

1. **Triangles go to the outline.** Spend them where a shape shows against the sky or the next wall, and where a hand or foot meets it. Anything standing out less than 3 cm is the normal map's: grain, mortar, nails, tool marks, small chamfers.
2. **Size on screen decides.** At 1080p a 1 cm detail is about 1 pixel at 10 m. If nobody can stand within 10 m of it, 1 cm of relief is wasted. Halve the detail for each doubling of the nearest distance.
3. **A flat face is two triangles**, whatever its size. Rows of small alike things (tiles, reeds, wattle, bars) are one textured plane with real edges at the rim.
4. **Leave out what nobody can see**: backs of boards, undersides, the frame inside a closed house.
5. **Share sheets.** One material is one draw. Choose the city's sheets first, then nine for each building. Small materials share one sheet.
6. **Normal maps are painted or made once for a tiling material** and used across the city. Never bake a high model onto one building: it needs a sheet of its own, and it takes hours.
7. **Bake only shade and damp, into vertex colour**, at export. Never bake sunlight, lamplight or a cast shadow into anything.
8. **See-through cards are tested, not blended**, and few deep. Ten layers of leaves are drawn ten times.
9. **Lamps.** Give lantern glass and window panes a material of their own, so they can glow without a light. A light goes only where the street needs one, at least 8.4 m from the next outdoors. No spot is reached by more than 6 and no shape by more than 4. No lamp outdoors casts shadows. A room has one light a fixture: 9 at the middle for a home.
10. **Closed is closed.** No missing face in a wall, roof or paving. A gap hidden behind another piece today shows when that piece is cut.
11. **A far model** for anything outdoors over 7 m: a seventh of the triangles or fewer.

**Count as you model, not at the end.** `kits/core/lite/cost.py` counts a place as the game loads it, in seconds, and says each model that is over by its key. Run it on the pieces you changed, before you place them, and on the whole before each push:

```
python kits/core/lite/cost.py <city> <model> <model>     # these models only
python kits/core/lite/cost.py <city>                     # the heaviest view and the heaviest 25 squares, and what makes them
```

`nif.write` writes the numbers it reads (`draft/cost.json`) with every export. In memory, before any export: `cost.report(cost.scene(pieces, refs, lights, eyes))`. A few landmarks and whole buildings carry `big=True` in their row to `nif.write`. The limits are in `kits/core/lite/limits.json`. `python tools/register.py check <kit> --here` runs it too.

**Gideon is the one known exception.** Its kit has 1.6 M triangles in its heaviest view, and 2.34 M with everything placed: 119 of its buildings stand in one view, where all of Solitude has 17, and its streets see twice as far (9 in 10 of the longest sight lines are under 331 m, in Solitude under 160). The excess costs under 0.8 ms a frame by the walk of 23 December. The next walk of the game decides: if Gideon runs slower there than Helstrom and Jal-Veesa, its blocks are cut. Every new city is made inside 1.0 M for its kit and 1.45 M in all.

## A room's shell

**A room is built from the game cut, never from the master.** `kits/core/fabric.py` holds every piece at three costs. The master has each board's bevels, grain steps and nail heads as triangles, for editing. The game cut leaves those to the normal map. The lean cut also straightens slight bends and gives round things fewer sides. All three have the same solids, sockets, floors, walls and openings.

| | From the master | The game cut | The lean cut |
|---|---|---|---|
| A home (`Home25`), its shell | 1,140,018 | 99,191 | 39,951 |
| The council mansion, its shell and all its parts | 4,123,205 | 998,207 | 268,888 |
| How far the seen faces move, 995 points in 1,000 | | under 0.5 cm, a reed lodge's 1 cm | under 1.7 cm, a reed lodge's 2.4 cm |

- **A room takes the game cut.** It is seen and furnished from a step away, so its faces must stay true. A reed lodge cut lean lost wall that its furniture leans on.
- **Lean is for the pieces of a room that is still over**, and only for those measured to move little: `roomkit.LEAN`. They are the mansion's ceilings, lamps, plain walls, flues and spans, and the gaol. Its floor stones were lean until a reader, shown both without being told which was which, missed their pale joints: a floor is seen close, so it keeps its bevels. Outdoors, where nobody stands so near, `district.py` cuts everything lean but the doors.
- `roomkit.light_cut()` asks for this. `roomset.py` calls it by itself, for trials and exports alike, and `cities/gideon/interior/draw.py` draws what it gives. A new tool that builds rooms calls it before its first piece.
- `KIT_PROFILE=source` gives the master for editing. `export.py` refuses to make game files of it.
- **Small pieces are joined.** `roomkit.joined` makes one block of what stands in a bay and storey, with every face and solid where it was: the mansion went from 1,678 draws to 539. Skyrim's room shells have 292 at the middle and 1,085 at nine in ten.
- The bar is Skyrim's 246 rooms, furniture included: 177,000 triangles at the middle, 200,000 to 500,000 for a palace. Furniture is about 37,000 of a home, so its shell stays under 140,000. `roomset.py --export` names a room over 177,000 and stops at 500,000 (`kits/core/lite/limits.json`, `room`).
- Flat things of two colours are cut side by side in one plane, not stacked a millimetre apart, and that plane stands 6 mm off what it lies on. The relief step bends a big face and a small one up to 4 mm apart, and the lower one comes through.
- Before a new cut of a room is handed over, compare its solids and sockets with the old one's, and measure how far the faces seen from its routes have moved.

## What our side does, so you do not

- Joins every fixed piece in 40 m of ground into one model, and the fixed dressing of each 20 m of ground into another. Keep your pieces small and separate, with stable ids. Doors, fires, plants that sway, things a player takes and lamps are never joined: each is a draw or more of its own, so a door leaf is one sheet, or two with its iron.
- Cuts each piece to the nearest place a walker can see it from, then proves by a million sight lines that no hole opened. This rescues a heavy model at some risk; a right-sized model passes through unchanged.
- Halves textures over 2048, chooses which lamps carry a light, sets their strength by the hour, and places occlusion planes and the far landscape.
- Makes the walking mesh from your collision.

## Shared cuts that cost nothing to the eye

- `Fabric.LEAN` (`kits/core/fabric.py`): a city sets it on its game export, as a function of the piece's key. Worn edges under 3 cm, nail heads, thin turned pieces and small arches are then left to the normal map, and a turned outline loses the stations that move it less than the slack. It is off until a city sets it. Never set it for a door leaf, a gate or a window (`tests/test_lean.py`).
- `Fabric.EASED`: the pieces whose worn edges are what draws their courses. They are cut lean and keep that edge.
- `tools/paint_sheets.py` with `kits/materials/baked.py`: a roof's or a thatch's small relief is painted into its sheet once, in seconds, and the model carries the large shape only.
