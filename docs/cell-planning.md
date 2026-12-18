# Interior room bounds, portals and lights

Use [the rehearsal](../review/cell_rehearsal.py) after building enclosed rooms. It tests a proposed split against the seated near geometry, including references that span floors. A stair route can cross the right opening while a person in the hall can still see an upper gallery elsewhere. Check both before assigning references to rooms.

## Run a trial

Run from the repository root with the dependencies in `requirements.txt`. The first argument is a roomset output directory or the `rooms` directory from a settlement built with `--interiors`. Each named shell needs `room.json` and its sibling `atlas` directory containing `city.json`, `city0.bin` and `city1.bin`. The checker rejects a mismatch with the room's recorded revision. Use a fresh report filename for each comparison.

```sh
python tests/test_cell_plan.py -v
python review/cell_rehearsal.py --help
```

For a single enclosed ship, start with a plan containing just `{"CoastHold": {}}`. The hatch is a separate load reference. It does not connect two internal room bounds.

For a larger exercise, save this plan as `cells.json` inside a prepared workshop. Each key is a shell identifier from the room build. Keep only the shells you have built. The rectangles are candidate limits for the illustrated layouts. Survey the opening again after any change to the decks or stairs.

```json
{
  "CoastHold": {},
  "Home20": {
    "cuts": [
      {"z": 3.32, "openings": [[[-2.4, 2.48], [2.4, 4.62]]]}
    ]
  },
  "HearingHall": {
    "cuts": [
      {"z": 3.32, "openings": [
        [[-2.42, 9.62], [2.42, 12.37]],
        [[-1.914, -9.6], [1.914, 6.4]]
      ]}
    ]
  },
  "CouncilSeat": {
    "cuts": [
      {"z": 4, "openings": [
        [[-11.042, -12.52], [-8.202, -6.45]],
        [[8.202, -12.52], [11.042, -6.45]]
      ]}
    ]
  }
}
```

Run from the prepared workshop, using your roomset directory in place of `atlas/rooms` if needed.

```sh
python src/cell_rehearsal.py atlas/rooms cells.json --out Review/cells01.json
```

In a second plan, remove only the second HearingHall opening and run again with a different output path. Compare the `crossings` and `interlevelLOS` fields. That second opening follows the inner edges and ends of the central deck in [tribunal.py](../kits/blackwood/tribunal.py). It preserves views across the double-height chamber. For Home20 the main shell includes both levels. Keeping the whole shell visible may be preferable to splitting it. For CouncilSeat test both stairs in both directions.

## Interpret the geometry

All positions are in local metres after placement and scaling. The plan starts with one axis-aligned bound around the complete near assembly plus 30 mm on each side. Supply any number of ascending horizontal cuts. Each requires a height `z` and one or more rectangles `[[xmin, ymin], [xmax, ymax]]`. Place cuts within the floor construction. Cover every opening through that plane, including wells, screens and open gallery edges. A coarse bound can include air around wings. Plan tighter subdivisions separately where needed.

The report includes a plan hash, each room record hash and its verified atlas revision. Inspect each seam as follows.

* Check `eyesOutside` at room level, then `crossings` for every route through the cut. Each row gives route name, XY coordinates at eye height and whether an opening covers that point. A false value needs investigation.
* Inspect `interlevelLOS.missing` and the first four witnesses. The tool casts from both ends of every sampled eye pair across that plane. Eye locations use named stations and route steps no longer than 0.25 m, with 100 game units above foot height. Each witness identifies both eye positions and the crossing point. Zero pairs means the route samples do not exercise that seam. `usedByRays` counts coverage per opening, including any overlap.
* Inspect `vertical.outside` and `visibleFromEyes`. A 100 mm grid tests 250 mm of free vertical space on both sides of the plane with a further surface hit in each direction. The second count is the subset visible from at least one sampled eye. Exterior trim can produce hits away from the room. Check `largestMisses`, `examples` and `openPerPortal` before deciding whether an opening is missing or obstructed.
* Read `levelShares` for every straddling reference. The values count triangles entirely below, entirely above and touching or crossing the cut. Where substantial pieces span the split, keep them shared or separate them into structural units and retest. Keep moving doors independent.

For bespoke side-by-side layouts, [cell_plan.validate](../review/cell_plan.py) accepts explicit bounds `[name, lowXYZ, highXYZ]` and portals `[from, to, axis, plane, lowUV, highUV]`. The axis is 0, 1 or 2 for X, Y or Z. UV uses the remaining coordinates in order. This validates connectedness, shared faces and extents. The command's geometric ray tests cover horizontal splits only.

## Rehearse light states

The four built-in states use a hypothetical spherical radius of 256 game units per preview emitter. Set `radiusUnits` on a shell to change this assumption. At 70 game units per metre, 256 is about 3.66 m. `point` uses previews without a direction. `area` uses those with a direction. `all` combines them. `pointPlusDownward` retains point emitters and downward-facing area emitters, useful for windows with both a horizontal rebate glow and an inward light. No preview wattage is converted to a game radius. Unknown shadow counts remain null.

Supply an independent list per actual operating state once radii and shadow flags are known. Positions remain local metres. Radius is in game units. A state replaces the preview group for that calculation.

```json
{
  "CoastHold": {
    "radiusUnits": 192,
    "states": {
      "evening": [
        {"position": [0, 0, 1.5], "radiusUnits": 210, "shadow": true}
      ],
      "dark": []
    }
  }
}
```

Review `peak`, `over6`, `shadowPeak` and `shadowOver4` at eyes and their `lamp` counterparts at emitter origins. Six total lights and four shadow lights are planning thresholds. The shape check counts independent sphere contacts across each material chunk of up to 20,000 triangles. `vertex` gives a lower bound, `box` an upper bound. More than four contacts can occur on widely separated parts of one shape even when every eye sees a low count. These tests omit light falloff, wall occlusion and engine selection.

## Handoff

Successful execution means the report was generated. Read the findings and test narrow or unusual openings separately. Check collision, walking clearance and load transitions independently. Keep the plan with its report, and rerun after changing geometry, routes, emitters or the proposed bounds. Verify the exported [NIF shape and light readback](readback.md), room marker assignments and both XPOD room links in the Creation Kit. Walk the actual cell in both directions under each active light state. This rehearsal creates no plugin records and measures no frame times.
