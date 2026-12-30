# Wild Deep: work log

- **Where caves come from.** Skyrim-style cave tiles would make every place alike. The kit carves rock as a solid (`kits/core/lite/hollow.py`, the method of Highwater's cavern, made general) and any end can be cut to a ring that every piece of that width shares. So a place may be carved whole, or put together from pieces, or both. Reason: 50 places ask for a cave and each must have a shape of its own.
- **Renderer.** `bpy` 4.3 is not offered for this machine's Python (3.13). 5.1.2 is used; `lite/show.py` runs on it unchanged.
- **Four scenes, all for review.** One for each people that has no kit (Mine-Burners, Spray-Folk, Sarpa) and one with no people. They cover the parts in `requirements.md`.
- **Where the studies differ.** `sinkhole.jpg` puts shell roofs and feathered poles in one hole. The table says the Spray-Folk live on a sea cliff by a fall and the Sarpa on tall rock, so they have a scene each.
- **Furniture in caves.** Solids there are read from the drawn ground round each spot (`write.drawn_floor`): the game's own convex solids stand up to 16 cm proud of a rough floor and would refuse every piece.
- **The lime gallery is a room of its own**, because the explorer gives a room one level of water.
- **Handed over at about 13:55 on 30 December**, by the lead's order in `orders.md`: the README on main now asks for a Fal study of every scene and room, and this session has no Fal tools. Not merged into main, and not finished.
