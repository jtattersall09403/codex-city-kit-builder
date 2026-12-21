# Thorn L1-01 · fixed reading/ledger counter trials · 21 December 2026

Physical stock iteration; **no new subject grade**. Static writing surfaces for a fixed
standing desk in the Conclave of Riana, with a rotated, narrower member of
the same family in the Ulvarys upper room as an alternate context test.
The full interior, final city placement, furnishing and game activation remain open.

## Authority and fixed-only contract

The current game main was checked at `ba5dc3afb28ac248a4a1ccd096787cce285bf86b`;
`codex/thorn-integration` contains the existing native handoff validation work.
Regional needs, local dossiers, ownership and the workshop's ITEMS/USABLE/CONTAINERS
records were consulted. The tested Riana room programme already calls for the
reading desk, using a 1.56 × 1.1 × 1.53 m object reserve. A small alternative
counter in the upper Ulvarys room is solely a repeat test. It fulfils no new
gameplay requirement. All existing letter chest, strongbox, sum, lock, key,
ownership, patrol and hiding requirements retain their original room records.
No new container, FURN, storage inventory, actor action or quest is asserted.
The visible furniture is a native STAT candidate with unknown actual form.
The measured user poses, planar polygons and unresolved bindings in
[handoff.json](handoff.json) are room-local future loose-item placement inputs.
Existing role reader target remains; the new counter edge station is additional.
The exact actor-facing direction is carried explicitly as a room XYZ vector.
Native reference and owner form remain unresolved; existing native objects
and runtime checks are still required.

## Generation, correction and inspection

[Fresh study](study.jpg), [exact prompt](study.txt), [input hashes](study-inputs.sha256)
and input images preserve the actual prior room and approved design influence.
The study is generated concept development and has no dimensional authority
over the measured room. Its wider photographed desk is not a reason to alter
the approved desk reserve. [Final same-lens actual](Reading-0.jpg),
[grey](Reading-0-grey.jpg), [forced mid](Reading-1.jpg), [mid grey](Reading-1-grey.jpg);
[front held-back view](Writing-0.jpg) and [grey](Writing-0-grey.jpg);
[alternate loft use](Ledger-0.jpg) and [grey](Ledger-0-grey.jpg).

First trial rejected near support height, approximately 3.11 mm deviation
against 1.5 mm threshold: ordinary relief displacement changed the contact
top. A scoped normal guide pinned just the claimed support faces and
the actual tapered inlay face planes. Second trial rejected the actor
reserve because its name did not express access. Correct classification
retained the full capsule and did not waive mesh checking.
Third trial passed the geometric tests but the [render](rejected-apron.jpg)
showed an overly broad dark apron covering the cap glaze, a heavy rear tie
and pale support. The fourth version uses freestone, a short stepped
central apron, a high rear tie and shallower edge trim, leaving the cap
inset exposed. The original paired images were opened side-by-side.
All 12 correspondence cells in both near passes were physically inspected.

Inspection finds the actual desk silhouette compact for the measured reserve,
with seated supports, an uninterrupted working surface and open floor
and span for the standing user. Both repeats use the carved local language.
The close study has deeper stepped motifs, finer raised bronze/jade borders,
more visible inset side cap, warmer worn oak, a richer quality of bevel
lighting and better local staining. Actual motifs are still comparatively
flat and intermittently obscured. The broad top/moulding assembly reads too
heavy and the center apron less prominent than the study. Fine inherited
window motifs lose bronze at mid, lattice bars disappear as expected from
the existing mid window proxy; actual desk retains the major outline,
support feet, top and geometric inlay in the forced mid. The front and
alternate views prove the open span and floor contact, not the presence of
native interactive items. Existing room weathering remains rougher, and
local wet/dirty accumulated wear remains to develop.

## Measured proof

[Room paths](roomcheck.json): 9 Riana and 15 Ulvarys stations all passed on
the real collision and rendered streams, including the original routes and
new user-access stations. [Occupied check](occupied.json) is the existing
room method with the original reservations retained. The new fixed desk has
actual visible and collision triangles; only the existing occupied object
reserve for the installed Riana desk is transferred to the fulfilled record.
Remaining object reservations were checked separately. Source atlas and
visible bytes are frozen by hashes in the room render/readback receipts.

Each top: 165 rays per near, mid and collision stream, measured height
.990 m above the seated origin. Riana measured 0 m deviation, Ulvarys
maximum deviation about 0.00000024 m. Ground sampling: 84 feet rays per
stream; highest conservative possible foot gap is 2.19 mm (Riana collision).
Free vertical overhead height above top at sampled points is at least
2.10 m Riana / 2.11 m Ulvarys. [Native SSE readback](stock-readback.json)
of the exact trial render groups: Riana 9,202/708 near/mid triangles,
Ulvarys 7,783/700; seven shapes each using common material pairs, 264
collision triangles on the near mesh. NIF top is independently checked.
Mid exports omit collision as usual. No packed city performance or runtime
SSE verification is claimed. Near stock counts deserve reduction of interior
tessellation, with preserved contact and geometric features.

## Reproduction

Run with the workshop's prepared imports, baseline Riana and Ulvarys room
atlases containing the previous visual reveal stock, material directory and
Recast available. The paths below assume new empty scratch targets.

```sh
PYTHONPATH="$SITE/src" RECAST="$RECAST" python \
  "$REPO/cities/thorn/workshop/construction/fixed_counter_trial.py" \
  "$BASELINE/Review/room-trial" "$SITE/materials" "$TRIAL"
PYTHONPATH="$SITE/src:$GAME" python "$REPO/cities/thorn/workshop/construction/check_fixed_sse.py" \
  "$TRIAL" "$NIF_OUTPUT" "$NIF_WRITER" "$REPO/tools/sse_readback.py" "$RECEIPT"
```

Use `PYTHONPATH="$SITE/src"` and `thorn_lens.py --atlas "$TRIAL/HomeThorn_Riana/atlas"
--views "$EVIDENCE/views.json" --materials "$SITE/materials" --view Reading
--width 1440 --ao 5 --level 0 --output "$STILLS"`, once with `--grey`, and
both with `--level 1`. For Writing change view only. Ledger uses
`HomeThorn_Ulvarys/atlas`. Recreate complete native crop archives using the
same `corner_matches.pairs` helper as in the prior interior reveal trial
with the archived study, matches and camera receipts. All 24 were opened.
Archive manifest and source/crop hashes record exact checked comparison.
Source code and inputs must be carried by the parent integration.

## Next experiment

Create a physical study constrained to this measured desk and reproduce the
fine raised border, side-cap inset and genuinely carved bevel of the metal
motif against the real slope. Preserve planar support faces, current envelope
and all access stations. Reduce freestone tessellation without destroying
near geometry; target no growth above current seven shapes, ≤ 5,000 near
triangles, same middle silhouette and support delta ≤ 1.5 mm. Re-audit and
visually inspect both counters at matching lenses and through a real
distance transition. Once final district room plan is built, refit and
validate stock on actual interiors. Reuse the support-frame handoff for the
native books and ink only after asset survey and game-side placement check.
