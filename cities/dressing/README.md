# The dressing kit

Narrow furniture, fixed sets, trade shelves and street pieces for Black Marsh, each in four makes: Argonian, marsh Imperial, Dunmer, and poor and patched. What a player can take is never here: it is laid on these pieces by a `goods` row.

- `draft/pieces.json` is the list to furnish from: each piece's word, make, size, the way it faces, where a person stands, its flat places with the room over them, and the rooms that want it.
- `draft/pictures/pieces/` has one picture of each shape in its four makes. `draft/pictures/` has seven rooms and two street corners filled with them.
- `draft/handover.md` says what is handed over, how to check it and what is still short of finished.
- `progress/WORKLOG.md` says how far each piece has come.
- `pieces/` has the shapes. `make.py` has the four makes: a shape asks for a post, a shelf or a joint, and the make builds it as its people would. `paint.py` draws the one sheet each make wears.
- `props.py` has stand-ins for held things. They are for the pictures only and are never exported.

```
python cities/dressing/count.py            # triangles and true sizes, and what stands wrong
python cities/dressing/look.py OUT.jpg "night table" --person      # a quick look at a piece; needs Blender's bpy
python cities/dressing/lineup.py "night table"      # its picture for the hand-over
python cities/dressing/rooms.py tavern     # a filled room, and its room.json
NIFLY=... python cities/dressing/build.py  # the game files, bases.json and pieces.json, about ten seconds
```
