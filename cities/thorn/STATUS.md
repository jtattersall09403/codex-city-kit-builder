# Thorn workshop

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
export RECAST=/path/to/recastnavigation
export OPENBLAS_NUM_THREADS=1 ROOM_WORKERS=3
python tools/city.py --site thorn build
python tools/city.py --site thorn review
cd work/Thorn
python src/thorn_lens.py --view Fort --width 1060 --level 1 --sea -1.5 --output Review/Frames
python src/thorn_lens.py --view Toll --width 960 --level 0 --sea -1.5 --output Review/Frames
```

The [first port trial](research/Physical/L3-01/port) preserves the pre-fort baseline with 45 plots, 48 rooms including the ship cells and 59 direct walking lines in both streams. It includes [aerial](research/Physical/L3-01/port/Inlet-1.jpg), [market](research/Physical/L3-01/port/Market-1.jpg), [shipping](research/Physical/L3-01/port/Shipping-1.jpg) and [reed frontage](research/Physical/L3-01/port/Weir-1.jpg) views.

The joint trial adds four imperial garrison buildings, a river postern, watch wherry, two road gates and a separate toll. Check both schedules of the gate, the prisoner and service spaces, missing exterior detail, water depth and the game-side references before considering any release. Keep the game repository unchanged.
