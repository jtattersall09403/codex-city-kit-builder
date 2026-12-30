# Lessons of the Wild Deep

| Date | Problem | What failed | What worked | File and function | Cost | Picture |
|---|---|---|---|---|---|---|
| 30 Dec | Figures, trunks, nests and stoves read as dolls, pipes and boxes | drawing them from tubes, hulls and lathes, three rounds | a picture of the one thing alone on grey, made from the study; a sculpt from the picture; the sculpt baked to 2,000 to 6,000 triangles, four to a sheet | `kits/core/lite/sculpt.py bake` | about 0.60 dollars and two minutes a piece | `progress/pieces.jpg` |
| 30 Dec | A sculpt ten metres high was a blur close to | its quarter of a 2048 sheet | the bark sheet laid over it at its own scale, the sculpt's own shade kept at the corners | `sculpt.place(tile=)` | none | `progress/look/25.jpg` |
| 30 Dec | One slab repeated along a wall showed as squares | placing it whole | quarter turns, so that one is four; its rim bent back into the wall; let a third of a metre in | `sculpt.place(roll=, edge=)` | none | `progress/look/06.jpg` |
| 30 Dec | Cracks with fire in them stood off the rock like lightning | ribbons laid over carved rock | the crack sculpted into a slab of rock; the glow sheet made from what is orange in the sculpt's own colour | `paint.made` | none | `progress/look/06.jpg` |
| 30 Dec | A bridge of rock looked like a squared log | carving it | the carved ledge carries, and a sculpt bent along the same line is drawn over it, 5 cm higher | `jungle.under_jungle` | 4,200 triangles | `progress/look/29.jpg` |
| 30 Dec | Two floors one over another in a carved space let a walker fall | one height for each place | a solid for each layer | `hollow.Skin.solid` | none | |
| 30 Dec | A sea of errors: models half written | two builds in one folder at once | one lock around build and pictures | your own run script: `flock` | none | |
| 30 Dec | An old picture of a helper's change | a cache keyed by the space's own function | the text of its helpers and its default values in the key too | `base._rest`, `base.carved` | none | |
| 30 Dec | Small crystals looked thrown at the wall | single points over a wide patch | tight patches, small ones round the feet of the great | `growth.crust`, `growth.crystals` | none | `progress/look/07.jpg` |
| 30 Dec | Nobody could get past the stair of the burning galleries: a step of 0.8 m in a smooth slope | smoothing the rock's beds along the way | a line is carved by lengths of 7 m, and each length rounded off its end at one height: what belongs to the next length is now left to it | `hollow.way`, `hollow.shelf` | none | |
| 30 Dec | A ledge ended in a pillar, another crossed the way in: doors walked well in the explorer, which lands on both sides of each | trusting the walk of the doors | walk the bare carved space first, seconds, from each arrival, and read how far one gets; then the export | `kits/core/lite/walked.py walk` on the cut surface | none | |
| 30 Dec | The hand-over's walk found faults where nothing stood | reading them as real | a room in metres says `"ref_frame": "metres-ccw"` in its room.json, or its parts are all laid at the room's middle | `write.py` | none | |
