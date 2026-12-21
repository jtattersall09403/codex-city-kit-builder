# Fort Thornmoth · gaol screens

The old hull filled every gap in both long grilles. The intake returns also carried solid rectangles at either side of each gate and over its opening. The new rigid body uses the stock posts, rails, uprights and continuous timber plates, including the timber over each gate. The fixed bars and open gate apertures are visible in both decoded streams.

[Projection sheet](grille.jpg) · [Counts, NIF digests and routes](grille.json)

Read the columns from left to right as visible triangles, old collision, new collision and an overlay of the visible and new cuts. Dark means air. Ivory means blocked. In the overlay cyan marks a hull in clear air and gold marks visible fabric without a hull. Narrow edge differences can disappear when the sheet is reduced.

## Decoded SSE trial

Compare two isolated HomeThorn_MothBond packs with the same placement file. The 99,119 placed render triangles including the separate leaf match element for element. The shell gains 96 collision boxes and 13,056 bytes. The placed collision stream grows from 1,632 to 2,784 triangles.

Shoot axial rays on a 5 mm square grid through the four fixed screens, starting 100 mm before each nominal plane and ending 100 mm behind. This covers the widest plate at 183 mm. Each ray contributes one sample regardless of surface count. The projected masks measure blockage. They cannot detect differences in the depth of a hit.

| Of 1,498,428 samples | Prior | Revised |
| --- | ---: | ---: |
| Both blocked | 571,409 | 569,319 |
| Both open | 258,403 | 925,167 |
| Only hull blocked | 667,923 | 1,159 |
| Only visible blocked | 693 | 2,783 |

The baseline long panels have zero common open samples. Both new panels show slots between the uprights across all four tiers. The intake openings remain clear at 120,648 samples each across the central 1.32 m from 50 mm to 2.335 m high. The remaining differences include fine edge detail. Widening the band to 250 mm each way also catches adjoining woodwork behind the intake screens. For example the west side has visible hits around x = −1.51 m, z = 2.94 to 3.08 m, beyond the x = −1.34 m grille. The wider mask counts are retained separately.

## Occupied checks

On the revised pack run the room programme with the other object reservations solid and the three active lock volumes toggled. With all open, both decoded streams pass the full occupied route check. Closing just the west gate cuts prisoner access, closing just the east cuts sentence access, and closing just the bond gate cuts the two evidence, moon sugar and smugglers purses approaches. Each other lock target stays reachable in the individual trials. All three targets are disconnected with all gates closed. Expected unreachable routes are recorded in the JSON.

Reproduce in the workshop Python environment with the staged source, project reader and tools on PYTHONPATH, and the workshop Recast executable selected. Each pack root contains HomeThorn_MothBond and its matching atlas. Run `python cities/thorn/workshop/access/grille_trial.py OLD_ROOT NEW_ROOT OUTPUT`. The local tests in `tests/test_thorn_grille.py` and `tests/test_thorn_returns.py` probe both baked cuts and collision.

This trial uses proxy locks and offline geometry. Check the actual door references, projectile and spell travel, collision margins, AI detection and frame cost in game. The result covers this fixed screen only and carries no level award.
