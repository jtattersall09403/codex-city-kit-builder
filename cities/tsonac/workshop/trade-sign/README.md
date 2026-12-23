# Sap seller’s hanging and lamp

The visible trial puts a double-faced trade disc at the edge of a pedestrian stall. A dedicated four-pin block receives the beam. A short iron arm with three through pins holds the shared six-pane lamp close to the wall and clear of both views of the disc.

| Day | Same lens, grey | Forced mid |
| --- | --- | --- |
| ![Sap seller fitting](near.jpg) | ![Collision-free hanging shapes and lamp case](grey.jpg) | ![Reduced detail at identical range](mid.jpg) |

[From the other approach](reverse.jpg) · [Receiver and chimes](fixing.jpg) · [Single wick at night](night.jpg)

Only the two [kit fittings](../../../../kits/arnesian/trade_sign.py) export. The [test gauges](gauge.py) stand in for the native arm, two ties, two painted discs, bone chime and host masonry. The painted silhouette illustrates the owner’s subject, an ochre drop above a clay bowl. The staged project lacks the winning mesh and texture files. Retain the approved native art and carrier at installation. Discard the entire gauge.

## Service bindings

[Programme](../../authority/programme.json) · [Native keys, texture sets, marks, source revision and file hashes](native.json)

| Required host | Native woven disc | Attachment |
| --- | --- | --- |
| Sap seller | Sap | Stall. The matching reed-mat banner is a separate pending hanging. |
| Tree-Minders’ Hall | Spells | Pupil’s stall. Reserve the door for the pending Sisei-Xul banner. |
| Gam-Meesh’s forge | Smith | Front post. Measure that post directly before fitting a beam. |
| Lower market | Trader | Carvers’ stall. Bunting has its own suspension. |
| Quay House | Lodge | Door, visible from the quay |
| Carver’s yard | Trader | Trading front |

Six complete native sets would use 36 references. Refit each exposed beam end to the actual substrate with the game’s signhang placement, confirm each frontage within 10 m of its service, then carry the final poses into kit records exactly once. The two Xanmeer banners, hunters’ hide and way totems have separate fixtures. The native ledger identifies the reed candidate from the catalogue base and sap index. Its bind remains off.

## Measurements

At 70 units per metre, the game’s test beam bounds at 0.60 give 1.217 × 0.189 × 0.154 m. Nominal discs at 1.69 give 0.802 m diameter and 0.104 m depth per face. The gauge shows the exposed rope portions, 440 mm apart. The disc sits 120 mm below the arm, with its outer edge 20 mm inside the tip. The native rope runs on inside the paired backs. The inner chime starts 50 mm from the beam root.

- Each packed cut passes four end-grain rays into the socket with at least 35 mm embedment. The minimum required is 30 mm. Seven pin axes reach 140.7–146.3 mm beyond the host face. The first tie trial entered the inner rim by only 3.1 mm on one side. Extending the exposed gauge into the disc by 25 mm gave 27.4–34.2 mm grip and 14–18.4 mm in the arm.
- At 3.06 m beam top, a transverse sweep in one-degree steps from −15° to +15° bottoms at 1.973 m. The 2.90 m control drops to 1.813 m and fails the 135-unit head check. This is a clearance test for a static sign. Reserve the 1.4 m wall verge. The adjoining 1.8 m wide, 2.334 m high route clears visible and collision triangles. Shifting it 1.13 m towards the wall produces hits in all streams.
- Four rays aimed at the disc from eye level at ±4 m and ±20 m along the approach reach the target from each station at both cuts. Retest actual mark recognition, crowding, banner swing and terrain after placement.
- The original long stock bracket placed the lamp across the near approach. Shortening the arm to the 422 mm wick offset keeps the socket, three chimes and emblem visible together. Only the lamp has an emitter. The night image uses an offline diffuse point with a 234 mm source core and luminous glazing. The receiver casts a hard shadow. The reverse approach hides much of the lamp behind the sign.

## Reproduction and cost

Run from the repository root with shared material maps, the Skyrim SE writer in NIF_WRITER and the downstream project on PYTHONPATH for tools.navmesh.nif.

```sh
python -B tests/test_arnesian_trade_sign.py
python -B cities/tsonac/workshop/trade-sign/trial.py work/Stone/materials --out work/TsonacSign/new
```

[Report](report.json) includes both packed cuts and the two fittings reopened from temporary SSE files under the existing diagnostic namespace. The receiver uses 648 / 140 triangles and the lamp uses 2,560 / 504. Near collision has six boxes on layer 1. Mid has no collision. The six-pair stress row at 3.2 m pitch submits 30 shapes, 19,248 / 3,864 triangles and 36 near boxes before culling, excluding all host and native hanging costs. Against reopened shape bounds the 512-unit test radius reaches five lamps on ten shapes per cut, over the limit of four. At 256 units the peak is three. Full street lighting, shadows, installed textures, native collisions and engine timing remain open.
