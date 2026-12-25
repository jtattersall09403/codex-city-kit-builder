# Canal25 · household writing bay · 21 December 2026

[Actual game-profile mesh](game/Bay-0.jpg) · [grey](game/Bay-0-grey.jpg) · [forced mid](game/Bay-1.jpg) · [generated study](study.png) · [native measurements](../checks/workbay/) · [wall furnishing proposals](../../wall-use-20261221/)

This L1-01 experiment tests the standing counter, maintained wall washes, opening stock and shelf at the east return of a Dres canal house. Rebuild the [surveyed section](../stone-20261221/canal-fit.md) from the WestRim edge, shifted 650 mm along it and 2.25 m back. Keep the street door, two street windows and two west lights. Close the three curtain bays and two east bays. Fit a 1.24 m counter below the blind field without touching the lip or losing the four existing reserves. This is an isolated test with a simplified exterior wall band. It does not resolve the stair, returns, roof or full building.

## What the cameras showed

The [prompt](prompt.txt) and [reference hashes](study.sha256) include the approved overview, merchant street and actual control and counter. I examined A1–D3 in both grey and textured pairs at original pixels. The two matches files record the feature and correction in every cell. Recreate the inspected triptychs from the workshop root with the staged site:

```
python cities/thorn/research/Physical/dres-section/compare.py bay-20261221 /tmp/bay-review
python cities/thorn/research/Physical/dres-section/bay-20261221/verify_views.py
```

Check pairs.sha256 inside the new directory. The game and source lenses preserve the same counter silhouette and jamb spacing at both distances. Mid loses the bronze contrast in the right jamb and some wedge joints. Both cuts show the arch entering the rib. The upper straight bar spoils the curve. The umber field converts to smoked inside and reads burgundy. The [standing view](game/Desk-0.jpg) shows a flat clear top and enough separation to distinguish it from the ledge. Hand reach remains untested. [Control](game/Control-0.jpg) retains a dark central door and reveals overly white paving patches. The [reverse](game/North-0.jpg) confirms the continuous curtain face and exposes the repeating darker base streaks and thin seams. Keep the open walls available for a room-specific scheme.

The first launch saw the copied clearance receipt before the trial had finished. The two-reference renders in empty match the original shell buffer and serve only as a control. Wait for the new index, then check placement count, mesh digest, camera and both output hashes. All five game camera pairs show three references. The two 2048 washes use their own deterministic streams. The remaining maps are 512 diagnostics. Old brick loss remains available for a deliberately neglected room. The opaque diagnostic lens cannot judge transmitted light, final DDS response or runtime switches.

## Replay and decision

From work/Thorn run the following with an unused pair of directories per profile. Repeat with KIT_PROFILE=source exported. The room receipts in each profile describe the shell before adding the separate counter. The proof folder records the game trial.

```
python src/dres_workbay.py /tmp/bay-shell
python src/fixed_counter_trial.py --canal25 /tmp/bay-shell/rooms ../../kits/materials /tmp/bay-stock
PYTHONPATH=src:$PYTHONPATH python ../../cities/thorn/research/Physical/dres-section/bay-20261221/independent.py /tmp/bay-shell/rooms /tmp/bay-stock
```

Use src/thorn_lens.py on the augmented HomeThorn_Canal25/atlas with views.json, width 960, AO 6 and both grey and finish. The JSON beside each render records renderer, material, camera and geometry provenance. The [NIF readback](../checks/workbay/) finds clear occupied paths, a level counter and a serious exterior mismatch across roughly a third of pane rays. The light axes currently hit oak. Native activation, owner, shadow, world integration and runtime remain open. Regression checks passed for four WestRim cases, six legacy rooms, two wash and three gilt cases. The isolated regression bake keeps buried faces. Use the stripped NIF counts for budgets.

Next lower the key and arch entirely below the rib, try three loops on a wall-mounted tally mat, and align both pane masks. Require positive attachment bearing, clear ledge, unchanged counter approaches, no unexplained pane disagreements and a new native crop review. No score.
