# Check moored hulls against water

Run after both atlas geometry streams and the matching fleet survey have been built. Put this check beside the berth check, before mesh export. The berth check measures depth under the keel. This check measures water inside the vessel.

From a built Gideon worktree, with NumPy and embreex available, run

```sh
python src/waterline.py --out Review/waterline.json
```

From a shared source checkout, pass the build paths explicitly.

```sh
python review/waterline.py --atlas /path/to/atlas --fleet /path/to/survey/fleet.json --out /path/to/Review/waterline.json
python -m unittest discover -s tests -p test_waterline.py
```

The checker reads only the inventory and the packed city.json, city0.bin and city1.bin. It does not import a builder or regenerate the hulls. A successful run returns 0. A flooded hull, missing surface, insufficient clearance, airborne hull or preview and game datum mismatch returns 1. Incomplete or inconsistent inputs return 2. Always check the process status before consuming the report.

## Reference frame

The default game plane is 0 metres in survey space. The Skyrim staging process adds the regional water height to each local Z, so the current water surface is zero relative to the exported origin. To check a different local reference, supply `--game-water` in metres, calculated as (game water Z minus export origin Z) divided by units per metre. The report uses the higher of the preview and game planes and rejects disagreement above 1 mm. The checker measures still water. Wave amplitudes, animated meshes, runtime water replacements and physics require separate game checks.

The program checks both levels independently. It matches the surveyed names, origins, headings, hull types and twin-float separation with the layout. The hull sample grid follows its true placement, including scale, yaw and translation. Each world sample is transformed into the coordinate system of the actual regional Water mesh. The standard 5 mm grid can be changed with `--pitch` between 0.001 and 0.020 metres. Use the same pitch on both sides of a comparison.

## Read the report

Each row identifies the hull, section, pose, scale and level of detail. The inboard sampling area follows the inner rim of a dugout, the sheer of a cargo deck or the wicker platform of a log raft. Each twin float is checked separately, so a cross deck cannot hide a flooded well. The upper rays include seats and hoods. In open boats a second grid starts 240 mm above datum below the thwarts. It covers the core between the solid stem posts. Rays exiting through the underside of a solid frame or mast do not establish a water surface.

- `floodedM2` estimates exposed water within the hull piece. It counts sampled columns at or below the waterline.
- `hiddenM2` adds flooded columns found below coverings. Neither number measures water volume.
- `misses` counts samples without a hull surface.
- `depthM` is the largest measured intrusion. `clearanceM` is the smallest signed height over still water. Open wells and the raised working platform of a log raft require at least 100 mm of clearance over still water, including seams. Test the full wicker walking surface between the end lashings. The exposed flotation logs beyond this platform may be wet.
- `waterErrorM` is the maximum absolute difference between the preview water and the specified game plane.

When adding hull types, add their native dimensions and inboard sampling shape to the checker. Keep tests for both levels, missing triangles, transformed placements and the hidden well beneath a canopy. A grid cannot exclude gaps narrower than its pitch.

## Boarding the small craft

The existing routes finish on the low stage or the reed slip. They need no changes. The Wherry has a diagonal stay above midships, and the Ferry has a half canopy. For an optional crossing from a low stage, align 550 mm forward of the hull centre, toward local negative X, before leaving the stage. Use the local segment from (-0.55, -0.83 - beam/2, 0.468) to (-0.55, 0, 0.130) in metres. Rotate by the hull yaw and add the hull origin. Keep the canoe crossing centred. The decked Tide-Born visitor, Soulrest coaster and Salt lighter use their existing surveyed boarding points. Always verify actor and head clearance on new assemblies separately.
