# Independent Canal25 measurements · 21 December 2026

The [checker](../../../../workshop/export/dres_section_check.py) uses the room atlas, its actual two binary streams, the declared local placement of the independent door, and each reservation. All checks are in the room frame. The 9.6 × 6.4 m shell is an isolated physical trial. Its city placement remains separate.

## Replay

Start in the prepared Thorn working folder. Use the pinned Recast checkout, the pinned Python dependencies, and the game checkout on `PYTHONPATH` for its NIF parser. Set `OLD` and `NEW` to the actual control and candidate `HomeThorn_Canal25` directories. Give each replay a new output filename. Only an export run with a writer establishes native measurements.

```sh
python ../../cities/thorn/workshop/export/dres_section_check.py \
  --control "$OLD" --room "$NEW" --source-only --out Review/source.json
python ../../cities/thorn/workshop/export/dres_section_check.py \
  --control "$OLD" --room "$NEW" --writer "$NIF_WRITER" --out Review/readback.json
```

The script checks the atlas revision before testing. Each source and decoded stream receives a separate compact-span reachability test, an actor sweep and floor probes. Grid pitch is 57.14 mm. The actor is 32 game units in radius and 128 units tall. Occupied routes insert the household chest and bed claim boxes. The direct line returns from arrival to 620 mm inside the leaf. Headroom samples measure the clear interval along route centre lines. Full-width clearance uses the independent swept body test. Reserve contact records distinguish the 3 mm floor allowance from deeper intrusion. Signed gaps are positive in air, negative under embed.

The contact check isolates hidden bearing faces by elevation, then casts through the mating faces independently. Its footprint is inset to stay off chamfers. Four internal rib ends have 99 sample pairs each. The nine sills each have two supports and 63 sample pairs per support. Missing samples require investigation of buried or absent geometry. A contact here does not establish strength, load capacity or complete support under a selected game object.

The native run exports each reference independently to a temporary directory. It checks the load leaf byte for byte against the control, decodes each indexed material, compares all rendered corners and each collision box, and tests UV orientation after half-float storage. The near mesh carries collision. The forced mid mesh is a visual diagnostic. The interior has no exterior world LOD assignment. Costs exclude terrain, runtime light and shadow passes, texture residency and draw scheduling. This isolated diagnostic uses the workshop writer's legacy resource paths. No deployment or verification of live reference activation, furnishing behaviour, ownership, portal links, native lights or game navigation is implied.

## First section

[Initial source measurements](initial.json) compare the original control to atlas `7e71df0c`. The 146,241 near, 11,804 mid and 3,732 collision triangles preserve all four stations in empty and occupied tests. The door return passes. Minimum sampled centre headroom is 2.730 m. The bed and wake datums follow the automatic floor fit, down 3 and 4.1 mm respectively. Door, arrival, daylight locations, service roles and reference transforms are unchanged.

**Failure.** The east and west capitals cross the nominal shell by up to 197.079 mm near, 196.914 mm mid and 195 mm in collision. The enclosing wall needs a separate rib termination. The internal rib centres do bear across all 396 samples, with 18.57–21.64 mm measured embed near.

All 1,134 mid and collision samples reach the upper corbel plane below the sills, giving 34.95–40.32 mm embed mid and 38 mm in collision. The near export omits all 1,134 sampled hidden top faces. The [orthogonal test](initial-ledges.json) distinguishes that missing plane from a visible gap. At 0.5 mm vertical pitch, 23,958 rays per stream hit an unbroken projected profile from corbel to sill across 198 columns. This result does not quantify the hidden near embed. Run [ledges.py](ledges.py) with the candidate room path and optional `--writer "$NIF_WRITER"` under the same environment to repeat the check.

## Moved capitals and sloped collision

[The second section](fixed.json) brings the visual returns to within 4.23 mm of the room envelope. [Sill witnesses](fixed-ledges.json) remain independent of the hidden top-plane check. The horizontal corbel probe in the main checker uses the original 2.760 m body underside. The new collision hull follows the lower moulding at 2.736 m, so that original collision probe misses. The [revised shoulder probe](shoulders.py) measures the collision contact at its new level and checks the outer ribs too. Use `--edge-top 2.99` for this intermediate failure.

**Two further failures.** Sloping collision box tops cross both side bounds by 35.553 mm. Moving the wall ribs inwards also raises the plaster intrados above them. [Paired intersections](fixed-shoulders.json) show 537 of 646 outer near samples separated by over 1 mm. The largest gap is 59.105 mm. Interior ribs have continuous contact at all measured points. Body seating on the capitals is a separate interface and still passes. The next cut must shorten the concealed ends of the tilted boxes and raise the wall rib tops without moving their soffits.

## Raised outer bearings

[The revised source profile](seat.json) contains 144,679 near, 12,460 mid and 4,020 collision triangles including the separate leaf. All three streams clear four stations, object volumes and the door return in both occupancy conditions. Minimum sampled headroom is 2.7245 m. [Sill witnesses](seat-ledges.json) pass. Collision fits the nominal rectangle. Near relief still exceeds it by up to 1.821 mm at the ochre corners, mid by 1.087 mm at the patina.

[The raised shoulders](seat-shoulders.json) retain all 792 measured end contacts per stream. The 3.076 m outer top now intersects the field by at least 30.09 mm mid and 32.21 mm in collision. Near top faces are absent from the sealed cut. The [transverse seam check](seam.py) samples every 0.5 mm vertically across 17 length stations on each exposed side, stopping below the measured local ceiling. It tests that rays encounter a face within 15 mm beyond the expected rib side, allowing for bevel and relief. This can detect a visible slot but cannot resolve hidden embed depth. Run the script with the same arguments as `ledges.py`.

| Stream | [Previous](fixed-seam.json) rays beyond limit | [Raised](seat-seam.json) rays beyond limit |
| --- | ---: | ---: |
| Near | 3,842 / 32,786 | 0 / 32,786 |
| Mid | 3,571 / 32,009 | 0 / 32,009 |
| Collision | 4,488 / 32,028 | 0 / 32,028 |

## Game geometry profile

[The game-profile atlas](seat-game.json) uses the same surveyed Canal25 programme and a separate control baked with `KIT_PROFILE=game`. Combined near triangles fall from 53,254 to 39,713. Mid triangles rise from 11,242 to 13,324. All 4,020 collision triangles fit the nominal rectangle. The maximum visual projection remains 1.315 mm near and 1.087 mm mid. The actor sweeps and filled-room checks pass with a minimum sampled 2.724 m headroom.

[All eight bearing grids](seat-game-shoulders.json) retain contact, and the [rib seam](seat-game-seam.json) has no excursion beyond the 15 mm limit over 32,700 near, 32,009 mid and 32,028 collision rays. The [nine sill transitions](seat-game-ledges.json) retain continuous support at all sampled columns. The same hidden-face limitations apply. These are measurements of the baked game-profile buffers. The writer field in this receipt is null.
