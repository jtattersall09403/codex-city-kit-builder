# Open bays in Thorn · third build

[Previous build](../stock-batches-20261221/) · [Native readback](native/) · [Review notes for all twelve cells](review/notes.json)

## Actual meshes in ordinary daylight

![Third street test](Standard/Line-0.jpg)
![Identical grey camera](Standard/Line-0-grey.jpg)
![Narrow and canted variants](Narrow34/Line-0.jpg)

[Forced mid](Standard/Line-1.jpg) · [Reverse](Standard/Back-0.jpg) · [Narrow forced mid](Narrow34/Line-1.jpg) · [Narrow reverse](Narrow34/Back-0.jpg)

Matched grey and finish at 18 camera and cut combinations. Each native study tile was opened beside both native crops of the first view. The supplementary reverse, narrow and close views test limitations of that view. No production street or occupied room. The old city supplies no geometry.

### House Dres

![Blade and grilled light](Standard/BladeStandard-0.jpg)

The [blade trial](blade/PLAN.md) restores angular ridges and a charcoal base below the fired shaft. All 288 checks per width now hit both visual and collision surfaces including the 32 former rear misses. The canted narrow variant tests a less regular street rhythm. Both have 1,856 near and 764 mid triangles. The rise to the plate looks straighter than the study. Fine grille detail breaks up at distance. The standard plaster seam admits daylight in the native test. Close that joint and strengthen the recurve without losing the surveyed roof seat.

### Argonian timber

![Tied eave](Standard/ReedStandard-0.jpg)

The [reed tests](reed/) find horizontal grain on both cuts after the lintel chart correction. The little V marks disappear and the roll flattens at mid. The oblique detail shows sky under the bindings. Measure return contact against the displaced reeds and preserve the visible upper cord surface at both widths. Leave backing screens and adjoining roofs independent.

### Velothi stone and glaze

![Spreading shrine foot and ceramic return](Narrow34/PortalNarrow-0.jpg)

[Measurements](shrine/) confirm clear passage but 199 of 248,404 samples on the left arch slopes reach bare backing stone. Repair the moulding seams, repeat on both slopes and compare the zero-gap result with the daylight view. The narrow Line camera shows the parapet end cropped from this close view.

## Generated detail study

![Reference for construction, wear and density](study.png)

[Prompt and conditioned input hashes](study.txt). The [approved overview](../../../concepts/overview.png) alone controls the city composition. Use rain-inlet for the remoter hill fort. Keep the old keep in Thorn.

## Replay

From this checkpoint with a prepared Thorn site, workshop Python dependencies and matching maps, run the following from the checkout root.

```sh
D=cities/thorn/research/Physical/street-20261221
python "$D/verify.py"
OUT=$(mktemp -d)
KIT_PROFILE=game KEEP_BURIED=1 PYTHONPATH="work/Thorn/src:$PYTHONPATH" python "$D/line.py" "$OUT/bays"
python "$D/reed/chart.py" "$OUT/bays" --strict
python "$D/replay.py" skills/build-with-gideon/scripts/correspondence.py "$D/study.png" "$D/Standard" "$D/review/notes.json" "$OUT/grid"
for cut in Grey Finished; do cmp "$D/review/$cut.sha256" "$OUT/grid/$cut/files.sha256"; done
```

Use thorn_lens.py --pair with the generated views and atlas at levels 0 and 1. Line uses width 1024 and AO 3. The others use 896 and AO 4. Back only uses near. Recheck actual near-to-mid switches, grouped budgets, collision under placement, fitted roof bearings and end joints in context. No object/world LOD or game pass. L1-01 remains open.
