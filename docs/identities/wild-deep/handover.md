# Wild Deep: what stands, and what is still owed

30 December 2026. Four scenes with eleven rooms are built, furnished, lit, walked and exported. **The kit is not finished: no scene has yet reached 95 per cent of its study by a fresh reader.** The register row says `in work` for that reason alone.

## Done

- **The kit**, `kits/wild-deep/`: `stock.py` and `paint.py` (47 sheets), `deep.py` (five countries of rock and the pieces that snap), `growth.py` (what grows, drips and glows, and the sculpts), `peoples.py`, `households.py`, `made/` (32 pieces baked from sculpts). `USE.md` says how to call each.
- **The scenes**, `cities/show-wild-deep/`: `burnt.py`, `falls.py`, `feather.py`, `jungle.py`; furniture and loose things in `furnishing.py`.
- **A study for every scene and room**, with prompt, price and judgement: [studies](studies/README.md). The pictures the sculpts were made from are in `studies/pieces/`. The sculpts themselves are 30 to 45 MB each and are not kept: what was baked from them, `kits/wild-deep/made/`, is.
- **Three readings against the studies** by fresh readers, four for two scenes, whole and square by square (`tools/closeup.py`), with cures between them.
- **Every room can be walked** from each arrival to each other one. Three could not before 30 December.
- What a player can take is an item; what falls or runs is a row in [water.json](water.json).
- For every kit, on main: `kits/core/lite/hollow.py` (the carver), `kits/core/lite/sculpt.py` (a sculpt baked and laid), with their tests and recipes.

## Owed, in the order I would do it

The last reading, of 95 that pass, whole picture and mean of its squares:

| Scene or room | Whole | Squares |
|---|---|---|
| stacks-by-the-fall | 92 | 92 |
| GalleryHall | 82 | 81 |
| EarCave | 76 | 71 |
| SternCabin | 74 | 70 |
| NestShaft | 68 | 71 |
| RoostHouse | 66 | 63 |
| wood-under-the-ground | 58 | 56 |
| ClamHouse | 58 | 48 |
| LimeGallery | 55 | 48 |
| GlassHome | 54 | 46 |
| great-wheel | 52 | 54 |
| UnderJungle | 52 | 42 |
| rock-of-wings | 48 | 51 |
| FireGalleries | 48 | 35 |
| StormPool | 45 | 37 |

The squares and what is short in each: [close](studies/close/).

What lifted them most was a piece made from a sculpt. **There is no Fal credit left, and the owner has said to generate no more** ([orders](orders.md)): what follows is to be built with the shared code (`lite/clay.py`, `hollow.py`, `hull.py`, `strand.py`, `beasts.py`, and the painters that came to main on 30 December), or from the 32 sculpts that are here. The stacks and the gallery hall had a fourth round of drawn cures, which did not move them: 92 and 82 again.

1. **Burnt hollow**: ash drifted against a wall with black blocks in it, a ledge heaped with salt crystals, a bed of coals.
2. **Storm pool**: a nest of reeds with eggs sunk in it, a heap of gnawed bones, a worn standing stone.
3. **Under the jungle**: a wall of jointed blocks with roots over it, a clump of tall glowing mushrooms, a bank of pebbles and roots.
4. **Knapper's home**: a workbench scarred and strewn with chips (blades are items, never cast), a hearth with coals, the hatch and its ladder.
5. **Yard**: a trunk's foot with its door and hide, a slag heap with fire in it, the gallery's end with a torn awning and iron sheets, a kiln.
6. **Rock of wings**: a wing of layered feathers on its frame, a tripod with a horned skull, a nest that spills over a sill.
7. **Dell**: a rotten log with moss, roots that stand off a rock wall. **Shaft**: a rim with roots and long creepers.
8. **Lime gallery**: a flowstone mound that meets the floor, a floor of lime ripples. **Clam house**: a leaded window, a chimney of sharp stones.

After those: a third cold reading of `progress/look/` (the second found 17 of 36 pictures broken; most of what it named is cured, and the new pictures are unread), and `python tools/handover.py check show-wild-deep`.

Not in any scene: a sea cave with an arch to the sea and jammed ships, and coral. `deep.run`, `fork`, `end` and `chamber` are written and only the ring where they meet is tested.

## How to build and draw it

```
pip install -r requirements.txt bpy==5.1.2 scikit-image fast-simplification      # Python 3.13 has no bpy 4.3
git clone https://github.com/ousnius/nifly work/scratch/nifly                    # then build libnifly.a as targets/skyrim-se/compile.sh does
python kits/wild-deep/paint.py                                                   # sheets, a minute
python cities/show-wild-deep/mkscenes.py                                         # scenes.json, materials.json, water.json: before build.py whenever a sheet or a view is new
SOLID=1 python cities/show-wild-deep/build.py [--only SPACE,SPACE]               # models, furniture check, cost; two minutes when little changed
python tools/explore.py show-wild-deep --pictures --walk                         # the judge: real furniture stand-ins and light
```

One build at a time, and no edit while it runs: two at once write half a model. Carved rock and finished spaces are kept in `work/wild-deep/cache` by the text of what makes them.

## What I learned

`cities/show-wild-deep/lessons.md`. What is of use to every kit stands in `docs/materials-and-methods.md`.
