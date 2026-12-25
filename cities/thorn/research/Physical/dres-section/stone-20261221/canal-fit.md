# Canal25 frontage and return screen

This tests a possible remap for a future Dres section. The current atlas still references the compact city. No placement, access, binding or grade changes result from the screen. Run `OPENBLAS_NUM_THREADS=1 python -B canal-fit.py PATH/TO/HomeThorn_Canal25` from the workshop root with the generated room directory. Compare hashes in the output below. All distances are in metres.

## Host and use

In `blocks/district.json` and the byte-identical blueprint, Block 14 gives Canal25 one 123.829 m² principal plot plus two joined returns, 377.649 m² total. At +7 the three Dres bodies reach +15, +14 and +14. The 9.6 × 6.4 test floor occupies just 61.44 m², leaving 62.389 m² in the main plot and 316.209 m² across all three. The 8 m body can accommodate two nominal 3.4 m lifts with 1.2 m remaining. Each return would have only 0.2 m above two such lifts. Upper floors, structure and roofs need separate proof.

`authority/assignments.json` identifies private use. No owner, occupant, operator or service is confirmed. `integration/native-inventory.json` has one portal intent for all three parts and one historical single bed and household chest each. Preserve the existing wake and resident access zones. Reconfirm the household before allocating additional rooms or assuming separate tenancies. Native pairs, activation, lock, ownership, persistent contents, operating poses and runtime remain unresolved. A +7 gallery and return stair could provide private circulation, with a covered household drying court and cistern in the returns as study options only. No implied new service or inhabitant.

## Test against the actual survey edges

WestRim runs 12.3365 m on the host and WestPost another 9.6572 m, matching the registered 21.99 m combined frontage after rounding. Keep the corner. The base streets are only 3.6 m wide. OldKeep and its return face the south, Canal02Return1 the west. Return1 has only WestRim street exposure. Return2 reaches WestRim and UpperPass, facing Nine and its return and approaching Canal12 within 2.912 m. UpperPass is an ascent, so check final walking levels before deciding its windows. See the edge ledger below. Across entries give minimum plan separation, base and height.

The trial applies the 0.061 centroid taper from `blocks/massing.py` to the principal body. This is a conservative design check against the body alone. Decorative bands, adjacent tower solids, roof and wall intersections remain untested. Each transformed near and mid vertex and collision corner including Leaf is tested against all four inward half spaces at its height. The untapered podium is used below +7. Negative margins are penetrations. The old 50 mm setback passes the flat parcel check but exceeds the tapered southern envelope by about 80 mm. At 0.40 along and 0.60 back, the body fits with 470 mm minimum clearance but leaves inadequate landing depth.

Try **0.65 along and 2.25 back**, measured from the WestRim edge midpoint, positive along to the east and back to the north in a frame rotated +0.148890 radians. The centre becomes EN (−123.265647, −51.508738) at +7. Minimum clearance exceeds 0.552 m for all three streams. The hypothetical upper plate at 6.8 above the base retains only 391 mm minimum allowance, so an extra 380 mm outer layer could be tight. The threshold projection of 383 mm is from the legacy `house._wall` dimensions, independent of the measured room. The legacy exterior must be rebuilt and matched. The actual atlas top reaches 3.40293, 2.93 mm over the nominal lift. Inspect stacked contacts before copying it.

**Keep two south apertures and the centre entry in the first test.** They face a gallery, so account for new shade. The two west windows face WestPost but their socket rays at +8.73 travel 1.132 and 1.612 m to the tapered perimeter. Use deep splayed reveals or a purposeful open recess. East faces a 10.643 m return joint. The rear is against 12.521 m of curtain. Its solid cap reaches +9.34, leaving only 110 mm of the nominal +8.01 to +9.45 window band above it before battlements and towers. Test solid east and rear first. Retire the five corresponding daylight sockets and fixed glazing in both room and exterior. Screen higher clerestories separately. These directions assume the full plot envelope. The ray lengths measure only distance to that envelope, without guaranteeing daylight or a view.

Both return joints need explicit construction. Independent centroid taper opens the base seams by 316 and 371 mm at the first lift, before any applied bands. Keep shared wall planes fixed or bridge them purposefully. Verify actual bearing and closure on both sides of every junction.

## Entrance feasibility

WestRim's nominal +2.4 gives a 4.6 m rise. The prior plan audit measured terrain across the host at +1.204 to +2.620, Return1 at +1.168 to +2.535, Return2 at +1.100 to +3.867. These are ranges across parcels. Do not assume a flat approach.

A folded stair wholly inside Return1 could reach a recessed gallery at +7 without borrowing WestRim. In the same frontage frame reserve along 7.55–11.35, back 0.25–7.05. Two 1.60 m clear legs leave 0.60 m total for sides and divider. Put lower entry east and upper exit west. Thirteen rises per leg at 176.9 mm and twelve 300 mm goings consume 3.60 m between two 1.60 m landing zones. Connect the top landing west along a 1.60 m gallery with a deeper pad at the door. The three rectangles below are containment tests with shared landing area counted once in use. The bottom entry still needs the 0.25 m apron to the street, an opening in the podium and a real terrain connection. The 4.6 m difference between stacked front landings allows investigation of an undercroft. The rising leg needs a stairwell through the podium. Test headroom, wall thickness, edge protection, relief cuts, landings, actual nav, portal heading and door swing in section before adopting this option.

## Measured output

```
district.json 69fb6cabcd474f40b7e0d7dd067361ce8b4fd0e7c27671b59d88b30cd69c8fc1
room.json d84716b28955983bc3c49bcd6dabe009e79803bbfa210e3d4167cc93bf194a08
city.json 211505f86a6b76d15dcf054db2b01596bac71b3c73b33dba27357b17fc367648
city0.bin c8ad59231adcd99ace916af4e8ff6961650e6fb45b697ed8a57efea45173925d
city1.bin 141c60cbde265916b60076474e721775447151459edffdcf6b5e69cef3a36a40
legacy exterior [-46.00000000003161, -156.903, 0, 3.1415926536]
reserve roles ['household chest', 'resident access', 'single bed', 'wake']
walls [['WDW', 'WW', 'WWW', 'WW']]
Canal25 123.8287 m2 z 7 height 8
edges [('Canal25Return1', 10.6426), ('WestRim', 12.3365), ('WestPost', 9.6572), ('wall', 12.5206)]
across [('OldKeep', 3.6, 5, 10), ('OldKeepReturn1', 3.6, 5, 9), ('Canal02Return1', 3.6, 4, 6)]
Canal25Return1 112.9524 m2 z 7 height 7
edges [('Canal25', 10.6426), ('Canal25Return2', 10.05), ('WestRim', 11.0651), ('wall', 11.0327)]
across [('OldKeepReturn1', 3.6, 5, 9), ('Nine', 3.6, 6, 8)]
Canal25Return2 140.8682 m2 z 7 height 7
edges [('Canal25Return1', 10.05), ('WestRim', 13.1601), ('UpperPass', 11.3841), ('wall', 14.2258)]
across [('Nine', 3.6, 6, 8), ('NineReturn1', 3.6, 6, 7), ('Canal12', 2.9117, 15, 8)]
sum area, remainder 377.6493 316.2093
joint -117 width at +3.4,+6.8,+7 [0.31638 0.63276 0.65137]
joint -106 width at +3.4,+6.8,+7 [0.37095 0.7419  0.76372]
frontage midpoint and yaw [-123.1        -56.9948626] 0.14888994760949725
edge midpoints in output order [[-123.1, -56.995], [-117.0, -50.759], [-123.1, -46.845], [-129.2, -53.081]]
local 0 121953 rows [-4.8     -3.2     -0.19078] [4.8     3.2     3.40293]
local 1 42612 rows [-4.8     -3.2     -0.19041] [4.8     3.2     3.40293]
local hulls 2680 rows [-4.8   -3.2   -0.188] [4.8 3.2 3.4]
shift 0 0.05 centre [-123.582106  -53.780819]
0 edge minima [-0.08011  1.20581  2.95825  0.23659] outside >0.1mm 1411
1 edge minima [-0.08028  1.20488  2.9577   0.23567] outside >0.1mm 606
hulls edge minima [-0.08021  1.20494  2.95765  0.23561] outside >0.1mm 70
nominal corners 3.4 [-0.08021  1.20494  2.95765  0.23561]
nominal corners 6.8 [-0.21043  1.04936  2.82935  0.07491]
threshold to edge -0.333
shift 0.4 0.6 centre [-123.268119  -53.177568]
0 edge minima [0.46989 0.89183 2.44105 0.55058] outside >0.1mm 0
1 edge minima [0.46972 0.89089 2.4405  0.54966] outside >0.1mm 0
hulls edge minima [0.46979 0.89095 2.44045 0.5496 ] outside >0.1mm 0
nominal corners 3.4 [0.46979 0.89095 2.44045 0.5496 ]
nominal corners 6.8 [0.33957 0.73537 2.31215 0.38889]
threshold to edge 0.217
shift 0.65 2.25 centre [-123.265647  -51.508738]
0 edge minima [2.11989 0.88935 0.81551 0.55305] outside >0.1mm 0
1 edge minima [2.11972 0.88842 0.81497 0.55213] outside >0.1mm 0
hulls edge minima [2.11979 0.88848 0.81491 0.55207] outside >0.1mm 0
nominal corners 3.4 [2.11979 0.88848 0.81491 0.55207]
nominal corners 6.8 [1.98957 0.7329  0.68661 0.39137]
threshold to edge 1.867
arrival [-122.96481  -53.5143 ] 7.032
daylight -3.2 -2.946 to tapered perimeter 2.4377
load [-122.80624  -54.57147] 7.0
daylight 3.2 -2.946 to tapered perimeter 2.4377
daylight 4.546 -1.6 to tapered perimeter 1.4697
daylight 4.546 1.6 to tapered perimeter 1.9497
daylight 3.2 2.946 to tapered perimeter 1.7591
daylight 0.0 2.946 to tapered perimeter 1.5093
daylight -3.2 2.946 to tapered perimeter 1.2595
daylight -4.546 1.6 to tapered perimeter 1.1321
daylight -4.546 -1.6 to tapered perimeter 1.6121
stair inside True clearance 0.25 outside 0.0 bounds [-116.6793  -55.6277 -111.9127  -48.3392]
gallery inside True clearance 0.25 outside 0.0 bounds [-123.6711  -56.7921 -113.7916  -53.7635]
door landing inside True clearance 0.25 outside 0.0 bounds [-123.7304  -56.7921 -121.5548  -54.5324]
two flights, 13 rises each, rise 0.17692 total run per leg 3.5999999999999996
```
