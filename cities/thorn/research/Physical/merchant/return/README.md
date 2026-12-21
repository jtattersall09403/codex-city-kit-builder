# Merchant street · the shop turns the corner

21 December 2026 · Level 1, cultural references and scale · open

The [owner’s street view](../../../../concepts/merchants.png) puts the amber hall, carved cistern and steep climb in one frame. Here the west shop turns inward against a 3.2 m shared wall. The passage is one bay deep (3.2 m, previously 9.6 m). The mock stair tests the view at human height. Its location stays out of the [district plan](../../../../blocks/).

![Corrected workshop assembly in daylight](corner.jpg)

[Previous straight row](../) · [Render and walk results](corner.json) · [Wall and door probes](check.json) · [Terrain and sightlines](fit.json)

[Follow-up with enlarged crops, distance change and Skyrim mesh costs](DETAIL.md)

## Fresh study and matching grey view

![Generated study for the shorter arch and turned shop](study.jpg)

[Study prompt](study.txt)

![Same workshop camera without finishes](corner-grey.jpg)

| Row | Left | Middle left | Middle right | Right |
| --- | --- | --- | --- | --- |
| High | Stone vault frames the approach in both passes. The shop upstairs disappears. | Crossed peak is close in position. The grey view shows the open truss and the finish adds amber. | Bare sky over the short tile roof. The study puts the palace here. | Blue and gold shrine crowns and planting still absent. |
| Street | Lantern and low eave remain. Missing balcony and flowers leave much less enclosure. | Doors and shutters sit below the swept roofs. Empty counter and sparse pots need trade fittings. | The stair shows through the vault. The right edge opens onto sky where a retaining wall should be. | The red shades and deep openings are visible. A break remains at the arch end. |
| Ground | The curved channel runs too far left. It is dry. | The path to the hall is clear. Wet edges and the laden baskets in the study are missing. | A planter and curved bench frame the crossing. The other seat is out of shot. | Stone basin and carved mouth are darker than the study. Flow and user actions still need native testing. |

## Repair and retest

![Elevated inspection of the new shop threshold and shared wall](turn.jpg)

The middle shop entrance aimed directly at a hall post near (-4.48, -1.72). The first walk found a floor error of 397 mm on visible geometry and 396 mm on collision. The worst detours were 0.583 and 0.515 m respectively. Moving the doorway and leaf out one bay to y = -4.8 m freed the approach. The window, counter and planter moved with the change of use.

- All nine stations and five corridors pass on both meshes in the test court. The two seats and two water points have clear standing boxes. The 1.444 × 2.194 m door probe is obstructed with the leaf present and clear with it removed. The open approach has 4.6 m of clear travel. Swing and activation still need testing.
- Each of the near, distant and collision models caught all 20,790 wall rays and 9,086 roof rays in the sampled strips. These tests cover the changed joints.
- The 81 placements total 536,133 near, 66,846 mid-distance and 10,800 collision triangles. Part of the reduction comes from losing the upper shop floor. Recheck the cost and street enclosure when restoring that space.

## Does it fit Thorn?

A half-metre grid tested 10,716 eye positions against proposed relief, dry land and protected areas. Nominal footprints left 129 straight and 226 turned options with the shorter vault. Adding the visible and collision outlines left **zero** with the temporary eastern frontage, **24** with that frontage set aside. Each of the 24 can see the first rise past the merchant buildings. None can see the planned 29.2 m palace centre over them. The smallest sampled increase was 4.5 m.

A 31 m front tower clears the merchant buildings in 53 of 240 eye and tower combinations. From (-92.5, -106) the trial target (-66, -52, 31) also clears sampled terrain. Vicecanons still blocks that line by 2.847 m under the full plot height assumption. The two lower plots also cross the stair view. The nearest distances to ClaimsStair and NineWay are only 0.225 m and 0.306 m. The east row crosses the southern limit by 5.002 m. The provisional 4.015 m deck is within 56 mm of the entrance ground but requires up to 5.906 m cut and 1.615 m fill across the sample. The relief is a design replay. No plot or terrain change has been accepted.

**Next experiment.** Test a stepped rear foundation and wrap the eastern frontage north inside the boundary. Keep every displaced use on the five intersecting plots and four outdoor spaces in the fit report. Try a gap or setback at Vicecanons and a front tower before raising the palace. Require uninterrupted lower and upper views through actual district meshes, supported doors, walkable connections, clear fort road, stair, demonstration reserve, fields and southern approach. Compare the new study with daytime grey and finished street and elevated views.

## Repeat from the repository root

Use the [workshop setup](../../../../workshop/) with prepared materials, the game profile and Recast.

~~~sh
python cities/thorn/workshop/market/merchant_corner.py --folded
python cities/thorn/workshop/market/return_check.py
python cities/thorn/workshop/market/fold_fit.py
~~~

The first command rebuilds the workshop views and corner.json. The last two print the check and fit reports.
