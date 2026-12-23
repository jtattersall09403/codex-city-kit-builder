# Tsonac · the rooms, built

A room behind every door of Tsonac a player can open, made by one short chain with no bake step.

1. `materials` makes the shared tiling and trim sheets.
2. `pieces` makes the room kit on a 64 unit half grid: walls, floors, ceilings, stairs, frames and fixed fittings.
3. `rooms` fits a plan of those pieces inside each building's footprint, storeys, doors and window walls.
4. `look` renders a room from a standing eye. `check` measures cost, walks the floor and tests the shell. `export` writes the Skyrim SE files.

The three levels remain (material, kit, room), but a change is judged in a whole room, never on a bench alone.
