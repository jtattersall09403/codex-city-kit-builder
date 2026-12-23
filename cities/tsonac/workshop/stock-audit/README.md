# Tsonac · shared stock survey · 21 December 2026

Level 1 inputs for [heritage and finish](../../work.json), [host requirements](../../authority/programme.json) and [native use](../../authority/furnishing.json). [Inventory](inventory.json) records each generator, near and mid extents, low corner, triangle and material counts, collision box count and sockets. All dimensions below are local XYZ millimetres. The table gives the near envelope including buried stock. Thickness differs from projection where the origin sits inside the part.

| Probe | Near size | Triangles near / mid | Reuse and outstanding work |
| --- | --- | ---: | --- |
| Market | 6392 × 3327 × 6720 | 12368 / 1104 | Thorn merchant porch. Reuse the opposing passage datums 2400 apart. Connect the Lower Market to its neighbours with the [new flat head](../stone/README.md) and custom return courses. |
| Jaw | 2639 × 985 × 1868 | 3696 / 328 | Carving isolated from Market. Adapt the tooth tenons and recessed throat to local stone. Its near face projects 887 from the porch datum. Check bearing and rain lip. |
| OldArc4 | 2220 × 1437 × 648 | 1384 / 112 | Fallen Ayleid archivolt segment. Reuse fracture and ivory moulding for exposed masonry. Height changes by 223 at mid. Recut ends against fill and inspect the switch. |
| OldNiche | 2444 × 1244 × 3162 | 5038 / 756 | Thorn Barsaebic remnant. Reuse the concealed arch bed. Omit the bowl and offering socket from the foundations. Build the separate Ayleid ribs and pockets. |
| Lancet | 1460 × 504 × 1894 | 454 / 200 | Dres window. Extract the pointed station curve for a recessed Velothi niche with a new blind back, vertical sides, soot and chipped spring course. Omit street shutters and 90 mm/m wall batter. |
| Vault | 2663 × 525 × 1231 | 100 / 100 | Shared continuous lining. Trial inner span 2200, spring 2100, rise 1000, 12 courses. Supply the carrying shell, collision, rib returns and a closed end. |
| Door | 2982 × 222 × 2969 | 1800 / 468 | Engaged Dres jambs. Reuse coursing and backing method. Measure the cut door leaf, stops, lock and movement independently. |
| Window | 2978 × 231 × 3135 | 2024 / 532 | Paired lining with ledge corbels. Check the full inward projection of 291 from local zero against screens, seated elbows and the adjoining wall. |
| Arm | 302 × 1191 × 187 | 3228 / 308 | Reuse plate and four bolt locations. Measure woven disc eyes and loaded drop before designing hangers. |
| WallLamp | 434 × 1226 × 977 | 2280 / 344 | Reuse the socket at (0, −964, −460) relative to the wall bracket. Check headroom, disc swing, awnings, light radius and overlap. |
| QuenchHood | 2568 × 1776 × 4216 | 1680 / 464 | Thorn open hood. Keep the workstation offset during the first survey. Add a stone plinth, quench drain, fireproof cheeks and a measured flue transition. |
| Fireback | 2760 × 1993 × 3505 | 6744 / 1132 | Gideon alternative with drain and fireback. The flue socket at (1011, −465, 3780) needs a new connection to the local roof. |
| Tools | 1801 × 233 × 409 | 948 / 264 | Reuse the rail behind the work edge. Test hook reach at 1720 above floor and hung tools against head swing. |
| HideRail | 2283 × 1097 × 2510 | 752 / 240 | Drying frame beside the tanning station. Recheck braces on sloping ground and reach from the drained terrace. |
| Sales | 1699 × 611 × 1007 | 3700 / 388 | Reuse the counter section and cap. Rework end relief and measure private passage, lab access, till, stock and shutter swing. |
| Kitchen | 1904 × 1719 × 6810 | 2376 / 400 | Quay House hearth candidate. Chase to 6800. Survey suspended pot, operator, chimney and guest route. |
| Oven | 1665 × 972 × 3398 | 3432 / 400 | Single-level alternative for Hearth Court and Cook Row. Local +Y faces the user. Measure pot and fuel access separately at each hearth. |
| Cargo | 1870 × 1868 × 1096 | 10312 / 72 | Crane footing only. Inspect relief loss and heel seating. Survey hook, crank and loaded stone through the sweep beside passenger access. |

## Clearances and commissioning

The [test](audit.py) uses [shared contact routines](../../../../review/clearance.py) at 0.1 mm tolerance. A centred 3200 × 2400 × 2700 passage and a 1500 × 700 × 2300 door prism clear both cuts and the collision boxes. Shifting them right by 300 and 150 respectively hits both surfaces and boxes. These tests isolate the stock before a room, threshold or leaf is attached.

**Forge risk.** A provisional 1807 × 1240 × 1595 Gideon box at the Thorn socket (0, −1623, 0) clears both cuts. Moving it 223 towards the flue hits 23 near and nine mid triangles while all three collision boxes still clear. Test visible stone as well as collision. Replace that assumption and the wheel and armour estimates with actual game bounds, animation markers and swept volumes. The integration agent owns all eight working craft requests, including forge and anvil under one provisional request, and the separate domestic pots. Verify the grave-iron recipe stage.

**Signs.** Six arms would submit 19,368 near and 1,848 mid triangles before rings and discs. Their bolts occupy X ±103 at Z −21 and X ±95 at Z +21. Check the actual disc attachments, wall substrate, both pedestrian sightlines and clear height before choosing a mount. Survey the two Xanmeer banners, hunter cloth, flag line, reed sap marker and paired route totems separately. Keep the hall faction socket on hold pending the [placement check](../../authority/README.md).

**Old foundations.** Promise p19 puts both traditions below Xanmeer. Study [the cut](../../concepts/studies/10-Masons-Cut.png) for the junction between them. Test an occupied descent, the concealed seam in both states, load transfer into the upper piers and return to council. Tselan’s quest chamber remains elsewhere.

## Recheck

Run `python -B cities/tsonac/workshop/stock-audit/audit.py` from the repository root. It rebuilds 18 small source samples in memory, checks finite packed triangles, equal attachment and collision records across cuts, six sign allocations, the craft service joins and the six paired clearances. It compares results with the saved inventory. Use `--record` only after reviewing changes and update the table with any revised results.

The measurements use fixed sample seeds, the game profile, assembly detail and retained buried triangles. Some probes are parts of other samples. Counts describe isolated source streams before final packing. Installed NIF shapes, compressed maps, light cost, game collision, room fits, native items and engine performance remain open. The survey awards no readiness score.
