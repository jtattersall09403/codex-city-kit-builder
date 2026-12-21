# Tsonac · Arnesian Jungle

[3D inspector](https://tsonac-workshop.quietoleander19.chatgpt.site/inspect.html) · [Camera overlays](https://tsonac-workshop.quietoleander19.chatgpt.site/scale.html) · [Live workshop for the owner](https://tsonac-workshop.quietoleander19.chatgpt.site) · [Illustrated diary](https://github.com/jtattersall09403/codex-city-kit-builder/issues/2) · [Work by level](work.json) · [Update procedure](progress/)

![Tsonac, seen from the water](concepts/Tsonac-Discovery.png)

## What to build

Start with the landing and look up past the carvers and the market bend towards the great steps. The young sleeping Hist and the council entrance share the upper terrace. The stonecutters carry the local wave carving and its mineral pigments through a continuous run of homes, workshops, courts and roof passages. Beneath the hall, the cut passes a Velothi niche and earlier Ayleid ribs. Keep these successive layers identifiable.

The visual direction came from the open composition above. [All four directions](concepts/Tsonac-Four-Views.png) and the [east enlargement](concepts/compass/east.png) informed the subsequent [block allocation](blocks/). Check the [camera discrepancies](workshop/intake/) when fitting the upper arch and forge. The [working terrain](terrain/) needs registration against the pinned province before any patch. The city remains joined through party walls and eight crossings. Prove the inhabited routes and upper rooms once constructed.

- [Cultural references](concepts/References.md), [wording for the image studies](concepts/prompts/), [individual perspectives](concepts/compass/) and [street studies](concepts/studies/).
- [People, services, quests, signs, history and furnishing](authority/) cover the 19 service rows and 32 local promises. Check the latest Thorn furnishing data before binding each room. Integration supplies owned trees, the Hist, ordinary planting, working items and gameplay.
- [Shared components](workshop/stock-audit/), [the first comparison](workshop/review01/) and [the second carved opening](workshop/stone/) record physical work. Retain both visible and collision clearances. A workstation can hit one while the other clears.

## Current phase

Level 1 physical trials. The register and its [checked feed](progress/live.json) carry current results. The concept plan and component renders establish no playable installation. Review every required subject at 90% or above in each level in order. See the [workshop rules](../../AGENTS.md) and [review procedure](../../skills/derive-architecture-kit/references/delivery.md).

From the repository root, prepare the authored inputs and verify the dashboard.

~~~sh
python -B tools/city.py --site cities/tsonac --out work/Tsonac plan
python -B cities/tsonac/workshop/intake/tests/test_tsonac_intake.py
python -B cities/tsonac/workshop/stock-audit/audit.py
python -B cities/tsonac/progress/publish.py --check
~~~

Keep work on `codex/tsonac`. Read the latest [diary post](https://github.com/jtattersall09403/codex-city-kit-builder/issues/2) and [progress instructions](progress/) before a new run. Use scratch storage for native exports, recreated comparisons, texture bakes and intermediate scenes. Keep full approved images, their inputs and review evidence traceable by digest. Pin historical links before retiring superseded previews.


## Current physical checks

| Subject | Evidence |
|---|---|
| Tselan road | [Watch gate, shoulders and stair flight](workshop/high-gate/) |
| Market | [Colour and wear](workshop/light/) · [Carved doorway](workshop/patina/) · [Joined return](workshop/returns/) · [Staggered flanks](workshop/return-finish/) · [Private counter](workshop/shade/) · [Matched details](workshop/studies/) |
| Quay House | [Hearth, work surface and service corridor](workshop/hearth/) |
| Combined export | [Physical stock](workshop/pack/) · [Independent readback](workshop/stock-transfer/) |
| Smith | [Workstation clearance and ash drains](workshop/forge/) |
| Council | [Velothi niche and Ayleid ribs](workshop/undercroft/) |
| Landing | [Raft, moorings and water tests](workshop/landing/) · [Shore and road trial](workshop/ground-fit/) · [Cargo crane](workshop/crane/) · [Bypass](workshop/shore/) |
| Hist Square | [Owned-asset reservation trial](workshop/roots/) · [Camera checks](workshop/scale/) |
| Furnishing | [Integration routes and refusals](workshop/fixtures/) · [Sap seller’s sign and lamp](workshop/trade-sign/) |
| Game packaging | [Repeat costs and lighting](workshop/budget/) · [Coexistence with Thorn](workshop/bindings/) · [Collision fit](workshop/contact-fit/) |
