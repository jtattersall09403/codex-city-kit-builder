# Parallel lanes

Tools for several agents improving one city at once. The method is in [guide-delivery](../../skills/authoring/guide-delivery.md), "Run parallel lanes".

| File | Use |
| --- | --- |
| `heavy` | Memory gate: `tools/lanes/heavy <GB> <command...>` queues a heavy job first come, first served until the declared peak fits the shared budget and enough memory is free. `HEAVY_SLOTS` names the shared slot folder; its `budget` file holds the budget in GB. |
| `mount_lane.sh` | `tools/lanes/mount_lane.sh <checkout> <lane>` mounts a copy-on-write view of one frozen base build at `<checkout>/work/<City>`, so each lane rebuilds only what it changes. `CITY`, `BASE`, `OVERLAYS`, `MAIN` and `PROJECT` override the defaults. Needs root. |
| `lane_record.py` | `python tools/lanes/lane_record.py ROW review.json [--work work/<City>] [--site cities/<site>]` records one row's stage review from a lane: evidence by digest, input hashes, the authored and published tracker. |
| `last_notes.py` | `python tools/lanes/last_notes.py <transcript.jsonl> [n]` prints the last notes and instructions of a stopped lane agent, for a takeover. |
| `RESTART.md` | The note to hand an agent that takes over a stopped lane. |

The defaults are the paths of the Gideon workspace that produced these tools: lanes under `/home/user/lanes/<lane>`, the integration checkout at `/home/user/codex-city-kit-builder`.
