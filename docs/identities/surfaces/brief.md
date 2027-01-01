# The surfaces lane: why good materials look basic in the kits, cured once for all

You are Claude Opus 5.6 at medium effort, in a cloud session on this repository, with skyrim-argonia beside it to read only. Branch `kits/id-surfaces` from `origin/main`, with a draft pull request. Read [what the owner said](../owner-2027-01-01.md), [rulings](../rulings.md), [solved materials](../../solved-materials.md), [materials and methods](../../materials-and-methods.md), [every kit](../../kits.md) for the levels of sharing, and [the handover](../handover.md)'s "What holds the look back". Decide from the files and wait for nobody.

## What is known

The twelve kits already take most of their sheets from the library (`cities/show-<lane>/materials.json`: 18 of 21 in xanmeer, 18 of 19 in stilt-reed, 25 of 33 in red-clay), and the owner still finds thatch, sacking, wood, joinery, roots and plants basic and blocky. Stone he finds good. He remembers Gideon's balcony finials as joinery that was solved. So "use the library" is not the whole answer. Find out which of these it is, for each material, by looking and measuring:

1. the library's call is itself weaker than the best that a finished kit has (Gideon, Thorn, Tsonac, Fort Thornmoth, Coldbrine, Teel-Fen, Highwater, Ysan), which was never brought into it;
2. the call is good and the kits use it badly: too few strands, square ends, no wear, one flat tint, the wrong scale;
3. the kits lay plain boxes beside it, which no check sees;
4. the explorer (`viewer/explorer`) draws it flatter than our renderer: lost normal maps, lost cut-outs, sheets made too small. The explorer's code belongs to another agent: write what you find, with the file and line, in `docs/identities/surfaces/explorer.md` and push it the same hour.

## What you make

For each of **thatch, sacking, cloth and bedding, hides, boards and beams, turned and carved joinery (finials, balusters, brackets, pegs, mouldings), rope and lashing, roots, creepers and overgrowth, baskets and wicker, hearths with embers**:

- one sheet of pictures at the same scale and light: the best of every finished kit, the library's call, and what three of the new kits show in the explorer. A fresh reader who knows nothing ranks them;
- the best one made the library's call, with its colour, age, wear and make as arguments, so that fine wood can be dark bog oak in one kit and bleached driftwood in another;
- its row in `kits/core/solved.json` and the page made again;
- a check in `tools/solved.py check` that fails a kit for the fault you found (a plain box where a joint or a finial belongs, sacking without folds, thatch without loose ends), so that it cannot come back.

Then lay each cure into two kits' scenes, draw them, and have a fresh reader hold them against their studies, before and after, whole and in the twelve squares (`tools/closeup.py`), to 95 per cent. For each material, take as its bar the studies of any lane that show it best, and name them in `take.md`. Write how each lane takes it, in one short list: `docs/identities/surfaces/take.md`.

Costs stay at Skyrim's own by [cost](../../cost.md). Generate no picture and no sculpt.

## What you leave alone

The places already taken into the game (Gideon, Thorn, Tsonac, Ysan, Fort Thornmoth, Coldbrine and Marshgate, Teel-Fen, Highwater, Helstrom) stay exactly as they are: you read them and borrow from them. A cure in shared code comes in under a new call or a new argument whose default gives what it gave before, so that none of their models changes. The Velothi and Ayleid kits are built in Codex: list in `take.md` what they should take, and do not touch their branches.

## Order and bar

The materials that most kits wear come first: **thatch, boards and joinery, roots and overgrowth, sacking and cloth**. Send each to main by `tools/shared.py` the hour it works, never all at the end: nine kit sessions start as these arrive. The bar for each material: the fresh reader ranks the library's call first or level with the best, and both trial scenes have risen. Push hourly, run `python tools/spent.py surfaces`, and end with the comment `Finished: nothing owed`.
