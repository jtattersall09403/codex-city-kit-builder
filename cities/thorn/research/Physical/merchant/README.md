# MerchantHall and the public cistern · 21 December 2026

**Level 1 • full-scale test street.** This checks whether the forms and surfaces read from an occupied approach. The district still needs new plot edges, ground and a skyline. See [the site conflict](#the-site-conflict).

![Daylight render of the assembled court](corner.jpg)

[Same camera in grey](corner-grey.jpg) · [Spouts and seats](water.jpg) · [Looking back through the passage](back.jpg) · [Mesh and walk receipt](corner.json)

## Target

![Generated merchant street study](study.jpg)

[Study prompt and inputs](study.txt) · [Owner's street](../../../concepts/merchants.png) · [Daylight materials](../../../concepts/day-market.png)

Compare left to right across the generated study, using the grey and finished meshes above. The small flowering pots occupy clear space beside the shops and basin. Both spouts remain dry.

| Band | Left | Centre left | Centre right | Right |
| --- | --- | --- | --- | --- |
| Top | The camera now sees the inside of the arch. Missing timber lining and canopy. | Crossed ridge tips clear the hall. Upper tile courses meet. | Bare sky above the passage needs terraced walls. | Missing blue and gold dome silhouettes. |
| Middle | Lantern reads against the shop. A shadow hides its bracket. | Amber grid, side lights and covered counter bays read at eye height. Glazing needs more depth. | The uphill stair is visible. The undercroft occupies too much of the view. | Red awnings and recessed openings frame the fountain. The turn has an exposed gap. |
| Base | Straight approach shadow. The low return wall is missing. | Rill bends toward the hall, entering farther left than in the study. Flags repeat. | Stone bench and carved rim are distinct. Needs water and more planting. | One mouth dominates from the approach. Both read from the low close camera. Second bench outside the main crop. |

## What changed and what passed

- A first approach pier obscured the fountain and climb. Moving the entrance and basin let the eye see the stair through the shop arch. A ray to the upper landing then struck the visible rear arch at 5.152 m while passing collision. Raising the spring 210 mm cleared both. The probe to the crest tests open air just above the landing. It cannot establish that the palace is visible.
- The walking test passed while a separate standing box failed at the second seat. Moved the seat out and rotated the gauge into each user's own frame. All nine destinations, including two seat approaches and two water users, and four continuous corridors pass on visual and collision geometry. The four users were tested individually. No animation or simultaneous crowd test.
- [Shop joins](row.jsonl) • 1,898,976 rays across the two variants, near, far and collision. Checked 1.444 × 2.194 m open door bores plus closed leaves. [Court](court.json) • 521,686 rays per stream. A first kerb section reached 82.56 mm and silt entered the level seat zone. The revised worst section is 76.03 mm and the 5 m radius around the final cistern is flat at 31,428 points. The channel falls 33.99 mm over 29.28 m. Collision bridges this narrow channel. Both connections and water effects remain open.
- The assembly costs 598,110 near, 73,576 far and 11,580 collision triangles across 91 placements. Reduce the pot and leaf cost before repeating this decoration at city scale. The reverse view exposes the test boundaries. The near gate needs adjoining fabric and the long walls need a bearing and roof check.

## The site conflict

[Four constrained searches](fit.json) used the proposed shore and relief. The current 151.03 m² plot cannot hold even the 153.6 m² main hall. A 35.2 m joined frontage with an arch needs a new block edge. Looking through the passage towards the surveyed first step gives a candidate with the basin 20.8 m from its draft centre. It cuts into Two Lanterns, Canal05 and Canal09. The floor would require cutting into a protected southern strip. The trial stair is 12.33 m short of the real first rise and conflicts with Cardruhn. Reject transplanting it. Aiming straight at the palace instead leaves about 4 m of obstruction at the back of the vault.

**Next experiment** • Keep the surveyed stair, fort road, southern boundary and demonstration reserve. Try the shop return folded around one corner, with a shorter vault. Draw the usable lower climb through the passage and the palace above the tile line. Require zero intrusion into protected plots and paths, a supported entrance at actual grade and a clear view in both streams before revising the block plan. Repeat grey and textured views with the matching generated study, including the high and low approaches.

## Reproduction

Prepare the [workshop environment](../../../workshop/). Run from the repository root with the game profile, materials and Recast available.

~~~sh
python cities/thorn/workshop/market/merchant_row.py
python cities/thorn/workshop/market/court_check.py
python cities/thorn/workshop/market/plot_fit.py
python cities/thorn/workshop/market/merchant_corner.py
~~~

The first three commands print the joint, channel and site evidence. The last rebuilds the four images and corner.json in this folder.
