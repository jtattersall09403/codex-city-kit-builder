# Usable furniture in Thorn and Fort Thornmoth

**Current integration register:** [service and fixture obligations](integration/README.md), [native validation contract and tests](https://github.com/jtattersall09403/skyrim-argonia/blob/9218c7124a0d0a8172a1e8f0b17beaf00940c833/docs/design/kit-native-usable.md). These resolve requirements and refusal semantics; actual game forms, animation, plugin and engine verification remain open.

**Integration design, 21 December 2026.** Author placement in the kit. Resolve the working references against the installed game. Use an existing Skyrim or mod furniture record (FURN) and its model by default. Custom appearances are possible. The game project already copies furniture, changes cloth and pairs a visible hammock with a separate sleep marker. Neither site has passed an in-game use test here.

## What to build

| Fixture | Kit work | Game work |
| --- | --- | --- |
| Private, shared, guest and prison beds | Fit the measured bed, each usable side, head clearance and route. Build the alcove, screens and bedside fittings. | Bind a sleep FURN to its exact resident, household, inn, guard or prison use. Keep the rentable bed free of resident schedules. |
| Seat, stool, bench, throne | Place each seat centre, facing, approach and exit. Keep the table, knees, back and neighbouring seats clear during entry and rise. | Use a sit FURN. Count enabled, reachable markers individually. Check player use and the intended actor's package. |
| Forge, anvil, grinding, armour bench, smelting, tanning, alchemy, enchanting and cooking | Design around the real working face. Build the matching masonry, flue, fuel and surroundings. Reserve room for moving tools, a second worker where needed and safe passage. | Preserve the station FURN, model, workbench data, keywords, related effects and any necessary linked references. Check the intended menu and a real recipe or operation. |
| Tables, shelves, cupboards and ordinary clutter | Build every fixed, inert object and its collision. Record the free surfaces with local frames, obstructions and load heights. | Use separate references for opening containers, activators, harvests, scripted, takeable and physics items. Leave no duplicate in the static mesh. |

Apply the [city service list](game.md) to every promise. The western smith needs a second actor position for Huzei. Reconcile a combined forge and anvil against both actions. The tavern needs a dedicated rent bed and working pot. Keep Saint Roris on the [shrine path][shrine] and the six usable saltrice plants distinct from scenery. The [fort programme](fort.md) separates watch bunks, officers, visitor and prisoner beds. Keep the [fort cell][cell] and [town Owing mat][owing] on their respective law paths. Preserve the law system's actual references when filling a space.

## Placement and verification

1. Keep a stable site, space, fixture and marker identity. Save purpose, required users, service, owner, schedule, enable conditions and a measured pose. Record the contact frame and the independent actor positions. Export the fixed surround through [kit intake][intake]. Bind each working piece separately using the existing [layout transform][pose] and a verified plugin and local form key. A bare mesh through the static importer supplies no furniture behaviour.
2. Collect the locally resolved record and mesh before final fit. The [catalogue][cat] lists type, bounds, model and keywords. Also check enabled markers, entry restrictions, interaction keyword, flags, display name, bench type, skill, scripts, animation and [recipe keyword][recipe]. Verify the winning override. The [copy writer][copy] can read the source plugin directly. A name search or approximate box cannot certify these properties.
3. For new looks, prefer [cloth swaps and known compatible models][looks]. Run [furniture_check][check] and inspect [the field comparison][compare]. A completely new visible design needs a matching marker rig and collision, or a separately verified invisible furniture reference. Confirm that the player can target it through the surround. Compare the built plugin and local files, including overrides. The comparison alone cannot prove animation, targeting or behaviour.
4. Reject a failed [layout verdict][verdict] before applying edits. The tool can emit removals even for an incomplete result. Check each active marker's approach and exit against real collision, the final dressed room, moving doors and connected navmesh. [Room coverage][nav] samples reference origins. [Use-space checks][use] screen mattress intrusion, entry, floor support and container clearance. Add full motion checks for each claimed place. Missing data stays unresolved.
5. Bind [routine targets][stops], [ownership][own] and [room rental][rent] by reference ID. Reject [substituted stops][fallback]. Verify scripted changes, disabled states and route closures. Use an in-game player and a scheduled NPC for the intended actions. Record the prompt, permitted or denied use, animation, working interaction, exit, reuse and save/reload. Check shared seating occupied together, rent before and after payment, and the prison return. Keep each untested case open.

**Evidence boundary.** At the pinned project revision, an isolated Python probe of `use_space.faults` returned no faults with zero markers and with lean-only markers. With two synthetic sit markers and stubbed support and entry results, one blocked and one clear also returned no faults. Blocking both produced the expected refusal. The [project tests][tests] include locally gated mesh cases. Real game assets, plugin output and runtime behaviour still require the integration machine.

[Creation Kit furniture fields](https://tesck.ru/index.php/Furniture) · [Skyrim SE recipe workbench keyword][recipe]

[recipe]: https://papyrus.bellcube.dev/skyrimse/script/constructibleobject/function/getworkbenchkeyword/
[intake]: https://github.com/jtattersall09403/skyrim-argonia/blob/ba5dc3afb28ac248a4a1ccd096787cce285bf86b/tools/places/kit_intake.py#L4-L16
[pose]: https://github.com/jtattersall09403/skyrim-argonia/blob/ba5dc3afb28ac248a4a1ccd096787cce285bf86b/tools/places/layout.py#L392-L405
[cat]: https://github.com/jtattersall09403/skyrim-argonia/blob/ba5dc3afb28ac248a4a1ccd096787cce285bf86b/tools/places/assets/Catalogue/Program.cs#L39-L104
[copy]: https://github.com/jtattersall09403/skyrim-argonia/blob/ba5dc3afb28ac248a4a1ccd096787cce285bf86b/tools/ArgoniaPlaces/Build/Own.cs#L145-L153
[looks]: https://github.com/jtattersall09403/skyrim-argonia/blob/ba5dc3afb28ac248a4a1ccd096787cce285bf86b/tools/places/own_bases.py#L238-L302
[check]: https://github.com/jtattersall09403/skyrim-argonia/blob/ba5dc3afb28ac248a4a1ccd096787cce285bf86b/tools/places/own_bases.py#L776-L791
[compare]: https://github.com/jtattersall09403/skyrim-argonia/blob/ba5dc3afb28ac248a4a1ccd096787cce285bf86b/tools/ArgoniaPlaces/Build/Own.cs#L246-L296
[verdict]: https://github.com/jtattersall09403/skyrim-argonia/blob/ba5dc3afb28ac248a4a1ccd096787cce285bf86b/tools/places/layout.py#L493-L528
[nav]: https://github.com/jtattersall09403/skyrim-argonia/blob/ba5dc3afb28ac248a4a1ccd096787cce285bf86b/tools/places/build.py#L1799-L1809
[use]: https://github.com/jtattersall09403/skyrim-argonia/blob/ba5dc3afb28ac248a4a1ccd096787cce285bf86b/tools/places/use_space.py#L311-L328
[stops]: https://github.com/jtattersall09403/skyrim-argonia/blob/ba5dc3afb28ac248a4a1ccd096787cce285bf86b/tools/places/people.py#L361-L366
[own]: https://github.com/jtattersall09403/skyrim-argonia/blob/ba5dc3afb28ac248a4a1ccd096787cce285bf86b/tools/places/people.py#L396-L430
[rent]: https://github.com/jtattersall09403/skyrim-argonia/blob/ba5dc3afb28ac248a4a1ccd096787cce285bf86b/tools/places/people.py#L518-L565
[fallback]: https://github.com/jtattersall09403/skyrim-argonia/blob/ba5dc3afb28ac248a4a1ccd096787cce285bf86b/tools/places/people.py#L225-L248
[tests]: https://github.com/jtattersall09403/skyrim-argonia/blob/ba5dc3afb28ac248a4a1ccd096787cce285bf86b/tools/tests/test_use_space.py#L29-L133
[cell]: https://github.com/jtattersall09403/skyrim-argonia/blob/ba5dc3afb28ac248a4a1ccd096787cce285bf86b/tools/places/draft/jail.py#L150-L204
[owing]: https://github.com/jtattersall09403/skyrim-argonia/blob/ba5dc3afb28ac248a4a1ccd096787cce285bf86b/tools/places/draft/jail.py#L444-L475
[shrine]: https://github.com/jtattersall09403/skyrim-argonia/blob/ba5dc3afb28ac248a4a1ccd096787cce285bf86b/tools/places/build.py#L2793-L2825
