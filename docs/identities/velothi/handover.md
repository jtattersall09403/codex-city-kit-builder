# Handover of the lane velothi

30 December 2026. The Claude session stopped here because the lane moves to another builder (`STOP.md`). Nothing of this lane was merged into main.

## Done

- **Requirements**: `docs/identities/velothi/requirements.md`, written by `cities/show-velothi/requirements.py` from all 17 places that are not built yet. 51 parts are this kit's to make or choose.
- **Sheets**: 13, painted by `cities/show-velothi/paint.py` in under half a minute. Settings and this people's own five (carved trim, ash, spider silk, strider shell, netch hide) are in `kits/velothi-stone/vs_sheets.py`. Reasons are in `cities/show-velothi/materials.json`. `tools/solved.py check show-velothi` passes.
- **Kit code**, `kits/velothi-stone/`. Every function runs and nearly all were looked at once, alone, on bare ground:

  | File | Holds |
  | --- | --- |
  | `vs_stock.py` | stocks, looks for the game file, the egg-headed opening, broken top lines, the stone rib carried along a line |
  | `vs_tower.py` | `storey`, `claw`, `head`, `lip`, `leaf`, `span`, `chimney`, and `stack`, which puts a tower together |
  | `vs_wall.py` | `run`, `paving`, `stair`, `stepped`, `fall`, `pit` |
  | `vs_tomb.py` | `low`, `front`, `ash_pit`, `shell` (split dome), `ribs` |
  | `vs_hall.py` | `hall` in 3 m bays of three widths, `tower_room`, `round_room`, `drift` |
  | `vs_made.py` | lamps, altar, bench, slab, bowl, rack, stand, grille, cage, tablet, frame with pulley, planks, strider shell, silk, banner, hide rack, vat, hatch, ladder |
  | `vs_hide.py` | the Dunmer of Thornmarsh: hide dome outside and inside, square barn, hoop fence |

- **The bench for scenes**: `place.py` (Site, Room, Yard), `land.py`, `rooms.py` (furnishing check), `build.py` (export), `round.sh` (one whole round), all in `cities/show-velothi/`.

## Half done

- **Scene 1, the street of high doors** (`street.py`): built, furnished, exported and walked. Five towers, the stepped block, planks to the doors, the packers' fire; rooms HighHome (two floors) and HarnessHall (captain's room, foot of the stair, hall, crypt). The explorer opened its doors both ways, 4 walked, 0 faults. I looked at eight pictures once. It is **not judged by a reader**, and `seen.json` does not exist.
  - `cost.py`: heaviest view 65,202 triangles, 29 draws once joined. One fault: two street lamps stand 4.1 m apart, and 8.4 m is the least.
  - HarnessHall has 49 pieces where the check asks for 51.
  - All lamps shine yellow. The glass is red, but a `lantern` row has a fixed colour. I meant to write the fire row with `light: false` and a red row in `lights`.
  - Shelves hold two or three things on two metres. They need more, and urns on the low ones.
  - The channel along the crown of a hall's vault shows stretched lines: it wears the carved sheet and would be better in the wall's.
  - "Down the hall" looks straight at a hanging shell. Move the eye to one side.
  - The page draws 8 of its 10 views.
- `cities/show-velothi/look.py`, a Blender viewer for whole scenes, was never run and imports a `props` module that is not there. The explorer does its work: delete it.
- The row in `kits/register.json` says `in work`. It has no pieces, cost or picture of the made kit yet.

## Not begun, in the order I would do it

`land.py` already has the ground of all five scenes. `build.py` and `rooms.py` without a scene's name load all five and fail until the other four files exist: name `street`.

1. `sea.py`: three tomb towers in the sea, each door at the height of the last roof, joined by `span`; the third unfinished (`head(..., "open")`). Rooms: a first tomb on two floors with a hatch to its roof, and a barred hall knee-deep in water with a pit. `Room.water` is one level for a whole room.
2. `ash.py`: the split dome on a mound with a low door. Rooms: a long hall of low tombs in ash drifts under star lamps, going to mud and water; the founders' vault.
3. `farm.py`: the netch farm of the Dunmer of Thornmarsh. Hide domes on a causeway, hides drying, the square barn. Three rooms.
4. `silk.py`: courts one inside another hung with silk, the pit with its ramp and cages, a fallen tower, a house of ribs.
5. `kits/velothi-stone/furnish.json`, `USE.md` with six outlines, a reader's sitting, `handover.py` pictures, the export push, the register row, the shared lessons.

The plan was to mark scenes 1 to 4 for the owner's review.

## How to build and draw it

```
pip install -r requirements.txt
git clone https://github.com/ousnius/nifly work/scratch/nifly      # then check out 108d7d6 and build it as docs/site-kit.md says, into build/libnifly.a
sh cities/show-velothi/round.sh street high-doors /tmp/e.jpg       # furnishing, models, explorer, eight pictures on one sheet: about a minute
python cities/show-velothi/lineup.py /tmp/l.jpg 'altar=M.altar()' 'in:round=H.round_room()'      # single parts; needs `pip install bpy`
```

`draft/maps`, `draft/Data` and `draft/work` are ignored by git and are made again by these. No export was pushed.

## Decisions, and why

- One series of storeys: each is 4 m high and .4 m narrower at its head, so a small tower is the upper part of a great one and few models make many towers.
- One opening, an egg narrow at the foot, for doors, niches, vaults and domes: the studies' pointed arches are ruled out, and it is told apart at once.
- The carved names are arcs and dots, so that they do not read as runes.
- Doors stand on the third storey and not the fourth, so that the block and planks reach them at a slope a person can walk.
- Arms and armour lie by `Room.hold`, as `held` rows by their id in `measures.jsonl`, because the furnishing check takes only the ids of `held.json` in a goods row.

## Learned, and in no shared page yet

- `tools/solved.py` reads only `cities/<city>`. The kit's own code in `kits/velothi-stone` is therefore **not checked** for surfaces laid by hand. I tried to make the tool read a kit's folders too and to put that on main; the session's permission check refused it, so the tool is unchanged. `paint.py` in the show city calls the shared painters, which is what the check looks for. Whether the tool should read kit folders is for the owner or the lead.
- The explorer wants a room's `refs` in metres and counter-clockwise. Coldbrine's rooms have them in world units, so our intake may expect that: ask before the hand-over.
- An outside door's row in `interactions.json` must not have a `room` key, or the explorer does not join it to its inside.
- A sheet's name in LOOKS has no folder before it: `nif.write` adds the folder.
- A bay of a hall has 2.28 m of clear wall between its ribs. Furniture along a wall has to fit in that.
