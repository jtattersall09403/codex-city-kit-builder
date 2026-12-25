# Finish placing items in Thorn

**Current integration register:** [service and fixture obligations](integration/README.md), [native validation contract and tests](https://github.com/jtattersall09403/skyrim-argonia/blob/9218c7124a0d0a8172a1e8f0b17beaf00940c833/docs/design/kit-native-usable.md). These resolve requirements and refusal semantics; actual game forms, animation, plugin and engine verification remain open.

Run from the **skyrim-argonia** checkout in the game Python environment. Use the checked-out city builder on `codex/thorn` as KIT. The kit checkout supplies the command. The game checkout supplies the actual catalogue, local meshes, room registration, current studio session and solver. No game files need copying between repositories.

~~~sh
KIT="$HOME/codex-city-kit-builder"
python "$KIT/tools/finish_items.py" thorn --bindings "$HOME/.argonia/thorn-bindings.json"
~~~

**Current scope is two containers in HomeThorn_Ulvarys.** [Authored request](items.json) · [Trial](fit_trial/) · [Working container audit](CONTAINERS.md) · [Usable objects](USABLE.md) · [Ownership](authority/). The command stages proposed edits. Read the scope in the receipt before reporting coverage. Neither the old shells nor a proxy fit authorises installation in the revised city.

## Prepare once on the asset machine

1. Use the project's normal catalogue build and kit intake. Stage the exact matching work folder, Python environment and registered rooms. Set `KIT` above to that checkout. Run `python -m tools.places furniture_kit build` if measured examples are useful. Keep the cache local. Refresh after load-order, model or source changes.
2. Run the command above with `--discover`. Read the printed directory's `choices.json`. Search words are for discovery. Review the winning record, text, mesh, forward side, interaction, dimensions, animation, use markers and collision against each authored need. For each asset copy **one selected choice object** under its alias into the local bindings JSON. Retain its `base` and `record` digest. The same approved alias can serve many placements. A stale winner requires reapproval. If the options are wrong, refine the request or provide a reviewed variant. Never fall back to a scenery lookalike.
3. With [game-side measurement](https://github.com/jtattersall09403/skyrim-argonia/commit/2589308339187aa43bcaa71a7ccac192957b0e7f) available, run the following from the game root. Choose a new output path when renewing the file. Inspect model bounds in metres, use markers and access directions. Keep both files local. The staging command repeats verification before solving. A change to the winning mesh bytes, placement triangles, catalogue record or markers stops the batch. Measuring a lid does not prove that it opens clear of a wall.

   ~~~sh
   python -m tools.places.kit_bindings selected.json --out "$HOME/.argonia/thorn-bindings.json"
   python -m tools.places.kit_bindings "$HOME/.argonia/thorn-bindings.json" --check
   ~~~

4. Preserve and check the correct native ownership, contents, keys and activation separately. A geometry binding chooses a base. For these two references the story inventory belongs on the actual authorised container records. Use the game's normal stock process. Do not grant both a default treasure roll and the specified reward.
5. When expanding the manifest, include all contents of a space in the same request. Keep each room's unique role and asset ID stable. The [inventory](fit_trial/requirements.json) lists historical requirements to reconcile against the new shells. Check every service separately. This file came from `python cities/thorn/fit_trial/inventory.py work/Thorn`. Keep Thornmoth under its own place identity. The exterior currently needs one common registered survey box in game units with a valid terrain transform. Split or corrected surveys need further support.

## Routine run

The command discovers candidates if no bindings file exists. With bindings it places items against the current scene, serially within the game's memory admission. It uses one named layout per space, evaluates the full batch and reports proposed edits in a new directory. A fresh run rereads real triangles. Solving time depends on the scene. Do the expensive solve before review. Never reuse a prior edit list after any room, session, catalogue, model or reservation change.

Only a complete geometric pass produces `review.json`. Inspect its space-specific `ops`, `bindings`, room drawing and solved report. Verify current session, record and model versions on the same machine. Copy each accepted space's `ops` array unchanged into its own local file. Follow the game's existing `look` workflow for that space, then check physical placement, stock and usage before committing. For the pilot, after verifying its sole space, run from the game root with RUN set to the printed directory.

~~~sh
python - "$RUN" <<'PY'
import json, pathlib, sys
d = pathlib.Path(sys.argv[1])
r = json.loads((d/'review.json').read_text())
assert r['place'] == 'thorn' and len(r['spaces']) == 1
s = r['spaces'][0]
assert s['space'] == 'HomeThorn_Ulvarys' and all(o['op']=='ref.add' for o in s['ops'])
from tools.places import layout
import hashlib
assert hashlib.sha256(json.dumps(layout.session_ops('thorn'),sort_keys=True,allow_nan=False).encode()).hexdigest() == r['session']
(d/'ulvarys-ops.json').write_text(json.dumps(s['ops']))
PY
# After checking that extraction succeeded and inspecting the result
python -m tools.places look thorn in HomeThorn_Ulvarys op "$RUN/ulvarys-ops.json"
~~~

An unchanged rerun produces no adds. A proposed removal stops the batch for review, including intentional moves. A failure can leave diagnostic drawings. Never apply partial strokes. Avoid concurrent editing while reviewing or applying. This staging tool does not provide an atomic game transaction.

## How to author the remaining items

Build fixed furnishings with the kit on both sides of each door. Reserve the full native object wherever the game must provide behaviour. Keep the original visible surface unique. For each remaining item give `id`, `asset`, `owner` (an explicit unresolved obligation where needed), `why`, exactly one layout relation and any post-placement `after` steps. Use `fills` for unique reserves, `at` for a neighbour, `on` for a supporter, or another supported relation. On a built-in surface specify `on: room`, a named `near` datum, local `d`, relative search `height` and expected absolute solver-frame `support_z_m`. Reject a hit on another board. Account for corners, holes, stability and physics after settling. Reserve standing and lid/door motion separately.

Use the appropriate signature and use pair. Examples include FURN/sleep or sit with the required number of `places`, FURN/craft with the exact `keyword`, CONT/open, ACTI/activate, FLOR/harvest and BOOK/take. A keyword alone cannot prove the menu. Do not use an invisible marker with this visible-mesh solver without a separate supported integration path.

## What the existing work gets right and what is missing

Reviewed [game main ba5dc3a](https://github.com/jtattersall09403/skyrim-argonia/tree/ba5dc3afb28ac248a4a1ccd096787cce285bf86b/tools/places). The catalogue keeps origin keys, winning plugins, record signatures, keywords, models and alternates. Keep it. The furniture cache measures how designers used pieces. Its 30 cm floor-sample threshold, upright filter, centre coverage, proximity and rounded sizes make it useful for ranking. They cannot establish support, correct shelf, permissions, true user side or whether a wall item hangs. Do not assemble every nearby prop automatically.

Current layout has a shell survey, coded failures, named sessions and triangle checks. Its fills test allows spare horizontal tolerance and can reorient the long side. Check exact facing, contact, access and vertical limits. A clear status alone leaves optional omissions possible. The normal edit writer can emit removals on a refused solve. This adapter blocks omitted items, ambiguous reserves, missing markers for seats and beds, wrong specified shelf, missing walk evidence, changed sessions, removals and unexpected IDs. It does not yet sign the mesh bytes, cache complete scene solutions, bind owners automatically or validate marker sweeps. For faster production, cache support patches and marker data by effective mesh and record digest. Invalidate dependent groups on scene changes. Prove any fast path by matching a cold solve.

## Measured fixtures in a shared room solve · 21 December 2026

The authorised integration branch now contains the [multi-fixture adapter and proof](https://github.com/jtattersall09403/skyrim-argonia/commit/08e41e8d6de9e3b7e5e3fb23394c0bf74ac54cca).
Use the integration guide `docs/design/kit-surfaces.md` there. An authored
support carries its verified local polygon, normal and height, a fixed
fixture identity and its registered transform. One room may nominate
several fixtures, including repeated stock. Distinct stock within the same
atlas must identify the `piece` in each readback. The adapter resolves the
measured asset geometry against all supports in one room context, stages
one batch, refuses changed/moved or overlapping surfaces, and rejects
partial or ambiguous staging. Sixteen focused tests passed. The actual
layout kernel placed four synthetic books on two decoded counter models
with all three walk stations reached; a deliberate overlap refused the
batch. Earlier Riana and Ulvarys geometric receipts replayed successfully.
Actual native items, free-floor mixes, runtime physics settling, and
Ulvarys full-room plan drawing memory use remain to be verified.

## Exact independent shelf boards · 21 December 2026

The [game-side adapter update](https://github.com/jtattersall09403/skyrim-argonia/commit/f068089da2c99fcd1776626cef20f05d1c55f7cd) selects each verified board using its actual support height and identity. The city handoff now preserves the exact `support_z_m` field. The [two measured wide/narrow fixtures](research/Physical/L1-01/Indoor/DresLedgerShelf/README.md) provide actual near/mid and collision surfaces. All six boards passed identity, readback and bearing checks. One full Riana room solve placed three synthetic forms, with zero overlaps and nine stations reached. Ulvarys has direct support proof and separate 15-station room evidence. Native record resolution and runtime remain outstanding.
