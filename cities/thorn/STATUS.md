# Thorn and Fort Thornmoth · workshop build

![Actual combined atlas from the inlet](research/Physical/L3-03/court/Inlet-1.jpg)

[Palace approach](research/Physical/L1-01/Forecourt-0.jpg) · [Fort yard](research/Physical/L3-12/Drill-0.jpg) · [Watch wherry](research/Physical/L3-12/RiverWatch-0.jpg) · [Field road](research/Physical/L1-01/Paddies-1.jpg) · [Interior studies](research/Physical/L1-01/comparison.md) · [Generated concept](research/Physical/L1-01/south.png)

The opening overview and five linked views preserve the pre-repair geometry. See the [current gables and reed roofs](research/Physical/L1-02/returns.jpg), [fort](research/Physical/L1-02/garrison.jpg), [interior returns](research/Physical/L1-02/inside.jpg) and [reset arches](research/Physical/L1-02/arches.jpg). The generated concept shows the art direction. The visible terrain edge is the limit of the survey. These are offline previews. The game has no deployment from this branch.

## Review position · 20 December 2026

**One of 22 subjects at 90%.** L1-01 covers [cultural references and scale](research/Physical/L1-01/comparison.md). Its 57 original evidence files passed archive verification. A [focused comparison](research/Physical/L1-02/joints.md) checks the changed stock against that milestone. The [register](work.json) retains the assessed result separately from physical and game acceptance. Level 1 has five open subjects, Level 2 has four and Level 3 has twelve.

| Combined trial | Result |
| --- | --- |
| [Packed geometry](research/Physical/L1-02/joints/inventory.json) | 2,041 exterior placements, 9,322,840 near and 1,067,017 distant instanced triangles before culling |
| [Exact stock](research/Physical/L1-02/joints/stock-count.json) | 238 exterior keys including survey terrain, plus 52 room shells after sharing leaves and hatches. This counts the current fixed geometry with its placement frames. See the [scope and breakdown](research/Physical/L3-03/README.md). |
| [Routes](research/Physical/L1-02/joints/through.json) | 278 named points reached and returned, 187/187 local segments in each stream. Maximum offset 0.422 m on render, 0.253 m on collision. [91 swept lines](research/Physical/L1-02/joints/thorn-walks.json) include the two new offering approaches. |
| [Paired interiors](research/Physical/L1-02/joints/entrances.json) | 49 buildings and 3 ship cells. 333 stations, [128 occupied proxy objects](research/Physical/L1-02/joints/occupied.json). Both cells and the customs loft become inaccessible when the three [gate proxies](research/Physical/L1-02/joints/locks.json) close. |
| [Material trial](research/Physical/L1-03/court/report.md) | 39 substrates. Export packing resolved 1,010 half-precision UV failures. Six compressed coupons. Review 83,484 non-manifold edge incidences by cause. |
| [Registration](research/Physical/L1-02/joints/registration.json) | Trial elevation only. The fitted cut is substantial. Zero wet, protected or coast samples changed. The [terrain procedure](terrain/README.md) requires the actual pinned height window for export. |

## Next working pass

1. Continue [L1-02](research/Physical/L1-02/joints.md). The 18 installed envelope cases passed the roof and wall probes and 52 rooms passed both enclosure cuts. Test packed bearing across the high-gable valleys, tie and post ends and loading brackets. Check exposed wear in raking light. Preserve the [hip comparison](research/Physical/L1-02/hips.md) and replay the one-sided cameras. The previous material trial predates these geometry changes.
2. For L1-03 and L1-04 classify coincident edge reports, compare relief in grazing light, test compressed wicker and leaf orientation, measure master versus game shape and collision cost, and read back actual Skyrim geometry. The ten indoor views show architecture. Use the room programmes for reserved functions.
3. Complete tide, root and field contact checks at L1-05, then gate, road, wall and bridge joints at L1-06. Preserve both the Coldbrine and fort road connections. Keep lower-level regressions scoped. Other trials exercise the dependencies early.
4. At site review, the foreground and street margins still have broad bare areas. Resolve district surfaces, gutters, keeping walls, saltrice service paths, quest sightlines, signage and static furnishing. Retain the separate fort jurisdiction. Its real jail registration, animated toll operation, actor markers and service assets are outstanding. A clear walking line cannot establish a working game service.

## Source control

Source branch `codex/thorn` starts at `94ea50166057a0a8148f826eabbd2dd6a21853e4`. The game requirements snapshot is `jtattersall09403/skyrim-argonia@ba5dc3afb28ac248a4a1ccd096787cce285bf86b`. Preserve the other cities. Work on the branch, verify the head and fast-forward only. No game deployment.

Follow AGENTS.md and skills/derive-architecture-kit/references/delivery.md. Use the per-subject register in this folder. No grades carry over from Gideon. Inspect matched near and far, grey and textured views, geometry and collision. Preserve the evidence and verify its hashes. Hold the completion claim until every L1, L2, L3 subject has current visual and measured evidence at 90 or better.

## Two places on one survey

![Plan](study.png)

North is up. The plotted window covers 400 × 320 m. [Thorn](game.md) has a 98 × 104 m curtain bounding box. [Fort Thornmoth](fort.md) has a 40 × 40 m wall centreline square. These are design dimensions driven by the ports, roads, households and garrison. The original map pins are 159.1 m apart. The fort pin falls in the channel. Its proposed court lies on the south bank, 57.67 m from that marker. The two places retain separate identities and jurisdictions.

Use [the terrain procedure](terrain/README.md), [historical and cultural evidence](evidence.md), [the art brief](reference.md), [the plan](plan.json) and [the register](work.json) together. Check the coastal controls before any transfer. The fitted terrain is a regional height trial against the game's water survey. The full game LAND window is still needed.

## Rebuild

Run from the repository root with the normal workshop dependencies. The main CLI keeps Gideon as the default. The site manifest selects its own libraries, shared core and driver. Each work folder has one owner. Generate material maps once for textured studies. The survey and geometry tests can also run with the material scales catalogue.

```sh
python tools/city.py --site thorn plan
python cities/thorn/terrain/test_terrain.py
python tools/city.py --site thorn maps
# Supply the repository checkout at 6dc1667f580357e8a2154c28b7867bea7e8ad3a7
export RECAST=/path/to/recastnavigation
export OPENBLAS_NUM_THREADS=1 ROOM_WORKERS=3
python tools/city.py --site thorn build
python tools/city.py --site thorn review
cd work/Thorn
python src/work.py --audit-archive
python src/scale_survey.py
python src/envelope.py
python src/edge_probe.py
python src/joint_study.py Review/JointReplay
python src/thorn_lens.py --view Fort --width 1060 --level 1 --sea -1.5 --output Review/Frames
python src/thorn_lens.py --view Toll --width 960 --level 0 --sea -1.5 --output Review/Frames
```

The [first port trial](research/Physical/L3-01/port) preserves the pre-fort baseline with 45 plots, 48 rooms including the ship cells and 59 direct walking lines in both streams. It includes [aerial](research/Physical/L3-01/port/Inlet-1.jpg), [market](research/Physical/L3-01/port/Market-1.jpg), [shipping](research/Physical/L3-01/port/Shipping-1.jpg) and [reed frontage](research/Physical/L3-01/port/Weir-1.jpg) views.

The joint trial adds four imperial garrison buildings, a river postern, watch wherry, two road gates and a separate toll. Check both schedules of the gate, the prisoner and service spaces, missing exterior detail, water depth and the game-side references before considering any release. Keep the game repository unchanged.
