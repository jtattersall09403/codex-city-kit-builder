# Canal25 · domestic paving and wall return

21 December 2026 · L1-01 · isolated interior development

[Previous fit](../fit-20261221/) · [Measured cause](stone-screen.md) · [Generated material study](study.png) · [Prompt](prompt.txt) · [Input order and digests](study.sha256) · [Riana landing options](riana-options.md)

### Failure on the previous room

| Camera | Grey | Diagnostic finish |
|---|---|---|
| Front | ![Front mesh](held/Front-0-grey.jpg) | ![Front maps](held/Front-0.jpg) |
| Return | ![Other side](held/Return-0-grey.jpg) | ![Other side with maps](held/Return-0.jpg) |

The head-on view shows three distinct curved fields meeting the transverse wall. The dark damp pattern repeats above both windows and across the ceiling. The stone plinth ends short of each bay joint. From the other side, three identical stepped windows, blue diamond panes and red plaster damage repeat. Brackets remain visible in grey. These held-back views use the earlier 22d761e room. The corresponding image receipts preserve matrix inputs and mesh hashes.

### Study and criteria

The new study keeps the real door and ledges and almost exactly repeats the Control view. Read the broad scuffed flags as locally repaired stone, with narrow dark bedding and a red border at the wall. The shallow hook turns back towards the jamb above the dado. The roof reads as intact plaster. Keep damage mainly at the foot and edges. Study reflections and light transmission are targets only.

Require a matching material at every one of 94 slab probes and less than 0.005 texture repeat of motion between cuts. Retain the 3.6 m plaster chart, all four reservations, zero central ceiling hits more than 30 mm from collision and all seated rib ends. Inspect every packed shell triangle at both cuts. Reject a position outside the 9.6 × 6.4 m plan by more than one micron, any new collapsed face or backwards average normal. Inspect the cost of the hook detail separately.

The first build uses the existing worn material on 86 stones. Eight pale repairs use freestone with independent offsets from their course and index. The border stays umber. A cubic smoothstep reduces the perpendicular component of the wall relief in the last 25 mm. It acts on the original geometry before measuring the packed result. The first hook test uses five small raised blocks at each return.

### Matched material test on the first build

| Game geometry | Original washes | Interior lime and ochre |
|---|---|---|
| [Near grey](game/Control-0-grey.jpg) | ![Exposed brick](game/Control-0.jpg) | ![Lime trial](lime/Control-0.jpg) |
| [Forced mid grey](game/Control-1-grey.jpg) | ![Mid original](game/Control-1.jpg) | ![Mid trial](lime/Control-1.jpg) |

All twelve [grey](matches-grey.json) and [mapped](matches.json) pairs were opened at native size. A1–D1 show a quieter vault with no repeating brick loss, but no local water edge yet. A2–D2 show the sharp raised hook, visible vertical plaster seam, dark hardware, blue-black panes and thin interrupted plank edges. A3–D3 show improved grain direction, a dark mottled floor and pale repairs with unworn, very straight edges. At forced mid the repair locations still correspond, the fittings remain and the bevels are faint. The three pale patches now stand out too strongly. The dark green-grey stone needs to move towards the study’s warmer worn flags. No conclusion about game daylight or specular response follows from these views.

For the original trial, apply [blocks.patch](blocks.patch) to 22d761e with `git apply --unidiff-zero` in a separate worktree. Follow [the isolated replay](../fit-20261221/). Run [compare.py](../compare.py) from the prepared workshop as before with stone-20261221 and a fresh destination. Verify the twelve exact triptychs against [pairs.sha256](pairs.sha256). Black space below shorter crops pads to the tallest image. All three crops retain their native resolution.

The [diagnostic recipe](dres_wash.py) uses 512 px test maps. Start with a fresh copy of the [reduced recipe site](../fit-20261221/maps.py). Run this recipe from that working directory with SIZE=512 and its src on PYTHONPATH. Run [wash_check.py](wash_check.py) there with the original diagnostic materials directory as argument. The [statistics](compare.json) include map digests and wrapping errors. Dark pixels below 70% of each map's median luminance fall from 15.878% to 0.027% on the ceiling and from 10.729% to 0.026% on the walls. Use [screen.sh](screen.sh) with the original diagnostic maps, new recipe materials folder and a new destination. Only this separate diagnostic copy substitutes the two maps at the original 3.6 m repeat. The mesh, lens, other materials and lighting are identical.

### Physical tests

[Earlier and revised diagnostic samples](samples.txt) · [All faces](bounds.py) · [UV comparison](stone-screen.py) · [Game ceiling](game-ceiling.json) · [Source ceiling](source-ceiling.json)

Neither cut of either profile has an outlying shell vertex beyond one micron or a collapsed face. The four nonpositive normal comparisons in the previous source ochre are absent. Both profiles keep all four reserved spaces and remain within 15.469 mm of ceiling collision across the central grid. The worst repair offset drops from 0.465 to 0.00126 texture repeats across profiles. All 94 material identities hold. For each bounds receipt named ROOT-bounds.json run `python bounds.py /tmp/ROOT` against that build's parent of rooms. The text samples show material, triangle count, outside vertex rows, collapsed triangles and nonpositive comparisons, followed by UV offsets in repeats.

### Lighter trim

One closed mitred loft replaces the five raised blocks at each of twenty painted returns. It beds into the plaster at the back. The game profile changes from 44,171 to 40,651 near triangles and 14,524 to 14,204 mid. [Independent probes](hooks.py) cast from both sides at five stations along each of five runs per return. The [first 500 samples per cut](hook-game-contact.json) show at least 3.91 mm embed and 3.22 mm exposed height. They omit corner vertices and the junction with the upright. The room still needs a direct check at these joints. Run the script with the parent of rooms as its argument.

| Revised game-profile room | Grey | Lime test |
|---|---|---|
| Near | ![Revised grey](hook/Control-0-grey.jpg) | ![Revised](hook/Control-0.jpg) |
| Forced mid | ![Revised mid grey](hook/Control-1-grey.jpg) | ![Revised mid](hook/Control-1.jpg) |

I reopened all twelve [grey](hook/matches-grey.json) and [mapped](hook/matches.json) pairs after the trim change. The ends in A2, C2 and D2 read more lightly and the step remains visible in colour on the far return. The upright still meets the lower horizontal. The simpler hooks are barely perceptible in grey, as intended. The ceiling curve, dark glass, handles and paving remain visually consistent with the first test. The same-lens forced game mid retains the red steps, pulls and straps. Run [compare.py](../compare.py) with stone-20261221/hook and verify [the new pairs](hook/pairs.sha256). The [full source block version](source/) uses the original wash throughout. Its forced mid loses the door hardware and board cuts again. Its original wash is overly distressed. The game-profile comparison is the target for export.

[All slab offsets after the block trial](after.log) · [Mitred version](hook/samples.txt) · [Source bedding](hook-source-contact.json) · [First export](../checks/native/) · [Independent atlas checks](../checks/stone/)

Both cuts in the revised source mesh retain every hook at the sampled stations. There is at least 3.30 mm of backing and 3.22 mm of exposed trim. The [game](hook-game-bounds.json) and [source](hook-source-bounds.json) checks repeat the plane and face tests. Both retain the UV corrections. These physical tests do not award a grade. No exterior far mesh applies to this separate interior. The next domestic section needs its own siting survey, lit openings, working area, floor wear, boarded leaf and native checks.

[Low near grey](hook/Floor-0-grey.jpg) · [Low near mapped](hook/Floor-0.jpg) · [Low forced mid grey](hook/Floor-1-grey.jpg) · [Low forced mid mapped](hook/Floor-1.jpg) · [Camera](hookposes.json) · [Source lime control](hook/source/)

The 570 mm eye shows the dark narrow joints between the flags. The pale stone looks newly installed and the olive mottling dominates the walk line. Mid keeps the repairs but loses the near arris highlight. The source lime control retains the wall lines but again loses the separate door hardware at forced mid. The [exported game control](../checks/native/hook.json) has both cuts and a separate leaf.

[Survey and taper](canal-fit.md) rejects the old setback. In the next isolated test use the WestRim frame, 0.65 m along and 2.25 m back. Remove east and rear lights and panes. Resolve the missing walls and remaining plot separately from any decision about the final gallery or stair. Verify the 2.93 mm excess at the upper plane. Compare a solid plaster recess and domestic ledger surface on the east, keep the four original use volumes and recheck the new standing user in source and packed geometry. Riana option D remains a separate two-storey test.

[Independent section and export replay](../checks/native/README.md) confirms continuous mitres and overlap with all twenty uprights. One crest falls just below a section at depth 138 mm, but the 136 and 137 mm sections and 11,460 centre probes per cut confirm continuity. The separate leaf remains identical to the predecessor. Full in-game switching, lighting and use remain open.
