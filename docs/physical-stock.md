# Compile a stock family for Skyrim SE

Start from a prepared site with the full native material set, [the NIF writer](../targets/skyrim-se/writer.cpp) and the target project's Python NIF reader. Run these from the prepared site. Give each test a new output directory.

```sh
export PYTHONPATH=/path/to/skyrim-argonia
export NIF_WRITER=/path/to/nifwrite
python src/stock_build.py ../Bell SessionBell
python src/stock_build.py ../Green Ivy Creeper
python src/stock_build.py ../GreenSolid Ivy Creeper --no-leafcards
python src/stock_build.py ../Smith SmithyShop --zone room
python src/stock_build.py ../Flight ProcessionBond --protected-stair ProcessionBond
```

Each result contains detailed masters, local near and distant buffers, compiled meshes, compressed textures and a stock.json manifest with readback. Existing material sources stay in the site. Newly derived sheets accompany the output. The builder selects transfer recipes by key and contact contract. Declaring a protected stair promises continuous cheeks, bed and back. Keep unsupported uses on the full profile. Inspect the projection evidence, especially at lip returns. Register additional projections with the Python API in [stock_build.py](../targets/skyrim-se/stock_build.py).

The default masked foliage path keeps physical stems at close range, bends the cards and preserves the drop at distance. The atlas contains four regions. Diffuse alpha controls coverage and normal alpha controls reflected light. Each texture starts at 2048 or 4096. BC3 clipping is tested after compression against both common integer rounding conventions. Double-sided cutout flags stay confined to leafcards. Read the project's [foliage measurements](https://github.com/jtattersall09403/skyrim-argonia/blob/main/docs/research/new-art/vegetation-and-vessels-by-hand.md) and [NIF precedent](https://github.com/jtattersall09403/skyrim-argonia/blob/main/tools/newworld/niflod/niflod.cpp).

The compiler splits vertices where mirrored charts otherwise share a tangent frame. It rejects opposite-winding welds in packed stock. Rebuild individual materials with `python src/surface_bake.py oak greyoak` and inspect [the BC3 report](bc3.md). Check seams under moving light, colour at grazing angles, the filtered cutout at distance, hidden supports and the number of overlapping cards. Use the [visibility and lighting audit](readback.md) after placement. A stock trial has no site placement, light setup, runtime culling or frame timing evidence.

## Transfer to a district

For a separate game build set `KIT_PROFILE=game KIT_LEAFCARDS=1` before exterior and room assembly. The district defaults to opaque foliage. Use the same pair of settings for both. Rebuild the material metadata and check the optional mask using [leaf_transfer.py](../kits/materials/leaf_transfer.py). Keep the four quadrants on one 2048 sheet. Preserve linear pigment independently of deposits. The redcedar finish uses the cedar map pair and the v3 colour stream.

In the prepared site run `python src/dds.py`, `python src/native_maps.py --game` and `python src/surface_bake.py --verify`. The encoder records each material separately. The transfer checks inputs, profile, bake recipe and output bytes, then checks both staged registrations before publication. Restore missing source fields and bake the materials named in any failure. A historical standalone NIF or texture may predate the current generator even when the names and sizes match.

## Inspect the exposed stock

Follow [the complete Skyrim procedure](../skills/derive-architecture-kit/references/skyrim-se.md) on an immutable copy of the site. Reconcile the packed geometry, ownership, scale and exposure databases before using the review queue. Use the exact native material directory with both the gallery and the evidence reader. Verify the image, underlying map pair, stain and any coverage mask. The contact sheets show examples. They do not prove the neighbourhood sees the same face or that an uncovered warning can be ignored. Retain a reason, camera, source and recheck condition for any exception.
