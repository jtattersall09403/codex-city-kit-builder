# Thorn from a clean district

21 December 2026 · L1-01 · [Composition authority](../../../concepts/overview.png) · [Mesh and replay](mesh.md) · [Party lines and grades](edges/) · [Current site driver](../../../workshop/site/thorn_district.py)

## New measured massing

![Regional model](regional.png)
![City model](city.png)

The new driver reads the expanded plan and a fresh surveyed surface. The compact city, room layout, roads, cameras and low fort have been retired. Only regression tests use the former plan. No legacy settlement mesh is an input. The clean replay reproduced all 273,482 triangles and their colours from the 17 [listed design inputs](report.json) and the source scripts. A second run using tools/city.py matched the [saved stream](verification/report.json). No assembled rooms or game-ready geometry are implied by these coloured shapes.

The western hill fort is 60.745 m clear of the city polygon with 69.837 m of eastern approach. It has its own site. Keep the old keep within the city. The field outlines, water levels and crops are illustrative. [Before display cuts](base/regional.png), surveyed ground hid seven entire beds and parts of the others. The display clips 6,748 m² of basin area. Actual earthworks, usable irrigation and harvest routes remain open. No terrain file was changed.

The upper street still has two conspicuous blank setback masses. Try occupied shoulders while holding the climb and palace view. Keep the curved waterfront hall visible over the curtain and separate the stilt eaves visually. Three 5.72 m roof joints now have zero plan overlap and 15 matched profile stations apiece. The survey of the original proxy walls found 28 plots with no level public frontage. Fix the junctions in section. Start with WestRim's two shared faces and the 4.6 m street step. Keep the [52 building briefs](verification/programme.json) separate from the ship spaces and any actual room construction.

## Generated study

![Generated regional comparison](study.png)

[Prompt](study.txt) · [Inputs in order](study.sha256). The elevated fort, layered town and busy island convey the intended relationship. Retain the survey's dry south road, the eastern inlet and the approved offset ascent. Reject the new water across the south, enlarged front gate, unverified banners and extra crowns. The proposal does not establish a faction or transfer authority.

## Actual L1 pieces informing the study

![Dres blade, reed eave and Velothi return](Line-0.jpg)
![Matched grey](Line-0-grey.jpg)

These are freestanding material and form trials. The reed roof is still thin in silhouette, the Dres ribs look rounded and the Velothi bevel has fine dark breaks. They have no placement in the survey. Continue swept construction, actual bearing and rear tests together.

## Checks and retirement

Use a fresh output directory for a staged city from before this change. The default work/Thorn is safe here because it held no previous city atlas. The workshop refuses 20 stale output cases and both transfer modes. Run tests/test_district_driver.py and the terrain and site library suites. The legacy loading study remains in history at fb24ad32. Its registered locations no longer apply. Both skills now start with broad comparisons, separate individual review from inventory and require all dependent placements to be rerun after shared changes. No grade.
