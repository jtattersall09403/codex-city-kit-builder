# Riana · stair and occupied room options

21 December 2026 · L1-01 dimensional screen. **Option D is the preferred next physical test.** It keeps a separate route to the ledger shelf when a visitor stands by the records chest or an actor waits at the stair. The 25 mm spare beside its stair is smaller than one 57 mm navigation cell. A visitor approaching the chest must still wait if the stair foot is occupied. No new architecture, measured mesh approval, review grade, native binding or game change.

## What the game actually requires

I ran the workshop quest brief for Thorn and checked the story and world records at integration revision `2d8c1e3c69cfefe363b5738b956d042b3c8a214f`.

- `story/lore/thorn.md:16–17`, `newworld/story/data/db/place_note.jsonl:2258`, `building_style.jsonl:32` and `story/design/world/regions/arnesian-jungle.md:47` preserve **both** Conclaves. `story/lore/topics/guilds-and-orders.md:143–159` names Riana among religious houses. A small syncretic congregation in a weathered inherited hall is an extrapolation. No documented Riana ritual, public emblem, specific patron or resident was found.
- The checked 41 quest Markdown files contain no direct Riana mention. House Cardruhn's **The Lord's Urn** uses the arcane enchanter of the **Conclave of the One** in `story/design/quests/lines/house-cardruhn.md:208`. The spell vendor and that enchanter belong there under `place_give.jsonl:1323–1324`, sequences 11 and 12. Keep Saint Roris, the One and Riana separate. Keep the hearing apron public for the city’s field claimants.
- Workshop `authority/assignments.json` requires Riana's separate entrance and hall. Its keeper, operator and owner remain unknown. `integration/native-inventory.json` names `HomeThorn_Riana`, a paired DOOR need and two historical CONT candidates, `legacy.riana.records-chest` and `legacy.riana.private-container`. Their base, inventory, placed and owner references, locking policy, keys, persistence, animation, lid sweep, runtime behavior and final registration remain open. The static reading counter is a workshop requirement. The compact shelf remains a trial additional use.
- The two prior independent Riana tests each had nine stations. This screen keeps all ten distinct roles, including both separate desk-edge and shelf-access checks. The previous fifteen-station tests are for Ulvarys. No quest obligation or quantity is added.

## Reference frame and street

Use local x increasing west, t increasing south from the north frontage midpoint EN (−51.914483, −60). Local z is above +19.20 m. Convert to EN by subtracting x and t from the origin. In a conventional metre model with local +Y into the room and front facing −Y, the exterior yaw is π. The revised trapezoid, north Hearing edge, 8 m wall height and 6.1% illustrative taper are unchanged. Neither the plan nor the protected merchant setback rectangles set a Riana door coordinate. The old compact site's aperture is off this parcel. These tests retain the prior 50 mm front allowance inside the north line at each height, plus structural insets of 380 and 500 mm normal to every edge.

A wall axis only 50 mm inside the parcel would put the existing threshold 333 mm outside it. The test recesses the portal another 400 mm to t = 0.450, with the leaf at t = 0.553 and arrival at t = 1.622. The 1.747 × 0.696 m threshold now begins at t = 0.067. Keep the 1.50 × 2.29 m nominal opening and verify the 1.40 m assumed clear stop span against actual stock. The central 1.50 m band from t = −1.697 to the parcel lies inside Hearing for the exterior sweep. The 2.25 m check begins outside the leaf. The 4.2 m lower CourtEast must not serve as a flush return.

A **hypothetical** 1.48 × 0.084 m inward leaf at 45° overlaps the inherited arrival reserve by 0.0545 m². Verify actual native movement and teleport timing. Retest swing and standing space both sides before pairing. No free outward swing into the public apron is presumed.

For the isolated inner caps only, three centres at x = −2.40, 0 and +2.40 m leave 296 mm between adjacent heads at lower WDW and 453 mm at upper WWW. The east end margin drops to 74 mm at the upper head in the 500 mm inset test. Refit footing, returns, glazing, shutter stops, sill, batter and light wells. Unchanged full-width domestic bays cannot fit these intervals.

## Proposed numerical fixtures for a full physical test

These candidate local positions use the exact desk and shelf stock footprints bounded across their measured near, mid and collision trials. Poses below give x and t only. Set each physical base and each actor datum independently against the new floor. The desk turns by π, the shelf by +π/2, both historical container boxes by zero. Keep the native lids, motion and access independent.

| Option D | Ground | Upper at +3.40 m |
| --- | --- | --- |
| Door and common space | arrival (0, 1.622), centre (0, 2.480) | loft (0, 1.460) |
| Desk | reserve (−2.609, 1.240), fixed origin (−2.609, 1.130), reader (−2.609, 2.450), writing edge (−2.609, 2.014) | — |
| Containers | records (2.958, 1.180), visitor (2.958, 2.270) | private (−2.300, 1.260), archive (−2.300, 2.355) |
| Shelf | stock (−2.630, 4.150), user (−1.870, 4.150) | — |
| Return stair | foot (2.004, 2.664), middle turn (0.998, 6.611) at +1.70 m | top (−0.008, 2.664) |

The desk retains its complete 1.56 × 1.10 × 1.53 m reserve. Test actual fitted stock instead of counting the fulfilled reservation twice. Keep the 1.49 × 0.89 × 1.14 m public records and 1.33 × 0.74 × 1.06 m private container reserves. Refit every writing polygon and each of the three shelf supports. The shelf location needs backing against the sloped east wall. Wall fit, end tolerances and decorative attachment remain physical tests.

Use the two-flight engineering of `kits/blackwood/shopfloor.py:stair` at (0.998, 3.310), yaw +π/2. The chamber and visible architectural family need dedicated Dres construction. The local route samples reproduce the operator's foot, intermediate and upper socket offsets, including the opposing flight lines. Each flight has ten 170 mm rises and nine 250 mm goings. Carry both levels through the same opening. The preliminary protected rectangle x [−1.182, 3.178], t [3.185, 7.470] spans both floors. It leaves 31.555 or 28.198 m² of upper plan before furniture at the two respective insets. Do not cut this blanket rectangle as a finished deck. Seat the actual landing, deck and guard against the measured operator, with continuous bearing, beams, eye-level clearance and no accessible unguarded voids.

In the 500 mm trial the stair rectangle clears the tapered section at +6.80 m by 109 mm. The nearest wall margins for the lower desk reserve, chest, shelf and upper private box are 44, 48, 59 and 203 mm. The desk user clears measured stock by 38 mm. The shelf lane passes x = −1.665 from t = 2.480 to 3.450, then turns to x = −1.870. It leaves 28 mm to the desk users and 25 mm to the stair allowance. The ascending approach clears a stationary visitor by 38 mm. Conversely the chest approach overlaps the foot box by 0.671 m² when occupied. A queue, modified approach or changed layout needs testing with actual followers.

## Alternatives and failure history

All runs use the same floor and door frame. The first longitudinal stair at (−0.20, 3.35) exceeded the upper 500 mm inset by 0.01004 m². The revised cases pass single-actor 2D clearance at both insets. Each includes all ten named station roles. Other than D, the desk centreline is x = −2.300 and the chest x = +2.300 except C2 at +2.875. Details in the log use the more restrictive 500 mm test.

| Case | Stair x, t, yaw | Shelf x, t, yaw | Remaining conflict on the tested routes |
| --- | --- | --- | --- |
| A | −0.060, 3.285, +π/2 | 3.400, 4.400, −π/2 | Visitor and stair foot obstruct shelf access. |
| B | −0.900, 5.250, 0 | −2.400, 5.250, +π/2 | Desk user blocks both routes. Shelf approach overlaps the stair foot. |
| C | 0.900, 3.285, +π/2 | −2.630, 4.150, +π/2 | Visitor blocks stair and desk users block shelf. |
| C2 | 0.900, 3.285, +π/2 | −2.630, 4.150, +π/2 | Moving the chest restores the stair approach. Desk users still block the shelf. |
| D | 0.998, 3.310, +π/2 | −2.630, 4.150, +π/2 | Protected shelf and stair approaches pass. Chest approach conflicts with an occupied stair foot. |

## Limits and replay

The calculation intersects continuous planar 916 mm square sweeps with wall insets, projected stock envelopes, container reserves, the stair rectangle on both storeys and nominal rail and divider bands inside it. Arrival and upper sweeps use sections at +1.878 and +5.255 m. The rise line is tested horizontally through the well. The source constants and sight of the stair do not prove support, floor cuts, pitch, headroom, trim, guard, collision, Recast, lighting, NIF or gameplay. The open portal is a separate assumed corridor. No full occupancy combination or runtime pathfinding is certified.

For the next physical experiment use the original studies and human-height comparators, then fresh conditioned art for this subject. Check D against A with blocker states, including the reserved public approach and paired load sockets. Fit the upper landing and all walking lines before dressing. Replay `fixed_counter_trial.py` and `shelf_trial.py` against the changed room while retaining separate actual actor and fixture supports. Test all ten combined stations and the rise both ways on visual and collision meshes and after packing. Keep both container bindings unresolved until independently verified.

Run from the workshop root with the pinned dependencies. The script can omit the game argument for plan checks only. The log includes the game checks.

~~~sh
python -B skills/derive-architecture-kit/scripts/quest_brief.py Thorn --project /path/to/skyrim-argonia
python -B /path/to/riana-options.py /path/to/skyrim-argonia
~~~

~~~text
69fb6cabcd474f40b7e0d7dd067361ce8b4fd0e7c27671b59d88b30cd69c8fc1 cities/thorn/blocks/district.json
e20140821a675272e58d3faa52df59cb098a9049b5f92e3823e9c292b81fd893 cities/thorn/authority/assignments.json
b6b9b2b1329a5c269b4fc058c5f5b9abd74c88b8bfd43154d474841e4d5b8c28 cities/thorn/integration/native-inventory.json
56a5a3334054b06655a0dd080bfd29b9f1fea4d926bdf680751ee20be9dc571a cities/thorn/research/Physical/L1-01/Indoor/DresCounter/Riana-room.json
815fe4b2584a6cab26e351ecab8cc763eb933c5ae3927f4598b48a2b0a2bc072 cities/thorn/research/Physical/L1-01/Indoor/DresLedgerShelf/contact-20261221/rooms/index.json
40e411ac964ce11f77c0af3f3ed9957e6e02884566c5acf233a108731275cb80 cities/thorn/research/Physical/L1-01/Indoor/DresCounter/occupied.json
aaaed6cc0e799d10984e102380fbee24682135a013004fd4bc6e90eed35510c4 cities/thorn/research/Physical/L1-01/Indoor/DresLedgerShelf/contact-20261221/rooms/occupied.json
b66e15ee01d9be0f72230b7d47e779f7c552e27dda430dc8fc31d4c98713da21 kits/blackwood/shopfloor.py
3c13067cb9c78b5963d4c32b53de44ac0b7c243e4401503dd2850f2b9b7c9339 kits/thornmarsh/house.py
791250e5c3bec63fe50f91011d063cec97ffd0acd2815ec6c30b5a70ffcff67b kits/thornmarsh/thorn_rooms.py
e3bf4dcc2048636e7038a266eb403ea67bdc4b495704b7003189974ce52054b4 cities/thorn/blocks/massing.py
place_give 11 4ae0a894341744936d4a8e52a0f14078d4e0e6d378848b0ac24f60a7482347d2
place_give 12 938d9ef61eebe1819a199d5b2c0500df6a9c2f2447e45e476016ef3bb9772c64
place_note look a1b397ea02b1afe0c5dbb1829a1a40f06128e048357c295d7a3e8915b974b5d3
building_style None cf93b0ba7fe8c0caed23b09bae922e3207f0f80cba235b65333ae670fd54ae40
quest markdown checked 41 direct Riana mentions []
EN origin -51.914483442802194 -60.0 threshold north t 0.067 door t 0.553 arrival t 1.6219999999999999
Hearing outside test band -1.697 to 0, width 1.5
45 degree hypothetical inward swing overlaps arrival box m2 0.0545
cap intervals at z 3.4 left/joints/right margins [0.1936, 0.296, 0.296, 0.3096]
cap intervals at z 6.8 left/joints/right margins [0.0738, 0.453, 0.453, 0.2072]
first A m 0.5 failed containment (negative outside area m²) or touch/overlap (zero) {'stair envelope at full 6.8': -0.01004}
screen A 0.38 True
actors blocking approach to shelf {'visitor access': 0.6467}
actors blocking approach to stair {}
shelf approach vs occupied stair foot overlap m2 0.69341
case A wall 0.5 operator origin/t/rotation -0.06 3.285 90 stair projection (-2.24, 3.16, 2.12, 7.445)
selected margin m {'stair envelope at full 6.8': 0.09172, 'desk prior reserve': 0.09248, 'shelf': 0.07888, 'records chest': 0.14946, 'private container': 0.20272, 'rise turn rear': 0.36, 'rise divider/rail 0': 0.428, 'rise divider/rail 1': 0.436, 'rise divider/rail 2': 0.436}
screen A 0.5 True
screen B 0.38 True
actors blocking approach to shelf {'reader access': 0.22682, 'counter reading edge access': 0.1152}
actors blocking approach to stair {'reader access': 0.14353, 'counter reading edge access': 0.0729}
shelf approach vs occupied stair foot overlap m2 0.75295
case B wall 0.5 operator origin/t/rotation -0.9 5.25 0 stair projection (-1.025, 3.07, 3.26, 7.43)
selected margin m {'stair envelope at full 6.8': 0.14853, 'desk prior reserve': 0.09248, 'shelf': 0.10501, 'records chest': 0.14946, 'private container': 0.20272, 'rise turn rear': 0.36, 'rise divider/rail 0': 0.428, 'rise divider/rail 1': 0.436, 'rise divider/rail 2': 0.436}
screen B 0.5 True
screen C 0.38 True
actors blocking approach to shelf {'reader access': 0.4306, 'counter reading edge access': 0.2187}
actors blocking approach to stair {'visitor access': 0.36853}
shelf approach vs occupied stair foot overlap m2 0.0
case C wall 0.5 operator origin/t/rotation 0.9 3.285 90 stair projection (-1.28, 3.16, 3.08, 7.445)
selected margin m {'stair envelope at full 6.8': 0.13353, 'desk prior reserve': 0.09248, 'shelf': 0.05898, 'records chest': 0.14946, 'private container': 0.20272, 'rise turn rear': 0.36, 'rise divider/rail 0': 0.428, 'rise divider/rail 1': 0.436, 'rise divider/rail 2': 0.436}
screen C 0.5 True
screen C2 0.38 True
actors blocking approach to shelf {'reader access': 0.4306, 'counter reading edge access': 0.2187}
actors blocking approach to stair {}
shelf approach vs occupied stair foot overlap m2 0.0
case C2 wall 0.5 operator origin/t/rotation 0.9 3.285 90 stair projection (-1.28, 3.16, 3.08, 7.445)
selected margin m {'stair envelope at full 6.8': 0.13353, 'desk prior reserve': 0.09248, 'shelf': 0.05898, 'records chest': 0.13067, 'private container': 0.20272, 'rise turn rear': 0.36, 'rise divider/rail 0': 0.428, 'rise divider/rail 1': 0.436, 'rise divider/rail 2': 0.436}
screen C2 0.5 True
D shelf route margin to both desk users 0.028
D visitor route overlap if stair foot occupied 0.67051
D stair route margin to occupied visitor 0.038
D unallocated upper m2 after conservative stair rectangle, before any furniture 31.555
screen D 0.38 True
D shelf route margin to both desk users 0.028
D visitor route overlap if stair foot occupied 0.67051
D stair route margin to occupied visitor 0.038
D unallocated upper m2 after conservative stair rectangle, before any furniture 28.1977
actors blocking approach to shelf {}
actors blocking approach to stair {}
shelf approach vs occupied stair foot overlap m2 0.0
case D wall 0.5 operator origin/t/rotation 0.998 3.31 90 stair projection (-1.182, 3.185, 3.178, 7.47)
floor path checks at half-width .458 m
(0, [(0, 1.622), (0, 2.48)], 'stair', 0.247)
(1, [(0, 2.48), (-2.609, 2.48), (-2.609, 2.45), (-2.609, 2.014)], 'desk', 0.0382)
(2, [(0, 2.48), (2.958, 2.48), (2.958, 2.27)], 'records chest', 0.187)
(3, [(0, 2.48), (2.004, 2.48), (2.004, 2.664)], 'stair', 0.063)
(4, [(0, 2.48), (-1.665, 2.48), (-1.665, 3.45), (-1.87, 3.45), (-1.87, 4.15)], 'stair', 0.025)
(5, [(-0.008, 2.664), (-0.008, 2.48), (0, 2.48), (0, 1.46)], 'stair', 0.063)
(6, [(0, 1.46), (0, 2.355), (-2.3, 2.355)], 'private container', 0.267)
route rise0 [(2.004, 2.664, 0), (2.004, 3.31, 0.085), (2.004, 5.56, 1.615), (2.004, 6.611, 1.7), (0.998, 6.611, 1.7), (-0.008, 6.611, 1.7), (-0.008, 5.56, 1.785), (-0.008, 3.31, 3.315), (-0.008, 2.664, 3.4)]
selected margin m {'stair envelope at full 6.8': 0.10853, 'desk prior reserve': 0.04409, 'shelf': 0.05898, 'records chest': 0.04767, 'private container': 0.20272, 'rise turn rear': 0.36, 'rise divider/rail 0': 0.428, 'rise divider/rail 1': 0.436, 'rise divider/rail 2': 0.436}
screen D 0.5 True
~~~
