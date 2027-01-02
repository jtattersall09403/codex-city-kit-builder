# Floating villages: how to build with it

What a village floats on. The houses are [woven reed](../woven-reed/USE.md). The water is z = 0 and everything lies still.

```python
import afloat as A
isle = A.blob(12.2, 10.2, 18, seed=3)                                        # any outline will do, counter-clockwise
m = A.ground(P, isle, wells=[(5.6, -5.6)], horns=[1, 8, 14], age=.22)        # walked on at A.DECK, .62 m
```

| Piece | Call | Notes |
| --- | --- | --- |
| Island of cut reed | `ground` | 1.7 m deep, black below; `wells`, `horns` (edge swept up), `slips` (cut for a boat), `size` of each lay, `bound_edges=True` for cord along overlapping mats |
| Raft | `raft` | any size, trunks or `round=True`; floor `boards`, `reed`, `mat`; walked on at A.RAFT, .46 m; `hole` for a hatch |
| Cut ends and loose straw | `cut_end`, `tufts` | the reeds of a roll's end, one by one; bunches of straw that hang from an edge. Both are mesh, so they hold from afar |
| Well | `well`, `cap`, `round_floor` | 1.24 m across, the same outdoors and in a room's floor |
| Bridge, planks | `bridge`, `plank` | give the two heights they join; both lap over their ends |
| Garden | `bed`, `rows` | `rows` gives the plants for `plants.json`: `rice` or `fern` |
| Boats | `boat`, `pole_rest` | a reed boat at any age; plank boats and jetties are `works.boat`, `works.jetty` |
| Moorings, the underside | `moor`, `anchor`, `under`, `hung_net` | a stake with its line, a stone with its rope, jars and shellfish kept cool |

**Sizes that recur.** Round rafts 2.2, 5.8, 8.2, 12.4 and 14.4 m; islands about 12, 14 and 24 m. A round house wants a raft 3 to 4 m wider than itself, so that somebody can walk round it.

**Six outlines**: Uluo, five islands and arched bridges round a Hist's islet; Icalca, a ring of quill towers on round rafts with bells below; Xi-Inou, one lantern on one great raft; Xibcan, a cone of `paint.blade` on a deck; Yina, hooped cabins on square rafts among chimneys; Luntoc, one island with racks in a ring round a chimney.

**Joints with other lanes.** A stilt quay meets a raft with `plank`, a stone landing with `bridge` (`z0`, `z1`). A drowned house of another people stands on the bed below; ours is only the raft and its ropes.

**Furnishing.** `furnish.json` has the Three Waters and the Agaceph: halls, homes, shops, inns, libraries, workshops, yards, landings and what hangs under a town.

**Left for a place**: the carved oars of Lujei Ferry, the half houses of Hixinoag, Uluo's channel banks, the Hist (always the held tree) and its pool of sap.

**The water's edge.** `ground` and round rafts trail frayed reed and weed by themselves (`fray`). `pads` is a drift of lily leaves and duckweed, 14 triangles a leaf; a place that has the game's held lilies lays those as rows of the kind `lily` instead. In the show `Scene.frame` stands reed at both edges of a view and `Scene.far` puts tree islets in the distance: scenery for the pictures, never part of the kit.
