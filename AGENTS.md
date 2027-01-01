# City kit workshop

## Three levels of responsibility

Build the kit first. Put each fix at the lowest level that owns the defect. Make subsequent builds inherit the correction. Stay within the user's scope and keep each level independently testable.

1. **Physical quality of materials and pieces, indoors and outdoors.** The materials and construction code owns every surface, edge and highlight. An agent selecting stone, wood, paint or metal gets credible working methods, geometry, textures and performance automatically. Treat a long ruler-straight highlight, regular arc, broad plane, faceted profile, blurred paint, glossy board or repeated undamaged edge as a generator defect. Keep contact datums stable under wear. Validate once per construction family, finish, detail level and affected dependency. Then verify bearing and variation in use.
2. **Flexible modular kits.** Every kit has its latest score in the register (`python tools/register.py scores`); whoever uses one that is under 95, or was never scored, brings it to 95 as part of that work. No kit is made for one place alone: each part is made for its general case ([Use, extend or make new](docs/light-kit.md#use-extend-or-make-new)). Kit authors consume the tested physical stock. They own snap rules, clearances, wall thickness, joinery, corners, party walls, terraces, dimensions, variation and alternative assemblies. Include compatible enclosed shells and load transitions. Expose configurable recipes for streets, open spaces, docks, boats, stilt dwellings, ruins and civic work. Exercise each kit in a second context. Report a stock defect to level 1 and repair the shared source.
3. **A place such as Gideon.** Place authors use the recipes and site data, including who built and altered each structure. They own the city plan, mood, sightlines, functional spaces, routes, joins, permanent dressing and integration records. Report a missing combination to level 2. Keep motif evidence for historical fabric separate from service signs, current occupants and banners. Preserve the existing local signs and cloth unless the user instructs otherwise. Every street, yard, alley, bridge approach, landing, run of paving and dock needs a named review and intentional static details underfoot as well as on buildings.

## Cost

Before modelling anything, read [Build at Skyrim's cost](docs/cost.md): one page of measured limits, what to do about each, and what the game intake already does for you.

## Before `main`

Every session merges `main`, so one fault there stops them all. Push to it with `git push origin HEAD:main`, never by a merge on the web page. The hook `tools/hooks/pre-push` checks out your commit by itself, builds one place as real game files and runs the tests, and stops the push if either fails. The tools switch it on; in a new clone run `python tools/main_check.py on` first. Never pass it by with `--no-verify`. `python tools/main_check.py` runs the same check before you push.

## Solved materials first

The first step for any surface is to call the library's material: `python tools/solved.py list`, [with pictures and costs](docs/solved-materials.md). Thatch, reed walls, mats, wattle, boards, shingles, timber, rope, moss, stone, plaster, tile, rock and metal are solved. Give the call your own shape and your sheet its own colours, and the first thing you lay is the finished thing. Never lay a plain version to improve later. Something the library cannot do is added to the library.

## Furnish each space before you begin the next

A building, a room or an outdoor space is built, furnished, dressed and given its loose things, and then the next one is begun. List the spaces in `cities/<city>/order.json` with the layout. The furniture is placed by what it stands by; the loose things a player can take are the game's own, chosen by you from `python tools/furnished.py held` and written by id. Nothing is drawn, exported, pushed or handed over while a built space stands bare: the tools stop it. Nobody is ever shown a bare room or a stand-in.

## Studies first

Before modelling a place, look in `cities/<place>/concept/` for the owner's own art, then make its [studies](docs/studies.md) yourself and judge each by [what the owner likes](docs/owner-taste.md): the fewest key views that cover every relevant area, then up to one for each room and each outdoor scene. At most three tries for one study. One that stays weak is dropped and that part designed from scratch.

Every render is held against its study by a fresh reader, whole and then square by square, with `python tools/closeup.py` ([how](docs/studies.md#hold-your-render-against-it)). The tool writes the verdict, never you, and no hand-over passes without it.

## What you find is everyone's

A method, a painter, a check, a cure of shared code or a better way of working that another kit could use goes to main the hour it works: `python tools/shared.py send "what it is" FILE...`. Merge main before each new space, and look there before you write your own. [How, and at which level](docs/materials-and-methods.md#how-a-lesson-gets-here).

## You hand over by yourself

Read [handing over](docs/handover.md). The cold read is your own: start a reader subagent with the message `python tools/handover.py reader <city>` prints, cure what it finds, record its rows, push, and begin your next item at once. Send nothing to the lead for a verdict. Never wait for an answer: decide from the brief and the files, and write the reason in your work log.

## Delivery order

Use [the work plan](cities/gideon/work.json) and the [review procedure](skills/derive-architecture-kit/references/delivery.md) for Gideon. In every place the materials and coverings come from the library already finished (Level 1), the pieces are made with them at their full quality (Level 2), and the place goes up space by space, each finished before the next (Level 3). A material fault that a review finds is mended in the library, for every place at once. Keep earned milestones, current comparisons and verified closure distinct. A change to an unrelated output must leave prior evidence valid. A confirmed regression requires a specific corrective task.

For a new culture start with [derive-architecture-kit](skills/derive-architecture-kit/SKILL.md). For a new place using the existing traditions start with [build-with-gideon](skills/build-with-gideon/SKILL.md). Both use the same eight technical chapters. Author the complete guide sources in skills/authoring. Run `python tools/refresh_skills.py` before checking in both generated packages. The local archives and receipt live in work/Release and work/Review.

In this workshop, production quality and Skyrim SE cost are part of the first generator implementation. Follow [construction](skills/derive-architecture-kit/references/construction.md) and [the game export workflow](skills/derive-architecture-kit/references/skyrim-se.md) for the near, far and master cuts, relief maps, surface checks, leaf cards, shape counts and compressed textures. Test the same detail on new inputs before reusing it. Preserve full-resolution source images and keep diagnostics separate from the installed build.

Design every city as connected streets and blocks from the first overall image. Join house runs, turn corners and use the full block depth. Draw the open spaces at the same time. Give every street, alley, yard and landing a purpose, focus, surface, permanent dressing, clear routes and its place in the [studies](docs/studies.md) or the plan. Account for all ground inside the urban boundary. Show the overall images and respect any requested approval before detailed planning. Follow [concept review](skills/derive-architecture-kit/references/evidence.md) for new and reused kits.

Fit Gideon as a continuous walled city. Resolve the full polygon between ordinary house fronts and their hosts, including the curtain, hill and arena. Build the backs into those surfaces. Author any deliberate open space, paving and permanent ground dressing as their own reviewed installations. Follow [site authorship](skills/build-with-gideon/references/site.md) and [the water and vessel checks](skills/build-with-gideon/references/water.md) for contact, terrain, swept routes and boarding.

## How to operate

- For this project the owner requests parallel agents throughout. At each review cycle split independent work into concurrent lanes when permitted. Refill useful lanes after integration. Assign explicit file ownership, a test and a still or measurable result. Share a single full build and avoid overlapping writers. Never infer signoff from an agent finishing.
- Start at the relevant generated recipe under skills. Update the authoring sources and regenerate both complete skills with the build scripts. Never patch generated SKILL.md files.
- Inspect an actual grey render and a textured render, all twelve cells of the kept study, matching each cell to the corresponding feature in a suitable camera, and representative high and low views. Keep feature-specific rectangles and open every enlarged pair in both passes using [the camera procedure](skills/derive-architecture-kit/references/evidence.md). Force the mid cut at the same camera. Compare repeated shape and triangle costs, then verify real emitter hosts and socket roles using [the export checks](skills/derive-architecture-kit/references/skyrim-se.md). Measure both packed visual and collision geometry. Verify clearances and continuous walking paths separately.
- Keep independent evidence for physical construction, kit reuse, and each site and room. Invalidate only what changed. A passed earlier level does not certify the later one. Keep render provenance, failures and remaining in-game checks visible.
- Keep physical checks fast on small coupons. Run wider tests across all users of a generator after changing it. Establish the effects in metres, millimetres, UV texel density, triangle and shape cost before integration. Qualify performance and runtime behaviour in the target engine.
