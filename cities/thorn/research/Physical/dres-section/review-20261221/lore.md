# Thorn and Fort Thornmoth • source reconciliation

Game main `ba5dc3afb28ac248a4a1ccd096787cce285bf86b` and integration `f068089da2c99fcd1776626cef20f05d1c55f7cd` have identical story and world database trees. `git diff --name-only origin/main HEAD` lists 17 documentation, tool and test differences. At workshop `87f20c53ace8a7a4868c0661e938e94f5044e1f3`, `python3 cities/thorn/authority/check.py /workspace/argonia` confirmed 52 building assignments, 27 service rows and three conditional faction marks. The check covers service type and count. It does not verify dialogue, physical placement, ownership FormKeys or runtime behavior.

## State checks for future builds

- The council at Helstrom retains the Archwardens. Thorn's Vicecanons govern locally with field owners. Reserve the green Archwarden cloth for WatchYard and MothCaptain and purple House Cardruhn cloth for the active stall. Keep the fort's reed pennants. No public Ulvarys, Chainbreakers or Xeech-Leel emblem at the city gates. See `story/lore/extrapolation/argonia-4e201-state.md` lines 133–149, `newworld/sources/art/faction-banners.json`, and `newworld/story/data/db/place_note.jsonl` lines 481–490 and 2253–2262. Preserve expelled Dres and Imperial historical layers and the converted Guild granary. Use native law in the city and foreign law with cells at the fort for both posts, per `place_law.jsonl` lines 49, 148, 151 and 225.
- In `story/design/quests/lines/chainbreakers-newworld.md` lines 435–448, test the Expert night lock and daytime hide until closure. Both patrols must see the exposed route. Test Speech 60 or escape when spotted. Keep the three revelations in the letter chest separate from 400 gold in the factor's strongbox. The named door at TwoLanterns still needs to work after the return. Lines 552–573 give divergent closure and fence states. Keep the independent SouthQuay fence. Lines 355–364 alter MothArms trade on combat at Thornway. The cage belongs at the outpost.
- Under the same quest directory, `house-cardruhn.md` lines 367–375 and 424–441 require the 2,000 gold stall strongbox and the player trade transition when Ervyn wins. `sisei-xul.md` lines 244–256 and 454–461 require the log handover and independent stall closure, plus a Master ship lock. Stage distinct quay encounters for the different crews. Keep all three public passenger routes clear during combat, per `travel_route.jsonl` lines 7, 69, 80–82 and 89.
- No local rows were found in `person`, `household`, `place_state` or `place_influence`. The older `story/design/quests/review/truth/talkers-thorn1.md` references a retired source. Do not import those actors, cages or patrol coordinates on that basis. The updated brief supersedes the low rise and flat central ground in the older place notes. Retain grassland paddies, the field-edge Hist, a toll route and a watch jetty.

## Cross-place obligations by proposed destination

The [game tie table](https://github.com/jtattersall09403/skyrim-argonia/blob/f068089da2c99fcd1776626cef20f05d1c55f7cd/newworld/story/data/db/place_tie.jsonl) has 37 rows involving either site. Four have both endpoints here, yielding 41 local obligations. Each proposed destination below resolves to a workshop authority ID. Use these to test routes and reserve space. They confer no title. Canal01 is a provisional divers' home. The captain's message recipient remains open.

| Line | Tie | Proposed destination | Local requirement |
|---|---|---|---|
| 18 | arorha.clay-pots-saltrice | Market | Buyers of pots at Thorn and a seller of saltrice. |
| 25 | aroxhu.pottery-madder | MerchantHall | A Thorn buyer who bought the madder red. |
| 30 | ayiin.stone-fish | StoneMarket | Builders at Thorn who buy the stone. |
| 33 | badal.pots-saltrice-thorn | Market | Buyers at Thorn. |
| 86 | fort-chalkmoth.chalk-carts | StoneMarket | A buyer of chalk at Thorn. |
| 102 | fort-thornmoth.captain-dines | MothCaptain | The captain absent some evenings. |
| 102 | fort-thornmoth.captain-dines | Vicecanons | The Vicecanons who dine with him. |
| 103 | fort-thornmoth.toll-gate | WatchYard | A toll gate and the share of takings. |
| 103 | fort-thornmoth.toll-gate | TollClerk | The toll-takers at Thorn, and the people the garrison protects. |
| 104 | fort-thornmoth.warden-takes-toll-on-salt-carts | WatchYard | A warden who rides out to collect tolls, and talk of the toll. |
| 105 | fort-thornmoth.word-past-gate | MothCaptain | The captain and his word. |
| 105 | fort-thornmoth.word-past-gate | TollClerk | A recipient at Thorn. |
| 127 | guxal.field-owners | Fields | Field-owners who dislike the headwoman's kin. |
| 129 | guxal.sap-and-salt | Market | A market and a seller of salt and cloth. |
| 170 | kaochalit.dunmer-herbalist | ResinShop | Talk of her origin at Thorn. |
| 193 | logging-camp-25-m63.timber-and-crew-to-thorn | MerchantHall | A timber buyer or builder at Thorn who takes the planks. |
| 207 | mine-28-m65.salt-blocks-to-thorn | HideYard | A salt buyer at Thorn. |
| 255 | outpost-23-m64.thornway-guards-from-fort | MothBarracks | Give the fort garrison members who rotate to the post, and someone who receives the runner's word. |
| 266 | outpost-29-m66.wardens-rotate-from-fort-thornmoth | MothBarracks | Give the fort a garrison from which they rotate out and back. |
| 338 | seafalls.seafalls-pilots-thorn | Arrival | Place the Thorn end of the road where the ships come from. |
| 368 | thorn.ancestor-mask | Votives | Give Thorn a grandmother who asks for the mask. |
| 369 | thorn.ancestor-offerings | SaintRoris | Give Thorn families who walk out. |
| 370 | thorn.ash-urn-buyer | Market | A Dunmer relic-seller who pays for the urn. |
| 371 | thorn.bronze-smith | WestForge | A smith who buys the metal. |
| 372 | thorn.clay-buyers | Market | Give Thorn buyers who return from Inoja. |
| 373 | thorn.dunmer-traders-lodge | MerchantHall | Give Thorn talk of the traders' trips. |
| 374 | thorn.missing-crew | DockTavern | Give Thorn talk of the missing crew. |
| 375 | thorn.stone-sold-to-thorn-builders | StoneMarket | Give Thorn builders who buy the stone, a mason who visits, and talk of the cart that did not arrive. |
| 376 | thorn.thorn-buyer-welkynd | MerchantHall | Give Thorn the buyer who wants the welkynd stone. |
| 377 | thorn.thorn-captives-log | Vicecanons | Give Thorn the Vicecanon and the Dunmer families who want the log. |
| 378 | thorn.thorn-divers-strongbox | Canal01 | Give Thorn the divers' home. |
| 379 | thorn.thorn-ferryman-father-boat | Arrival | Give Thorn a ferryman who gives the errand. |
| 380 | thorn.thorn-relic-seller-ring | Market | Give Thorn a relic-seller who pays for the ring. |
| 381 | thorn.thorn-ring-thornmoth-gate | SouthQuay | Give Thorn quay smugglers who talk of the gate. |
| 381 | thorn.thorn-ring-thornmoth-gate | WatchYard | Place a gate where the ring passes goods, with a guard who looks away or takes pay. |
| 382 | thorn.unpaid-pots | Market | The buyer at Thorn who is out of pocket. |
| 383 | thorn.velothi-goods | Market | Give Thorn buyers of Velothi goods. |
| 384 | thorn.wary-of-buyers | Market | Give Thorn buyers who offer too much. |
| 416 | tsonac.tsonac-thorn-trade | StoneMarket | Give Thorn buyers of stone and carved goods, and sellers of saltrice, cloth and iron. |
| 439 | ysan.ysan-lintel-stones-lost | StoneMarket | Give Thorn a client who awaits the carved lintel stones. |
| 442 | ysan.ysan-thorn-stone-trade | StoneMarket | Give Thorn buyers who complain of the price, and sellers of salt, rope and cloth. |
