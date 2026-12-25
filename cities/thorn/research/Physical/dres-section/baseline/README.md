# Before the Dres room change

21 December 2026 · L1-01 · Engineering controls from [87f20c5](https://github.com/jtattersall09403/codex-city-kit-builder/tree/87f20c53ace8a7a4868c0661e938e94f5044e1f3). These rooms isolate the inherited construction identified in the [cultural brief](../../../../CULTURAL-IDENTITY.md). No grade.

The original Canal25 is the only single-storey Dres home in the earlier Thorn survey. Its 9.6 × 6.4 m front room shares a WDW street wall and matched ground floor dimensions with Gideon's herb sorter, Home17. Riana and Gideon's Garden Ward household, Home20, each measure 9.6 × 9.6 m across two 3.4 m storeys. Both have a WDW frontage and an upper stair opening. The samples control the physical scale and visible bay spacing. The use, neighbouring walls, available daylight openings, hearths and upper storey layouts vary. Home17 has a return upstairs. These are existing workshop room recipes in their own local coordinates. The revised Riana site measures just 7.188–8.571 m across by 8.3 m deep. The earlier square shell does not fit it.

## Control method

[Replay script](../../../../workshop/construction/dres_control.py) · [Thorn plan](../../../../plan.json) · [Revised district](../../../../blocks/district.json) · [Gideon schedules](../../../../../gideon/homestead.json)

Use the source profile and original material scales. Thorn's house operator emits the actual wall kit and leaf transforms in plan coordinates. The room generator surveys those rows, bakes both cuts and seats the reservations. The exterior ordinal in this isolated sample is local to the house. Gideon's original House operator, numbered recipe and separate door parts go through the same roomkit bake and seat functions. These comparators omit the surrounding district and its exterior door links. They establish neither complete residential furnishing nor site fit.

All four rooms use one horizontal 36 mm sensor, 19 mm lens, 4:3 frame and +Z up. Eye (2.45, 0.12, 1.60) m looks towards (−1.45, −3.05, 1.52) m. The section probe lists floor and first overhead hits in metres at the camera XY, then at x = −1.6, 0 and +1.6 along y = −1 m. Each receipt also identifies near and forced-mid first hits on 16 × 12 and 40 × 30 grids. Actual collision was measured independently. First-hit proportions refer to this specific camera and provide a check on material coverage. They cannot establish architectural quality.

## Same-lens results

| Earlier room | Near / mid triangles | Shell oak first hits · near / mid | Near overhead at x −1.6, 0, +1.6 m |
| --- | ---: | ---: | --- |
| [Gideon Home17](Home17.json) | 883,085 / 13,164 | 406 / 409 | 2.921, 3.271, 2.920 m |
| [Thorn Canal25](../review-20261221/before.json) | 242,880 / 10,378 | 400 / 402 | 2.921, 3.266, 2.918 m |
| [Gideon Home20](Home20.json) | 865,471 / 11,968 | 436 / 438 | 2.920, 3.270, 2.921 m |
| [Thorn Riana](HomeThorn_Riana.json) | 929,593 / 25,962 | 447 / 444 | 2.926, 3.271, 2.920 m |

The triangle counts cover both floors where present, separate doors and any gallery leaf. They describe the source profile only. Oak counts use the shell alone out of 1,200 rays. Both grids at both cuts have zero escapes, reverse hits or geometry closer than 400 mm. At the full 691,200 pixels, Riana has one reverse-facing first hit in each pass. It needs investigation before reuse. The other three rooms have none. In all four rooms collision returns a flat ceiling at 3.2605 m and skips the visible joists at roughly 2.92 m. Do not inherit this simplification for lower sprung vaults. Comparing the mid first hits, Home17 changes from six flags hits to 279 and Home20 from four to 361. Those floor finishes can switch substantially in the predecessor. No switch or budget approval follows from these controls.

### Street door at the 6.4 m depth

| Gideon · Home17 | Thorn · Canal25 |
| --- | --- |
| ![Herb sorter's room in grey](Home17-grey.jpg) | ![Canal25 in grey](../review-20261221/before.jpg) |
| ![Herb sorter's room with maps](Home17.jpg) | ![Canal25 with maps](HomeThorn_Canal25.jpg) |

Gideon’s plain timber heads, work shelf and brick hearth distinguish the herb sorter. Canal25 has stone jambs, a shallow relieving band, stepped inlays and another opening on the return. In grey the same planked ceiling, pinned timber brackets, square lights, door boards and tile pattern govern both rooms. Colour reveals even the same damp blotches beside the door. The [first vault](../review-20261221/Control-0-grey.jpg) exchanges the joists for a curved span, stepped supports and running slab courses. Its central door plaque and rectangular leaf still read independently of the arch. The room lacks a visible work or domestic focus of its own.

### Street door at the 9.6 m depth

| Gideon · Home20 | Thorn · Riana |
| --- | --- |
| ![Garden Ward in grey](Home20-grey.jpg) | ![Riana in grey](HomeThorn_Riana-grey.jpg) |
| ![Garden Ward with maps](Home20.jpg) | ![Riana with maps](HomeThorn_Riana.jpg) |

Home20 has a pale slab floor punctuated by small groups of red tiles. It places the hearth on a plain return beside the open work shelf. Riana replaces that hearth bay with a third recessed window. Curved trims, warm tiles, the stepped stone jambs and inlays give the older room some individual details. The dominant overhead and right-angled joinery remain almost identical. The reading desk exists as a reservation in this source room. Its separate counter and shelf experiments do not appear in the control. A new reading room should expose the depth of its wall, show how ties or vaults bear over the opening and make reading or ledger work evident at the window. Rerun the comparison in the narrower revised shell with the separate fixtures and all approach volumes in place.

The [first room trial](../review-20261221/README.md) carries the fresh study and its cell-by-cell comparisons. These controls preserve the prior rooms at one lens. Additional room-facing, reverse, transition, fixture and daylight checks remain open. As a negative check, changing a copy of Canal25's arrival x by 100 mm after audit caused the diagnostic to reject the stale room before writing a frame.

## Reproduction

The [source receipt](source.json) covers the plans, scales and operators. All 487 prepared Python, C++ and header files were checked by Git blob ID against the pinned source. The aggregate is SHA-256 of the compact sorted JSON mapping their repository paths to their SHA-256 hashes, using the prepared sources.json file. Run with a separate checkout of that commit. Keep the new comparator script available by absolute path. The first three files for Canal25 are shared with the [initial experiment](../review-20261221/README.md).

From the checkout containing the comparator, set `BASE` to that separate checkout’s absolute path and `MAPS` to the materials directory produced by the [diagnostic map replay](../fit-20261221/maps.py). Use fresh output directories and the workshop's pinned dependencies.

```sh
SCRIPT=$PWD/cities/thorn/workshop/construction/dres_control.py
cd "$BASE"
python tools/city.py --site thorn plan
cp cities/gideon/homestead.json cities/thorn/plan.json kits/materials/scales.json work/Thorn/
cd work/Thorn
export OPENBLAS_NUM_THREADS=1 KIT_PROFILE=source
python -B "$SCRIPT" bake
python -B "$SCRIPT" audit
for room in HomeThorn_Canal25 HomeThorn_Riana Home17 Home20
do
  python -B "$SCRIPT" diagnostic --only "$room" --grey
  python -B "$SCRIPT" diagnostic --only "$room" --materials "$MAPS"
done
```

These are actual packed room meshes under the workshop's diffuse lighting diagnosis. Each 960 × 720 image uses six ambient samples and the same light direction. The separate window and fixture lights listed in the room receipts are inputs for a later installed-light review. The diagnostic ignores their emission. It uses opaque panes and omits deposited soil. The 512 px diagnostic maps retain the material scale table. They cannot establish native texture detail, roughness, lighting, Skyrim performance or game appearance. The separate 16-sample Cycles trial projected 34 minutes for one grey image after sample one and was stopped. No incomplete image is included.
