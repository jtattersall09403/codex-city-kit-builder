# Tsonac cargo turn

| [Study](../studies/Crane.png) | [Near](near.jpg) | [Grey](grey.jpg) | [Forced mid](mid.jpg) |
| --- | --- | --- | --- |
| ![Study](../studies/Crane.png) | ![Packed](near.jpg) | ![Geometry](grey.jpg) | ![Distance](mid.jpg) |

[Crank side](winch.jpg) · [Bearing](shoe.jpg) · [Bearing at mid](shoe-mid.jpg) · [Walk from the passenger berth](walk.jpg) · [Measurements](report.json)

## Moving the pivot

The [survey](../../plan.json) puts the pivot at (46, 10, 1.50) m from the Hist. With the 4.65 m jib pointing east, the hook would project only 650 mm past the coping. A 1.20 × 0.84 m level stone can extend 732 mm from its centre before any sideways motion. The [district](../../blocks/district.json) reserves Cargo between E40–50 and N6–20. This trial keeps the centre of rotation at **(48.30, 12.50, 1.50)**. Yaw +π/2 takes the local −Y jib out over the river. Turn counterclockwise above the north half of the apron to land at (43.65, 12.50). The southern half would cross the public way.

The [piece](../../../../kits/arnesian/quay_crane.py) keeps the [Blackwood lifting frame](../../../../kits/blackwood/cranelift.py), its square pedestal, drum, tackle, hook and crank. A bronze bearing sits on a keyed iron race. The dressed square plinth beds about 10 mm into it. Two 480 mm high crank platforms serve the end stops. A 160 mm rise leads to each of three treads. The local positive-X stand serves the pickup and the opposite stand serves delivery. The handle end is 733 mm in plan and 1,809 mm up from the stand centre at top dead centre. Check arm reach and animation before assigning a user.

The first distance cut lost the blind arches. Eight seven-segment openings and their jambs now carry the panel shadows through mid. The study’s green course and stepped red relief return around the upper plinth and the fixed toe. Mid loses the ratchet teeth, individual drum turns, small keys and salt crust. The close views show the shared drum, the opposing crank face and both cuts of the stone connection. The stock has a taller mast and shorter drum than the study.

## Transfer limits

The generator builds one static pose. `swing` is in radians from 0 to π. `drop` is the travelling sheave elevation above the bearing datum, which is 286 mm above the paving. The trial shows an empty hook at 4.27 m. The shared hook socket sits in the metal. A separate sling eye sits 52 mm higher, about 29 mm above the inner curl by ray test. Collision represents the hook with a solid box.

| Event | Sheave elevation | Block bottom above water |
| --- | ---: | ---: |
| Pickup east at E52.95 | 3.21 m | 0.17 m |
| Carry through north | 5.11 m | 2.07 m |
| Deposit west at E43.65 | 4.54 m | 1.50 m |

The **test load** is a horizontal 1.20 × 0.84 × 0.72 m block, with 3.303 m of vertical drop from the eye to the top. At each height the envelope adds the block’s half diagonal to the distance from the highest frame point to the bottom of the stone multiplied by sin(5°). This bounds a level block at any horizontal rotation under that assumed sway. Pickup, turn and set-down radii are 1.489, 1.323 and 1.373 m rounded up. Across the whole arc the largest radius leaves at least 5.011 m to the passenger quay, 909 mm to the public path, 211 mm westward margin to the carvers’ buyer reserve and 1.361 m to the north boundary. The raised bottom clears the paving by 570 mm. Its horizontal clearance to the conservative inner machinery bound is 99 mm. The test excludes workers during the turn.

## Public route

The [shore fit](../ground-fit/fit.py) places the water stair coping at E50. The [boarding assembly](../landing/) starts at (46.85, −5, 0) rotated −π/2. It joins the test paving at E45.25. The probe transforms the original 1.20 m boarding strip, 1.80 m stair and separate pole reserve. It continues a 1.20 m lane along E44 to the Cargo station and the carver threshold. The last six rises gain 1 m, with five 340 mm goings and a 1.695 m top platform. Dressed noses have 5 mm of edge tolerance. The 2.33 m headroom tests cover the occupied cross sections of each tread. Each cut also has 63 floor rays. The post, crank, hook and displaced path controls each have to hit the intended obstruction.

The [sweep check](sweep.py) partitions complete frame triangles by a 3.25 m radius. The inner group, including both stationary sets of steps, is bounded as a rotating disk. For each triangle in the outer group it computes the lowest north coordinate of each vertex over the complete half turn. The smallest horizontal gap to any tested lane is over 383 mm across near, mid and collision. The **through route to the north gate needs the separate shore bypass**. Extending E44 straight through Cargo intersects the load. The deck and buyer stairs in this scene are test surrounds. The water is a review plane. World registration, loaded raft, sling geometry, operator animation, structural capacity, traffic timing and engine navigation remain open.

## Recheck

Run from the repository root with the shared Python and SSE tools on the path.

```sh
python -B -m unittest discover -s tests -p 'test_arnesian_quay_crane.py'
python -B cities/tsonac/workshop/crane/probe.py /path/to/prepared/materials --out /path/to/trial
```

The [tests](../../../../tests/test_arnesian_quay_crane.py) exercise both cuts, both stops, a raised northern turn, invalid travel, the original pivot, excessive sway, a wider load and an obstructed lane. Set `NIF_WRITER` to the shared executable to repeat temporary SSE transfer and readback. The source has 695,738 triangles. The crane alone uses 35,334 near triangles across 15 shapes (1,652,822 bytes) and 6,194 mid across 13 shapes (356,237 bytes). The 32 near collision boxes add 384 triangles. The probe compares all 106,002 near and 18,582 mid corners and their painted RGB bytes, and checks both directions of the collision corner comparison to 0.001 mm. The trial retains the writer’s default Gideon stem. It creates no game records.
