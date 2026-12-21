# Record one build cycle

Open [the branch dashboard](README.md) on GitHub. Each published work cycle adds a UTC point and a note with evidence. Refresh the page to see newly committed results. The 90% threshold applies to each workshop subject separately. An ungraded study has no score.

1. Update the city's [register](../work.json) and archive according to [workshop review](../../../skills/derive-architecture-kit/references/delivery.md). Keep previous evidence intact. Agree new subject IDs in the register before logging them. Use the same register in the prepared site and on the branch.
2. From the checkout root, record work once per run. Supply the files from this run, relative to the city, and a brief account of the change and outstanding issue. Repeat flags to cover multiple subjects or files. The first file is the subject's direct link.
   
   ```sh
   python cities/thorn/progress/refresh.py --site work/Thorn \
     --focus L3-01 --evidence blocks/district.png --evidence terrain/revision/sections.png \
     --note "Compared the market stair to the terrain. Gate heights still need checking."
   ```

3. Use `--focus` for work in progress. Use `--review L1-01` only after explicitly reviewing the revised subject and preserving a fresh receipt under workshop rules. The script checks the prepared site's inputs, evidence and assignment through the workshop validator. An earlier design's receipt cannot count. Use a fresh measured comparison when a subject needs rechecking. Record lower grades honestly. Complete earlier levels before crediting later ones.
4. Omit `--site` only for a register-only update when the prepared site is unavailable. It cannot award a score. It retains last reviewed marks and cannot detect changes in prepared files. If affected assets have changed, flag their rows for retest in the register.
5. Check the changed files, then commit `history.jsonl`, `README.md`, `track.svg`, the register and evidence together. Keep every previous line of history. Reserve `baseline.json` for the original three receipts. Resolve conflicting branch updates before appending. Run `python cities/thorn/progress/test_refresh.py` to test publication rules.
