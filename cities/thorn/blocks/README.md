# Thorn · the stepped city

![Generated interpretation of the larger plan](../concepts/district-study.png)

[Study prompt](../concepts/district-study.txt) · Images supplied in order were the massing below, the selected overview, merchant street and daylight market. The generator moves the stele across the stair axis, crowds the eastern channel and changes the water edge. Use the measured plan for position and preserve the broad layered palace in the selected overview.

![Oblique massing from the revised ground plan](massing.png)

[Owner's overview](../concepts/overview.png) · [Merchant street](../concepts/merchants.png) · [Daylight finish](../concepts/day-market.png) · [Physical market trial](../research/Physical/restart/)

This is the working proposal. The model uses the parcel shapes below and proposed storey heights. It tests skyline, street spacing and relative scale. Roof details, the pile houses outside the wall, ships and planting are illustrative. Terrain in this diagram is a simplified shelf cut to the measured shoreline. The actual two climbs have [separate grade evidence](../terrain/revision/).

![Ground plan with occupied plots, courts, route bends and connections](district.png)

| Measure | Previous | Working proposal |
| --- | ---: | ---: |
| Mainland bounding width | 95 m | 155 m |
| Mainland bounding depth | 111 m | 134.8 m |
| Mainland, bridge and island combined | 10,489 m² | 15,710 m² |
| Plot area | 5,638 m² | 7,489 m² |
| Street blocks | 15 | 45 |
| Named outdoor spaces | 27 | 51 |

## Reading the composition

- The road from the detached fort now enters the western quarter before reaching the old inner toll. The old keep and smith yard face this route. The [road trial](../terrain/revision/) preserves 131.77 m from fort to toll. Its exterior segment is 69.84 m. Keep the large Hist outside the curtain on the approach side.
- A timber and tiled run turns around the shared cistern. Place the amber gable at MerchantHall, give each adjoining shop a door, and keep the rill visible under the occupied arch. Check the reverse view over the water carriers towards the terrace. The [cistern sample](../research/Physical/restart/cistern.jpg) tests the two spouts and seats.
- Enter the wider grain market off axis. The planted stone stele stands 6 m to the west of the stair centreline. Leave the removable Cardruhn reserve and demonstration apron clear. Track the 96 rises to the hearing terrace. The top fork serves the Vicecanons, Riana and the palace. Verify which towers remain visible from standing height.
- Eastern curved lanes gather round a pool leading to the blue crowns and one gold dome. A separate grain route reaches the weigh yard and water gate. Follow the bridge to the boatman and turn north for the Ulvarys counting-house and private berth. Keep skiffs beside the low reed row. The southern side of the concept shows water over the surveyed field road. Put the waterside work on the eastern bank and keep the [Coldbrine connection](../fields/) through the paddies.
- Preserve all 48 existing city identities. The 64 envelopes include 15 attached returns and one integral gate pier. A return inherits its parent's custody. Subdivide long or bent envelopes into joined runs with usable room depth. The [authority check](../authority/) still covers both sites. Nothing here establishes extra inhabitants, a new office or permission for a flag.

## Evidence and unresolved work

[District data](district.json) partitions 7,488.81 m² of plots, 940.45 m² of wall and 7,280.60 m² of public space. The footprint test allows less than 0.00001 m² of gaps or double counting. Every parcel has at least 5 m summed public frontage. The public plan survives a 1.2 m inward buffer as one component. Both berths touch public ground and end over water. Field paths, supply lines and saltrice plots are tested separately.

These are plan checks. Resolve the acute palace tail, split awkward returns, check the real merchant vista, adjust the heights on the shrine loop, fit the 0.219 m crossfall at the new west gate and register the stilt annex and Hist protection before assembly. Model the gate wall thickness and the hearing apron. Test each change in elevation, real door and bearing against actual rooms and outdoor routes. An isolated market section has passed physical tests. The entire city needs its own verification.

From the repository root with the workshop dependencies installed run

~~~sh
python cities/thorn/blocks/district.py
python cities/thorn/blocks/test_district.py
python cities/thorn/blocks/chart.py
OPENBLAS_NUM_THREADS=1 python cities/thorn/blocks/massing.py
python cities/thorn/authority/check.py
python cities/thorn/fields/test_network.py
python cities/thorn/terrain/revision/test_relief.py
~~~

The [earlier plan](plan.png) and blueprint files remain available for comparison and the legacy identity check. Start all new work from district.json.
