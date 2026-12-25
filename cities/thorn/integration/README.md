# Native gameplay references: Thorn and Fort Thornmoth

21 December 2026 — design reconciliation and handoff register. The current
[design brief](../game.md), [fort programme](../fort.md),
[ownership assignments](../authority/assignments.json), [district](../blocks/district.json),
[usable-furniture scheme](../USABLE.md), [container scheme](../CONTAINERS.md) and
[item manifest](../items.json) are reconciled against the pinned game project
main revision `ba5dc3afb28ac248a4a1ccd096787cce285bf86b`. Every game authority
link in [native-inventory.json](native-inventory.json) includes that revision
and the source lines.

This register contains requirements and **unresolved** native bindings.
It supplies design constraints to the room builder and the integrating agent.
It carries no final fixture poses, no verified native record/reference
selection, and no in-game acceptance. Role, authority owner, service operator,
source donor hint, and winning game FormID are distinct fields.

| Coverage | Count |
| --- | ---: |
| Authoritative game service rows (Thorn 21, fort 6) | 27 |
| Native requirement and candidate rows (Thorn 126, fort 33) | 159 |
| Explicit requirements, including one unresolved contents quantity | 61 |
| Lower-bound named donor furnishings | 3 |
| Workshop programme rows; one primary required of four candidate uses | 4 |
| Other workshop programme rows | 11 |
| Historical room fitting candidates requiring reconfirmation | 80 |
| Current district role / fort building portal obligations | 53 |
| Additional unclassified historical room inspection hints | 20 |
| Measured fixed counter support surfaces from indoor trials | 2 |
| Verified native bindings / engine acceptance | 0 / 0 |

An obligation row can represent several units, an item count, a service actor
or a logical role. A total is not a quantity of installed furniture. The old
[room fitting programme](../fit_trial/requirements.json) remains useful for
early sizing and functional candidates; the current larger district determines
the design scope. Returns in a joined block are members of their host, and
each native door pair will follow the authored enterable boundaries. The four
roles currently missing a matching historical room are GatePier, MerchantHall,
StoneMarket and Votives; author and fit their intended interior or document
their justified non-enterable use before construction acceptance.

## Mandatory story cases

- **House Ulvarys counting house:** correspondence chest
  `LAYD6BD55A73FPLACE` and separate strongbox
  `LAY24F1288C8CPLACE`. One copy of each approved letter form, with three
  recorded disclosures (the exact letter-form count remains open); exactly
  400 gold in the strongbox once. The symbolic owner is House Ulvarys.
  The outer door opens by day and has an Expert night lock. The native
  contents/owner form and each container's actual lock/key and persistence
  must be resolved separately. Never reset the reward.
- **Cardruhn, Queen ship and Two Lanterns:** the stall's 2,000-gold reward
  applies to With Ervyn; With Dalvela changes the stall and bounty. The locked
  ship holds separate evidence/containers and the quest binding stone.
  Keep the Master door and Ervyn key handoff, safe-house identification,
  player bed and storage, and their quest enable changes.
- **Thorn's native law** requires the Owing work, wait, return and council
  system, mat and stolen-property chest; no foreign imprisonment or player
  inventory chest. **Fort Thornmoth's foreign law** requires a separate
  jail marker and release marker, two evidence chest duties (STOL/PLCN),
  cell access and passage. The fort's guest bunk remains separate from its
  resident barracks. The locked contraband store has its own confiscated
  goods mission and currently has unknown exact item counts. The fort jail
  covers the two named outposts as well as the fort.
- The six promised saltrice harvests each need an individually reachable
  functioning FLOR. Saint Roris needs the specified cure and 8-hour resistance
  effect. Smith, crafting, food, boat and service records must reconcile their
  linked actor schedules, interactions, ownership and access.

## Use and acceptance

1. Read the reference's `evidence`, `known`, `target`, `quantityScope`,
   authority owner, `requiredCommonFields` and the corresponding
   `requiredByUse` contract. Resolve open quantities and room choices against
   the current design. Reconfirm historical candidates when each room is
   fitted; record additional requirements for newly authored functions.
   Conduct review before changing story, lock or ownership details.
2. Reserve the actual measured fixture and its movement and actor envelopes
   in reusable room code. Keep static surrounds separate from the native
   reference. Apply the normal room geometry/clearance/route evidence process
   after dressing. For each fixed surface, preserve source-atlas and fixture
   pose provenance; the two reading-counter records here are trial-only
   surfaces.
3. On the game integration machine, use the existing winning-record resolver,
   asset measurements and room layouts. Use the integration branch's
   `kit_bindings.py`, `kit_usable.py` and the room surface/loose-item
   workflow alongside [ITEMS](../ITEMS.md), [USABLE](../USABLE.md) and
   [CONTAINERS](../CONTAINERS.md). An authority donor hint never selects a
   winning form by itself. A generic historical till or sample reserve needs
   actual native intent before it becomes an interactive reference. Create
   stable native placed references using the existing writer; avoid extra
   staging or duplicate statics. Confirm exact current room/atlas and
   winning-record and mesh digests. The game-side checks use the actual
   catalogue/records and reject stale or unresolved identities.
4. Use the relevant physical and game-side audit receipts to record the
   completed native binding in the final delivery records. Verify real
   plugin readback and collision, working animation, interaction, player/NPC
   use and route. For containers, test actual moving clearance, all contents
   and counts, owner and theft response, locks/keys, linked state, persistence,
   close/reopen, save/reload and a reset. For doors, verify the native pair,
   origin/return direction and lock state; for craft, the real menu and one
   actual recipe or operation. Runtime evidence stays separate from offline
   fit.

The baseline validator deliberately refuses any invented binding or asserted
runtime result. Extend the schema deliberately when final bound receipts
are available, link them to this register, and retain the authority trail.

## Checks

Run from the city workshop root:

```sh
python cities/thorn/integration/check.py
python cities/thorn/integration/test_inventory.py
# Optional but recommended: compare against the game checkout's actual rows.
python cities/thorn/integration/check.py --game /path/to/skyrim-argonia
```

The evidence run compared the 27 exact source service rows and their line
numbers against the fetched game-main blob
`77feccdd3264b755eb1437a73e0a2dd5d115ca9c`. Local `git hash-object` matched
the remote blob SHA. The three test methods pass, including 20 invalid
register mutations and a changed source-service refusal. The validator
checks current local authority, portal role and member coverage, historical
room data, real trial support provenance, service assignments and critical
story/law invariants. It cannot certify final room fit or game runtime.
