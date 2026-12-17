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
