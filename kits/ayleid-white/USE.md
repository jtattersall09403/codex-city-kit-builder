# Building on white stone

Add this folder and `kits/core` to the import path. Work in metres, Z up, +Y into a room. A positive turn is anticlockwise. The exporter converts references to game units and reverses their turns. Room bounds, arrivals, furnishing and light positions stay in metres.

```python
from halls import Halls
import sets, stock, works_ay as w

hall = Halls("WestGallery", seed=27)
hall.room(0, 0, 3, 4, high=6., name="watch")
hall.wall((1, 0), "s", "door")
hall.lamp((0, 2), "w")
hall.finish()
hall.bearing((0, 1), (2, 2))
sets.dress(hall, "watch", "arms", .7)
post = stock.finish(w.column, 6., .31, broken=3.4, colours={stock.WHITE:(.82,.95,.90)})
joint = stock.shoulder(width=7.32, opening=3., depth=.60, height=.45)
```

**Snap.** A bay spans 3 m from centre minus 1.5 to centre plus 1.5. Its 0.5 m wall stands outside that line. Turn through 90°. Put piers at the ends. Rise from 4.5 m by 1.5 m strips. Stair directions point uphill, so a south stair descends as you go north. A clear foreign threshold on the centreline takes two sunk shoulders. Measure the receiving piece again at intake. A ring of n sides has apothem 1.5 / tan(π/n). Keep the same n for its floor, wall and cap. Give each dimension, state and palette combination a distinct placement key. The first use of a key supplies its mesh for the scene.

**Borrow by outline**

|Place|Assembly|
|---|---|
|Loriasel and Daystone Cut|Turn twelve `seats` wedges through 15° each. Set two aisles, alternate whole and worn, break the outer rows. Use `bloom_ay.screen` across the chord. At Daystone change the row count to twelve, enclose and flood the foot.|
|Aransel and White-Tooth|Use a single `tusk_arch` above a shaft or bury the stems of `column` in a `silt` bank. Leave a dry stair to the gallery.|
|Stormhold and Orestheia|Step galleries down behind the fall or off the drowned street. Terminate with `shoulder` against fieldstone. Keep the waterfall and the sap pool separate.|
|Joxhi|Stack `ring_room` levels with a turning stair inside clay. Vary the wall openings at each landing.|
|Anutasil and Vanua Nen|Chain `causeway` arches to a roof breach or turn `rim` around a basin and lead out to a string of dry ledges.|
|Gandranen and Shard Hills|A ribbed `library_ay.shell` with two galleries over vaulted stacks and a rough-cut tomb, or just a single store vault across the split.|
|Gemin|Use dark cut rock, rounded hand ways and touch niches. Leave all visual signs and fixtures out.|
|Gideon’s frontier|Set the occupied front in a causeway opening. Return plank and reed work against a salvaged timber sill.|

**Light wells.** At Aransel, use `ward_ay.split_arch` before the north landing. Seat the twelve `ward_ay.lip` sectors at 30° intervals. Start the vertical return with `landing(1.72)`, then five `spiral_step(.9, 6, 1.65)` sections down 4.5 m. In a court replace nine ceiling bays with `court_ay.oculus` and the middle floor with `throat`. Place `inlay` at the same centre. The default silver mount faces +Y, with pins at (±.135, −.06) from the .72 m block up to 2.44 m. Ankle rings centre at .86 m and the neck at 2.20 m. Choose standing, empty or fallen. The place supplies the posed dead at intake.

**Flooded rooms.** Vanua Nen uses 24 sectors of `bath_ay.coping` at 15° intervals on a 12 m radius. The rim stands 1 m above its datum. Run `bath_ay.flight` to the outside and turn a wet flight back into the pool. Set `bath_ay.lily(waterline=3.)` three metres below the water. Join a `spring_ay.apron` at the dry edge and seat `spring_ay.flower` on it with room in front for a visitor. Stormhold could use the same tread and Anutasil the submerged `bathhall_ay.throat` between two dry shelves. A `bathhall_ay.flight` starts at the dry lip and descends 1.2 m towards +Y. The ring at the hook is a place reward. Leave the small fixed eye at (1, 37.15, −1.617) for it in the show.

**Reading and excavation.** Build the earthen bank with `library_ay.slope(heap)`. Use the returned grid in `fall_ay.scatter(P, grid, G)` to seat carved rib fragments on the same faces as the walk. Keep the cut into the east bank clear for the door. Each `library_ay.gallery()` sector subtends 0.60 radians around +Y. Place the lower and upper presses at radii 7.26 and 5.86 m with their fronts facing the origin. The upper deck is 3.15 m above the reading floor. Leave the third course of the lower shelves open for loose books. At the centre use `sets.reading()` instead. The third board of its narrower press stands 1.096 m high. For single books use `aisles_ay.volume` with the bottom centre at the shelf surface. The lean is in radians, positive towards +X. In a stack below the dome change the shelf contents with depth and keep the vaulted stone continuous. The half-cut chamber alone suits a quarry gallery at White-Tooth.

**Gemin.** Set the paired `gemin_ay.slab` feet around the origin and run `roundstone` treads along +Y. Place each `fold(sign,band)` with its matching `pits=True` layer, bands 0 through 2. For a bed, keep the seed and transform identical on `strata` and its `lip="edge"`, `"top"` and `"roots"` variants. The unadorned bed carries collision. Below, the south, east, north and west openings of `vaults_ay.chamber` take a 2.8 m passage. The chamber makes four quarter turns from `bend()` and a flared `fork(radius)` at each open side. Leave the crescent between them smooth. Carry the 1.02 m hand ridge through `way`. For a furnished station use `sets.furnish_orma(h, "shoes", "niche", x, y, z, yaw)` with +Y facing the user. Set `empty=True` to reserve the same stone without the shoes. Call `sets.warden(h,x,y,z)` at the ford. Keep the sounding bars clear of the approach. The Orma take no lamps. A visitor brings light. The flooded steps also suit the drowned streets of Orestheia. Keep the listening rings at Gemin.

**Light reach.** Finish layout and set the lights at their sources before `reach_ay.fit(hall)`. This trims overlapping light radii against per-material bounds and preserves fire reaches. Check the result from the path.

**Fitting out.** Place the entrance, stations and clear ways before filling the wall bays. Give the stands their measured tops. Use the local furnishing register only for kit-made fixtures. Use the held catalogue for everything a visitor takes. Keep the crystal fittings cold and pair each emitter with its source. Record light, door and arrival on both sides.

The show covers sections of places. Leave named rewards, posed bodies, trade ownership, the full book slide, Hist models, living canopy, other peoples’ construction and puzzles to the places. See the [demand schedule](../../docs/identities/ayleid/requirements.md).

**The occupied road.** At Hixinoag, set three openings on 6.3 m centres. Take `arches_ay.front` and `porch` for the occupied bays and `stair` for the broken end. The inhabited floor begins .28 m above the yard and the loft another 5.55 m up. Inside, call `underroad_ay.furnish(h, "kitchen", x, y, z)` at the bay centre. Choose groups from the frontier list in `furnish.json`. Put the landing in before the lodgers to share a night table. Give `furnish` a `seed` to change the order of goods on each surface. For a Gul-Tej stall, set `river_ay.yard(p,x,y,z,shade=False)` under the market canopy. Put the southwest corner of zone yard at (x − 2.85, y − 2.15) with the top of the paving at z + .045. Leave 7.6 by 6.2 m clear. Umpholo could take just the counter on capitals or the creek landing. Fit each riverbank and any working chapel to the place.

**Reading stock.** Leave a usable board with `works_ay.bookcase(clear=(2,))`. Only the swollen courses sit behind bronze guards. Give the dry board its own top, then lay held volumes by `goods`. For a find on the slope set `library_ay.shelf_end()` into the bank. Reserve 0.64 by 0.50 m at 0.56 m above its origin, inside the bevel. A tattered note fits. A 0.79 m roll needs the reading table. The book banks and tunnel lining are compacted building material. Mark every independent readable book in the pickup list.

### The singers' wall and the lower nave

At Loriasel put a `bloom_ay.screen` every three metres, fronts towards +Y. Set `spandrel` at its origin and a `shaft(6.36,.303)` with a `fork` at each seam, 12 cm forward. In a blind bay add `tree`, `apron` and `overgrowth` on the screen datum. For the way through use `door=True` and omit all three. Carry the opening into a corridor with `throat` at least 60 cm behind the screen. Match the width and height of the bronze tree to the screen. The grille stands 8 cm inside its reveal.

White-Tooth can use the shaft alone with half its base below silt. At Daystone pair the wedge and `roots_ay.patina` with matching radii, row count and tread. Keep the two aisle wedges free of roots. `roots_ay.dress` sets both cut ends of the Loriasel bowl. For a different radius place its crowns, runners and skirts separately, +X uphill. For an Anutasil side chapel take one `vault` per three metres with its origin at springing height, across X, then place the pendant `palm` at the ridge on the transverse joint. A full bay spans 5.10 m with a rise of 1.97 m. Use the narrower 1.95 m span and 1.39 m rise for a side aisle.

The wet variant `stock.FLOOD` takes four metres to repeat. Give the undersides of a stepped pool and the inside of a wheel track this finish. Its silt sits in the low grains of the marble. Reserve ordinary `stock.WHITE` for dry faces above the spray. At the lower landing fit `processional_ay.steps()` to the 1.5 m drop across a bay. Its top faces +Y. The fracture kit is independent of the stair. Turn `drums` sideways on the intact floor alongside `stump`, sit `scatter` under the fault and use `breach` at the missing ceiling panel. Aransel can turn the pier on a shaft landing. Stormhold can reuse the carved treads beside the fall.

The keeper has three meshes with one origin at the pavement. Place `bloom_ay.witness(hand=side)`, `bloom_ay.witness(upper=True)` and `bloom_ay.witness_hands()` together. Pass the same height to all three. Keep the luminous glass clear of the niche. Only the lower mesh carries collision. A procession can use both hands on alternating plinths. For the surrounding metalwork the crossbar holds a captive drop by eight separate links. Only the last has an emissive core.

At a lapidary's bench in Loriasel, set `bloom_ay.press()` and `bloom_ay.press_wear()` on the same floor point with the same rotation. Match width, depth and head height. The screw and uprights carry collision. Vary the seed of the second piece for new splits in the timber and chips in the bed. At Anutasil the short `bloom_ay.corbel()` catches the springing of a side vault on a closed wall. Set its origin 43 cm below the vault datum, 15 cm inside the span at either end.

On a root-covered tier use `roots_ay.fibres` with the same seed, sign and crown height as the runners. Its fine offshoots return into the runners at both ends. Use the workshop’s `sheets.root.skin` with `field.grain("bark_brown_01")` turned to run along U. The sheet covers 2.4 metres before bending round a root. Keep a full turn of texture round each whorl. The joint and the texture seam close independently, even on five-sided twigs.

Use `roots_ay.ties` between the runners and the seats. The runs assume eight 80 cm treads rising 42 cm each. Match the seat run, the sign of the return and the seed to the runner. The tie ends must enter the masonry. `drift` carries the soil between the roots even beyond the range of the leaf cuts. `fall` has its own origin on the wing wall at paving height.

At the blind end of a side aisle, `vault(1.95,3.,1.39,wall=True)` gathers the ribs against the wall at +X. Turn the entire bay half a turn to put that wall at −X. For a crystal on a fluted half pier set `processional_ay.fluted_pier`, `braid` and `lotus` on the same floor datum. The projecting petals have no separate collision. A point light directly in front of the stone casts its silhouette across the flutes. Move the light just above the tip, 74 cm out and 3.765 m up the pier.

Place `suckers` like `fibres` on a wet bank. Only the thick runners carry a person's weight. Use the generated convex hulls with the same seed as the visible root. Never flip the section independently of its parent. In the hall replace the central slabs with `works_ay.choir_paving(seed)` where the polished walk catches light. Its elevation is the top of the flags. Set `bloom_ay.choir_lines` on that level, with both parts running along +Y. The bronze ends sink below the flags. For a worn stair, add `processional_ay.stair_detritus` at the stair origin with matching run, rise, width and count. Its companion `scree` fits at the foot of `stump`.

Use `stock.QUARTZ` on a broken, unlit stone. Paint `AyQuartz` with `sheets_ay.py` when adding it to an earlier set. It uses the same cuts as Welkynd without a glow channel. The set stone in `works_ay.keystone(live=True,oval=True)` takes the light at its waist. Spent and live stands have the same footprint. At a tall screen set the top of the apron at 55 cm for the larger roll and bronze returns of `fork` to emerge from the paving.

For wet theatre stone, paint `AyWash AyShed AyLocks` with `sheets_ay.py`. Use `stock.WASH` with `sheets.stains.cells()` on the face of a slab, `stock.SHED` with `sheets.strewn.lay` over a receiving joint and `stock.LOCKS` with `lite.cover.moss` under a lip. The red and blue runoff cells here are olive. Continue each stain across changes in profile as separate strips on the stone. The apron and throat include their own growth. Allow for the backs of all three sheets in the model count. Use wisps and loose scatter on open flags, saving the straight edge of a drift for a wall.

Where a passage interrupts the scale apron, place a `bloom_ay.threshold_foot` at floor level under each free half of the fork, sharing the shaft centre. Its four crossed solids occupy the first 59 cm of the opening on each side vertically. Use in a 3 m bay. A narrower opening needs a new walk check and a matching change to the bronze toes and roll above. `bloom_ay.screen(seed=...)` changes the location of the cuts in the two orders of moulding.

For a public entrance set `bloom_ay.song_door()` at the hinge bay's centre 25 cm behind the wall face. The pivot is on the centre line. The upper ring of the handle projects 27.5 cm toward +Y. This is a load door, so nothing in its facing belongs to the stationary wall. Use `jamb_growth` on the wall face at ground level for a wet entrance. Use `bank_stones(seed)` in place of the dry fall near an open roof. The spread and collision are the same.

On a wet tier use the lower-right cell of `AyShed` for piled leaves. The two smaller sprays occupy u=.50–.75 and .75–1 in the lower half. The other three cells retain the wisp, scatter and thick beds from the shared straw sheet. At the song door the wall growth is only a climber. Provide the two ferns in the joint by plant rows.

### Open shaft and silver court

Set `ward_ay.split_arch`, `arch_leaves` and `arch_growth` together on the path centre. Match the span of the first two, and the span, height and seed of the first and third. At the usual 5.52 m spacing and 9.25 m height, bury the common origin 5 cm into the mound. Only the main stone has collision. A ward leans towards local +Y. Sample the actual triangle directly under its foot.

A twelve-sided well takes six `well_ay.spiral(5)` flights per 4.5 m storey or five `spiral(6)` flights. The wall lies along X and the room is on +Y. Set the next flight at +30 degrees round the well and 15 cm up per tread. Keep the last bay clear for the landing. Place `coping` against the inner face at the top, skipping the landing. Centre `heath` on the entire shaft for each apron wedge. It returns to ground 10 cm below the paving. Keep `well_ay.jamb` on the wall when the load door moves.

In a square court omit nine ceiling bays and the centre floor bay. At their common centre set `court_ay.oculus` at the ceiling and `throat` and `inlay` on the floor. Leave the centre 92 cm clear for the drops. Seat `well_ay.crown` on the upper lip facing inwards. A `court_ay.mount` faces +Y, with feet 27 cm apart and shafts rising 1.72 m above the stone. The empty version retains two sockets. Allow 2.2 m in front for the fallen pins and chain. A `well_ay.memory` panel fits a 20 cm deep blind arch with its base 59 cm above the floor. Its three poses are part of the stonework.

For a close approach replace the split arch and both its dressings with `horn_ay.crown(P,x,y,z)`. It places the 24 matching pieces. At x ± 2.76 m set `well_ay.plinth_ring` and both tiers of `calyx(tier,q)` for q from 0 through 3. Turn all nine parts of each foot together. The two growth beds `ward_ay.heel()` and `heel(True)` share the same elevation and face along the arch axes. Keep each over its own stone.

At a drop above the well put `well_ay.rain_root(reach,seed)` at the recorded top with local +Y aimed back to the bank. Measure reach from there to the coping. For the gallery set `well_ay.runnel` with its back toward the wall at the top of the drip. The flow, rings and splash are separate water placements.

Set `court_ay.order()` in a 6 m court. Use `inlay(quarter=q)` for q from 0 through 3 at the same centre on the wet floor. The first quarter supplies the outer band. Leave the drain clear. The unsplit inlay is for a dry room.

The [Sculptor's Knife](items.json) lies on its zero with the grip over the origin, the point toward +Y. Allow 117 mm behind the grip and 473 mm ahead of it. Its bench goods entry and the room reference with the same item id place a single pickup. Bind the preview reference to the weapon when importing it. The game supplies its combat data from the base and the soul trap effect on kill.

For rain coming through an opening paint `AyRain` and use `court_ay.polished(seed)` on the same 3 m centres as the choir flags. Use `court_ay.throat` at the drain in place of the central tile. It carries the grating and fallen leaves at the lip. The surface of the flags is zero throughout.

### A wet court and a warded light well

For the Aransel floor set the drain at the centre of the 3 m bay. Use `court_ay.throat()` there and `court_ay.polished(seed)` for the adjacent bays. Place all four `court_ay.inlay(quarter=i)` pieces at the drain origin, without turning them. The cuts follow the alternating joints of the surrounding flags. Turning a single quarter puts the silver over an open joint. The dry inlay can stand on its own in a smaller room.

At the head of the five-tread flight use `well_ay.stair_pier()` for the two half piers under the landing. Its collar stays below the string. The six-tread indoor flight keeps its own profile. For the protective circle call `ward_ay.ward(height, carved, seed)` with seeds 0 through 4. The last is the plain post. Sink the lower timber into the sampled soil and face the carving towards the approach. See `cities/show-ayleid/sculptor.py` for bearings and the measured clear route.

Set `court_ay.archivolt(radius, height)` at the same ceiling origin as the oculus, matching its radius and throat height. The open baths can borrow the staggered courses around a tall well. For Aransel's 4 m radius set each `well_ay.lace(seed)` at radius 3.89 m, 1.65 m above the ceiling, with local +Y facing the centre. Use seeds 0 through 3 and leave gaps for the light. Fit `court_ay.sheaf()` at the foot origin of a 6 m order to carry the neck moulding into the outer calyx.

The socket bed `court_ay.sill(seed, length=1.85, height=.135)` runs along X. Put the standing mount on it at the bed height. Where the mount has tipped, omit its bed and use the floor as the datum for the collar and chain. The same stone can lift a votive stand above wet paving.

For dark streaks over the high course call `oculus(runoff=True)` with the same radius, side and throat as the opening itself. Fit the two models at the same origin. The streaks interpolate the coping facets. For branching silver use four `court_ay.sprig(i)` at the drain centre. They take the same unturned orientation and indices as the wet inlay quarters. The optional extra layer suits an important chamber such as a lord's court. Leave it off a small cistern.

### Vanua Nen fittings

`bathhall_ay.oil_jar(scale, pattern="lily")` is 0.8 m high before scaling. Choose `lily` for eight raised petals with chased silver and bronze midribs, `spiral` for ten winding ribs on silver or `flute` for a low-bellied bronze flask with silver fluting. All use AyMetal for the rolled silver lip and turned foot. Paint the lily panel with `python kits/ayleid-white/sheets_ay.py AyChased`.

Use `hook(projection=EYE_PROJECTION)` for the ring on the north wall. Its local +Y faces into the room. The eye, backing flower, bent peg and hanging cords are fixed. Supply the loose ring separately at the measured eye position. `plunge_marker()` goes on the lintel above a dive, pointing down. Apply `mineral_line(place, level)` to the bath layout once after placing the walls. It shades copies so that reusing the original marble shafts elsewhere keeps them dry.

`AyTufa` covers one metre of submerged stone. Paint the sheet with `python kits/ayleid-white/sheets_ay.py AyTufa`. Use the longest face projection on a turned lip so the socket rings stay round. Set `reef()` against the submerged foot at water height and `limpet_frieze()` on the top of the platform facing out over the pool. These deposits follow the stone and need no soil.

**Gandranen at the break.** Place `library_ay.torn_arch(hand)` at the origin and yaw of the exposed `vault_rib`. The right edge at yaw π/2 − 1.2 takes −1, the left at π/2 + 1.2 takes +1. Both `split_pier` and `shell_roots` use the dome datum without yaw. Their signs are the signs of X. For a buried doorway at Loriasel set one `gate_jamb` of each hand at the origin of `throat`. For descending archive aisles substitute `archive_steps(length, drop, seed)` for the straight flight of a 2.8 m wide bay. It retains the solids and the upper shelf datum. Use 6 to 9 risers, near 15 cm each.

Set `setback=1.24` in `aisles_ay.members` for the straight entry bay where the 90 cm arch stands 50 cm from the end. This shortens both presses, leaving the floor, wall and vault full length. The furniture variant of `press` takes `portable=True` for 12-sided rolls. Check the freestanding case against the 4,932 triangle limit. The six `shell_roots` meshes take `index=0,1,2` on each hand, all at the dome origin. The ten `carved_web` meshes share the angle of the corresponding `web_edge` on bays 0 through 4 and 15 through 19.

**Pressed mud.** Paint `AyTrack` and repaint `AyCodex` with `python kits/ayleid-white/sheets_ay.py AyTrack AyCodex`. The track uses `soil.trodden` for a four metre repeat, U = 0.5 on the centreline. Give steep banks their own projection. Keep `AySilt` under the older ceiling and yard pieces. The second column of AyCodex carries the exposed leaves and the rolled ends. Keep the cut between U = 0.275 and 0.475. Use `volume(...,close=True,detailed=True)` for the boards inside a damaged built-in press. Check the freestanding version at its own furniture limit before adding the turned edges.

For a wet three-metre recess use `aisles_ay.wall()` with its origin at the left edge in local X. Centre `drowned_brow()` at X = 1.5 m on the same plane and floor, facing local +Y. The roots reach 0.53 m into the room. Leave the lower 1.25 m for sacks and boxes. For a cleaner panel use `reed_panel()` at that centre instead. The gate at Loriasel can reuse the paired bronze shoes on `library_ay.book_door()` with the same board widths and rail heights.

Use `library_ay.outwash(grid)` with the same local origin as the bank. It works on the lower 4.25 m of this path and follows the actual triangle diagonal. The clay lips sink into the slope at both ends. Keep the underlying collision continuous so the small grit never catches a foot.

The five flags in `library_ay.throat()` share their walking height at 18 mm above the origin. Leave room for the central nosing 1.38 m in front of the door. The outer two flags fall away earlier. The carved dome flowers use the same angular step as `web_edge` and their central cups extend into the shell. Use `the-open-flowers` and `at-the-sill` on the library exterior for close views.

`library_ay.stair_hood()` shares the half dome datum and follows the east edge of the stair. The matching `east_respond()` is the blind arch around the corner. Set it at the same position and yaw as `throat()`. For a stand-alone doorway such as a buried shop, the blind opening and throat can be used without the stair. Keep the local negative X side clear for the projecting half columns. Check `the-east-return`, `from-the-split` and `under-the-roots` on the library.

### A passage, a broken dome and an occupied bridge

For an Orma way, use `gemin_ay.fold(sign, band)` with `slab(sign, high)`. The first three splinters turn into the dry passage. Keep the transition to rain-dark stone on an arris, clear of the carved grooves. Paint AySlate for those returns. Use the same dry face on sheltered quarry cuts or a roofed landing.

For a fallen gallery, put `fall_ay.rib(length, depth, pitch, roll, radius, seed)` at its bearing on the heap. A fallen bath roof or the side of a collapsed theatre can use the same fragments. Bed plants on intact upper faces. Leave room around the carved edges for the full spread of the ferns. The broken dome itself uses `library_ay.fractured_lip(hand)` in the frame of its exposed web.

For a causeway settlement, lay `spans_ay.soffit(seed)` under a road bay and use `breach(seed)` with `broken_ribs(seed)` at a broken end. The stair retaining courses, stringer and climbing plants also suit the exposed end of a landing. The seed changes stone losses. Use `lime_ay.lime` around the selected openings in an infilled arch. It supplies exposed masonry under missing plaster. The relieving arch, ledge and pegs also fit a workshop window. A market gallery can take `arches_ay.porch()`. Tiles run down the slope. The post rails carry `porch_ay.line(hand)` for drying cord, from the same origin as the porch. Allow the width of the hanging loops beside any seat.

For a creek landing, `dock_ay.rack(span)` carries a seine and `dock_ay.pot(length)` holds a wicker trap. A ferry shelter or fishing hamlet can use either alone. Seat the rack posts on the planking clear of the path. Check both trap feet on the boat seat against its actual width and oar line. Use `river_ay.court(width, depth)` for reclaimed paving in a shared cook yard and `seat()` beside a smoky hearth.

For a storeroom or market cellar, use `underroad_ay.cheese_press()` with the four separate shelf bearings from `furnish`. Choose the goods for each level. The boards stay fixed, and every bottle, cup and food item on them is loose. Use `cellar_portal()` for the stepped threshold of an occupied vault. On timber upper floors, carry the skirting below exposed brick and house each `baluster(length)` in its lower rail. Check that the post cap clears the store approach before using it at the bottom of a flight.

At a ferry house or market porch hang a pair of `porch_ay.shade(hand, width, drop, draw, seed)` from the beam centre, facing −Y. Use opposite hands to pull the curtains towards the outer posts. Keep the full width clear of the walk at head height. On the windward side of a cook tent `river_ay.drying_rail(span, high, seed)` takes the distance between post axes. Leave space below for wet cloth. On taller piers and bridge faces place `arbor_ay.colony(shoots, seed)` at the projecting lip. Give each shoot an offset, fall and sideways drift in metres. For tiled eaves set `eave=True` and seat the hook beneath the pans. Check the longest falls against window shutters and doors.

## Pause checkpoint

The published model and furnishing counts describe the matching pair in [the handover](../../docs/identities/ayleid/handover.md). The Python sources have later work. Before using the new cellar press or cook yard, regenerate the rooms, local furniture measurements and profiles together. The sorting table takes goods at 0.82 m. The 0.78 m bearing of the upturned capital includes the cloth.

For plants hanging from a long arcade or roof, use `arbor_ay.colonies(groups, seed, eave=True)` to split a row at bare stretches while keeping the same variation sequence. Place each returned group at the same origin with a distinct key. Check that the largest dimension of each is below seven metres. The distant model generator needs structural faces above that threshold, and a purely leafy span has none.
