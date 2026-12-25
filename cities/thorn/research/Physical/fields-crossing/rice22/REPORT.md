# Saltrice masked-stock experiment 22 — 21 Dec 2026

## Scope

Second physical construction method for the same mature crop design developed in rice21. Reuses that frozen generated study and actual field culvert control geometry. Three creased cutout strips per root with varied deterministic yaw/height, four atlas variants, two short real heel strips, same root/contact/route and alternate harvest reservation design. The prior opaque method remains available. No moving crop, native FLOR, effect, water or harvest binding is authored.

**Isolated technology proof:** the test uses the engine's existing leafcards material slot and native renderer flags. The atlas replaces that slot only in the scratch material directory. Its reuse in a site with existing vegetation requires a new independent material key and a coexistence regression test; never copy the replacement onto the workshop's existing shared leafcards maps. No live files changed.

## Measures

- 63 roots: 38,808 near / 8,972 mid triangles in opaque control. This candidate: 2,520 near, 1,260 mid (reductions 93.5%, 86.0%), with two shapes and no collision. Native Skyrim readback 202,003 / 89,227 bytes; 0 exact position/colour error, UV and compressed normals within the asserted tolerances. Native flags and textures, actual triangles, zero collision and alternate use audited in `results/native.json`.
- Alternate 16 roots: 640 / 320 triangles, 52,227 / 23,427 bytes, two native shapes. Two reservation radii 0.48 m, nearest triangle distances 0.623/0.823 m near and 0.633/0.810 m mid. No route/ditch intersection.
- Each root penetrates the substrate about 24–30 mm. The original culvert and terrain/context mesh bytes are unchanged in the comparison build. See `results/first/physical.json` for bounds, test conditions, source and atlas digests.
- Atlas generated deterministically at 2048²; four distinct tufts with curved leaf blades, branched panicles and normal material detail. Existing Skyrim BC3 encode and DDS readback (12 levels): diffuse/normal 5,592,560 bytes apiece. At top mip exact source mask coverage 967,619 texels, zero decisions flipped at alpha threshold. Last 2×2 and 1×1 mips have zero coverage. The field needs distance-dependent massing/LOD; tiny mip loss is an explicit unresolved limitation. See `results/dds.json`.
- Source material maps, generated native files, and atlas binaries are regenerable temporary files. `materials/rice-atlas.jpg`, its hashes/coverage and the native readback preserve the committed evidence.

## Visual

Full matched eye, close, held, alternate near and grey, eye forced-mid, and same-camera opaque control. Actual alpha is respected during primary, sunlight and AO ray intersections. This is a diagnostic material render with a neutral dark backdrop; no actual game mip selection/lighting proof. All 24 enlarged native comparisons opened and examined (the two passes separately), see `visual-review.md`, `matches.json` and `compact-pairs` for hashed reconstruction.

The new candidate fills the reference's crop mass much better than the expensive opaque version. Grain heads remain too thick, gold-heavy and repetitive, side-on planes conspicuous close by, root stems insufficiently separated, leaf variations limited, and soil still plain. The crop keeps the measured bank and path reserve. No subject grade.

## Next concrete experiment

Implement a separate shared alpha-atlas registry/key for saltrice without changing existing ivy/reed leafcards (Fabric/material IDs, material finish, renderer and alpha-ray lookup, DDS encoder and native writer/packer). Produce a combined sample containing preexisting leafcards + saltrice, prove existing geometry/texture hashes unchanged and distinct DDS paths with proper alpha/shader/tangent readback, then test a thinner, varied-grain atlas with more fine lean leaf silhouettes and greater variant orientations. Use retained same-lens crop reference and require measured reservations/contact and rerender both passes, with a targeted new study if the botanical design changes. Follow with aggregate plot and distant massing test, preserve actual mip and transition failure evidence. Engine check remains pending.

The eye camera covered 372,574 masked primary pixels near and 373,852 at forced mid (0.343% greater in count). This counts pixels only; it does not establish their positional overlap. Current distant alpha-test mip coverage falls to zero; field-level far testing is mandatory.
