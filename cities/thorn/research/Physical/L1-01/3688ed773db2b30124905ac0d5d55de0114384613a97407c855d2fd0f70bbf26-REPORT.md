# Mature rice and ordinary ivy: separate atlas proof — 21 Dec 2026

This small regression experiment integrates the actual 63-root rice22 stock and 16-root reserve variant with the independently developed dual-material pipeline. Source changes are scoped to the stock's atlas reference and the sheet filename prefix. No city layout, geometry, new grade, artefact or game project edit.

The actual field coupon was rebuilt under the exact earlier keys, transforms and source; an actual alternate crop and original civic `Ivy` constructor were added at isolated diagnostic offsets outside the field. A separate ivy-only atlas was rebuilt. This is a native transfer/coexistence experiment; the extra comparison stocks are temporary diagnostic offsets, not authored field locations or proof of plant bearing on that site. No fresh art or stills were needed because exact verified geometry, near source maps and visual inputs remained unchanged.

## Actual output and tests

- Exact near and mid triangle/normal/UV stream bytes of FieldCross, FieldContext, Saltrice and ThornSaltrice match the prior physical review, with only the latter two material labels renamed from leafcards to ricecards. All original six field placement rows (two context and four rice patches), hulls and sockets unchanged. Newly added actual Ivy keeps exact geometry/hulls/sockets and complete native NIF bytes with/without ricecards selection.
- Reused the previous culvert crop clearance tests. No transformed rice triangle enters the protected way or ditch. Root penetration and maximum height/bounds identical. Reserve-constrained 16-root alternate retains nearest distances 0.62324/0.82272 m near and 0.63322/0.80993 m mid for two 0.48 m native-plant radius reservations.
- Actual export via newly compiled SSE writer `f1d0e86...` and independent game-side decoder; same position, UV, normals, RGB, tangent, shape, vertex and triangle metrics as prior isolated proof. Cutout alpha 4844 threshold 127, double-sided shader flags and exact distinct normal/diffuse names checked. Zero collision for each foliage piece, no native FLOR, no pickup/harvest or runtime verification.

| Native stock | Near tris / bytes / shapes | Mid tris / bytes / shapes |
|---|---:|---:|
| Saltrice 63 root, 4 instances in coupon | 2,520 / 202,003 / 2 | 1,260 / 89,227 / 2 |
| ThornSaltrice 16 root, alternate | 640 / 52,227 / 2 | 320 / 23,427 / 2 |
| Ivy original constructor | 970 / 57,791 / 2 | 218 / 15,930 / 1 |

- Regenerated all four ricecards source PNGs via renamed sheet generator; each exact prior input digest preserved, byte-identical to the previously staged mixed-toolchain sheet. Original leafcards source maps independently linked read-only, not modified. The actual mixed material DDS payloads from the prior native toolchain proof were linked read-only and decoded again here, verifying original map hashes, format/dimensions/chains and both full alpha-test masks.
- Both sheets have independently named BC3 diffuse and normal maps, size 5,592,560 bytes each. Rice 967,619 and ordinary leaf 1,532,018 native texels covered, zero source/decoded alpha-test differences.
- The initial attempted full byte comparison against old isolated `leafcards.dds` failed. New rice-specific mip protection changed precisely 33/80/45/17 bytes at 128²/64²/32²/16². The 2048²–256² and final 8²–1² payloads are byte-exact, as is the whole rice normal DDS. Native coverage rises at 128²/64²/32²/16² from 3777/947/244/67 to 3788/950/253/73. This difference is measured in the proof. Rice final 2² and 1² are still empty. No game cutover, scene-level distant silhouette or actual engine mip-selection proof.

See `results/proof.json` for independent mesh, atlas, sheet, compressed mip and source hashes. `initial-mip-refusal.log` records the failed over-strict first comparison and `run.log` records the successful scoped comparison. The original rice visual failure evidence remains unchanged. Native/performance, soil and visual-density limitations from previous reports remain; grade unassigned.

## Integration map
- `source/saltrice_stock.py` → `kits/thornmarsh/saltrice_stock.py` (actual stock generator); `mature` now calls existing `leafcards.sprig(..., material="ricecards")`. Use the actual existing older `rice` constructor to recreate opaque proof, retain earlier experiment source frozen. There is no live city registry placement yet. Choose explicit ricecards support at worksite construction.
- `source/ricesheet.py` → `kits/thornmarsh/ricesheet.py` (same deterministic art, independent ricecards filenames). To author separate material maps use `python kits/thornmarsh/ricesheet.py <prepared-site>/materials`; never copy into leafcards names. Worksite/setup/build integration must prepare the maps before exporting a rice-enabled city, decide when to regenerate based on source hashes, and set `KIT_PROFILE=game KIT_LEAFCARDS=1 KIT_RICECARDS=1` only where both sheets are used. Native paths under the shared Gideon texture folder are allowed reserved unique stems. 
- `source/mixed_proof.py` → evidence source directory (NOT a new common pipeline). It compares against the actual retained rice22 atlas, the existing field stock generator and a separate regenerated Ivy reference. Package this directory under the rice experiment proof, alongside the named previous experiments. The two earlier technical archive source modules and exact prior material pipeline staged hashes are inputs. The scratch output is transient; publish only proof.json, README, source and short logs.

## Re-run
Preparation uses previously reviewed rice22 (exact near/mid atlas proof, regenerated from source if archives omit binaries), previous mixed-material stock directory with actual generated source maps + DDSs (re-run its published proof if unavailable), actual writer and game decoder, preserved original material index from prepared workshop site. Execute from city root with module import precedence:
```sh
PYTHONPATH="$MIXED/source:$RICE_MATERIAL/flat:$RICE22/source:$RICE21/source:$FIELD_SOURCE:$FIELD_EXPORT_SOURCE:$GAME_PROJECT:$CITY/cities/thorn/workshop/market:$CITY/kits/thornmarsh:$CITY/kits/blackwood:$CITY/kits/core:$CITY/kits/materials:$CITY/work/Thorn/src:$CITY/review:$CITY/tools:$CITY/targets/skyrim-se" \
KIT_PROFILE=game KIT_LEAFCARDS=1 KIT_RICECARDS=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 SOIL_PLAN="$CITY/cities/thorn/soil.json" \
python "$MIXED/source/mixed_proof.py" --out "$MIXED/fresh-output" --previous "$RICE22" --paired "$RICE_MATERIAL/stock-mixed" --writer "$RICE_MATERIAL/nifwrite"
```
Once merged into real workshop paths, the staged flat source directory can be replaced by the prepared merged paths, with verified source digests. Replay prior native and geometry receipts separately; its staged atlas and previous compressed textures must remain available. Do not copy transient meshes/map PNGs or DDS files into Git; reconstruct via their exact recipe, and keep necessary readback proof.

Next: polish botanical silhouettes from the actual mature crop study with thinner grains, angular variance, improved rooted leaf separation, then field-level aggregate/LOD transition with visual checks and material duties. Native source selection/coexistence now demonstrated on actual crop stock; whole-city placement, runtime native actor harvest, visibility, scene-wide alpha-aware pipeline and far crop treatment still open.
