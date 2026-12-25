# Native crops and the placement tools

Checked [Argonia f068089](https://github.com/jtattersall09403/skyrim-argonia/tree/f068089da2c99fcd1776626cef20f05d1c55f7cd) against workshop `87f20c53ace8a7a4868c0661e938e94f5044e1f3`. This is a repository cross-check. The installed plugins, winning game mesh, generated catalogue and Thorn shard were unavailable. No game or quality credit.

## Saltrice

| KoTM editor ID | Record | Local ID in project data | Ingredient |
|---|---|---|---|
| ArgoniaDomesticSaltrice01 | FLOR | unresolved | ccBGSSSE037_Saltrice |
| ArgoniaWildSaltrice01 | FLOR | 03A574 | ccBGSSSE037_Saltrice |

A Python join by exact editor ID found two matching plants in `newworld/sources/ecology/harvest_bases.json` (lines 534 and 838). Both point to the Curios ingredient listed at line 3845. The harvest catalogue stores editor IDs and model basenames only. Its generator in `tools/newworld/ecology/harvest_catalogue.py` reads PFIG on originating records. It cannot establish the current winning override. The wild record is `03a574:king of the murkmire.esp` in `newworld/story/data/db/flora_base.jsonl` line 487, or `King of the Murkmire.esp:03A574` in the placement catalogue. Never infer the domestic ID by proximity.

One matching asset row in `story/data/sources/assets/registry-kotm.jsonl` line 1676 lists both IDs for `meshes/creationclub/bgssse037/clutter/pancake/morrowind/saltrice.nif`. The normalized wild path matches. Recorded size is 1.963 × 1.892 × 1.806 m with origin offset [-96, -72, -24] game units. The wild flora table gives 1.81 m height and nominal 0.05 m sink with no measured sink range. Recheck units and actual pivot before any fit. The registry classifies the path as clutter, so filter by FLOR and editor ID first. The two ALPAGrassWildSaltrice grass entries have separate heights and cannot establish harvest dimensions.

All six `cities/thorn/fields/network.json` service plots W2, W5, A3, B4, B6 and E4 passed coordinate checks. Each target sits 0.18 m north of the southern bed boundary and 0.90 m north of its stand. Water minus bed elevation is 0.14 m, below the saltrice family's 0.30 m limit in `newworld/sources/flora/families.json`. The recorded plan half-diagonal is 1.363 m about the box centre. The earlier rice22 coupon's 0.48 m exclusion cannot certify native fit. Even a centred, unturned proxy would extend 0.766 m south of the bank edge and cover the stand by 0.046 m in plan. That is a warning about the proxy. Actual occupancy, foliage transparency, root contact and interaction clearance remain unmeasured.

Before planting, resolve both winning forms and ingredient keys against the installed load order. Measure the winning NIF at game scale, root position, full and harvested geometry, any collision and activation bounds. Fit each stand and target to those measurements. Audit the final reference set including neighbouring cells, automatic wild placements and grass. `newworld/story/data/db/region_flora.jsonl` lines 538 and 572 allow Black Marsh and KoTM saltrice in Arnesian coastal grassland. Exclude automatic and static crop coverage at native plots. Test each promised activator for prompt, yield, depletion, ownership, save/reload and reset. Compare measured dense native costs and appearance before choosing any background cards.

## Placement

Use `tools/places/assets/Catalogue/Program.cs` and `assets/catalogue.py` for origin keys, winners, models, keyword and alternate material data. Use `tools/places/kit_bindings.py` to pin selected records, NIF bytes, static layout triangles and use markers. The layout triangles omit moving parts. Preserve authoring datums and `support_z_m` on named boards. `layout_kit.py` lines 1163–1182 compare the requested height to the datum within 2 mm, require sampled render and collision heights within 1.5 mm of the intended top, then add 3 mm above the highest sample. Solve all items together. Check users, reserves, routes and moving-part sweeps separately.

Use `docs/design/kit-native-usable.md` after placement and local stock build. A lidded CONT needs its dedicated named stock copy, approved inventory, owner, explicit lock/key, holder, persistence, non-respawn and front. Verify the written REFR independently. Preserve the Ulvarys door's Expert night rule separately from the two container decisions. Verify FURN marker flags, animation access, station conditions, and runtime interactions separately.

## Provenance

SHA-256 of the inputs used for the join and six-plot checks

| Input | SHA-256 |
|---|---|
| harvest_bases.json | 9750f3ce7619e42504c0c8e2c2373b0b47793437fe739a787e5497615715e34a |
| registry-kotm.jsonl | eff404050909bc20c217d47390c676ca67cbd70588cd7161599b73a69c05df57 |
| flora_base.jsonl | ec892d766746ba15a23dfd10e796cd04a1c998b3833927854080ddc10a32c5a5 |
| network.json | 94235d8fffce730d75d54200555d436f0461a43056215bf7de3207a2b611abfd |

Offline tests on the pinned integration checkout passed 10 binding and usability tests plus 15 shelf, batch and support tests. The geometry case was initially skipped until the workshop and Recast paths were available. Its explicit rerun passed all seven synthetic room scenarios in the actual layout solver, covering exact shelves, missing board and collision, obstruction, overlap and legacy height selection. Recast revision `6dc1667f580357e8a2154c28b7867bea7e8ad3a7`.

```sh
ARGONIA_KIT=/workspace/workshop RECAST=/workspace/recast PYTHONPATH=/workspace/deps python -B -m unittest \
  tools.tests.test_places_kit_usable tools.tests.test_places_kit_bindings \
  tools.tests.test_places_kit_shelf tools.tests.test_places_kit_surface_batch tools.tests.test_places_kit_surfaces
```

The catalogue index and four kit ground test functions also passed by direct invocation. The broader pytest layout suite was unavailable in this interpreter. No native asset or engine behavior was exercised by these tests.
