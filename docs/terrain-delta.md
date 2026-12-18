# Measure the terrain patch Gideon will need

The city's own landform is a placeholder drawn from a 600 metre map. The downstream world has its own generated ground. This page says where that ground lives, what could and could not be read from the checkout, and how far the two are apart. Nothing in the city was changed for it. The figures below are an **estimate from a local trial**, not the pinned heightmap.

## Where the real ground is

skyrim-argonia builds one heightmap for the province with `python3 -m tools.newworld.terrain`. The standing build is `20261111T100156Z`: 6849 by 5761 float32 samples in game units, one every 128 units, north-up, water at 0, north-west corner at world (-442368, 360448). `newworld/sources/ground_base.json` pins it by SHA-256 `11e61844…`. It is written to `out/newworld/terrain/heightmap.npy` and copied to the project's private bucket. Neither is in a clone: `out/` is untracked and there are no LFS objects. The bucket read was refused to the review session. `newworld/sources/ground_patches.jsonl` is empty, so no local patch touches Gideon yet. The relief layer that adds hills over the base was still being built and is not included.

The owner can settle the exact answer with one small file. Rows 2670 to 3015 and columns 1383 to 1727 of the standing heightmap cover the survey square with eight samples of margin.

~~~sh
python3 -c "import numpy as np;np.save('gideon-window.npy',np.load('out/newworld/terrain/heightmap.npy',mmap_mode='r')[2670:3016,1383:1728])"
python tools/terrain_delta.py gideon-window.npy --origin -265344 18688 --anchor -242503.7 -450.6 --watch 159.45 -193.68
~~~

The origin of a window is the full origin moved by 128 units a column east and a row south. The anchor is Gideon's row in the place table. `--watch` is the project pin of South Watch in metres from Gideon. The tool registers with the staging transform, world = anchor + 70 × (east, north), and samples on the world's own LAND points. It writes `terrain-delta.json`, `terrain-delta.jpg` and `terrain-water.jpg` to work/Gideon/Review.

## What the trial is

The recipe and every input it names are tracked, so the ground was regenerated in a private copy of the checkout at 2ad3c04e. The water mask comes from the Project Tamriel map at 5.85 metres a pixel. Places, their terrain needs, regions and roads come from the database tables. Three things differ from the standing build. The window is 25 map cells square around Gideon, so the seeded relief noise is a sibling of the real one, not the same. Ground held for built places such as Helstrom was switched off. The code is today's, not that of 11 November. The place-shaped ground and the water are the recipe's own. Natural ground between them can differ from the pinned build by a metre or two.

## What the world does at Gideon

* The place table marks Gideon `on_water`. The recipe therefore gives it **no flat pad**: “stands on stilts, no pad”. The pin itself is 0.1 metres under water. 3,718 m² of the ground inside the curtain, 24 %, is world water.
* Giovesse gets an 80 metre rise and a 60 metre pad at its project pin, 13.3 metres above water. That pin is 44.4 metres from the city's castle, at (119.1, 35.4) against (125.0, 79.4). The mound's skirt runs under the north-east curtain, so world ground reaches 14 metres where the city street is 2.6.
* South Watch gets an entrance cut into a 10.5 metre mound at its project pin, 30.0 metres from the survey position. The project variant already moves the watch there.
* Channels follow the province map. The city's follow a closer screenshot. The main estuary and the eastern cuts agree in kind and differ in line everywhere.

## How far apart

City minus world on 1.83 metre samples. Change is the share more than 0.5 metres apart. Fill raises the world to the city, cut lowers it.

| Area | m² | Change | Mean | Median | 95th | Max | Fill m³ | Cut m³ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Inside the curtain | 15,515 | 82 % | 4.78 | 3.83 | 11.43 | 12.88 | 44,786 | 29,309 |
| Civic hill terrace | 3,548 | 98 % | 8.25 | 9.21 | 12.21 | 12.80 | 29,081 | 190 |
| Lower town | 11,967 | 77 % | 3.75 | 2.80 | 11.25 | 12.88 | 15,705 | 29,119 |
| Curtain band, 12 m either side | 10,777 | 84 % | 4.57 | 3.28 | 11.65 | 16.43 | 9,096 | 40,149 |
| Quay and Saxhleel water | 12,639 | 78 % | 1.71 | 1.21 | 4.84 | 6.88 | 4,155 | 17,421 |
| Giovesse, 80 m | 20,112 | 91 % | 6.67 | 7.02 | 13.60 | 18.05 | 8,852 | 125,260 |
| South Watch at its project pin, 40 m | 5,036 | 92 % | 2.55 | 2.44 | 5.36 | 7.18 | 7,466 | 5,362 |
| Roads beyond the gates, 6 m either side | 8,339 | 85 % | 3.65 | 1.32 | 11.62 | 16.56 | 4,977 | 25,495 |
| Twyllbek gardens | 1,531 | 20 % | 0.49 | 0.07 | 3.30 | 5.07 | 68 | 683 |
| Whole 600 m square | 359,726 | 87 % | 3.22 | 2.74 | 8.28 | 19.08 | 461,567 | 696,782 |

Water: over the whole square 44,300 m² of city ground stands on world water and 72,742 m² of city water lies on world land. At the quay 2,066 m² of city water is world land, and the world's bed there has a median of 2.2 metres against the city's 3.4.

## What the patch has to do

The whole-square row overstates the work. Outside the built places the city's ground is only scenery and the world's own can stay. The patch is the places and what joins them, roughly 60,000 m² spread over the 11 by 11 cells the square touches.

1. **Move the castle mound.** This is the largest item. Either the Giovesse pin moves to the city's castle and the old rise is cut away, about 125,000 m³ in the 80 metre disc, or the castle is carried to the world's mound and loses its authored road. [Staging](argonia.md) keeps the castle, so plan for the cut and for an 18 metre mound under the keep with a 13.2 metre hamlet shelf.
2. **Make the island.** Raise a walled plateau at 2.6 metres where the world has water and low mud, and cut the north-east quarter down from the old mound. The curtain needs ground or water at its foot all round: the wall foot goes to 1.6 metres below water.
3. **Build the hill.** 29,000 m³ of fill for the 11.3 metre terrace. Its retaining walls are city meshes, so the LAND only has to stay under them.
4. **Dredge the west.** Water to at least 3.4 metres deep under the quay, the moorings and the nine lodges, with the channel beside the quay clear. Two mud ridges rise just above the tide.
5. **Carry the causeways.** The south causeway, the east bridge and Castle Road cross water the world does not have in those places. Their abutments expect 2.6 metres.
6. **Seat the watch** on its bank at the project pin, 7.2 metres at the tower, with open water to the west.

`ProjectDraft/LAND.npz` from the [transfer](argonia.md) already holds the city's heights on the world's samples with a blend weight. It is the natural body of the patch. Expect to keep its shore line and to ease it into the world over more than its 26 metre margin on the north-east side.

## Required patch and blend

The owner's question is narrower than the square: only the ground the built work stands on, eased into the world. The tool reports it as `required` and draws `terrain-required.jpg`. These figures are still from the locally regenerated trial terrain and not the pinned heightmap. Rerun them on the real one.

The footprint is the curtain and everything inside it, the Giovesse boxes with the mound above 6 metres and its hamlet, the watch and its bank, the gardens, causeway and bridge seats, and the five outbound ways with 5 metres either side. Where the city is dry the world must take the city's height. Where the city is wet (quay, moorings, lodges, boardwalks and the wall foot) the world only has to be at least as deep, so those samples count cut and never fill.

| Part | Area m² | Changed over 0.5 m | Mean m | 95 % m | Max m | Fill m³ | Cut m³ | Water added m² | Water removed m² |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Ground required | 34,938 | 28,505 | 4.03 | 11.24 | 13.81 | 74,412 | 66,261 | 0 | 5,999 |
| Water required | 9,596 | 4,838 | 1.53 | 4.59 | 16.56 | 0 | 14,655 | 1,742 | 0 |
| Blend skirt | 63,543 | 50,673 | 3.00 | 9.38 | 14.50 | 33,459 | 157,027 | 4,230 | 3,133 |

Together that is 108,100 m², three tenths of the square. Of the 9,596 m² that must be water, 7,854 m² already is and 1,742 m² of world land has to be dredged.

**Span, do not dam.** A piece of required ground of 500 m² or less that stands on world water and touches required water stays water, and the skirt may not raise the water it joins. Two pieces qualify, 435 m² together: the way off the east bridge, where the world's river runs 25 metres east of the city's and filling it left a shard of land north of the bridge, and a channel under the south way at the edge of the square. Both need a longer span or a culvert downstream, about 20 metres more at the east bridge.

**Skirt rule.** From every footprint edge the skirt reaches 6 metres for each metre of difference there, never less than 8 and never more than 60. Inside it the change is the membrane between the required difference at the footprint and none at the outer line, with both creases rounded, so there is no step at either end and two works closer than their skirts ramp into each other. The rule gives a mean added gradient of 1 in 6 (9.5°) until the cap. A 16 metre difference at the cap is 1 in 3.75.

Measured on the trial, the skirt averages 43 metres wide. Its added gradient has a median of 0.14 (8°) and a 95th percentile of 0.30 (17°). 4.0 % of it is steeper than 1 in 3. The steepest samples, up to 3.0 beside the footprint and 0.9 beyond two samples from it, are not the rule's doing. They lie east of the curtain where the trial world cuts a river 14 metres straight down through the Giovesse pad, so the required change itself jumps by 14 metres between neighbouring samples.

About 107,000 m³ of the skirt's cut, seven tenths, is the world's Giovesse rise above 6 metres, and 56,600 m³ of the ground cut lies in the same north-east quarter. The rise sits 44 metres from the city's castle and inside the skirts of the castle, Castle Road and the north-east wall. Move the downstream pin onto the city's castle and most of that cut and of the ground cut goes away.

## Check the tool

~~~sh
python -m unittest tests.test_terrain_delta tests.test_macro
~~~

The tests place a known plane, a moved anchor, mixed cut, fill and water, skewed regions, and a terrace and two basins with their skirt, and a way that crosses a world river beside the city's own. Rerun the comparison whenever the survey landform, the anchor or the downstream base changes.
