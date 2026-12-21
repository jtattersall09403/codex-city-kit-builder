# Cargo ladder collision and the Two Lanterns edge

Level 1, game stock · 21 December 2026 · ungraded. Compared [96877ec](https://github.com/jtattersall09403/codex-city-kit-builder/tree/96877ecba51980c2466c540ba858ac87ebab3644) with [f439f98](https://github.com/jtattersall09403/codex-city-kit-builder/tree/f439f983d20e97e63736f6627f1685735c481c53). All measurements here are offline.

## Two working holds

![Decoded cargo ladders from the aisle, the foot and above](hatch.jpg)

[First fit](first-hatch.jpg) · [First measurements](first-hatch.json) · [Final measurements](hatch.json) · [Four wider views](holds.jpg) · [Side grid](holds.json)

The [Cardruhn quest](https://github.com/jtattersall09403/skyrim-argonia/blob/ba5dc3afb28ac248a4a1ccd096787cce285bf86b/story/design/quests/lines/house-cardruhn.md#L326-L375) needs a fight in the Queen's hold. [The Thrall Ship](https://github.com/jtattersall09403/skyrim-argonia/blob/ba5dc3afb28ac248a4a1ccd096787cce285bf86b/story/design/quests/lines/sisei-xul.md#L331-L387) gives Ervyn the key. Retain the Master lock requirement, the cargo and binding-stone reservations, and the separate public packet. Each vessel has its own deck transfer. Opening the ladder gaps does not implement climbing, quest state, key ownership or lock behaviour.

The first two columns show the same exported visible triangles in diffuse and grey. Compare the old continuous slope and the new collision beside them. Cyan marks collision more than 100 mm ahead, gold marks visible geometry ahead by that much. The Queen's Trap and packet's Lighter views show the original wall behind seven separate steps. The oblique foot view exposes the grab irons and deck framing.

- The first fit used each rung's actual box, both existing rails, four iron collars and the foot. It cleared the slots. A gold stripe remained under the hatch and around the grips. In the packet approach 4,578 pixels still had visible material well ahead of collision.
- The second fit uses the kit's beam axes for each segment of the two handles and includes the cedar framing on each side of the hatch. In that same view 1,840 pixels remain gold. Cyan grew from 1,484 to 1,634 against 11,736 originally. The square collision envelope on the round handholds contributes edge differences. The original solid slope stays available to other plans. Both Thorn holds explicitly request openRungs.
- In the wide images the large cyan bars across the open gaps have gone. Thin edge discrepancies, the packet upper rail, tie rings, mast and lamp fittings remain. Test projectile paths, standing, falls, snagging and the actual hatch prompt in game.

## Measured collision

[Central sections](rungs.png) · [Individual tread and opening counts](rungs.json) · [Full ladder including irons](band.json)

The centre test casts horizontal rays outward from the arrival plane at a 2 mm pitch over a 480 mm strip. Count a block up to 120 mm behind the inclined centre line. Measure first-hit differences over the whole ray, including the hull beyond the gaps. Depth columns show p95 absolute differences in mm.

| Hold | Samples | Prior → final p95 | Collision only | Visible only |
| --- | ---: | ---: | ---: | ---: |
| Saltrice Queen | 204,000 | 886.7 → 39.6 | 126,213 → 887 | 0 → 674 |
| Thorn packet | 206,880 | 1,064.7 → 60.9 | 129,851 → 854 | 0 → 363 |

Retain those edge counts. At a 5 mm inset from nominal edges, all 139,200 tread samples are solid in both streams. All 240,000 gap samples are clear through the ladder in both streams. This checks all fourteen steps and twelve openings. The inset test excludes edge hits only for this separate comparison.

The full 1 m strip includes collars and stiles. Its 945,500 rays give p95 of 40.7 and 59.4 mm. In the first fit a missed visible sample could be 104 mm from the closest blocked sample in the plane. Both revised maxima are 14 mm. The reverse maxima are 6.0 and 7.3 mm rounded up. Along the ray a narrow miss can still expose a distant hull. The earlier side grid from 650 mm off centre retains a **1,035 mm peak** on the packet, up from 1,023 mm. Inspect the upper corner of the last tread at local X 1.525, Z 1.813. Across all 636,198 side samples early collision over 100 mm drops from 9,175 to 422. The peak remains a separate issue.

## Access, fit and cost

[Return sightlines](hatch.json) · [Exterior and interior approaches](entrances.json) · [Vessel fit](vesselfit.json) · [Occupied decoded routes](occupied-nif.json) · [All reservations](occupied.json) · [Fort gates](locks.json)

- From each arrival, 775 rays at each of three eye heights hit the hatch first in both streams. This checks a central 600 × 480 mm target. The exterior sweep found three clear visual sides on the Queen and one on the packet. Retain the packet's 185.3 mm visual floor offset and check boarding in motion.
- The two door poses match at the measured precision. The closest sampled lining to the outer skin is 54.2 mm on the Queen and 29.8 mm on the packet. All three vessel interiors pass the packed hull test. [Terrain](../../../../terrain/README.md) is the existing trial window. Actual water depths, grades and keel clearance to LAND still require the pinned heightfield.
- Both occupied holds pass at 23 stations. The decoded occupied replay also covers the 22 two-storey shells, including the separate Thornmoth barracks and gaol. All 219 stations pass with reserves in place. Closing the three gaol gates still denies their target routes. All [52 rooms](walk.json), [278 exterior points](through.json) and [91 lines](thorn-walks.json) retain their routes.
- Only the two near hold shells changed in [682 exported paths](meshes.json). Each gains 18 collision boxes, 216 triangles and 2,448 bytes. Placed collision totals are 4,788 and 4,488 triangles including the independent covers. Both packed visual streams for both holds match their predecessors byte for byte. All placement records, 74 DDS files and [exterior stock](inventory.json) match. Check actual physics cost in Skyrim.

## Two Lanterns

![Two cuts, colour, clay and coverage on packed and exported geometry](lamp.png)

[Raster and ray measurements](lamp.json) · [Original discrepancy](../../L1-02/joints.md) · [Registered inputs](registration.json)

At pixel 139839 (63, 312 in the 448 × 336 frame) the earlier double-precision trace just misses the bracket. The small white outline marks the test pixel. Single-sample GLES on Mesa llvmpipe with 24 depth and 8 subpixel bits selects lamp geometry in both cuts, with culling enabled or disabled. At quarter-pixel offsets five samples select the lamp and four select the wall. Packed and decoded masks agree on all 2,226 near and 2,054 far lamp pixels. Maximum lamp depth drift is 0.25 mm. This explains the static edge discrepancy. Keep moving antialiasing and engine checks open. No lamp mesh edits.

## Repeat

Use the [isolated export workflow](../sse/README.md) for both revisions with KIT_PROFILE=game. Keep matching room and atlas directories with each export. Apply [first.patch](first.patch) to the final source in a separate checkout to reproduce the first fit. Use absolute paths and the prepared sources, tools and game reader on PYTHONPATH. Use an EGL surfaceless GLES process for the raster comparison.

~~~sh
python cities/thorn/workshop/access/rung_check.py "$OLD" "$NEW" "$OUT"
python cities/thorn/workshop/access/ladder_band.py "$OUT/band.json" "$OLD" "$FIRST" "$NEW"
python cities/thorn/workshop/access/hatch_trial.py "$OLD" "$NEW" "$COAT/Data" "$OUT"
python cities/thorn/workshop/access/hold_trial.py "$OLD" "$NEW" "$COAT/Data" "$OUT"
python cities/thorn/workshop/access/barracks_trial.py "$NEW" "$OUT/occupied-nif.json"
cd work/Thorn
python src/vesselfit.py --strict --out "$OUT/vesselfit.json"
python src/lamp_raster.py "$NEW/Exterior" "$OUT"
python src/envelope.py
~~~

177 distinct tests passed across Thorn, terrain, shared stock, work records and export readback. Repeat affected tests after contact and closure. The next stock checks include the counter, cabin window, Imperial arch, guard cost and roof switches.
