# Thorn and Fort Thornmoth · approved composition plan

![Owner-selected overall composition, 440bac5c](../concepts/overview.png)

**The owner's selected composition above governs this plan.** [Immutable source image at 440bac5c](https://raw.githubusercontent.com/jtattersall09403/codex-city-kit-builder/440bac5c54587fc5f20f8fdee63db099e572960f/cities/thorn/concepts/overview.png). The local image is byte-identical: Git blob `09c9da059e08bb101722ef9d52effb0b3e96e0f4`, SHA-256 `bd4af5a04994cadda92fc991abfbcf04f7515ff9fadc53df4ace2af876db5f39`. The former district-study is retained as design history. Its more axial layout and smaller palace no longer control the proposal.

Additional authorities: [merchant street](../concepts/merchants.png) for the joined amber-gable row, fountain, rill, undercroft and climb; [daylight market](../concepts/day-market.png) for muted, rain-worn costly surfaces; [inlet](../concepts/inlet.png) for southern approach to the gate; [rain-inlet](../concepts/rain-inlet.png) for the hill fort's separated position. See [owner brief](../CONCEPT.md), [ownership and services](../authority/) and [latest measured merchant sample](../research/Physical/merchant/landing/).

## Replanned district and measured massing

![City massing generated from the new measured parcel and skyline data](massing.png)

This is a procedural massing diagram in proposed metre dimensions. It establishes relative positions, height hierarchy, bounding forms and street density. The rendering has illustrative roofs, windows, planting, water, cargo and weathering; these details still require the actual workshop kits, independently measured collision, room programme and visual review. The sky and material colours here are for plan legibility.

![Fresh generated aerial development study conditioned on the exact owner image, revised measured massing and daylight material reference](development-study.jpg)

**Generated development study** — see [prompt, input hashes and inspection limitations](development-study.txt) and [verified preflight massing image](development-input.png). The live source was overwritten during generation; the tool supplied no source digest, so the exact model-ingested revision is qualified in the receipt. The generator developed the first revision of this massing; the subsequent measured revisions enlarged the actual tier plates and pylons, incorporated the conservative setback rectangles, and relocated the public stone hall to the east shore. Its ornate architectural profiles, surface detail and canopy density show what still needs building. Precise parcel limits, street widths, surveyed shore and routes come from the measured plans.

![Eastern cluster from the same measured allocation: StoneMarket's curved roof, existing watergate, stilt deck, bridge and island quay](eastern.png)

![Fresh eastern cluster generated development study, based on the measured eastern camera](eastern-study.jpg)

Generated development study with [verified immutable actual camera input](eastern-study-input.png) and [prompt and inspection receipt](eastern-study.txt). Ornate curved Tsonac-influenced stone roof, sunburst, inset jade bands and damp base detail are targets. The generator turned the hall portal toward the wall; preserve the actual internal approach and correct portal orientation in construction. It has altered wall profiles, court furniture, some roof and step details, and symbolic decoration: retain the measured plot/grade/route and exact authority dossier. It does not author a new opening through the curtain. The proxy and generated study were opened and inspected in all twelve native-resolution planning cells: [upper row](eastern-review/row1.jpg), [middle row](eastern-review/row2.jpg), [lower row](eastern-review/row3.jpg), [correspondence and measured-scope observations](eastern-review/matches.json). These are planning comparisons; the twelve physical grey/textured passes, clearances, materials and far/mid checks remain required at their relevant subjects.

The eastern view verifies the revised spatial relationship in proxy massing. The hall roof is above the curtain and directly behind the reed row beside the watergate. The lower façade is screened by the defensive wall. A carved upper stage visible from the quay, joining hall to the inner LowerRim lane and covered market court, must be constructed and checked at player height. Keep the existing watergate as the route onto the stilt walk; no unexplained second opening.

![Regional massing, showing the separated western hill fort, city and connected field routes](regional.png)

The fort stands on its own measured western rise, outside the city boundary. Its road enters the old western toll; the city and the fort remain separately accessible and playable. The terrain image shows the actual land outline with simplified grade massing. The [terrain proposal](../terrain/revision/) contains the measured relief trial and its approach/path evidence. The 159 m historical marker separation is not a radius or a fort siting target.

![Regional ground plan and authored waterways, field paths, city and fort](plan.png)

![Detailed city ground plan: occupation, planned open space, joined envelopes, quay and merchant reservation](district.png)

The current source of truth is [district.json](district.json) (also [blueprint.json](blueprint.json), an identical compatibility export). [district.py](district.py) authors the footprints, programme and exact spatial assertions; the [charts](chart.py) and [massing renderer](massing.py) both consume that data. The compact historical blueprint remains recoverable in Git history. All new work should read these current files.

| Measure | Immediately preceding district | Revised |
| --- | ---: | ---: |
| Mainland width | 155 m | 155 m |
| Mainland bounding depth | 134.8 m | 134.8 m |
| Mainland footprint | 13,751.36 m² | 14,432.86 m² |
| Mainland, bridge and island combined | 15,709.86 m² | 16,391.36 m² |
| Enclosed plot ground area | 7,488.81 m² | 8,098.26 m² |
| Streets, courts and public ground | 7,280.60 m² | 7,351.26 m² |
| Wall | 940.45 m² | 941.84 m² |
| Envelopes / named blocks / public spaces | 64 / 45 / 51 | 64 / 45 / 51 |
| Additional eastern stilt deck (separate category) | Illustrative | 255 m² |
| Palace occupied podium | 291.1 m² | 462.02 m² |

## Architectural and public-space authorship

- **The upper city:** the palace is an occupied three-tier architectural block, fronting the hearing apron at +19.2 m. Its 462.02 m² podium supports a 299.43 m² upper gallery and a 179.28 m² apartment tier with roof courts. Two broad golden-tipped pylon envelopes establish the skyline (+37.9 and +42.1 m). Keep the existing measured view target (-66, -52, +31) within the front pylon face. A lower screened tail occupies the awkward rear wedge. Final stairs, bearing, roof access, actual courtyard enclosure and internal purpose remain design and assembly tests. The hearing apron, route to Riana and separate Vicecanons access remain public. Stair alignment is off the market centre and retains the explicitly landed 96 rises. The lower eye should see the stair and palace through a real overhead arch.
- **The merchant quarter:** MerchantHall moves from its old south-west parcel toward the physical trial's location, in the parcel formerly allocated StoneMarket. Keep the amber crossed gable, crowded swept tile runs, shops and access along the bend, carved jade-spout fountain with integrated seats and curved rill. The purple hatch on the plan is the actual tested court/sample footprint, retained in the original measured coordinate frame. The nine affected uses remain assigned and must be physically reconciled with the new parcel divisions: Canal04Return1, Canal11, Canal26, Canal27, GableRow, Market, Petitioners, StepsWest and StoneMarket (the initial conflict ledger used StoneMarket's former lot). Its tested clear span is 1.15 m, its actual mesh evidence is in [widen.json](../research/Physical/merchant/landing/widen.json). The proposed MerchantHall envelope still overlaps the reservation. The four conservative lower and upper rectangles drawn from the actual sightline experiment are retained in the JSON, with their original cap heights, minimum view gaps and the explicit Canal26 allowance. In the massing these four rectangles are shown alone as low occupied masses and provisional residual courts. This is a relocation experiment, and the actual curve, rill, nine uses, room depths, support, route and views require a new assembled test before final acceptance.
- **The market:** put the flowering planted stele east of the stair axis, at (-57.5, -117.5), leaving the ascent and Cardruhn stall clear. The measured stele circle radius is 2.65 m; its separation from the actual merchant trial footprint is 1.3606 m. The open market contains the planted marker, trade pitches, sheltered scales, clear approach and demonstration apron, with surrounding occupied fronts. Routes around the marker connect the southern approach, merchant bend, shrine and the stair.
- **The old imperial keep:** retain western stone keep, tiled Imperial courtyard and Nine worship, toll, forge court, attached service rows. The Hist remains on the approach side outside the curtain, with the separately protected trunk reserve. The [road evidence](../terrain/revision/) gives a 131.77 m fort-to-toll connection including a 69.84 m exterior segment. The city's own old keep cannot substitute for Fort Thornmoth.
- **The shrine quarter:** the eastern pool and stepped devotional precinct gather ConclaveOne, Votives, SaintRoris and its return around three blue crowns and a gold dome. All four cap footprints fit inside their hosts. The local styles in this draft are architectural envelopes for regional Dres, Velothi, Tsonac stone, tile/timber and poorer reed runs. Fit detailed profiles and carvings using the actual approved studies and measured kit pieces. Exact ritual functions and heraldry are governed by the authority dossier.
- **The waterfront:** the owner image places water along the foreground. The surveyed southern shoulder carries the Coldbrine road and saltrice supply; retain it and do not flood that dry access. Move waterfront elements to the genuine eastern channel. The broader south-east frontage stays occupied. The intermediate proposal put StoneMarket there, 42.89 m from the stilt deck and 38.23 m from bridge. The [measured alternative comparison](alternatives/shore-hall.png) showed why that missed the composition. **Move StoneMarket to the actual eastern bank** in the united former main/return apothecary parcel, with a 14 × 7 m hall at (-21.61, -76), angle 75°, minimum plot margin 1.2675 m, 3.4175 m from the stilt deck and 10.1658 m from bridge. The 1.2907 m spacing to LowerRim gives a connected public approach; a 2 m-wide reserved line travels 31.1528 m from hall door via LowerRim, WeighYard and the existing WaterGate to the stilt walk. No new gate. The lower hall floor is +2.4 m, actual surveyed revision ground under its footprint +0.2286..+0.6721 m; build the 1.7279..2.1714 m raised structural podium without filling water. Target roof +13.4 m rises 4.06 m beyond the proxy curtain top. Attach a low 23.1 m² storage/sampling range to its west side and author the 148.48 m² remaining open court as balance and rain-water yard, porter bench, drip drain, plus 10.33 m² of public route easement; the geometry partition matches the whole 279.91 m² plot. A measured 3.9 × 2.6 m covered balance and 1.9 × 0.6 m fixed bench have a reserved 1.7 m approach from EastWalk clear of the two fitting outlines. The actual counter and seat usage still need clearances and functional tests. ResinShop keeps its identity, sales, lab and authority and receives the old southern StoneMarket parcel, divided into a 117.71 m² shop and joined 125.13 m² lab/return with a 15.29 m party wall. Their public frontages are 6.64 and 25.74 m. Canal14 retains the original moved reed-house assignment. See the [exact alternative and earlier failure receipt](alternatives/shore-hall.json) and [replay source](alternatives/shore_hall.py); its pre-relocation input is [archived](alternatives/shore-base-district.json). The eastern bank carries a dedicated 255 m² deck seam from the north edge of the bridge, with four adjoining stilt bays and a 2.6 m continuous inner walk. The stilt bays are service/residential annexes of existing Canal17, Canal18, Canal23 and Canal16 identities; their existing ground plots remain assigned. Real foundations or piles, river depth, water approach, skiffs, door width, walking and interior registration still require measurement.
- **The island quay:** retain the long east bank and separate quest/public berths, boatman arrival, House Ulvarys counting-house and route to its berth, granary/porters, hide yard, connected bridge and continuous authorised quay. The two protected berth reserves touch the public footprint and terminate over water. The watergate connects through the 6 m-wide bridge to the public arrival.
- **The streets and landscape:** maintain joined plot envelopes, party walls, attached returns and meaningful entries on both ends of occupied blocks. All 51 open spaces have named purposes, a surface and a focus in the JSON. The extended southern/eastern ground is assigned to parcels or authored paths/yard space. Iterate all residual corners, roofs, stairs, drains, light reaches and actual frontages in 3D. The [saltrice network](../fields/) preserves all plots, water controls, connections and crossings, linked to the Coldbrine approach. It remains a continuous authored landscape with its own work subjects.
- **Custody and functionality:** preserve all 48 city building identities plus the separate fort roles. Returns inherit parent custody. Check House Ulvarys, Xeech-Leel, named inhabitants, faction rights, ascents, law and public uses in [authority](../authority/). A massing colour or fabric is not a faction banner. Do not infer new ownership or heraldry for roofs or annexes. Every enterable envelope needs a measured matching room programme, static dressing and verified native or authored functional reference handoff.

## Measured plan review

The 16,391.36 m² total is partitioned into 8,098.26 m² plots, 941.84 m² walls and 7,351.26 m² of authored public ground. The independent set-union and summed-area assertions accept less than 0.00001 m² of uncovered or double-counted ground. The public union survives a 1.2 m inset as one connected component; every parcel has at least 5 m summed contact with public ground and every gate joins the connected public footprint. The eastern deck is accounted separately, four adjacent bays and contiguous 2.6 m walk connecting to the bridge. The relocated StoneMarket and ResinShop footprints conserve the previous parcel union to 2.2e-14 m² and all 48 roles, 64 envelopes and 51 named public spaces. The protected court, roads, fields and original curtain remain unchanged. The exact 2 m-wide hall-to-deck horizontal band fits inside the hall parcel, public spaces and deck walk and has no wall or reserved court intersection. Real body, grade, stair and collision checks remain owed. The optional new postern quantified in the alternative report is not part of this adopted geometry. All known saltrice plots and separately measured fort rise remain outside the curtain. All skyline crown and pylon envelopes have plan bearing on their measured host parcels or terrace plates. These are horizontal mathematical checks, not a proof of usable room entry, collision, full-volume support, mesh alignment, body clearance, navigability or material quality.

The primary image's 4×3 correspondence at this planning scale has the following concrete reading. These are full-massing observations; the physical kit still needs the Gideon native-resolution grey/textured comparison at each subject and cannot receive a grade from this table.

| Owner composition cell | Current massing / intended feature | Remaining work |
|---|---|---|
| Top left | Separate old west quarter; detached fort visible in regional view | Fit real hill and fort skyline, old keep enclosure |
| Top inner left | Dense high attached terrace runs | Authored backs, parapets, door levels, draped shade |
| Top inner right | Broad nested palace and paired pylons | Actual frame, ornate profiles, rooms, stair, view rays |
| Top right | Eastern Velothi skyline over real shore and long quay | Three blue crowns, gold dome details, tall joined facades |
| Middle left | Keep, merchant bend and west joined blocks | Real arch, amber gable, proper courts, fences and drainage |
| Middle inner left | Merchant bend, offset ascent | Fit actual fountain court and all nine uses; verify landing |
| Middle inner right | Planted market marker and step approach | Built stele, trade, sightline and clearance |
| Middle right | East shrine, carved hall beside watergate and outside stilt row | Upper carved hall stage, actual openings, terraced walks, gate dressing |
| Bottom left | Southern field network and western arrival | Keep routes clear; actual wet earth/rice irrigation detail |
| Bottom inner left | Lower curtain, gate and densely occupied street frontage | Built fortified arch, thickness, untidy stone-and-mud detail |
| Bottom inner right | Broadened inhabited southern frontage and actual dry shoulder | Joined apothecary lab/market front; regional carved stone; dry and muddy route |
| Bottom right | Eastern joined stilt row, bridge, long quay and boats | Real deck height, pilings, bridging, shoreline and boat access |

The rendered location of features necessarily varies with the surveyed terrain: the reference's waterfront spans the foreground, while the true southern route is dry and the stilt row belongs to the east. Keep that connected dry approach. Frame human-height views from actual public paths and render the east channel from the southeast to judge the relationship between the waterfront hall, stilt row, gate and quay. The main comparison at the next city-scale revision should use the same city camera and the owner image, with a separate regional view to prove fort separation. In the current massing the two palace pylons now read separately, but their depth and visual separation must be made stronger as the actual stock is built. The lower streets still require varied connected frontages, occupied arched approaches, raised thresholds and closely authored public-space complexity. The newly relocated hall achieves the owner-selected waterfront clustering in the city and eastern cameras. Its actual sculpted profiles, upper stage and gallery remain to build. The stepped shore hall, stilt row, retaining fabric, field drainage and bridge details are geometry tasks; this proxy supplies only a bounded draft. No subject earns a 90% score from this plan or its generated study.

## Second allocation fit repeat · 21 December 2026

[Exact repeated physical mesh and revised allocation contacts](alternatives/shore-wide-fit.json) use district SHA-256 `69fb6cabcd474f40b7e0d7dd067361ce8b4fd0e7c27671b59d88b30cd69c8fc1`. The identical 574.1648 m² actual sample and 694.9625 m² conservative reservation remain inside land and city, clear all protected ground, with zero changed reservation area. Shop projection unchanged. All four setback envelopes and sampled terrain target bands remain clear. The eastern hall now has 279.9085 m² free of the trial footprint; the remaining eight use overlaps are unchanged. Real support, rooms, access and use placement remain to build.

## Next executable experiment

1. Carry the measured merchant trial frame and nine-use ledger into the new allocation. Preserve the full 1.15 m shared view aperture and the current measured ray/route evidence under all four occupied body boxes.
2. Author each adjacent plot on both levels, with actual setbacks and stepped shop backs, keep the arch and fountain, close the 1.615 m landing change, fit all doors and retain every displaced service. Test the Vicecanons and Canal26 setbacks and stair and pylon targets from both mesh streams.
3. Build the full route and reduced working court with actual kit pieces. Check geometry, collision, standing eye band, body-box access, light socket placement and near/mid/real transition. Render the same lens grey and textured, as well as ordinary daylight human-height reverses. Generate and inspect conditioned studies and actual twelve-cell close crops per workshop rules.
4. Validate the revised terrain intersections and real door grades before fixing the shell layout. Verify the whole revised district with actual assembled geometry and each outdoor space's focal dressing. Reassess any earlier subject whose scope is changed; this plan does not change previously measured L1 sample assets or award credit to any level.

From the repository root, using the workshop dependencies:

~~~sh
python cities/thorn/blocks/blueprint.py
python cities/thorn/blocks/test_district.py
python cities/thorn/blocks/alternatives/shore_hall.py
OPENBLAS_NUM_THREADS=1 python cities/thorn/blocks/massing.py
python cities/thorn/authority/check.py
python cities/thorn/fields/test_network.py
python cities/thorn/terrain/revision/test_relief.py
~~~

[Permanent progress register](../progress/) · [Current status and next work](../STATUS.md)
