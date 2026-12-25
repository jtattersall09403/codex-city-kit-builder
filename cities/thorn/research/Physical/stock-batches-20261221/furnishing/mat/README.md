# Closing the rear edges of the tally mat

21 December 2026 · L1-01 · Offline geometry experiment, ungraded

The second mat's Return view exposed 48 game pixels through one edge. Bay exposed 12 source pixels at the other. The rear textile had long unsplit edges beside four short cord segments. After relief those edges no longer coincided. The [third cut](third.py) carried every dye boundary through the rear fans. This cleared those two near cameras, but the [game Bay sweep](third/game-third-sweep.json) still found six reverse pixels on lozenge triangles 481 and 485. The positive edge protruded up to 1.520 mm in game and 1.539 mm in source. The upper fan pivot formed acute triangles at the lower colour changes. The independent material displacement passes corrected those vertices differently.

The [fourth cut](pinned.py) pivots both fans at their opposite lower corners and retains the exact plane of the hidden back across both materials. The [pivot-only control](pivot.py) also passed on the tested hosts. Registering the full back keeps the bearing explicit. No change to slopes of the visible weave, cord count, colour, fixtures, pedestal, wall or camera.

## Checks

- The [uncropped stock audit](preflight.json) checks directed triangle edges for a matching reverse edge, before burial. Third had 10 unmatched edges in game and 8 in source near. Fourth has zero at either detail or profile. The face cross product points into the same hemisphere as the averaged vertex normal on every triangle. Minimum area exceeds 12 mm². [Twenty additional host keys](stress.json) passed for both variants in game near.
- The [game](game-streams.json) and [source](source-streams.json) trials reconstructed only the mat at the real room transform. Every changed old material stream had to match the installed bytes exactly before substitution. Cord and lozenge were the only changes. Offsets were recomputed as the source near cut lost four triangles. The counter and shell geometry outside those streams, all sockets, hulls and placements were held constant. These are controlled substitutions, with a complete room rebuild and route, contact and installed NIF tests still due.
- [Game](game-pixels.json) and [source](source-pixels.json) verify the two return chains point for point at both cuts. Every former reverse pixel now hits a front surface. The [game sweep](game-sweep.json) and [source sweep](source-sweep.json) cover Bay, Tally and Return at 960 × 720, both cuts. All six near frames and both profiles' Bay and Tally mid frames contain zero back-facing hits. These are geometry checks using the lens rays. They do not recompute full colour frames.
- **Return mid retains one reported reverse pixel in each profile**, at zero-based (477, 370). Float32 Embree selects the rear of the thin cord. A separate float64 two-sided ray intersection against every triangle gives the front first at 1.65237022845 m, then the back at 1.65237029863 m. Their 0.0000702 mm separation is below the local float32 spacing of 0.0001192 mm. The sweep repeats the high-precision check only for reversed pixels. This is a numerical tie at a cord ridge, distinct from the open back. The strict raw zero-reversal target remains open.
- [Standalone near](standalone/0-False.jpg) and [mid](standalone/1-False.jpg), [grey near](standalone/0-True.jpg) and [grey mid](standalone/1-True.jpg) were inspected at native size. Both cuts retain the three cross stitches, paired colour bands and four chevrons. The mid weave still looks coarser and the two plaited rows each simplify to one cord. These use diagnostic colour and normal maps. No production mip or runtime result is implied.
- [Standalone NIF](standalone/native.json) verifies 2,090 near and 950 mid triangles, 131,890 and 64,762 bytes, five shapes each, zero positional error in game units and less than 0.000413 repeat UV error. Both [decoded rear seams](nif-edges.json) have four oppositely directed coincident segments at each cut. [Vertex groups](standalone/connections.json) number 19 near and 17 mid, joined by 32 and 29 intersecting pairs into one component in each cut. No separate collision or activation. The wall owns collision.

## Replay

Use this directory as P. Run from the workshop root with prepared site sources and pinned dependencies on PYTHONPATH, KIT_PROFILE=game, OPENBLAS_NUM_THREADS=1, absolute paths MAPS and NIF_WRITER. Check the archive with `python -B "$P/check.py"`. For a full replay use the original tally-20261221/control directory as CONTROL. Prepare third game and source trials in a disposable site using third.py as the staged dres_tally.py, following the parent tally room recipe. BASE is the common path prefix of these two directories ending in -game and -source. OUT must be new. Store scratch outputs outside the workshop.

~~~sh
python -B "$P/preflight.py" "$OUT-preflight.json"
python -B "$P/cycle.py" "$BASE" "$OUT" "$CONTROL" "$MAPS" "$NIF_WRITER" pinned
for mode in game source
do
    python -B "$P/sweep.py" "$BASE-$mode" "$P/views.json" "$OUT/$mode-third-sweep.json"
    python -B "$P/sweep.py" "$OUT/$mode" "$P/views.json" "$OUT/$mode-sweep.json"
done
~~~

The archived third reports document failures. The independent confirm.py CLI deliberately fails a strict zero-reversal assertion when the raw tie remains. The cycle calls its measurement function so that the numerical evidence survives. The full precision follow-up runs in sweep.py.
