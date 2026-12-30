# Ayleid lane, PR 26

Work on `kits/id-ayleid`. The theatre, sculptor, bath, library and Gemin are built, furnished and checked in isolation. The theatre also has a browser walk. See work.md for the comparison rounds. All five need the joint export and the single fresh reading. Use `evidence.py SCENE --register` on the assembled draft for each selected review set.

Continue with the house in the arches. Read orders and lead comments, make the two studies, look at the inherited work and bring it through the same rounds. The final joint draft replaces the isolated trial under work/scratch. Run the full checks, reader, cures, export and explorer in the brief. Do not merge into main.

## Earlier builder’s notes at takeover

Everything here is on `kits/id-ayleid`, pull request 26. Nothing is exported, nothing is merged into main, and no fresh reader has seen a picture yet.

## Done

- `requirements.md`: 32 parts counted from the places, 28 of them this kit's; the rooms and who uses them.
- The kit, `kits/ayleid-white/`:
  - `stock.py` the materials and small helpers; `sheets_ay.py` paints all the sheets (17 of them ours by the library, or new: carved bands, crystal, pressed books, worn limestone, fungus).
  - `bays.py` walls, piers, floors, ceilings, stairs and ledges by the bay (3 m wide, 4.5 m high, levels in steps of 1.5 m).
  - `halls.py` sets those out from a plan (`Halls`), a round room or shaft from the same bays (`ring_room`), and holds what is placed, lit, flooded and furnished (`Place`).
  - `works_ay.py` columns, free arches, causeway, seats, basin rim, domes, lamps, keystones, doors, stone furniture, silt, book slopes, rocks, the Orma's things, the frontier's infill.
  - `carve.py` rounded hollows (the Orma, book tunnels), the groove along their walls, the ridges in their floors.
  - `view_ay.py` draws a Place; `trial.py` draws the parts alone.
- Six scenes in `cities/show-ayleid/`, each with `outside()`, `inside()` and `VIEWS`: `theatre`, `sculptor`, `bath`, `library`, `gemin` (Orma), `arches` (the frontier). All twelve sides build without an error. `ground.py` is their one ground, 220 m apart.
- I looked at small, quick pictures of all six. My own reading only: the forms and materials read well, and no two outlines are alike.

## Half done

- **Furnishing the ruins** (`kits/ayleid-white/sets.py`). `dress()` fills free wall bays by a named set (arms, shrine, tomb, bath, work, books, camp). It is called in theatre, sculptor, bath, library and Gemin, and builds, but it has **not been looked at**, nor have its new pieces (urn, veiled bearer, bowl stand, fallen press). Gemin and the cellar of `arches` do not call it.
- **The rooms' records** (`cities/show-ayleid/record.py`). It writes `room.json`, `furnish.json` and `solids.json` for the six rooms, the library's reading floor and the arches' yard, then runs the furniture check. Its first run found faults in every room it reached: made pieces had no `put`, chests had no owner or contents, some walls were blank, some goods along walls had no free place, and all were counted as bare because made pieces were not counted. I then gave made pieces `put: {fills: ...}` and owners. That second run was stopped, so **whether those faults are cured is not known**. The results for `arches` were never seen.
- **Changes made after the last pictures**, not yet seen: the round mouth of Gemin (it showed as a blank wall; now cut right through), the frames of the loft's windows, brighter rooms in `arches`. The theatre and the bath-house were last drawn before the changes to the walls above 4.5 m, the hanging roots and the silt; the sculptor's well and the library's dome before their last ground and heap changes.
- The pictures leave out the game's own furniture, so the house in the arches looks empty in them.

## Not begun, in the order I would do it

1. Run `record.py`, cure what it says, and draw all six scenes again.
2. `order.json`, `scenes.json` (review: theatre, bath, gemin, arches), `materials.json` with `new` and `tried` for the sheets the library lacks, and the counted share of the requirements covered (at least 85 in 100).
3. The exporter: models by `lite/nif.py`, bases, refs, doors, fires, plants, lights, water, land and far models; then `cost.py`. `lite/faces.py` (backs), the walk and the shade step have not been run on anything.
4. The furnishing set as data (`furnish.json`), for the Orma and the frontier too.
5. One reader's sitting, cures, `tools/explore.py show-ayleid`, the checks, the export push.
6. `USE.md`, the row in `kits/register.json` (still `planned`), lessons into the shared pages.

## How to build and draw it

```
pip install -r requirements.txt bpy scikit-image fast-simplification
python kits/ayleid-white/sheets_ay.py                     # the sheets, about a minute; the pictures of real stone are fetched once
cd cities/show-ayleid
SIZE=700x430 SPP=8 python look.py gemin outside           # or inside, then view names; into draft/look
python record.py gemin                                    # the room's record and its check
```

The sheets and pictures are not in the repository: the lines above make them again. The room records in `cities/show-ayleid/draft/rooms` and `draft/outdoors` are, as the stopped run left them: some may be older than the code, so run `record.py` before trusting them. The model writer needs nifly at `108d7d61` in `work/scratch/nifly`, built as `targets/skyrim-se/compile.sh` does.

Triangles placed, outside and inside: theatre 27,150 and 57,382; sculptor 22,182 and 54,836; bath 22,961 and 47,793; library 15,956 and 48,187; gemin 14,093 and 91,636; arches 25,457 and 17,871. Two pieces of Gemin's skin are at or near the 6,000 a kit piece may have (`AyGemin12` is 6,077).

## What I learned that is in no shared page

- The first run of the sheets on a new machine fetches each stone scan twice at once and leaves a cut file. Run it again after deleting the broken picture in `work/cc0`.
- `field.develop` brings every pale stone down to Skyrim's grey. White stone is lifted again afterwards (`whitened` in `sheets_ay.py`).
- The game's water lies flat over a whole square, so an open pit outdoors may not go below it. The sculptor's shaft and Gemin's cleft stand on raised ground for that reason, and the deep part of the shaft is indoors.
- The land's grid is 1.83 m, so a pit's edge must lie that far behind the wall that hides it, with paving over the gap.
- Walls that stand between two open bays need both faces finished; `Halls.open` does it.
- A hollow carved as one soft shape gives its handrail for nothing: cut it level at the height of a hand and follow the line.

## Decisions, with their reasons

- Six scenes and not fewer, because the book tunnels, the open shaft and the frontier house each cover parts that nothing else shows.
- The arch is a pair of tusks and the column is thinner at its foot, so that the kit is not taken for a cathedral or for another game's elves.
- The posed dead are the game's skeletons, so their plinths stand with rods and no bones in our pictures.
- Gemin is lit by pale fungus and the day at its mouth: the Orma had no light, and a player must see where to walk.
