# Palace tier / pylon relief refinement · L1-01 · 21 December 2026

**Open measured and visually inspected physical trial. No graded completion.** [Before/after actual assembly](before-after.jpg) · [New generated study](study.jpg) · [Actual inner gallery](gallery-close.jpg) · [Actual pylon / reverse](side.jpg) · [Actual lower arches and joins](lower-left.jpg) · [Finish correspondence](zooms.jpg) · [Grey correspondence](grey-zooms.jpg).

This follows the [initial occupied tier trial](../tier/README.md) and keeps its measured dimensions, collision, court and access. The fresh close architectural study used the approved overview and daylight materials, the actual first hearing view, crest, and arcade; [prompt](study.txt) and [source hashes](inputs.sha256) preserve these inputs. It develops the actual built architecture's small features, not a city-layout revision. The original approved crest is unchanged. The current footprint is still a representative stock assembly, with the intended larger nested palace tier geometry and full interior programme awaiting site development.

## Implementation and corrective iterations

- Fitted dark opaque pointed fanlights and actual radiating bronze mullions preserve the glazing silhouettes. Timber gallery posts have keyed wood capitals, brackets and short eaves blocks. The canopy overhang still bears on real posts.
- Each open balustrade bay now uses two joined crossed stone infills, small centre ribs, segmented coping, and near bronze bosses. The full conservative guard collision remains unchanged. Real apertures are tested independently in both visual cuts.
- Two projecting mitred stone belts around the battered pylon and shallow bronze/black lozenges provide continuous ornament on formerly blank side faces, with compact solid profiles and corner bevels. The pylon bears on the original documented stone piers.
- The first budgets exceeded the original thresholds ([first failure](first-budget-fail.log), [last budget trial](last-budget-fail.log)). Use efficient small prism bars and omit faces internal to mid stair-guard members. Both crossed infills and the central rib remain in mid; micro bosses and finer trim are near-only. All original caps then passed.
- A first actual textured build showed inverse-wound lozenge surfaces ([before](first-winding-side.jpg), [receipt](first-winding-receipt.json)). Correct the extrusion order for both pylon side directions. The hearing view's reverse-face count decreases 215→0; the held reverse side 897→11, the same residual count as the initial prototype. Actual gallery-close near reverse 0 and mid 18. Investigate those residual pixels at export; no material is missing. [Final build log](build.log).

## Independent geometry measurements

[Stock invariant receipt](invariants.json), [full baked mesh, walk and camera receipt](receipt.json), [tests](tests.log). Seven unit tests passed, including new actual near/mid rays through the rail void and fanlight and onto each side's pylon belt/diamond. Original strict per-stock triangle budgets are preserved.

| Independent stock | Initial near | Current near | Initial mid | Current mid |
|---|---:|---:|---:|---:|
| Occupied tier, 19.2 × 9.6 × 3.4m | 29,610 | 29,975 | 6,400 | 6,484 |
| Alternative canopy gallery | 10,039 | 11,624 | 3,052 | 3,260 |
| South tall pylon | 6,501 | 7,725 | 3,288 | 3,788 |
| Alternative 7.2 × 4.8 × 12.7m pylon | 6,327 | 7,415 | 3,288 | 3,776 |

Full representative assembly 71,279→74,435 near and 16,044→16,836 mid. Every stock collision triangle array SHA256 is identical to the previous physical sample, every near/mid hull bound agrees within 1e-12 m, all sockets equal. Actual upper pylon side ornament projection is 59mm near and 50mm mid, including the 40mm belt; the deeper reference's carved recessures are still missing.

Both render and collision routes reach the original eleven destinations. Independent original separate native leaves block passage in closed position and both doors open clear; original stairs retain maximum sampled height error 1.824mm visual and 0.000114mm collision. [Final lower close camera log](lower.log) records the rebuilt identical atlas and mesh hashes. No site, terrain, native engine or packed NIF verification is implied.

## Twelve-cell and LOD review

[Matches](matches.json), [correspondence summary](pairs.json) and [verified native source/crop/zoom hashes](native-pairs.json). Each final corresponding cell was opened at enlarged native crop in both passes. All twelve cells have corresponding features, with partial and missing subfeatures named in the defects field. The full native archive was independently checksummed locally using the existing correspondence tool. The preserved full study and camera source images plus exact crop definitions reproduce the larger archives; the compact overview sheets avoid keeping duplicate native crop archives. Three matched near/mid views plus the additional gallery-close show the true forced mid cut with identical lens/sun, actual source hash, and unchanged archive transforms.

- A1/B1: continuous gallery rail silhouette and stone bars. The study uses thicker, less regular coping and tighter carving. The actual rail profiles read thinner at distance.
- C1/D1: near and mid retain the existing crest and crown motifs. Triangular inserts lack reference-depth recesses; wall faces are plainer and colour contrasts flatter. Fine seams in upper cornice corners require attention.
- A2/B2: new fanlights, capital and crossed stone rail detail are present and measurable; shallower actual eaves joists and flat soffit hide the intended beam depth. Rail sparsity and uniformly clean block cuts remain.
- C2/D2: deep massive pylon side and its new belts, shallow lozenges and continuous stone profiles appear in the actual model; the stone panels' apparent flatness and reference relief complexity remain deficient.
- A3/B3/D3: lower eye-height cameras show real doors, arched through-ways, jambs, splash course, ties, quoins and occupied floor. Study has deep and varied stone intrados, structural brick patches, finer surface wear, wet moss/joints, more weathered paving and dirt; our finishing is less detailed. C3 confirms bearing and continuity across this facade. Surface chips/brick losses are primarily texture, not true carved stone and brick relief.
- Same-lens forced-mid images retain key rail apertures, radial fanlight silhouette, original crest and pylon belts. Small bronze bosses disappear as intended, the relief profile flattens slightly above the upper court. Compare the lower structural arch geometry physically unchanged. Actual distance-transition, far/world LOD, material/shader/NIF readback, packed equivalence and engine checks remain outstanding.

## Next concrete experiment

Generate a fresh masonry and eave close-up conditioned on this measured stock plus approved overview/day-market reference. Add genuine shallow eroded plaster/brick transitions, recessed triangular and keyed relief; retain the crown and actual sockets, near/mid hull and collision. Add proper stone arch inner lining and restrained dark vertical humid staining at drain outlets, and profile the underside of canopy purlins and corbels with genuine bearing. Reuse the ground-dressing and roof channel stock for a connected gutter path to drainage, add measured flag joints and mud in hearing ground without changing walking heights. Rerender each previous main camera (same lens), close lower arcade and held reverse; keep near/mid original budgets, actual route and door checks. Test an alternative size. Confirm all eleven destinations again, original two doors still clear, seven current tests and new contact rays, no new unsupported geometry or material errors. Expand into the actual nested palace tier site and further upper pylon only under programme/terrain checks. Native fixtures and all private/upper routes still require explicit placement and engine handoff.

## Reproduce

From root, same material/RECAST and profile setup documented in [initial trial](../tier/README.md):

```sh
python -m unittest discover -s tests -p test_palace_tier.py -v
python cities/thorn/workshop/palace/palace_review.py --full --out /tmp/thorn-palace-detail-rebuild
python cities/thorn/workshop/palace/palace_matches.py cities/thorn/research/Physical/palace/tier-detail /tmp/thorn-palace-detail-native
```

The current review helper adds lower-left/right and gallery-close cameras; the correspondence helper also accepts the preceding archived source set. Full source and source-image hashes are recorded below. The measured physical prototype does not certify the whole L1-01 family.
