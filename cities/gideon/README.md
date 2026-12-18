# Gideon · exterior in progress

The single survey reconciles the four illustrated compass panels with a north-up map 600 metres on each side. The wall, paired towers, south causeway, western working harbour, separate Saxhleel water district, arena and civic hill follow the painting. The secondary written town programme supplies compatible functions. Its wider extent and open-city plan do not override the supplied map and walls. Giovesse occupies the northeastern rise. South Watch is southeast.

[plan.json](plan.json) records the original inputs in pixels and metres. [land.py](land.py) resolves roads and heights. [district.py](district.py) assigns buildings and infrastructure. [streets.json](streets.json) orders attached plots. [spaces.json](spaces.json) records ground use. [Research](research) contains architectural and cultural reference links. The actual city is generated from this source. The original illustrations are excluded.

The exterior inventory includes residences, public buildings, fortifications, Twyllbek remains, moored craft, the bathhouse, a smithy, marsh dwellings, roads and bridges. Review every instance and ground parcel. The nearest-centre ground partition is provisional. Check road grades, service courts and pavement edges. Open design work includes detailed occupation-specific architecture, surface wear and attached growth, aerial comparison, route repairs and runtime validation.

Separate interiors are being built for enclosed spaces with load doors or hatches. See the [survey](../../docs/survey.md) for the function, fixed structure, object reservations and validation still required. The programme includes matching unfurnished rooms, multi-storey buildings, cabins and a researched multi-room dungeon under the Giovesse hatch. [Research index](research/underground.md).

Run the [root commands](../../README.md). Do not install the survey output directly.

## Study style

Lead every generated study with this paragraph through `study_prompt.py --place`. Change the wording only with the place record.

> Gideon, an Imperial provincial town in the mangrove lowland of Black Marsh, Tamriel: Nibenese and Colovian Imperial building of fired red-brown brick with stone dressings, round arches, pilasters, low-pitched clay pan-tile roofs and dark oak framing, behind a grey Imperial stone curtain with paired towers; two centuries of damp, moss, root growth and patched repair; wet red clay and brick paving underfoot; broken Ayleid white-stone stumps reused in places; Lukiul Argonian townsfolk beside Nibenese-descended families; Saxhleel reed, mud-plaster and stilt building with woven screens and boardwalks only at the water district; humid subtropical swamp light with mangrove, cypress and palm, never northern European half-timbered streets, Gothic spires, snow or Nordic carving.
