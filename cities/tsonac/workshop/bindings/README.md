# Tsonac and Thorn in one SE texture tree

The [readback](report.json) covers one weathered Tsonac lintel and two existing Thorn pieces, TmFortBay and TmFortReturn. Each has a near and forced-mid cut. The test emitted the Thorn pieces through the stock detached SE writer, mounted the Tsonac package alongside them in a temporary Data tree and resolved each shader pair from disk. All four Thorn meshes and all eight shared DDS files retained their original SHA-256 digests.

| Material in the NIF | Texture pair relative to Data/textures/Argonia |
|---|---|
| Tsonac freestone, ironred, malachite | Tsonac/freestone |
| Tsonac patina | Tsonac/patina |
| Tsonac basalt | Gideon/basalt |
| Thorn freestone, patina, ashlar | Gideon/freestone, Gideon/patina, Gideon/ashlar |

The four added DDS files occupy 16,777,296 compressed bytes plus four headers. All twelve files in the combined test have complete 2K mip chains. Both Tsonac cuts retain all five shapes. The [stock readback](../budget/) accounts for the original 7,953 near and 1,452 mid triangles and the 17 near collision boxes.

## Staging interface

The [SE helper](../../../../targets/skyrim-se/locale_bindings.py) runs **after** stock emission and verification. It first checks the original NIF through packcheck. It reads the texture blocks with the Argonia NIF parser, writes only selected pairs and their block lengths, and reopens the result with the project reader and sse_readback. The helper checks all other blocks byte for byte and checks decoded collision triangles and layers. Borrowed pairs must match the shared library byte for byte. Input meshes and shared textures remain read-only. Output must be a fresh path.

~~~python
from locale_bindings import stage

bindings = stage(
    meshes, "tsonac", ("freestone", "patina"),
    local_dds_directory, shared_dds_directory, fresh_data_directory,
)
~~~

Supply stock-writer NIF paths from a single palette, including both cuts. Pass DDS directories containing the files directly. The result holds the mesh files under `meshes/Argonia/Tsonac` and four local DDS files under `textures/Argonia/Tsonac`. The returned dictionary records all referenced DDS paths, codecs, byte totals and digests.

## Repeat the combined test

Use the [budget rebuild](../budget/README.md) first. Set THORN to a prepared game-profile Thorn root containing its atlas and material sources. Use the same writer, project PYTHONPATH and material dependencies as the budget trial. Run from the repository root.

~~~sh
python -B cities/tsonac/workshop/bindings/coexist.py \
    work/TsonacBudget/original work/TsonacBudget/changed "$THORN" \
    work/TsonacBudget/bindings.json
python -B -m unittest discover -s tests -p test_tsonac_bindings.py
~~~

The combined NIF and DDS tree is temporary. The report records independent hashes and the shader bindings. Tests cover a variable-length namespace, unchanged unrelated blocks, invalid paths, damaged pairs, mismatched borrowed maps, existing destinations, and both palette receipts.

## Integration remaining

The workshop calls the helper explicitly. The production transfer, publisher and packaging manifests still assume shared texture paths. At integration, route approved Tsonac meshes through this step after the modular and packed comparisons, carry the resulting paths into both survey and project bundles, and validate those bundles with the scoped reader. Include the tools directory providing sse_readback on the build path. Preserve independent mesh identities where two palettes use the same substrate name. The helper targets the current full-static writer layout. Object LOD, mixed-palette assemblies, plugin registration and a joint in-game visit remain open.
