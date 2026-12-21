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

## Prove a new construction method in isolation

At the checkout root, after installing the pinned dependencies, run the bundled example on a fresh output directory. The repository copy of [custom_stock.py](../scripts/custom_stock.py) lives under review. The example needs a C++17 compiler. It builds its own freestone maps in temporary storage. It requires no town, pre-existing textures or game installation.

~~~sh
python review/custom_stock.py --src . --bake --out work/ClothSill
python review/custom_stock.py --src . --bake --out work/ClothSill --verify
~~~

Open proof.jpg and proof.json. Compare the near and distant silhouettes, bed, sloping face, flared ends and drip. Read the three section measurements, collision and bearing socket in unscaled metres. The cameras use the placed scale. Change the section in a separate project constructor and update the contact tests from the new functional dimensions. Try different widths, installed scales, material responses and exposure. The default exercise checks packed arrays and writer arguments. Full site scans require adding the new keys to the stock_inventory registry and the place data.

## Compile a representative set

From the repository root run `python tools/city.py prepare` for a fresh Gideon working copy. Find the owners of the staged sources in `work/Gideon/sources.json`. Edit those originals and preserve any assessment files before restaging. Generate native materials with `python tools/city.py maps` if needed.

For a new project supply the registry, scales, finish definitions and resource namespace. Audit the fixed Argonia and Gideon paths in stock_build.py, dds.py, surface_bake.py, export.py, readback.py and targets/skyrim-se/writer.cpp together. Recompile the writer and test one exported piece in a clean destination. Resolve each texture path from the actual NIF, decode the maps, check for references outside the target namespace and verify collision and placed coordinates. For a custom registry use `stock_build.generate(site, keys, output, registry=constructors)` with a mapping from key to Fabric constructor.

Choose the foliage representation before building geometry. For the masked district and its rooms, run `export KIT_PROFILE=game KIT_LEAFCARDS=1` in the shell that will construct both. Use a separate fresh game build with KIT_LEAFCARDS=0 as the opaque control. Standalone stock enables cards by default. Build a new plant from a supporting stem and oriented `leafcards.sprig` clusters, then bake the colour and coverage atlas with `leafsheet.bake(output)`. Match the atlas quadrants to the geometry and inspect several azimuths, edge-on views and the lowest mip. The transfer step prepares textures and registrations for existing geometry. It cannot add a missing card.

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

For an actual two-distance export of the custom sill, use the prepared site, native freestone colour, normal and response maps, compiled writer and project import path described above. Place both fresh outputs beside the prepared site. From the prepared site run the following commands.

~~~sh
python src/custom_stock.py --site . --out ../SillProof --writer "$NIF_WRITER" --game-out ../SillGame
python src/custom_stock.py --site . --out ../SillProof --writer "$NIF_WRITER" --game-out ../SillGame --verify
~~~

Read the `sse` section in SillProof/proof.json. Compare both game meshes, collision and shape counts against the independently traced stock. The local game export uses unit scale. The proof camera may show a scaled placement. Verification reconstructs both outputs and checks the two NIFs, compressed colour and normal textures and stock.json. Check every target name and its namespace before integrating the example.

Read `stock.json` for each exported family. Review projection choices, contact evidence, native source dependencies, writer hash, emitted shapes, triangle and collision counts, decoded charts, map formats and complete mip chains. Check surface cost in memory and compare near and distant silhouettes under the same lens. The writer and readback establish file integrity. Test the actual files in the engine before release.

## Transfer detail without opening the mesh

Register a `stock_build.Projection` with its master keys, chart bake, finish metadata, replacement geometry for both levels and required contacts. Keep hulls and sockets from the master. Bake colour, tangent normals and roughness from the same registered surface. Check failed rays, reversed hits, chart padding and isolated misses at lips. Trace past the cut to the intended receiver. Restrict edge filling to a measured filtering margin. Check the rear, underside, grazing outline and stair descent through the distance switch.

Inspect each flight from below, the hinge, open end and landing. Use `python src/stock_build.py ../Flight ProcessionBond --protected-stair ProcessionBond` only after verifying continuous cheek, bed and back coverage at every placement. This declares supports to the compiler. It does not measure them. Automatic selection retains full stock without a declaration. Split mixed installations into separate keys. Compare against `--no-projection`. A closed trial such as nosing.bedded still requires a measured placement test. Check positive lift, ray misses, headroom, wall overlap, tread collision, grain and contact through the switch.

## Bake and read every layer

Start with clean, square 2048 or 4096 native colour, tangent normal and roughness maps. Keep baked illumination out of colour. Check physical scale, grain, exposed ends and actual pixel coverage. Treat a native surface as a matched set. For stock in finish.refreshed_fields(), finish.roughness derives polish from the current pigment, slopes and wear masks. Regenerate with finish.bake(key) after changing those inputs. Keep intentionally authored masks separate. Compare decoded bytes at native_maps.check and game_mask. Deliberately substitute a previous channel and require failure before writing. A complete set of filenames can still contain the wrong finish.

Refresh a pair with python src/surface_bake.py oak greyoak > ../oak-bake.json. For generator integration call surface_bake.ensure(keys, audit=True, profiles=profiles) with active optional finishes. Verify hashes and decoded output on reuse. Compare colour, tangent orientation and specular separately at every mip. Use a grazing moving light to catch a shifted highlight even where the RGB bytes match. A structure-only check leaves response unmeasured.

* **Colour** uses BC1 for opaque surfaces. Filter in linear light and encode back to sRGB. Inspect decoded base colour, fine painted boundaries and low mips in both colour spaces.
* **Normals** use linear BC3 RGB. Apply the finish gain, invert green once for the exported V convention, and average unit vectors before renormalising each mip. Use lost vector length to attenuate unresolved highlights. Normal alpha stores Skyrim specular amplitude derived from the finish and roughness. Verify shader gloss, strength and tint separately.
* **Cutouts** use BC3 diffuse alpha from each registered cutout material's own coverage map, such as `leafcards_a.png`. Only explicitly registered cutout materials get double-sided shading and `NiAlphaProperty` flags 4844 with GREATER 127. Keep real supporting stems, folded silhouettes and opaque root contact. Verify all four atlas regions, connected stalks, filtered edges, both decoder roundings, back views and overlapping layers in motion. Let the smallest mips shrink naturally. Avoid leaf collision.

Decode every level through 1×1. Use colour_audit.py for the independent linear-light reference and compare visible colour and accepted texels for each active cutout sheet. Include --with-spec for the companion bc3_audit.py normal and specular measurements. Check normal angular error, specular alpha error and highlight movement over all sixteen positions of the 4×4 block, by slope and light direction. Compare wet paving and fine glass under moving light. A static average can hide a repeating glint. Count each distinct texture path once across the loaded set. Each mip costs `ceil(width/4) × ceil(height/4)` blocks of eight bytes for BC1 or sixteen for BC3, including one full block for each tiny tail. Report potential resident payload separately from measured process memory.

## Audit repeated and projected cost

Use a fresh, built copy of the prepared site as the scan directory. It needs the source modules, plans, material index and native maps, both exterior geometry streams, all assembled room atlases, the placement survey and plans/work.json. A blank checkout or a standalone piece cannot supply these. Enable cards only with the complete native atlas and opacity. Run from that copy. Use the same output names throughout and a new directory for each run. Do not overwrite an older survey.

~~~sh
python src/leaf_transfer.py
python src/grain.py
python src/grain.py --far
python src/grain.py --rooms atlas/rooms --rooms-only --output Review/rooms.csv
python src/grain.py --far --rooms atlas/rooms --rooms-only --output Review/rooms-far.csv
python src/material_review.py --grain Review/grain.csv --grain Review/grain-far.csv --grain Review/rooms.csv --grain Review/rooms-far.csv --output Review/material-review
python src/stock_pack.py source.db --profile source
python src/stock_pack.py game.db --profile game --leafcards
python src/stock_pack.py game.db --summary --out game.json
python src/stock_risk.py risks.db --leafcards
python src/stock_disposition.py risks.db --pack game.db --details queue.jsonl.gz > disposition.json
python src/stock_evidence.py --site . --scan . --out baseline --detail --maps materials
python src/stock_gallery.py baseline views --maps materials --leafcards
python src/stock_evidence.py --site . --scan . --out checked --detail --gallery views --maps materials
python src/stock_groups.py checked --pack game.db > groups.json
python src/stock_sight.py game.db orbit.jsonl.gz --maps materials --poses 12 --width 152
python src/stock_focus.py game.db focus.jsonl.gz --maps materials
python src/stock_sight_report.py orbit.jsonl.gz checked --pack game.db > orbit-summary.json
python src/stock_triage.py . triage
python src/stock_page.py views checked atlas/stock --triage triage/summary.json
~~~

For a different culture, register the local pieces and assemblies first. In the new work plan give Level 1 rows an `operators` array of exact method names. Once one such list exists, only explicit assignments guide the evidence reader. Use methods.csv to identify missing assignments. An empty list gives no hint. The Gideon proof links are optional. Treat absent evidence.jsonl as zero visual observations. Use material_review.py with --record, --view, --image and --note for actual inspections, then regenerate the register for the next run.

Freeze source, review scripts, plans, survey, material register and map directory before scanning. Use a separate working copy during a scan. Inspect methods.csv, variants.csv and families.csv.gz. Distinguish surviving operations, repeated placements and distinct geometry. A family can contain many cuts. Match each image to geometry, assignment order, scale, maps and pigment. Keep individual originals beside the labelled sheets.

Open stock.html in the served atlas. Read the grey relief and colour image at original size. Sort by unseen variants and inspect the orbit summary, then use triage/targets.jsonl.gz to recover the local eye, aim and triangle. The orbit fits each scaled assembly in twelve views. Local checks start 210 mm out, using a 54 mm lens. On narrow blades and cords a triangle’s incentre can be behind a support. Retry the centroid, three corner and three edge approaches before calling the cut blocked. An odd frame size puts a real pixel on axis. Compare only reports with matching pack, ownership, opacity and lens implementation when judging changes.

If the normal view misses, sweep oblique approaches by method. For example, run `python src/stock_angles.py game.db triage/targets.jsonl.gz slab-angles.json --method slab --maps materials --directions 144`. Keep summary.json beside the targets. Use a fresh output file. Add --include-reverse to cover groups seen only from behind in the orbit. Check the exact aimed triangle from 210 mm and again from outside the entire piece. Look at the resulting camera in context. An eye inside a wall can see a sealed joint. An exterior camera can miss a room’s interior.

Separate an isolated ray, a visible pixel, a readable detail and a visual approval in the register. Check real room eyes, street and ground, grazing approaches and views from below. Probe camera, sky and direct light through cutout opacity. Accumulate travel in double precision. When the same transparent triangle repeats at a grazing angle, increase the restart offset only for the repeated hit. Test a second leaf close behind the first.

Count opaque reverse hits separately from two-sided cards. For a paired surface verify that the intended front covers the same rays when backfaces are culled. For a turned section follow the ray back to its entry point. Check radial normals and open ends. Repeat a disputed grazing hit at higher precision against the actual packed vertices. Log the first blocker, clearance, evidence and scope of every exception. Retain unresolved cases.

For a narrow joint use `stock_seam.probe(triangles, target_indices, toward_eye, setback=.56)` on the complete opaque triangle buffer in metres. Preserve neighbours and exclude alpha cutouts. Test both normal directions and the exposed edges. Inspect a visible witness in context. Count a directional cover only when `status == "occluded"` and `front > 0`. A zero residual alone can mean an edge or a reverse face. Record unresolved ties. A complete enclosure requires the entire target inside independently closed opaque geometry with a measured margin. If a closed shell relies on a missing triangle, first demonstrate that triangle is independently covered.

A camera inside a timber, masonry course or lining may see a perfectly valid local face. Check the origin against the opaque host and connected standing volume. Preserve section views as diagnostic evidence. For apparently hidden contacts measure physical intersections, compare front-only depth with and without the detail and check grazing rays toward exposed edges. Keep a necessary seal even if only a small number of rays reach it. Never infer permission to delete a detail from a missed orbit.

Check job coverage, missing keys, unmatched installed meshes and unassigned triangles before ranking. Preserve owner identity through relief, burial, scale and material splits. Rank placed cost by repetitions and compare unique geometry bytes separately. Verify any hidden face against actual neighbours. A 150 mm clearance probe at the midpoint can miss an exposed end. Test several points along long edges and both incident faces. Keep distant coverage and masked surfaces separate.

Use `python src/stock_delta.py old.db game.db --out changes.json` to compare complete game snapshots. Match zone, piece, detail level and exact three-axis scale. Follow stable family IDs through reordering and distinguish owner changes from geometry changes. Check transforms, adjacent geometry, pose, shade, maps and cutout thresholds independently for each relevant view. Freeze the work plan and review directories with the geometry for the duration of the scan. Keep a separate working copy for new reviews.

To remeasure a small change, run stock_sight.py and stock_focus.py on the new database with the original settings and one --piece for each changed key. Include all scales and both levels of detail. Keep the two original full scans and the corresponding databases. Recombine independently for each scanner, for example from the prepared site with sibling directories old and next.

~~~sh
for scan in orbit focus
do
  python src/stock_resume.py ../old/game.db ../next/game.db ../old/$scan.jsonl.gz ../next/partial-$scan.jsonl.gz ../next/$scan.jsonl.gz --maps materials --piece Coaster --piece Lighter
done
~~~

If scanner versions, effective options, cutout, ownership, variant order or unselected geometry invalidate this shortcut, perform a fresh complete scan. Recompute triage with the new matched captures. Reuse of camera evidence confers no visual grade.

Write one JSON line for each target whose orbit, focus and render counts are all zero. Supply index, family, geometry digest from the matching orbit variant, status, finding and evidence path relative to the evidence directory. An optional camera holds local eye and aim vectors. Use open, local, external, room, connected, host, projected or enclosed. Run `python src/stock_followup.py triage orbit.jsonl.gz notes.jsonl evidence atlas/stock/followup.json` beside the matching gallery. The table keeps uninvestigated groups open. A documented decision to retain a contact needs no claim of complete occlusion. Check what happens if the stock is omitted. Test pitch between planks and plaster behind jambs from normal standing positions and along the joint. One escape through the hull can justify a low-exposure seal.

On the next pass, include previous capture folders with --gallery when collecting evidence, then --previous in stock_page.py. Only reuse images that match the new carrier, family, painted surfaces and scale. Use the following commands with a frozen old gallery. Keep the evidence paths resolvable in the new evidence directory.

~~~sh
python src/stock_carry.py old/followup.json changes.json triage old/orbit.jsonl.gz orbit.jsonl.gz evidence retained.jsonl
python src/stock_reproject.py game.db changes.json old/followup.json repeat.json --maps materials
~~~

The first command retains only matching isolated observations. The second re-aims earlier local cameras at changed geometry. Inspect the centre hit, front samples and surrounding blockers. A changed family may have been replaced entirely. Never substitute a nearby family. Check room, access and host evidence again where the actual setting matters. Incorporate the inspected findings into a new notes file, then regenerate the table.

From the repository root, verify every native pair and mip under the current encoder. Use a separate report directory for each build. Continuous mode can stage and discard one pair at a time. Use independent copies for bake trials. Check decoded colour, normal angle, specular error, alpha coverage and highlight movement. Require zero altered base-level cutout decisions at GREATER 127, checking every texel. Equal total coverage can hide a moved cutout. Rebuild an unproven channel. Reject a missing receipt or mismatched threshold even when file sizes agree. Inspect worse outliers individually. A rolling survey cannot prove that the installation contains those bytes.

~~~sh
python tools/surface_survey.py work/Gideon work/report --continuous
python tools/survey_check.py work/Gideon --reports work/report --require-current
~~~

After transfer repeat the check with `--require-installed`. From the repository root run the following with the same absolute project path on `PYTHONPATH`. Substitute the registered origin in game units and supply real camera names.

~~~sh
python tools/sse_budget.py work/Gideon --anchor 0 0 --radius 2 --aspect 1.7777777778 --out work/budget
python tools/sse_readback.py work/Gideon --shapes work/shapes.csv --out work/readback.json
python tools/sse_visibility.py work/Gideon work/Gideon/survey/views.json Street West --resolution 1920 1080
python tools/colour_audit.py work/Gideon --only setts wash --with-spec --out work/paving-colour.json
~~~

Gideon uses 70 game units per metre, 4,096 per exterior cell and 128 per LAND sample. The budget tool estimates material batches from packed corners. Compare predictions with actual NIF shapes per reference. Track projected triangles and shapes separately. A small fitting repeated hundreds of times can dominate submissions. Compare worst routes, medians and high percentiles at identical poses and resolution. A two-cell radius models a five-by-five neighbourhood. Compare whole-reference and per-shape frusta with projected and nearest-pixel shape costs. The depth sampler treats both sides as opaque and counts all triangles in each qualifying shape. Test transparent holes, portals, terrain, shadows and extra passes separately.

For an isolated trial of one stock family, before the city exists, test src/consolidate.py with --repeat-stock KEY --step DX DY DZ --batch 2 and the measured --anchor. For mixed stock use one --batch-stock KEY per reviewed fixed component. Keep clean batches within a cell, away from lighting and occlusion boundaries. Exclude replaceable, interactive, motif-bearing and separately stained work. Compare per-instance IDs, UVs, tangent frames, hull corners, sockets, draw submissions and memory before and after.

For the workshop use docs/site-kit.md to export an isolated settlement and read it back with python -B tools/site_costs.py Trial site --data /path/to/Data. Check both origins and try a corrupted door owner, blocked arrival and swapped reservation. For a dense composition, run the following with the project reader on PYTHONPATH. Compare against a second run with the three named stock options omitted. Compare depth and colour at the same cameras. Archive the writer digest, options and map receipts.

~~~sh
python -B tools/compose_costs.py examples/court-market.json --writer /path/to/nifwrite --data /path/to/Data --views examples/court-cameras.json --image depth.png --batch-stock ProcessionTread --batch-stock ProcessionBond --batch-stock ProcessionCheek --limit 150 --span 3 > court.json
~~~

A merged stair can submit fewer shapes and more triangles from the approach. Measure both and include the extra mesh bytes. For a composed court use --fired-roofs with --cards in the cost tool and --fired-roofs with --leafcards in the viewer. For a new independent site select firedRoofs in the game-profile plan or --fired-roofs on new-site. Verify the retained list of affected keys and compare default builds first. The option can reuse near fired stock with staggered laps on distant roofs. Removing the last clay reference saves a whole texture pair. Even one small drain elbow or a neighbouring building can erase that saving. Count all active and neighbouring files by path at every mip. Compare the ridge, eaves, chimney cuts and plaza paving at a fixed camera. Check distant-only textures, near-only textures and their union during transitions. Benchmark on the target machine.

For a complete fit matrix use a clean output path and the reader on PYTHONPATH. In the prepared site run python -B src/fit_test.py. From the repository root run python -B tools/refit_transfer.py work/Gideon/Review/refit.json --root . --writer /path/to/nifwrite --output ../FitTransfer. Review the current source hashes and coverage.json. Reject changed inputs, missed constructors, conflicting bindings, missing door frames and unexplained omission of a distant mesh. Keep reservations separate. Test scaled ivy and creepers at non-round heights. Preserve the precise vertical ratio where historical rounding would break the placement. Inspect vegetation using the masked game build separately.

Read docs/refit-transfer.md. Run python -B tools/refit_triage.py ../FitTransfer --top 10. Identify the actual worst trial per recipe, stock key, scale and metric. Use measured hardware limits where available. Keep mutually exclusive alternatives separate. Run python -B tools/refit_delta.py ../Before ../FitTransfer with matching refit data, compiler and poses. Inspect each changed file, including equal-cost replacements. Changes to interfaces or layout require a fresh baseline. Read back exported collision, material paths and tangents and repeat the fixed cameras. Preserve original receipts and note each remaining risk. This is an offline engineering check.

Keep full detail wherever the player can reach an eave. For a site-specific alternative pass all shared placements, conservative local bounds, complete access polygons and their maximum foot heights in metres to review/roof_access.py shortlist. Include adjacent terraces, wall walks, roofs, grade and playable additions. Default to the full build. Only set reviewed=True after checking coverage. Use the returned selected keys with roofing.compact_hips only after matching views of tile lips, courses, crests and undersides. The trial uses a four metre horizontal margin and over four metres of vertical separation above 1.83 m eyes. Invalidate that choice if a low copy, high approach or unreviewed site reuses the stock. Benchmark before shipping.

## Pack every export

Every Skyrim SE export packs the city by default. `src/pack.py` groups nearby fixed pieces of one section and one 4,096-unit exterior cell into shared meshes and stores a repeated arrangement once. It keeps doors, hatches, strongboxes, lamps and light carriers, signs, banners, marks, motif carriers, climbing plants, water and land independent. It splits any group that makes a registered camera materially worse than the modular export, or that puts a merged shape within reach of more lamps than the limit. A merged mesh welds vertices and breaks shapes only between its members, so each member keeps its own vertices and tangent frames.

The stage runs without being asked. `python tools/city.py review` runs `python src/pack.py --check`, which plans, counts and gates without writing a mesh and leaves `Review/pack.json`, `Review/pack-views.csv` and `Review/lamps.json`. `python tools/city.py new-site` runs the same check on the new site. `python tools/city.py transfer` and `targets/skyrim-se/site_export.py` write the packed site, export it with the same writer and read both exports back. They compare every grouped corner position, half-float UV, normal, tangent, collision corner and layer, socket, cell and section with the modular meshes, require unmerged meshes to match byte for byte and stop before anything is kept. The same stage writes the object LOD candidates beside `Data` as `LOD` and reads each one back. Keep the modular survey as the editable source. Use `python tools/city.py transfer --modular`, `PACK=0` or `site_export.py --modular` only to edit or diagnose.

Packing follows the final placements, so run it on the build that ships. When parallel work merges, rebuild and review the integrated city, then transfer it. Never pack the editable survey in place.

A new city needs no policy file. The kit defaults in `pack.DEFAULT` were measured on Gideon: 2,000 weighted extra stored triangles per saved near shape, a 10 m span, caps of 40,000 triangles per candidate piece, 6,000 per shape and 150,000 per group, and a camera rule that allows the larger of 5 percent or 10 shapes and 10 percent or 20,000 triangles above the modular cost unless the view still ends below the modular median. Lamps are the `light` sockets of lamp stock with a planning reach of 512 units, a proposed radius never below 256 units and at most four per shape. Object LOD uses Skyrim's 90th percentile blocks, 9,327 triangles at LOD4 and 14,263 at LOD8, and skips statics under 512 units. To tune a city, write only the changed keys in `cities/<city>/pack.json`. Unknown keys fail. Compare candidate policies with `pack.plan` and `pack.measure` on the same atlas: references, near and distant shapes, the 95th percentile camera shapes, extra stored triangles, groups split and the worst culling-bound growth. Choose the knee, where a larger limit or span buys few shapes for many stored triangles or much wider bounds. After an accepted rebuild run `python src/pack.py --check --record` and copy the printed `budget` block into the policy. Later reviews then fail when a recorded metric rises by more than `tolerance`.

Lamps get a proposed radius and shadow flag each. Where a near shape is reached by more than four lamps, the farther lamps are shortened to stop short of it, never below the floor. Shadows go to the widest lamps first while no lamp is reached by more than four casters. Packing may not add shapes over the limit, and a recorded budget stops the count from rising. `Review/lamps.json` holds the proposals for the downstream light records. A large unmerged ground or wall piece the lamps stand on stays crowded at any radius, so the stage cuts it along lamp reach: its near triangles are regrouped into grid cells, one shape each, with no corner moved, and the readback compares the same triangles and tangents. Packed sites write the object LOD tier with no setting, through `site_export.py` as well as `transfer`.

For built-in fittings, declare light sockets explicitly in `lights.roles` by stock name. Give window markers a null role and include every emitter host in `separate`. Check the number and transformed position of the individual fittings after export. A single arch may have several. Keep the unmodified plan as a control.

Compare the decoded near and mid shapes at the same proposed radii. Where the mid mesh combines several lit patches, try `"midCut":[2,3,4]` inside `lights`. The planner tries the smallest listed grid that clears every affected instance of a material, then checks the packed groups. Any remaining mid overload fails this opt-in check. An empty list preserves the original policy. If the candidate grids all fail, identify the exact stock, installed row, material and shape from the packed light trace. Measure each individual triangle against the unchanged light reaches to distinguish grouping from intrinsic overlap. Test additional bounded grid counts locally; choose the smallest passing candidate across affected instances, record the failed counts, and rerun the complete pack gate and NIF readback with unchanged reach, sockets and caps. Compare the extra shapes, unique referenced mesh bytes and runtime caveats before integrating the proposal into broader site policy. Record extra shapes and bytes, compare triangle corners, tangents, collision and sockets, and check standalone site exports even with zero merges. Report sphere, box and vertex overlaps separately. Keep any conservative warnings for an in-game test of shadows and light switching at both distances.

Every static at least 512 units across gets object LOD massing in `src/objectlod.py`: the k-DOP of its distant geometry along the six axes and its largest face directions. It keeps bounds, wall planes and roof pitches, fills openings and drops joinery, dressing and the base. A piece the massing would overfill in an axis view, such as a curved lane, a stair or an L plan, is halved along its longest extent and massed per half. Each LOD block takes the finest option of face directions and split depth that keeps it within budget, and a kind shared by several blocks takes the coarsest of theirs. Merged models are massed member by member in their own frame. Each face has one material and UVs inside 0..1, so the generator can atlas it. The stage writes `LOD/meshes/.../<mesh>_lod_0.nif` (LOD4) and `_lod_1.nif` (LOD8) with the writer's `--lod` layout, a BSFadeNode with lit tri shapes and no collision. It checks every file's triangles, UVs and bounds and lists them in `LOD/lod.json`. The gate fails when a block cannot fit even at the coarsest option. Override `lod` keys in `pack.json` only with a measured reason. Compare the mid tier and the massing in one far camera beyond the loaded cells and check that outline and roofline read the same. The distant `_lod_0.nif` in `Data` is a mid tier for the explorer, renders and planning. It is not for the LOD generator.

Measure the silhouette of statics that frame large openings (gate, arcade, bridge, crenels) in the actual decoded world LOD. A bounding hull can turn a gate into an opaque wall even when triangle cost and bounds pass. Use orthographic coverage/IoU by corresponding view and finite aperture rays against the decoded near and LOD geometry. Retain the failed massing proof; devise a shape-aware reduced variant if the opening matters to silhouette, and test the same ray/coverage set on held-back sizes and orientations. Keep animated barriers and native usable references independent in both packing and registration. A static raised/closed model pair alone cannot certify the moving object.


Read the other offline economies in `Review/pack.json`: texture pairs per cell, the mid tier's block density, large stock without a distant mesh, small stock with one, heavy near stock, collision boxes and alpha-tested triangles. They are planning counts. A readback failure names the metric, its largest difference, the packed row and its original rows. Repair the generator that made those pieces rather than the threshold. Occlusion planes, room bounds and portals, persistence, the LOD generator run, light records and frame times belong to the game project. docs/performance.md lists every economy with its status, evidence and the Gideon measurements.

## Audit a populated sample before multiplying it

Freeze one occupied assembly at the game profile. Reconcile its atlas and geometry digests with the rendered frames. Decode modular near and mid NIFs, count actual material shapes, verify UV survival and compare collision with the source. Multiply by occurrences, rank by both triangles and shapes, then inspect the heaviest repeats. Compare the unchanged modular control with the candidate in every affected camera. Report increased triangles where merging broadens the visible bounds, even when the shape count falls.

List every proposed point light by host, socket, position and intended function. A window sill called light can be an aperture marker. A lamp can sit inside a larger gate mesh. Check both false inclusions and omissions against geometry. Compare the default plan, a diagnostic with the suspect class isolated and a fitted-light scenario that preserves actual emitters. Keep the radius, overlap and shadow rules fixed. A clean result after removing all emitters cannot validate lighting. Preserve the failed control. Retest changed rules across other sites and the full atlas, then check packed readback, actual light records, culling and frame times in game.

## Verify export and engine behaviour

Read the saved SSE `BSFadeNode`, each `BSTriShape`, bounds, material paths and collision independently. The writer caps vertices and triangles at 65,535 each. The exporter splits material groups at 60,000 corners before welding. Keep opposite UV handedness separate, reject collapsed half-precision charts and test mirrored tangent frames. Verify optional vertex RGB soil without enabling vertex alpha. Merge fixed shapes only within compatible visibility, cell, material and light boundaries. Preserve independent doors and lamps. Track increased unique bytes and broader culling bounds.

A door piece takes its record role from `reservations.DOORS`, read by the export, the packing stage, the staging and the almanac alike. An `entry` or `trap` door loads a reserved interior. A `gallery` casement and a `swing` leaf do not. The `swing` role comes from sockets, not piece names. A frame piece, such as a gate screen, marks each hinge with a `swing` socket at the leaf's open pose, the leaf running along its local -Y, and marks the far side of the opening with the frame's other `swing` socket or, for a single leaf, a `strike` socket. Any piece placed exactly on a `swing` socket in the same section becomes a same-cell DOOR reference with the `swing` role: `reservations.swings(city)` finds it, and `reservations.door_roles(city)` adds it to the table for the export, staging and almanac. Read roles through `door_roles(city)` wherever a layout is in hand, as tools/refit_transfer.py does for each trial; `DOORS` alone misses a leaf that a new frame hangs. Its hand is the turn that closes it towards the opening (anticlockwise is left), its arc the whole-degree angle from the open leaf to that direction, and its hinge the placement origin. The staged record carries the hinge, hand, arc, closed yaw, `load` false, `sameCell` true and `default` open. Keep the leaf independent of packing. Prove the open leaf clear of the body sweep on both sides and the closed pose inside its reveal. Leave the activation, animation and navmesh link to the game project.

For each simultaneous lighting state add `--lights scenario.json` to readback using a JSON array of point lights. Each entry needs a unique `id`, `pos` as three survey coordinates and effective `radius`, all distances in game units. Include neighbouring lights reaching into the scene. An omitted scenario leaves exposure unmeasured. Investigate more than four lights touching a shape. Vertex witnesses and oriented boxes bracket possible intersections. Check overlap at actor positions separately. Argonia observed up to six lights and four shadow casters at one spot across 63 interiors in `tools/places/interiors.py` lines 667–710. Use these as placement guidance. Verify shadow selection in motion. Inspect room bounds and portals from both sides. Window emission, light spill and time switching need separate game records and tests.

Keep each representation in its own directory. Run leaf_transfer.py for the card build. Run finish.py, native_maps.py and the soil and atlas steps on the same build, then dds.py and native_maps.py --game. Run `python src/surface_bake.py --verify` before transfer. A valid DDS header can hide an outdated specular mask. Regenerate only the listed materials with the same bake tool. Verify that staged DDS checksums match both the survey and shifted project immediately before publication. Keep the separate alpha field and web cutout intact. Do not add optional cutout materials to the permanent opaque index. Check the actual holder, collision, mip hashes, shader flags and decoded alpha on survey, shifted and soiled exports.

Check the stream revision against the reader and writer. The stained path uses v3 linear corner RGB with the substrate texture paths. Verify redcedar on cedar with no additional resident texture pair. Verify soil multiplication and unchanged clean wood. Record the selected profile, hashes and effective options at emission. A protected standalone projection still needs its own assembly and transfer checks.

When a city adds a new material recipe, declare it explicitly in its manifest. Reject unknown or duplicate declarations before any maps are written. Test the older default recipes, random sequences, scale and response tables, generated normal-map uniqueness and the actual native writer. For shared shader changes, export the same existing stock with the previous and new writer and compare the actual output bytes or decoded properties. Preserve tested default refresh choices and keep optional materials out of cities that do not use them. In addition to focused tests, attempt the entire source suite and reproduce inherited fixture failures against the earlier revision. When creating another source folder, list it in the city manifest and run preparation, source discovery and duplicate-name checks before publishing. A source-only render in a temporary staging tree is insufficient if the prepared city cannot find the module.

For Gideon, follow `docs/argonia.md` through `python tools/city.py transfer`. Another city transfers with `python tools/city.py --site cities/NAME transfer`: its namespace, the plan.json `namespace` or else the folder name, selects the downstream place anchor, the reservation IDs, the mesh folder Data/meshes/Argonia/<Namespace> and the registration entry, while textures stay in the shared library. The transfer produces a packed, read-back draft for integration. Verify the registered references, near collision and navmesh. Check the staged `LOD` candidates for alignment, coverage and absence of collision. Generate world LOD downstream from `LOD`, as docs/argonia.md describes, never from the mid tier. Measure the ground the built work needs against the destination heightmap with `tools/terrain_delta.py` and hand over its required patch and blend skirt with the draft, as docs/terrain-delta.md describes. Test near and distant transitions, door loads, reloads, shadow flicker and traversal in Skyrim SE. Record hardware, save, shader stack, weather and camera path. Compare CPU and GPU frame times, high-percentile stalls and memory under travel, combat, foliage and actor load. Offline counts establish risk. Claim performance only from the tested runtime.

For world-object proxies, measure silhouettes in both orthogonal elevations
and in plan against the actual mid stream, with aperture rays and separated
crown/roof silhouettes. Convex whole-piece massing can fill a large gate or
an arcade. A profile extruded to maximum depth can preserve the front while
wrongly fattening side views. Use measured depth bands with a shared contact
interface, separate crown and roof profiles and material-island cuts where
the source requires them. Verify dense material joins in the actual decoded
NIF, aperture rays at both LOD cuts, supported crowns, the worst block
budget, independent moving reference exclusion and representative held-back
views. Keep the refined treatment opt-in, replay old default stock exactly,
and inspect actual transitions and world atlas in game. A reduced silhouette
error does not establish real frame cost. If two LOD cuts have identical
geometry, count the actual files/unique data and evaluate whether a coarser
cut meets the same aperture and silhouette acceptance.

When several independently repaired mid features meet in one test assembly,
rebuild them together at the current source revision. Compare the unchanged
near atlas, actual collision and socket positions, routes, view clearances,
packed costs and lighting, then repeat the matching fixed cameras. Preserve
the smallest useful composite receipt alongside the individual study and
native enlarged crops. Changes to a later optional feature should reproduce
the previous default assembly and stills exactly where the new path is
inactive.

## Register optional alpha sheets without collisions

When another leaf, crop, cloth or other approved cutout needs a different atlas, allocate a distinct branch-unique material stem in the shared texture namespace. Reserve the stem and its one authoritative recipe across cities; a second incompatible recipe needs a different key. Keep the existing sheet and default constructors unchanged. Opt in explicitly at mesh creation, validate the selected surface table and atlas coordinates, scope the finish, relief and exposure registries and restore them after the build. The baked atlas, not an environment flag in a later process, is authoritative for transfer. Define the material through native maps, preview, UV handling, DDS encoder, writer, consolidation, LOD, readback and publication gates before allowing it in a combined scene. Reject unknown keys, missing channels, mismatched scope or conflicting paths. Reuse the existing card operator, not another placement/render stack.

Provide independent colour, normal, roughness and coverage channels, preserve each authored tile's root and opaque/transparent regions and use the correct per-material mask on primary, shadow and ambient rays. Decode the two actual BC3 DDS files for every active sheet. At base level require zero changes in the GREATER 127 classification under both decoder roundings; inspect filtered lower mips, thin stems and tiny-tail coverage and record losses. Verify 12 levels for a 2048-square map, including the full blocks in the smallest mip tails. Measure each sheet's unique compressed mip bytes and explicitly separate payload from measured runtime memory. Compare exact texture stems, cutout triangle counts, shader flags, packed UVs and collision for two distinct active sheets plus opaque stock in one exported near/mid sample. Replay the previous default with the old and new writer and require byte-identical ordinary NIFs or investigate the decoded differences. Test fresh, stale, single-sheet and mixed-sheet variants; verify accepted data and keep unresolved full-scene render, LOD and engine transitions open. Never use an opaque renderer or a leaf-only mask to grade a different alpha sheet. Recreate affected bake and review receipts when the common program digest changes.

## Separate material diagnostics from installed lighting

Use the exact frozen atlas and matched camera for a targeted material question (for example, moisture response or loss of weave at a distant cut). Compare source mip pyramids with independently decoded BC maps using the same projected texel footprints and tangent convention; restore the green orientation when comparing in the authoring basis. Record the native source, decoded output hashes, chosen mip, incidence angles and affected first-hit pixels belonging to the exact material. An isolated fixed grazing diffuse source, an absolute-difference view or an emphasis mask can reveal weak normals or compression loss. Label exaggerated differences, excluded channels, omitted shadows/specular, sampling and diagnostic light settings. Do not convert this into a judgement of installed lighting, appearance in motion or frame cost. Repeat ordinary day and relevant night views and the actual lamp host/sockets, reach, shade selection and occluding geometry with decoded exports. Keep real Skyrim lighting and runtime verification independently pending until observed.

## Sources

Use `docs/physical-stock.md`, `docs/readback.md`, `docs/bc3.md` and `docs/daylight-skyrim.md`. In skyrim-argonia revision `178468086b13c6e84183ccf4e208deb22f32463d`, see `docs/research/new-art/buildings.md` lines 114 and 385–403, `docs/research/new-art/skyrim-asset-pipeline.md` lines 232–239, `docs/research/new-art/vegetation-and-vessels-by-hand.md` and `tools/newworld/niflod/niflod.cpp`.
