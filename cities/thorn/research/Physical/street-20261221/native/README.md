# Third pass · standalone Skyrim SE proof for wall stock and six exterior trials

No plugin, deployed files, packing, game activation, rendered transition or object/world LOD. These are twelve unscaled stock references with the near and mid files read back individually. Inputs are the three game-profile atlas triplets identified by SHA-256 in readback.json. The wall rig includes other furniture and a test wall. Only the six new wall fittings were exported here. The two bay rigs each exclude the test platform. Narrow34 uses a 3.4 m portal and 3.2 m blade and reed bays.

| Rig | Near triangles / shapes | Mid triangles / shapes | Near collision triangles | Near / mid bytes |
| --- | ---: | ---: | ---: | ---: |
| Six wall fittings | 6,407 / 24 | 1,696 / 22 | 0 | 274,656 / 115,636 |
| Standard exterior | 7,634 / 16 | 3,412 / 15 | 576 | 415,428 / 205,867 |
| Narrow exterior | 7,518 / 16 | 3,364 / 15 | 576 | 411,628 / 202,763 |

One piece reaches 3,358 near triangles and one material reaches 1,960. Both are below workshop packing candidate limits of 40,000 and 6,000 respectively. This says nothing about grouped cost, culling or measured frame time. Each near bay set has 48 box hulls on layer 1. Mid files intentionally have no collision. The wall host must carry collision and preserve the projection volume of each attachment.

read.py uses export.bake with interior soil for all fittings, dres for blades, reed for reed eaves and street for portals. These are offline proof presets. packcheck.decode verifies SSE version 100, indexed BSTriShape material identity, shader properties, diffuse and normal texture paths, transforms and collision. The established writer names shared texture paths under Argonia/Gideon. No DDS content or runtime availability was checked. Comparing decoded indices against all source corners after float32 conversion to game units gave zero maximum position error, normal component error below 0.003922, wrapped UV phase error below 0.000972 repeats and no flipped or collapsed UV triangles. All painted RGB bytes matched. Hull corners differ by at most 0.000117 mm in a bidirectional nearest-point comparison.

sockets.py compares the authored local sidecar stations with surfaces from decoded NIFs. NIFs themselves do not carry the socket records. All 754 bronze wall pin rays crossed Y zero on both cuts combined. Each of 29 pins has a central ray and twelve at a 9 mm radius per cut. The peg and hook endpoints lie within 2.29 mm of a visual surface. The centre of the drying bar lies 49–53 mm inside its round profile. These are empty display fittings with no gameplay binding. Passage tests use 153 upwards rays starting at Z 1 m and 135 horizontal rays from Z 0.10 to 2.09 m. Visual openings exceed 1.49 m and 2.59 m in both cuts. The same rays at Y 0.045–0.345 m hit the collision openings on both widths. They measure at least 1.49999 m and 2.76749 m across the two designs.

**Repaired rear edge.** In the previous cut both blades missed 15 lateral and 17 upward rays at Y 0.345 m. The revised two blades and two portals each give 288 complete width or overhead samples on the original grid through Y 0.345 m. The readback retains the new hulls. This does not establish continuous traversal or gameplay. The standard exterior removes 244 near triangles compared with the second pass, while the narrower variant adds 200. Both add one near shape, two mid shapes and 24 collision triangles per lineup. Mid triangle counts increase by 156 and 316 respectively. Verify those changes in context before choosing stock.

## Replay

Use the prepared workshop and Argonia project on PYTHONPATH with workshop dependencies, KIT_PROFILE=game, OPENBLAS_NUM_THREADS=1, SOIL_PLAN set to the absolute Thorn soil.json and NIF_WRITER set to the built workshop nifwrite. Use a fresh result directory. The three input folders must be named atlas and their parents furniture3, Standard and Narrow34 respectively. NIF files are scratch products. The two JSON files record the digests and numeric comparisons.

```sh
python -B read.py "$WALL/atlas" "$BAYS/Standard/atlas" "$BAYS/Narrow34/atlas" "$OUT"
python -B sockets.py "$OUT"
```
