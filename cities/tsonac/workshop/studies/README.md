# Physical detail studies · 21 December 2026

Each image is a generated visual target. Each input was copied to a SHA-256 directory, checked before generation, then checked again against both the working source and the copy after generation. For reproduction, rebuild the frozen paths in each prompt using the listed files. Check input hashes from the repository root with `sha256sum -c cities/tsonac/workshop/studies/*.sha256`. No generated view assigns scores or establishes actual clearance.

| Study | Working assumption | Source | Wording |
|---|---|---|---|
| [Soffit](Soffit.png) | Drain stops at both pads, water stains follow seams. The long score is a proposed repair. | [Inputs](Soffit.sha256) | [Prompt](Soffit.txt) |
| [Undercroft](Undercroft.png) | Compare the dark Velothi niche and the earlier pale Ayleid rib at the same scale. In place the rib is beyond the breach. | [Inputs](Undercroft.sha256) | [Prompt](Undercroft.txt) |
| [Blind](Blind.png) | Five lines of binding, gathered lower roll, bronze-pinned corbels. | [Inputs](Blind.sha256) | [Prompt](Blind.txt) |
| [Berth](Berth.png) | Three timber treads up to the apron between two posts. The full quay also needs the cargo operation. | [Inputs](Berth.sha256) | [Prompt](Berth.txt) |
| [Fireback](Fireback.png) | Test the riveted hood, firebrick and grated return drains. Leave the inside of the fireplace free for a native workstation. | [Inputs](Fireback.sha256) | [Prompt](Fireback.txt) |

| [Market return](MarketReturn.png) | Check the same three-crested head and the woven blind together in a roofed recess. The serving sill is inside on the right. | [Inputs](MarketReturn.sha256) | [Prompt](MarketReturn.txt) |

## Review the models

[Market beam](Soffit.json) · [Niche and rib](Undercroft.json) · [Rush blind](Blind.json) · [Raft and steps](Berth.json) · [Forge](Fireback.json)

Each reviewed trial has twelve explicit pixel rectangles, a named camera, three image fingerprints per camera and findings. The paired review requires the same projection, sun, placement and dimensions for grey, colour and forced mid. It also checks that the grey and colour use the same underlying geometry. Material appearance and installation need their own checks.

From the repository root, replace Berth with any study identifier above. Use a new scratch folder to rebuild native crops. The second command validates the checked-in records without retaining any duplicate images.

~~~sh
python -B cities/tsonac/workshop/studies/compare.py Berth work/BerthCheck
python -B cities/tsonac/workshop/studies/compare.py Berth --check
~~~

## Working fixtures

[Counter view](CounterView.png) · [Sources](CounterView.sha256) · [Prompt](CounterView.txt). Inside the market return the blind leaves a gap over the sales surface. Check both the serving and the private versions.

[Sap seller](SapSign.png) · [Sources](SapSign.sha256) · [Prompt](SapSign.txt). The woven disc uses a bowl and drop. The trade register controls the eventual asset and the real hanger controls its height.

[Quay crane](Crane.png) · [Sources](Crane.sha256) · [Prompt](Crane.txt). Check the swing and block clearance against the occupied landing.

[Return measurements](MarketReturn.json) · [Private setting](CounterView.json)

[Sap disc, receiver and lamp](SapSign.json) · [Wall and swing measurements](../trade-sign/)

[Crane comparisons](Crane.json) · [Working load and path limits](../crane/)

[High Gate](HighGate.png) · [Sources](HighGate.sha256) · [Prompt](HighGate.txt). The drawing turns the stair uphill. The Tselan road arrives at the upper landing and descends towards the square.

[Quay House hearth](Hearth.png) · [Sources](Hearth.sha256) · [Prompt](Hearth.txt). The model takes the stepped metal hood from the generated study. Keep the mouth free for native cooking.

[Gate comparisons](HighGate.json) · [Tselan section](../high-gate/)

[Quay House comparison](Hearth.json) · [Cook and prep measurements](../hearth/)
