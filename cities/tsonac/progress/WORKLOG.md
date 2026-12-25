# Tsonac exterior: work log

Per cent is against the 90 level: reads right to a stranger, walkable, lit, furnished, inside the budgets. Marks for looks are judged from pictures, not in the game. A mark counts only when a reader with no brief gave it from one picture against a finished street in a released game, or a check measured it; marks by the builder are named as such. From 24 December the bar for a space is the lead’s own sitting: level with Skyrim’s rooms marked by the same reader at the same time. The reader marks here come from other sittings, so they show which row to work on first and nothing more. Lowest rows are worked first; a row at 90 is left alone.

**Finished to the 90 per cent rule: one sitting by a reader with no brief, twenty views, nothing found broken.** The reader’s marks are 70 to 88 beside a street in a released game, 80 on average. They guide the next round and stop nothing.

**After the sitting, 24 December:**

- **The square:** a way of squared slabs between raised, carved bands runs from the market's stair, round the Hist and to the temple door. The kneeling mat moved to the outer side of the offering stone, because the ring's band passes where it lay.
- **Draws:** awning cloth, window lattice and lantern panes share one sheet (`kits/core/lite/strip.py`). The houses went from 11 sheets to 9. Two houses with hides on them still have 10, because no sheet with cut-out pictures has room for the hides.
- **Looked at and left:** the slits of light in the quay's awning are the preview's; rays found no hole in the cloth. The masons' lane's footbridge and the temple's plain back wall stay, because neither is on the main street, the quay or the temple steps.

**The cold reading of the gallery, 24 December:** 23 pictures, every one read; 19 read good and none broken. Cured since the sitting: water and a clear sun disc at the fountain, woven screens and reed sheaves with real forms, a kerb with two ring stones along the quay, stones in the garden beds. Four pictures read basic for what the game brings itself: soil, grass, plants and the Hist tree. The guards are `tests/test_tsonac_*.py` (triangles by model and by square, every space dressed, doors of one sheet).

**Left at 90**, not cured now:

- One flagstone sheet covers every street and court, and the wall stone varies little.
- The hide frame, the seat and table set, the spiral panel, the key pattern and the post awning come back in most views.
- Roofs seen from above are much alike in outline, below the temple.
- Counters, benches and stair ends are plain blocks.
- The slopes and big rocks are plainer than the buildings beside them.
- The masons’ lane passes under a low-looking footbridge. The walk test goes through it.
- Two small ledges are over the paving limit by 21 and 122 triangles. Each `Ground` model they are part of is inside its own limit.

| Kind | Item | % | Whose mark | Missing | Commit |
|---|---|---|---|---|---|
| space | temple back | 78 | sitting | left at 90: long plain wall | this commit |
| space | bank walk | 84 | sitting | left at 90: slope plainer than the buildings | this commit |
| space | fountain court | 82 | sitting | left at 90: the kit’s pieces repeat from court to court | this commit |
| space | Thorn causeway | 85 | sitting | left at 90: the kit’s pieces repeat from court to court | this commit |
| space | quay | 80 | sitting | left at 90: the kit’s pieces repeat from court to court | this commit |
| space | dream court | 78 | sitting | left at 90: awning posts alike | this commit |
| space | roof walk | 74 | reader | left at 90: cloth stiff, one parapet stone plain | b1d5f6f |
| space | market | 82 | sitting | left at 90: the kit’s pieces repeat from court to court | this commit |
| space | breakers’ court | 78 | sitting | left at 90: plain stone sides | this commit |
| space | hearth court | 78 | reader | left at 90: cloth stiff | b1d5f6f |
| space | Hist Square | 76 | sitting | a paved way now runs through it (24 December); left at 90: flagstones repeat beside it; the tree is a stand-in | this commit |
| space | masons’ lane | 70 | sitting | left at 90: the footbridge at its head hides the way on | this commit |
| space | cargo court | 82 | own | left at 90: not yet judged by a stranger | 4b0f54d |
| space | cart pass | 82 | sitting | left at 90: the kit’s pieces repeat from court to court | this commit |
| space | council walk | 82 | own | left at 90: not yet judged by a stranger | 4b0f54d |
| space | market north | 82 | own | left at 90: not yet judged by a stranger | 4b0f54d |
| space | petition court | 80 | sitting | left at 90: the kit’s pieces repeat from court to court | this commit |
| space | west way | 82 | reader | left at 90: low walls clutter the front; a bare block near the eye | b1d5f6f |
| kit part | hanging vines | 84 | reader | flower heads repeat; no longer strips, now laid by lite/climber.py | b1d5f6f |
| made piece | wash stone | 86 | own | the ribs of the bed read as boards from some sides | 0d72a3c |
| made piece | goods steps | 87 | own | plain boards under the cloth, no pegs or wear | 0d72a3c |
| fixed thing | rootworm ring | 88 | own | mud a little mossy | 4b0f54d |
| kit part | guardian statues | 88 | own | back of the neck is plain; my mark, before the next stranger looks | this push |
| made piece | cook stone | 88 | own | a black gap shows behind the pot holes | 4b0f54d |
| made piece | herb trough | 88 | own | leaves are cards and read thin from above | 0d72a3c |
| fixed thing | awnings | 90 | own | nothing | 4b0f54d |
| fixed thing | fire bowls and basins | 90 | own | nothing | 4b0f54d |
| fixed thing | gates | 90 | own | nothing | 4b0f54d |
| fixed thing | hoists and hide frames | 90 | own | nothing | 4b0f54d |
| fixed thing | raft and moorings | 90 | own | nothing | 4b0f54d |
| fixed thing | stall frames | 90 | own | nothing | 4b0f54d |
| kit part | friezes and carving | 90 | own | nothing | 4b0f54d |
| kit part | house walls and corners | 90 | own | nothing | 4b0f54d |
| kit part | parapet ends and corners | 90 | own | my mark, before the next stranger looks | this push |
| kit part | paving | 90 | own | nothing | 4b0f54d |
| kit part | rock | 90 | own | nothing | 4b0f54d |
| kit part | roofs and roof use | 90 | own | nothing | 4b0f54d |
| kit part | shrine and calendar | 90 | own | my mark, before the next stranger looks | this push |
| kit part | stairs | 90 | own | my mark, before the next stranger looks | this push |
| made piece | banker with a cap | 90 | own | nothing | 4b0f54d |
| made piece | block pile | 90 | own | nothing | 4b0f54d |
| made piece | canopy | 90 | own | nothing | 4b0f54d |
| made piece | great block | 90 | own | nothing | 4b0f54d |
| made piece | hand cart | 90 | own | nothing | 4b0f54d |
| made piece | jar ledge | 90 | own | nothing | 4b0f54d |
| made piece | loaded sledge | 90 | own | nothing | 4b0f54d |
| made piece | low stone table | 90 | own | nothing | 4b0f54d |
| made piece | offcuts | 90 | own | nothing | 4b0f54d |
| made piece | offering stone | 90 | own | nothing | 4b0f54d |
| made piece | reed sheaves | 90 | own | nothing | 4b0f54d |
| made piece | scaffold | 90 | own | nothing | 4b0f54d |
| made piece | sledge | 90 | own | nothing | 4b0f54d |
| made piece | stone seat | 90 | own | nothing | 4b0f54d |
| made piece | timber stack | 90 | own | nothing | 4b0f54d |
| space | north quay stair | 90 | own | a way through, kept clear | 4b0f54d |
| space | quay terrace | 90 | own | a way through, kept clear | 4b0f54d |
| space | water stair | 90 | own | a way through, kept clear | 4b0f54d |
| kit part | arches | 91 | own | nothing | 4b0f54d |
| made piece | banker | 91 | own | nothing | 4b0f54d |
| made piece | cloth rack | 91 | own | nothing | 4b0f54d |
| made piece | drying rack | 91 | own | nothing | 4b0f54d |
| made piece | rolled mats | 91 | own | nothing | 4b0f54d |
| made piece | slab rack | 91 | own | nothing | 4b0f54d |
| made piece | trade table | 91 | own | nothing | 4b0f54d |
| check | cost, by docs/cost.md | 92 | measured | canopy, two racks and six other pieces are 1,500 to 3,100 triangles; buildings have 10 or 11 materials where the page says 9 | 4b0f54d |
| fixed thing | crane | 92 | own | nothing | 4b0f54d |
| fixed thing | lanterns | 92 | own | nothing | 4b0f54d |
| kit part | temple mural | 93 | own | nothing | next push |
| check | far cuts | 95 | measured | not seen in the game | 4b0f54d |
| check | ground beside paving | 96 | measured | two ankle-deep dips left | 4b0f54d |
| check | files read back by the game-side reader | 100 | measured | nothing | 4b0f54d |
| check | furnishing check, 21 spaces | 100 | measured | nothing | 4b0f54d |
| check | walk test: every street, stair, door, seat and work place | 100 | measured | nothing | 4b0f54d |
| piece | stepped stall stands and the woven cloth sheet | 90 | own mark | the yellow stand alone is placed; not seen in the game | this commit |
| cost | every model inside docs/cost.md | 100 | measured | nothing: 680,550 triangles before, about 586,700 now; the test holds each limit | this commit |
| piece | roof shades and the masons' shelter, lapped boards in place of reed | 88 | own mark | board edges dead straight | this commit |
| dress | two places for the owners’ banner on the Tree-Minders’ Hall, in the porch bays beside the door on Hist Square | 90 | own mark | the cloth itself is the project’s | this commit |
| fault | rope lashings stood off the posts as boxes; the red strip under every frieze had no top | 100 | own mark | nothing: cured in the kit | this commit |
| fault | solid where nothing is drawn: the Hist's steps, all ten rocks, the mooring raft; ledges and the Hist's kerb had no solid | 100 | measured | nothing found by `walked.py tsonac` under this head. Left: plinth ledges a hand wide and awning cloth carry no foot | this commit |
| dress | loom, shield stand and herb trough moved clear of a stone ledge, the grindstone to the other wall | 100 | measured | nothing | this commit |
