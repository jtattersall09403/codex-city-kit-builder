# Tsonac physical stock

[Registry](../../../../kits/arnesian/stock_arnesian.py) · [Cost and socket report](report.json) · [Pack checks](check.py) · [Unit tests](../../../../tests/test_arnesian_stock.py)

## Build

From the repository root, use a fresh output directory. The following command takes prepared material directories containing `index.json`, colour, tangent normal and roughness PNG files.

```sh
python -B kits/arnesian/stock_arnesian.py work/TsonacStock \
  --materials work/Stone/materials --mineral work/Stone/patina3/materials \
  --soil cities/thorn/soil.json
python -B cities/tsonac/workshop/pack/check.py work/TsonacStock
python -B -m unittest discover -s tests -p 'test_arnesian_stock.py'
```

For geometry only, run `python -B kits/arnesian/stock_arnesian.py work/TsonacStock`. This uses the repository scale table. The same script runs as `src/stock_arnesian.py` in a staged site with its shared Python and C++ sources. A staged site needs either `materials/index.json` beside `src` or an explicit materials path. The full run links source PNGs, so the prepared folders must remain available to the viewer. The mineral override supplies basalt, freestone and patina. Malachite and iron red both use freestone storage.

The optional soil recipe is copied with a leading rule matching just the eleven exhibit names. This selects Tsonac for all 42 placements in the shared export planner. Set `SOIL_PLAN` to the absolute path of the output `soil.json` for coloured export. Eight fields in the adjacent `soil-sources.json` align runoff with the market and gate heads, piers, flank joints and sheltered service door. The clean atlas stores geometry and UVs. Separate [transfer tests](../stock-transfer/) handle game files.

## Use

Call `stock_arnesian.register(lib)` to extend an existing constructor dictionary. All keys start with `Tso`. A case-insensitive duplicate fails before any insertion. The registry supplies independent fixed parts, including both crank stands within the crane, the sign receiver, the separate wall lamp and the empty native station bays. The native sign beam, disc pair, chime, cooking pot, forge appliance, vegetation, test walls and measurement gauges stay out. Terrain-dependent shore foundations and the bypass require their own location and bed survey.

The sample layout uses a 16 m display grid. Each row in `atlas/city.json` contains key, X, Y, Z, yaw in radians, group and three scale factors. Group origins and conservative bounds are in display coordinates. Piece bounds and socket rows are local to each static. Each socket row contains role, X, Y, Z and yaw. A repeated role is intentional. Coordinates are metres with Z up. The layout illustrates eleven independent assemblies. Its origins have no world registration.

The joined market and private room share fitted weathered piers, central head, two flanks and their separate cap pieces. Both place a single fitting against the right return’s screen socket. The dry stone entrance keeps its own simpler collision. Individual study losses remain with the damaged variants. A different stock key also changes deterministic surface wear.

## Measurements

| In the display | Pieces placed | Near triangles | Mid triangles |
|---|---:|---:|---:|
| Market | 13 | 37,594 | 6,226 |
| Privacy | 13 | 38,068 | 6,274 |
| DryStone | 3 | 7,236 | 1,144 |
| Screen | 1 | 5,200 | 940 |
| Gate | 4 | 16,459 | 3,944 |
| Buried | 2 | 9,493 | 3,150 |
| Forge | 1 | 9,709 | 2,058 |
| Hearth | 1 | 7,087 | 1,270 |
| Crane | 1 | 35,243 | 6,194 |
| Landing | 1 | 19,709 | 3,116 |
| Sign | 2 | 3,209 | 644 |
| **All placements** | **42** | **189,007** | **34,960** |
| **Unique stock** | **29** | **152,109** | **28,638** |

Unique stock has 289 collision boxes, 82 socket rows and 25 material names backed by 23 texture sets. The two binary streams occupy 14,602,464 and 2,749,248 bytes. Per-piece batches count material spans in the atlas. Bytes count expanded 32-byte corner records. Installed mesh size and draw count require the target exporter.

The checker reopens the two streams, verifies their hashes, ranges, poses, materials and costs, then replays the [market contact and route checks](../returns/contact.py). Both screen settings clear the four walk volumes on near, mid and collision. Three displaced controls hit in each case. Minimum sampled headroom was 2,240.83 mm and the largest sampled step was 141.08 mm. The lowest overlap across the shared pier, footing and backing checks was 11.45 mm. The sales pull sits over the sill. The privacy pull hangs beyond its edge and uses the [wider fitting checks](../shade/). These measurements cover the displayed placements.
