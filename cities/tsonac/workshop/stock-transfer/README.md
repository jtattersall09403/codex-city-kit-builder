# Full Arnesian stock · SSE readback

The [source pack](../pack/report.json) contains 29 named pieces in 42 display placements. The [transfer receipt](report.json) covers **58 reopened NIFs**, 23 complete texture pairs and all 42 placements at each cut. A second export produced the same receipt byte for byte. The only trade sign pieces in this registry are the fixed receiver and lamp. The test beam, chime, discs, workstation envelopes, lifted block and pose gauges remain outside the export.

## Measured cost

| Whole stock | Near | Forced mid |
| --- | ---: | ---: |
| Unique triangles | 152,109 | 28,638 |
| Unique shapes | 136 | 133 |
| Bound NIF bytes | 7,370,115 | 1,811,268 |
| Triangles including repeated placements | 189,007 | 34,960 |
| Submitted shapes including repeated placements | 188 | 184 |
| Placed collision triangles | 4,800 | 0 |
| Reachable texture pairs | 23 | 22 |
| Compressed mip payload | 243,270,552 bytes | 234,881,904 bytes |
| Payload after dropping the largest mip | 60,818,328 bytes | 58,721,136 bytes |

The 289 unique collision boxes produce 400 placed boxes. The near crane contributes 35,243 triangles, the landing and raft 19,709, and the forge 9,709. These exceed the shared 8,000-triangle advisory for a four-metre piece. The 512-unit light test finds one emitter and five affected shape instances on each cut. These exhibits are deliberately separated for measurement. The [dense six-lamp test](../trade-sign/) found five overlapping lights. Recheck actual grouped streets with their neighbours.

## Faults and corrections

- Setting the preview override alone left all stock variants on the borrowed **street** setting during export. The [registry](../../../../kits/arnesian/stock_arnesian.py) now adds an anchored rule for these exhibit names in its generated recipe. The transfer checks that every variant selects **tsonac** at unit strength. The original Thorn plan remains unchanged.
- The first combined recipe omitted the West Way head’s runoff. Adding its five coping-joint sources changed only the two WatchHead NIF digests. The remaining 56 digests held. The [gate study](../high-gate/) uses a stronger damp finish at 1.42.
- All 21 borrowed map sets match their shared colour, normal and roughness source digests. The two local sets, freestone and patina, resolve under Tsonac after rebinding. Both pigments use freestone. Shared basalt resolves under Gideon. The [palette builder](palette.py) compressed 21 sets at 2,048 pixels and two at 4,096 pixels, oldstone and splash. The reader decoded BC1 colour and BC3 normal plus specular top levels, verified mip counts and full payload sizes through 1 × 1, and checked both texture slots in every shape. Mid omits moss. The second freestone compression also reproduced the first pair byte for byte.

## Transferred geometry

The [check](stock_transfer.py) compares decoded indexed positions, UV winding, normal quantisation and every linear RGB byte with the packed source. The largest near and mid positional errors are 0.000033 and 0.000027 game units respectively. Local collision corner drift stays below 0.000257 mm. Static collision is on layer 1. The reader validates the original writer shaders before rebinding, and checks unchanged non-texture blocks and collision afterwards. Temporary mesh lookup uses a local directory link for the reader’s fixed Gideon search path. The actual rebound files sit under Tsonac.

The gate, trade and buried tests run again on the decoded near, mid and collision triangles. Shifted control prisms hit the intended obstacles in all three streams.

- West Way clears six steps and landing regions with 3.19 m minimum central headroom. The minimum beam overlap is 6.55 mm over 1,798 near samples. Collision holds the 170 mm risers. The maximum sampled near change is 179.985 mm.
- Four approach and service prisms clear each market setting. The lowest visible sampled headroom is 2,240.83 mm. Market returns, lintel backing and footings have at least 11.45 mm overlap.
- The Ayleid passage clears the centred 1.8 × 1.63 × 2.334 m prism. The lateral and overhead controls both intersect stone.

This exercise measures stock and complete display submissions before culling. Installed navigation, actors, light records, portal visibility, object LOD, actual texture residency and frame time remain open.

## Rebuild

Prepare the [registered pack](../pack/) with its generated soil plan, local mineral overlay and source maps. Set NIF_WRITER to the v3 writer, include the project providing tools.navmesh on PYTHONPATH and point SHARED at the original shared PNG directory. Use a fresh scratch directory for the DDS cache. The reader removes all temporary NIFs and the overlay on exit. Keep binary files in scratch.

~~~sh
python -B cities/tsonac/workshop/stock-transfer/palette.py "$PACK" "$TEMP/dds"
python -B cities/tsonac/workshop/stock-transfer/stock_transfer.py "$PACK" "$TEMP/dds" "$SHARED" "$TEMP/transfer.json"
python -B tests/test_tsonac_stock_transfer.py
~~~
