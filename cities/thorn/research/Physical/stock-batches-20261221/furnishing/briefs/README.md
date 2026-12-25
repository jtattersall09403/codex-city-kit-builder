# Wall fitting trials

These are proposals for six new fittings. The [manifest](batch.json) maps 68 original directions to 53 hosts. It keeps 15 returns with their host. No return gets its own door, title, inventory or service. MerchantHall, Votives and StoneMarket have no confirmed room. SaltriceQueen uses the historical QueenHold hint. GatePier is excluded.

| Proposed piece | Design context | Held-back context | Compare |
|---|---|---|---|
| DockCupRail | DockTavern | Canal24Return1 | Cup removal and wet basket depth |
| CanalWrapRail | Canal01 | MothBarracks | Threshold clearance and bunk-end load |
| KeepBeltRail | OldKeepReturn1 | TwoLanterns | Belt ends and household spool clearance without signals |
| HideDryingBar | HideStore | Canal03Return1 | Batten-backed skin and cloth spanning opposing supports |
| UlvarysSkid | Ulvarys | MothBond | Stack patrol and guard-only store access |
| GrainRubBoard | GuildGranary | Canal18 | Dry aisle wear and removable splash protection |

Keep the second contexts out of initial fitting. Test the variant there once its design is fixed. A second context may require a different attachment or reject the piece entirely. Preserve both outcomes. A proposed key addresses only the relevant part of that wall's brief. For instance, the tavern still needs its rented-room lining and hearth shield.

## Reading the manifest

- `families` distinguishes one dedicated hanging, nine reusable methods requiring adaptation and twelve missing designs with candidate construction methods. Referenced operators are checked in the workshop source. The AST check proves availability only. It does not prove dimensions, geometry or visual quality.
- `stockContext` gives source dimensions or plate datums for the two Dres counters, three shelf sizes and the tally mat. Floor-supported stock stays distinct from wall attachments. Host links are for comparison and clearance.
- `cases` preserves each wall's wording, exclusions, variant and host. Consult the host's native exclusions once across all its parts. Keep moving leaves, use and retrieval positions, sightlines, bed access and actor routes clear. Verify the back, supports, wear, collision and shadow. Any interactive or loose content requires a separate native reference.
- `hosts` includes 135 reference IDs from the 159-row intake. The other 24 belong to outdoor or other contexts outside this wall set. All 159 are unresolved. The catalogue tools in Skyrim-Argonia at `tools/places/assets/catalogue.py`, `tools/places/furniture_kit.py` and `tools/places/kit_bindings.py` require the local asset machine's models and profile. This file uses the workshop intake. It selects no plugin record, runtime behavior or owner. Keep Ulvarys correspondence and cash in separate native containers.

## Recheck

From this directory pass the workshop checkout path as the final argument.

```sh
python -B batch.py /path/to/workshop
python -B test_batch.py /path/to/workshop
```

The first command verifies the checked-in manifest against the resolved source data and exact split. The second includes 17 negative tests. Verify before consuming any batch data. A changed brief, source registry, operator, stock or assignment requires reconciliation. Review the changes before updating any source digest in `sources.json`. Use `batch.py /path/to/workshop --write` to regenerate after review. No game data or meshes are generated.
