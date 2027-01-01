# What the explorer draws flatter than our renderer

For the agent who owns `viewer/explorer`. Found by reading the code on 1 January 2027; each line says where, what it does to a surface, and what would cure it. What a drawing has confirmed is said so.

1. **Every sheet of 2048 is halved, whatever room is left.** `viewer/explorer/pack.py`, `sheets`: the first step of the ladder is already `(1024, 84)`, and `dds` halves until it fits. Stone, plaster, root, soil and `soft` sheets are painted at 2048 for a wall or a bed seen from arm's length, and lose half their yarns, bark and grain. Cure: begin the ladder at `(2048, 84)` for sheets that a room or a near wall wears, and go down by sheet and not for all at once.
2. **Loose ends and fringes thin away with distance.** `viewer/explorer/explorer.js`, `materials`: cut-outs are drawn with `alphaTest = .5` over mipmaps the browser makes, which average the alpha, so a fringe of thin straws falls under .5 a few metres off and the lip of a roof goes straight. The game's own files do not have this fault: `kits/core/lite/dds.py` keeps the covered share of each smaller picture. Cure: sharpen the alpha by its own slope before the test, `a = (a-.5)/max(fwidth(a), .0001)+.5`, or send the smaller pictures of the `.dds` and not make new ones.

**Later the same day.** Both are cured on main (4355250e): sheets at their painted size, and cut-outs kept at a distance.

3. **The game's own sacks, pallets, blankets and chests are drawn by stand-ins**, and some of what he calls basic sacking and bedding is these: in stilt-reed every `tied sack` and `sleeping pallet` is a `goods.py` or `props.py` shape. Where the library of outside models (the same commit) is not on the page, a better stand-in at the piece's own measure is one call: `lite/drape.py` `sack`, `laid`, `cushion` and `bed`, over one sheet of `sheets/weave.py`.
