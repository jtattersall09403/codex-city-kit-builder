# Tsonac · fixture routing and native receipts

The [register](routing.json) covers all 33 requests in the [furnishing schedule](../../authority/furnishing.json) and keeps the ten remaining services visible. The [site](../../plan.json) is still unplaced. There are zero approved furniture poses, zero selected game forms and zero commissioned loose items. The walking points and entrances in the [district](../../blocks/district.json) establish access intent. Camera positions, street elevations and workshop-local test sockets cannot locate native furniture.

## What follows each route

| Route | Current scope | Evidence still needed |
| --- | --- | --- |
| Fixed STAT | Seven proposed supports including the Caravan House ledger, two Mason East surfaces, East elder’s writing ledge and the cold side of the forge | Named reserve, assembled room pose and facing, access, stable feet, polygons, overhead, atlas and native export from one revision |
| Native loose goods | Survey every host for papers, chisels, ingredients and other possessions | Explicit record, custody, placement relation and reviewed weight or purpose per object. Keep quest items distinct. |
| Native FURN | 16 sleeping, seven sitting and eight craft requests | Exact workbench, entry side, enabled markers, footprint, activation and animation. Keep the purchased inn bed separate. |
| Container and stock | One crew chest in Quarry House | Named active reference, reviewed owner, front, lid, persistence, reset, lock, keys, inventory and exclusive stock copy |
| Other use | One blessing ACTI plus travel, teaching, trading and communion | Separate script, quest, payment and actor checks. The sleeping Hist model supplies no activation. |
| Light | The [wall lamp](../stock-audit/) carries separate wall and emitter sockets | Match the source to an installed light, check reach, shadows, overlap and runtime cost. The forge station supplies its own effects. |
| Owned content | Young Hist, ordinary trees and plants, sign discs, cloth and route marks | Integration selects existing assets. Keep fitted growth conditional and the hall banner on hold. |

The [forge pad](../forge/) supports a hypothetical station footprint at floor height. Its socket remains local to the trial. The pad cannot take a loose-item ledger contract. The separate cold sales ledge needs its own measured top. A stone lintel’s bed is a bearing socket. The reserve for a sleeper requires working furniture.

## Using the adapter

Run the local check and tests from the kit root. Set TSONAC_GAME to a trusted game checkout containing the reviewed integration modules for the two additional tests. Only private, reviewed inputs belong in a case file.

~~~sh
python -B cities/tsonac/workshop/fixtures/adapter.py
python -B cities/tsonac/workshop/fixtures/test_adapter.py -v
python -B cities/tsonac/workshop/fixtures/adapter.py --game "$TSONAC_GAME" --batch "$CASE"
~~~

[adapter.py](adapter.py) inspects one JSON object. Each row below lists the inputs beside its `kind`. Results go to standard output. Run the actual placement and live verification tools on the integration machine separately.

| Kind | Case fields and checks |
| --- | --- |
| `native` | `manifest` from [finish_items](../../../../tools/finish_items.py), plus an independent `register` keyed by space and schedule ID. Each row gives `host`, reviewed `owner`, required `users` and reserve `role`. This path checks the schedule’s named-reserve subset. Include the complete registration for every submitted room. Extra relations and goods require their corresponding authored review. |
| `fixed` | `roomDir` relative to the case, `request` with the complete support groups for one interior, exact `handoffs` keyed by fixture ID, room SSE `readback`, measured loose `locks`, and a separate `register` keyed by fixture ID with `host`, `role`, `room`, `pose`, `user`, `sourceAtlas`. Optional `solved` rechecks each returned item against its original polygon. The actual game batch compiler checks atlas bytes, indexed room, orthogonal top coordinates, clearance and rotated object footprints. |
| `stock` | Native case plus `review`, shard `plan` and `obligation` with `owner`, `ownerForm`, `source`, `lock` and explicit `items` list of item/count rows. Traces the stable ID, named space, active REFR and exclusive source-to-stock copy even on unchanged placement. The check covers the plan. |
| `usable` | Native case plus `room`, `review`, `plan`, native `policy` and the game auditor’s `report`. Reconciles each placed reference, source, owner, persistence and required marker indices or the exact non-respawning chest copy. Written REFR, animation and runtime use stay open. |

Twenty-three individual requests qualify for the current indoor audit by use and host. The outdoor minder seat, blessing and eight craft requests need other checks. A mixed room containing a workbench needs a broader audit. Keep its complete arrangement together. Do not omit unsupported entries to pass the indoor check.

## Source receipt · 21 December 2026

- [Thorn fd8536b](https://github.com/jtattersall09403/codex-city-kit-builder/tree/fd8536bccdbc11053c880b3c8c9b182247444be7/cities/thorn/research/Physical/L1-01/Indoor/DresCounter) records the occupied Riana desk and an alternative rotated Ulvarys ledger. Follow the [fixed trial](https://github.com/jtattersall09403/codex-city-kit-builder/blob/fd8536bccdbc11053c880b3c8c9b182247444be7/cities/thorn/workshop/construction/fixed_counter_trial.py) for measurements. Preserve each untouched reserve, route, light and transform. Tsonac requires its own physical samples. The two Thorn chest inventories remain exclusive to Thorn.
- The local [item validator](../../../../tools/finish_items.py) and [stock helper](../../../../tools/check_container_stock.py) matched that branch byte for byte. The adapter uses their validation, digest, unique-row and plugin-key functions and the game’s layout projection and ID generation.
- [Game 9218c71](https://github.com/jtattersall09403/skyrim-argonia/tree/9218c7124a0d0a8172a1e8f0b17beaf00940c833) provides [kit_surfaces](https://github.com/jtattersall09403/skyrim-argonia/blob/9218c7124a0d0a8172a1e8f0b17beaf00940c833/docs/design/kit-surfaces.md) and [kit_usable](https://github.com/jtattersall09403/skyrim-argonia/blob/9218c7124a0d0a8172a1e8f0b17beaf00940c833/docs/design/kit-native-usable.md). Use the former to verify the actual imported STAT and stage loose goods. Use the latter after geometry review, studio commit and a native stock build to verify the winning plugins, committed scene and use clearances. Keep full catalogues, plugin paths, records and mesh data local.
- All six [test groups](test_adapter.py) passed with the actual game modules loaded in memory, including 38 deliberate refusals. The tests use synthetic coordinates, atlas bytes and item records. The native audit substitutes test record readers, scene, binding verification and motion callbacks. The actual game functions check the synthetic plan, donor, pose, inventory, support and solved placement. The kit-only run exercises four groups and skips the two game-dependent checks. No live solver, studio, game records or engine tests were run.
