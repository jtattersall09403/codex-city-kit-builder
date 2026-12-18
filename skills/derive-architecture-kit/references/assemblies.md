# Level 2 · Assemble buildings and the spaces between them

## Derive the smallest useful kit

Start with the local building tradition. Draw one complete load path from roof to ground and one water path from ridge to outlet. Measure the spans people could build with the available stock. Identify what can be lifted, bent, lashed, cut, fired or repaired locally. Let those limits determine wall depth, post spacing, pitch, openings and how a building grows. A courtyard house can gain a shaded return. A raised dwelling can acquire another framed platform. A heavy masonry terrace can share a bearing wall. Give each tradition its own construction rules before choosing ornament.

Build a short ordinary example, a long working one and a constrained corner. Break them apart at actual construction joints. Write down which dimensions must agree across the joint, which can vary and which side owns the closure. Use these decisions to keep the kit small.

| Need | Reusable solution | Keep fixed |
| --- | --- | --- |
| Longer frontage | Repeat a structural bay and change end conditions | Opening sizes, bearings, wall thickness |
| Different occupation | Select a door, light, shutter or blind panel in the same frame | Sill, head, clearance and floor |
| Irregular plot | Cut a return from two surveyed sections | Contact planes, ridge endpoints, passage |
| Weather or repair | Choose a few compatible exposed, sheltered and repaired pieces | Supports, sockets, collision, distant fit |
| New owner | Swap an independent board, cloth or emblem | Host mounting points and access |

Reuse identical meshes at different poses. Keep variation in assembly choices wherever possible. Make a fitted mesh only when geometry changes with a measured span, cut or slope. Key it by local dimensions, handedness and construction state. Save enough inputs to regenerate it in an empty process. Count distinct meshes, textures, material sections and visible references alongside the triangles in a complete busy frontage. A cheap rivet repeated on hundreds of independent references can be expensive. Group permanent details that always travel together. Keep replacements and interactions independent.

## Specify the assembly contract

For each recipe declare the pivot, facing, bearing planes, insertion depth, permissible dimensions, exposed sides, attachment sockets, clearance volumes and required neighbours. Include its underside, rear, roof and far representation. Separate the part's physical envelope from its nominal grid extent. Projecting pegs, eaves, battered feet and footing steps matter at corners. Record the wall face an attachment may penetrate and the depth it must clear on the other side.

In the Gideon repository use `kits/core/compose.py` and the regional constructors under `kits/blackwood`. In `compose.compile_plan(spec)`, give each `site` node a unique sibling `id` without slashes. Choose `piece`, `recipe` with `parameters`, or `use` naming an entry in `definitions`. Attach nested `children` in the parent's frame. Use metres east, north, up. A front faces local −Y. JSON `pose` is [east, north, elevation, counterclockwise degrees]. Internal placement yaw is radians. Rotate the local socket and its normal together before translating the point. For the separate Gideon `plans/streets.json` format, use `blocks.plots` with [east, north, degrees] and [plot ID, width, levels] triples. The site supplies elevation. Preserve unit scale for Leaf, Casement, Hatch and Strongbox.

From the repository root run `python tools/city.py plan --input examples/trades.json`. This checks placement generation. With a baked atlas, work in `work/Gideon` and run `python src/compose.py plans/trades.json ../TradesTrial` using a fresh destination. Run `python src/fit_test.py` for repeated and rotated cases. The trades example puts Dyeworks, Weaving and Tannery on a 28.8 m front at 17°. Expect 96 placements including three Leaf, one Casement, four Party, nine Pan2 and four Firebreak2 pieces.

## Fit an occupied block

1. Mark the working entrance, rear access, delivery turns, flue, drains, usable daylight and upper access before choosing bays. Fit both sides of the street where attached construction is customary. Resolve each break as a named passage, yard, court, water access or other intentional use. Keep open galleries and stands outside. Reserve real routes into enclosed wings, upstairs rooms and occupied bridges.
2. For a straight level terrace use `row` with at least two uniquely named `plots`, ordered along local +X about the combined footprint centre. Give each integer `width` in 3.2 m bays and `levels` in 3.4 m storeys. Set common `depth` to 1, 2 or 3 bays. Count `entry` from zero at local −X. Use `balcony=[[2,1]]` for the third bay of the first upper floor. An integrated `shop` needs at least two bays and entry at `width // 2`. On a grade, split the run and fit the actual rise at the junction.
3. Cancel facing windows and duplicate side walls. Carry one shared bearing through the lesser height. Close the taller cheek, continue floor seats and flash the lower roof against it. Check firebreaks, valleys, chimney outlets and gutter returns from above. For a dormer use `roofing.dormer_pose` on the actual slope. Save the Soaker key and check the underside against every tile crown across the seam.
4. At a turn intersect front and rear baselines separately. For `return`, supply `ends=[p,q,a,b]` in the first wall frame. The cuts are p–q and a–b. The boundary p–a–b–q must be convex, counterclockwise, each edge at least 1.64 m and each successive edge cross product at least 0.36 m². Select one to three levels. Use `passage=true` to retain a through route. Change a neighbouring setback or bay count if the wedge fails. Check diagonal headroom beneath the lamp and soffit.
5. Section the back through the complete host volume. Allow for retaining wall batter, spurs, ventilation, runoff and parapet access. Suppress covered windows. For `gallery` use span 2–10 m, end depths `left` and `right` 1.95–8.71 m, pitch 0.35–0.65 rise/run. Limit depth difference to 1.21 times span and check the high seat against the parapet. Gideon's backing survey checks 81 stations within 2 mm of the bearing.
6. Fit curved edges by sector. Gideon's `arena-join` takes `start`, `count` of 1–8 and two local `rear` points. Count 36 sectors counterclockwise from −Y. Keep gates 9 and 27 clear. Preserve spectator exits, supporting ties, workshop fire separation and delivery access.

Measure shared bearing at matching elevations, isolated ordinary footprints, unused frontage and longest empty interval. Exclude decorative contacts and shared paving. Inspect both street directions, each roof joint and the alley from inside.

## Choose the occupied boundary

* Around a street turn, use the turns in examples/saffron-hook.json and the corner tests in tests/test_street_turn.py. Derive the common floor, supporting web, roof mitre and room from the same intersection. Test each hand, obtuse and acute angles, and a solid and a walk-through ground storey. Aim enclosure rays above the ceiling and below the verge as well as at the party wall. Check upstairs boards even when the walls seal perfectly.
* Along fortifications use curtain-band. Measure each rear bay to the actual inner wall, return it into the next bay around bends and close the tower ends. Match wardrooms to that same survey. Sweep the guard route on the parapet and reach it from a legitimate stair. A private loft should not silently open on a secure rampart. Document any departure from the study in the corresponding grid cell.
* At a retaining edge use terrace-row. Place the origin at the left rear corner, with the street toward −Y. Set plots three or four 3.2 m bays wide and give knots in the whole row frame. Use the same knots, pitch, wall height, datum and plot keys for terrace_row.cells. End the actual upper rooms at the wall, with fitted cheek returns. Measure the whole band by polygon difference and sections. Assign the space beneath to public use only where both lateral approaches, the pavement, drainage and overhead clearances work.
* For an inhabited market use market-row. Provide one upper opening per plot, a continuous weather bed below the gallery boards and an accessible covered street. Count stall, lamp and growth bays from zero across the run. Leave each shop entry clear. With two three-bay shops, reserve bays 1 and 4 for approaches. Use market-walk separately only for a frontage already fitted for a continuous gallery. Avoid duplicate balcony slabs.
* Beside an open arena use the measured sectors in examples/arena-rooms.json and the drumrooms tests. Cut the back of each host on the actual curve, reconcile every passage centre and keep the ring outdoors. Check returns, service counters and stair intrusion from both room and yard. Sweep public and combatant routes separately. Keep sumps outside the route.

Test the whole assembly by casting down through seams and along each end, including the approach around the last column. Extend the authored ground beyond each turn. A navigation raster can bridge a real slot. Test dense support and headroom against the packed render geometry and collision at both distances. Place a second camera beneath the exposed ends.

## Vary detached buildings by use

Give a freestanding building a reason for its separation, a finished back, a working approach and an appropriate foundation. Vary proportions, entrance side, grouped openings, porch, service wing, roof direction, repair and exposure together. Follow a consistent household or workshop practice. Avoid alternating the same pair of silhouettes down a street.

| Gideon recipe | Controls and fit |
| --- | --- |
| `house` | Set `bays=[width,depth]`, `levels`, per-storey `style`, `blank` sides and `roof` hip or pitch. Split roofs above 40 bays into independent wings. |
| `hut` | Repeat 2.4 m sections with `count`. Width 5.68–8.7 m, height factor 0.95–1.24. Select porch and ventilation. Keep the door at stock size. |
| `outshut` | Fit a rear ledger facing −Y. Width 4.36–8.2 m, depth 3.28–7.2 m, rise 1.13 m to 0.61 times depth. Select `bench` −1, 0 or 1 and a returning `cheek`. |
| `lodge` | Choose Fork, Ripple or Spate trim. Keep a clear doorway wedge and check headroom below individual thatch tails. |

## Carry the street to every threshold

Assign every surface a boundary, purpose, finish, grade and owner. Draw a continuous section from threshold through footway, gutter, carriageway and approach. Give water a real outlet and preserve access around permanent ground fittings. For a terrace row set datum to finished rear paving minus sill elevation, between −0.55 and −0.03 m. A street at −0.024 m and sill at +0.011 m needs −0.035 m. Keep the room datum fixed.

Cut paths against the actual ring, stairs and returns. Test whole cuts, residual strips narrower than a joint, disconnected paving and oblique junctions. Use the same tolerances and course grid to decide whether each island retains a stone. Remove unsupported collision and reject a wholly empty walk. A continuous bed can bridge small joints. Fit its boxes to the surviving footprint, protect holes and step openings and preserve independent collision for a standalone flag. Check the visible underside, first contact height, slope and actor clearance along and across seams, including at dead ends and raised coping. Reopen a joint in the test and verify the detector catches a real drop.

For broad courts use paving-field at the south edge midpoint. Give width and bands of [depth, stone, block length, course depth] in metres to whole millimetres. Choose a pitch and course from 0.52 to 1.4 m. Let the recipe distribute the cut across sections no wider than 5 m. Draw the bands to reflect traffic, maintenance and frontage. For a drained market-row keep continuous paving 35 mm below the sill at local Y from −3.780 through −2.740 m. Verify under the margins, elbow, grate and foot of every post. Carry the bed through adjoining cuts. Recess a core behind joints where a view below would reveal daylight.

Run python -B review/assembly_walk.py examples/court-market.json from the repository. Supply walk records with unique id and ordered points in the composed frame. Include offsets, turns, flanks, entries and a transverse route across each landing. For each segment the test sweeps overhead clearance and samples support at least 201 times, at most 25 mm apart in plan, on visual and collision geometry at both distances. Deliberately aim additional rays through seams, along nosings and underneath lips. Probe the true cut polygon at skewed corners. Repeat narrow passages with a finer navigation grid and reconcile differences against direct sweeps.

Build a fresh viewer with tools/compose_preview.py using docs/compose-preview.md. Compare both approaches with paired study crops and inspect in neutral grey and native texture. Remove a suspected redundant member, keep the camera and test its role again. Use review/stock_reuse.py and review/stock_roles.py with the current fit_test.py results and matching catalogue to separate aliases from real structural variants. Explain every single-use piece by measurement or failed substitution.

Carry changes of grade across the full section. Use lanes.install with explicit breaks through both shoulders and a joint bed at a bridge approach. Spring the barrel from seats on both piers and test the underside collision. Trace the drain from the grate out through the masonry with visual rays. Retain a continuous walking hull across the grate. Walk both directions, turn at the landing, and probe where the shoulder and road change pitch independently.

Use `lanes.Apron(start,end,run,drop,landing,side=1)` for a falling crossing. The level lip spans at least 0.5 m with at most 1 mm height difference. Positive side falls left along the lip. Limit drop/run to 0.125. Stop the kerb at the crossing and continue drainage. Probe both shoulders and the centre in each direction.

Place `doorway` at the unraised house's sill with pavement −0.29 to −0.24 m. Select Set, Bow, Split or Narrow steps, `boot` −1, 0 or 1 and optional `pipe=[x,tail,storeys]`. Avoid duplicate stoops. Reserve balcony, shutter movement, drain stack and neighbouring signs before adding shade or rooted ivy. Leave a crowded socket empty.

For `kerb` supply `slots` as [part, station, lowest bed, highest bed]. Survey one continuous bed over `ground_fittings.KIT` radius plus 35 mm. Seat at the highest sample. Allow 15 mm relief for drains and covers, 45 mm for end guards. Separate centres by 4.4 m and identical stock by 10 m. Use `ground_dress.plan` for surveyed networks. Exclude cartways, walks, door approaches and standing positions. Keep stable choices per host and slot. In the district build, register fittings before baking and call `ground_dress.place` once after closing the near stream, before counting references. Verify the guard bypass and record actual supporting placements.

## Bind services and motifs independently

Reconcile local vendor, travel, civic, training and religious assignments by stable ID. Resolve multiple services at one door. Reject unknown IDs. Gideon's `sign` uses `service_id`, integrated shops use `shop.service`. Home, fence and trader-fence remain silent. Choose shield, round or bound `board`. Mount the two-sided Mark at the same pose. Preserve separate game records for services, usable equipment and actors. Reserve their occupied, approach and animation volumes.

Seat bolts in the actual band or fascia. Run `python src/signfit.py atlas --output Review/signfit.json` in the baked workspace. Test four bolts and a 5×3 plate grid in both streams. Reject missing support or offsets over 6 mm on the 8 mm seat. Check both approaches, backlighting, wind movement and clearance above the highest tread. Confirm the supporting face belongs to the right building.

Record builder, construction period, later repairs, current patron and removable banners separately. Bind each motif to evidence, named hosts, placement count and orientation. Distinguish interpretation from documented ownership. Preserve unknown or erased arms. Clear inherited patron bindings when reusing a kit. For example, keep Gideon’s raised tankard on Medallion and sail on ReedSign. Reserve MarkTopal with GuildBoard for an explicitly commissioned change. Keep paint on the timber grain and relief in its actual medium. Test a plain carrier and a substituted owner without changing adjacent shops.

Repeat every new combination at another heading, width and handedness. Exercise invalid inputs. Rebuild from its saved plan without the first settlement. Check loads, fit and occupied routes on visible and collision geometry before offering it as reusable stock.
