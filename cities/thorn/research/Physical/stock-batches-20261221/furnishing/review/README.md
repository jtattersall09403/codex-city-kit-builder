# Wall fittings on one test stand

I reviewed the six pieces together in the first and third builds. The generated study is a 1536 × 1024 sheet of six independent scenes. Each view has its own scale and perspective. The actual 896 × 672 render places all six on the same pale wall. The four by three comparison grid therefore crosses scene boundaries. Some crops overlap to include the feature on each side of a split. Each cell in v1.json and v3.json lists the feature, grey observation, textured observation and next action. The missing D2 window and stone band have no counterpart. Eleven other cells have at least one identifiable counterpart. This is a location count only.

I opened the study and both front frames per build and compared A1 through D3 in reading order. Each unscaled study crop appeared beside the first and third actual crops at native pixel size, first grey then textured. That gives 48 pairs. I also enlarged each front fixture group twice its native size for closer comparison. The replay checks the correspondence crops against those source rectangles pixel for pixel. Its generated zoom sheets provide an additional way to examine the comparison. Matching parent cameras and frame hashes are checked separately.

## What changed

* A1 and B1 show a fine straw collar at the right end of the dock board. Its outline barely changes. The first build put cord through the wall. The third moves it forward with an elliptical profile. Only the mesh measurements can establish the hidden rear depth.
* C1 and D1 show four short metal ends and four long curl shadows. The shadows are easier to see than the hook throats from the front. The initial inward-facing surfaces escaped a casual silhouette check. The near front, forced mid front and near side receipts report 220, 209 and 577 reverse hits respectively on the first build. Each falls to zero on the third. The metal still lacks the bright worn edge, stud pattern and clear turn seen in the painting.
* C3 and D3 show a broad repair plate and three stone supports below the low board. The 3 mm lowering is smaller than one front pixel. Short dark dashes trace the wall and floor junction in both near grey frames and continue well beyond the supports. Test this seam on the receiving wall and investigate its shading. Use the separate floor rays for contact.
* The remaining fixtures show little visual change. The skid has legible raised ends but the timber lacks the study’s dark red tips, worn corners, square keys and splits. Three short post ends hover above the floor where the painting has tall, shod uprights. Decide whether this version should stay wall mounted. The canal pegs need a sustained sweep and taper. The dock board needs its carved face and the drying bar needs end grain and a clearer brace joint. Lingering water streaks, woven infill and dirt beside the timber remain contextual work.

## Side and distance

I inspected grey and textured Side-0 and Walls-1 for each build. The side view makes the canal shafts lean out and reveals both drying triangles. The nearest rub board still looks uniformly smooth. The four metal bends are small even here. The dock rail is too distant to judge the back of its wrap. At forced mid the wall camera stays fixed. The five peg tips, two tall horns, four hooks, three lifted boards and three stone feet remain countable. The drying pole visibly changes from rounded to faceted. Ties lose the pale individual turns and the skid face looks lighter. Check the pop during an actual moving transition. A front view of a common test wall cannot verify each individual fitting at use distance. There is no first-hit correspondence ray grid, fitted room, occupied approach, gameplay test or world transition in this review. No score is assigned.

## Replay

Run here with Python and Pillow and a fresh output directory. Set TOOL to the workshop file skills/build-with-gideon/scripts/correspondence.py and STUDY to the original PNG. BATCH contains v1 and v3 folders with Walls-0, Walls-1 and Side-0, each in grey and textured form with its original JSON receipt. Keep the same Pillow version to reproduce encoded hashes.

```
sha256sum -c review.sha256
python replay.py "$TOOL" "$STUDY" "$BATCH/v1" v1.json replay/v1
python replay.py "$TOOL" "$STUDY" "$BATCH/v3" v3.json replay/v3
python audit.py "$BATCH" replay > reopened.json
cmp opened.json reopened.json
```

The archive stores hashes of all source frames, camera receipts, tiles and zooms. Replay recreates the large duplicated crops, source copies, report, sheets and manifests and runs the workshop verifier for each pass. Any changed input, lens, material or geometry requires fresh inspection.
