# Brief: the pieces every place needs, made once

Branch `build/shared-pieces`, from `main`. One session, one evening. Read `AGENTS.md` and `docs/light-kit.md` first.

The coverings are there already: `lite/cover.py` has mats, reed walls, thatch, shingles, wattle, boards and moss
([solved materials](../solved-materials.md)). Build on those calls, add to them what an argument below asks for, and give each
function you make a row in `kits/core/solved.json`, so that the check keeps the next place from making it again.

Seven small jobs of modelling have been written again by place after place. Take the best one of each, move it into
`kits/core/lite/wares.py` (small things) and `kits/core/lite/works.py` (built things) as one function with its measures and its
sheet as arguments, and prove that each place could call it. **Finished places are not changed**: Tsonac, Thorn, the fort,
Highwater, Ysan, Teel-Fen and Gideon stand as handed over. It is for Coldbrine, Marshgate and every place after them.

| Function | Start from (branch: file) | It must also do |
|---|---|---|
| `cloth(outline, sag, hem)` and `mat(...)` | `build/thorn-exterior`: `cities/thorn/build/props.py`; `build/highwater`: `cities/highwater/stock.py` | swag, fringe, rolled hem and loose reed ends by an argument; dyed cloth or woven reed by its sheet |
| `canopy(w, l, posts)`: cloth on four posts | the `cloth` above; `build/tsonac-exterior`: `cities/tsonac/exterior/ts_yard.py` | posts of pole, sawn timber or bamboo; a counter is its place's own |
| `screen(w, h)`: canes or weave between poles | `build/fort-thornmoth`: `cities/fort-thornmoth/build/carpentry.py`, `fittings.py` | light through it; loose and broken canes by an argument |
| `lantern(...)`: a caged lamp on a rope, bracket or post | the four of Thorn, Tsonac, Ysan and Gideon | the flame is a row of `kits/core/lite/fire.py` |
| `basket`, `jar`, `sack`, `crate`, `barrel`, `pile` | `build/thorn-exterior`: `cities/thorn/build/wares.py` | nothing that `kits/core/furnish/table.json` already lists as a held thing |
| `boat(l, b, d)` | Thorn's loft, `props.py`; the lapped planks of the fort's skiff, `river.py` | smooth or lapped by an argument |
| `jetty(line, w)`, `ladder(h)`, `stairs` | the fort's `river.py`; `build/tsonac-interior`: `cities/tsonac/interior/kit.py`; `build/thorn-interior`: `kits/core/lite/rooms.py` | the stair planner comes to `main` as it stands, with its headroom check |

Each is made at its finished quality the first time: the sheets are the library's, the wear and the edges are in the function.
Each stays inside the piece costs of `docs/cost.md`, and has a row in `kits/register.json` saying who may take it.

**Finished when:** one picture for each function with three variants side by side in two peoples' materials, read once by a
stranger with nothing broken; the tests pass; a row in `docs/light-kit.md` for each saying what to call. Then merge to `main`
yourself and say so on the pull request in two lines. 90 per cent, one reading, no second round.
