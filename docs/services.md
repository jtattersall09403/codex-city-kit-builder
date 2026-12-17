# Choosing a sign

Choose one outward-facing identity for the doorway. Give the shop its service key and board profile separately. With a standalone sign, use service_id instead of service. The pose is [east, north, elevation, yaw in degrees], in metres at the foot of the wall. Local −Y points to the street. Measure from the highest point of the ground or step below. A default mounting height of 3.327 m is a starting position. Check headroom and both walk-by sightlines after fitting lamps and adjacent shutters.

| Board | Asset | Suggested use |
| --- | --- | --- |
| shield | ReedSign | Madder and bronze for trading houses |
| round | Medallion | Dark field and beaded rim for specialist shops |
| bound | GuildBoard | Strapped oak for the quay and noisy workshops |

The two-sided emblem and board share the reference pose. Swap either mesh independently. Inspect the installed pair from both directions. Leave the service record, container, trader and dialogue to the game project.

Use [the mapping](../kits/blackwood/heraldry.py) for the full vocabulary. The ten public trader assignments follow.

| Service | Mark |
| --- | --- |
| trader-general | Scales |
| trader-blacksmith | Anvil |
| trader-apothecary | Herb |
| trader-innkeeper | Cup |
| trader-spells | Spells |
| trader-fletcher | Fletch |
| trader-clothier | Shears |
| trader-jeweller | Jewel |
| trader-bookseller | Book |
| trader-hunter | Antlers |

Keys denote rooms, a laurel denotes tuition and a lily denotes a temple. The oar, wheel and root denote travel. The tower, sail, shuttle and drop denote local institutions or trades. Use them where warranted by the story. Travellers can find a boat without a hanging sign. Suppress both fence keys. Never infer an extra shop or quest from a decorative business name.

After a survey, run the following from work/Gideon with a separate project checkout.

    python src/services.py /path/to/skyrim-argonia

The audit reads data and syntax trees only. It compares give_kind and place_give under newworld/story/data/db, npc_service and place_services under story/data/db, and TRADE, SERVICE_WORD, STATION_WORD and service_talk under tools/places. The reference revision was 178468086b13c6e84183ccf4e208deb22f32463d. Only identifiers are needed from that project. Review/services.json records known aliases, suppressed services, the choices for each local sequence and actual fitted pairs. Unknown keys fail the audit. Review the local host rules when a project changes.

To render a catalogue use a fresh output directory.

    python src/plate.py ../scratch/sign-study
    ASSEMBLY=../scratch/sign-study/atlas CAMERAS=../scratch/sign-study/views.json VIEWS=Emblems RES=1460 SPP=10 PASS=signs blender -b --python-exit-code 1 -P src/render.py

## Fit and inspect the ironwork

Use [frontage](../kits/blackwood/fittings.py) with the actual lower storey, bay width, roof form and storey count. Its hanging board and emblem share a pose. On a single storey, take support from the exposed fascia. On taller buildings use the projecting band, clear of posts and tenons. Inspect overhangs in section. A projecting tile, awning or rafter tail can cut through a plate with ample walking clearance below it.

Run the check in the built working directory.

    python src/signfit.py atlas --output Review/signfit.json

For each board [the checker](../review/signfit.py) transforms surrounding render triangles into the mounting plate frame at both detail levels. It tests the foremost surface under four through-bolts and fifteen additional sample points. Positive offsets indicate a gap, negative offsets indicate penetration. The working tolerance is 6 mm. A second set of probes checks for obstructions across the hanging board. Missing support, a scaled bracket, overlapping paired emblems or a failed probe block the build. Inspect the underside, neighbouring timber joints, roof and corners between sample points. The check cannot establish structural capacity, identify the intended substrate or verify readability.

The independent Madderbank example tests five signs on a rotated street. See `survey/site.json` for unresolved board ordinals and `Review/signfit.json` for individual measurements. In Gideon consult the [motif record](survey.md#look-up-a-motif) before using any specific house mark. In Gideon the bathhouse uses the original raised tankard on a round Medallion. The Company uses the raised sail and star on ReedSign. The ordinary kit also uses these original marks.

## Paint the oak

A generic inn or trading house gets a common brass emblem. A site may select a local painting through its own registry. MarkTopal is an optional Company cog insert for GuildBoard, separate from MarkSail. Pair it at the same pose as GuildBoard in place of an existing pair if explicitly selected. No painted insert is installed in Gideon. The fish and cup is retained as an unused material example. Read the [dossier assignments](../cities/gideon/motifs.json) before placing them elsewhere.

The [paint generator](../kits/materials/signpaint.py) takes vector masks in centimetres from [heraldry](../kits/blackwood/heraldry.py). It makes two variants of each drawing on one native 2048² texture sheet. Each board gets its own grain and abrasion on the two faces. The upper and lower rows are independent. Column zero is the cog, column one the fish and cup. Each quadrant spans 860 mm. Exposed paint sits inside the padding. The rim is ochre, the ground is pale, the ship is blue and the cup is red clay. Colour names in the drawing select pigments. They do not set the optical response of the stock.

In a prepared workspace regenerate the material before packing meshes. The normal build performs these steps. Use a fresh build directory when changing dimensions or replacing artwork.

    python src/signpaint.py
    python src/finish.py
    python src/native_maps.py

Check the contact of the full-height boards under both lips, read both sides at hand distance and across a street, then recheck the distant version. The quadrant UVs are already normalized. The exporter flips V and orients the tangent normal for Skyrim SE. Test the shipped DDS mip chain. If an emblem looks like cast metal on a painted sign, inspect the grey version. The colour boundary should disappear and the seams should remain. The carved tower panel uses the opposite test, with the leaf profile retained in grey.

When counting cost include the hanger, shared backing, both faces, the arm and its plate. Compare effective screen size, triangles and submitted material sections separately. Keep the board, emblem and actual game banner distinct for replacement. Verify the ownership record again after adding another shop using the same service.
