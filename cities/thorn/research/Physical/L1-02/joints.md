# Outer skins, joints and internal returns

20 December 2026 · Thorn and Fort Thornmoth · L1-02 in progress

The [packed survey](joints/registration.json) covers both sites. The [frame receipt](joints/joints.json) binds 22 fixed views to the full atlas, isolated geometry, camera, maps and lighting. Each row shows a textured near view, neutral geometry and the distant cut at the same magnification. The [hip study](hips.md) adds twenty comparative frames. The cameras use direct sun and four ambient samples. The sky behind each isolated host is deliberate.

## Rebuild and inspect

Use the staged game profile in [the site instructions](../../../STATUS.md). After building and reviewing both sites, run these additional checks from work/Thorn. Use a fresh image directory.

~~~sh
export KIT_PROFILE=game OPENBLAS_NUM_THREADS=1
python src/scale_survey.py
python src/envelope.py
python src/edge_probe.py
python src/joint_study.py Review/JointReplay
PYTHONPATH=src python ../../cities/thorn/research/Physical/L1-02/hip_study.py Review/HipReplay
~~~

The archived joint receipt joins the four groups by frame name. It preserves every camera and sheet hash. The isolated host retains decorations sharing its section. The inspection omits ground, neighbours and loose contents. The shot over the shrine is repeated at 720 pixels in the mathematical [edge check](joints/edges.json).

## What the seams admit

The [first scan](joints/before.json) was taken after the porch, gaol and reset stone repairs, before sealing the storey and roof joints. The [repeat](joints/envelope.json) includes all later corrections. Each case represents one distinct combination of wall tradition, bays, depth, lifts and warehouse or garrison use in this layout. Cast down over the wall rectangle and horizontally out from behind each face, on a 25 mm grid with 1 mm samples at bay joins, ridge and storey lines. Pass through the first skin in either direction. Exclude the nominal door bore. The wall test reaches 3 mm above the nominal lift to check the bearing into the next member. The roof test allows a maximum 380 mm drop below the top wall line.

| Stream | Roof misses before | Wall misses before | Roof and wall misses after |
| --- | ---: | ---: | ---: |
| Near | 124 | 3,968 | 0 |
| Distant | 422 | 4 | 0 |
| Collision | 9,831 | 420 | 0 |

The 18 cases contribute 3,069,372 roof and 8,990,106 wall samples per stream. A ray can cross an unrelated overlapping member. These totals show envelope coverage. They cannot establish the bearing of every individual beam or rule out narrow gaps between probes.

Recessed beds bridge the worked storey ends. Separate tongues in the depth of the roof boards close the folds without sharing a plane between neighbouring runs. Four diagonal hulls cover the uncovered corners between the eight tapered strips of each Imperial roof face. The front and rear plate also cover the high edge of the collision survey. The walking checks exercise the exterior approaches at ground level.

## Dres, saints, hearing court and reed houses

![Upper returns, porch, gallery, shrine and reed roofs](returns.jpg)

- At Saint Roris the pale crossed verge and paired heights of the lantern and gable survive both cuts. The close second and third rows expose the step between the level porch and the climbing roof above the walk. Light came through a slit up to 2 mm across. A tapered tile cheek and rolled cover now close the step. The test in tests/test_thorn_walk_roof.py samples both sides of an ordinary and a pointed junction in both cuts, 367,744 rays in total. No sample passed through. All ten distant rolls have matched directed edges and positive volume.
- The old far-camera report at pixel 304228 reaches roll triangles 63 and 70 only 0.000172 mm apart, with the front first in double precision. The roof test and the ray calculation support keeping that solid.
- At the palace the triangular amber light, central arch, paired posts and raised outer rake are visible above the five-bay gallery. The distant cut drops fine horizontal rails and the pan ribs. From the low Riana side the projecting tie ends and plaster shoulders cast separate shadows. The dark undersides warrant inspection in a second light.
- The two Lanterns views show the bound sheaves and the turn underneath the verge. The first one-sided wide comparison lost five distant pixels to sky. The close view shifted 173 near pixels by more than 1 mm, including a lamp edge. The Thorn recipe now uses the workshop's matched two-sided fans on exposed splints, heels and the distant fold. Back-face hits remain expected when two triangles share a plane. No sky loss remains. The close camera retains a single depth discrepancy on each cut at pixel 139839. The two-sided float trace accepts a lamp mount at a negative barycentric weight of about −8.3 × 10⁻⁸. The independent double-precision trace misses that edge and sees the front wall first on both cuts. Check raster behaviour at export.
- The five far cases preserve the profile at this viewing distance. Further work includes oblique checks behind the gallery ties and direct bearing across the full high-gable valleys. The [loading study](loading.md) covers the rear working fittings.

## Thornmoth

![Drill frontage, control of the entrance and the barred returns](garrison.jpg)

The common red hip turns above the four stone returns. The captain's cord-bound pennants, arms-store boss and gaol bars are distinct at distance. The half-lit window surrounds retain the depth of the jamb. The [roof trial](hips.md) measures the remaining change in colour. The garrison sheet now has zero lost pixels and zero depth changes over 1 mm when culling backs.

![Loft return, head, cells, temple door and reed chamber](inside.jpg)

The loft partition meets the window wall. Its head runs under the joists and the cell rails meet the upright. The Saint Roris arch seats above the door, with much of the inner bevel simplified at distance. The woven room has a continuous patterned band through the corner and both window heads below the rail. At all 52 interiors the original near enclosure check and its distant replay from 252 arrivals and inspection eyes each returned zero escapes in 4,128,768 directions per cut. This does not prove the fit of furniture or moving leaves.

## Fort Thornmoth · MothBond interior returns

Run `KIT_PROFILE=game OPENBLAS_NUM_THREADS=1 python tests/test_thorn_returns.py -v` from the repository root. For a separate traversal trial run `KIT_PROFILE=game python src/thorn_rooms.py --only MothBond --walk` in the prepared Thorn work folder with a Recast checkout. The trial writes to Review/room-trial.

The gaol's loft partition stopped short of both walls. The side grilles' south ends missed collision contact and the partition heads stopped below the continuous deck. Measure the last 66 mm before each loft wall, 46 mm before each south lining, and 170 mm from 3.100 m towards each deck at x = 3.18 m. Count one perpendicular ray every millimetre and require a hit within 450 mm. The old results refer to f6e3ecb.

| Run | Near misses | Far misses | Collision misses |
| --- | ---: | ---: | ---: |
| West and east loft returns before | 26 + 16 | 27 + 16 | 26 + 16 |
| Two grille ends before | 0 | 0 | 6 + 6 |
| Lower and upper heads before | 170 + 170 | 170 + 170 | 170 + 170 |
| All six runs after | 0 | 0 | 0 |

The revised ends extend 16 mm into the 134 mm lining. Oak plates tie the grilles to the deck backing across the joist spaces. The loft wall reaches the same bearing above. Its opening remains 1.410 m between jambs. The cells retain 1.388 m openings. Across each of the three nominal 1.320 m gate widths, 1,321 rays at 1.51 m above the floor stayed clear on each stream.

The full isolated cell including the leaf changed from 100,033 to 99,119 near triangles and 12,636 to 12,684 distant triangles with 136 collision boxes in both builds. All 17 reserved volumes cleared. The 12 stations passed traversal and occupied collision. Both streams disconnected each protected destination with the gate proxies closed. The isolated game-profile room digest is `9f92995a21ef4afc9c0f445d7c0a8b1e8a315bd480348871c6b37c67279b8466`. These samples cover the specified seams. Other bays and actual game gates require separate tests.

## Historical work

![Bearing and reverse of both reset fragments](arches.jpg)

The close crop shows the recessed bed across the pointed crown. The corbel under the offering appears in both cuts. The reverse has a lower stepped course, and the lime backing remains visible in the rear view.

### Reset arches at First burning and Nine precinct

Run `OPENBLAS_NUM_THREADS=1 python tests/test_thorn_springer.py -v` from the repository root. The test reads both actual transforms from the precinct recipe and casts against the individual packed game meshes after relief and reduction. A front ray continuing behind local Y = −80 mm counts as a leak even if it hits the rear wall.

| Section | Front rays per fragment and cut | Misses before, near / far | Misses after, near / far |
| --- | ---: | ---: | ---: |
| Piers | 35,112 | 337 / 351 | 0 / 0 |
| Springers | 4,752 | 0 / 0 | 0 / 0 |
| Corbels and shelf | 9,812 | 0 / 0 | 0 / 0 |
| Arch | 45,030 | 460 at First burning and 459 at Nine precinct / 479 | 0 / 0 |
| Crown axis | 125 | 72 / 72 | 0 / 0 |

The 5 mm bed joints between stacked freestones opened through the pier. Square ends on the sloping stones left the outside of the bend open, including a deep V at the crown. Recessed bearing cores now bridge the pier beds and a continuous mitred bed follows the pointed arch. The shelf retained its two existing supports. Another 7,254 side rays through the corbel and shelf joints passed per placement and cut after the change. In total 408,340 rays met the prescribed bearing strips. This samples the individual fragments. Contact with surrounding walls, game collision responses and the terrain transfer remain separate checks.

A direct replay against f6e3ecb measured unchanged planar bounds, 13 identical collision boxes and the same offering socket. The crest rose from 2.921 / 2.928 m to 2.958 m above the local origin on both cuts. Cost per instance changed from 4,335 / 632 to 4,451 / 756 triangles.

## Recheck of scale and impact on the combined scene

The [current measurement](joints/scale.json) and [previous measurement](../L3-03/court/scale.json) agree on the dimensions of all 49 building groups, 52 room shells and the other 13 detail samples to the recorded millimetre. The old niche width remains 2.444 m. Its measured full height including the foot rose to 3.162 m near and 3.161 m distant. The two offering points retain the same height and lateral placement.

The [inventory](joints/inventory.json) records 9,322,840 near and 1,067,017 distant instanced triangles. The increase from the court build is 329,357 and 53,038 respectively, before culling. The [stock count](joints/stock-count.json) remains 238 exterior keys and 52 additional room definitions. Check the added geometry at the actual cut distance and on the target machine. Much of the increase covers thin reed surfaces.

Both the [91 sweeps](joints/thorn-walks.json) and [through routes](joints/through.json) passed in both streams. All 187 local segments and all 278 destinations have continuous paths and returns. The [door trials](joints/entrances.json), [occupied runs](joints/occupied.json) with 128 proxy objects and [three gated paths](joints/locks.json) passed. These are offline results on the registered trial heights.

The game repository remained at ba5dc3afb28ac248a4a1ccd096787cce285bf86b during the source check. The regional brief keeps Thorn's layered masonry, reed houses, hearing court and saltrice economy distinct from the Archwardens' former Legion post. Tests preserve separate arrivals and the western access. The trial location retains the 98 × 104 m curtain box and the 40 m fort square. The original pin separation has no role in sizing either envelope.

## Open L1-02 work

The matched studies and rays address surface continuity and selected bearings. Test the packed contact of both axial gables with their parent roofs across each valley, the tie and post ends beneath them, and the fasteners at loading and gallery brackets. Use paired low and high views in raking light for the stone beds and dressed wood. Record wear and exposed ends against the material family's reference at both distances. The broad scan can miss a disconnected member over another closed surface. Keep this row open until those checks and a visual comparison are recorded.
