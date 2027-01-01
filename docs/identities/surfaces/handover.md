# Handover of the surfaces lane, paused 1 January 2027

Everything this lane made is on main (e63ddb91) and on `kits/id-surfaces` (draft pull request 36). Nothing is running and nothing is half done. The lane is **not at 95**. It makes no kit, so it has no export, no register row and no `USE.md`; [take.md](take.md) says how a kit takes each surface.

## Where the two trial rooms stand

The rooms were read in this lane's own copies of two kits, not in the kits themselves, so the readings are here and not in those kits' `studies.json`.

| Room | Whole | How sure | State it was read in |
|---|---|---|---|
| Weir house (stilt-reed) | 83 | Middle of eight fresh readings, 79 to 88 | `trial/stilt-reed.diff` |
| Hung house (root-canopy) | 89 and 86 | Two fresh readings | `trial/root-canopy.diff` |

The weir, the cellar and the village outside were drawn but not read again after 15:30Z. Three things differ between the saved weir house and the picture that was read: the withies are now the pair both readers preferred in the hung house, the mending net is cut a little coarser to stay under 6,000 triangles, and the patches have not been built again since they were put back to this state. Build and look before you trust them.

## What is left, worst first

Scores by surface are in the last table of [take.md](take.md).

1. **Mud (72 to 79).** Failed: a dark film; a cut-out sheet at any relief (`mire(clods=)` up to 2 cm), because its edge shows near the eye; a modelled body with its edge sunk in the boards, which reads as a hide laid down. Try: a sheet that fades. The library lays none and docs/cost.md says cards are tested, not blended, so first measure how Skyrim's own floors do it.
2. **Thatch from below (75 to 87).** `soffit(rolls=.8)` is the best so far. Failed: finer straw (`twig=.25`), stilt-reed's `combed` at its own settings in this room. Split the readers: courses stepping out 4 cm. Try: `combed` with stems half as broad and darker.
3. **Wicker near the eye (78 to 93).** `cover.osiers` as it stands. Failed: bunches of five rods; rods of 11 mm without a point between stakes, which look flat; rods of 13 mm with fewer stakes. Try: round rods for the nearest bay alone, four times the triangles; rod ends hidden behind the corner posts.
4. **Hearths (80 to 87).** Rougher stones changed nothing. Try: stones touching, a deep bed of ash and charred sticks.
5. **Pelts (86 to 92).** Try: a thicker roll at the rim, clumps across the back.
6. **Floor boards (87 to 93).** Failed: seams laid tight. Split: open seams with a narrow edge. Try: split ends, uneven heights, rings in a log table's end.
7. **Not tried:** puckered hide at the seams, bedding that folds over a bed's edge.

## How a round goes

Run from the root of the repository, in its Python 3.13 environment.

    git worktree add --detach work/scratch/t-stilt-reed 548cccc8       # root-canopy: 9e2940ef
    git -C work/scratch/t-stilt-reed apply ../../../docs/identities/surfaces/trial/stilt-reed.diff
    cp -r kits/core/. work/scratch/t-stilt-reed/kits/core/              # the library as it is now
    bash docs/identities/surfaces/trial/scenes/stilt-reed.sh after1     # about four minutes; pictures in work/scratch/trial/after1
    bash docs/identities/surfaces/trial/scenes/cut.sh r1 STUDY WeirHouse after1 before a b

Paint a changed sheet first: `python cities/show-stilt-reed/paint.py SrOsier`; for root-canopy delete its files in `work/root-canopy/maps`. Copying the whole library over an older kit has not been tried: this lane copied single files.

- **Try a shape small first.** `QUICK=6 python docs/identities/surfaces/trial/scenes/be.py` draws a bed and pelt in seconds (`wk2` wicker, `mt` mat, `sl` mud, `sf` ceiling, `hr` hearth). Run `scenes/paint.py` once before them, half a minute: it paints the wood, fibre, cloth and stone they stand on. Pictures go to `work/scratch/scenes`.
- **Look at the picture yourself, at full size, before you pay for readers.**
- **Two fresh readers, labels swapped.** They differ by up to ten points on one picture, so only the gap within one reading counts. A change goes to main only when both prefer it.
- **Change form, not tone.** A change of colour is smaller than the gap between two readers.
- **One model over its limit stops every model being written,** and the old picture is drawn again without a word. Look in the log for "nothing is written".
