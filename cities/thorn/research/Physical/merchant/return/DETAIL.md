# How much detail survives the distance switch?

21 December 2026 · Level 1 · Merchant street · review open

[Whole street, generated study and original failure](README.md) · [Latest checks](../../../../progress/) · [Construction source](../../../../../../kits/thornmarsh/high_gable.py)

## The amber gable

![Near model, original mid model, flat repair and returned edges in reading order](switch.jpg)

- **Top left** shows the near model at the entrance. **Top right** shows the old mid model at the same lens. All five bronze bars vanish.
- **Bottom left** restores the fronts with ten triangles. A thin gap separates the bars from their shadows.
- **Bottom right** carries the top and bottom edges back to the glass. The five divisions now read as solid in the forced switch. The finer boarding beside the window still drops out.

[Mesh and image digests](switch.json) · [Near view](corner.jpg) · [Forced mid view](corner-far.jpg)

The mid gable goes from 1,464 to 1,494 triangles. The assembly grows by 1,860 exported bytes with the same 574 mid shapes. Near geometry is byte-identical. Both gable widths have a regression test for section, placement, winding and collision. Actual switching distance, moving highlights and the distant world model remain open.

## Follow the feature across cameras

[Study](study.jpg) · [Feature assignments and outstanding defects](matches.json) · [Pixel bounds and input hashes](pairs.json) · [Camera and first-hit checks](detail.json)

Read each strip left to right as study, grey model and finished model. Groups follow A1–D1, A2–D2 and A3–D3. Use the second view for the shop return and paving. Use the low view for the carved basin. The enlarged pairs cover all twelve cells in both passes. Ten subjects can be located. The palace and shrine are missing. This count describes coverage only.

![Twelve comparisons using three camera positions](zooms.jpg)

The 16 × 12 and 40 × 30 ray grids found no first hits within 0.4 m. Of 862 hits on the finer entrance grid, three hit reverse faces. The elevated and low grids have none. The unlit background still shows through gaps either side of the trial stair and beside the east frontage. Low inspection separates the mask teeth and damp blocks from the lozenges. The two outlets still need jade, water and splash. The shop still lacks the high planted balcony. [Low grey](spout-grey.jpg) · [Low finished](spout.jpg) · [High grey](turn-grey.jpg) · [High finished](turn.jpg)

## Skyrim SE sample

[Full cost breakdown and emitter proposals](cost.json) · [Shared packing rules](../../../../../../docs/performance.md)

The sample writes and decodes 25 near and 25 mid modular NIFs in temporary storage. It checks material groups, shapes, UV survival and near collision against the same prepared geometry. Across 81 placements four roof stops alone use 95,452 near triangles, eight planted pots use 63,248 and nineteen palace window modules use 209 near shapes.

| Plan at the sample origin | Proposed lights | Near shapes | Mid shapes | Shapes over four lights | Result |
| --- | ---: | ---: | ---: | ---: | --- |
| Modular control | — | 614 | 574 | — | 536,133 near triangles |
| Default packing | 29 | 1,226 | 537 | 127 | Both cameras fail |
| Omit window markers | 0 | 303 | 286 | 0 | Diagnostic only |
| Eight lanterns and four braziers | 12 | 339 | 303 | 0 | Local plan passes both cameras |

The shared selector treated sill markers on two window types as point lights while missing embedded fittings. Keeping the real hosts independent and selecting their actual sockets reduced splits from 651 to 17. The street camera drops from 514 to 306 planned shapes while triangles rise from 484,823 to 506,774. The high camera drops from 492 to 240 shapes and rises from 397,431 to 397,815 triangles. These are estimates before occlusion. The default check still fails. The first trial changed a temporary copy. The current cost report uses the explicit socket roles and includes the subsequent mid repair.

**Follow-up.** [Decoded mesh checks, original failure and mid repair](../lamps/) record the export with all twelve actual fittings.

**Original next check.** Give aperture and emitter sockets distinct roles through a reusable rule. Replay existing cities, require all twelve real positions, keep lighting limits, and decode the packed output against the modular control. Recheck the worst cameras with neighbouring buildings. Validate the stained and compressed materials, foliage cutouts, full district packing, world LOD, in-game shadows and measured CPU and GPU frame times before claiming performance.

## Replay

Use [the workshop environment](../../../../workshop/), matching prepared materials, the compiled Skyrim writer and a local game project checkout on PYTHONPATH for its NIF reader. Run from the repository root. Keep the full pairs under work/Review. The repository carries one set of original frames and the compact comparison record.

~~~sh
python cities/thorn/workshop/market/merchant_corner.py --folded
python cities/thorn/workshop/market/corner_detail.py
python cities/thorn/workshop/market/return_check.py
python cities/thorn/workshop/market/fold_fit.py
python cities/thorn/workshop/market/corner_cost.py --diagnose
python cities/thorn/workshop/market/corner_matches.py work/Review/MerchantPairs
cmp work/Review/MerchantPairs/pairs.json cities/thorn/research/Physical/merchant/return/pairs.json
~~~

Choose a fresh destination for the last two commands. The cost diagnostic prints both failures and proposals. Without --diagnose the same command returns an error on a failed gate. When changing the geometry, update cost.json from the diagnostic after inspecting it. The comparison rejects stale frames, inconsistent lighting or a mesh mismatch. Both archives include the original frames, enlarged pairs, contact sheets, verdicts per cell and integrity manifests.
