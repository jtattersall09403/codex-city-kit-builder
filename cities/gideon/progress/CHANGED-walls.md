# The wall walk all the way round, and one sheet to a door

Against `6b12924` (the last commit handed over). Export:

```
python tools/paint_sheets.py work/Gideon
KIT_LEAFCARDS=1 KIT_PROFILE=game SURFACE_DETAIL=assembly sh tools/change.sh work/Gideon work/change/walls "*"
```

`paint_sheets.py` is needed this time: it paints a new sheet, `doorsheet` (colour, normal and response).

**New: 24 model files** (the towers, each with the doors its place on the wall asks for; the letters are its left and right side)

- `ARGGidBastionWalkGH`
- `ARGGidBastionWalkGH_lod_0`
- `ARGGidBastionWalkGN`
- `ARGGidBastionWalkGN_lod_0`
- `ARGGidBastionWalkHG`
- `ARGGidBastionWalkHG_lod_0`
- `ARGGidBastionWalkNG`
- `ARGGidBastionWalkNG_lod_0`
- `ARGGidBastionWalkNS`
- `ARGGidBastionWalkNS_lod_0`
- `ARGGidBastionWalkSS`
- `ARGGidBastionWalkSS_lod_0`
- `ARGGidBelvedereWalkGN`
- `ARGGidBelvedereWalkGN_lod_0`
- `ARGGidBelvedereWalkGO`
- `ARGGidBelvedereWalkGO_lod_0`
- `ARGGidBelvedereWalkGS`
- `ARGGidBelvedereWalkGS_lod_0`
- `ARGGidBelvedereWalkNG`
- `ARGGidBelvedereWalkNG_lod_0`
- `ARGGidBelvedereWalkSG`
- `ARGGidBelvedereWalkSG_lod_0`
- `ARGGidBelvedereWalkSS`
- `ARGGidBelvedereWalkSS_lod_0`

**Gone: 4 model files:** `ARGGidBastion`, `ARGGidBelvedere` and their far models. The 20 towers are placed again under the new names, in the same places with the same turn.

**Changed: 31 model files**

- `ARGGidCasement`
- `ARGGidCasement_81840ef6b`
- `ARGGidCasement_81840ef6b_lod_0`
- `ARGGidCasement_lod_0`
- `ARGGidCurtainTrimL_1349062d2`
- `ARGGidCurtainTrimR_1349062d2`
- `ARGGidCurtain_09d6ccab8`
- `ARGGidCurtain_0a57f4b59`
- `ARGGidCurtain_1349062d2`
- `ARGGidCurtain_202583a32`
- `ARGGidCurtain_28e2a0b85`
- `ARGGidCurtain_683ef9e26`
- `ARGGidCurtain_743d33f64`
- `ARGGidCurtain_896d8e2d1`
- `ARGGidCurtain_cbd6e82e5`
- `ARGGidCurtain_dee2d58f4`
- `ARGGidCurtain_e238f49c6`
- `ARGGidCurtain_e7b15d75b`
- `ARGGidCurtain_e835560a1`
- `ARGGidCurtain_ed13c6dc6`
- `ARGGidCurtain_ee264243a`
- `ARGGidLeaf`
- `ARGGidLeaf_81840ef6b`
- `ARGGidLeaf_81840ef6b_lod_0`
- `ARGGidLeaf_lod_0`
- `ARGGidProcessionSeat_3d908128c`
- `ARGGidProcessionSeat_a15e2876e`
- `ARGGidTowerStep`
- `ARGGidViaduct_4c5ecf74c`
- `ARGGidViaduct_cfbd28806`
- `ARGGidViaduct_d485be6e3`
