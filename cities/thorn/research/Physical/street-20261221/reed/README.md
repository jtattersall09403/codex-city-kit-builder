# Third reed eave trial

Use reed_eave.py with the staged Thorn Fabric, thatching and worked modules. The open timber bay keeps the v2 post spacing, fork and plate bearing faces, five rafters, lower roof bed and five collision hulls. A second folded course with rounded front overlaps the first. Pairs of ties sweep up and over both courses. Crossed bindings at the knee heads and branching straw lines on the posts pick out the bearing points. The near course uses fewer transverse divisions and four-sided rope strokes to control the added cost. At forced mid the raised course remains, the rope turns merge and the post ornament drops out. A worked longitudinal chart applies to the lintel at both levels.

The centre study suggests a reed screen and rear structure. This stock leaves the passage open. Keep the wall, roof continuation and decking as separate placements. The front bindings are local returns into the wood, a visual indication of lashings. They do not simulate rope tension. This geometry has no gameplay or NIF approval.

## Recheck

Run with the third generator available first on PYTHONPATH and THORN_MATERIALS pointing at the staged materials/index.json. Use the existing workshop dependencies. The two tests are independent processes.

    python test_reed_eave.py
    python profile_check.py > profiles.json

The existing packed game-profile test measures foot, post, fork, plate, rafter and underside contacts with signed vertical intersections. It checks finite geometry, UV area, five identical near and mid hulls and a 1.70 × 2.20 m clear central collision envelope. The 4 × 4 bay returned 3,298 near and 1,248 mid triangles. The translated and rotated 3.2 × 3.85 bay returned 3,184 and 1,200. Maximum sampled transfer error across both was 0.00023 mm. See before.log for that run.

profile_check.py uses the two batch keys and dimensions with hidden faces retained. It reads surface derivatives of both complete front lintel triangles after relief. V along the driftwood grain must run within 0.1 degrees of horizontal. Its 61 lateral positions and six offsets along the pitch sample the extent of vertical overlap where the two folded courses meet. These tests have no visibility requirement and must run before culling. They cover the two tested widths only.

For actual packed batch archives use these commands with the folders containing Standard and Narrow34. ReedNarrow is 3.2 m wide in Narrow34.

    python chart.py "$SECOND" > v2.json
    python chart.py "$THIRD" --strict > v3.json

The second lintel was horizontal near and 90 degrees from horizontal at mid. The chart checker measures both packed cuts independently. It also excludes any triangle box or oriented hull bound intersecting the centre 1.70 m below z=2.20 m. The packed archive keys influence the procedural surface seed, so counts after burial may differ from standalone test counts. Confirm visual changes in the actual near, forced mid, rear and diagonal renders.

## Actual third group

Run `python verify_views.py "$THIRD" v3.json > replay.json` and `cmp opened.json replay.json`. I opened the twelve native frames listed in opened.json in grey and texture. Standard and Narrow34 have matching Line-0 and Line-1 cameras at width 1024 and Back-0 at width 896. Both widths show the dark horizontal lintel with narrow diagonal crossings in the textured near and forced mid views. The mid timber now keeps its horizontal grain. Both lintel triangles on both cuts in both packed sets measured within 0.000000000001 degrees of horizontal. All five hulls clear the central corridor on both widths. Conservative lower visual bounds across that corridor are 2.700 m and 2.440 m. These assemblies retain all 3,358/1,248 and 3,242/1,200 visual triangles respectively. The burial reports were empty. Before culling, 1,464 profile samples show 26.85–79.94 mm of vertical overlap between roof courses.

* At 4 m, the round lower lip is readable in grey, with a broken dark line where the upper course overlaps. Four pairs of ropes mark stations across the face. Gold chevrons show below the post bindings in texture. The line becomes nearly continuous in forced mid as the lip facets flatten and individual rope turns merge. The bindings across the lintel are much clearer in texture than in the shaded grey view.
* At 3.2 m, the right roof tie sits close to the edge and the post markings line up below the two outside braces. Four pairs of ties and an interrupted horizontal shadow persist. Mid keeps the two broad tiers but loses the slender post incisions. The folded course still reads as a pad compared with the study’s dense irregular stalk ends. The raised ties should meet a higher contrast ridge and deeper eave bundles in a closer pass.
* The two rear views show five rafter heels and four sky slots over the lintel. These are open intervals between supports. Verify termination against a host before enclosing or joining another roof. The rear edge is a straight cut and the back-light suppresses detail in the fork. Neither view resolves the material finish beneath the lip.

These are group diagnostics. No moving transition, separate twelve-cell review, fitted rear host, native export or in-game claim follows from them.
