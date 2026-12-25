# Independent regression of optional gilt stock, 21 December 2026

The first candidate appended gilt to the list of base recipes refreshed by stock_refresh. The latter calls base_fields.generate(), which cannot emit gilt, so a default refresh would fail. Corrected: the previous eleven default refresh fields are retained exactly. Gilt's independent roughness validation is handled by check_roughness. Only Thorn declares the optional sheet in its site manifest; malformed optional declarations fail before writing maps. Gilt can also be generated explicitly in an already prepared work folder.

## Verified results

* All previous 44 entries in the finish and scale tables are identical; existing relief family, soil-response and opaque classifications are identical.
* Actual former and candidate compiled writers emitted byte-identical 45-shape files covering all existing material profiles plus leafcard, across clean, vertex-painted, mixed and LOD protocols. [Detailed SHA-256 receipt](writer-compare.json).
* Invoked the real 2K surface recipes in separate fresh processes, capturing all arguments passed to the native map writer and the next shared RNG draws. [Earlier inputs](prior.json), [candidate default inputs](default.json), [candidate Thorn opt-in inputs](opt-in.json). All 21 existing output recipes' physical input fields, tint/height arrays and settings have identical hashes; the shared RNG draw state is identical even when the new gilt recipe is selected. [Comparison receipt](compare.json). This avoids rendering unchanged maps again. Actual native compressed map proof of the new material is in the parent evidence directory. A full eleven-material default stock_refresh re-encode was not run.
* Checked actual native normal-map pixel SHA-256 for all 44 registered sheets in the staged Thorn atlas using the repository duplicate-relief gate. Only the existing allowed shared reliefs are present; gilt has a unique normal field. [Normal field receipt](normal-sharing.json).
* Focused existing suite: 71 tests passed using actual candidate NIF writer, the project's readback modules and the local Recast dependency. [Test log](tests.log).
* Three new optional-gilt tests pass: eleven prior choices and manifest scope, invalid manifest preflight before map writes, stale 2K gilt roughness rejected by both surface and browser publication gates, corrected roughness changes native specular mask.

Full isolated source discovery: 1,248 tests in 452.24 s, 1,232 passed, 2 skipped, 2 failures and 12 errors. All fourteen failures/errors were independently repeated with the previous source and writer and were identical. [Discovery log](full-source-tests.log) · [Exact prior-source rerun](baseline-failed-tests.log). Twelve errors: absent pre-existing Gideon research/toll-before.json, Gideon index/summary.json and viewer/standalone/{index.html,site.js}. Browser transit failure: absent tests/test_transit_stream.cjs. Nested workshop source-folder failure: existing newly authored palace_review.py and palace_matches.py are under workshop/palace, not yet in the prior manifest's sourceFolders. In a third detached run the addition of workshop/palace to the candidate manifest resolved that issue; all city-library tests and the new material tests passed ([manifest fix proof](manifest-fix-tests.log)). Integrate the palace source folder alongside the palace authors' files. Gilt changes caused no observed failure against the reproduced prior test failures. The missing archived fixtures remain outstanding; this is not a clean whole-suite claim.

## Reproduction

From candidate repo root, set PYTHONPATH to candidate kits/core, kits/materials, kits/blackwood, kits/thornmarsh, targets/skyrim-se, targets/skyrim-argonia, review, tools and tests; append the read-only Argonia project root. Use OPENBLAS_NUM_THREADS=1, NIF_WRITER pointing at the compiled current target writer and RECAST pointing to the local compatible dependency checkout.

    python -m unittest test_finish_handoff test_surface_bake test_forgeskin test_metalstock test_forge_stock test_material_cuts test_material_review test_stock_inventory test_stock_leafcards test_site_kit test_site_export test_site_namespace test_card_readback test_stain test_thorn_finish test_velothi_crown test_gilt_finish

Compare source tables and real writer outputs with prior source and compiled writer:

    python cities/thorn/research/Physical/velothi/gilt/regression/writer_compare.py --before-root /path/to/prior-checkout --before-writer /path/to/prior-writer --after-writer /path/to/current-writer

Run recipe_compare.py from an empty scratch folder, passing the absolute source of surfaces.py from the prior or candidate checkout. Use the relevant checkout's materials and core paths on PYTHONPATH, and COPY the corresponding city kit.json into plans/kit.json in that scratch folder for each default/opt-in invocation. Compare the resulting JSON; removing the gilt recipe from Thorn's opt-in result must give the exact same argument hashes and subsequent random draws as the prior and default runs. Actual source arrays are hashed, not stored.

The common source dependency stamp changes with the new validation logic; retain earlier proofs and re-evaluate current archive scope rather than granting new grades automatically. These regressions establish output equivalence in the tested unchanged paths; they do not establish runtime stability or quality at 90%.
