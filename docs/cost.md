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

**The target is the frame rate of our two best places, Jal-Veesa and Helstrom.** What a session can count without the game is what stands in one view, and the limit is the smaller of two measures: what Skyrim's own artists put in the heaviest view of each of the five walled cities (Solitude, Whiterun, Markarth, Riften, Windhelm; everything in it but grass and people), and what those two places of ours leave room for at 60 frames a second.

| In the heaviest view | Skyrim's five cities | A place of ours, all in it | Of that, your kit |
|---|---|---|---|
| Triangles | 543,595 to 920,295 | 920,295 | 529,000 |
| of these, buildings, walls, paving and rock | 180,000 to 404,000 | | 404,000 |
| of these, furniture, wares and other dressing | 32,000 to 125,000 | | 125,000 |
| of these, plants | 70,000 to 162,000 | | 162,000, climbers alone |
| Draws, once we have joined what stands close together | 2,099 to 2,890 | 1,750, the room our two leave | 750 |
| Textures | 280 to 364 | 330, the same; 2048 at most | 90 |
| Lit lamps | 20 to 34 | 60, as Helstrom has | 40 |
| Lamps outdoors that cast shadows | none | none | none |

**No model is written over the limit of its kind.** `nif.write` counts each one before it writes anything and stops the export with its name. The kind stands in the model's row, `kind='ware'`; a row that says none is a piece of a kit, and `big=True` is a building.

| Kind | Triangles at most | Sheets at most | Skyrim's own |
|---|---|---|---|
| piece of a kit (no kind) | 6,000 | 9 | middle 284 to 1,583 by set, nine in ten under 1,571 to 8,608 |
| `building` | 40,000 | 15 | middle 5,091, nine in ten under 15,285, the most 39,493 |
| `room`, a home's shell | 40,000 | 15 | middle 39,389 |
| `hall`, the shell of a hall or palace | 190,000 | 30 | nine in ten under 190,874 |
| `furniture` | 4,932 | 7 | nine in ten, middle 826 |
| `ware`: goods, clutter, gear | 2,228 | 4 | nine in ten, middle 516 |
| `plant` | 1,794 | 2 | nine in ten, middle 257 |
| `rock` | 3,968 | 4 | nine in ten, middle 1,260 |
| `tree` | 3,269 | 5 | nine in ten, middle 498 |

Three gates count it for you, and no hand-over passes over them: `nif.write` (each model), `python tools/export.py push` (each model and the whole view) and `python tools/handover.py check <city>`.

**Three cities were made before this limit**, when the kit's share of a view was 1,000,000: Gideon (1,600,000), Thorn (674,587) and Tsonac (596,845). Their own figures stand under `places` in `kits/core/lite/limits.json`. They only fall, and no place is added there.

**A small place has room to spare, and spends it on its looks.** A hamlet, a landing or a camp stands alone in its view: up to 250,000 triangles outside and 12 sheets of its own. Its few great things (a giant, a flower, a house, a cave's walls) carry `big` and may take up to 40,000 each, as Skyrim's own largest buildings do. A smaller figure in an older brief gives way to this. A thing that reads as basic is never left so to save triangles.

## Before the first model: share the view out

1. On the massing plan, stand at each way in, each square and each long street, and count the buildings in the widest look. `cost.py` says the number too once anything is placed.
2. Divide 404,000 by that number. That is what a building has, its walls, roof, trim, openings and the paving at its foot together: 40 buildings in one look are 10,000 each. Skyrim's own middle building is 5,091.
3. Give the few that make the outline more, and take it from those that stand behind them. Write each building's figure beside it in `order.json`.
4. Where the share comes out under 5,000, change the plan and not the modelling: turn a street, close a view with a gate or a wall, or let a row of houses be one building.
5. Do the same with the 125,000 for wares over the stalls, yards and quays in that look.

## What you do while modelling

| | Skyrim | Gideon now | Your rule |
|---|---|---|---|
| Triangles, whole city, heaviest 25 cells | 0.91 to 0.98 M, everything in it | 4.97 M, kit alone | 0.98 M, and 529,000 in one view |
| Draws, the same | 2,778 to 3,477 | 914, kit alone | 1,500 for the kit before we join it, 750 after |
| One building from outside | 5,091 at the middle, 39,493 at most | up to 610,083, one roof | its share of the view (above), 5,000 to 15,000; a landmark 40,000 |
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
5. **Share sheets.** One material is one draw. Choose the city's sheets first, then nine for each building. Small materials share one sheet. `kits/core/lite/strip.py` puts small tiling sheets on one at export, with no change to the models or the look (Tsonac: houses from 11 sheets to 9).
6. **Normal maps are painted or made once for a tiling material** and used across the city. Never bake a high model onto one building: it needs a sheet of its own, and it takes hours.
7. **Bake only shade and damp, into vertex colour**, at export. Never bake sunlight, lamplight or a cast shadow into anything.
8. **See-through cards are tested, not blended**, and few deep. Ten layers of leaves are drawn ten times.
9. **Lamps.** Give lantern glass and window panes a material of their own, so they can glow without a light. A light goes only where the street needs one, at least 8.4 m from the next outdoors. No spot is reached by more than 6 and no shape by more than 4. No lamp outdoors casts shadows. A room has one light a fixture: 9 at the middle for a home.
   A long floor can meet five lights even where they never overlap. Count each light once if its sphere meets any triangle of the shape. Testing the box of each triangle gives a safe upper bound. If necessary, divide the floor along its existing joints. Assign each triangle and each solid to one side by its centre, keeping both placements at the old origin. Check again after the cut.
10. **Closed is closed.** No missing face in a wall, roof or paving. A gap hidden behind another piece today shows when that piece is cut.
11. **A far model** for anything outdoors over 7 m: a seventh of the triangles or fewer.

**Count as you model, not at the end.** `kits/core/lite/cost.py` counts a place as the game loads it, in seconds, and says each model that is over by its key. Run it on the pieces you changed, before you place them, and on the whole before each push:

```
python kits/core/lite/cost.py <city> <model> <model>     # these models only
python kits/core/lite/cost.py <city>                     # the heaviest view and the heaviest 25 squares, and what makes them
```

`nif.write` writes the numbers it reads (`draft/cost.json`) with every export. In memory, before any export: `cost.report(cost.scene(pieces, refs, lights, eyes))`. The limits are in `kits/core/lite/limits.json`. `python tools/register.py check <kit> --here` runs it too.

## What our side does, so you do not

- Joins every fixed piece in 40 m of ground into one model, and the fixed dressing of each 20 m of ground into another. Keep your pieces small and separate, with stable ids. Doors, fires, plants that sway, things a player takes and lamps are never joined: each is a draw or more of its own, so a door leaf is one sheet, or two with its iron.
- Cuts each piece to the nearest place a walker can see it from, then proves by a million sight lines that no hole opened. A kit made to its budget passes through unchanged: this is no plan for a heavy one.
- Halves textures over 2048, chooses which lamps carry a light, sets their strength by the hour, and places occlusion planes and the far landscape.
- Makes the walking mesh from your collision.

## Shared cuts that cost nothing to the eye

- `Fabric.LEAN` (`kits/core/fabric.py`): a city sets it on its game export, as a function of the piece's key. Worn edges under 3 cm, nail heads, thin turned pieces and small arches are then left to the normal map, and a turned outline loses the stations that move it less than the slack. It is off until a city sets it. Never set it for a door leaf, a gate or a window (`tests/test_lean.py`).
- `Fabric.EASED`: the pieces whose worn edges are what draws their courses. They are cut lean and keep that edge.
- `tools/paint_sheets.py` with `kits/materials/baked.py`: a roof's or a thatch's small relief is painted into its sheet once, in seconds, and the model carries the large shape only.
