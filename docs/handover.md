# Hand-over record for skyrim-argonia

This page records the draft of Gideon that is ready to stage, how to rebuild it and what remains open. Read the [integration guide](argonia.md) for the staging rules. The draft is unaccepted. No ESP is emitted and nothing here changes the mod.

## Revision

* Check out branch `claude/peaceful-feynman-lbjgmr` of this repository at the commit that adds this page or later.
* The downstream checkout used for the final build was skyrim-argonia `2ad3c04e3df151a10e1c1ea2810cd213eb90c88c`. The survey was researched against `178468086b13c6e84183ccf4e208deb22f32463d`. Inspect anchor changes in place records since then.
* The draft was built, packed and transferred at `a56e80b`. Later commits generalise the kit (arena, roads, swing doors, hut layout, new-site records, site namespace) without changing Gideon: placements, piece bakes, pack groups and interaction rows were compared with that commit and are identical. The commit after `b1a0e13` changes Gideon on purpose: the build seats a stock `DrainSlot` under each gutter shoe that discharges onto paving (`kits/core/outfalls.drain`, bedded on the paving under the shoe), which adds two drains under the fall tie at Chandler's shelter. The local `work/Gideon` draft predates that commit and does not hold the drains; the Argonia agent rebuilds from source anyway. A side rebuild at that commit (`work/GideonNext`: survey, review and pack check, with the maps and interior shells carried over from `work/Gideon`) gave the survey-frame counts below; its layout equals the draft's with the two drains appended. The project variant was not transferred in the side folder, so its counts marked derived are reasoned from the same change. A rebuild at the branch head should give the counts below.
* On the machine that made this record, the two-drain build was transferred into a side folder, `work/GideonNext`, on 19 December 2026: packing read back, 615 of 615 survey goals and 620 of 620 project goals on both streams. The counts below are measured from that transfer. Its interiors were then rebuilt there and every strict interior gate passed. The older `work/Gideon` draft was left in place.

## Prerequisites

Linux x86-64 with Python 3.12 in `.venv`, Blender 4.3, ImageMagick 6, Git and g++ with C++17. Put the skyrim-argonia checkout or a link to it at `work/project`. The project checkout supplies the NIF reader that packing and readback use. Object LOD candidates need a NIF writer (`NIF_WRITER`, else the compiled nifly writer). The final build ran on 4 cores and 16 GB of memory.

## Commands

The staged draft lives under `work`, which is never committed. A fresh checkout rebuilds it with the rows below in order; `survey` repeats the geometry steps once the maps exist. Run from the repository root with the virtual environment first on `PATH`. Times are from the final build. Memory is the summed resident size of all Python and Blender processes, sampled every 5 seconds where it was measured.

| Step | Command | Time | Peak memory |
| --- | --- | ---: | ---: |
| Environment | `python3.12 -m venv .venv && . .venv/bin/activate && python -m pip install -r requirements.txt` | minutes | |
| Viewer assets | `python tools/city.py assets` | 1 min | |
| First build | `python tools/city.py build` (2K maps, both mesh levels, placements) | allow an hour | not measured |
| Survey | `python tools/city.py survey` | 7 min | not measured |
| Review | `python tools/city.py review` | 19 min | 2.6 GB |
| Interiors | `python tools/city.py interiors` | 12 min | 4.7 GB |
| Pack budget | in `work/Gideon`: `PYTHONPATH=../scratch/pkgs:../project python src/pack.py --check --record` | 1 min | 1.5 GB ([performance](performance.md)) |
| Transfer | `python tools/city.py transfer` | 14 min | not measured |
| Terrain delta | `python tools/terrain_delta.py HEIGHTMAP.npy --origin WEST NORTH --anchor -242503.7 -450.6 --watch 159.45 -193.68` | seconds | not measured |

After an accepted rebuild, copy the printed budget into `cities/gideon/pack.json`. Run `python -m unittest discover -s tests` before staging; 1,059 tests pass with 9 skipped.

## Expected counts

| Check | Survey frame | Project variant |
| --- | ---: | ---: |
| Placements after packing | 2,771 (4,053 modular) | 2,778 |
| NIF files | 1,794 | 1,802 |
| DDS textures | 86 | 86 |
| Navigation goals passed, both streams | 615 of 615, 219 journeys | 620, 224 journeys |
| Door slots in `interactions.json` | | 87 |
| Object LOD models, files | 401, 802 | 400, 800 |

Packing gives 14,639 near and 10,621 distant shapes, 680 groups (the two drains form one new merged group with its own mesh, hence one more NIF), an LOD4 worst block of 9,061 of 9,327 triangles and an LOD8 worst block of 12,003 of 14,263. The readback differs from the modular export by at most 0.00018 units in position, 0.000086 in collision, 0.0093 in normals and 0.060 in tangents. Interiors: 83 of 83 door pairs clear, 4 vessel shells with no failure, 17 vessels with no mooring failure, 1,095 headroom sweeps with no contact.

## Output locations

Everything staged is in `work/Gideon/ProjectDraft`: `Data`, `LOD`, `registration.json`, `integration.json`, `placements.json`, `refs/`, `bases.json`, `interactions.json`, `reservations.json`, `LAND.npz`, the ground files, the survey parts and `Review`. `work/Gideon/Review/transfer.json` records the counts of both variants. The terrain delta writes to the folder given by `--out`.

## Owner actions

* Supply the heightmap window of 346 by 345 LAND samples around Gideon and rerun the [terrain delta](terrain-delta.md). Its measured fill, cut and spans decide the terrain patch.
* Decide whether Gideon stays `on_water` in the place table. The pin is 0.1 m under water and the recipe gives it no pad.
* Move the Giovesse pin or accept the registration: `correction_m` is (15.08, 1.40) m and `applied_m` is zero by design.
* Update the South Watch record `imperial-ruin-m25-m85` with the eight measured differences in [South Watch](south-watch.md). Its pin is moved by (20.23, −22.12) m in the project variant.
* Accept or change the East Bridge, eight arches over 51.2 m between seats, against the real river line.

## Open defects

* L3-06 ground: 19.06 m² of curtain body still meets terrain, 18.48 m² of it enclosed by masonry and 0.58 m² open, the largest open patch 0.16 m² at (−17.14, −64.76). One 0.01 m² eye sample on the Giovesse common at (121.25, 63.65).
* L3-07 dressing: 15 named-space items stay unmet, each justified by its rejection count.
* L3-08 travel: decided. The arena back passage west slot is a squeeze, not a route goal. On both streams it is 1.72 m wide at x −50.8, 1.40 m at the pinch at x −48.0 (1.38 m against the visible base course) and 1.72 m at x −45.1, measured straight across from the curtain's collision face; the drum's collision follows its visible face. A standard 0.914 by 1.83 m body sweeps from the west wicket to the east wicket with no contact on either stream, but the automatic walking test needs about 1.65 m and does not connect it. Hand-finish the navmesh there with the rest of the in-game navmesh. Author the two wicket door records, their open and close animation and the navmesh link.
* L3-18 inspection: closed by the owner's recorded instruction. 0 of 1,681 subjects have per-view approval and none is claimed; lane station reviews stand and in-game verification belongs to skyrim-argonia.
* The owner accepted the L3-08, L3-18 and L3-01 decisions as recorded on 19 December 2026.
* L3-01 layout: decided. Every clause of its acceptance holds on the final build. Building beside the Triumph stair and behind curtain lengths 0, 1 and 5 is optional enrichment beyond the stage bar.
* Daylight: 18 of 613 interior openings undecided.
* Ruction Ring: the bearing of the four quarry lights differs by about one sector between hall plan and daylight projection. No grating is placed.
* Giovesse huts 1 and 2 overlap 0.10 m on a shared party line. Their side slots are packed. Check the ground under hut 2's east eave in game.
* Roads: rerun the terrain delta on the real heightmap for spans and revetments still required.
* The South Watch transplant is project-only. The survey frame keeps the surveyed ground.
* The register ledger was not run in this pass.
* In game: walk every route both ways with a follower, test doors, lights, collision, seams, LOD transitions and the reserved furniture, and record frame times.
