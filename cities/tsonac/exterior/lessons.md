# Lessons from Tsonac's exterior

| Date | Problem | What failed | What worked | File and function | Cost | Picture |
| --- | --- | --- | --- | --- | --- | --- |
| 2026-12-23 | A crane that looks basic | Plain square beams with a painted grain | The shared joinery: worn edges, end grain, wedges, iron pins, and a rope drawn round its wheels | `ts_build.py`, `crane`; `lite/craft.py`, `lite/hoist.py` | 5,580 triangles, 3 draws | `progress/gallery/r15-crane-close.jpg` |
| 2026-12-23 | The shared lashing is dear on small things | `craft.lashing` costs 48 triangles a turn. The crane came to 76 triangles a square metre against a limit of 45 | One sleeve that rises over each turn and dips between | `ts_build.py`, `turns` | 16 a turn | `progress/gallery/r15-crane.jpg` |
| 2026-12-23 | Rope pattern on the edges of beams | A row of the wood sheet used to its full height, so the worn edge read the next row | Take each row in by 12 mm at both sides before giving it to `craft.Stock` | `ts_build.py`, `WOODS` | None | |
| 2026-12-23 | Shared stone looked blue and cartoonish at first | A grey second stone beside a tan one, and our own edge darkening on top of the recipe's | Second stones from the same warm family, fewer chips, and half the edge darkening | `sleeper_maps.py`, `stones` and `quarry` | 18 seconds for 4 sheets | `progress/gallery/r15-hist-square.jpg` |
| 2026-12-23 | Wet paving went dry | The recipe's shine is made for dry stone | Raise the shine of the whole sheet, and let the low parts stand wet | `sleeper_maps.py`, `quarry` | None | |
| 2026-12-23 | Lamps that do not light the wall beside them | 129 real lights would break the limit of six at a spot | Write the glow into vertex colour, and cast real light from 28 | `lean.py`, `warm` | No texture, no draw | `progress/gallery/r12-forge.jpg` |
| 2026-12-23 | A roof that shows its tile from a hill | Patches bigger than one slab | Keep every patch under a slab's size. Put moss at the rim in vertex colour | `sleeper_maps.py`, `stones` | None | |
| 2026-12-23 | Hollow stones seen through loose joints | Hidden ends were left out | Draw the ends wherever the joint is loose enough to see into | `sleeper_kit.py`, `course` | About 2% more triangles | `progress/gallery/r12-roof-joint-fault.jpg` |
| 2026-12-23 | A retaining wall with a gap | A strip 45 cm wide in the plan belonged to nothing | Look for ground no space owns, and close it in the plan | `ts_plan.py`, `BEDS` | None | |
| 2026-12-23 | Spots for quests that land in a wall | Points typed in by hand | Name a target, then take the nearest ground the walk test proves free | `ts_points.py`, `rows` | 3 seconds | |
| 2026-12-23 | Which hiding planes really hide | Planes placed by rule. Some could be seen past through a porch | Send 4,320 lines out from each plane, and keep it only if stone stops them | `ts_ground.py`, `tight` | 5 seconds | |
