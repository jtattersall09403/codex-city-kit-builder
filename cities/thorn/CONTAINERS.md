# Working containers · House Ulvarys

**Current integration register:** [service and fixture obligations](integration/README.md), [native validation contract and tests](https://github.com/jtattersall09403/skyrim-argonia/blob/9218c7124a0d0a8172a1e8f0b17beaf00940c833/docs/design/kit-native-usable.md). These resolve requirements and refusal semantics; actual game forms, animation, plugin and engine verification remain open.

Use two reviewed native **CONT** records, one per need. Place each with a single **REFR**. Fit the fixed woodwork and props around the moving lids. A custom finish can retain the working model and compatible animation. A new moving mesh needs its own rig, opening and closing test and matching collision.

## From room to inventory

Follow [the measured placement procedure](ITEMS.md) with the current [manifest](items.json). Having reviewed the catalogue choices, geometry and studio session, run from the game checkout with KIT and RUN as in that procedure.

```sh
python "$KIT/tools/check_container_stock.py" "$RUN/review.json"
```

This prints the room, resolved source bases and stable stock references even on an unchanged solve. For the current layout in `HomeThorn_Ulvarys` these are the expected IDs from [the game's layout function][layout].

| Reference | Use | Required inventory |
| --- | --- | --- |
| LAYD6BD55A73FPLACE | Letter chest | One copy of each reviewed letter. Cover Llaros selling the locations, Redclay Watch, the roll at Julo and the Vicecanon's refusal. |
| LAY24F1288C8CPLACE | Factor's strongbox | Exactly 400 gold, once. |

Keep the Expert night lock on the [counting-house door][room]. Verify two watchmen, the factor's room marker and [quest disclosures][quest]. The container locks have separate design decisions. Keep merchant stock, confiscated goods and player storage on their own systems.

At game revision `ba5dc3a`, [place stock sources][sources] have no Thorn entry. Add both references to the normal Thorn stock source when the real room is ready. Use the printed `space` and `ref`, resolve House Ulvarys to the sanctioned owner and use the reviewed letter item keys. Use the strongbox's `gold` field once. Name each container on the placed ref to suppress inherited dressing. Rebuild the project's stock tables and place shard. The [planner][plan] resolves ownership, lock and key, copies the container and replaces the placed base. The [writer][stock] clears respawn and writes inventory. The [placement writer][ref] assigns ownership and the lock. Preserve the winning model, sounds and any required linked data. Reject donors with unrelated scripts or quest conditions.

Run with the resolved owner and one `--letter` per distinct approved item form, using plugin and six-digit local ID. The shell example assumes one collected document.

```sh
python "$KIT/tools/check_container_stock.py" "$RUN/review.json" \
  --plan out/places/shards/thorn/plan.json --owner "$OWNER_FORM" --letter "$DOCUMENT_FORM"
```

The audit follows each staged ID to its placed form, stock copy, exclusive source binding and exact planned contents. It reports locks for inspection. It reads files only. Run `python tools/test_container_stock.py` in the kit checkout for the synthetic success and refusal cases.

## Still to prove

Check form types, story text, ownership resolution, any keys, the built plugin's actual non-respawn flag and inventory, and enable conditions on the integration machine. Check for duplicate rewards in quest scripts. The game's [space screen][lid] approximates the lid and accepts either long side. Measure the full opening sweep and access from the actual front. Test each distinct mechanism once in game, including prompt, sound, animation, theft response, taking contents, closing, reopening, saving, reloading and returning after cell reset. Revisit any different clearance or script. The pilot has no live plugin or runtime signoff.

[layout]: https://github.com/jtattersall09403/skyrim-argonia/blob/ba5dc3afb28ac248a4a1ccd096787cce285bf86b/tools/places/layout.py#L427-L452
[room]: https://github.com/jtattersall09403/skyrim-argonia/blob/ba5dc3afb28ac248a4a1ccd096787cce285bf86b/story/design/quests/lines/chainbreakers-newworld.md#L605
[quest]: https://github.com/jtattersall09403/skyrim-argonia/blob/ba5dc3afb28ac248a4a1ccd096787cce285bf86b/story/design/quests/lines/chainbreakers-newworld.md#L430-L445
[sources]: https://github.com/jtattersall09403/skyrim-argonia/tree/ba5dc3afb28ac248a4a1ccd096787cce285bf86b/newworld/sources/stock/places
[plan]: https://github.com/jtattersall09403/skyrim-argonia/blob/ba5dc3afb28ac248a4a1ccd096787cce285bf86b/tools/places/stock/plan.py#L137-L249
[stock]: https://github.com/jtattersall09403/skyrim-argonia/blob/ba5dc3afb28ac248a4a1ccd096787cce285bf86b/tools/ArgoniaPlaces/Build/Stock.cs#L34-L49
[ref]: https://github.com/jtattersall09403/skyrim-argonia/blob/ba5dc3afb28ac248a4a1ccd096787cce285bf86b/tools/ArgoniaPlaces/Build/Write.cs#L621-L645
[lid]: https://github.com/jtattersall09403/skyrim-argonia/blob/ba5dc3afb28ac248a4a1ccd096787cce285bf86b/tools/places/use_space.py#L262-L308
