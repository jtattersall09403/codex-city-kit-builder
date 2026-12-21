# Record one build cycle

Open [the branch dashboard](README.md) on GitHub. Each published work cycle adds a UTC point and a note with evidence. Refresh the page to see newly committed results. The 90% threshold applies to each workshop subject separately. An ungraded study has no score.

1. Update the city's [register](../work.json) and archive according to [workshop review](../../../skills/derive-architecture-kit/references/delivery.md). Keep previous evidence intact. Agree new subject IDs in the register before logging them. Use the same register in the prepared site and on the branch.
2. From the checkout root, record each substantive checkpoint before publishing. Supply the files from this run, relative to the city, and a brief account of the change and outstanding issue. Repeat flags to cover multiple subjects or files. The first file is the subject's direct link.
   
   ```sh
   python cities/thorn/progress/refresh.py --site work/Thorn \
     --focus L1-01 --evidence research/Physical/merchant/README.md \
     --render research/Physical/merchant/corner.jpg \
     --note "The hall and cistern pass the sample walk. The shop return needs fitting on site."
   ```

3. Use `--focus` for work in progress. Use `--review L1-01` only after explicitly reviewing the revised subject and preserving a fresh receipt under workshop rules. The script checks the prepared site's inputs, evidence and assignment through the workshop validator. An earlier design's receipt cannot count. Use a fresh measured comparison when a subject needs rechecking. Record lower grades honestly. Complete earlier levels before crediting later ones.
4. Omit `--site` only for a register-only update when the prepared site is unavailable. It cannot award a score. It retains last reviewed marks and cannot detect changes in prepared files. If affected assets have changed, flag their rows for retest in the register.
5. Check the changed files, then commit `history.jsonl`, `README.md`, `track.svg`, the register and evidence together. Keep every previous line of history. Reserve `baseline.json` for the original three receipts. Resolve conflicting branch updates before appending. Run `python cities/thorn/progress/test_refresh.py` to test publication rules.

## Keeping the branch page current

Pass the latest actual build image with `--render`. The next text-only checkpoint keeps it visible. Supply the corresponding report first and include the changed test receipts with repeated `--evidence` flags. After the final edit run `python cities/thorn/progress/refresh.py --check --site work/Thorn` before pushing. A register-only check can omit the site. This read-only check rejects a stale page, chart, registered evidence for the latest entry or changed inputs in the current register, status, district, manifest, workshop Python or Thorn kit Python. It cannot assess the design.

Publish the updated page, chart and history in the same fast-forward as each build milestone. Verify the remote files, then add one plain-language illustrated entry to [issue 1](https://github.com/jtattersall09403/codex-city-kit-builder/issues/1) using images pinned to that commit. Include the overall aim, current stage, changes, checks, unresolved issues and next experiment. Keep approved sources and evidence. Count unique Git blobs separately from checkout bytes and retire redundant local diagnostics after checking links. Refresh an already-open GitHub tab to load the new snapshot.

## Detail and cost checks

See the [merchant street example](../research/Physical/merchant/return/DETAIL.md). Use the view that shows the same feature in each tile. Inspect all enlarged pairs in grey and colour. Test the mid cut at the same lens, check repeated shapes and triangles in the game export, and check actual lamps against the proposed lights. Include failures and the before and after crops. Use the subject's own evidence and gameplay needs for each new assignment. Update the shared guides when a new procedure proves repeatable.
