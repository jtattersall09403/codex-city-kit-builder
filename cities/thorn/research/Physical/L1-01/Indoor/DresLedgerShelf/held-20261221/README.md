# Riana held-back inspection and solver retry

21 December 2026 · L1-01 · Offline diagnostic, ungraded

[Near grey](../contact-20261221/frames/Riana-LedgerShelf-0-grey.jpg) · [Mid grey](Riana-LedgerShelf-1-grey.jpg) · [Near finish](../contact-20261221/frames/Riana-LedgerShelf-0.jpg) · [Mid finish](Riana-LedgerShelf-1.jpg) · [Layout solve](solver.json)

Reused the exact [grain trial](../grain-20261221/README.md) for Riana. Matched the pose, lens, renderer, sun, dimensions and ambient samples across all four images. Each near and mid mesh digest matches the corresponding trial binary. No diagnostic map was missing. Inspected the four native-resolution frames. The grey silhouette keeps three tiers, stair-step keys, short stone brackets and skirting contact. Pier seams soften, backboard pins disappear, both flanking windows lose their raised diamond cames and the floor joints become intermittent. In the finish views the window diamonds thin out, the dark foot and broad stains remain prominent, and the visible lower and middle work surfaces retain their lateral fibres. The upper working plane is hidden by the viewing angle. Review the provisional room and high plane again under production textures from an elevated oblique view.

The [180 s attempt](../grain-20261221/adapter/timeout.log) stopped during Recast compilation. The repeat used the same geometry, native readback and Argonia tool blobs. Changed only the wall timeout on a scratch copy of the adapter. All five other JSON receipts matched [the previous run](../grain-20261221/adapter/atlas-provenance.json) byte for byte. Two synthetic books and one synthetic jar were placed. The nine stations were reachable with no blocked users or interfering pairs. The adapter accepted all placements. No native inventory, ownership, activation, Havok or in-game behaviour is certified.

Replay after the [grain commands](../grain-20261221/README.md) with the same environment. Use fresh output paths.

~~~sh
sed 's/timeout=180/timeout=900/' "$(dirname "$E")/compact/adapter/prove_adapter.py" > "$G/solve.py"
python -B "$G/solve.py" --trial "$G" --baseline-root "$S/base" --workshop "$PWD" --game-path "$GAME_PATH" --out "$G/retry" --solve Riana
sed "s/('Ulvarys', 'ShelfJoints', 1)/('Riana', 'LedgerShelf', 1)/" "$F/render.py" > "$G/held.py"
python -B "$G/held.py" "$G/revised" /tmp/shelf-maps/materials "$G/held" --grey
python -B "$G/held.py" "$G/revised" /tmp/shelf-maps/materials "$G/held"
~~~

Adapter source SHA-256 `2151c6ade6e45fa39d25c118cc31a1ceb3e379a4601c60b7ad07e2787549d303`. Retry SHA-256 `eb9d1559076cabc1058c9318976e5f945e9a1484219c0b4479d941f45379c69c`.
