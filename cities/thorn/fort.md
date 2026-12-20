# Fort Thornmoth • the Archwardens' western toll

**Thorn satellite, 4E 201.** This is a separate game place, `fort-thornmoth`, on the same local plan as [Thorn](game.md). Use one common ground and road design and give the fort its own ownership, entrances, beds, service records and crime faction. The following are design obligations and site measurements. All six services were [open in the game data][open] at [the reviewed revision][rev].

## Why the gate stands here

The [place record][pin] and [site needs][need] place the fort west of Thorn, with a nominal 60 m radius and access to the shore within 80 m. The [owner's ruling][small] specifies a small Imperial fort. The [old donor note][notes] suggested The Perilous Pass, with a warehouse, a pass and six interiors. This build follows the [whole-kit method][kit]. Reconstruct the working garrison and its four occupied blocks. Leave the donor's hostile population, Nordic stockade and distillery out.

The project places its symbol over the northern channel. The chosen court sits on the near bank inside the nominal radius. Keep both the original pin and the placement offset in any registration handoff. Apply the offset once. Use the court, walls, approaches and landing to define ownership because a 60 m circle around the old pin omits part of the fort.

| Control in [the local metre frame](terrain/README.md) | Measurement |
| --- | --- |
| Game map pin | XY (202055.7, 170147.8) game units, local (−158.866, −8.777) m |
| Court centre | Local (−166, −66) m, XY (201556.3, 166142.2) game units. Offset 7.134 m west and 57.223 m south, about 57.67 m in all |
| Wall setting-out square | E −186 to −146, N −86 to −46. The original centred 40 × 40 m square intersects **0 m²** of dry land. On the chosen centre, **1,600 m²** lies on land in both the source and smoothed surveys |
| Landing axis | From the north postern at (−166, −46), 5.206 m of land before the smoothed shore at N −40.794. Next bank N +30.992. Retain open water in this approximately 71.79 m channel |
| Closest bank | 3.866 m from the square on the smoothed survey. Check projecting corners, stairs, retaining feet and piles individually before grading |
| Eastern gate | (−146, −66), about 44.94 m in a straight line from the city west gate at (−108, −90). Route the cart around the Hist and keep the footway open |

The [road survey](terrain/README.md#fort-thornmoth-and-the-western-approach) connects road 346 to the western bend. Preserve the approach from the junction, and replace its wet terminal approach with the authored toll road through the two gates. Use the measured quay and jetty in the water graph. The [159 m approach estimate](https://github.com/jtattersall09403/skyrim-argonia/blob/ba5dc3afb28ac248a4a1ccd096787cce285bf86b/newworld/story/data/db/travel_approach.jsonl#L41) refers to map pins.

Reproduce the footprint measurement from this directory. These tests use the horizontal water boundary. A dry footprint alone leaves finished rise, flood clearance, seabed, joint support and route gradient unproved.

~~~python
import json
from pathlib import Path
from shapely.geometry import LineString, Point, box, shape

pin = Point((202055.7 - 213176.3) / 70, (170147.8 - 170762.2) / 70)
old = box(pin.x - 20, pin.y - 20, pin.x + 20, pin.y + 20)
plan = box(-186, -86, -146, -46)
axis = LineString([(-166, -46), (-166, 50)])
for filename in ("source.json", "coast.json"):
    ground = shape(json.loads((Path("terrain") / filename).read_text())["land"])
    assert ground.intersection(old).area < 0.01
    assert abs(ground.intersection(plan).area - 1600) < 0.01
    print(filename, plan.distance(ground.boundary), ground.intersection(axis))
~~~

## The fort at a glance

The [garrison notes][notes] give a low rise, square grey stone walls, gatehouse, a road bar and a watch-boat jetty. The Legion left at the secession, 4E 5–10. Old Archein families hold the keys in the Archwardens' name. Their captain still drills them in the Legion manner. Place small reed-cord pennants on inherited sockets. Keep the banner of the Empire retired. The garrison tends a small Imperial shrine in the yard. The field Hist south-east of the fort belongs to Thorn. Preserve open ground between fort and town so that both silhouettes read from the field path.

The [Marches][culture] use local Argonian soldiers, a Dunmer quartermaster and visiting Dunmer drivers. Estimate ten stationed people, up to a dozen in the narrative. Assign each person one bed and a shift, with the captain in separate quarters. The [room programme](../../kits/thornmarsh/thorn_rooms.py) reserves eight watch bunks plus the captain’s and quartermaster’s own beds, a visitor bunk and separate prisoner beds. Allow for the detachments rotating through [Thornway][thornway] and [Marshgate][marshgate] in scheduling. The fort has [P2 modest means][wealth] with open T1 and ceiling T2. Its [friendly disposition][danger] has D1 approach, D2 local strength and D2 reward. A visitor normally encounters a queue and scrutiny.

| Space | Required use | Access and evidence |
| --- | --- | --- |
| West road and gatehouse | Receive carts, salt blocks, travellers, toll collector and guard. Set a waiting cart off the wheel tracks. | Sweep a full cart, driver and turn from the western approach through the raised arm and both gates. With the arm down, demonstrate a controlled stop, guard reach, free pedestrian space and an approach to pay a bounty. |
| East gate toward Thorn | Leave the post through the grain traffic toward the smith's smoke. The captain goes to dine with the Vicecanons. | Test delivery to the city and the reverse after dark. Keep the Hist's public approach clear. Preserve the [separate message hook][ties] by the north postern. The recipient remains unassigned. |
| North postern and jetty | Watch boat, crew, mooring, water toll inspection and an alternative way out. | Test the landing in both directions, open-water departure, under-keel clearance, boarding and re-entry. Mark a message route bypassing the toll gates. Keep Thorn's travel landing independent. |
| NW • `MothBarracks` | Sleepers off shift, kit storage, free guest bunk and breathing room around the hearth. | Transfer between the watch stations and beds without crossing the prison or a locked store. Distinguish the guest bunk from all resident beds. |
| NE • `MothCaptain` | Captain's private quarters, orders, receiver for the Thornway runner, accounts and toll shares. | Training and a public audience at the yard or office. Keep private sleep and records behind a separate threshold. |
| SE • `MothArms` | Public service counter, arms rack, repair stock and Dunmer quartermaster. | Issue opening toward the yard. A locked inventory area must leave the through-route to the east gate usable. |
| SW • `MothBond` | Guarded confiscation store, separate barred cells and custody desk. | Give the secure room and the cell different locks. Preserve an external release point. Test prisoner, guard and visitor paths independently. |
| Yard | Armour repair, grindstone, drill patch, sheltered Imperial shrine and passage north. | Reserve each working side, approach and exit. Keep both cart tracks, postern sightline and the shrine's standing space clear under full use. |

### Six game services

Use the original [place_give sequence][services] when binding assets and people.

| Seq | Assignment | Proof required in the game |
| ---: | --- | --- |
| 0 | MothArms | Dunmer quartermaster sells iron and steel arms and old Imperial-pattern armour. Verify normal trade and the refusal state below. |
| 1 | Arms yard | Grindstone, entry side and unobstructed operating animation. |
| 2 | Arms yard | Armour workbench and its own operator clearance. |
| 3 | Captain | Journeyman Block training in a safe drill space. Preserve access when the captain returns from town. |
| 4 | MothBarracks | A free bunk once the captain trusts the player. Also verify the [main quest 13 Reel-Ka benefit][rank] at Archwarden forts when there is no local bounty. |
| 5 | MothBond | Locked store room holding confiscated moon sugar and smugglers' purses. Keep these objects separate from evidence and player inventory. |

### Arrest and sentence

[Foreign law][law] applies at this inherited office. The fort keeps its own cell and receives prisoners from [Thornway and Marshgate][jailrefs]. Thorn city uses native law and its own Owing. Keep the two crime jurisdictions separate.

The game-side [jail finder][finder] requires an interior with a `copy_of` and recognised jail, gaol or prison base editor IDs. A room name alone will miss that check. The [fallback][fallback] applies fines only. Require a positive jail result for this place. If a kit header lacks the required metadata, address that explicitly at intake.

- Provide bars, a locking inner door, a usable prisoner bed and floor space beside it. The [current planner][planner] uses 384 game units (5.49 m) for bed-to-lock search, 128 or 192 units (1.83 or 2.74 m) for marker offsets and 48 units (0.69 m) of bar clearance.
- Designate one primary prison marker for the sentence. Keep two persistent crime-owned evidence chests in the jail room, one each for stolen goods and the player's inventory. Provide a visitor route to recover them after a break-in.
- Link the interior prison marker to the exterior release/wait position at the correct town-door arrival. Test payment, surrender, sentence, exit, follower wait, escape, stolen goods, inventory and post-release turn.
- The shared foreign faction schema and the Brethren's narrower story scope need reconciliation. Test a Thornway arrest as well as Marshgate. Check the actual set of enforcers per quest before declaring that bounty correct.

### Quest and traffic states

| Trigger | Fort behaviour |
| --- | --- |
| [House Cardruhn 2 • The Blind Gate][blind] | A compromised guard periodically lets the house's cart pass untouched. Test an inspected cart and an exempt cart on the same road. The report chest and sergeant belong at Marshgate. |
| [Chainbreakers 6 • The Toll Chain][chain] | If the player fights the Thornway wardens, Thornmoth's quartermaster refuses future trade. Preserve the other fort services. The hostage cage belongs at Thornway. |
| [Bramman's Brethren 8 • The Hollow Tide Run][pirates] | Fighting Marshgate creates a bounty the narrative assigns to Marshgate and Thornmoth. The contested payment and watch change occur at Marshgate. Keep this outcome from blocking the main journey through Thorn. |
| [Thorn's smuggling ring][sugar] | Maintain a cart waiting place and the gate guard's sightline. Link the confiscated sugar in the locked store with the quay trade. The captain's message and the identity of the occasional favoured driver are story hooks. |
| [MN07 travel][slice] | The fort is passed on the journey from Thorn. Preserve the route to Ysan and the Pale Harvest at all gate and faction states. |

The dimensions, quadrant assignments, gate positions and boat access arrangement are workshop decisions. Verify geometry, game integration, scene states and art separately. A service reservation alone earns no operational completion credit.

[rev]: https://github.com/jtattersall09403/skyrim-argonia/tree/ba5dc3afb28ac248a4a1ccd096787cce285bf86b
[open]: https://github.com/jtattersall09403/skyrim-argonia/blob/ba5dc3afb28ac248a4a1ccd096787cce285bf86b/newworld/story/data/db/give_delivery.jsonl#L293-L298
[pin]: https://github.com/jtattersall09403/skyrim-argonia/blob/ba5dc3afb28ac248a4a1ccd096787cce285bf86b/newworld/story/data/db/place.jsonl#L49
[need]: https://github.com/jtattersall09403/skyrim-argonia/blob/ba5dc3afb28ac248a4a1ccd096787cce285bf86b/newworld/story/data/db/place_terrain_need.jsonl#L68-L69
[small]: https://github.com/jtattersall09403/skyrim-argonia/blob/ba5dc3afb28ac248a4a1ccd096787cce285bf86b/docs/owner-rulings.md#L2067-L2069
[notes]: https://github.com/jtattersall09403/skyrim-argonia/blob/ba5dc3afb28ac248a4a1ccd096787cce285bf86b/newworld/story/data/db/place_note.jsonl#L481-L490
[kit]: https://github.com/jtattersall09403/skyrim-argonia/blob/ba5dc3afb28ac248a4a1ccd096787cce285bf86b/docs/decisions/0043-a-place-may-be-built-whole-by-the-owners-city-kit.md
[culture]: https://github.com/jtattersall09403/skyrim-argonia/blob/ba5dc3afb28ac248a4a1ccd096787cce285bf86b/newworld/story/data/db/culture.jsonl#L1
[thornway]: https://github.com/jtattersall09403/skyrim-argonia/blob/ba5dc3afb28ac248a4a1ccd096787cce285bf86b/newworld/story/data/db/place_tie.jsonl#L255
[marshgate]: https://github.com/jtattersall09403/skyrim-argonia/blob/ba5dc3afb28ac248a4a1ccd096787cce285bf86b/newworld/story/data/db/place_tie.jsonl#L266
[wealth]: https://github.com/jtattersall09403/skyrim-argonia/blob/ba5dc3afb28ac248a4a1ccd096787cce285bf86b/newworld/story/data/db/place_wealth.jsonl#L49
[danger]: https://github.com/jtattersall09403/skyrim-argonia/blob/ba5dc3afb28ac248a4a1ccd096787cce285bf86b/newworld/story/data/db/place_danger.jsonl#L49
[ties]: https://github.com/jtattersall09403/skyrim-argonia/blob/ba5dc3afb28ac248a4a1ccd096787cce285bf86b/newworld/story/data/db/place_tie.jsonl#L102-L105
[services]: https://github.com/jtattersall09403/skyrim-argonia/blob/ba5dc3afb28ac248a4a1ccd096787cce285bf86b/newworld/story/data/db/place_give.jsonl#L293-L298
[rank]: https://github.com/jtattersall09403/skyrim-argonia/blob/ba5dc3afb28ac248a4a1ccd096787cce285bf86b/story/design/quests/lines/main-plot.md#L157
[law]: https://github.com/jtattersall09403/skyrim-argonia/blob/ba5dc3afb28ac248a4a1ccd096787cce285bf86b/newworld/story/data/db/place_law.jsonl#L49
[jailrefs]: https://github.com/jtattersall09403/skyrim-argonia/blob/ba5dc3afb28ac248a4a1ccd096787cce285bf86b/newworld/story/data/db/place_law.jsonl#L148-L151
[finder]: https://github.com/jtattersall09403/skyrim-argonia/blob/ba5dc3afb28ac248a4a1ccd096787cce285bf86b/tools/places/draft/jail.py#L120-L132
[fallback]: https://github.com/jtattersall09403/skyrim-argonia/blob/ba5dc3afb28ac248a4a1ccd096787cce285bf86b/tools/places/draft/jail.py#L260-L298
[planner]: https://github.com/jtattersall09403/skyrim-argonia/blob/ba5dc3afb28ac248a4a1ccd096787cce285bf86b/tools/places/draft/jail.py#L58-L73
[blind]: https://github.com/jtattersall09403/skyrim-argonia/blob/ba5dc3afb28ac248a4a1ccd096787cce285bf86b/story/design/quests/lines/house-cardruhn.md#L164-L175
[chain]: https://github.com/jtattersall09403/skyrim-argonia/blob/ba5dc3afb28ac248a4a1ccd096787cce285bf86b/story/design/quests/lines/chainbreakers-newworld.md#L353-L364
[pirates]: https://github.com/jtattersall09403/skyrim-argonia/blob/ba5dc3afb28ac248a4a1ccd096787cce285bf86b/story/design/quests/lines/pirates.md#L319-L339
[sugar]: https://github.com/jtattersall09403/skyrim-argonia/blob/ba5dc3afb28ac248a4a1ccd096787cce285bf86b/newworld/story/data/db/place_tie.jsonl#L381
[slice]: https://github.com/jtattersall09403/skyrim-argonia/blob/ba5dc3afb28ac248a4a1ccd096787cce285bf86b/docs/phases/nw-08-build-slice-2-places.md#L40-L49
