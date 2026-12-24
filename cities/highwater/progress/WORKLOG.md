# Highwater: work log

At 90 or over: 8 of 8. The count is against the 90 per cent bar of `docs/when-to-stop.md`.

| Item | Per cent | What is missing | Commit |
|---|---|---|---|
| 1. The outline | 90 | | cddf8ac2 |
| 2. Leaves 8 and 9, the moss, the pool's end and its spots | 90 | | cddf8ac2 |
| 3. The other leaves, the planks, the ramp, the step from the bank | 90 | | cddf8ac2 |
| 4. The flower and its room | 90 | | cddf8ac2 |
| 5. The boat and the player's home | 90 | the boat's own hull is not in the pictures: it is a held piece | cddf8ac2 |
| 6. The hole, the cavern, the floating house | 90 | | cddf8ac2 |
| 7. Outdoor spaces furnished | 90 | held things are not in the pictures | cddf8ac2 |
| 8. Handover | 90 | | cddf8ac2 |

## Choices, with reasons

- **Leaf 2 lies uphill to the south, not towards leaf 1's stalk.** Its two shoulders lie against the rims of leaves 1 and 3 at deck height, so the one ramp serves both the wardens' leaf and the boat's. Leaf 1 is at (-46.6, -17.2), leaf 2 at (-33, -8), leaf 3 at (-19.4, -16.7). Its folded stalk still props its middle. Slope 20 degrees.
- **Leaf 3 is not joined to leaf 4.** The proposal leaves 19 metres between them. Leaf 4 is reached from the bank, and the gap keeps the wardens' side and the wild side apart.
- **Leaf 4 is at (10, 19) and its north side has been trodden down.** At the proposal's place its rim ends where the ground is 5.1 metres high, 1.3 below the deck. The torn north side now sinks 0.75 metre onto the grass at 5.5.
- **Leaf 9 slopes to the north-east, not due east.** From leaf 8's eastern rim an archer then sees past its southern side to both crocodiles; sloping east, the leaf itself hides them. Its low rim is at (94.6, 3.2), 1.6 metres over the pool, and the leaf is 15.8 metres across.
- **The hole is at (14, 12.6), under leaf 4's southern rim.** At (14, 26) the ground is 5.3 metres high and the leaf 6.4: a person could not stand. At the foot of the bank there are 3 metres of headroom.
- **One model a leaf, nine in all.** Each has its own tears, pond, notch and tint; a repeated leaf is known at once from the road. A leaf is about 5,500 triangles.
- **The ribs are a tree: 13, then 26, then 52.** It is how a real giant lily is built, and it gives the red panes of light their shape.
- **Outline seen from inside the ground file.** The barge lies outside it and a hill 6.4 metres high stands between, so from the barge the flower alone is seen over the hill. The first picture is taken from this side of the hill.
- **The boat's bed.** The held boat `ArgoniaOwn.esp:00C014` lies at 0.85 of its size, so that it fits the leaf with a way round it. It rests on reed bundles, since a hull on a flat leaf would roll. The tilt stands on its own four poles on the leaf and not on the boat, whose rails are not known here to the centimetre.
- **Held pieces are not drawn.** No stand-in may be in a picture, and no game file may be here. The rooms look emptier in the gallery than they will be: `furnish.json` and `held.json` say what goes in.
- **The hole's mouth.** Its floor is at 2.45 metres. The ground is worn down round it at 190 corners, the edges with it, because the game's own ground has a corner only every 1.83 metres and would otherwise come up through the stone.
- **The gutting stone and the basket's stake stand on trodden, level ground.** A basket or a stool cannot stand on the slope that was there.
- **The way down is dark stone at both ends.** The pair of doors is a dark end wall that the passage turns away from. Nobody sees a flat black sheet from the mouth.
- **The cavern's light.** A dim blue ambient, a trace of day at the throat, dim lights without shadow under the young leaves, and the window's lamp. At the foot of the throat the window is the brightest thing in sight.
- **Young leaves lie rim to rim in the line that holds a person.** The gaps are a hand wide, so that the way is a walk and never a jump.
- **The floating house has a dead leaf for a roof.** Its builder had leaves to hand and no straw. It is told from every reed house by that.
- **The old anchor, the cradle and the net floats lie on the lake's floor.** Tried first for the cradle: the held baskets. None can be read as a cradle under four metres of water.
- **Rain ponds are rows of water, not models.** A modelled pond would be a flat colour.
- **Two sheets are shared.** Timber is Tsonac's and fibre is Ysan's. Six are Highwater's own, as many as the brief allows.
- **The moss has a painter of its own.** Tried first: the shared leaf painter's beard, whose blades read as grass.
- **The flower glows low by day.** The game adds a glow at every hour. It is set so that by day it reads as sun through a petal, and the lamp does the rest at night.
- **The smoke rack gives smoke and no light.** The cook fire is three metres away, and two fires' lights would run into one.
- **Leaf 1's notch looks south, away from the flower's doorway.** Its first place cut through the flower's room, its second stood beside the doorway.
- **`plants.json` is empty.** `docs/plant-kit.md` leaves reed and grass on open ground to the game side.
- **The furnishing check's kinds.** The outdoor spaces are read as `works` and the boat's leaf and the cavern as `ring`: they are open floors where a few people live, and a home's fullness would crowd them.

- **The great ribs stand up from the leaf's top.** Thirteen leave the pale seat over the stalk, fork, and run to the rim. The sheet is laid along the leaf's own growth, so its side veins start at a rib wherever one looks.
- **The cavern's rock is beds, not noise.** Each bed stands out by its own amount and that changes from block to block; between two beds is a ledge. The picture is laid flat on each face with its beds level. In the throat it runs along the passage, so that nothing winds.
- **Both mouths of the throat have a rim of carved blocks.** They come from the shared sculptor (`kits/core/lite/rock.py`). Tried first: a rolled lip, which read as a trumpet.
- **The cavern pays for its rock with its small things.** The leaves nobody walks on have fewer sides, and the stalks fewer rings. It stands at 11,794 triangles of 12,000.
- **The black strip beside the planks to the broken leaf is open air.** A line drawn through it from the eye meets no model: it is the shaded water under the gap between two leaves. Nothing there is hollow, and it stays.

## Found and cured by the check for faces seen from behind

- The floating house's roof had both its sheets turned about. It looked right in every picture, because the far sheet showed.
- Thin petals crossed themselves where the two sides were cut along different corners. The rule is now in `docs/light-kit.md`.
- Stalks ended a hand under their leaf, and one stood through it. Each is now cut level with the leaf's under side.

## Left at 90

The reader's sitting: one reader without a brief, 26 pictures. In their words: "a reed-cutters' or fishers' home on giant red-bellied lily pads standing on stalks over a creek", with "a black lake cavern, where smaller pads are stepping stones to a lit raft hut".

Cured from it:

- Rain stood proud of its hollow on the leaf. The water now reaches past the hollow's edge, so the shore is where leaf and water meet.
- Eaten panes were square slots. Each is now an uneven hole in what is left of the pane, on the same corners as the skin round it.
- In a leaf's notch one side's rim came through the other. Neither may now bulge past the middle. The first cure missed the points beside the notch's end; the follow-up look found it, and the second took.
- Rope turns stood off their posts.
- The lamps showed in the water as white blazes: a fault of the pictures alone.
- The cavern's ambient light is up by two fifths, so that its walls and the way out can be made out.
- Before the sitting: planks went down through the leaves' lips on both sides of the ramp and at the broken leaf. They now lie on the lips. The cave's stone looked like hair, and was painted again.

- The cavern's far walls repeated every four metres and read as fur. One sheet now covers 10.5 metres, with stains and paler faces metres across.

Not cured:

- The stamens have five flat sides, and the petals are straight between eight rows. The flower is at 4,329 triangles of 6,000.
- The throat is very round, inside and at its mouth. The brief asks for a snail's winding, smooth.
- The reed bundles under the boat are alike.
- The rope's round post on the boat's leaf, which is the leaf's own knot, reads as a pot until the boat is there.
- The shrine's post is bare until the held shoot is bound to it.
- The ramp's low lip hangs over the bank at its two ends. Its middle, where people walk, lies on the grass.
- The raft's logs under the porch come close to the last young leaf. Two thin logs lie on that leaf as a step.
- The two loose logs, the rail and the porch posts of the house are close in tone.
