# Three street pieces, first two cuts of the standard lineup

This review covers the generated 2172 × 724 triptych as one composition. Its left, middle and right images are separate perspectives. The actual camera sees all three samples head-on together. These are feature comparisons, with no common vanishing point or reliable pixel scale between study and model. A finding of “matched” in the tool output means a counterpart can be located. All twelve cells retain open work.

I opened both standard near frames per version, followed features in A1–D3 row order and inspected each study and actual native PNG in both passes, 24 pairs per version. I also viewed both overall pairs, contact sheets, row sheets and all enlarged grid comparisons at a 940 px display width. The unresized PNGs were inspected separately. The table in each version's JSON file gives feature, grey observation, finished observation and actions, in that order. A1, B3 and C3 are missing their principal subject. For partial correspondences such as D1 only the visible crown of the entry is comparable. The dome remains missing.

## Findings after the second build

- **A1–A3.** The straight plate now ends neatly over the tips. The near-frontal sightline still makes the shafts look like smooth tapering columns, despite their pronounced projection. The painting has a stronger angular break running down each face and a more inward sweep at the top. The plaster shows faint paired vertical changes of value beside the point, with a few dark flecks. Check the joint from both sides before adding decoration. Review the interrupted line in the left inner reveal and the narrow contact shadow at both feet. The surfaces need low damp stains and chipped edges. Roof, lights, steps and the occupied door remain open.
- **B1–C3.** The timber fork, lashed round supports and rounded thatch edge are readable in grey. The roof reads as a single pad, short of the deep folded bundles and raised corner in the study. Rear views expose separate rafters reaching down to the lintel. The sky slots between them are real. Confirm the final wall stops against them. The wood under the eave looks different on the forced mid cut, especially the v2 beam which acquires vertical streaks across its span. Check the grain direction before and after simplification. Neither stock view supplies the shutter, stilt frame or wet landing.
- **C1–D3.** The stone recess has a legible stepped right edge and a weakly separated left edge. Short dark dashes persist on the upper left slopes in grey. The tight blue line on the reveal needs an underside view. The parapet has small light dashes beneath its pointed arches. Verify at closer range and at a grazing angle before diagnosing physical gaps. The narrower setup reveals the full right end of the coping, showing a flat termination and low dark arcade. The stone feet should spread farther into the stairs. The drum and dome, curved enclosure, stair and canal are still absent.

## Additional inspected views

Both passes were opened in full for the v1 standard Line-1 and v2 Standard and Narrow34 Line-0, Line-1 and Back-0. Forced mid preserves the broad silhouettes but drops the fine Dres return strip and foot edge, flattens the reed edge and replaces post lashings with broad rings. The pointed right entry and blue parapet remain legible. Both narrower openings stay clear in projection. On the v2 rear camera the left wall is plain pale stone, the right is ochre with a dark narrow reveal and a fine vertical mark left of its point. Both read as cut panels. These views do not establish rear interior quality. The back light and scale limit bearing assessment. All opened frames had zero reverse hits in the supplied receipts. There is no first-hit ray grid in this comparison. The elevated camera, isolated ground, flat sky, absent context, unverified world transitions, runtime, predecessor comparison and unreviewed individual panel grids preclude a quality score.

## Replay

Use an empty output for each replay. Keep the supplied generated input intact. The variable BATCH names the root containing v1 and v2 with Standard and Narrow34 subfolders as applicable. The variable TOOL points to skills/build-with-gideon/scripts/correspondence.py in the workshop. Use the original Pillow environment to reproduce encoded file hashes.

```
python replay.py "$TOOL" "$STUDY" "$BATCH/v1/Standard" v1.json replay/v1
python replay.py "$TOOL" "$STUDY" "$BATCH/v2/Standard" v2.json replay/v2
python audit.py "$BATCH" replay > reopened.json
cmp opened.json reopened.json
```

The replay checks camera identity, image hashes and the correspondence tool’s archive verification. The audit binds the 16 opened frames to their original receipts and compares decoded pixels of every native tile against independently computed crops. See opened.json for all 48 pairs. Each comparison folder retains the source, report, manifest, matches, zooms and file checksums. Any changed geometry, image, lens, framing or material requires a fresh review.
