# Imperial workings: how to build with it

What the Empire dug, vaulted and walled, and what the marsh has done to it. State on 30 December 2026: in work. The pieces stand and are used by three scenes; no stranger has judged them yet.

## The one rule

Everything lies on squares of 4.2 m. A piece begins and ends in the middle of a square's side. A floor is 4.2 m over the next, a slope or a flight falls 2.1 m in one square. A sheet of stone, brick, flags or rock is one square wide, so any wall runs on into any other.

| File | Pieces |
| --- | --- |
| `vault.py` | groined vault (whole or holed), pier, arch, eight kinds of side (`face`), bricked stopping, flags, kerb and rail at a drop, cell front (shut, open, torn), stone stair, cistern side and bed, barred gate, oak door |
| `drift.py` | drift (straight, turn, tee, cross, end, down), props (whole, charred, cracked, fallen), boards behind them, rails, cart, adit mouth, fall of stone, headframe, winch, trestle and its deck, chute, hut from outside and inside, stove, fungus, benches cut in a hill |
| `tower.py` | ring storey round a well shaft, the shaft with its stair, well-head, drum from outside (plain, battled, broken), `stack` of leaning drums, fort wall by the bay (slits, arch, gate, blank), buttress, portcullis, half-fallen slate roof |
| `cut.py` | chamber cut from the rock with bunks, benches and niches of the same stone, passage, house door in rock, cut blocks, quarry crane, plank floor wedged between walls |
| `dress.py` | roots, roots on a wall, creeper fitted to a wall, pipe, pump, shackles, bunk, racks for arms and tools, key board, stone ledge, powder stillage, gangway |
| `sets.py`, `furnish.json` | the furnishing set: `lay(space, zone, group, seed)`, `camp(...)` for a fire on open ground, `settle(...)`, which moves or leaves out what does not fit |
| `dig.py` | `Dig.vaults(plan, ...)` lays a whole plan of vaulted bays from letters; `lamp`, `fire`, `glow`, `pool` |

Wear is a setting: `state` for timber, `broken` and `caps` for vaults, `kind` for a side.

## Six outlines from the same pieces

- **agia-nero**: `stack` of three drums, each leaning its own way, with the well stair inside.
- **blackrose-prison**: drums in a ring about a taller one, `fortwall` between them, `vaults` on two floors under it.
- **mine-m12-m107**: `trestle` out over a valley, `hut` and `headframe` on the bench behind.
- **mine-m22-m103**: `terraces` as seven sinking steps, one shaft at the bottom.
- **imperial-ruin-m19-m74**: one drum alone with nothing in it but `shaft`, and a lane of `front` doors under it.
- **fort-chalkmoth**: one block cut out of its hill, no wall of laid stone in it.

What each place must make for itself is listed in `docs/identities/imperial-workings/requirements.md`, under "Left for the place".
