# Tsonac's exterior: where it stands

## Built

- The whole city on its ground: 29 buildings, the Xanmeer with its two flights and summit shrine, 21 streets and courts, 18 stairs, two gates, two bridging rooms, the raft quay and the carvers' yard.
- The rock round it: ten sculpted shapes on one sheet, stood 156 times along both river banks, round the hill gate and under the hill houses, each with collision; the big ones have far cuts.
- Fixed things in the streets: 8 stall frames, 8 fire bowls, 2 drinking basins, 10 benches, 5 carved stones, stone planters, 4 hide frames, 7 sign brackets, the crane, roped mooring posts, the mooring raft, and an awning with a breaking stone where a debt is worked off.
- All 21 outdoor spaces furnished, each thing with whose it is and why: 29 kinds of yard furniture of Tsonac's own, stood in `refs/`, and the held pieces, goods and people listed in `draft/outdoors/` for the intake.
- The summit calendar: twelve carved months of the Argonian year about the oath stone.
- All stone, timber, rope and iron painted with the shared recipes in Tsonac's own colours and working.
- 31 named spots for quests, services and law, and the needs each building and space serves.
- 113 lanterns of Tsonac's own design, built into the buildings and stalls at no extra draw.
- Roofs in use: board shades, rain cisterns, drying lines, beds and painted edges, a different set on each.
- 30 doorways with 31 leaves. Each leaf was designed with its building.
- Collision of boxes and convex solids. The walk test reaches every street, stair and door, and the summit. It treats walls, rocks and shut doors as solid: 5,073 m² can be walked.
- Nothing in the streets is seen through: `ts_check.through` looks from every walked eye point, and from the fields and water round the city, for a face met from behind, which the game does not draw. Hidden faces that show go back on (`lean.show_seen`) and open sheets get a back (`lean.back_up`).
- Growth on 82 walls and seven climbers rooted in beds: Tsonac's own lance leaf and sky-blue flower, laid with `kits/core/lite/climber.py` where people in the streets can see them. Each is part of its wall's own model.
- `draft/plants.json`: 466 rows, one for every plant that grows from earth in the city's pots, troughs and beds. `plants.py check` finds no fault.
- Models, textures, far cuts, ground patch and draft records, made in about half a minute.

## Measured

The cost of every model and cell is in [BUDGET.md](BUDGET.md). All of it is inside the budgets. Skyrim-argonia's own reader opens every model and agrees with the counts.

Every model is inside the limits of `docs/cost.md`, and `tests/test_tsonac_exterior.py` fails when one is not.

## Remains

- Looks: one reader with no brief looked at twenty views, found nothing broken and marked them 70 to 88 beside a street in a released game. What is left as it is stands in `progress/WORKLOG.md` under "Left at 90".
- Stand-ins in the pictures, for the intake to place: the Hist, the trees, the plants in pots and beds, and the water.

## Not possible here, without the game's files

- Choosing the ground textures. `draft/ground-intent.json` says in words what each stroke should be.
- Placing the held Hist, trees, plants, signs, fires, smoke and water. Plants are rows in `draft/plants.json`; the rest have their places in `draft/reservations.json`.
- Placing the held furniture and loose goods of `draft/outdoors/`.
- Seeing frame time, light and the far cuts in the game.
- Fitting to the pinned province ground. The city stands on the trial ground in `terrain/`, which was rebuilt outside the province build.
