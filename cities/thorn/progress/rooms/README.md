# One sheet for each interior

`python interior/pictures.py [cells]` draws them: every room once, the largest in the large picture, from where the most of its furniture is seen.

* The rooms, their fittings and Thorn's own furniture are drawn as they are exported.
* Everything a player can take (jars, bottles, bowls, food, books, tools), the hanging lanterns, candles, racks of arms and armour stands is a **stand-in** at its measured size, where `rooms/loose` and `rooms/furnish` lay the game's own.
* A held piece that would only be a block (some doors of the game, beds of a mod) is left out, so such a place is barer here than in the game.
* A dark room is brought up to where its things can be told apart. The game has its own light.

The readers' words are in `draft/seen.json`.
