# Compile and verify Skyrim Special Edition stock

## Make performance part of the generator

At Level 1, make each registered recipe produce a detailed source master, a playable near model and a deliberate distant model. Derive all three from the same dimensions, seed, attachments and contact planes. Keep the artist's master available for rebaking. Preserve the silhouette, real openings, moving parts, projecting lips, contact shadows and surfaces that catch a moving highlight. Move shallow tool marks and grain onto shared maps where the receiving surface is stable. Put the choice in the reusable constructor so every later building inherits the correction.

Decide how to measure the piece before simplifying it. Record the visible unit, intended viewing distance, maximum installed scale, likely repeat count and neighbouring materials and lights. Compare against comparable shipped pieces. Argonia's planning references suggest **2,000–8,000 render triangles for a hut shell** and roughly **500–8,000 for a four-metre architectural piece**. Compare an isolated shell with that range. Count foundations, foliage, dressing and repeated attachments separately. A whole furnished building needs a breakdown by function.

Keep a separate collision ledger. The stair and ramp counts in Argonia's buildings study came from **Havok collision**. They describe treads, walkable slopes and levels. Derive render costs from visible mesh indices. Derive physical costs from decoded collision shapes, layers and triangles. Use the simplest collision that preserves traversal, support, cover and interactions. Check actual headroom, thresholds, stairs in both directions, follower passage and access to moving doors. A walkable proxy can still pass through a visible rail.

In code, exercise both levels, section extremes, reflected charts, nonuniform scales, contact variants and repeated uses. Fail the build on invalid geometry, broken support contracts, unintended changes to sockets or collision, or missing material inputs. Add regression tests for the measured geometry and per-family cost that justified each optimisation. Set any numerical allowance from the reference, measured baseline and visible error. Keep unresolved appearance and runtime questions open.

Run focused regressions from the repository root. Supply `SSE_SNAPSHOT` as an absolute path to an exported root with `Review/readback.csv` to include the snapshot check. Put the absolute path to the Argonia checkout on PYTHONPATH before that check.

~~~sh
for pattern in 'test_stock*.py' test_material_cuts.py test_shallow_normals.py test_opaque_fit.py test_cutout_indices.py test_surface_bake.py test_bc3_audit.py test_colour_audit.py test_sse_readback.py
do
    python -m unittest discover -s tests -p "$pattern" || exit 1
done
~~~

## Compile a representative set

These commands use a prepared Gideon working copy. From the repository root, `python tools/city.py prepare` stages the sources and records their owners in `work/Gideon/sources.json`. Edit the original sources listed there. Preparation copies over staged edits. Generate native materials with `python tools/city.py maps` if needed. A new kit supplies its own registry, scales, finish definitions and resource namespace. Check the fixed texture root in `targets/skyrim-se/writer.cpp` before adapting the exporter. For a custom registry use `stock_build.generate(site, keys, output, registry=constructors)` with a mapping from key to Fabric constructor.

Use the project's Python dependencies, a C++17 compiler, Argonia at `work/project` and nifly at `work/scratch/nifly`. The compiler currently pins nifly revision `108d7d6168aae5dbbc4bd7169b70fbdc8fa5f515` in `tools/city.py`. Provision both checkouts before running the shell script. Compile the matching writer and keep Python assertions enabled. Give each output a fresh destination outside the site.

~~~sh
cd work/Gideon
export PYTHONPATH="$PWD/../project${PYTHONPATH:+:$PYTHONPATH}"
export OPENBLAS_NUM_THREADS=1
bash src/compile.sh
export NIF_WRITER="$PWD/../scratch/nifwrite"
python src/stock_build.py ../Bell SessionBell
python src/stock_build.py ../Smith SmithyShop --zone room
python src/stock_build.py ../Green Ivy Creeper
python src/stock_build.py ../GreenSolid Ivy Creeper --no-leafcards
~~~

Read `stock.json`, including projection decisions, transfer evidence, native dependencies, writer hash, emitted shapes, render and collision totals and mip bytes. Inspect the master and both packed game levels. The trial is local, clean and unit scale. Detached room construction uses the operator plans without needing a built exterior. It omits exterior matching. Repeat with actual material variants, scales and placements. Confirm the site build selects the same recipe and that the mesh paths and texture hashes used by the game match the intended outputs.

## Transfer detail without opening the mesh

Register a `stock_build.Projection` with its master keys, chart bake, finish metadata, replacement geometry for both levels and required contacts. Keep hulls and sockets from the master. Bake colour, tangent normals and roughness from the same registered surface. Check failed rays, reversed hits, chart padding and isolated misses at lips. Trace past the cut to the intended receiver. Restrict edge filling to a measured filtering margin. Check the rear, underside, grazing outline and stair descent through the distance switch.

Only run `python src/stock_build.py ../Flight ProcessionBond --protected-stair ProcessionBond` after verifying continuous cheek, bed and back coverage at every use. This declares the supports to the compiler. Automatic selection keeps full stock without that declaration. Split mixed installations into distinct keys. Use `--no-projection` for a matched control. A registry audit of an ordinary stair does not measure a projected replacement.

## Bake and read every layer

Start with clean native colour, tangent-space normals and roughness. Keep baked illumination out of colour. Check physical texture scale, chart direction, independent end grain and actual pixel coverage. This exporter takes square 2048 or 4096 native maps. Use `python src/surface_bake.py oak greyoak > ../oak-bake.json` to refresh and audit selected materials. In a generator, call `surface_bake.ensure(keys, audit=True, profiles=profiles)` with active optional finishes. Check content hashes and decoded files on reuse. A structure-only grade leaves response unmeasured.

* **Colour** uses BC1 for opaque surfaces. Filter in linear light and encode back to sRGB. Inspect decoded base colour, fine painted boundaries and low mips in both colour spaces.
* **Normals** use linear BC3 RGB. Apply the finish gain, invert green once for the exported V convention, and average unit vectors before renormalising each mip. Use lost vector length to attenuate unresolved highlights. Normal alpha stores Skyrim specular amplitude derived from the finish and roughness. Verify shader gloss, strength and tint separately.
* **Cutouts** use BC3 diffuse alpha from `leafcards_a.png`. Only `leafcards` gets double-sided shading and `NiAlphaProperty` flags 4844 with GREATER 127. Keep real supporting stems, folded silhouettes and opaque root contact. Verify all four atlas regions, connected stalks, filtered edges, both decoder roundings, back views and overlapping layers in motion. Let the smallest mips shrink naturally. Avoid leaf collision.

Decode every level through 1×1. Use colour_audit.py for the independent linear-light reference and compare visible colour and accepted texels on leafcards. Include --with-spec for the companion bc3_audit.py normal and specular measurements. Check normal angular error, specular alpha error and highlight movement over all sixteen positions of the 4×4 block, by slope and light direction. Compare wet paving and fine glass under moving light. A static average can hide a repeating glint. Count each distinct texture path once across the loaded set. Each mip costs `ceil(width/4) × ceil(height/4)` blocks of eight bytes for BC1 or sixteen for BC3, including one full block for each tiny tail. Report potential resident payload separately from measured process memory.

## Audit repeated and projected cost

On a frozen prepared site with both geometry streams and room atlases, run these from the site directory.

~~~sh
python src/stock_pack.py ../source.db --profile source
python src/stock_pack.py ../game.db --profile game --leafcards
python src/stock_pack.py ../game.db --summary --out ../game.json
python src/stock_risk.py ../risks.db --leafcards
python src/stock_disposition.py ../risks.db --pack ../game.db --details ../queue.jsonl.gz > ../access.json
~~~

Check job coverage, missing keys, unmatched installed meshes and unassigned triangles before ranking. Preserve owner identity through relief, burial, scale and material splits. Rank placed cost by repetitions and compare unique geometry bytes separately. Verify any hidden face against its actual neighbours. A 150 mm clearance probe at the midpoint can miss an exposed end. Test several points along long edges and both incident faces. Keep distant coverage and masked surfaces separate.

After export, run these from the repository root with the same absolute project path on `PYTHONPATH`. Substitute the actual registered origin in game units for the example local origin and supply real camera names.

~~~sh
python tools/sse_budget.py work/Gideon --anchor 0 0 --radius 2 --aspect 1.7777777778 --out work/budget
python tools/sse_readback.py work/Gideon --shapes work/shapes.csv --out work/readback.json
python tools/sse_visibility.py work/Gideon work/Gideon/survey/views.json Street West --resolution 1920 1080
python tools/colour_audit.py work/Gideon --only setts wash --with-spec --out work/paving-colour.json
~~~

Gideon uses 70 game units per metre, 4,096 per exterior cell and 128 per LAND sample. The budget tool estimates material batches from packed corners. Compare its predictions with the actual NIF shapes per reference. Track projected triangles and shapes separately. A small fitting repeated hundreds of times can dominate shape submissions. Compare worst routes, medians and high percentiles using identical poses and resolution. A two-cell radius models a five-by-five neighbourhood. Compare whole-reference and per-shape frusta with projected and nearest-pixel shape costs. The depth sampler treats both sides as opaque and counts all triangles in each qualifying shape. Tiny details, transparent holes, portals, terrain, shadows and extra passes need separate tests.

## Verify export and engine behaviour

Read the saved SSE `BSFadeNode`, each `BSTriShape`, bounds, material paths and collision independently. The writer caps vertices and triangles at 65,535 each. The exporter splits material groups at 60,000 corners before welding. Keep opposite UV handedness separate, reject collapsed half-precision charts and test mirrored tangent frames. Verify optional vertex RGB soil without enabling vertex alpha. Merge fixed shapes only within compatible visibility, cell, material and light boundaries. Preserve independent doors and lamps. Track increased unique bytes and broader culling bounds.

For each simultaneous lighting state add `--lights scenario.json` to readback using a JSON array of point lights. Each entry needs a unique `id`, `pos` as three survey coordinates and effective `radius`, all distances in game units. Include neighbouring lights reaching into the scene. An omitted scenario leaves exposure unmeasured. Investigate more than four lights touching a shape. Vertex witnesses and oriented boxes bracket possible intersections. Check overlap at actor positions separately. Argonia observed up to six lights and four shadow casters at one spot across 63 interiors in `tools/places/interiors.py` lines 667–710. Use these as placement guidance. Verify shadow selection in motion. Inspect room bounds and portals from both sides. Window emission, light spill and time switching need separate game records and tests.

Keep a separate build per profile. Fabric defaults to source unless explicitly selected. For a game trial export KIT_PROFILE=game before building any district, rooms or project variant. Record the profile in the receipt. Verify it by comparing emitted buffers. Setting this variable after baking cannot change an installed mesh. The standalone stock compiler enables masked leaves, and can select protected projections. The ordinary district transfer uses its own atlas and exporter. Treat each optional recipe as unintegrated until the exact shape, texture, alpha flags, holder and collision checks agree through the final transfer. Keep the opaque foliage comparison available.

For Gideon, follow `docs/argonia.md` through `python tools/city.py transfer`. The transfer produces a draft for integration. Verify the registered references, near collision and navmesh. Check each required `_lod_0.nif` candidate for alignment, coverage and absence of collision. Generate world LOD downstream. Test near and distant transitions, door loads, reloads, shadow flicker and traversal in Skyrim SE. Record hardware, save, shader stack, weather and camera path. Compare CPU and GPU frame times, high-percentile stalls and memory under travel, combat, foliage and actor load. Offline counts establish risk. Claim performance only from the tested runtime.

## Sources

Use `docs/physical-stock.md`, `docs/readback.md`, `docs/bc3.md` and `docs/daylight-skyrim.md`. In skyrim-argonia revision `178468086b13c6e84183ccf4e208deb22f32463d`, see `docs/research/new-art/buildings.md` lines 114 and 385–403, `docs/research/new-art/skyrim-asset-pipeline.md` lines 232–239, `docs/research/new-art/vegetation-and-vessels-by-hand.md` and `tools/newworld/niflod/niflod.cpp`.
