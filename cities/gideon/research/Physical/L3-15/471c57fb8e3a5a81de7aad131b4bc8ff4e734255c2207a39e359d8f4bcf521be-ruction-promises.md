# Ruction Ring: recorded promises against the built room

Records read with `review/quest_brief.py gideon` from skyrim-argonia: `story/design/quests/lines/merchants.md:128` (quest 1, The Ruction Ring), `merchants.md:403` (place table), `36-cast-roster.md:107` (Drusus Faleria) and place_give row gideon 15 (fence).

| Promise | State | Where |
|---|---|---|
| A fighting pit under the city with its own way in | met | Leaf in West arena yard, arrival 0.75 m inside, 29 risers of 0.18 m down 5.22 m to the ring walk |
| The goal is shown before the player commits | met | The sand is seen over the landing rail from the stair foot (RuctionReveal) |
| A second approach or loop | met | West and east gallery routes each run the full ring from the stair foot to the fixer, 13 route points a side, both clear on visible and collision meshes |
| One bout that ends on a yield; a loser may fight again | met | Challenger and novice queue, second and duel-start markers, yield marker and the challenge route across the sand; all reach each other from the sand origin |
| Spectators | met | Two spectator markers on the ring walk |
| Drusus Faleria talks only to a winner or a buyer; he fences stolen Company goods | met | Fixer and customer markers face each other across a barred screen at the far side from the stair; private vendor inventory reserved behind it; no sign or public marker names him |
| Fence service (place_give gideon 15) | met | Reserved Drusus marker, customer marker and private vendor inventory |
| Novice fighter at a low fixed level, 150 gold or Speech 25 price, journal text | open, downstream | Actors, levels, prices and quest logic are authored in the project |

Daylight: the four barred quarry lights sit 2.3 m below the yard paving with no grating above. Recorded as borrowed-light shafts, day only. A yard grating is an exterior change and is open.

Company house (same quest line): strong room with barred lunette and door reserve, one chest reserve, bed reserve upstairs, mage counter. Open: the records say "the strong room's chests" (plural) and name Nuxal-Tei and Opilia; the room reserves one chest and unnamed factor, guard and mage stands.

In-game checks still required: load-door pair, final navmesh, follower recovery on the stair, gate swings, one bout with actors.
