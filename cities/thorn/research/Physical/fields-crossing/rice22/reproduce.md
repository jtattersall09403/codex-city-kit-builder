# Replay
The stage shell commands used for this experiment are described here. They have independent result receipts; the combined recipe below has not been run end-to-end in the publication layout. Always keep this experiment isolated from normal materials. Use absolute paths.

Variables:
- `CITY`: city workshop repo root with prepared `work/Thorn/materials`.
- `RICE21`, `RICE22`: the two neighbouring frozen experiment directories, keeping their current relative relationship.
- `FIELD_SOURCE`: published crossing source directory containing field_culvert.py and field_culvert_review.py.
- `FIELD_CONTROL`: reviewed width 2.8 m, water width 0.85 m, skew 0 crossing stage `w2p8-c0p85-s0p000`, containing `build/atlas` and `proof.json`.
- `FIELD_EXPORT_SOURCE`: native crossing proof source containing nif_crossings.py.
- `GAME_PROJECT`: read-only integration repo checkout containing tools/navmesh/nif.py.
- `NIF_WRITER`: exact rebuilt workshop writer, hash b387aa0118abc4bced80afeff7ab9553a83864a02853e6634e19c3c5cddc88fd.
- `TMPDIR`: a fresh local writable directory with space for transient binaries.

Preserve prior physical proof and frames; create a sibling scratch copy for each reproduction.

```sh
cd "$CITY"
export KIT_PROFILE=game
export SOIL_PLAN="$CITY/cities/thorn/soil.json"
export OPENBLAS_NUM_THREADS=1
COMMON="$FIELD_SOURCE:$FIELD_EXPORT_SOURCE:$GAME_PROJECT:$CITY/cities/thorn/workshop/market:$CITY/kits/thornmarsh:$CITY/kits/blackwood:$CITY/kits/core:$CITY/kits/materials:$CITY/work/Thorn/src:$CITY/review:$CITY/tools:$CITY/targets/skyrim-se"
export PYTHONPATH="$RICE21/source:$COMMON"
KIT_LEAFCARDS=0 python "$RICE21/source/rice_review.py" --control "$FIELD_CONTROL" --out "$RICE21/results/third"
export PYTHONPATH="$RICE22/source:$RICE21/source:$COMMON"
KIT_LEAFCARDS=1 python "$RICE22/source/rice_review_geom.py" --control "$FIELD_CONTROL" --out "$RICE22/results/first"
mkdir -p "$RICE22/materials"
python "$RICE22/source/ricesheet.py" "$RICE22/materials"
# Link only missing maps. Never overwrite any original materials.
for p in "$CITY/work/Thorn/materials/"*.png; do
  dest="$RICE22/materials/${p##*/}"
  test -e "$dest" || ln -s "$p" "$dest"
done
KIT_LEAFCARDS=1 python "$RICE22/source/rice_review.py" --root "$RICE22/results/first" --old "$RICE21/results/third" --control "$FIELD_CONTROL" --mat "$RICE22/materials" --orig "$CITY/work/Thorn/materials"
KIT_LEAFCARDS=1 python "$RICE22/source/native.py" --root "$RICE22/results/first" --stage "$RICE22" --writer "$NIF_WRITER"
# Correspondence verification; remove only generated pair archives after
# comparing corresponding native crops and retaining signed receipts.
python "$RICE21/match.py"
python "$RICE22/match.py"
```
The two proofs use the same crop study from rice21/study/study.jpg. The original 4:3 source crop is stored or hash-linked to the field crossing proof and the approved workshop concept art. Keep generator provenance. The renderer uses native material maps without game mip selection. The exact published compact correspondence manifests record the actual prior projections and crops; do not grade a regenerated archive until it has been checked and viewed.
