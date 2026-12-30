# Using canopy

What stands, hangs and crosses in the crowns of trees. It takes its trunks from root-and-sap (`trunk.Trunk`) and its sheets from `rootkit`.

| Piece | Call | You say |
|---|---|---|
| Boughs, leaves, moss, ivy | `crown.boughs`, `crown.leaves(kind="flat" or "hang")`, `crown.moss`, `crown.beards`, `crown.climb`, `crown.mossed`, `crown.vines` | each limb as (angle, height, length, rise) |
| Ring deck, straight deck, rope bridge, stair round a trunk, notched log, prop | `decks.ring`, `decks.span`, `decks.bridge(cut=)`, `decks.winder(kind="plank", "root" or "shelf")`, `decks.notched`, `decks.prop` | heights, which eighths, where a rail is left open |
| Hung room | `b = hung.Basket(r, h, long, hides=, wick=)`; `b.outside(rope=)`, `b.inside()` | how large, how long, which panels are hide, the colour of its withies: one family's brown, another's green |
| The same on the ground | `b.outside(rope=None)` inside `roots.cage` | |
| Stick nest | `hung.nest(r)` | how wide |
| Woven lodge, fence, grave-stake | `lodge.Lodge(w, l, h)`, `lodge.screen`, `lodge.stake(h)` | its size; its door is in the south side |
| Lamp of hide | `lamp.lamp(r, h)` | its flame is .62 m under its hook; write `light_at` under the lamp, or its own body throws a disc of shade |

**How they join.** A deck, a stair and a bridge all end level at a height you give; `rim` in `cities/show-root-canopy/village.py` shows the line from one to the next. A hung room's plank reaches one metre out from its mouth. A room and its outside are one `Basket` with the same arguments, so the hides that glow outside are the ones that light it.

**Six outlines they make.** Four rooms in a leaning stack in one willow (Basket Willow). Five shaggy nests at five heights over the sea (Yuva-Goli). Six decks on six bare trunks with a long one between them (Ka-Asei). A broad flat crown on three trunks at a cliff (Cypress Edge). A nest as wide as a barn on three dead trees (Hackwing Nest). Round houses in file on stilt roots (Oju: `roots.stilts` under a `Basket`).

**Who may borrow what.** Bridges and lamps: Fort Silvermoth, Palmwine House. The lodge, the zigzag screen (`hang.zigzag`), stooks and stakes: any camp of Sedge-Wardens. The nest and its trunks: the Roost of the Sarpa.

**Left to the place.** The planter's house, boat-houses (wreck-timber), living bamboo, the wasps' comb.
