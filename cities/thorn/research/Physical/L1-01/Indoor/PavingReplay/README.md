# Interior paving replay and freshness guard — 21 December 2026

Scope: earlier provisional Riana and Ulvarys room geometry. No current district placements, no engine verification, no grade.

The actual Ulvarys shelf study near image had brown paving and the matching forced-mid image had gray paving. The renderer was faithful: the shelf trial copied the earlier room atlas from the prepared Thorn site's atlas/rooms, whose cut 1 had none of the fired/smoked clay floor. The source generator had already fixed this problem in the [Dres reveals trial](../DresReveals/README.md): Cell.stable_paving_mid opts Dres cells into keyed per-tile low-frequency paving in homestead.paving. Avoid a new stock variant or unnecessary rewrite.

We replayed current source with the existing earlier plan and prepared site material index, building only Riana and Ulvarys into an isolated root with read-only inputs. The six SHA-256 values of the two room atlas files and descriptions exactly match their earlier reviewed DresReveals/measurements-assertions.json records. Near, mid, non-floor geometry, and materials are thus exact source replays. These are the repaired room bases; their old-layout status still applies.

| Room and source | Near clay-family floor hits | Mid clay-family hits | Exact same near/mid material at near tile probes | Near clay hits on gray foundation in mid |
|---|---:|---:|---:|---:|
| Ulvarys stale shelf trial | 3664 | 0 | 0 |3521|
| Ulvarys current source |3661|3722|3661|0|
| Riana current source |2264|2295|2264|0|

Four actual triangle samples per 400mm tile, 3840 Ulvarys and 2304 Riana probes; in each current room every near-fired/smoked sample retains exact mid material. Some mid probes that hit non-floor near details now reach floor. Direct barycentric UV comparison at equivalent hit positions modulo repeats shows maximum tile UV phase error 0.000758 Ulvarys and 0.000568 Riana. Maximum surface elevation difference among same-material probes 0.381 and 0.325 mm. Independent room walking and occupied tests pass both rooms: Ulvarys 14 stations, 11 reserve volumes, Riana 8 stations, 6 reserve volumes, no collision or render issues. See [readback](receipt.json), [walk](walk-index.json), [occupied](occupied.json).

## Prevent repeated stale proofs

The shelf integration should explicitly accept a source room root from the current generator run. Before importing a stored Dres room base, call the scoped actual material, height and UV gate (paving_freshness.audit(ROOMS / host)); require its clear field. The gate refuses any near tile replaced with gray foundation in mid, material mismatch, height error ≥4mm, or UV phase mismatch ≥0.004 repeats at sampled equivalent tile surfaces. It records exact room + atlas hashes and reports material counts. Independently check non-floor features, ownership, bindings and visual quality. A current revision can change corresponding room architectural geometry and coordinates; rerun placement/collision/path tests after any such change. The old shelf render and placement evidence remain provisional, and the current room base requires matching stills and shelf-placement rerun before a new visual judgement.

## Replay commands

From the workshop root, with the Thorn site and existing Recast dependencies prepared:

    export PYTHONPATH="$PWD/kits/thornmarsh:$PWD/kits/blackwood:$PWD/kits/core:$PWD/kits/materials:$PWD/cities/thorn/workshop/construction:$PWD/work/Thorn/src:$PWD/review"
    export KIT_PROFILE=game OPENBLAS_NUM_THREADS=1
    export SOIL_PLAN="$PWD/cities/thorn/soil.json"
    export RECAST=/tmp/thorn-recast
    python cities/thorn/workshop/construction/rebuild_paving_rooms.py --site work/Thorn --out /tmp/current-dres-room-source --archive cities/thorn/research/Physical/L1-01/Indoor/DresReveals/measurements-assertions.json
    python cities/thorn/workshop/construction/paving_freshness.py /tmp/current-dres-room-source/Review/room-trial/HomeThorn_Ulvarys /tmp/current-dres-room-source/Review/room-trial/HomeThorn_Riana --out /tmp/current-paving-proof.json --require-clear

Actual current-source room outputs occupy about 38MB and need not be archived because they can be exactly reconstructed. No fresh render in this diagnostic pass: source measurement and existing repaired reference identify the observed color regression; matching actual shelf images still need rendering on the current source bases.
