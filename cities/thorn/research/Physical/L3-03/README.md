# Combined town and fort checks · 20 December 2026

The [second pass](court/through.json) moved the lamp clear of the offering bowl and added two shrine approaches. Both meshes now pass all **91 lines, 278 named points and 187 local segments**. Each sweep has 10,523 bearing stations. The [revised geometry](court/inventory.json) has 8,993,483 near and 1,013,979 distant triangles. The room schedules and the count of unique definitions are unchanged.

## Baseline before the two shrine checks

The tested exterior has 2,041 placements. The game-profile scene instances 8,992,183 near triangles and 1,013,571 far triangles. These are whole-survey totals before culling, including the review terrain. [Survey hashes](registration.json) bind the atlas, both binary streams, terrain, placement inputs and source files. The [grade](grade.json) uses the trial heights.

| Test | Result | Scope |
| --- | --- | --- |
| [Parcels](parcels.json) | 49 dry plots and 6 field groups | Plot envelopes and setbacks. The fort wall-centre square is 3.866 m from the bank. About 18.11 m² of the city curtain corridor overhangs water. Verify support at the water wall. |
| [Direct sweeps](thorn-walks.json) | 89/89 lines per stream | 10,502 bearing stations each, continuous body prism above step. Includes both sides of four stalls, six harvest approaches, field Hist and wherry. |
| [Through routes](through.json) | 274/274 named points each way, 185/185 local segments | West end of road 346 as origin. Maximum offset 253 mm on collision, 422 mm on render. Strong connectivity plus local path checks prevent a detour from hiding a blocked segment. The two surveyed grid streams share the rendered LAND surface. Direct sweeps use the separate offline collision proxies. |
| [Rooms](index.json) | 52/52, 333 stations | Local high-resolution Recast and direct sweeps. Twenty-eight numbered houses, 17 named city buildings, four garrison buildings and three ship interiors. |
| [Entrance pairs](entrances.json) | 50 door leaves and two hatches clear | Actor approaches, inside and outside. A load transition still needs a game record and a follower trial. |
| [Occupation](occupied.json) | 52/52 clear | 128 proxy objects. Moving occupants and specific asset animation bounds need separate checks. |
| [Lock test](locks.json) | All three routes unavailable with barriers closed | The two prison cells and the customs store. The test uses proxies. It cannot establish whether the game's jail script assigns the player here. |

An early tester clipped floors below −1.2 m, discarding the well of the wherry. Direct checks now follow the actual route elevation. The global walker previously discarded all surfaces below Gideon's +0.21 m. This site sets a minimum of −1.4 m, 100 mm above the sea. A coarse walk then exposed the stays crossing boarding head space. Raising the mast attachment by a metre closed that gap in both grids. A separate stall check exposed a porch cutting into the factor's space. The sale counter moved from (−46, −87) to (−46, −85). Verify those cases explicitly after altering a roof, mooring or shop.

## How many pieces

The [inventory](inventory.json) records uses and both triangle counts. The [identity audit](stock-count.json) compares draw-batch materials, exact stream contents at both distances, hulls and sockets. The layout needs 342 local definitions across the joint exterior and 52 separate room atlases. Two existing door types account for all 52 duplicate definitions. Deduplicating leaves **290 exact definitions**. One is diagnostic land. Every retained definition has a list of placements that would lose geometry without it.

| Exterior role | Distinct packed keys |
| --- | ---: |
| House, high gable and warehouse, excluding common doors | 26 |
| Fort facings and entrance variants | 7 |
| Fort perimeter, yard and fittings | 22 |
| Fitted street patches | 42 |
| Fitted wall closures | 13 |
| Mooring runs | 5 |
| Marsh woodland | 5 |
| Batched bank vegetation | 72 |
| Other exterior stock including common doors, water, fields and historic masonry | 45 |
| Diagnostic ground | 1 |
| **Exterior total** | **238** |

This minimum holds for this fixed placement programme, material assignments, draw ordering and local frames. A batching change or a new assembly grammar changes it. For example the 72 bank outputs come from one seeding pass. Each occupied room bakes one shell from smaller elements. The 290 figure cannot serve as a count of individually modelled components or a minimum over all possible designs.

Rebuild with the [workshop commands](../../../STATUS.md). The working folder keeps the full route traces under Review/nav-*.json and local segments in Review/direct-*.json. Use those for diagnosis. No game-side navigation, playthrough, export or runtime acceptance is recorded here.
