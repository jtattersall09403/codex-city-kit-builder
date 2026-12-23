# Materials and methods every kit shares

Read this page before you paint a sheet, write a mesh helper or set up a render. It gives one recipe for each problem that every city has, the file that does it, and what it costs. **Use the file named here and give it your city's own settings. Do not write your own.** If yours looks better, put it here in place of the old one.

This page owns the craft. [Skyrim asset methods](skyrim-asset-methods.md) owns what Skyrim itself does and costs. [The light kit](light-kit.md) owns the order of work, the budgets and the hand-over to the mod.

It was made on 23 December 2026 by painting every sheet of the four city sessions and Gideon side by side at the same scale, under the same light. The pictures are linked in each row.

## Sharing the code without sharing the look

Every place must look and feel unique, inside and out. A recipe here is a way of making a surface, not a surface. Each takes the kind of stone or wood, its colour, how it was worked, its age and its climate. Two cities that import the same file must still be told apart from one square metre of wall. Three timbers from one recipe prove it for wood: [Gideon, Thorn and Tsonac](images/materials/recipe-wood.jpg).

What must stay your own: the outline of the buildings, the wall's build-up from foot to roof, the ornament, the colours, the way stone and wood are worked, and what the place is weathered by.

## The recipes

| Problem | Use | Why this one | Cost |
| --- | --- | --- | --- |
| Timber: boards, beams, cut ends | `kits/core/sheets/wood.py`, `timber(Wood(...))` | Gideon's growth rings, knots and drying cracks were the most convincing of five attempts ([compared](images/materials/compare-wood.jpg)). Here they share one sheet, so a timber house is one draw | 1 sheet of 1024, 6 to 17 s to paint |
| Dressed stone in courses | `kits/core/sheets/stone.py`, `_masonry` and `ashlar` | A real stone grain is cut afresh for every block, so no two match ([compared](images/materials/compare-stone.jpg)) | 1 sheet of 2048 |
| Rubble, flagstones, basalt, comb-chiselled slabs | The same file: `rubble`, `flags`, `basalt`, `slab` | As above | 1 sheet each |
| Plaster and limewash | `plaster` in the same file | Close grain and a slow change of tone. Large worn patches with hard edges are what makes a wall read as blotchy: put big stains in vertex colour instead ([compared](images/materials/compare-plaster.jpg)) | 1 sheet of 2048 |
| Painted friezes, carved bands, fret | `kits/core/sheets/trim.py`, `trim` and `relief` | Paint worn off the raised edges, with the carving in the normal map. A whole city's bands fit on one sheet | 1 sheet of 2048 |
| Packing sheets for the game | `kits/core/lite/dds.py`, `pack` | Averages colour in linear light, keeps leaves from thinning with distance, and turns the normal map the right way up | 16 s for a city of 11 sheets, 2048 mostly |
| Pieces as meshes with materials | `kits/core/lite/mesh.py`, `parts.py` | Metres, UVs, vertex colour, collision boxes and hulls in one type | None |
| Shade in corners and under eaves | `kits/core/lite/shade.py`, `place` | Written into vertex colour, so it adds no texture and no draw. It remembers its work and asks again only for pieces that changed | Seconds |
| Collision | `kits/core/lite/collide.py` | Convex solids made from the real shape, not from its bounding box | A few solids a piece |
| Looking at the work | `kits/core/lite/show.py` outside, `inside.py` in rooms, `zoom.py` for close tiles | One light and one exposure, so two cities can be judged together. Leaves and cloth let light through | Seconds a view |
| Writing the game's models | `kits/core/lite/nif.py` | Owned by the light kit | None |

## Lessons that cost somebody time

* **Wood grain runs along the member.** Up a post, along a beam, along a board. Wrapping boards round a post is the first thing an eye rejects. In `wood.py` the grain always runs along U.
* **Cut ends need their own picture.** Side grain on the end of a beam looks like cardboard. Use the `end` row.
* **Green runs down in the game's normal maps.** Measured on 271 of Skyrim's own: 242 run down, 23 up, and 6 could not be told. Blender wants the opposite. A sheet packed the wrong way is lit from below and every joint stands out like a ridge. `dds.pack` now measures which way your folder was painted and turns it for you. It stops if a folder mixes the two.
* **An even dark outline round every stone reads as a cartoon.** Vary the joint's width, let some stones touch, and break the corners.
* **Put weather in vertex colour where it belongs to the building.** Damp at the foot, soot over a hearth and a run below a sill all have a place, and a tiling sheet does not know it. Put only what is true of every metre in the sheet: grain, pores, small chips.
* **Leaves that look black are lit from one side only.** Let the material pass light through in the render, and point leaf normals up and outward from the plant.
* **Repeat shows at a distance before it shows up close.** Look at any sheet laid three by three before using it. One strong mark, such as a crack or a white stone, gives the repeat away.
* **Do not judge brightness or window glow in our renders.** Judge shape, material and proportion here. Light is judged in the game.
* **A Hist tree is never made in a kit.** Leave a stand-in. The mod puts its own Hist there.

## How a lesson gets here

1. Each session keeps one file on its own branch, `lessons.md` in its own build folder (such as `cities/thorn/build/lessons.md` and `cities/thorn/interior/lessons.md`). Add a row the moment something works after it first failed, or when you find you are writing something another city must also need.

   ~~~md
   | Date | Problem | What failed | What worked | File and function | Cost | Picture |
   ~~~

2. The lesson keeper in the skyrim-argonia project reads every city's file, moves what is general into `kits/core` and this page on main, and says so in one comment on each open city pull request.
3. Merge or rebase onto main when a comment says something you use has moved. Where the same file was added on both sides, take main's copy.
4. When a city is finished, its last commit empties its lessons file into this page.
