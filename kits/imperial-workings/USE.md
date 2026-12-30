# Imperial workings: how to build with it

What the Empire dug, vaulted and walled, and what the marsh has done to it. Four scenes show it: `cities/show-imperial-workings`.

## The one rule

Everything lies on squares of 4.2 m. A piece begins and ends in the middle of a square's side. A floor is 4.2 m over the next, a slope or a flight falls 2.1 m in one square. A sheet of stone, brick, flags or rock is one square wide, so any wall runs on into any other.

| File | Pieces |
| --- | --- |
| `vault.py` | groined vault (whole or holed), pier, arch, nine kinds of side (`face`), bricked stopping (whole, or broken from the far side), flags, gutter, kerb and rail at a drop, cell front (shut, open, torn), stone stair, cistern side and bed, barred gate, oak door |
| `drift.py` | drift (straight, turn, tee, cross, end, down), props (whole, charred, cracked, fallen), boards behind them, rails, cart, adit mouth, fall of stone, spilled ore, gold vein, headframe, winch, trestle and its deck, chute, hut from outside and inside, stove, fungus, toadstools, dripstone, benches cut in a hill |
| `tower.py` | ring storey round a well shaft with a hooded hearth, the shaft with its stair, well-head, drum from outside (plain, battled, broken, split from top to bottom), `stack` of leaning drums with its ledges, leaning door, plank gallery on a round wall, fort wall by the bay (slits, arch, gate, blank), buttress, portcullis, half-fallen slate roof |
| `cut.py` | `fort`, a whole fort left standing in its own quarry; chamber cut from the rock with bunks, benches, niches, windows, hearth and pillars of the same stone; passage; house front in rock and its painted leaf; a band of flints (`flints`) and fallen chips (`chips`) for its walls; cut blocks; quarry crane; plank floor wedged between walls |
| `dress.py` | roots (hanging, on a wall, thick out of a split, one great one through a vault), creeper, rushes, lily leaves; pipe, pump, shackles, lead seals, a rope made fast; made-up bunk, bedding, racks, wall shelf, key board, stone ledge, powder stillage; washing, cloths, lean-to, hearth ring, peg rails and tool racks with their gear, nets, a hung cage, the timber front of a bunk, a casement (lit or boarded), a long table with its benches, trodden dirt and loose straw, fern and grass for a ledge, log seat, fire basket, gangway |
| `sets.py`, `furnish.json` | the furnishing set: `lay(space, zone, group, seed)`, `camp(...)` for a fire on open ground, `settle(...)`, which moves or leaves out what does not fit and says why |
| `dig.py` | `Dig.vaults(plan, ...)` lays a whole plan of vaulted bays from letters; `lamp`, `fire`, `glow`, `pool` |

Wear is a setting: `state` for timber, `broken` and `caps` for vaults, `kind` for a side, `split` and `crown` for a drum. The colours of all seventeen sheets are the settings at the head of `looks.py`: another place paints its own from them.

## Six outlines from the same pieces

- **agia-nero**: `stack` of three drums, each leaning its own way, with the well stair inside.
- **blackrose-prison**: drums in a ring about a taller one, one of them `split`, `fortwall` between them, `vaults` on two floors under it.
- **mine-m12-m107**: `trestle` out over a valley, `hut` and `headframe` on the bench behind.
- **mine-m22-m103**: `terraces` as seven sinking steps, one shaft at the bottom.
- **imperial-ruin-m19-m74**: one drum alone with nothing in it but `shaft`, and a lane of `front` doors under it.
- **fort-chalkmoth**: `fort`, one block cut out of its hill, no wall of laid stone in it.

## Who else could borrow what

Gideon's frontier: the split and broken drums, galleries, mended battlements. The wild deep: dripstone, toadstools, great root, terraces. Mine-Burner towns (Jarecai, Kharaxos): charred props, boards and headframe. The Stone-Sleepers' quarries: crane, blocks, benches. Anybody poor: bedding, washing, lean-to, wall shelf.

## Taking it in

- Rows of `refs.jsonl` whose `section` begins with `show:` are likenesses of the game's own trees, there for the pictures. Leave them out, and stand held trees at `draft/trees.json`.
- The arms racks are empty: hang held arms on them. The tool racks, peg rails and nets carry their own gear, which belongs to the wall. A shelf's reserve has its height.
- What water there is, falls and standing pools, is listed in `docs/identities/imperial-workings/water.json`: the water lane makes it.
- Books on shelves and tables are held ones chosen by title in the scene files (`book:Title`).
- What each place must make for itself is listed in `docs/identities/imperial-workings/requirements.md`, under "Left for the place".
