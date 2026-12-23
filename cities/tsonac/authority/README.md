# Tsonac · people, services and furnishing

The [programme](programme.json) assigns the 19 place services and 32 promises to the [image-led district](../blocks/district.json). The [furnishing schedule](furnishing.json) describes 33 minimum native-use requests and a further survey at every one of the 30 plots and 29 outdoor spaces. Every service and promise remains open. None of the requests has measured placement, game binding or runtime clearance.

## How to read the schedule

- Use the host ID to join the allocation. A child host uses its parent for context. Assign household, title and crime owner separately when the game data identifies them. Null means unknown. No household or person row at the checked revision assigns Tsonac residents. The rough population figure cannot set final bed capacity. Shared housing, visitor galleries, keeper beds and the single rental bed have separate needs.
- Hosts carry the proposed built surrounds, access, route checks and relevant study numbers. [Masons’ lane](../concepts/studies/06-Masons-Lane.png) and [roofs and courts](../concepts/studies/13-Roofs-and-Courts.png) show how work and home entrances share a through route. Study numbers are visual cues. Examine each actual fit separately.
- Use [the local design](https://github.com/jtattersall09403/skyrim-argonia/blob/ba5dc3afb28ac248a4a1ccd096787cce285bf86b/newworld/places/tsonac/design.md) for the activity, household, schedule, lock and sign briefs. Use the approved [east view](../concepts/compass/east.png) for composition. Promises marked `replan` need review against earlier geometry, in particular the pyramid, portal, plaza, flights, shore, forge and mud ring. Do not transfer the old axes, radius or detached house positions. The tower-free town remains joined across its courtyards and passages. The shrine calendar is a separate study option.
- The elders govern under native law, with watches and six speakers. Keep Thornway Watch’s toll and cage outside Tsonac. The Sisei-Xul has one proposed banner socket at the hall door. The [runner](https://github.com/jtattersall09403/skyrim-argonia/blob/ba5dc3afb28ac248a4a1ccd096787cce285bf86b/newworld/places/tsonac/runner.json) and local design name Tsonac. The [catalogue](https://github.com/jtattersall09403/skyrim-argonia/blob/ba5dc3afb28ac248a4a1ccd096787cce285bf86b/newworld/sources/art/faction-banners.json) lists only Helstrom and Aroxhu in the banner’s placement description. Reconcile that omission before binding. Preserve the cream-on-teal leaf, drop and urn. Red and jade architectural pigments in the art do not establish banner designs. Check wind, door motion, poles and sign sightlines.
- The integration agent supplies the young sleeping Hist and ordinary plants from owned Skyrim and mod assets. Measure their actual roots, crown, collision and wind envelope. Reserve the ring’s centre for the tree. Keep the blessing activation separate. Only add fitted plants after a specific fit failure, e.g. trailing growth around a custom rain lip.

## Service and story checks

| Location | Source sequence | Work to verify |
| --- | --- | --- |
| Quay and Root Landing | 0, 18 | Both fares and both directions. Transfer during MN07. One pupil alternates between answering calls and selling spells. Test the route at closing and during quest travel. |
| Carvers’ pavilion | 1 | Separate trade, working face, lost cart conversation and suspended loads. |
| Forge and hunters | 2–7, 12 | Cold counter, teaching station, forge with anvil, wheel, armour bench, outdoor hide rack. The game shares a crafting keyword for forge and anvil. Check the actual combined model and its animation before satisfying both records. |
| Sap-seller | 8, 9 | Shop and working lab, with private sleep and storage behind. |
| Tree-Minders’ Hall and Hist | 10, 11, 16, 17 | Pupil’s trade, Expert teaching, timed blessing and single communion award after the stone is restored below the council hall. |
| Quay House | 13–15 | Innkeeper, distinct rented bed and working pot. Walk to the guest room after closing while keeper and buyer are asleep. |

Apply the seven state checks in the programme. They refer to the design beats, with stage IDs still to bind. [Sisei-Xul 4 and 6](https://github.com/jtattersall09403/skyrim-argonia/blob/ba5dc3afb28ac248a4a1ccd096787cce285bf86b/story/design/quests/lines/sisei-xul.md#L196-L242) distinguish Tselan’s tomb from the deed beneath Tsonac. [House Cardruhn 6](https://github.com/jtattersall09403/skyrim-argonia/blob/ba5dc3afb28ac248a4a1ccd096787cce285bf86b/story/design/quests/lines/house-cardruhn.md#L225-L238) changes Akeeta-Sul’s availability. Resolve pupil trade and access to her key if she dies. [Chainbreakers 6](https://github.com/jtattersall09403/skyrim-argonia/blob/ba5dc3afb28ac248a4a1ccd096787cce285bf86b/story/design/quests/lines/chainbreakers-newworld.md#L530) governs the carter’s son. Keep chargeable service times, state-dependent dialogue, room music and occupant packages separate from furniture.

## Integrating Thorn’s furnishing work

1. Recheck the current [Thorn pilot](../../thorn/ITEMS.md), [usable objects](../../thorn/USABLE.md), [stock process](../../thorn/CONTAINERS.md) and [shared solver adapter](../../../tools/finish_items.py). The reviewed Thorn pilot covers two containers. Reuse the shared adapter when the matching game-side measurement tools and room surveys are ready.
2. Use the schedule as input to design. Commission each room and exterior reserve, entry face, protected sweep, support surface and actor route against real local assets. Expand household quantities. Separate the eight overhead links and both berth reservations from stand-alone residences. Assign each to the bearing plots and test passage beneath. Register the whole exterior in game units. Until measurement, no deployable items manifest exists.
3. Group by registered game space. Preserve request IDs and map each to one actual placement relation. Record the real owner, purpose, required users and post-placement work. Test a working shrine or hidden seat through its supported integration path if an ordinary visible model conflicts. Choose verified winning assets and measured bindings on the integration machine. Keep private catalogues and meshes local.
4. Reject incomplete solves, stale sessions, ambiguous reserves, missing markers and removals. Verify native stock, scripts, theft response and animation through actual collision. Check standing, approach, interaction, exit, save, reload, reset and AI use. Retest occupied routes at both cuts. Inventory, enable conditions and permission changes need their own game-side checks.

## Audit receipt · 21 December 2026

Run from the kit root.

```sh
python -B cities/tsonac/authority/check.py
python -B cities/tsonac/authority/test_contract.py
python -B cities/tsonac/authority/check.py --game "$GAME"
python -B skills/derive-architecture-kit/scripts/quest_brief.py tsonac --project "$GAME"
```

The local check joins district IDs, services, stages, signs and native-use requests. Fourteen deliberate mutations exercise refusal paths. The in-memory adapter probe uses synthetic room names, an arbitrary box, dummy reserve names and a limited projection of the game relation fields. It only tests schema compatibility. The pilot also passed the reviewed game revision’s actual `to_thing` projection and `RELATIONS` in isolation with 33 requests across 18 synthetic groups. No live scene was solved.

The game check compares [fingerprints](source-check.json) of the Tsonac rows, runner, promises and banner against [ba5dc3a](https://github.com/jtattersall09403/skyrim-argonia/tree/ba5dc3afb28ac248a4a1ccd096787cce285bf86b). Source inspection used a local temporary subset for the quest brief and comparison, including the three quest lines above and [place tables](https://github.com/jtattersall09403/skyrim-argonia/tree/ba5dc3afb28ac248a4a1ccd096787cce285bf86b/newworld/story/data/db). The adapter matched Thorn blob `efedf2872ba51bcd3707c4d2504c2359c6384d4e`. Check the full game checkout again when the story, asset catalogue, game tools or Thorn pilot changes. A source change requires review before renewing the fingerprints.
