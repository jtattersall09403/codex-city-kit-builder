# Tsonac · the rooms, built

A room behind every door of Tsonac a player can open, made by one short chain with no bake step.

1. `paint.py OUT` paints the sheets by the shared recipes, with Tsonac's own settings.
2. `kit.py` makes the room kit on a 64 unit grid: walls, floors, ceilings, stairs, frames and fixed fittings.
3. `rooms.py` lays a plan of those pieces inside each building's footprint, storeys, doors and windows.
4. `furnish.py [Room]` places furniture by what it stands by, checks it and draws the plan.
5. `run.py look Room/view` renders a room from a standing eye. `run.py prove` walks it and tests the shell.
6. `export.py` writes the Skyrim SE files and the records in `draft/rooms`. `intake.py` reads them with the mod's own intake.

[STATUS.md](STATUS.md) says what is built and what remains. [BUDGET.md](BUDGET.md), written by `budget.py`, gives the cost of every room.

The three levels remain (material, kit, room), but a change is judged in a whole room, never on a bench alone.
