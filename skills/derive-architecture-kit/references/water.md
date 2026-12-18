# Water, stilt housing and moored craft

## Choose what belongs on this water

Map the water surface, current, estuary width, inlet, shoreline, depths, mud bars, approach grades and possible crossing points. Read the project’s travel, trade and material culture records. Research local boatbuilding, ship types, loading practices and actual game images before designing a hull. Record which details are direct evidence, plausible borrowing or an inference from different waters. Keep a short source list by vessel, building type and harbour operation. Compare boat and shore studies at deck height, water level, from the opposite shore, beneath overhangs and from the aerial views. Use a human gauge on the same deck for the study.

For Gideon consult the material-culture and Gideon dossiers and Review/boat-studies.txt. The river quay serves shallow Nibenese traders with furled sails and working wherries. Use keel-free, unsailed paddled canoes and bound log rafts by the reed settlement. Treat a Tide-Born twin-hull dwelling as an inferred visitor. Keep Kothringi sail evidence separate. Provide moored craft only. Leave sailing, travel, cargo and crew logic to the game project.

## Take masonry below the bed

For each footing survey the deepest water beneath its entire scaled footprint, including the projecting toe. Give the operator the local water height, immersion and cover allowance. For solid Curtain, Bastion or Belvedere stock use `substructure.found(f, kind, immersion, water=local_water, cover=.55)` immediately after making the wall or tower and before fitting the shaft. Apply build.fit_defences once with the original key. Use an appropriate shared depth across equivalent spans. The 0.55 m cover is a Gideon trial setting. Gate openings need separate piers. Test both levels from swimmer height with the water temporarily hidden, including adjacent foundations, shaded joints, bed variation and collision. Confirm that no lower face can be seen from above the bed and repeat at game water level.

## Build the landing before the boat

Define local axes, low and high water, bed depth, freeboard, bearing length, landing stations and boarding side before choosing a hull. Test a gangway on a rotated host. In portcraft.landing use host=True for the paired supporting walk and shoe=True for the fitted boarding transition on supported small craft. Avoid duplicate host planks. BoatShoe meets a gunwale and RaftShoe descends to the woven bed. Compare removal of each tread with the fully supported arrival. Follow the actual sweep from street to cabin past steps, spars, line ends and rails.

Measure each painter from the served attachment to its pile. Build the line at its physical diameter with enough rise to clear the rail before sagging. Inspect the full curve against nearby hardware. Nonuniform scaling across a short lead can flatten a round rope. Check socket centres against packed faces. Keep an unused cabin socket off an open lighter.

In the Gideon example, src/port.py and src/estuary.py lay out the harbour. Bank repeats at 4.8 m. Support the gallery along ArcadeSeat from walked deck to column foot. Check the arcade roof, end bearings, flashings, drains, the wall walk behind it and the view through the arch. Landing runs from Z 2.61 to 1.01 m. Walk spans follow local Y. Keep trestle deck and knot datums distinct, nominally 2.6 and 2.622 m. Fit a supported Turn at a branch. Stop rails at the first supported post, stretch RailCord only between real anchors and terminate at EndTie. Adjust for the actual survey before reusing these dimensions.

Cut the piles into the bed. Show water wear, wraps, wedges, iron clamps, fasteners, rub boards, cut ends, repaired planks and a water gauge where useful. Vary fixed equipment by operation. Keep hoist bases and swinging arcs between landing axes. Trace the entire swept route with collision, the actual geometry, reverse movement and an overhead volume. Test moving between public and residential routes. Check that a brace, arm, mooring line or roof tie cannot catch an actor at a stair, doorway, turn or gangway.

## Adapt land and water dwellings independently

On water, support a dry platform from piles and diagonal bracing. Generate walls, posts, ridge and eaves from the same outline. Keep individual reed bundles over a sealed thatch field. Account for frayed ends, uneven overlaps, smoke opening, wet margins, woven wall panels, carved lintel, shutter and threshold. Test access from each boardwalk and a reverse look at the underside. Fit landing and ladder or stair to the local water range. Use the right wood, wicker, cord and rush grain axes. Test the end of each branch at the distant switch.

For mixed groups read examples/Huddle.json, examples/Cheek.json and examples/Stilt.json. Call rows, lib, jobs, survey = reed_set.design(spec). Group homes in ascending local X facing −Y, with a common working court or a clear spine. On land, use the court surface as datum. Fit a lean-to into its host through a ledger, return cheek, sloping roof and flashing. Vary the roof height and hearth positions across the cluster. For a detached hut vary width, height, porch and vent period in 2.4 m bays. Give a hearth at least two bays. Finish both ends.

For a pile group use the platform as datum and give low water, high water and bed relative to it. Vary branch reach, pitch and rotation. Verify every pile reaches the bed, cast down through the walked surface and up under the roof and test the hearth and escape route in each resulting room. Render the group from the water and from its shared space. Retain the service and exit sockets with the room jobs.

## Fit and test the moored fleet

Use src/boats.py, src/marshboats.py, src/portcraft.py and src/hold.py as examples. Separate keel or raft, stem, frames, planks or carved shell, rubbing strake, benches fixed to structure, working deck, cabin, hatch, mast step, rig, tied sail, fender and mooring points. Provide families by construction and use. Vary station count, length, beam, draft, deadrise, sheer, freeboard, covered length and access side. Preserve material thickness and working openings. The trading hull example starts at length 17.6, beam 4.8, draft 0.95 and deck datum 1.39 m. A small dugout requires a genuinely different section. Do not scale one craft down through human dimensions.

Build the wale, bulwarks, deck and posts from the same hull stations. Cap board ends at the break. Fit the shared oak and driftwood edge after displacement with fibre_stock.bind_selvage. Check both edges of the wave trim along each panel and across crest bevels. Probe each peened fastener at the centre and shoulders. Preserve a raised lip with seated backing.

Run deck grain fore and aft. In boats.deck_planks, give each station an increasing longitudinal coordinate, positive half breadth and deck elevation. Set an even plank count to suit the hull. Clip the outside boards to the sheer, stagger butts over bearings and give adjoining bevels the same seam vertices. Register the grain using length travelled over the rise.

Build the transom from the same course heights and projecting lap profile as the sides at each distance. Return each plank lip to the end with a fitted cut. Repeat at both ends and all handed corners. Match edges after displacement and test for reversed partners on the complete shell before buried-face removal. Check the packed version again from outside. Reconcile a missing edge with an actual opaque cover.

Under an open seam fit the lining to those same hull stations. A single face can disappear when seen through the stern. Where both sides can be seen, use Fabric.sheet for matching triangular faces with opposite winding. Limit this treatment to the exposed backing. Verify textured positions, UVs and winding on the packed triangles. Preserve the material group, hull, sockets, water datum and all other boards.

Test from just above the water, from a swimmer, from a raised quay, from aboard and beneath both ends of the keel. Include a line of sight nearly parallel to the underside. With rear faces culled, measure the depth and owner of the first visible triangle. Blocking open sky with a dark surface metres behind the intended joint can conceal a serious gap. Repeat the test separately on the end cut and lining. See tests/test_boat_deck_closure.py for near and far examples at 40 and 54.5 mm above calm water. Prove water exclusion separately.

Where decorative trim continues across multiple bays, use shared terminal rings and close the run at its actual ends, including boarding breaks. Preserve isolated parts with both caps. Verify opposite edge partners before culling, identical exposed vertex positions and UVs, and seated ends at the posts. Compare a close image and silhouette at the same camera before and after. The Gideon bronze runs save 328 triangles before buried faces are removed. Recount the packed saving for each hull.

Vary the seam laterally as a shared function of board position and beam station. Blend the offset continuously to zero before the sheer and at both ends. Clamp independent planing to vertical movement at thin bevels. Ease only high shoulder normals toward the laid plane, modulated by existing relief. Leave the caulking valley crisp. Verify the result under two opposing grazing lights, including variation along each long highlight and the peak normal departure. Check split vertex counts as well as triangle counts. At distance retain the sheer, end grain and readable post shoulders with fewer cuts.

Verify the signed area of every packed face in plan. Compare the total with the clipped hull footprint. Trace unmatched edges against the actual perimeter and test repeated butt joints for gaps, inversions and breaks in grain. Recheck the reduced mesh separately. When a seam shines, reverse the sun at a fixed camera and identify the first physical triangle behind each bright sample. A moving glint on a seated bevel is desirable. A sky hit through the deck is a failed joint.

Form each post with worked.mooring_post. Fit embedment, neck, head, crown and worn end grain to the load. Seat fibre_stock.seizing under the shoulder. Measure penetration around every wrap after shaping. Inspect end turns, lashings, underside pins, rail ends and fender contacts from the water and from deck height.

Use waterside.line between distinct three-dimensional tie points at least 10 mm apart vertically. Resolve Painter_ keys with waterside.fitted. Use a real section, commonly 44 or 50 mm in this fleet. Fit the measured run and fall to the nearest millimetre and limit sag to 24 mm per metre or 165 mm, whichever is smaller. Match both eye sockets and confirm the lowest point clears hazards. Test hull and gangway at each water extreme. Check the supported landing shoe, keel depth, freeboard and access to both ends. A floating end, stretched line or exposed pin needs a constructor correction before any reuse.

Load only enclosed spaces. Place the hatch frame at the fixed deck sill on the vessel, with a matching trap or load socket. Make the moving leaf and handle separate. On an interior check the matching return and the actual descent. Require one fixed host in the same section with the exact sill pose. Shift or remove the hatch socket and require failure even where the handle remains. Check headroom along the shaped interior and keep usable containers independent. Record the craft, berth, cabin, shore route, mooring, water datum, frame, entrance and boarding poses in the survey.

~~~sh
python src/berths.py
python src/waterline.py --out Review/waterline.json
python src/moorings.py --strict
python src/vesselfit.py
~~~

The mooring audit reads the packed city. It requires two round lines per vessel, both ends within 1 mm of a catalogued bitt, no line through another surface, 100 mm above water at the lowest point and no more than 120 mm of open water at a small-craft shoe. The vessel fit compares each cabin and hold lining with the outer skin of its own hull on a 250 × 100 mm station grid. Correct the tie height, pile anchor, shoe reach or hold section at the constructor and repeat both.

Read docs/waterline.md. Run near and far against the actual fleet and game datum. Measure exposed and hidden water area, intrusion, seams and rim clearance. Require at least 100 mm inside open wells for the current calm-water fixture. Add allowance for the target waves. Evaluate the two hulls separately. A raft’s wet logs need a dry walking deck. Check the water plane through apertures from above and below in the target game. Test every berth from street to cabin and back.
