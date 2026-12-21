# Ulvarys counting-house · two proxy containers

This trial exercises the existing two-storey shell for the [letter chest and separate 400-gold strongbox](../game.md). It makes no claim about the revised city plan or a delivered room. The references are deliberately synthetic and their edit file expires with the trial.

![Proxy containers on the ground floor, with the loft below in the drawing](plan.png)

The [driver](fit.py) supplies two bevelled chest meshes, both with their origin offset by (7, −4, 2) game units. It substitutes the game data, empty session and work-folder lookup. No other freestanding furniture is present. The stable references are checked against the [original game layout solver](https://github.com/jtattersall09403/skyrim-argonia/blob/ba5dc3afb28ac248a4a1ccd096787cce285bf86b/tools/places/layout.py#L433-L529) and kit worker. The solver reads each named reserve, measures floor height, places the triangles, keeps a front user position clear and runs Recast. The driver then transforms each emitted reference back to triangles through the game transform and checks its footprint centre and underside within 0.2 mm of the reported pose.

[Measured results](result.json) include the room sources, two IDs, walking stations and geometry checks. Check the user positions separately from the service access marks. Still outstanding are actual local models, lids, locks, inventory, ownership, quest states, player activation, NPC use and the rest of the room.

Run from the kit checkout with the baked Thorn atlas, kit Python dependencies, C++ compiler, Recast and the game checkout at the revision linked above.

~~~sh
RECAST=/path/to/recastnavigation OPENBLAS_NUM_THREADS=1 python -B cities/thorn/fit_trial/fit.py /path/to/skyrim-argonia work/Thorn work/fit-trial
~~~

The driver goes through [finish_items](../../../tools/finish_items.py), the [real pilot request](../items.json), synthetic catalogue selection and the same batch gate used with local bindings. [Historical inventory](requirements.json) lists 52 existing room shells for refitting. Its role classifications are proposals. The revised plan, owner bindings, functional markers and static dress need independent comparison.
