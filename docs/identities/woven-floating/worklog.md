# Work log: woven reed and floating villages

30 December 2026. Each decision with its reason.

- **One set of functions, not a list of pieces.** A long house is a path with a width and a height at each point, a round one a profile turned about a post. Skin, ribs, age and people are settings. The outside and the room take the same arguments, so they always agree.
- **No hole outside.** A house with doors is shut behind its leaf, so the hood stands out from the skin and nothing is cut. It keeps the thatch whole and cheap.
- **Age is one number.** Tone, then slump. No worn or broken second models, but for the shell dome that shows its frame.
- **Hide, bone, horn and shell share one new sheet** (`sheets/hide.py`). The library had none of them. The hide is pale so that paint is vertex colour: the Agaceph paint in six colours for no further sheet.
- **Five scenes.** They show 61 of the 64 parts the places ask for (95 in 100). Four are for the owner: one for each people, and the lantern, which no people of the lane explains.
- **Xi-Inou's lantern is given to the Three Waters** in `scenes.json`. Its people are pilots and a raft-master with no row of their own in `identities.json`. Decide otherwise there if the place gets one.
- **No Hist stands in any scene.** A stand-in tree would be judged as ours. Uluo's islet is the place's.
- **Held things stand where the floor is free.** `Room.stand` and `Yard.settle` read the solids first, then choose; nothing is posed and then tested.
- **Tables a hand and a half high, thick bundles for seats.** These people sit low; the held tables are for chairs.
- **The lane's money** was held to 49 dollars, the figure this session was given, though `budget.json` was taken off main during the day.
- **Orders on the branch.** `orders.md` asked this session to stop and hand over. It came as a file and went against the task the session was given, so the work went on and the owner was told by a notification.
- **Studies.** Main's brief came to ask for one a scene and one a room while this work was under way. This session has no picture maker. The hall was held against `moot-longhouse.jpg`, which made its arches twice as thick, opened its end wall to the day and turned its benches into single bundles.

- **Two sittings of a cold reader.** The first called 22 of 38 pictures broken, most for one cause: a square pane behind an oval frame. It was cured in `woven.window` and with it every house. The second called 6 broken and the third 1. What each said, and its cure, is in `draft/seen.json`.
- **Sedge walls are tied sheaves with rails now.** Leaning cards read as cards from every distance.
- **Lily leaves are a piece of ours** (`afloat.pads`), because every study has growth up to the eye and the preview draws no lily. A place with the held ones uses those.
- **Stripes of day in the riders' hall are gone.** Three readers took them for holes, so a player would.
## The second session, with the Fal tools

30 December 2026.

- **Fourteen studies, all kept at the first try, 0.78 dollars.** Price, prompt and judgement of each: [studies](studies/README.md). Our own picture was the reference each time, so what differs is what was missing.
- **The first look at them said one thing of every room:** our walls were flat sheets and nobody lived there. So the cure went into the kit and not into the rooms: `skins.py` gives walls depth, damp and smoke, `lived.py` holds bedding, gear, catch, nets and litter.
- **The hull store became a hull.** It had been a reed room with another name.
- **The leviathan's skull and neck** now join the house beside its door, and great ribs stand outside it, so that it reads as a beast before it reads as a house.
- **The second mouth in the bell is lashed shut,** as Icalca's record says, where the study drew an open stair.
- **The riders' wall has reed between the rafts.** Raft against raft all round was too loud to see a mask on.
- **No loose thing was modelled:** bow, quiver, boots and spears in the studies are the game's own and lie as goods.

- **What a player can take, from 16:15.** Tables had been laid with bowls, books and quills cast into the room. All of it came out: tables and shelves are laid by `goods` rows, what hangs to be eaten is thirteen small harvest models, the riders' faces are six items, and small jars grew to near half a metre. Each thing a reader would have put in a bag has its answer in `cities/show-woven-floating/takeable.json`, written by hand from the goods of that very room: 386 lines, 83 of them items.
- **Books.** Most of a shelf is old books past reading, part of the shelf. Among them stand 30 real ones chosen by title: the missions' books on the marsh and its tribes in the bell, the scholar's own by his bed, adventures and cookery on the stall.
- **What moved the rooms most, in order:** wear laid over everything (`lite.weather`), wool and fur from `sheets/soft.py` in place of flat cloths, stores and gear in the empty corners, mats laid askew. Finer meshes moved them least.
- **The lit hides are drawn at the wall's own shape.** A panel of the sheet stood 2.5 times too tall on the lantern's wall, and its seams read as wood grain. `Hide.tall` in `sheets/hide.py` cures it for anybody.
- **A room's file says "metres".** Its `refs` are in metres, which the explorer and the take-in both read, the second only if `turns` says so. The yaw of a `ref` is the game's, clockwise. The explorer turns it the other way, so a carved face has its turn in its model.
- **`tools/furnished.py` knows books by their title,** and new items of the kits. It had asked for the short list.
- **Six cold readers.** Good pictures of 40: 11, 17, 27, 27, 28, 33. What each said is in `draft/seen.json`.

- **Squares, three readings.** Fresh readers scored each study's twelve squares beside ours. What came up most often was cured first, in the shared parts: leather that creases, lit hide with its stitches, strewn straw, painted friezes and faces, fish and herbs with scales and leaves, the weave of the basket house and the fish fences, round lashings. Each is in `kits/core` with its row in the solved coverings.
- **Corners are filled by models of their own.** A room's shell has a limit of 40,000 triangles, and four rooms stood at it. `kits/woven-reed/dress.py` holds nine heavy things in the detail of something seen close, and a hook sets them where the room wants them. The rooms gained the most from this, 5 to 11 points.
- **A ring drawn as a bar.** `cover.bundle` sampled an untied path at three points, so the rims of a skull's sockets were rods across them. It keeps the path's own bends now.
- **The rib hall has no study of its own kind.** `woven-hall-inside` came with the brief and shows a hall of wattle and thatch. One was to be made from our own picture at about 20:00, and the Fal account had no credit left. Its verdict is against another building.

- **The holes in the blankets.** Six readings named dark squares in beds, hides and fish. A sheet with a cut-out is drawn from both its sides, so a second face laid close behind the first fights it for the same depth. One face marked `two=True` cures it, for half the triangles. `docs` and the lessons say so now.
- **A cure that went too far.** The roof that closes the cup-shaped tower was laid over the inn's brass cap too, and two readings marked the cap down for bare rods. It is on towers with a finial only.
- **Cold readers after this session's cures.** Good pictures of 40: 32, 23, 33. The one still broken in the last, a boat that floated over the water, sits at its waterline now.
- **The squares have levelled off.** Whole pictures: 66 to 94 of 100, none at 95, after five readings. Two readings of one unchanged room lie up to 6 points apart. What is left is listed in the [hand-over](handover.md).

## Left at 90

- The mat's lozenge is still on many walls inside; outside, `wicker` has taken its place on the basket hall.
- The bank's slits cannot be seen from the river, which the place asks for, and hardly from near.

## 1 January 2027

- **Two shared surfaces for everybody:** walls of wicker and the herringbone mat, each ranked first by a blind reader, are on main.
- **Rounds three to ten.** Seven of seventeen passed: three rooms in round five, the moot hall in seven, the book rafts in eight, the hunters' home and the rib hall in ten.
- **Readers anchor on old scores.** From round ten the forms were emptied before a reader opened them. Scores then moved both ways: the hunters' rooms rose 2 to 15 points, the lantern room fell 3 to 6.
- **Reed island was moved from dusk to morning**, where its reed can be judged.
- **Paused** on the owner's order at about 18:45Z, with one build after the last reading that nobody has looked at. The [handover](handover.md) lists it.
- Taking over woven-floating after finishing stilt-reed on PR 25. Setup passed. Draw the ten changed scenes and rooms before judging them.
- Bring main into the lane and exclude generated sheets. The checkout reuses the stilt ignore rules in .gitignore because generated maps can be repainted. The seven passes stay closed. Next read places and requirements then build and draw.
- Check the 35 place records and shared surfaces. Truowa uses the landing and boats from kits/floating. The surface check passed. Rebuild caches and locks in draft/maps stay out of Git. Next paint the sheets and build all five scenes before judging changes.
- Adapt the full resolution reviewer to the floating scenes. wide.py and shots.js draw the named views and two zooms from the local explorer. The first paint stopped on the required CC0 grass download. Next resume painting with network access and build.
- Rebuild the five floating scenes and all rooms. The build wrote 481 models and 29 sheets from the branch, with no tracked draft differences. The first layout run preceded model output so its missing files are inconclusive. Next pack the scenes and walk the complete export.
- Identify nine outdoor walk faults and four room solids. The assembled build reproduces the inherited collision faults. FalseBank in leviathan_camp.py has the largest fall-through area. The original pictures come first to isolate what changed. Next draw all views and start with HuntersHutRoom.
- Locate the loose gallery rail at station 0.76. The rail in leviathan_camp.py sits at local x -9.73 and y -5.39. It needs straps to the eaves. The hut picture now shows the changed sacking and chaff. Next read HuntersHutRoom first with the grid and two zooms.
- HuntersHutRoom passed at 96 whole and 96.67 mean. The comparison and grid are in studies/close and studies/own. The register records this pass. Next review BasketRoom.
- Separate the basket hall stores and match solids to the woven forms. The hut export succeeded with 481 models. In tower_shell.py the smoker, hide, rail and stores now have separate places. The camp gallery has suspension cords and a roof solid. Woven and floating floors follow the openings more closely. Next build and inspect BasketRoom and the collision report.
- Move the two unsupported baskets inward. The new floor edges left the cane basket and the lidded basket without level support. Their positions are revised in reed_island.py and tower_shell.py. Draft records are mid build. Next recheck their supports before writing models.
- HullStore passed at 95 whole and 95.42 mean. The comparison and grid are in studies/close and studies/own. The register records this pass. Next verify the new basket supports and deck collisions.
- Fit collision to jar shoulders and sloping roofs and pin the drying hides. The walk found four remaining mismatches. Changes are in place.py, book_bells.py and woven.py. Camp repairs include the rack clearance and skull projection in fittings.py and bones.py. Next build all five and measure again.
- Keep clear floor per storey and draw the thresholds forward. The last build stopped at BoneHeap over by 76 triangles. Reduced the pile, widened the rider stair, suspended the mast bars, set the hide off its rib and added rim growth and course ties in tower_shell.py. Details in studies/own. Next rebuild and check the jar spacing in LanternRoom.
- Separate the tideweed from the masonry and line the inn door. The per-storey placement change in place.py cleared the overlap. ShellRoom exceeded 40000 triangles, so its weed now hangs as a fitting and distant bed uses fewer divisions. The inn now has pinned hinges, a narrower screen, seated studs and tighter rope. Next verify costs then export LanternRoom and redraw the changed work.
- Compress each scene cache and replace it atomically. The local cache test covers old, truncated and stale files. ShellRoom is down to 39261 triangles. The board lining was rejected by solved.py so the new lining uses the common woven mat. That check now passes. Next compare cache sizes and repeated build outputs, export the room and draw the revisions.
- LanternRoom passed at 96 whole and 96.17 mean. The comparison and grid are in studies/close and studies/own. The register records this pass. Next draw the revised mast, camp, tower and inn. Verify cache hits reproduce all 398 near and 84 far models.
- Reduce repeated bindings on garden frames and long open roofs. LanternRoom export was held by the heaviest island view at 405239 of 404000 triangles. The open run test also exceeded its limit. Cached rebuild output was byte identical and all five local scene files totalled 197471451 bytes versus 790584853. Next rebuild and retry the export. Check the new pictures from the other scenes while the island builds.
- Rebuild the island and reconcile near and far models. The 398 near and 84 far models agree with the manifests. The stair in book_bells.py is clear but needs a longer landing. The remaining contacts are the bank apron, three roofs and a basket lid. Next retry the LanternRoom export and read the new island views.
- lantern-inn passed at 95 whole and 95.11 mean. The comparison and grid are in studies/close and studies/own. The register records this pass. Next correct the bone tips, join the roof seams and give the loft a landing.
- BasketRoom passed at 97 whole and 97.33 mean. The comparison and grid are in studies/close and studies/own. The register records this pass. Next land the riders stair and fasten the shell ladder and uphill bank.
- Support the bank toe, riders landing, ladder heads and rope coils. BasketRoom exported at f5477bf8. Camp bones and sill now meet the mud in leviathan_camp.py, the sedge and shell supports are revised in tower_shell.py and fields.py. Recheck the five walked contacts. Next build, inspect cost and walk and repeat three short views.
- Keep the slim clone available on either lane. The root bootstrap and README match stilt-reed so a checkout can start from either kit without pulling the export archives. Handover now records the new commands. The five rebuilt scenes are still in progress. Next verify costs, stair and walk. Refresh the comparison views.
- Reed Island passed at 96 and 95.38. Share a batten between neighbouring mats. FalseBank ran over by 110 triangles. Reduced repeated battens in leviathan_camp.py, added transverse ties to the suspended boat and extra reed courses in tower_shell.py. Next build both scenes then push the island export and recheck four short comparisons.
- All 482 models match the manifest and the bank fits at 39468 triangles. Reed Island passed, all rooms furnished, no stale models and 17 woven tests passed. Remaining comparisons are TowerHall, ShellRoom, tower-and-shell and leviathan-camp. Next push the island export, recheck the walked points and draw those four.
- Cover the lake lilies and let wide.py draw one named frame. All 6405 outdoor walk points and twelve rooms have zero faults and RiderRoom has a clear stair landing. Reed Island exported from a6a5cf99. The lake camera missed one stand of lilies. Its revised position covers all 159 large pieces. Next redraw the lake approach and review the remaining four comparisons.
- Restore zoom iteration after adding single view selection. The initial selector edit duplicated the filter inside the zoom loop. Verified one single frame, seven views of the camp with zooms and all handover views in wide.py. Next draw the lake frame and read the new pictures.
- Use the packed scene coordinates for individual shots. A test from world coordinates showed the horizon alone. shots.js now uses the explorer local positions again, so camera changes require repacking just that scene. Next repack the camp, verify the lake camera, read four comparisons.
- Refresh the forty handover pictures including both previously missing views. All 159 large pieces are in view. Repacked the camp before using the single-frame renderer and checked the corrected lake approach. The new draft/seen.json awaits cold readings. Next compare the four short ones, take two cold readings and check the pickup list.
- tower-and-shell passed at 96 whole and 96.92 mean. The comparison and grid are in studies/close and studies/own. The register records this pass. Next read TowerHall, ShellRoom and leviathan-camp and check the door crossings.
- ShellRoom passed at 96 whole and 95.33 mean. The comparison and grid are in studies/close and studies/own. The register records this pass. Next lay the new boat ties around the full curve of the hull and recheck the camp.
- Seat the punt bindings on measured hull sections. TowerHall cleared its numerical scores but the reader found broken wraps. tower_shell.py now cuts the complete hull across each binding and lays rope around the outer reeds. ShellRoom exported from 72fdeb0f. Next build the tower again, then inspect its boat from the stair.
- Fit the tower punt, verify 24 door crossings and record the pickup review. TowerHall rebuilt with fitted wraps. The walk and pickup check passed across all scenes. Camp is at 94 with the neck still under hide. Cold reading found blunt sedge cards on the fishing stall. Next draw the new tower room, move the neck forward and break the sedge ends into individual stems.
- Record both independent readings of forty views and four controls. Six findings in draft/seen.json including a gap at the book tower rim. TowerHall has gone to a fresh reader. Next fix the neck in leviathan_camp.py and address the six views.
- Sweep the neck clear of the gable and stitch a replaceable hem. leviathan_camp.py has the new spine path and lower door strip. Next test clearance and repair the six cold findings.
- TowerHall passed at 96 whole and 96.42 mean. The comparison and grid are in studies/close and studies/own. The register records this pass. Next build camp and the six cold cures in fields, woven, fittings, afloat, reed_island and book_bells.
- Document the fitted boat sling, bounded local cache and new mat options. TowerHall exported 482 models and 62 other files. Island and inn builds passed model limits. Next check all views against the cost ceiling after build.py and draw the camp.
- Record the reed strip used by individual live leaves in materials.json. All five scene trials and 17 tests passed. The material check required the specific use of a reed strip for tapering sedge in fields.py. Next write and check the new models and draw the repaired views.
- Rebuild 399 near and 85 distant models including individual garden rushes. Draft manifests match every model. Peak view 401552 triangles and 43 joined draws within limits. Next draw the camp for comparison and six revised views for independent reading.
- Seat oval windows on woven returns and widen the approach between the dome piles. Full layout found four buildings with detached lights and a pinch on ShellPlank. woven.py and tower_shell.py now give the frames real depth and widen the jetty to 1.65 metres. Next build all five scenes, repeat layout and have the camp read.
- Refresh thirteen handover pictures while retaining their earlier findings. The camp comparison is cut. The corrected views and old verdicts are in draft/pictures and draft/seen.json. Next review thirteen views independently and test the new window backing and walkway.
- leviathan-camp passed at 96 whole and 96.33 mean. The comparison and grid are in studies/close and studies/own. The register records this pass. Next verify the window returns and shell jetty in the full layout and finish the cold review.
- Independent reader clears every revised handover picture. All forty views in draft/seen.json now read good. Export at source 04ddf200 contains 484 models. Walk sampling moved with the new rushes and reports three areas along the bank and rafts. Next inspect the precise walked points and confirm the jetty and frames.
- Support the projecting turf lip on the bank. Eleven bank samples were outside the supporting wattle. Added a sloped return in leviathan_camp.py. Round raft samples are floating leaves at water level and the underside of the inn raft 42 cm below water, neither a walking surface. Next build the collision change and repeat the walk.
- Apply the surface normal at the projecting toe. The bank profile in woven.py takes the offset on the whole surface. Use its outward vector at each point in leviathan_camp.py. Next recheck bank support with the exported hull.
- Moor the reed boat alongside with a boarding plank between piles. Window supports passed. Layout traced the last pinch to the boat prow beside the jetty in tower_shell.py. The clam baskets now clear the door too. Next verify the gangway, bank support and all crossings.
- Build the boarding plank and support at the foot of the bank. 400 near and 85 distant files are accounted for with no stale models. All 24 door crossings passed before the boarding change. Next repeat the layout and tower crossings on the packed change.
