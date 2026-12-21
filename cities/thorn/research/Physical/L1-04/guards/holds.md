# Saltrice Queen and Thorn packet cargo sides

[Four views](holds.jpg) · [Decoded comparison](holds.json) · [First fit before closing the floor margins](holds-intermediate.json)

The previous collision boxes used the narrow end of each pair of planks for the whole bay. Along the taper they stood well inside the visible sides, and elsewhere omitted the projecting rails, frames and knees. The fitted boxes use both slopes and include the twist across the four corners. The timber members use the kit's beam axes. Both Thorn cargo plans opt in. The two visible triangle arrays match their predecessors exactly, including the separate hatch.

## Decoded side scatter

From 650 mm each side of the centreline, shoot sideways on a 10 mm grid. Skip 230 mm beside each bulkhead, the bottom 110 mm, and the upper 280 mm below hatch level. Each ray must hit both streams. The p95 columns give absolute depth errors on the negative and positive Y sides. The last columns count collision more than 100 mm ahead of visible material, then the reverse.

| Hold | Rays | p95 mm before | p95 mm after | Collision ahead, before → after | Visible ahead, before → after |
| --- | ---: | ---: | ---: | ---: | ---: |
| Queen | 367,048 | 264 / 208 | 49 / 44 | 104,277 → 6,630 | 15,758 → 1,401 |
| Packet | 269,150 | 160 / 181 | 64 / 72 | 45,142 → 2,545 | 10,240 → 5,108 |

The ladder still has a solid incline behind its rungs. Repeating outside the 1 m X band centred on the hatch leaves 161 early collision samples on the Queen and 76 on the packet. The complete count above includes the ladder. The packet's largest absolute discrepancy rises from 945 to 1,023 mm in that band. Retest rung gaps alongside hatch activation and safe boarding.

## Inspection

Read the sheet from diffuse through old and new collision to the two depth comparisons. Cyan marks early or unmatched collision. Gold marks early or unmatched visible geometry. The threshold is 100 mm. The broad cyan flank panels recede and the pairs of rails become visible in both holds. The first fit left 153 and 196 unmatched pixels at the packet's floor edges and one at the Queen's in Trap. The floor used the narrower end of each bay. A closing strip aligned to each tapered plank edge now brings all four views to zero unmatched pixels. Check the remaining gold stripe at the packet's upper rail, fittings beside the mast and cyan slots on the ladders in game.

Placed collision grows from 1,524 to 4,572 triangles for the Queen and 1,536 to 4,272 for the packet. Their shell files grow by 34,544 and 31,008 bytes. Both holds pass decoded visual and collision walking checks at 23 stations and four lines combined. Engine cost, dynamic actors and projectile behaviour remain open.

Run `python cities/thorn/workshop/access/hold_trial.py OLD_EXPORT NEW_EXPORT COAT/Data OUTPUT` with the prepared workshop sources, tools and game reader on PYTHONPATH. The old export is the isolated trial for f2cd8e1. Each new atlas link needs its corresponding room.json beside the atlas directory.
