# Tsonac passenger landing

| [Berth study](../studies/Berth.png) | [Packed near](study.jpg) | [Geometry](study-grey.jpg) | [Forced mid](study-mid.jpg) |
| --- | --- | --- | --- |
| ![Target](../studies/Berth.png) | ![Arrival](study.jpg) | ![Grey](study-grey.jpg) | ![Mid](study-mid.jpg) |

[Raft arrival](../../concepts/studies/03-Raft-Arrival.png) · [Full near](near.jpg) · [Grey](grey.jpg) · [Mid](mid.jpg) · [From the walk](steps.jpg) · [Mooring](tie.jpg) · [Mooring in grey](tie-grey.jpg) · [Fender underside](fender.jpg) · [Bed](bed.jpg) · [Low fit](low.jpg) · [High fit](high.jpg) · [Measurements](report.json)

## Stock and fit

The [landing](../../../../kits/arnesian/landing.py) starts at the upper stair brink. Local +Y points into the water. The walk socket is at (0, −1.60, 1.50) m. Join the host quay along that 3.60 m edge and continue its stone courses round the sides. Six 172 mm rises and 338 mm goings at the water datum reach the apron. The apron projects to Y = 3.15 m. Its two through-posts carry 44 mm ropes on three-turn bindings. A pair of iron-bound staves beds the first log clear of the stone. Each side has a separate line to the inshore cross-tree socket.

The stair uses Arnesian dressed courses, a red string course and a carved wave returning around both lower cheeks. Blackwood supplies the eight-log raft, bound wicker, cross-trees, cord, mooring and pinned boarding stock. The shoe has four boards, with its first board recessed into the apron and three descending to the raft. The mat has an added cord edge interrupted under the shoe. The tight views use one camera across the three cuts. The two water-free views expose the supports. The water in the remaining images is an analytical review plane.

## Terrain and water

The [terrain window](../../terrain/) provides one game water datum of 0 m. The two alternative elevations below test a static refit at each bank. The six versions keep the upper socket fixed and change the stair rise, apron elevation, posts, shoe, line and raft together. There is no simulated tide. Origins below are east and north from the terrain pin, with local +Y rotated east. Neither origin places the city.

| Station | Bed under upper walk | Base | Minimum pile embed | Clearance at −45 mm | At datum | At +50 mm |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Shelf (37, 0) | −0.927 to −0.657 m | −1.76 m | 0.586 m | 0.979 m | 1.024 m | 1.075 m |
| Cut bank (33, −5) | −0.528 to +3.885 m | −1.29 m | 0.577 m | 0.288 m | 0.333 m | 0.384 m |

The survey uses clipped grid corners for the bilinear height extrema. Clearance subtracts the highest bed anywhere under the berth from the lowest point on the craft across near, mid and collision, including the underside of the lashings. The shelf requires an approach on masonry. The bank requires up to 2.39 m of cut under the upper walk alone. Remeasure the excavation and navigation approach against the pinned province terrain before choosing the quay line.

## Checks

- The six fits check three floor traces, six log contact rays per visual cut, the four rope eyes and 6,732 collision floor rays per fit. Maximum sampled change in tread elevation was 183.1 mm. The ray pairs measured 1.09–10.06 mm of local seating in the two rubbing staves. Maximum socket error measured 0.119 mm rounded up.
- The stair reserves 1.80 m of width. The boarding run reserves 1.20 m. The prisms check 2.33 m of height with 5 mm at each dressed stone edge for the worked noses. A separate swept test follows the game actor radius of 32/70 m over the steepest centreline. Both displaced prism controls hit the intended obstructions in each cut.
- Keep the 0.42 × 0.76 m pole space centred at (0.95, 4.087) clear to 4.60 m above its base. Transform the reservations in the report with the host landing. The tests detect a synthetic overhanging branch and an obstructing stem. Recheck the actual owned plants, passing poles and moving actors at integration.
- On the datum shelf, source has 830,346 triangles. The near export has 19,688 triangles and 902,194 bytes. Mid has 3,116 triangles and 219,883 bytes. Both have 11 shapes. The 20 collision boxes add 240 triangles in near. Temporary SSE readback verified all 59,064 near and 9,348 mid corner positions to 0.001 mm and every painted RGB byte. The writer uses its existing Gideon prefix. This trial creates no game placements.

## Visual review

The first cut had bare cheek ends and unbound mat edges. The revision carries the green and red relief and the edge cords into mid. The study has thicker logs, heavier knots, deeper edge losses, a sloping coping, a broader stone apron and stronger waterline growth. The stepped cheeks expose pale tread ends through their dark returns. Mid simplifies the post wraps and loses the shoe pins. The rear and side foundation faces remain exposed until joined to the quay. Check those seams, staining, wake, actor transfer, navigation and the apparent height of the posts in the occupied street.

## Repeat

From the repository root, set MATERIALS to the prepared map directory containing index.json. The SSE pass additionally requires NIF_WRITER and the Argonia project supplying tools.navmesh on PYTHONPATH.

~~~sh
python -B -m unittest discover -s tests -p test_arnesian_landing.py
python -B cities/tsonac/workshop/landing/probe.py "$MATERIALS" --out work/TsonacLanding/repeat
~~~

The [probe](probe.py) uses the shared atlas, Thorn lens, Tsonac soil recipe and [stone transfer checks](../stone/trial.py). The [five tests](../../../../tests/test_arnesian_landing.py) also exercise a quarter-turn installation, rejected dimensions and the foliage controls. They run without maps or an SSE writer.
