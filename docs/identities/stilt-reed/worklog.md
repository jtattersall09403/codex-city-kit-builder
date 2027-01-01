# Work log

Decisions, each with its reason.

- **Five scenes, two peoples to a scene.** The brief asks for the fewest. Side by side, two peoples of one lane can be told apart at a glance.
- **A set for the Mine-Burners.** They are not in the lane's list, but `places.md` asks for their galleries. Their scene is not marked for the owner.
- **The show stands at a made-up spot, (140000, 140000).** The explorer cannot place outdoor spaces whose anchor is 0.
- **Bone and hide joined the solved library** (`beast.beast`). Nothing there served either.
- **`tools/solved.py` also reads a city's kit folders** named in its register row. Before that it saw only `cities/`.
- **Topal's shore has overturned skiffs, racks and log piles**, because it read as empty with ship walls alone.
- **Two flames nearer than 8.5 m share one light** (`place.py`). The cost limit is 8.4 m. The larger fire keeps its light and the other is only drawn.
- **Every second lamp stone and peat bank gives light**, for the same limit.
- **The second session made the studies**, 18 pictures for $0.97, each from our own render of the view with `google/nano-banana-3/edit`. They are in [studies](studies/README.md). ClayCellar was made twice: the first copied a fault of our lighting.
- **Everything built before its study was held to it in six rounds**, judged by a fresh reader each time: 0, then 2, then 3 pairs of 17 equal, and the last count in `studies.json`. What moved the verdicts most: reed blinds before every inside window, straw ends under the roofs, smooth light on bone and hide (`beasts.skin`), and things hung in groups.
- **A dressing layer of its own** (`hang.py`, `dress.py`, `extra.py`), so that the measured furnishing is not disturbed.
- **Loose things are items.** Modelled coats, boots, blades, bowls and pots were taken out, and goods rows laid in their place. Hung fish, herbs, bulbs and gourds are models of their own that a player harvests.
- **The spear rails hold gaffs and eel rakes.** They are tools and may be part of the room; weapons are laid as held items.
- **The vault's stair was closed by the brick of the lower vault.** A well is cut through it now, lined with brick.
- **The skull was remade**: roots, pits, five openings, seams and laced hides.
- **`harbour/vault-under` keeps its four lines in the door walk.** It is a door on the harbour floor, and the explorer's walker cannot dive.
- **`tools/furnished.py` now reads every takeable id.** `faults()` still asked the old short list and refused the kit's own items and held weapons.
- **Four lanes worked side by side from about 18:10 UTC** (bone, cloth, houses, stone and ships), each in its own worktree with its own files and scenes. Each had two or three readings; all are merged here. The branches `kits/id-stilt-reed-bone`, `-cloth`, `-house` and `-stone` hold nothing that this branch does not.
- **Nothing was generated after Fal's credit ran out.** All 17 studies were made before.
- **`craft.cross` left the shared code**, because main had `craft.wrap` for the same work by then. The kit keeps its own `house.cross` over it.
- **The last build is not read.** The lead asked for no new reading after 20:32 UTC, so the cures of the last round have no score. The handover says which.
- **Earlier counts of the heaviest 25 squares were too low** where `place.py --quick` had kept old models. Delete `draft/maps/written.json` before a count that is to be believed.

## 1 January 2027

- **The shared surfaces are on every model**: hewn timber (`hewn=.8` and `.9`), the combed thatch (`coat=True`), live coals (`SrEmber`, `weave.embers` over `hearth.fire`), dyed wool (`SrYarn`: blankets and curtains through `drape`), roots through `grown`. Two sheets more, one painter of our own (coals) gone.
- **The thatch over a room is the plain one** (`of(REED, coat=False)`): from inside only its lining is seen, and the combed coat cost 2,400 triangles for nothing.
- **The stilt hall's inside counts as a hall**, not a room: it covers 69 square metres.
- **The bank of burning peat is no hearth**: it wears the coal strip drawn large, and says so in `materials.json`.
- **`place.py` builds sites and shade side by side** and asks the cost of every model before the long part: 75 seconds where it took four minutes. `round.sh` is one whole round.
- **Read again, all seventeen**: the clay cellar is equal (96 / 96.4); then weir house 93, stilt hall 92, post house 91; the lowest are the hull house 72 and the rose house 76. Two fell only because a stricter reader saw them, four to six points.
- **Four lanes from about 13:00 UTC** (bone, house, stone, ship), each in a worktree with its own files and branch.
- Took over stilt-reed solo. Checking branch write access before reading the final orders.
- A full clone fetched 4.33 GB of packed export history alone. Keep ancestry for comparisons but fetch only lane and main with tools/clone_lane.sh. Ignore generated draft maps across lanes because old floating draft history alone accounted for 423 MB. Preserve published commits and export intake.
- Put clone_lane.sh beside README.md so it can be downloaded before tools exist. Tested a filtered clone against a local Git server with an export branch, read the checked-out file and resolved the main merge base.
- Read all 76 records including the two marked built. Retain eight passes, draw the other nine from the inherited geometry before changing anything. Truowa needs a quay tavern halfway up the stair and the council trapdoor above the harbour.
- Playwright lacks its bundled Chromium here, so shots.js uses system Chromium when available. Make round.sh stop on build or pack failures to prevent scoring stale images, and start fresh forms without copying prior opinions. System Chromium launched and the surface check passed.
- The skull opening regression used a retired single sheet. Decode both overlapping UV ranges before testing the same five cutouts and original tolerances. Passed at all three grid sizes. No shape change.
- Resolve the stilt house test by kit path because Thorn has its own house module. Tested in the failing order with Thorn first, four passed. The actual HullHouse hearth in the existing cost record has 4,704, 2,400, 4,368 and 2,504 triangles across four models.
- The cold room check and painter both began baking the same bust, so serialize each carving by sheet and reuse a complete set. Three concurrent requests in a temporary cache ran the test baker once. Missing normal and explicit repaint each ran it again.
- Painted all 50 sheets (748 MiB of ignored working files). Repeat paint requested no work. Using the full model build now for far cuts and a clean export when a reader passes a scene.
- Full inherited build took 559 s and wrote 1,153 models and 115 far versions. All seven rooms and sixteen yards gave zero furnishing faults. Heaviest view 490,346 triangles, 56 joined draws, 24 sheets, seven lights. No tracked output changed.
- Corrected the cold painter count to 54. Explorer pack found six missing references across two scenes because only the scene code imported trove. Register it in paint.py, include the amber glow, and compare a standalone painter against every sheet in cost.json. Regression passed, four missing sheets packed.
- Both corrected packs report nothing wrong. Avoid rendering each headless still twice because goTo already settles the camera and snapshot draws a complete frame. No explorer changes.
- SwiftShader took about five minutes for the first PostHouse still. Added STILT_ANGLE for a Mesa timing comparison, with the same camera and resolution. EGL surfaceless reported llvmpipe on this machine.
- Added wide.py --other to take reverse, upper, underwater and yard views from the existing room and scene records. Checked 18 distinct additional cameras across the nine outstanding spaces. PostHouse main still opened at 2560 by 1440.
- The unused initial yard frame at room startup took minutes. Start small and require a full-size canvas before positioning the camera and saving any requested image. Testing on the remaining room cameras.
- Drowned Steps hit the old 180 second startup timeout on software rendering. Allow 900 seconds for slow local scene initialization and resize. A timeout still fails the run.
- Four main frames opened. The broad harbour view needs closer yard angles for both shores. Added wide.py --both to reuse one browser for all views of the same scene. Verified RoseHouse has three study views and two other cameras.
- Opened both shores in close-up and the arcade from the water. Full-size reverse PostHouse frame verified at 2560 by 1440 after small startup. Begin independent reads as rooms become available, with two-harbours still first for cures.
- PostHouse passed the independent grid check at 97 and 96 and the comparison at 97 / 96.9. Leave the minor reed stitching difference and blade wear because the reader found no visible placement fault. Exporting full snapshot.
- WeirHouse passed five own views and the comparison at 97 / 96.9. The minor abrupt mud edge and shelf density difference do not justify reopening a passed room.
Harbour and RoofHouse need repairs even before study comparison. The reverse views exposed a loose haul rope, mud and a quay gap, and a roof timber crossing the flue.
Skip old Data checkout in tools/export.py push. A complete replacement needs only the parent and file identities. Verified filtered metadata fetch, deletions and hash round trip in tests/test_export.py. Keeps ancestry and take unchanged.
Held the room comparisons. In the reverse views the sill pierces the RoseHouse hanging, cask clips HullHouse hammock, cot rail pierces SkullRoom cloak. Vault needs fixed gate ironwork, relief and lime break-up, and supported nets.
All nine inspected. Changed the actual west quay level by 2 cm to close the open seam, graded the haul track to the skiff, tied the line from the raised stem to the upper drum wrap and laid the sledge on a cut bench beside it. Check the new yard views before accepting.
Roof timbers sampled at 60 points per triangle edge. Redirected the pipe between the first two laths, increasing nearest sampled axis clearance from 8 to 160 mm for an 85 mm radius. Moved the RoseHouse hanging south 64 cm to clear the window.
Vault reverse view looked through the unstrapped back of the shared leaf. Fitted both sides with copper bands and through pins. Added a stone ring and courses on the submerged piers. Let the washed brick relief carry the lime and laid the wet net low on the floor. RoofHouse and RoseHouse furnishing checks passed.
The first flatter net blocked the route to the barrel and seat. Restored its lean, kept the lower height, and included gate stonework as upright geometry in furnishing checks. Vault now has zero furnishing faults.
Measured peg wall at x=3.39 and overhead planks at z=3.002. Seat peg and cord in wood, move salt clear of sling. Increase cloth allowance beyond the bone rail. Respect an explicit platform height for goods even outdoors and set the meal over the street deck, not the mire.
Quick build wrote 26 changes. Rebuild all rooms in a single pass before export because Vault and HullHouse were still being checked during this pack.
Move the galley split to fittings.hearth_parts so oversized courses subdivide and the full hearth is built once. Preserve all triangles, a single collision set and one fire. Reduced subdivisions in short chest straps and bounded metal tints. The hull test now identifies the wood sheet because nails share its dark tint. Both targeted tests passed. All changed rooms and RibStreet gave zero faults. Discarded the first pack because the gate reached room.json after the model gather.
The steps ended with a gap before the upper board. Fit a nosing where a deck does not project. Move the smoke rack and lift the loft and lookout eaves above a standing body. Remove the barrel pinching the quay route. Close inaccessible backs of bays which lead to separate cells. Probe before the next export.
The first landing probe joined the four treads to the deck but counted the trap stack as a further three steps. Moved the traps away from the stair to the house wall. Recheck the deck before rendering.
Stair probes now find both landings. Added a three-size top tread regression. The quick writer previously hashed only collision counts, so moving a wall could be missed. Hash the coordinates too. A moved solid now changes its key.
Quay pinch and both stair probes clear on the new shapes. Regenerate the affected yards and full export. Recheck layout against the written files.
WeirDeck, WeirLanding, HallSquare, ShellStall, RoseStall and SquatVilla give zero furnishing faults with the raised roofs and stair changes.
Final four yard checks clear. main_check passed the isolated build, then failed four sheet subprocesses. Investigate the external dependency before rerunning.
RoseHouse passed at 97 / 96.8. All three angles passed. Slightly crisp paint and chest wear remain minor. Export follows the ongoing access rebuild.
bone-post passed at 97 / 97.0. All five angles passed. Minor walkway wear and charm cord detail noted. Export follows RoseHouse.
I removed the previous cache read in the signature edit. The complete build caught the missing local. Restored it and restarted after shading, before any export.
RoofHouse passed at 96 / 96.9. Both angles pass. Minor straw and firebrick detail remains. Added a passing regression for quick model reuse, collision-only changes and missing output.
SkullRoom passed at 97 / 97.2. Both sides of the bed pass, with minor stiffness near the hem and posts.
Vault passed at 97 / 95.9. All three views pass including the flooded gate. Remaining differences in brick staining and board wear are minor.
HullHouse passed at 96 / 95.8. Bow and stern cleared. Soot, pitting and dried fish seam detail remain below the strongest areas.
Full access rebuild succeeded with 1,154 regular and 116 far models. Reuse this complete build for the six room and scene receipts. Each points to a clean revision.
RoseHouse export verified and sent from 7776eb953. The complete snapshot includes every previously passed room.
bone-post export verified and sent from 2bd3de0fa. The complete snapshot includes every previously passed room.
RoofHouse export verified and sent from 92aa5e3b8. The complete snapshot includes every previously passed room.
SkullRoom export verified and sent from 2d6f8e990. The complete snapshot includes every previously passed room.
Vault export verified and sent from 69b0e970e. The complete snapshot includes every previously passed room.
HullHouse export verified and sent from e8cad7582. The complete snapshot includes every previously passed room.
All six queued exports pushed. Isolated main_check passed on retry with CC0 access. Written models give zero layout findings. Restored shared export files to their main versions for the lane handover. c41f17d05 keeps the reviewed change and tests for the lead without pushing main.
- Tested clone_lane.sh --slim on a file protocol Git server against 3b03ecf1d. Preserved lane and main ancestry, all kit studies and code. Skipped 2,501 archival pictures (869,733,917 bytes) from three other cities. Clean checkout with 219.33 MiB in Git packs and 555 MiB total. Opt in because cross-city work can need the pictures.
two-harbours passed at 96 / 97.4. All five angles passed. The hanging net still loses contrast against the trees in B4.
- The lake row calls for one exterior and its rooms. Use the existing frames, room shells, lamp stock and waterside gear. Make the trunk structure, tiled fronts and floor openings reusable. Retain the public bar on the stair landing to follow the description of Truowa.
- Export of 846ebbe96 succeeded. Kept lake.jpg on the first try, generated here with no price reported. Use this one picture throughout as ordered. Match the interiors to its materials and visible uses.
- Build three trunk states and open floor sections. lake.py has sound and wormed piles, a snapped log and braced bays. Next tile roofs and five fronts in lake.py.
- Build tiled hip roofs and five shopfronts with shared room measurements. lake.py and house.py generate matching tiled roofs and carved shell rails. Next lay the street, crane and split stair in lakefront.py.
- Assemble the lake block and lifting arm. lakefront.py builds 128 placements with seven doors and two stair flights. Next room, yard and camera records.
- Fit the seven rooms, dock and daylight market. lakerooms.py and yards.py contain the first furnishing pass with clearances being adjusted. Next check the new settings and attach the cameras.
- Register the lake table, six outside cameras and seven rooms. scenes.py, lakefront.py and lakerooms.py have the new views and fixes for a pile under the gallery and a desk seat. Next recheck LakeQuay and SaltHouse and build place.py.
- Clear all furnishing faults across the seven rooms and both yards. place.py is building the first lake-table preview with all nine furnishing checks clear. Next check geometry and inspect the lake study angles.
- Test scaled houses, lift openings and pile collisions. four lake regression tests pass and USE.md describes the sizing rules. The first preview is building in place.py. Next layout and all camera renders, then fresh comparisons.
- Use shared sarking on all tiled roofs and weathered timber on the trunks. lake.py passes solved.py and all three shell families build. The draft records are intermediate. Next rebuild the rooms and place.py, then draw the lake block.
- Reuse matching wide views in the cold reading packet. hand.py can refresh selected images without drawing the same camera twice. First nine pictures updated. Next draw the missing underwater view and refresh the harbour, then inspect the new lake build.
- Register the nine furnished spaces in the build order. order.json now lists the room and yard producers that the export check could not find. Next write the preview and check its layout.
- Refresh the two harbour views and underwater evidence for the cold reading. 41 inherited pictures are in progress/views and draft/seen.json, including the submerged street. Next a fresh inventory of things a player would pick up and the lake pictures.
- Pack the first lake block with all seven working door records. place.py --quick wrote 107 models and explore.py packed lake-table at 23.3 MB with 213 loose things. Next layout checks and wide.py --both lake, then the rooms.
- Make the pilot’s model boat takeable and reconcile the inherited inventory. takeable.json covers the 41 inherited images. The toy hull and mast have collision. RoofHouse still has zero furnishing faults. Layout had zero findings on c06c19452. Next inspect the lake exterior and rooms, then repeat checks after the full build.
- Replace stone block faces with lime plaster from the shared painter. stock.py and lake.py now give pale merchant houses a lime wash because SrWhite proved to be harbour masonry. Next paint SrLime, seat the two projecting decks and move the lifting line clear of the stair.
- Seat the projecting decks and shift the lift outside the stair path. lakefront.py adds bearers, shutters, a second landing, mooring rope and market goods. The first AleHouse cameras are ready. Next verify the new exterior, check AleHouse and inspect the other rooms.
- Record the first two taproom views at 86 and 84. studies/own/AleHouse.json finds missing lamp suspension, blurred sarking, short upright ends and an indistinct door pull. Next correct all four at the lake producer and inspect the repeated uses.
- Tie lanterns to pegged beams and correct grain on the lake sarking. lake.py and lakerooms.py now use forged door hardware, wall plates, tie beams and suspended light cages. These fixes follow the running first full build. Next regenerate all seven rooms and recheck visual evidence.
- Clear the table coil and bring the lifting tackle below its triangle limit. dress.py moves the line off the meal. The lake hoist has 4732 triangles. Packed records are intermediate and the upstairs chest and wall hanging still need a clearance check. Next run rooms.py and the full build and inspect changed views.
- Clear chest access and move the taproom hanging away from the door. lakerooms.py and the furnished records are ready for a full export build. HullHouse has its coil at the clear end. Next check the full build and repack lake-table and two-harbours.
- Require both zooms in a review round and stop on furnishing faults. round.sh has the lake study and runs ownlook for all cameras. The room and yard commands now return failure for placement faults. Next regenerate the combined yard index, check the full build and draw the fixed views.
- Build 1312 near models and 129 distance models with the new lake fittings. the full place.py build succeeded and packed SrLime. Yard checks are running. HullHouse and AleHouse await fresh views. Next layout check, fresh rendering and room reviews.
- Refresh the combined outdoor index after every yard checks clear. the lake preview now packs in 24.4 MB, including all shops and their rooms. All yards passed. Next inspect the street, both harbour levels and every room in wide.py.
- Record zero layout findings after the full build. layout.py passed on the updated block. New AleHouse, CraneHouse and SaltHouse views have been drawn in work/wide. Next fresh readings and inventory for the lake, plus the HullHouse close views.
- Add an underwater survey camera at the last uncovered wall. the changed HullHouse picture is in progress/views and scenes.py now covers the west rubble at Drowned Steps. Next draw current exterior evidence for the inherited scenes, cure the crane room and review the shops.
- Bend the lifting hook continuously and belay the return chain at the wall. CraneHouse scored 81 to 88. The new lakerooms.py adds bound tools, a trimmed well, woven panels and a window fan. AleHouse and HullHouse have passing inspections with comparisons pending. Next verify the crane and tied tool rails, rebuild before exporting the new passes.
- Save both fresh passes and move the bill shelves to the back wall. HullHouse scored 96 with 96.25 across the squares and AleHouse 96 with 96.2. CraneHouse placement passes. Testing the new shelf wall in lakerooms.py. Next rebuild the lake and send both export receipts.
- Keep the shelf approach out of the door swing in five shops. All six revised rooms in draft/rooms pass placement. The north wall puts the shelves behind the counter with space to stand. Next full build then export HullHouse and AleHouse and inspect the new renders.
- Cover the submerged west wall and refresh three sets of handover pictures. hand.py has recorded all inherited rooms and large pieces including drowned-steps-10. The new lake build is running from 51ea0bc7d. Next verify model costs, export both passes and redraw lake-table.
- Record the rebuilt crane and shop costs and 33 passing tests. draft/cost.json counts 1318 models and the new build includes 129 far models. kits/register.json records pieces and use. HullHouse and AleHouse pass. Next send HullHouse then AleHouse, redraw six rooms and the outside.
- Confirm the HullHouse export of 808b87f8. The export holds 1448 models including far models and 117 other files. Lake-table packs at 24.6 MB with all seven doors. New pictures are being rendered from the full build. Next send the AleHouse export and start the fresh CraneHouse comparison.
- Set the tally shelf back against the north planks. The full layout found a gap behind one CraneHouse bracket. lakerooms.py and room.json now move the shelf back 124 mm. Local furnishing checks pass. Next rebuild and check the exact mounting in the layout, judge the other rooms from the ongoing draw.
- Verify the AleHouse export at 78043e87 and prepare shop reviews. The 460 MB snapshot is on export/show-stilt-reed. SaltHouse has five new views from the full build. The shelf-only change to CraneHouse is rebuilding. Next read shop views and redraw CraneHouse after verifying support.
- Carry the cut tie on a trimmer and pin the five shop stairs. SaltHouse scored 96 and 95.7 but is reopened for the beam seen at SailHouse. InkHouse scored 86 to 94 and SailHouse 90 to 96. lake.py now frames the counters and stair. Five placement checks and the CraneHouse layout pass. Next full build to export the shared correction, redraw the new desk angles and crane, read outside.
- Test stair clearance against visible beams and lashings directly. The new test found the first trimmer lashing reached 95 mm into the opening. lake.py moves the trimmer farther west. The stricter test passes on both widths. Next use the current build for its costs only and rebuild with the shifted trimmer before any export.
