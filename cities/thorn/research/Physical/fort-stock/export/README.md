# Fort stock — Skyrim SE exported mesh and surface measurement

21 December 2026. Scope: actual representative Watch/Water gate, curtain and return, tower and separate raised/lowered toll-bar poses from [physical trial](../README.md). No runtime/installation or grade. Original geometry and material names from the game-profile stock. The isolated export uses the already established `textures/Argonia/Gideon/` shared workshop resource path; the generated closed-pose proof key is temporary and never a released model. Files were transferred to a detached local directory only. Source/writer and NIF hashes are retained in [readback.json](readback.json); no redundant game binary or DDS copies are stored in this compact development evidence.

## Actual emitted and decoded game files

| Stock | Near triangles | Mid triangles | Near/mid shapes | Near collision triangles | Near bytes | Mid bytes |
|---|---:|---:|---:|---:|---:|---:|
| MothWatch | 19,482 | 2,316 | 11/11 | 528 | 991,025 | 189,598 |
| MothWater | 10,418 | 1,356 | 6/6 | 468 | 532,423 | 109,772 |
| MothBay | 3,981 | 312 | 5/5 | 72 | 157,177 | 27,052 |
| MothReturn | 3,657 | 312 | 5/5 | 72 | 147,425 | 25,580 |
| MothTower | 13,184 | 1,848 | 5/5 | 348 | 617,987 | 139,180 |
| MothBar (raised) | 1,274 | 360 | 6/6 | 84 | 86,094 | 27,371 |
| MothBarClosedProof | 1,294 | 360 | 6/6 | 84 | 86,918 | 27,371 |

Both gate size families plus masonry and two distinct barrier poses produced fourteen SSE NIFs. `export.bake`, the compiled nifly writer, the Argonia reader and `packcheck.decode` verified actual files. Mid collision omitted as designed; near collision static layer 1. All decoded triangle corners match source units exactly; normal-component deviation at most 0.003922, maximum tangent dot normal magnitude 0.007951, repeat UV deviation 0.001889, no winding reversals and min half-float UV signed-area magnitude 7.1526e−6. RGB dirt quantisation exactly matches the selected `fort` recipe on each corner and every alpha remains 255. Shader gloss and specular strength compare to authored finish values; no accidental cutout. At these unit scales unique near binary sum is 2.498 MiB; unique mid sum .521 MiB. Both gates exceed a simple wall bay in geometry cost; cost per placed instance, culling and whole-game budgets remain independent work.

The exact source near, actual mid bounds and all native shader map paths were read from the saved files. [15 texture pairs/30 DDS verification](material-verify.json), [12 physical material measurement records](material-readback.json), [3 additional barrier material measurements](bar-material-readback.json), [all exact native shader link hashes](native-texture-links.json) record the actual compressed BC1 diffuse and BC3 normal/specular files, complete mip chains, native source hashes, decoded per-mip tangent errors and polish. 14 material pairs used by the seven exported stocks occupy 136.0005 MiB compressed mip payload *if all are resident*: this is a cost of unique shared maps, not additional allocation per mesh. Including the isolated sample's setts deck adds 32 MiB (total 168.0006 MiB). No runtime GPU streaming, shadow, or frame-time measurement is asserted.

### Physical readback

- MothWatch and MothWater: decoded near and mid visual and near collision each pass all 1,247 aperture rays. The tower's actual four-sided blind recess still measures 0.9558–0.9605 m first-hit distance from its 2.7 m visual probe and .970 m collision.
- 153 actual keyed-section points at x=17.955 m were hit both upward and downward in decoded near/mid render and near collision for bay, return and tower using actual local corner alignment. This independently confirms previous bearing in the emitted files.
- Authored passage/toll/guard/pivot/catch/joint sockets are identical across source cuts. The actual fort's local transforms of guard (−16.2, −4.45, 0), pivot (−23.3, −3.85, 1.116), and catch (−23.3, 3.85, 1.116) agree exactly with recorded registration values. Sockets are manifest data, not embedded NiNodes. The world origin for the actual hill site is separate.
- Raised MothBar: 145 actual decoded central rays at bar height remain clear. Closed proof: all 145 blocked in both visual cuts and its near collision. These are two independent static pose files. Current `reservations.door_roles` recognises no new native DOOR for the coupon. Current default consolidation protection omits MothBar; explicit `separate` preserves the native key in the protected set. This is a genuine integration hazard: author an independent moving-arm reference, retain the pivot/catch, protect the moving stock in packing, separate arm/posts and test animation, activation, door state and NPC/navmesh interoperation. Keep building entry/load-door records independent at actual room stage. The complete fort packing and roundtrip, player interaction and opening sweep are still open.

## World-distance diagnostic — actual candidate silhouettes fail

![Actual decoded mesh projection at mid and world LOD](world-projection.jpg)

Current default top-fidelity k-DOP candidate was written and decoded at both world LOD4 and LOD8 for all five architectural stocks exceeding 512 units. All files pass the basic bound, lighting shader, UV 0..1 and output triangle count gates. They retain broad bounds but collapse gate arches and crenellations into convex blocks. Direct comparison of actual decoded front projections establishes the visible defect:

| Stock | LOD4/8 tris | Mid-to-world silhouette overlap (IoU) | Added opaque area (m²) |
|---|---:|---:|---:|
| MothWatch | 48 | 59.21% | 55.87 |
| MothWater | 26 | 59.43% | 28.62 |
| MothBay | 10 | 94.17% | 1.94 |
| MothReturn | 10 | 94.84% | 1.51 |
| MothTower | 10 | 89.11% | 5.61 |

Both gates fill all 1,247 sampled aperture rays at both world cuts. This is an offline silhouette diagnostic from actual decoded output, not a live Skyrim transition or a cell-level budget. Candidate-only output is unsuitable as the final authored fort silhouette. [Projection measurement](world-projection.json). The original source mid cut preserves the openings; runtime selection, actual distance/atlas, cell-crossing, DynDOLOD and shadow/occlusion remain unverified.

## Reproduce

From repository root with current prepared site, Argonia checkout and compiled workshop writer. The existing Argonia decoder is used independently of nifly. Ensure the `--out` directory is outside the prepared site and new.

```sh
export PYTHONPATH="$PWD/kits/thornmarsh:$PWD/work/Thorn/src:/absolute/path/to/argonia:$PWD/tools:$PWD/review"
export KIT_PROFILE=game OPENBLAS_NUM_THREADS=1
python cities/thorn/workshop/construction/fort_export.py --out /tmp/fort-export --writer work/scratch/nifwrite
python cities/thorn/workshop/construction/fort_world_read.py --proof-root /tmp/fort-export
REPO="$PWD"
mkdir /tmp/fort-dds-replay && cd /tmp/fort-dds-replay
ln -s "$REPO/work/Thorn/materials" materials
python "$REPO/work/Thorn/src/surface_bake.py" ashlar splash patina freestone worn shadow ivory oak endgrain cedar smoked setts bronze iron madder > material-readback.json
python "$REPO/work/Thorn/src/surface_bake.py" --verify ashlar splash patina freestone worn shadow ivory oak endgrain cedar smoked setts bronze iron madder
```

Next tested experiment: compare a shape-aware segmented world gate/tower massing with the existing default on both gate sizes, preserve openings and crenel skyline (set a target from direct projection; preserve source bounds and all stock caps). Re-read LOD4 and LOD8 NIFs, measure per-block placement budget, actual mesh/mip paths, both projection and far-held views and runtime transition. Do not use segmentation to bypass the current cell budget. Then resolve gate-pier physical recess/roof detailing and independently exported arm/pivot integration. No subject is graded at 90% by this stock-level evidence.
