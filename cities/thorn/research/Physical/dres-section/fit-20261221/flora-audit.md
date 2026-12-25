# Native saltrice eligibility

Base commit `f068089da2c99fcd1776626cef20f05d1c55f7cd` on `codex/thorn-integration`.

The placement catalogue preserves FLOR. The story registry's incidental clutter tag does not override it. `tools/places/assets/Catalogue/Program.cs` lines 42 and 90–93 emit FLOR and the origin key. `tools/places/assets/catalogue.py` lines 36, 85–102 and 247–248 return plant for FLOR. Only static types enter the model-path fallback. `tools/places/classify.py` checks plant before clutter. Both exact EDIDs and their shared model returned `('plant', False)` at the original revision. `tools/places/layout.py` lines 300 and 404 preserve the measured kind absent an explicit override. `tools/places/build.py` line 1491 maps FLOR to plant.

The real exclusion came from the Nordic filter. Both KoTM records returned true from `is_nordic` because the final letters of saltrice read as ice before a number or period. `tools/places/kit_bindings.py` refuses such rows. The test failed on the domestic row before correction. Adding saltrice to the existing lexical exceptions retains checks for other ice tokens. The regression uses both real IDs and the shared model path, a genuine ice path, an Ice suffix and MISC as a different record type. It checks only classification and the descriptor.

Regenerate the full catalogue on the asset machine before selecting either plant. Resolve the winning plugin, FLOR yield, mesh and state changes independently. A passing filter gives no native gameplay credit. No installed assets were modified.

Ruff, the no-assets check on both changed files and git diff --check passed. Pytest on test_places_assets, test_places_catalogue_index, test_places_kit_bindings and test_places_layout passed 43 tests and three subtests. Two existing NumPy 2D cross product warnings came from layout_site.py line 31. The two NIF simplification tests initially lacked fast-simplification and passed with 0.2.0 in the temporary environment.

[Published integration change](https://github.com/jtattersall09403/skyrim-argonia/commit/2d8c1e3c69cfefe363b5738b956d042b3c8a214f)
