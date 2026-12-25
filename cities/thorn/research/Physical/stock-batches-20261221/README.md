# Testing a street and a workshop together

21 December 2026 · L1-01 · [New district](../rebuild-20261221/) · [Native readback](native/) · [Six wall briefs and alternate hosts](furnishing/briefs/) · [Surface measurements](furnishing/bearing/)

## Wall fittings • actual meshes

![Revised fixtures on the shared wall](furnishing/v3/Walls-0.jpg)
![Matched grey](furnishing/v3/Walls-0-grey.jpg)
![Angled view](furnishing/v3/Side-0.jpg)

The upper row compares the tavern cup pegs, two longer wet-clothing pegs and four belt hooks. The lower row compares the ventilated hide bar, Ulvarys warehouse skids and granary rub board. These are empty static fittings. The test wall sets a common scale. Its grouped positions are for inspection only. Each room needs a fresh installation with actual user height, fastening depth, safe projection, handling clearance, wear, neighbouring movement and ownership. Keep loose goods and every activation independent.

[First version](furnishing/v1/Walls-0.jpg) · [Second version](furnishing/v2/Walls-0.jpg) · [Forced mid](furnishing/v3/Walls-1.jpg) · [All contact measurements](furnishing/contacts/) · [Native visual comparisons](furnishing/review/)

The four initial bronze hooks were inverted, the dock binding extended 38.95 mm behind the wall, and some feet touched on only part of their width. Reversing the hook profile worked. Clipping the binding flat exposed 17 near and four mid edge samples. The third build uses an elliptical turn and lowers the granary board by 3 mm. All 150 foot probes meet the floor, all 29 pins cross the wall in both cuts and both front frames have zero reverse hits. No wall fitting supplies independent collision. The drying bar projects 342 mm. Keep its loaded space out of routes. All six still need detail, material and use-distance work.

### Generated joinery study

![Study for the six wall pieces](furnishing/study.png)

[Inputs and hashes](furnishing/study.sha256) · [Prompt](furnishing/study.txt). The older room image is a contrast reference only. No previous room geometry is loaded by these stands. D2 lacks the window and stone band. Compare the weaker rope highlights, smooth boards, missing water trails and faceted mid pole before extending this group.

## Counters, shelves and a household hanging

![Actual counters and hanging](furnishing/v1/Counters-0.jpg)
![Actual shelf variants](furnishing/v1/Shelves-0.jpg)

The first stand included two counters, three shelves and the [revised tally hanging](furnishing/mat/). A triangle-volume test caught side intrusions in nine shelf openings missed by the original point grid. Moving each usable edge in by 18 mm clears a 310 mm high volume on 644, 884 and 1,164 mm spans. Top height, geometry and all six shelf NIFs are unchanged. The [two control replays](furnishing/adapter/) placed six synthetic items across 24 stations. The earlier adapter could accept a stale room and handoff together. Preserve the separately measured fixture digest. These two historical test hosts establish no new room arrangement. The mat has one numerical reversal in each held-back mid view. Recheck before placement.

## Three street traditions • actual meshes

![Second pass](architecture/v2/Standard/Line-0.jpg)
![Matched grey](architecture/v2/Standard/Line-0-grey.jpg)
![Narrow variants](architecture/v2/Narrow34/Line-0.jpg)
![Held-back reverse](architecture/v2/Standard/Back-0.jpg)

[Generated design](../sweeps-20261221/study.png) · [First pass](architecture/v1/Standard/Line-0.jpg) · [Forced mid](architecture/v2/Standard/Line-1.jpg) · [Corrections and cell review](architecture/review/) · [Measurements](architecture/checks/)

The 4 m bays share a test platform. The second set uses 3.2 m Dres and reed widths with a 3.4 m minimum Velothi entrance. Party and top planes are constrained on the fired supports. The revised timber plate has a measured seat under the rounded thatch. The NIFs retain a 32-ray rear collision discrepancy per Dres width at 345 mm. Correct it in the stock. Check the mid lintel grain, blade arris, legibility of the narrow shrine lip and the arcades over water. The isolated pieces lack a complete roof, raised landing and piles. No assembly credit.

## Reproduction

Use a prepared site with workshop dependencies. Run from the checkout root. The verification reads 23 matched cameras. The replay rebuilds native crops from the original frames, checks them against the recorded 96 reviewed pairs and leaves temporary sheets outside the checkout. Keep the saved review notes distinct from any new visual inspection.

```sh
D=cities/thorn/research/Physical/stock-batches-20261221
python "$D/verify.py"
bash "$D/replay.sh"
python -B "$D/furnishing/briefs/test_batch.py" .
export KIT_PROFILE=game OPENBLAS_NUM_THREADS=1
export PYTHONPATH="$PWD/work/Thorn/src:$PWD/tests:${PYTHONPATH:-}"
OUT=$(mktemp -d)
KEEP_BURIED=1 python "$D/architecture/line.py" "$OUT/bays"
python "$D/architecture/checks/batch_probe.py" "$OUT/bays"
KEEP_BURIED=0 python "$D/furnishing/v3/batch.py" "$OUT/furniture3"
python "$D/furnishing/contacts/probe.py" "$OUT/furniture3/atlas" "$OUT/check.json" --strict
```

For render replay use thorn_lens.py with the atlas directory, the sibling views.json, --pair and the maps matching each receipt. Use Line at 1024 pixels with 3 AO samples or Walls, Shelves, Counters and Side at 896 with 4 samples. The original v1 visual tests of unchanged shelves and counters are included. Check cut 0 and 1. Fixtures use the default burial settings. The [optional private sampling cache](compiler/) matched all three rebuilt atlas triplets byte for byte. The test timings are offline compiler measurements. No draw-time, LOD transition, plugin, world or in-game acceptance is implied.
