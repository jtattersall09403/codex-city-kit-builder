# The owner's rulings that bind this work

*Every ruling was read in full on 30 December 2026 and those that bear on kits are here in his words. The lines in bold are the easiest to break. Where one speaks of our own tools or of putting a place into the game, the rule behind it still holds for what you make.*

How to read three of them now:

- **Look of each people:** `identities.json` is the settled table (30 December). Where an older line here describes a people more narrowly (the Kothringi as "domed stone huts"), the table wins.
- **Studies:** you make them yourself. "They are allowed to make them directly, no point coming through you as a bottleneck, and set no arbitrary number cap on studies" (chat, 30 December 2026). Up to one a room and one an outdoor scene, and the fewest key views that cover every relevant area: [studies.md](../studies.md).
- **Pictures for the owner:** he sees only complete, furnished, lit scenes. Never a bare shell, a label or a grey box.


Scope: building, furnishing and dressing of indoor and outdoor places, dungeons, caves, sinkholes, cliff and canopy places, loose items, the held pieces, Hist trees, Nordic and lore limits, pages and reviews, and working method. Quest logic, dialogue, landing, deploys and in-game walks are left out. Later rulings overrule earlier ones; only the later text is kept. Quotes are verbatim from docs/owner-rulings.md (OR, dated), docs/rulings-index.jsonl (index ids), newworld/places/rulings.jsonl (PR, id), and the memory notes (MEM). Items marked  are the thirty most likely to be broken by a kit builder.

## Look and distinctness

- **"Every place** (city, town, fort, ruin etc) must look and feel unique inside and out so we can reuse code across kits but do things flexibly enough to achieve this uniqueness. And everywhere should be designed such that it will be distinguishable from other places by silhouette alone" (OR 2026-12-23, #131).
- "Every place is its own ... A story describes a place by what is its own, never by huts that could stand anywhere." (OR 2026-12-23 / owner-bar).
- "Every place ... unique inside and out"; each place met at the rim or inside passes with no far outline; what stands above ground is still told apart by its silhouette. (OR 2026-12-24 forms of places).
- **"Hist trees should always be our owned Hist models btw"** (OR 2026-12-23, index A-hist-trees-held). See Held pieces.
- **"No two people of a place may look alike**: 'I cannot have three identical clones in one place!' One source person serves at most one person of a place, in every place." (OR 2026-12-02). Applies to people whose faces and bodies a builder's place shows.
- **"Gideon and Blackrose's architecture - they need to be distinct from each other but with some noticeable shared visual language/architecture as they all have imperial history**. So the imperial bits should read similarly, while their other bits should be different and they should have different silhouettes and identities overall. / Soulrest needs to *feel* like an old capital." (OR 2026-12-28, #166 review). The Imperial parts (stone, plaster, tile, arches) are shared; the rest differs.
- **Each people builds in its own way; a place fits its builder's row, then who lives there, its region and its kind, with variety inside each**. "How each people builds, the living and the gone, is one table (newworld/sources/styles/identities.json), shown in the Atlas ... Kothringi building is far more than round stone houses. Floating reed settlements are wanted." (OR 2026-12-27). Also: "Every culture and region has one building-style record ... in the `building_style` table" (OR 2026-12-15).
- **"Tsonac **... built around a Xanmeer-and-hist central square? ... I'm imagining more like Mayan/Aztec style architecture for that region." (OR 2026-12-14; "I approve Tsonac placed by hand round a Xanmeer-and-Hist square"). "Mesoamerican stone, never thatch" (same ruling; "If I wanted thatched roof buildings I would just use the Skyrim ones").
- **"Living Argonians do not build in stone" I think we can relax this if we can come up with a lore friendly reason**. Also: "Argonians are amphibians and I do want to explore interesting amphibious settlements ... designed in nicely as part of the overall set" (OR 2026-12-24). Floating reed towns are wanted (OR 2026-12-27).
- **Kothringi architecture is "domed stone huts, triskelion carvings, ruins on Ayleid foundations, open-air stone circles and totems"** (OR 2026-12-18, option B). A dossier is required. Kothringi building is "far more than round stone houses" (OR 2026-12-27).
- **A place's economy must be varied and use what a player actually uses**: "'Chimes, light metal rope and boats' seems to basically be the economy of every single inhabited kothringi place. This will be very boring. Vary it" (OR 2026-12-27; PR economy-useful-and-varied).
- The style of wonder: "I am interested in these places being *physically* places of wonder (because we now know we can do interesting physical building kits)" (OR 2026-12-24; PR minor-places-physical-wonder-lore-grounded). Places-of-wonder rules: docs/design/places-of-wonder.md.
- Forms the owner named (cliff towns, communities inside huge hollow trees, places down sinkholes and round their sides with the terrain patched, canopy and treehouse places, every kind of delve) are each to be used a planned number of times, shared out by region (OR 2026-12-24).
- "Overused" constructions in writing that describe places: no "the only X for Y", no "the last X before Y", no "no other X"; no "stopped in a day" (OR 2026-12-27, B79, B80). These are in owner-bar and linted.
- The far landscape must show the world's trees, buildings and roads; "I don't like the cross shaped trees": a leafy tree on the world map reads as a tree from the map camera at both zooms, with a crown made from its own model and leaves at level 16 (OR 2026-12-27, tools/newworld/world/maptrees.py).
- "I want *all* built places on it, now ... and going forward" (OR 2026-12-28): every built place is on the world map with its buildings, walls and great trees in their own shapes (PR built-places-on-the-map).
- **Kit-built places**: "Every place (city, town, fort, ruin etc) ..."; the owner's "Gideon and Blackrose" nuance above.

## Materials and modelling

- **Build everything with Skyrim's methods, look and speed together**. "My ruling was that everything needs to be built in such a way and using the Skyrim tricks (an agent researched a while ago) to ensure high visual quality and high performance" (OR 2026-12-23; index A-skyrim-methods). "No fixed triangle number is his" (agent's own interpretation); the bar is how it looks.
- **"You absolutely can change things in any kit**. Opus 5.6 must always lead. Those kits are agent created. I have set the quality bar in terms of how it will end up looking, opus needs to do all the Skyrim tricks to get it to the same computational cost whatever that means in practice, it's not just triangles. And avoid having to do any long 'bake' runs" (OR 2026-12-23, memory kits-are-opus-to-change). Cost means draw calls, textures, collision, LOD, occlusion and lights, not triangles alone; the kit loop iterates in seconds to minutes.
- **"Always, for absolutely everything, agents must be considering the actual 3D mesh shape, not bounding boxes**." (OR 2026-12-11; memory geometry-not-bounding-boxes; index A-real-meshes-not-boxes). On a dagger and sword hovering over their display: "the dagger and sword on display are just hovering in the air! This meets the 'plainly broken' bar."
- Placement and fitting use the real triangles and contact surfaces, never bounding boxes. "it *must* be based on the mesh's *actual precise geometry*, not on bounding boxes" (OR 2026-11-24, memory geometry-not-bounding-boxes).
- **A piece is seated by sinking it into the ground; nothing is extended to reach it**. (PR seat-by-sinking, #80 2026-11-20).
- **"A draft never holds an obviously wrong thing**: a piece floating in mid-air, a bridge without two supports, a stand-in box where a model did not resolve." (PR nothing-obviously-wrong).
- **Made art is judged beside Skyrim's own, by eye, every round**. "one flat colour is never a finish"; "say what the piece is for and measure how Skyrim paints the same kind of thing" (OR 2026-12-01, #94). A made piece is worked in a loop beside its nearest Skyrim or mod comparator in the same light.
- A banner or cloth made over a mod's cloth is judged whole, at full size, beside the original (OR 2026-12-07; banner-make, Look).
- **Made art is generated through Fal from the held piece as the reference** (OR 2026-12-01: "generate them with fal but use the held spiral design as the reference style image"; the Argonian disc marks are made by approach A, then finished by hand).
- **Our own concept art is made with Fal and is the style source for made pieces** (OR 2026-12-14, G-our-own-concept-art). The lead compares it beside Moebius, Morrowind and Beyond Skyrim: Argonia art, for quality, otherworldliness and uniqueness, never likeness.
- **Builders make generated studies, always through Fal**. "Each is judged in writing against your taste and redone until it is great ... so set a fal budget for each, and if it can't get one that looks good enough, then skip it ... Yes studies are always generated through fal." (OR 2026-12-24, PR studies-by-fal-budgeted). Where the owner gives his own concept art, the place starts from it. In Codex they are made with its own picture maker (chat, 30 December 2026).
- Tripo-made kit pieces are accepted as made (slab depth and joins): "The tripo kit is fantastic, and I am fine with the slab depth and the joins." Made pieces go through concept image, Tripo image to model, cleaned and cut in triangles (OR 2026-12-14).
- "The 90 percent bar" does not cover art; see Pages and reviews.
- A kit is one culture's kit, and the route to it is one module run again per culture. "Plan for that from now." (OR 2026-12-14, G-a-culture-kit-is-one-repeatable-module).
- Kit building may be overhauled. "it can overhaul our previous approach in general to kit building as well if it thinks it can improve it or make it faster (I want to keep the concept of the 'three levels' but the ordering can be different and it can re-engineer the loops)." (OR 2026-12-23).
- **A kit fault fixed is taken past its own kit**. "Whenever you find and fix a kit fault: consider if there is a general case to fix across other kits or reusable codebases, and/or a general principle to add to/update in the relevant skills." (OR 2026-12-23; index K-kit-fault-generalised).
- **Every part of a kit is seen before it is handed over**. Fort Thornmoth: "Thornmoth from jetty still on the gallery ... looks very basic ... all the materials stuff looked really basic too" (OR 2026-12-24). A kit's hand-over is judged by one clean picture of every district, outwork, outlying building and room, each read with no brief.
- **Frame rate**: "whatever we get currently in Hellstrom and Jalvisa, that should be the target for our new built places" (OR 2026-12-24, PR frame-rate-of-helstrom). "Frame rate is capped at 60fps in Skyrim", so the budget is what still meets the measured target, not what Helstrom costs. The target is measured by an agent walk over a period, never assumed to be 60.
- The outdoor cost is worked beside the world run and the lane check fails a place over Skyrim's heaviest view on triangles and textures as it does on draws (OR 2026-12-26). Triangle cutting stops until his walk: "Ok so stop trying to cut triangles for now though and let's see how it is in my walk." Cuts stay on the branch `outdoor-cost-rows` (OR 2026-12-26).
- Stock and map: "Hist trees should always be ... the held Hist model, never made" (see Held pieces).
- Moving things: "A thing that moves is one the player uses, and using it has a point" (OR 2026-12-28; PR moving-things-sparingly). Only kinds the game can do; "a floor that carries the player needs our own plugin first" (docs/research/skyrim/moving-things.md). Specifics are designed at build time, not now.

## Cost and performance

- Performance is done in every kit-built place, never one alone; carried source places are fine as they are (OR 2026-12-24). "I worry that only Gideon's kit is cutting draw calls and working on performance? What about everything else?" The target is the measured Helstrom and Jal-Veesa frame rate.
- "Can any of the owed triangle/performance/textures/draw calls work happen in parallel? ... create the high performance version first time going forward" (OR 2026-12-26). One method in the shared code, applied to every built place.
- Frame rate is the target, cost is brought to Skyrim's by every method (OR 2026-12-23, see Materials).
- No long bake or batch run in the kit loop (OR 2026-12-23). A kit iterates in seconds to minutes.
- Stock thrift: "The main thing is we should cut out sources of *unnecessary* bloat rather than just throw more money at storage" (OR 2026-12-04; index D-disk). Not a builder rule but the same spirit.
- Fal spend: the owner has topped up the credit "so the agents can generate studies" (chat, 30 December 2026). Write the price of each picture in the work log.
- No arbitrary caps; measure and manage (OR 2026-12-05). A limit on jobs, sizes or counts is derived from a measurement and stated with it, never a round number.
- Layout runs write only what changed: "I don't want to get into more of those situations where we waste loads of time completely rebuilding something just to change one tiny bit." (OR 2026-12-20). A thing standing where the last run stood it keeps its row untouched.

## Held pieces, loose items, Hist

- **"Held or made, piece by piece"**: "A held piece, Skyrim's or a mod's, is used where it already looks right in the place. Loose things a player picks up, eats, reads, wields or wears are the held ones, never remodelled. The mods' Argonian pieces, weapons and armour come first wherever the people are Argonian. A new piece is made for what sets a place's character and looks plainly wrong as held (furniture, fixed fittings), and for what matters to the eye and nobody holds. Each made piece carries one line saying which held pieces were tried and what the still showed." (OR 2026-12-23, index F-held-or-made-pieces; memory).
- "surely we don't need to remake new garlic bulb assets, what's the value add of that?" (OR 2026-12-23): the held loose things stay held.
- **"Hist trees should always be our owned Hist models btw"** (OR 2026-12-23, index A-hist-trees-held). Every Hist tree is the held model, living, sick or dead; a kit leaves a marked stand-in (a model named ending in Hist) that the intake replaces with the held model. Sick and dead states are the held model retextured.
- A Hist stands over a pool of Hist sap, not water: "A Hist pool is always a pool of Hist sap, never plain water; it reads as a pool of liquid, never a flat coloured plane." (PR hist-pool-is-sap, #80).
- The sick Hist's look: bark greyed and blotched with black weeping lesions, leaves yellowed and half fallen, sap pool fouled black; the dead Hist's bark bleached bone grey with its crown gone. Made from the held textures on the player's machine, never shipped (OR 2026-11-29).
- A village's sick Hist named in talk is sick in that village in the game (OR 2026-12-05). "Bake this into the plan somewhere" (see sick-hist-schedule).
- **Banners and signs are only for what they were made for; never repurposed**. "Place building and editing agents must not quietly repurpose faction-specific banners! Banners must only be used for what they were authored for, same for signs." (OR 2026-12-07, index A-banners-only-for-their-owners). "A faction's banner hangs only for its own faction" (OR 2026-12-07 and 2026-12-01).
- Discs are for trades, banners are for factions; no town has a mark of its own (OR 2026-12-05): "We don't have specific markers or banners per town. Discs are for trade signs, banners are for factions (and some banners for trade signs too)."
- **A hanging sign hangs from its crossbar**: "It's attached by the disc not the crossbar ... must attach the end of the crossbar to something." (OR 2026-12-10; PR hanging-sign-from-its-crossbar). A banner's cloth lying against its own stone pedestal is fine.
- A small banner or cloth sign hanging flat on a wall is fine (OR 2026-12-05; PR small-flat-banner-is-fine).
- Banners from mods are replaced like for like, in the same places: "Banners taken from mods should generally be replaced with our own versions of them ... The banners should also just be a like for like replacement for the old ones, in the same places as they were" (OR 2026-12-07/08).
- A faction's building shows its banners: "a faction's building shows that faction's banners on, at, by or flanking it" (OR 2026-12-08).
- A ruler's banner at the ways in: "I'd expect to see state banners on the ways in/flanking the gates, and at the major seat of power ... and other important civic buildings" (OR 2026-12-07).
- Every banner and sign names itself under the crosshair, without 'Activate': "Banner of the Xeech-Leel" (OR 2026-12-07).
- Wares on display are the trader's own: "So if the smith person there is selling Argonian weapons and armour, then anything on display should be Argonian weapons and armour." (OR 2026-12-11; PR wares-on-display-are-the-traders-own). A source's display piece that does not fit is swapped or removed.
- "Stock useful and authored to the province": "the large majority of things that are being sold to be stuff that is ... authored to be part of our province" (OR 2026-12-09; PR sellers-stock-useful).
- A stall's wares move with it: "anything on a stall should obviously be moved with it always if it moves." (OR 2026-12-11).
- Things lie as they would: "salmon ... balanced on their fins not lying on their sides" (OR 2026-12-09; PR things-lie-as-they-would). A fish, loaf or loose thing rests on its side or its base.
- **Cooking pots the Skyrim way; nothing cooks aboard a ship**: "get rid of the cooking pot ... we had an exception in somewhere about cooking pots with no fire being fine in ships - get rid of that, it's not fine. We can allow those braziers for warmth on deck though." (OR 2026-12-15, PR cooking-pots-the-skyrim-way). A pot hangs over its own small fire; a cook stands behind her table.
- The trader's wares, the room's goods: "Rooms are right on the first placing" (see Interiors).
- Lights: "if there is some lighting already built into it then make sure those get lit too (e.g. ... lamps and things already placed), in terms of emitting light and looking like they are lit" (OR 2026-12-20).
- "Anything on display should be ..." (see above).

## Nordic and lore

- Nothing we add carries a Nordic element; a carried building keeps what its maker gave it. "Nothing we add or author carries a Nordic element: no Nord names, places, gods, idioms or music, no Nordic model chosen for a quest; a carried building keeps what its maker gave it (decision 0006; owner, 2026-12-08)." Doors and hatches are the exception: "doors and hatches I am always fine with being Nordic" (OR 2026-11-29, index A-nordic).
- Draugr are never here: "a draugr is too Nordic and never stands in our world ... 287 of the 309 armed draugr of Skyrim.esm carry Ancient Nord arms." A plain skeleton stands for the Kothringi, sailors and Dunmer, with its own people's arms (OR 2026-12-24, decided by the lead, for the owner).
- Lore is checked before any claim: "No lore claim is written without checking story/lore/ and UESP first" (OR 2026-11-19). "Every call cites the lore or the extrapolation" (CLAUDE.md, 0032). A place's UESP page (local dump, else online) is read before its work starts (OR 2026-12-15, PR place-work-reads-its-uesp-page-first).
- Every claim in a place's text about a people, custom or creature is backed or taken out (OR 2026-12-27, PR claims-checked-before-shown): "I deleted this as I don't think it is true: 'The mound people do not let strangers on their bank'."
- Crocodiles only in water: "Our crocodiles are based on slaughter fish and cannot sit on land/roofs, only in water." (OR 2026-12-27; PR crocodiles-only-in-water).
- Creature names match their look: "the 'spike ox' is clearly a triceratops!" (OR 2026-12-11).
- Wonder must be deliverable: "do we even have the ability to deliver giant people without causing issues?" No giant people or creatures; nothing that needs an actor, scale or behaviour not built and seen working (OR 2026-12-24). Each design says by which kit method or block it is delivered.
- Argonians breathe under water: "argonians can breathe underwater anyway!" (OR 2026-12-24).
- Ysan stays the stone giant (OR 2026-12-24/27, kept-destinations, a lore exception the owner set).
- The walking dead are used sparingly: "quite a lot of repetition of undead in these places ... it feels overused (overused across the province I mean)" (OR 2026-12-28; the owner approved the proposed cut whole, 2026-12-28). Undead at a place only where the lore gives the cause.
- Aunike Crown's cavern is a special burial place, no cairn reason (OR 2026-12-27). Kothringi places use sailors or ships only where the place is on water boats use; elsewhere their other crafts (metal rope, bells, stone, beads).
- The Kothringi capital is a late-game delve: "with some overworld and with a load door into the underground, with the bulk of the city being built into enormous underground caverns." (OR 2026-12-27).
- "Living Argonians do not build in stone" can be relaxed for a lore-friendly reason (OR 2026-12-24).
- Place names are grounded: "A name of ours is built from the attested words of whoever gave it, with the derivation in the record" (OR 2026-12-24; index; place-names research). "Marsh trade names come from the lore or UESP" (OR 2026-12-19).
- Economy: "Tolls, plain fish and chimes are never what a place lives by" (OR 2026-12-27 review; "this is BLACK MARSH we are talking about. Give me EXCITEMENT and uniqueness and wonder and discovery" OR 2026-12-24).
- Walking dead table: docs/design/ecology.md, "The walking dead".

## Interiors and furnishing

- Furnishing and dressing are authored per place, building and room and placed by code in one run; hand placing is withdrawn. "I just don't want to be going slowly through laboriously hand placing everything, we are getting rid of that earlier ruling" (OR 2026-12-23, index P-furnishing-authored-then-placed-by-code; memory furnishing-is-automated-not-hand-placed). Overrules "eyes and hands" for furnishing and dressing only; layout and adapting stay by eye and hand.
- "Placed the way the kit places": "Everything we place ... is placed the way the agents of the owner's city kit ... place: measure how the kit does it and do the same. A clipping placement must not be made in the first place; a test that fails it afterwards is not the answer." (OR 2026-12-20; index P-placed-as-the-kit-places; PR placed-as-the-kit-places). Free space found first from the real triangles, then put there; never a pose chosen and then tested. "I TOLD you to place things like the kit's agent does!"
- Furniture arrangements are placed, moved and refused as one group; a refusal is returned to the design (OR 2026-12-19; tools/places/furniture_kit.py).
- A room's builder authors its defining furniture by relation as it builds; code poses, fills goods and proves once (OR 2026-12-23, "Approved"; memory builders-furnish-as-they-build; docs/furnish-while-building.md in the kit repository).
- "Every interior serves a purpose for the player." "A city full of people's homes that affect nothing about what the player can *do* in their playthrough is boring." (OR 2026-12-24; index; memory every-interior-serves-the-player). Each room behind an outside door has its use and what it gives the player as a row in the place's programme before it is built; homes too many become a shop, workshop, store, office or lodging (yardsticks in place-design: homes about a fifth of a city's buildings).
- Every room is planned for what it is in the game: "Means inventory, analyse, think critically, plan, follow the interior guidance, design, and then implement" (PR every-room-hand-dressed-for-its-use; OR 2026-12-15).
- The whole place is planned before any room: "there needs to be a whole-building plan stage first. Rooms aren't isolated islands" (OR 2026-12-20, PR whole-place-plan-first).
- The room's culture is decided from the building's style first, then the lore of its people, then the person; never from race alone: "This bakery is an imperial style building in Gideon. Who works there? Are they Argonian?" (OR 2026-12-20, PR room-culture-from-building-and-lore).
- Every kind of interior, from the place records and the kit ambitions: "mansions, courtrooms, bathhouses, ships, huts, hovels, smiths, guilds, faction houses, ruins, mines, Xanmeer, caves, pirates' nests, towers, castles, kothringi ruins, root caverns, dungeons, weird underground caverns, shipwrecks and more" (OR 2026-12-20; PR every-kind-of-place-furnished). Not a fixed list.
- **A room that is bare by its use is a fault**: "This is a terrible excuse. Do not allow this except in very rare circumstances. Does Skyrim, Morrowind, oblivion leave totally empty undressed arenas or ships hold ...? I very much doubt it" (OR 2026-12-25; PR no-room-bare-by-its-use). An exception carries the measurement beside it.
- Rooms and streets are as full as Skyrim's of their kind, with patterns, not just percentages: "Your measures taken from Skyrim are super basic, just percentages ... tells us very little qualitative or interesting" (OR 2026-12-25). A bar taken from Skyrim says what is there and how it is arranged (groupings, what each kind of building has outside, what tells a story, focal points).
- Walls are designed: "The wall dressing in those images looks kind of just like bad interior design? Could do with some research on interior design for wall dressing" (OR 2026-12-24/25). Wild caves and dungeons are dressed as Skyrim's own are, not as a home.
- No plain single-colour walls: "I strongly do not like the plain orange, and would not like a plain single colour of any colour." (OR 2026-12-03; PR no-plain-single-colour-surfaces). A wall, floor or ceiling shows no open field of one colour; boards, timber, cracked mud, reed or root; panels faced as a builder of the town would face them.
- A room looks as if its owners furnished it: "An interior is furnished to look as if the people or faction it belongs to furnished it." Each owner's look is in docs/design/whose-room-it-is.md (OR 2026-12-24).
- Windows inside and out agree: "where the outside shows a window or an opening, the room has one on that wall, and a room's window has its opening outside"; a room's daylight has a visible cause; a dwelling wants a window or a smoke hole unless its kind honestly has none (OR 2026-12-03; index).
- A room's lights: never more than Skyrim: "A room never has more lights reaching one spot than any Skyrim room does: four that cast shadows, six in all." (OR 2026-11-29).
- A rug is resized only within Skyrim's own range (0.9 to 1.5), and only once moving it or swapping cannot make it fit (OR 2026-11-29).
- Floors and walls in marsh houses: "floors in marsh houses get mats, reeds and woven rugs, never fur. Argonian homes use bone, wood, shell and painted clay; silver and gold mean imported wealth." (OR 2026-11-29, room-goods).
- Rooms furnished the old way are stripped and redone by the new method, not patched (memory place-the-way-the-kit-places).
- Same headgear: "The same hat on several people is a fault only when not authored" (OR 2026-12-11; PR same-headgear-authored-or-varied).
- Who stands where at work: "people turn to face you ... as long as she's not just face planted into a wall" (OR 2026-12-11; PR facing-at-work-is-no-fault).
- Covered, open-sided spaces: "open sided rooms/areas/buildings/arcades and market stalls" are planned and placed as a room under cover and as a street at their open sides (OR 2026-12-20).
- Outdoor spaces: every place's outdoors is dressed by the interiors loop, from place-grounds, every thing placed as the kit places (OR 2026-12-20).
- A walkway is never completely blocked: "don't completely block the walkway ... the pavement/sidewalk" (OR 2026-12-20; PR streets-and-pavements-kept-free). A thing may stand on a pavement only where a clear way stays open past it.
- Built pieces meet the ground in a dressed seam along full length: "Same for Gideon curtain wall outside edge base and kit built road edges" (OR 2026-12-19; PR seams-dressed-full-length). Grass, plants, dirt or stones, varied, clear of walks and doors.
- A walkway end over a sand heap takes a short plank steps piece sunk in the ground so its top edge meets the deck; the ground is not regraded (OR 2026-12-05; PR walkway-end-short-plank-steps).
- Roads are laid by the kit's road method (kits/core/roadway.py): "the whole route settled from its centreline first ... never a piece posed on the land under it and then tested" (OR 2026-12-20).
- Kit services and signs are the owner's authored work, kept exactly: "Keep the signs that are already there btw don't replace or add new ones, I authored those deliberately." (OR 2026-12-19; PR kit-services-and-signs). Built services get a use: a trader, trainer, bed, chest, taught skill or hook fitted inside the room as the kit made it.
- An empty pitch is made up from the kit's own pieces: "You should be able to build spice market stalls from pieces in the kit." (OR 2026-12-19).
- Kit-built places: built doors and gates are kept as built: "The kit built the doors!! And put them in the right places. Do not create door headaches for me AGAIN" (MEM doors-are-part-of-their-building, 2026-12-19).
- Built things first for beds and spots: "every bed, service spot (stall, pitch, counter, station, travel stop, moored boat), room, seat, container, door and marker the place already has is given out in that order before anything new is placed" (OR 2026-12-19, cast ruling, built-first).
- Sign posts stand the owner's way: "Do the signs my way everywhere." A free-standing post has its upright by the building and its arm projecting out toward the street (OR 2026-12-04; PR sign-post-upright-by-the-building).
- Signposts at junctions and along all roads: "Every Helstrom sign carries an arm to the Xanmeer; signposts stand at regular intervals along all its roads and streets" (OR 2026-12-19); "Add signposts within the city, and lights that guide you along the paths" (OR 2026-12-18; PR street-signs-case-by-case).
- A gate stands in a wall only: "A gate is built only where a real barrier runs from one natural barrier to the next, so that nobody can walk round it. A place with no wall gets no gate" (OR 2026-12-03; PR gate-in-a-wall).
- Arrivals face the way on: "A player never arrives facing the door ... Sort it out in the skill" (OR 2026-12-10; PR arrival-faces-the-way-on). A door's arrival is its maker's spot and turn, kept with the door.
- Gideon is walled and built from the kit: "I want Gideon to be walled btw; change Gideon's place record and data ... the repo contains 'the place as data'" (OR 2026-12-18). Gideon, Castle Giovesse and Gideon South Watch come from the kit draft, not a source place.
- Cities do not clone each other: "I just don't want two cities to be clones of each other. You can mix and match some stuff" (OR 2026-12-14; PR major-cities-own-source). Donors may be shared; no two major cities take one source as base.
- Size and population are rough: "300m across was only ever a very rough estimate"; "the number of people and the radius are completely arbitrary" (OR 2026-12-14 and 2026-12-19; PR size-figures-are-rough). The cast is designed; the record follows it.
- Furnishing amounts at the first placing: "if our tool was doing what it's supposed to it shouldn't even need any 'rounds' ... place everything all in one go" (OR 2026-12-20/25; PR rooms-right-on-first-placing).
- A layout run again writes only what changed (see Cost).
- Every interior's stills are read tile by tile: "every judged still is read tile by tile ... a room is read from three views" (OR 2026-12-03). At a place's end a seeded random sample is read cold (one room in eight, one street in eight, at least three each), and a fault in the sample becomes a check in code run over everything (OR 2026-12-25).
- No stills while furnishing and dressing: "a room or street is finished by its counts and the checks in code" (OR 2026-12-25; memory).
- Measured figures for furnishing and dressing: every room of its kind is as full as Skyrim's, from measured figures.

## Outdoor dressing

- Outdoor spaces (a street, quay, square, yard) are each planned for their use and dressed to Skyrim's measured density of their kind (OR 2026-12-24/25). Gideon's quay street was too bare (OR 2026-12-25).
- Exteriors of Gideon, Giovesse and South Watch are dressed with the same loop (OR 2026-12-20).
- Insects and birds are a design choice of each place, made while it is built: "a design choice made during the build. Obviously an underwater shipwreck shouldn't have bees" (OR 2026-12-26). No requirement of a daytime insect at an arrival (OR 2026-12-26).
- Wild animals inside settlements: none; domesticated animals the place's files set are allowed (OR 2026-12-10).
- The province's benign wildlife is the ecology plan's, across the province: "otters and turtles and a whole tonne of other things are supposed to be there, locally and regionally tailored" (OR 2026-12-10). Density is higher than Skyrim's, by each cell's climate.
- Every distance carries its unit: "Nothing anywhere should be making that unit mistake." (OR 2026-12-10).
- Hostile people and creatures are never placed in or right beside a friendly place (OR 2026-11-30, PR no-hostiles-in-friendly-places). A thing the story needs hidden is further away and unseen from the place.
- Nothing of a place stands far underground; a chest is at Skyrim's depth, about 2 m outdoors, 9 m at most (OR 2026-11-30, PR nothing-far-underground).
- Fog, mist and haze stay as they are, everywhere (OR 2026-12-05; PR fog-mist-haze-stay-as-they-are). Not a fault.
- The stock chest of a merchant is hidden at Skyrim's depth (OR 2026-11-30).

## Dungeons, caves, puzzles

- **Dungeons have puzzles and physics traps**: "most of our dungeon and delve type places, including in the main quest, to have puzzles and physics traps and similar in them. Like Zelda BOTW or TOTK ... all the dungeons must be long and complex, multiroom, multilevel, drawing on dark souls 1 level design principles" (OR 2026-12-28, PR dungeons-have-puzzles). While a place is a record it is said to have them and no more.
- Dungeon design guide: a dossier drawn from Dark Souls 1 level design and Skyrim modders' tutorials, easy to find (OR 2026-12-28).
- Lair and cave rules: "Lair of the Kraken source for Marshgate Watch ... just have the agent hand design it out of a few sensible pieces" (OR 2026-12-14) (very small place).
- Helstrom's Market Cave is public; lit as a cave: "it's way too bright and harsh and over lit. Should be lit like cave interiors normally and with a few light sources" (OR 2026-12-11; PR market-cave-lit-as-a-cave). Its cave is public regardless (OR 2026-12-10).
- The Market cave's door: "if the source has the door on the front of the porch just put it there" (OR 2026-12-08).
- Trapdoors and hatches: "Measure how Skyrim does hatches/trapdoors and get it right in all respects" (OR 2026-12-08, Helstrom's safe house, a one-off).
- Sinkholes and drops: "places built down into sinkholes (you can patch the terrain) and spiralling round their sides" (OR 2026-12-24).
- Moving things (lifts, baskets, hydraulics): write only the high-level sentence now; machinery for traps and puzzles is said to be there; specifics at build time (OR 2026-12-27/28).
- Landmarks with no place get a hidden, useful reward (OR 2026-12-18; PR landmark-hidden-rewards): "Herb patch is not a good reward unless ...". Chests and containers may be most; no repeats; each reward genuinely useful.
- Shipwrecks stay shipwrecks, "made worth the dive by its seabed, a rock formation or an attached underwater cave"; up to a couple may be replaced (OR 2026-12-24; PR shipwrecks-stay).
- The Pale Harvest keeps its source shipwreck, its mast slanted out of the water, seabed patched to raise it (OR 2026-12-24).
- The D5 places: at most one friendly (a sanctuary like Ghostgate); the rest are dungeon-style, most with an above-ground and a below-ground part, all different (OR 2026-12-18; PR lethal-band-places).
- Minor places' underground size is designed per place: "somewhere with a small above ground presence can still have any size of underground presence" (OR 2026-12-24).

## Light and fire

- Built fires are lit; a pot needs its fire (see Cooking pots).
- Light inventory first: the fittings already there are lit in both senses (a paired light record and the lit form or flame), before new lights (OR 2026-12-20; PR built-in-lights-lit-first).
- Helstrom's light: "The Xanmeer is way lighter in the game than in the studio so don't put much stock in the lighting from there." Lighting is judged in the game, never from a studio view (OR 2026-12-08).
- The lighting look is not a revert: "The lighting does NOT go back to Tropical Skyrim's sky and colour grade" (OR 2026-12-02).
- Torches along paths in Helstrom (OR 2026-12-18).

## Player value

- Every place is worth going to at every level: "a city, the capital above all, holds goods for every level and purse ... nothing reading the player's level" (OR 2026-12-09; decision 0035). Nothing is levelled against the player.
- Every place gives the player a reason to enter its buildings: "otherwise what's the point of having them?" (OR 2026-11-30). The balance of indoor and outdoor services is measured in Skyrim and King of the Murkmire.
- Every interior serves the player (see Interiors).
- Early-game minor places are designed for the point a player finds them: "the higher the danger band and the further from the early main quest places the more you'd expect it to be found later" (OR 2026-12-20; PR place-useful-at-its-point-in-the-main-quest).
- A give is used, not scenery: "Lol in what way is 'a view' useful for a player?" (OR 2026-12-20; PR a-give-is-used-not-scenery).
- **Doors a player can enter**: "every building we place should either be never designed for a door ... or designed with a door. (We don't want 'closed' buildings that are un-enterable)" (OR 2026-12-09; PR doors-as-designed).
- Houses are locked as Skyrim's are: lived-in homes are owned and locked by richness; inns, tree-minder halls and guard quarters are public (OR 2026-11-29).
- Hearings and other overheard scenes have real outcomes (owner-bar, OR 2026-12-08).

## Water, ground, rocks

- The ground under a place never moves: "The ground should not have moved under Helstrom. Fix that. It should be as it was." And: "authored local ground changes were always supposed to be local patches, the full world ground was supposed to be frozen" (OR 2026-12-26). Each change of the frozen ground is a local patch.
- Ground follows the place, not the place the ground: "for that place fit work, places that haven't been built yet can be moved *slightly* ... preference for moving the elevation under them instead" (OR 2026-12-15). A built place never moves; an unbuilt one moves only slightly, never where a road needs changing.
- Relief for the whole province at once: "Relief plan: don't do per region or in stages. Do the whole province at once." (OR 2026-12-15). Contradicts the 2026-12-26 freeze above; see Contradictions.
- Road cuts near places: the lead decided on 2026-12-26 that the road cuts stay (the other choice brings back 110 buried or hanging road stones); the few things left on moved ground beside a road are set back on it (OR 2026-12-26).
- Rocks and cliffs: "agents building places are also allowed to build (and reuse, once they exist) kits for rocks and cliff pieces as required ... we need a good way of keeping track of those alongside our other kits" (OR 2026-12-24; PR place-builders-make-rock-and-cliff-kits). Every such kit has its row in the one register (`python3 -m tools.newworld.place_designs register`).
- Water and Hist pools: pools are Hist sap (see Held pieces).
- Crocodiles and wamasu: in water only (see Nordic and lore).
- A rock or cliff piece is reused where it looks right (CLAUDE.md, "How we build"; OR 2026-12-24).

## Pages and reviews for the owner

- What he wants to see: "I would like to see lots of images from the place/kit agents as they go along" (OR 2026-12-23), then "Creating pictures is not important for me, only give me pictures of they are created as a side effect of some of the work." (OR 2026-12-25). No picture is made for him or the gallery; the gallery shows only pictures the work made anyway (`~/.argonia/state/gallery/<lane>/`).
- Designs ordered by him are sheets and mock-ups only, nothing in the game until approved: map markers, the main menu, the interface's styling (OR 2026-12-10, nw-art A24 to A26). "Crucial that none of this interrupts the core work."
- Design rounds are iterated to their bars before he sees them: "your job is to iterate these rounds until whatever necessary bars are hit" (OR 2026-12-11). A choice is put down to him only from his own words.
- Map markers in bone and obsidian only; his page shows the final set, each beside the Skyrim original with what it is for and why (OR 2026-12-11).
- Every place has a map marker (OR 2026-12-11; PR every-place-has-a-map-marker).
- A walk film is for the owner to follow: first person throughout; narrated captions (where this is, what is checked, the walker's thinking, each verdict as fault or shown good); the action and movement, not the thinking pauses; "each check shown whole" (OR 2026-12-10, 2026-12-11). Captions clear of dialogue subtitles (OR 2026-12-11).
- Showcase film: high definition, a variety of times of day, measured captions, no advertising wording (OR 2026-12-10/11).
- Progress: a chart of each place to 90 per cent on one page; the figures state where work stands, every 30 minutes (OR 2026-12-25, PR progress-figures-stated-as-they-move).
- Text he reads: plain English, no process words ("the game files", "put onto the play machine", "checked and added to the main copy"); "names" is never a verb; "keep" and "hold" only literally; no "the build" (OR 2026-12-06; owner-bar "Writing").
- Numbers in words in spoken lines (OR 2026-12-11).
- Each place's text: no "what is happening" section; the economy is what the place lives on; services match what it lives on (OR 2026-12-27/28; PR services-match-economy).
- A proposal is shown with every writing rule applied (OR 2026-12-27, #166 review).
- Reviewed by cheap readers: record prose (place, region, culture) is reviewed by cheap `reader` agents, each rule applied (OR 2026-12-07). Dialogue is written once with no review (OR 2026-12-20).
- Sign-off: "I have finished my review of the reauthored places artifact, with my rulings on everything in the first section" (OR 2026-12-28): his choice on each place is what is applied.

## Working method (cloud sessions, bars, agents, budget)

- Bars: "90 per cent for the building, furnishing and dressing; 100 for everything else, meaning all he asked delivered to his standing requirements with no known gap". "The bar for the 'everything else' stuff ... I have said 100, what I mean is 100% of what I asked for is delivered. It doesn't have to mean necessarily like 'a fresh agent 100% of the time things it looks perfect'" (OR 2026-12-25; PR places-to-ninety-percent). Dressing is counted only in the dressing score (OR 2026-12-25). A place at 90 is left alone for building; under 90 is worked to 90. Authoring a minor place must be perfect (OR 2026-12-24).
- Iterate to the bar; never send work back round by round: "just set them their bars (90% or 100% or whatever depending on the work) and tell them to iterate until they hit it" (OR 2026-12-25).
- Cloud sessions for work that can run in one: "use cloud sessions for work that can be done on them ... Opus 5.6 medium" (OR 2026-12-24). Only work needing the game's files, the build machine's tools or the play machine stays local.
- Builder sessions own their dressing and furnishing: "Why do you have a local outdoor agent? Surely it could be a cloud session?" (OR 2026-12-25). A local agent finishes only places with no builder session.
- One agent per set of tasks: "instead of having like one agent per task ... one agent per set of tasks that are in some way sensible to do together" (OR 2026-12-08).
- Models: every Opus agent runs Opus 5.6 at medium effort; every Sonnet agent runs Sonnet 5.6 (OR 2026-12-23). The placing-tool agent is Opus 5.6 medium, never Fable (OR 2026-12-23).
- Memory and admission: "The build machine is not too small. STOP asking me to increase the size of it." Concurrency is managed by measured memory and processor room, never a numerical cap (OR 2026-12-15; OR 2026-12-05).
- A kit's signs and the owner's own deliberate choices are not changed by agents: "I did not. An agent did. Don't make that the key deciding factor." (MEM kit-labels-are-not-his-words, 2026-12-19). Pitch names and stall briefs in the kit repository are agents' notes.
- Scope: "Your responsibility is to deliver up to the end of main quest 7 ... not the whole game!" (OR 2026-12-25). Nothing for main quests 8 to 19 is begun without his word.
- Budget and interruptions: "Nothing stalls while he is away: the lead and the agents decide, record the decision and carry on" (OR 2026-12-25).
- Every lesson reaches the skill that owns the step: "rewrite that step, not only add new recipes beside it" (OR 2026-12-11; index F-never-cured-once-without-a-guard). Furnishing lessons go into a command and a recipe, not a state file (OR 2026-12-25).
- Do not claim what Skyrim does without measuring: "standing rule, never make a claim about Skyrim without measuring, always measure." (OR 2026-12-12; MEM never-claim-about-skyrim-unmeasured). A kit builder's statement about Skyrim's behaviour is measured first.
- Ask how Bethesda did it, measure, do the same (decision 0034; OR 2026-12-12).
- Read the whole, then iterate: "do you need to go through every room for example, or just read a random sample each time" (OR 2026-12-25).
- Rulings are read in full before work: "have it read all of them again in full (all!) ... Pass relevant ones verbatim on to relevant agents" (OR 2026-12-24).
- No re-walk for text: "A replacement of text alone needs no re-walk" (OR 2026-12-11).
- Walks: the smallest number of shapes: "Work out what the smallest number of shapes you can check is, such that you'd be reasonably confident a check of one shape will generalise" (OR 2026-12-19; PR gideon-walk-fewest-shapes).
- Walks: fight and sneak by console only (OR 2026-12-11/12; index D-walk-fight-by-console).
- Walks: a route or block made only of already-proven pieces is not walked again (OR 2026-12-12; index D-walk-routes-by-pieces).
- Walks do not check directions in game (OR 2026-12-07; index).
- Only the new shapes are walked in game: "Agent walks are reserved for new shapes/types of thing that we don't have a known-good skill for yet" (OR 2026-12-15; index W-walks-only-for-new-shapes).
- A claim that built work must be made again is challenged: "Whenever an agent claims it will need a full recheck or full rebuild of anything, challenge them on it." (OR 2026-12-19).
- Built stays built: "What I want is that stuff that's been built stays built and if I want it edited then it is edited. That's it. It's not complicated." (OR 2026-12-26; index W-world-built-once-then-edited). A change is an edit of the thing asked about; nothing built is remade from its inputs; say "the thing itself", never "rows", "stage", "key" to him.
- A wrong approach is rewritten, then used: "If the code or approach is wrong, then it *does* need a big rewrite." (OR 2026-12-20).
- Unattended means decide: "Argh stop putting questions to me, you are running unattended, decide for me." (OR 2026-12-26).
- Lanes state their score every 30 minutes (OR 2026-12-25; index).
- A place draft is a draft: deliver, get the recipe and tools right, list what remains (MEM a-place-draft-is-a-draft, 2026-11-10). Superseded for the built-place bar by the 90 rule.
- No whole redraft for a small change: apply the narrow step to committed files; whole redraft only when truly needed, once (OR 2026-11-10; MEM no-whole-redraft-for-a-small-change).
- Furnish and dress is one learned command: "we should just be able to say 'furnish and dress [place]' and it just do it" (OR 2026-12-25; MEM furnish-and-dress-is-one-learned-command).
- Kit labels are not his words (see Held and signs).
- Ask the kit repository first: "Can we directly reuse it's code? It's skills? ... Go deep." (OR 2026-12-19/20).

## Contradictions

Two rulings that cannot both stand as written:

1. The relief plan against the frozen ground. On 2026-12-15 the owner approved the relief plan "for the whole province at once" (heights about 40 m on the land you walk, 70 m in the backdrop), which changes the ground for the relief layer. On 2026-12-26 he ruled: "The ground should not have moved under Helstrom. Fix that. It should be as it was ... the full world ground was supposed to be frozen", and each authored change is a local patch. The lead's 2026-12-26 decision to keep the road cuts (ground moved near 15 places) sits between them. The later ruling should govern (ground frozen, changes only as local patches), but the relief's scope is not restated by him, so this is the one to ask him about.

2. Whether main quest destinations may be reauthored. On 2026-12-24 he wrote that the main quest's later locations and the major faction places must not be reauthored, and that Ysan stays the stone giant. On 2026-12-27 (#166) he overruled that: "previously I said don't change places that the main quest touches. I've changed my mind. Reauthor them too", with each proposal shown before and after and nothing applied until he approves the place. The 2026-12-24 line is still in the owner-rulings text; the later ruling governs. The two factions' most major places he still wants kept, and Ysan stays.

Also noted as overruled and not contradictory: the 2026-11-29 "streets and town plan by hand, not blind script" stands for layout, while furnishing and dressing were moved to code on 2026-12-23; the 2026-12-03 "no street signs in Helstrom" is overruled for direction signposts on 2026-12-18 and 2026-12-19; "the Helstrom central story" is parked (2026-12-05).

## Coverage note

Read in full: docs/rulings-index.jsonl (541 rows); docs/owner-rulings.md (2,665 lines, read in pages, relevant lines saved verbatim); story/design/owner-bar.md (572 lines); newworld/places/rulings.jsonl (123 rows). Memory: the 124 notes were read for the kit-relevant set (about 25 notes, quoted above); the remaining notes were checked by their index lines in MEMORY.md, not in full. Quest, dialogue and process-only rulings were not carried over.

- **No kit is made for one place alone** (chat, 1 January 2027): "kits should never be developed exclusively for one place. They can sometimes be primarily for one place, like for one of the major cities, but they should also always be reusable and recombinable in ways that can then be used to make multiple different places as well. ... instead of having to always be laboriously building every thing in our game, we can, a lot of the time, make things by combining kit parts in new ways, such that the variety comes not exclusively, but a lot, or in large part, from the combination of things ... when kits are extended or added, the agent working on them should always think about what's the general case for this? How can I make this kit or design it in such a way that it is flexible, recombinable, reusable in other contexts for other things that have or should have or intended to have some shared identity or shared materials or shared whatever with the thing that I'm developing." And of 30 December: "Parts of Gideon's kit can be reused for other imperial style buildings in the same region. Thorn kit similarly parts of it should be reused for other places that are authored to share an architectural style with it (or with parts of it) for consistency. The actual buildings should be different, everywhere should be unique, but can reuse things from the kit and combine in new ways if that makes sense. All kits should be flexible like this."

- **Every kit's latest score stands in the register, and a kit under 95 is brought to 95 by whoever builds with it** (chat, 1 January 2027): "Make it clear in the "system for keeping track of kits" what every kit's latest score is, make it so that whenever agents create a score for a kit then they update it in there, so that any agent coming to use a kit knows how it scores and therefore what work it needs in order to be used. If they're using a kit that scores less than 95, their job is to bring it up to 95 as well as use it (or extend it) to build whatever place they're building. Make it so this will happen without me having to ask or remember."
- **The kits are paused** (chat, 1 January 2027): "cleanly pause all the kits work for now (wrap up all current work on it and get it pushed cleanly then stop it)."
- **Two lanes go on in Codex through the pause** (chat, 1 January 2027): "You can run two kit lanes on codex (I am only pausing the others for Claude code usage reasons but codex usage is separate). Prioritise those that would be used for Truowa and for a new main quest Xanmeer dungeon (including underground areas) ... Have them push frequently in case they get interrupted"
