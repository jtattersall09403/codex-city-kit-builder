# Carrying grain through the interior detail change

21 December 2026 · L1-01 · Physical diagnostic, ungraded

[Generated material study](study.png) · [Actual near](../contact-20261221/frames/Ulvarys-ShelfJoints-0.jpg) · [Failed mid](../contact-20261221/frames/Ulvarys-ShelfJoints-1.jpg) · [Revised mid](frames/Ulvarys-ShelfJoints-1.jpg)

The [prior measurement](../contact-20261221/grain.json) shows an 87.878–89.953° turn in the fibres of all three compact work surfaces. Aim for at most 3° departure from the span at both detail levels. Preserve every near surface, the 60 mm thickness, the clear depths and the bronze seats. Require the 1.32 m and 1.60 m variants to pass too.

The [prompt](prompt.txt) used the actual near and failed mid in that order, then the merchant street and exact overview. The [input manifest](inputs.sha256) identifies read-only copies under directory `46672d6d51f16b1f3051cfa4eb7fb80b60e93cbb68be626f3037351dc6938225`. Original output SHA-256 `5e4f7df2044ee694536729df31b0e3b79f82ae52a9590b5015bb98fc23f938bb`. The image shows three long boards side by side, with narrow seams, burnished cedar edges, stepped oxidised fittings below and vertical rear boards. Keep those two wood directions distinct.

The previous generator at 22d761e used a generic loft. Its distant path projects a different chart. The revised `kits/thornmarsh/dres_ledger_shelf.py`, SHA-256 `43a1e81806c4c1ad17f3f67488d5008d74d6d3aa414af7a94cd1e0abcbdd3290`, passes these rings directly to the workshop's existing `worked.loft_grain` with end grain enabled. No change to the global operator.

## Measurement

[Independent probe](verify.py) · [Results](result.json) · [Native receipt](native.json) · [Installed room checks](rooms/index.json) · [Occupied tests](rooms/occupied.json) · [Routes](rooms/roomcheck/index.json)

Each width uses a 17 × 9 downward grid on each board, from 200 mm inside either end, Y −170 to +157 mm. The ray hits determine the actual triangle. Inverting its UV Jacobian gives the physical V direction up to sign. Both atlas and decoded half-precision NIF pass all 2,754 hits each. Maximum absolute departure from the span, rounded up to 0.001° follows.

| Width | Near atlas | Near NIF | Mid atlas | Mid NIF | Added mid bytes |
|---|---:|---:|---:|---:|---:|
| 1.08 m | 0.129 | 0.129 | 0.142 | 0.142 | 1,216 |
| 1.32 m | 0.075 | 0.075 | 0.118 | 0.118 | 1,472 |
| 1.60 m | 0.125 | 0.125 | 0.137 | 0.137 | 1,472 |

Barycentric near-to-mid UV differences at corresponding hits stay below 0.000927 repeats per coordinate after removing integral wraps in both atlas and decoded NIF. This amounts to less than half a texel at the diagnostic 512 px, with production density still to review.

All three near NIFs and both installed near geometry binaries with their isolated fixtures are byte-identical to the previous trial. All decoded mid materials except oak and end grain have identical position, normal and UV streams. That includes the bronze, cedar and stone in the [prior bearing check](../contact-20261221/seating.json). Six exports had zero corner error in game units and maximum UV repeat error below 0.000484 with no UV triangle reversal. Compact totals remain 5,910 and 2,412 triangles with nine and eight shapes respectively. Native near collision retains 768 triangles. The interior motion proxy has no separate collision. No exterior far mesh applies to this stock.

Ulvarys and Riana retain routes to all 15 and 9 stations respectively with existing reserved objects in place. The [adapter](adapter/atlas-provenance.json) uses the same four checked integration blobs as the preceding fixture test, at checkout 2d8c1e3. Its historical branch field is fixed to f068089. [Direct plane tests](adapter/exact-plane-samples.json) across both rooms and all three boards are within 0.036 mm of declared elevations in visual and collision geometry. These are synthetic test loads only.

## Twelve-cell inspection

[Grey near](../contact-20261221/frames/Ulvarys-ShelfJoints-0-grey.jpg) · [Grey mid](frames/Ulvarys-ShelfJoints-1-grey.jpg) · [Grey camera](frames/grey.json) · [Finish camera](frames/finish.json) · [Feature rectangles](matches.json) · [Near finish example](near/finish/C3.png) · [Mid finish example](mid/finish/C3.png)

Opened each of 48 native pairs separately. Same pose, projection, 1120 × 840 viewport, renderer, light vector and six ambient samples in all four passes. Reused the verified near frames. Mid regenerated in grey and with the same diagnostic 512 px maps, no missing materials. The full study and frames, per-cut correspondence manifests and hashes allow regeneration of the crops. The C3 pairs preserve the direct comparison without duplicating all 48 images.

| Cell | Grey near → forced mid | Finish near → forced mid |
|---|---|---|
| A1 | Window mullion and narrow bronze turn persist. Raised diagonal leading vanishes. | Dark diamonds remain in the glass texture, far dimmer than the study. |
| B1 | Three corbel steps persist with sharper squared tips. Pin heads simplify. | Upper cedar fibres run along the edge. Fittings remain hard to distinguish from the wood. |
| C1 | Two round heads turn square and rear pins disappear. Right bearing still reads. | Long bronze step and vertical timber backing persist, without the study's glints. |
| D1 | Vertical return persists. Right stone joint loses its recessed course. | Thin greenish seam becomes a simple two-tone material break. |
| A2 | Sill bracket and stepped foot persist. Inset relief is barely legible on either. | Green sill square survives. Wall stains are coarse beside the dark foot. |
| B2 | Middle apron and its end pins still project. Joint to pier becomes flatter. | Middle deck now follows the cedar axis. The left end is unusually dark in both. |
| C2 | Clear middle surface and bracket persist. Four rear pin heads disappear. | Horizontal deck and vertical rear remain distinct across cuts. Right pin pair loses contrast. |
| D2 | Square plaque survives simplification of the stone seam. | Jade retains its bronze frame, while the adjacent plaster is blotchy. |
| A3 | Tile spacing persists. Joint bevels flatten. | Matte red tile variation persists without the study's damp glints. |
| B3 | Left peg pair, foot and double step remain. Base joints merge. | Lower board now follows its edge at both cuts. Green patina reads more clearly on stone than wood. |
| C3 | Lower working plane stays unbroken. Back pins vanish and rim simplifies. | Grain runs along the rail in both. Fine figure still differs slightly between cuts. Study seams read more clearly. |
| D3 | Right vertical bronze key survives. The course seam behind it disappears. | Step remains legible. Wall skirting and stains remain much darker than the reference. |

The held-back Riana near is [unchanged](../contact-20261221/frames/Riana-LedgerShelf-0.jpg). A production-map forced mid from Riana and an oblique view down onto the high board remain necessary. Next compare visible timber figure and knot placement under real packed maps. Require the corrected direction at every hit, verify seam and worn edge continuity in both rooms, and repeat the occupied checks. Inspect bright and shadowed fittings and window leading during an actual transition. This review excludes engine transitions, active items, new district fit and runtime acceptance.

## Replay

Run the preceding [contact replay](../contact-20261221/README.md) through the room and map generation commands first. Keep the absolute override path for the older generator. Use the game profile, prepared site, pinned Recast and an absolute NIF_WRITER path. Supply GAME_PATH to the Argonia checkout. The trial used nifly 108d7d6168aae5dbbc4bd7169b70fbdc8fa5f515, GCC C++17 -O1, library built with -ffp-contract=off. Writer source SHA-256 `9d05028ca4e90edc0987fe80bedd094e6ea83d823669a51e969a3c8a8be3cf57`.

~~~sh
F=$(dirname "$E")/grain-20261221
S=/tmp/shelf-rooms
G=/tmp/grain-rooms
export KIT_PROFILE=game OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export SOIL_PLAN="$PWD/cities/thorn/soil.json"
export PYTHONPATH="$GAME_PATH:$PYTHONPATH"
python -B "$F/replay.py" "$S" "$G" "$NIF_WRITER" --previous-export-only
python -B "$E/seating.py" /tmp/pre-seating.py /tmp/native-bearing.json --native "$S/native"
cmp /tmp/native-bearing.json "$E/seating.json"
mkdir "$S/source"
cp "$DRES_SHELF_OVERRIDE/dres_ledger_shelf.py" work/Thorn/src/shelf_trial.py work/Thorn/src/shelf_export.py "$S/source/"
export PYTHONPATH="$PWD/work/Thorn/src:$PYTHONPATH"
python -B "$F/replay.py" "$S" "$G" "$NIF_WRITER"
python -B "$F/verify.py" "$S" "$G" >/tmp/span.json
cmp /tmp/span.json "$F/result.json"
mkdir "$G/source"
cp work/Thorn/src/dres_ledger_shelf.py work/Thorn/src/shelf_trial.py work/Thorn/src/shelf_export.py "$G/source/"
for trial in "$S" "$G"
do
    python -B "$(dirname "$E")/compact/adapter/prove_adapter.py" --trial "$trial" --baseline-root "$S/base" --workshop "$PWD" --game-path "$GAME_PATH" --out "$trial/adapter" --solve Riana
done
python -B "$F/render.py" "$G/revised" /tmp/shelf-maps/materials "$G/frames" --grey
python -B "$F/render.py" "$G/revised" /tmp/shelf-maps/materials "$G/frames"
python -B "$F/compare.py" "$E" "$G/near" 0
python -B "$F/compare.py" "$E" "$G/mid" 1
~~~

The last two commands verify and crop the archived originals. Compare regenerated geometry, image and crop hashes, as absolute archive paths can change. The first scratch test shadowed the workshop grain module with an identically named probe. Renamed it to grain_check.py before the successful run. An initial adapter run lacked the required source snapshots. Copied the exact three modules for each trial before repeating the proof.

The optional full Riana layout solve [timed out](adapter/timeout.log) at the adapter's 180 s wall limit during Recast compilation. The solver run is separate from the successful direct support tests and occupied-route checks. Retrying the current version with the adapter copied to scratch and only `timeout=180` replaced by `timeout=900`. No solved layout credit here.
