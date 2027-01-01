# Fire: say where it burns, never model it

For every kit, outside and in. Owner of this page: the kits lane.

A hearth, a fire bowl, a forge or a lamp is your model. The flame in it is Skyrim's: a moving effect that no mesh of ours can match, already in every player's game. You write one row for each fire. Our intake reads the row and puts there the game's flame, its crackle and its light. Your previews draw a flame from the same row.

## How Skyrim does it

Measured in Skyrim's own files on 23 December 2026.

| Fire | The fixture | The flame | Its light |
| --- | --- | --- | --- |
| Fireplace, open hearth | stone only | a separate piece laid in it, with its own logs, coals and crackle | 7.3 m, flickering, the one that casts shadows in a home |
| Camp fire | stones, logs and flame in one piece | in the piece | 7.3 m |
| Brazier | iron or stone only | a separate piece, mostly at nine tenths of full size; at full size 0.94 m high over coals 1.09 m across | 3.7 m |
| Cooking ring | stones | the low flame, at six tenths | none of its own, or the hearth's |
| Forge | the forge | in the forge | 7.3 m |
| Candle, wall torch | wax or wood | hung on a named point inside the model | 3.7 m; a cluster of candles shares one |
| Lantern | glass and iron | a candle inside | 3.7 m indoors, 7.3 m for a street lamp |
| Chimney | the pot | a separate plume of smoke | none |

The flame piece brings its own sound. It has no collision, apart from the logs in a hearth's. It does not burn anyone: 42 of 3,652 have a damage box beside them, all in two quest places.

An inn has 3 fires, 30 candle fixtures, 6 plain lights and 1 or 2 that cast shadows. A home has 1 fire, 8 candle fixtures, 4 lights and 2 with shadows. A smithy has 2 fires, 8 candle fixtures, 8 lights and 2 with shadows. These are middle values from 20 inns, 92 homes and 5 smithies.

## What to do

1. **Model the fixture and leave its bed bare.** A flat bed of ash or clay, sooty round it. The game's hearth flame brings logs; where you want your own, model them and write `own_logs`. A lamp whose flame is hidden (glass, horn, paper, reed) gets panes that glow by their `_g` sheet. A torch in a wall ring is a held piece: model nothing.
2. **Write its row**, in the function that makes the fixture, so every copy has it. Rows for the outside go in `draft/fires.json`, in world units. Rows for a room go in `fires` in its `room.json`, in metres.

```json
{"id": "smith-hearth", "kind": "hearth", "at": [4.1, 0.9, 0.63], "width": 1.1, "light": true, "light_at": [4.1, 1.6, 0.8], "shadow": true, "fixture": "ARGTsoInOven150"}
```

| Field | What it says |
| --- | --- |
| `kind` | `hearth`, `brazier`, `cook`, `forge`, `coals`, `candle`, `lantern`, `torch`, `smoke`, or `shut` for an oven nobody can see into. `KINDS` in the code says what each is for |
| `at` | The middle of the bed, on its surface: not the middle of the flame. For a candle, the wick |
| `width` | Metres across the bed, inside the rim. It sets the size of the flame. The check gives the widths Skyrim uses for each kind |
| `light` | `true`. Or `false` with `why`: six lights already reach the spot, or a neighbour lights it |
| `light_at` | Only where the light must stand somewhere else, such as before the mouth of a recess, or a hand's breadth under a hanging lamp whose own bottom or cage would throw a disc or bars of shade on the floor, the arches and the steps |
| `colour` | Only for a lantern behind coloured glass: red, green and blue from 0 to 1, such as `[1, .2, .1]` for ruby. It tints the light alone: the glow of the glass is on its own sheet. Its brightest channel is raised to 1 |
| `shadow` | `true` for the hearth of a room. Four at most to a spot |
| `own_logs` | `true` where your model has logs |
| `out` | A torch only: `[x, y]`, the way it stands out from its wall |
| `fixture` | The model's key, or `built in` where it is part of a larger one |

3. **Write its light nowhere else.** `fire.lights(fires)` gives the lights in metres. Add them to your count of six to a spot and to your preview's lamps.
4. **Draw it.** `fire.draw(bpy, fires)` after the scene is built, for any Blender viewer; `unit=70` for `fires.json`. It adds soft cards of light over coals: no bake, no export, a few hundred triangles a fire. Take out your own cones and flame meshes. A lantern shut in glass throws no light in Cycles until its pane lets shadow rays through: mix the pane's shader with a tinted Transparent BSDF by the Light Path's Is Shadow Ray, and leave the bars as they are. Look for its light on the wall beside it. A stronger lamp inside a closed shade changes nothing.
5. **Keep it clear.** A light stands 0.2 m from every solid: inside a post it throws hard polygons. Within a metre of pale clay or plaster it burns the wall white, so coals and low lamps there take a `light_at` 1.1 m up. `fire.high(row)` is the height of the flame. The top of an oven or a hearth's arch must stand above it, or the flame comes out through the stone: in a low mouth write `cook`, whose flame is less than half as high. No cloth, thatch or wood within it, and no fire in a way people walk.
6. **Check it.** `python kits/core/lite/fire.py check cities/<city>/draft`. `python tools/register.py check <kit> --here` runs it too. It fails on a fixture with no fire, a fire with no light and no reason, a bed the flame does not fit, and a light written in the old way. A fixture that is meant to be dead has `Cold` in its name.

Smoke: one `smoke` row at the head of each chimney or smoke hole above a hearth that is lit.
