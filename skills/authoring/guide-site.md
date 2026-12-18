# Fit and audit a complete place

## Establish the unit of site authorship

Draw the ownership polygons before placing façades. Assign a public front, arrival, party wall or return, rear limit, bearing level, overhead limit, runoff direction and intended use to each plot. Carry the boundaries through corners, terrain changes and upper floors. Label each independent civic building and explain why there is space around it. Use a stable parent for a shared street and a distinct ID for each installation. Parallel agents can work on neighbouring sectors once they agree the shared edge, water and height datums, ownership of joints and test cameras.

Set a scale figure beside the approach, a section through the deepest plot and a standing clearance volume beneath every projection. For the Gideon implementation use 70 units per metre. Sweep a radius of 32 units at 128 units tall. A typical frontage bay is 3.2 m wide with a 3.4 m storey. The entry opening is 1.50 × 2.29 m with its load socket at local Y = 0.103 m. Test the clear opening after jambs, threshold, leaf swing and head trim. Recalibrate for another target.

## Occupy the entire depth

Project the rear of each plot onto the actual retaining face, curtain or curved host at both ends and every change of chord. Clip to adjacent boundaries. Subtract public and private reservations at each level. A continuous rear room, wedge of occupied floor, stepped service range or vaulted passage below upper rooms can take up the depth. Use the host as part of the building. Set beam bearings, cut floor ends, close inaccessible slits, suppress buried decoration and blocked windows, fit wall flashing and drain roof valleys. Follow the radial structure of an arena. Wrap corners in plan and section. Separate doors to stands from houses and respect queues. A line of lean-tos at a ruin can share the surviving masonry and a common work court.

Measure the residual polygon area and widest gap at each level. Resolve all of it. A few extensions or a covered walk alone leave a problem wherever unplanned space remains. An intentionally open alternative needs boundaries, surface, drainage, activity, dressing and access. For Gideon run the following in the prepared city after generating the route, wing, space and daylight surveys.

~~~sh
python src/host_audit.py . --decisions plans/host-decisions.json --out ../scratch/house-sections
~~~

Compare opportunities.json, households.csv and the assignment footprints to the installed meshes. Planning coverage and actual closure are separate counts. Test a previously unseen corner with a sloping abutment, a constrained passage and a changed neighbour. Inspect rear rooms, cut sections, the wall walk above and oblique roof views. Check light and air for any room that lost an opening.

## Finish all the intervening ground

Give each street, alley, yard, court, footway, pier, stair, bridge landing, drainage way and outbound road a named open-space record. Include its polygon and vertical band, connections, owners, use, construction, surface layers, edge treatment, maintenance, permanent fixtures, clear areas, wet state and required views. Resolve overlaps by intended use and store the exposed owner at each height. Difference the result against the entire domain. Require zero unassigned ground inside the walls. Sample actual upward faces, terrain breaches, coincident skins and concealed voids. Inspect narrow slivers with sections as well as a raster. List every ground domain with what a visitor should find there: the walled area, wall body and gate passages, the bank below the wall, quay, each outbound road, gardens, remote wards and banks. Give each one covered, named soil or natural ground as its expectation, its owner and, for soil, the landscape layer and grass intent. For Gideon run the following in the prepared city.

~~~sh
python src/landhits.py atlas plans/ground-intent.json --out Review/ground --strict
~~~

Terrain counts as seen from the sky, from 1.8 m above the sample or along four eye rays, unless the sample or eye is inside closed masonry. Read landhits.json and the map of each domain. Red is open to the sky, blue is under cover and orange is seen only at a slant. Correct every cluster in a covered domain at the generator that should have closed it. Record a deliberate bed inside a covered domain as an allowed box with its reason.

Grade crown, gutter, kerb, paving beds and thresholds together. Arrange stone by function, wheel loads, drainage and repair history. Vary width, bedding, wear and joint direction without leaving a trip. Use raised footways, softened crossings, scuppers, worn aprons, settled margins and drain covers where they serve the street. Connect the pavement continuously around corners. Carry the same care along approaches outside town. For deliberate bare soil, supply a bounded paint mask, desired landscape layer and grass or grassless intent. Resolve actual texture records and grass lists against the destination load order. Test a copy in game for bleed, clipping, tiling, path clearance and grass through floors.

Choose ground dressing from the local activity. A cargo route may want fixed rubbing strips, edge rings and socket scars. A court may have worn waiting steps, grilles and a stone bench. A service alley needs runoff, splash and repairs. Vary combinations by stable local IDs. Leave usable empty stations. Use ground_dress.place after establishing the bearing height. Probe every support and shadow.

Write the daily use of each space beside its fixed stock. In Gideon plans/stations.json gives each zone a use, a count of wall seats and tether posts and a list of empty pitches as role, width and depth. ground_dress.furnish proposes every wall and edge slot, finds the wall behind a seat with six horizontal rays, sweeps the standing room and head room, beds the stock on probed paving and moves a seat back onto the measured face. A pitch takes the roomiest clear rectangle with the attendant on its open side. Keep 2.2 m free on both sides of every arcade bay. Cast one ray up from each accepted station and reject it where the first face is seen from behind, because paving can run on under a solid tower. Fixed stock enters the layout in its own Public section. Pitches stay as envelopes in survey/ground-dressing.json for a separate stall, cart or attendant. Unmet items are listed with the rejection counts by clearance, bedding, grade, backing, obstruction and enclosure. Never force one. Change the programme or the space, then audit all spaces.

~~~sh
python src/realm.py --views Review/ZoneCross --views Review/ZoneFoot
~~~

Read realm.md with the Cross, Foot and Plan view of each space. A row counts level paving, fixed stock by what it offers, envelopes, travel out and back on both streams and the views present. It cannot tell whether the place looks used. Keep separate container geometry, collision, activation position, owner and reserved CONT reference for interactive storage. Test transfer and persistence in game. Keep loose clutter and actors outside the static build.

## Check the construction at every boundary

* Follow the roof from ridge to tiles to gutter and discharge. In the reference kit use roofing.fitted for matching stock and roofing.cover_between for fitted spans. Inspect exposed lips, broken joints, ends and undersides. Check from below, above and the next room. At stair turns mitre the landing to the flight tangents and remove intruding layers from every supporting surface.
* Give a balcony a reachable door, loaded beams, full returns, guards, landing and clear turn. Check fittings.wicket and the rail sockets. Seat lamps, chains, fixings and attached growth against actual material. Verify the same multiscale surface irregularity on a finial, exposed beam, plinth and bracket as on the rest of the façade. For defects compare SURFACE_DETAIL=edge with the standard cut and master. Inspect polish.cut_profile for turned work, dressed_stock.course for projecting stone and streets.fluted_order for a fluted column. Correct the producing family.
* Read lore by builder, date, patron and later use. Record evidence and inference in motifs.json. For example distinguish Barsaebic Twyllbek’s fractured white stone from the erased arms on Giovesse’s DucalBase. Keep watch-akatosh local to its historical context in votive.tablet. In records.writs leave the seal unset until the patron is known. Verify original carving, re-cutting, tool direction and removal scars under grazing light.
* Map services to culturally legible marks. Vary board, bracket and attachment independently. Keep approved designs. Use heraldry.factor_design for the trading company, signpaint.fields for worn pigment over timber and fittings.links for suspension. Inspect both faces, full-size and mip levels, links, seat and head clearance. Run signfit.py on both hands and all cuts. Distinguish a sign, an older stone motif and a replaceable banner. Query `python tools/inspect_city.py --banners` from the checkout. Check banner_register for the count, host, rail position and outward normal of each panel. Leave assignment of replacement cloth to the place author.

## Test the whole journey

Walk approach, turn, shoulder, doorway, landing, ascent, room, return and onward destination. Include every ordinary door and all remote routes. Test the actual patrol, delivery and follower paths and the waits at gates and ferry points. Require the intended two-way network to be strongly connected. Inspect the route taken, short local crossings, direct line of travel and visually confusing detours. Inspect overhead projections on both visual and collision geometry. Recheck with all permanent fixtures installed. In Gideon navigate.py stands one body clear of each side of every arcade bay and at each public seat, tether and pitch, and reports the distance out and the distance back for every goal. headroom.py walks a body through each arcade bay until it stands clear on both sides. Do not sweep further, because a covered walk turns along the wall behind its arcade. Investigate any goal whose return differs by more than 3 m or 5%.

For Gideon use `python src/aproncheck.py plans/toll-walk.json` to compare visible height, terrain and collision along and across the paved opening. Adapt probe spacing to the narrowest obstruction. Record worst errors, missing supports and signed offsets. For a suspect seam use screenray.py with the original view, pose file, frame size and pixels on both sides. Recover actual placement, face, material and height before changing the producer. Keep a dependency receipt for each review. Recheck affected positions, route segments, shadows, room interfaces and the broad skyline using the delivery procedure.
