# Thorn visual source recovery

Read-only investigation at workshop 9ed62306d6c654a9c3a66b9629b9901fdc077b4f, Argonia integration 2d8c1e3 with main ba5dc3a. Paths below are relative to `cities/thorn` unless noted. This is provenance and direction only, without a new image comparison, asset license determination or quality credit.

## What survives of the owner's originals

[First concept commit](https://github.com/jtattersall09403/codex-city-kit-builder/commit/93683db66945b5084a1b6ea60fbb905d2c945c5c) calls the change “Preserve six new Thorn concept views and their prompts for owner review”. Its six added pictures are harbour, overview, merchants, market, reed and west. `CONCEPT.md` under Waterfront and Sources explicitly ties the initial harbour study to the owner's three Dunmer city sketches, Velothi montage and carved stone hall. [The original prompt](https://github.com/jtattersall09403/codex-city-kit-builder/blob/93683db66945b5084a1b6ea60fbb905d2c945c5c/cities/thorn/concepts/harbour.txt#L1-L4) maps positions. The descriptions below reflect the prompt's interpretation, including its own additions. They are not a new inspection of the five original images.

| Original input | Surviving account | Appropriate comparison |
| --- | --- | --- |
| 1–2, Dunmer sketches | Buff and oyster battered stucco, dark banded rims, low tapering towers, connected terraces, inset nested ogival portals, triangular incision, roof gardens and exterior stairs. The prompt also attributes a low gold dome to 2. | Use the plaster section, thickness of the reveal and load paths in daylight. Keep high roofs and crests selective. A particular terrace polygon or domestic ceiling is not established. |
| 3, Dunmer sketch | Tall pale sloping curtain, arcaded bridge and low working houses at the water edge. | Judge scale hierarchy and contact with older fabric. Retain the approved quay and surveyed access. |
| 4, Velothi montage | Centre singled out for tapering polygonal sanctuaries, stepped shoulders, blue-green bronze-ribbed crowns, narrow openings, external stair around a drum. The prompt also cites Old Mournhold and Almas Thirr. | Check the actual crown and radial section. Keep devotional, teaching and domestic spaces different. |
| 5, carved stone hall | Dark stepped stone, corbelled arcades, curved hall front, carved piers and projecting heads, turquoise accents, flowering vines. | Apply at the market, terraces and wealthy public fittings. Keep reed and timber traditions in their own right. |

I did not locate the original five binaries, a panel sheet, filenames, hashes or an author/license record for those originals. Local workshop history is shallow. I checked the current tracked trees, GitHub changes around the first concepts (the initial commit and the adjacent history through approved pin 440bac5c), and issue 1 comments for relevant attachment references. The three `research/Physical/reed-stilt/*-reference.jpg` files are controls for overview, reed and day-market as shown by `inputs.json`. No basis to label them uploads. The absence of originals in these checks does not establish that they never existed elsewhere.

## Available study inputs

Use the actual local PNGs. `concepts/harbour.png` directly follows all five inputs. Keep the owner-approved `concepts/overview.png` at [440bac5c](https://raw.githubusercontent.com/jtattersall09403/codex-city-kit-builder/440bac5c54587fc5f20f8fdee63db099e572960f/cities/thorn/concepts/overview.png) as the master for composition. `overview.txt` refers to an attached study. `CONCEPT.md` records the first aerial, harbour and actual `research/Physical/L1-01/Forecourt-0.jpg` as inputs to merchants. Harbour and that aerial also fed reed. Market drew from harbour, merchant street and first aerial. Day-market reworks market in daylight. These all count as generated targets. `concepts/inlet.png` covers southern access and `concepts/rain-inlet.png` only the distant fort. Avoid importing the compact land layout from `reference.md`, `study.png` or `concepts/district-study.png`.

| Subject | Controls in addition to the approved overview | Actual workshop witnesses under research/Physical |
| --- | --- | --- |
| Dres wall and ordinary household | harbour, day-market plus most recent study from dres-section as an iteration record | `dres-section/bay-20261221/game/Control-0.jpg` and grey pair, earlier `dres-section/stone-20261221/hook/Control-0.jpg`. Prefer a newer actual matched room if available. |
| Velothi | harbour and overview, separate temple silhouette at right | `velothi/front-near.jpg`, `velothi/front-grey.jpg`, `velothi/roof-near.jpg` and historical `L1-01/Indoor/HomeThorn_SaintRoris/Service-0.jpg`. `velothi/study-original.png` is a generated study. |
| Local carved stone and glazed merchant hall | harbour, merchants, market and day-market | `merchant/combined/street.jpg`, `street-grey.jpg`, `water.jpg` in that directory and `palace/tier/crest-grey.jpg`. |
| Reed and timber | reed, day-market and ulvarys where relevant | `reed-stilt/Canal17-walk-near.jpg`, `Canal17-walk-grey.jpg`, `stilt-join/joint-near.jpg`. |

Recomputed SHA-256 for the concept PNGs at this checkout

```
52b3847cc94d8633940b002b50977acb5d2ffcd52b88d72fa9cd3183465ed9b4  cities/thorn/concepts/day-market.png
bcbb2c13fde397189aaa3239c390d85a9ef6132b0c5c6b150b524e8f13c16583  cities/thorn/concepts/district-study.png
8e58e97f460e72fa8e81d240e8c611e8e9494239fd463c4a0efeb43c5fa436f5  cities/thorn/concepts/harbour.png
ed843542fc2dc36f5039ae5cfa5ab3a3f08747a1c36b8d9e58c7ef234eacfec5  cities/thorn/concepts/inlet.png
2010325a75c5b45cc0d6ba7ee3c5fe447190211c9e927298508d3677eb9793bd  cities/thorn/concepts/market.png
faa1ee843b5ae73678a33c3892201090002c7fdcca08d578dd5716867caecdf8  cities/thorn/concepts/merchants.png
bd4af5a04994cadda92fc991abfbcf04f7515ff9fadc53df4ace2af876db5f39  cities/thorn/concepts/overview.png
acd46c6a5293560921f43fe350088b1b6b9297588fc5c41d97cec9c248c90161  cities/thorn/concepts/rain-inlet.png
76bab96e151cbc975f5d3ee6073a99f75bb1ebe90b585176f6ecc3f174fef2bf  cities/thorn/concepts/rain-market.png
0c5b08cfd1957d42061780372856a80723330ba730d67209604c9ac3349d3732  cities/thorn/concepts/reed.png
b966f5bb3e154113930208488fb5534d792652b4b40da2b79e547c5849d15e90  cities/thorn/concepts/ulvarys.png
d9e517237642ba5332972123d7c5519e6b916c9cf5419dbd80d73afd37d6965c  cities/thorn/concepts/west.png
```

## Boundaries of the evidence

- `evidence.md` registers public ESO Dres House, Farmhouse, Kragenmoor, Stormhold, Stillrise, Lilmoth and an Ebony Flask interior. `CONCEPT.md` links Tamriel Rebuilt’s [Dres discussion](https://www.tamriel-rebuilt.org/content/state-house-dres), [Old Mournhold](https://www.tamriel-rebuilt.org/content/december-2023-art-and-assets-update), [Velothi reference](https://www.tamriel-rebuilt.org/content/poison-song-teaser) and [Murkmire](https://forums.elderscrollsonline.com/en/discussion/424620/datamined-murkmire-loading-screens-and-locations). These are separate external analogues, with no verified one-to-one match to the uploads. Historical notes describe the images. External files were not downloaded or re-reviewed here. No evidence of redistribution rights. Use original kit geometry, artwork and textures. Do not import outside pixels or protected game assets.
- The game dossier `story/design/world/regions/arnesian-jungle.md` lines 41–57 and 77–91, `story/lore/thorn.md`, `story/lore/regions/thornmarsh-and-east.md` and `docs/research/new-art/foreign-and-remnant.md` §4.3 govern people, history and working arrangements. Keep ancient Cantemiric heritage distinct from living Dunmer ties to Tear. Dres organisation supports a working estate court, processing and controlled access. It provides no unique household wall section. See `CULTURAL-IDENTITY.md` for the project’s original construction proposals.
- Argonia `docs/owner-rulings.md` lines 2087–2115 and `newworld/places/tsonac/design.md` give the Tsonac stone reference. Its use at Thorn follows the project's selective regional interpretation. Thorn keeps a public field Hist. Owner ruling around line 2320 prioritises building style, local people and the individual in that order over race alone. Preserve current roles, privacy, banners and native interactions from the authority and integration inventories.
- For immediate work, include the strongest surviving generated derivative appropriate to the subject alongside the exact approved overview and actual current renders, recording input provenance. Never claim that a new study directly uses the originals unless the original files become available. If recovered, preserve individual source identifiers, contributor, dates, hashes and use permission separately. Existing derivative and public material cannot independently certify direct visual fidelity to an absent original.
