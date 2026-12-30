# Handover: lilmothiit

Written on 30 December 2026 for a session of the same kind that has the Fal tools, by the lead's order of 13:35. The lane is not finished and nothing is merged into main.

## Done

- **Requirements**: `requirements.md`, written by `cities/show-lilmothiit/requirements.py` from its own table. The five scenes' `covers` lists name all 44 parts the kit answers for. That is a count of what the lists claim; nobody has yet looked each part up in a picture.
- **The kit**, `kits/lilmothiit-den/`: `den_form.py` (chambers, runs, niches, ledges, the snap rule), `den_turf.py` (domes, leaf roofs, ridges), `den_fit.py` (mouths, doors, charms, kites, paintings, hearths, beds, shelves, jars), `den_lake.py` (the lake people's stilt houses, decks, half-dome fronts, stone doors), `den_wild.py` (pit lips, backbone, plates, bamboo, shored door), `den_stock.py` (sheets, looks, skins), `den_paint.py` (20 sheets).
- **Library**: `kits/core/sheets/wild.py` (shell, glowing mould, big leaves, bone) with rows and pictures in `solved.json`. `tools/solved.py` now also reads a kit folder that the city's code uses. `craft.bind` and `craft.turns` take a colour as well as a number.
- **Five scenes**, in `cities/show-lilmothiit/`, outsides, rooms and outdoor spaces built and furnished: `s_den.py` (den village, warren), `s_kites.py` (kite hall), `s_shell.py` (shell pits), `s_lake.py` (Blackrose landing, tavern, half shop), `s_mould.py` (mould halls, backbone passage). Marked for review: den, kites, lake.
- **Export**: 165 models, about 345,000 triangles, inside the limits by `cost.py` (heaviest view 67,908 triangles, 31 draws joined). `solved.py check` and `furnished.py check` pass. `register.py check --here` does not: its lines are at the foot of this page.

## Half done, in this order

1. **The explorer** (`python tools/explore.py show-lilmothiit --all --pictures --walk`). It packs with no complaint. The walk's counts: den-village: 4 doors walked, 14 faults; kite-hall: 2 doors walked, 3 faults; shell-pits: 4 doors walked, 14 faults; lake-tavern: 6 doors walked, 3 faults; mould-halls: 4 doors walked, 4 faults. Its messages are at the foot of this page, and none is cured.
   In its picture of the hearth the two passage mouths (`RunElder`, and `RunCrawl` behind `FalseWall`) are black. My own renders show both, and `room.json` and `bases.json` agree about them. The walk says the same thing another way: at every door that opens on a passage (`Run`) nobody can stand or one falls through, in four of the five scenes. So one cause most likely lies behind the black mouths and most of the walk's messages. What I checked: `ARGLmRunElder.nif` is written, and `pack.City.shapes` and `.solid` both read faces and solids from it, at the place that `room.json` gives. The loss is after that, in `pack.py`'s `Space` or in `explorer.js`, or the passages' solids are of a form it does not take. Not found. The den's pool also reads as a flat pale sheet there.
2. **Furnish check lines still open** (run `build.py records`): Warren `jar-4` goes into `crate`; DenField and KiteLee `stool`, nobody can sit; KiteLee `chest`, no room to stand; LakeTavern `shelf-back` and `burner`, no room to stand.
3. **Looks I would still cure**: lime rooms show round holes in a regular pattern (`den_paint.lime`); the school and the sickroom are bare in the middle; the bone hill's turf is smooth; the shell scene's far bank has not been looked at since its picture was laid level.

## Not begun, in the order I would do it

1. Studies, by `docs/studies.md`. They would help most for: the lake landing from the water; the kite hall from its floor; the sickroom and the school; the bone hill from outside; the shell bank from the tide.
2. `kits/lilmothiit-den/furnish.json`, the people's furnishing sets (fox-folk, and lake people apart).
3. `kits/lilmothiit-den/USE.md`, with the six outlines and which places could borrow which part (main's brief now asks for that).
4. The reader's sitting: `handover.py add`, `reader`, `rows`, cures, `check`. `seen.json` does not exist, so no stranger has judged anything yet and no score is claimed.
5. `lite.faces.backs`, `lite.leaves.hidden`, a walk of the solids, and `lite/shade.py` on the pieces: none has been run.
6. The register's row in full, a kit picture, `export.py push`, `handover.py check`, the merge.

## How to build and draw it

```
pip install -r requirements.txt bpy fast-simplification scikit-image       # and nifly in work/scratch/nifly, as tools/codex_setup.sh builds it
python kits/lilmothiit-den/den_paint.py cities/show-lilmothiit/draft/maps    # about two minutes, once; name a sheet to paint it again
cd cities/show-lilmothiit
python scenes_make.py                    # scenes.json from each scene's SCENE and its rooms' views
python build.py records [den kites shell lake mould]      # rooms and spaces, each with its check's lines
python build.py export                   # records, models, sheets, land: about a minute
python look.py OUT den "from the path"   # a scene outside;  look.py OUT den:Warren  a room. SIZE and SPP set the picture
```

## Learned

- An opening is cut in a wall's own (round, up) plane and its reveal is lofted from the wall as it really is, so nothing gapes however rough the wall. Turns are taken modulo a full turn before a cut, or it is lost without a word.
- Blocks stand for furniture in `look.py`. Judge rooms in the explorer's pictures.
- A paper lamp shuts its own light in: the preview puts the light below it.
- `room.json` wants `water` as one level for the whole room. Dry floors must lie above it (the bone hall is at 0.46 for that).
- `nif.write` is called with `goods=False` for every model, so the export does not test whether goods would fall off a shelf. Shelves have a solid from `Chamber.niche`; nobody has checked each one.
- A round room is furnished by reserves (`Room.stand`), not by walls n, e, s, w; each zone's walls are in `left_free` with that reason, so the blank-wall check says nothing about these rooms.

## What the checks said last

The register's check:

```
fire: lilmothiit-den: outside: show-lilmothiit/scholar-fire: a bed 0.6 m wide; a hearth is 0.85 to 2.35 (this width suits brazier, cook, forge, coals)
fire: lilmothiit-den: outside: ARGLmLampPole1 at [-945.0, 14070.0, 0.0]: a fire fixture with no fire in it (name it cold if it is)
fire: lilmothiit-den: outside: ARGLmLampPole2 at [-1330.0, 15120.0, 0.0]: a fire fixture with no fire in it (name it cold if it is)
fire: lilmothiit-den: outside: ARGLmLampPole4 at [1470.0, 14420.0, 0.0]: a fire fixture with no fire in it (name it cold if it is)
plant: lilmothiit-den: outside: show-lilmothiit/plant-4: 0.64 m tall; a leafy is 0.65 to 2.2 (this height suits fern)
plant: lilmothiit-den: outside: show-lilmothiit/plant-94: 0.61 m tall; a leafy is 0.65 to 2.2 (this height suits fern)
plant: lilmothiit-den: outside: show-lilmothiit/plant-233: 0.64 m tall; a leafy is 0.65 to 2.2 (this height suits fern)
```

The explorer's walk:

```
WRONG den-village: world: the door show-lilmothiit/den/warren/in, through it: nobody can stand there, the floor is not solid
WRONG den-village: world: the door show-lilmothiit/den/warren/in, through it: one falls through, from -0.84,-8.45,0.21 to -0.84,-8.45,-2.71
WRONG den-village: world: the door show-lilmothiit/den/back/in, through it: nobody can stand there, the floor is not solid
WRONG den-village: world: the door show-lilmothiit/den/back/in, through it: one falls through, from -2.25,16.2,0.01 to -2.25,16.2,-2.91
WRONG den-village: Warren: the door show-lilmothiit/den/warren/in, this side: nobody can stand there, the floor is not solid
WRONG den-village: Warren: the door show-lilmothiit/den/back/in, this side: nobody can stand there, the floor is not solid
WRONG kite-hall: world: the door show-lilmothiit/kites/hall/in, through it: one comes to stand -8.45 m from where the door says, at 0,-19.25,-0.95
WRONG kite-hall: KiteHall: the door show-lilmothiit/kites/hall/in, this side: one comes to stand -8.45 m from where the door says, at 0,-19.25,-0.95
WRONG kite-hall: KiteHall: the door show-lilmothiit/kites/hall/in: it is not offered to one who stands before it
WRONG shell-pits: world: the door show-lilmothiit/shell/pits/in, through it: nobody can stand there, the floor is not solid
WRONG shell-pits: world: the door show-lilmothiit/shell/pits/in, through it: one falls through, from -6.09,-1.92,0.16 to -6.09,-1.92,-2.76
WRONG shell-pits: world: the door show-lilmothiit/shell/cut/in, through it: nobody can stand there, the floor is not solid
WRONG shell-pits: world: the door show-lilmothiit/shell/cut/in, through it: one falls through, from 15.2,5.45,-0.24 to 15.2,5.45,-3.16
WRONG shell-pits: ShellPits: the door show-lilmothiit/shell/pits/in, this side: nobody can stand there, the floor is not solid
WRONG shell-pits: ShellPits: the door show-lilmothiit/shell/cut/in, this side: nobody can stand there, the floor is not solid
WRONG lake-tavern: world: the door show-lilmothiit/lake/drowned/in, through it: one comes to stand 1.45 m from where the door says, at -3.26,-0.18,-1.15
WRONG lake-tavern: world: the door show-lilmothiit/lake/half/in, this side: one comes to stand -0.79 m from where the door says, at 15,17.65,-0.49
WRONG lake-tavern: LakeTavern: the door show-lilmothiit/lake/drowned/in, this side: one comes to stand 1.45 m from where the door says, at -3.26,-0.18,-1.15
WRONG mould-halls: world: the door show-lilmothiit/mould/halls/in, through it: one comes to stand -1.81 m from where the door says, at 1.14,-9.65,-0.81
WRONG mould-halls: world: the door show-lilmothiit/mould/bone/in, through it: one comes to stand -2.51 m from where the door says, at 15.74,24.25,-0.81
WRONG mould-halls: MouldHalls: the door show-lilmothiit/mould/halls/in, this side: one comes to stand -1.81 m from where the door says, at 1.14,-9.65,-0.81
WRONG mould-halls: MouldHalls: the door show-lilmothiit/mould/bone/in, this side: one comes to stand -2.51 m from where the door says, at 15.74,24.25,-0.81
WRONG the browser found faults: see above
```
