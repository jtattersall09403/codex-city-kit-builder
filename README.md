# City Kit Builder

For a kit lane, download [clone_lane.sh](clone_lane.sh) first and run
`bash clone_lane.sh stilt-reed` with your lane name. This keeps the full commit
ancestry of the lane and main, downloads file contents on demand and leaves
other branches out of routine fetches. The first checkout still needs the
current files. Add a second lane with
`git remote set-branches --add origin kits/id-woven-floating` and `git fetch origin`.
`tools/export.py take` fetches its own snapshot separately.

In an existing all-branch clone, run
`git config --add remote.origin.fetch '^refs/heads/export/*'` once to skip future
export downloads on ordinary fetches. This leaves existing objects on disk.

To skip the JPG and PNG reference collections in Thorn, Tsonac and Gideon,
use `bash clone_lane.sh --slim stilt-reed`. All kit studies remain available.
Run `git sparse-checkout disable` to restore the pictures before working on
those cities or running checks that need their art.

[Tsonac](cities/tsonac/) · [Illustrated diary](https://github.com/jtattersall09403/codex-city-kit-builder/issues/2) · [Connected plan](cities/tsonac/blocks/) · [Current reviews](cities/tsonac/progress/)

[Thorn and Fort Thornmoth](cities/thorn/STATUS.md) · [Plan](cities/thorn/study.png) · [Game brief](cities/thorn/game.md) · [Regional architecture](cities/thorn/evidence.md) · [Image prompts](cities/thorn/reference.md)

Read [the three levels of responsibility](AGENTS.md) before starting work. Keep physical materials, kit assembly and individual places independently reusable.
Track [work by level](cities/gideon/work.json) and [understand the verification rules](docs/register.md#work-by-level). See a [high view of the estuary from an earlier build](viewer/web/Estuary.jpg).
Consult [finishes and dirt controls](docs/finishes.md) for the oak options, material and locale presets, game export, and seam checks.
Start with [the portable site kit](docs/site-kit.md). [Inspect a composed street](docs/compose-preview.md), [measure rendered and collision costs](docs/compose-costs.md) and [test visibility between rooms](docs/cell-planning.md).
Use [the transfer matrix](docs/refit-transfer.md) to check every fitted variant. [Build a second exterior](docs/streaming-build.md) for camera and memory comparisons.


Build modular settlements from concept art, maps and a measured architectural programme. The first full site is **Gideon, Castle Giovesse and Gideon South Watch**. The exterior and matched interior prototypes are **drafts awaiting review**. Skyrim integration and runtime testing remain open.

| I want to… | Start here |
| --- | --- |
| Find a building, entrance, service or route without a build | [Query the survey](docs/survey.md) |
| Know the owner's rulings before you start, and settle them before you hand over | [The rulings your session is held to](docs/rulings-ledger.md) |
| Know when a piece of work is finished, and stop there | [When a piece of work is finished](docs/when-to-stop.md) |
| Model at the right cost, on one page | [Build at Skyrim's cost](docs/cost.md) |
| Keep a piece, a building and a city at Skyrim's own cost | [Skyrim asset methods and budget](docs/skyrim-asset-methods.md) |
| Paint wood, stone, plaster or a frieze, shade a piece or render it | [Materials and methods every kit shares](docs/materials-and-methods.md) |
| Start a kit, or see what it may take from another | [Every kit](docs/kits.md), then "Starting a kit" in [the light kit](docs/light-kit.md) |
| Build a new city with the light kit | [One export, one set of sheets, one intake](docs/light-kit.md) |
| Build a room that code can furnish | [What a room offers and marks](docs/rooms-for-furnishing.md) |
| Furnish a room while you build it | [The furniture, by relation, checked in seconds](docs/furnish-while-building.md) |
| Build streets, courts and quays that code can dress | [What a space offers and marks](docs/spaces-for-dressing.md) |
| Compile stock and textures for Skyrim SE | [Physical stock](docs/physical-stock.md) and [compressed normal audit](docs/bc3.md) |
| Check reviews and estimated rendering cost | [Field register](docs/register.md), [Skyrim mesh and lighting audit](docs/readback.md) and [performance trials](docs/performance.md) |
| Ask Claude to work on the kit | [CLAUDE.md](CLAUDE.md) |
| Build an independent site from prose or maps | [Walk through Madderbank](docs/new-settlement.md) · [Measure references](docs/references.md) · [Explore in 3D](docs/standalone.md) |
| Design a new town from references | [Derive an architecture kit](skills/derive-architecture-kit/SKILL.md) |
| Assemble houses, streets, huts or moored boats | [Build with Gideon](skills/build-with-gideon/SKILL.md) and [example plans](examples) |
| See what is being built | [Gideon site](cities/gideon/README.md) |
| Locate an operator, test or target | [Source map](docs/layout.md) |
| Build a second full city | `python tools/city.py --site cities/<name> prepare` and [a second city](docs/layout.md#a-second-city) |
| Run several agents on one city | [Parallel lanes](tools/lanes/README.md) and the delivery guide |
| Measure the ground patch for the mod | [Terrain delta](docs/terrain-delta.md) |
| Adapt to another game or mod | [Porting](docs/porting.md) |
| Stage for skyrim-argonia | [Integration guide](docs/argonia.md) and [handing over](docs/handover.md) |

## Look around before building

Run these commands at the repository root with CPython 3.12. They use the bundled survey and the Python standard library.

~~~sh
python tools/inspect_city.py
python tools/inspect_city.py Smithy
python tools/inspect_city.py --motifs Company
python tools/inspect_city.py --banners
python tools/inspect_city.py --banners Courthouse
python tools/inspect_city.py 'West arena yard'
python tools/inspect_city.py --sql "SELECT brief,slot,shell,status FROM interior_trial ORDER BY brief"
~~~

The [survey guide](docs/survey.md) explains the JSON, coordinates, parts, services, access points, reserved equipment and review history. The single northern approach follows Castle Road to the Giovesse hamlet and castle stair. The castle anchor is 21 m east and 45.38 m north of its original design point. The underground Ruction Ring has its own west yard entrance and descent beneath the public arena.

See [South Watch](docs/south-watch.md) for the separate smugglers’ landing, open lookout and hidden underground destination.

## Try the three-house example

Use CPython 3.12 and Bash. The assembly example uses NumPy and Shapely and needs no game files. It returns the actual placement counts without generating maps or modifying a mod checkout.

~~~sh
python -m venv .venv
source .venv/bin/activate
python -m pip install numpy==2.3.5 shapely==2.2.0
python tools/city.py plan --input examples/trades.json
python -m unittest discover -s tests
~~~

The example has 94 placements. Change plot widths, level counts, balcony positions and the street bearing in a copy. Inspect the shared walls, doors and roof ends. The larger [crossing](examples/crossing.json) shows nested assemblies.

## Rebuild the exterior and open the explorer

The full reference environment uses Linux x86-64, Blender 4.3, ImageMagick 6, Git, curl and g++ with C++17. Allow several GB for generated maps and staged exports. Use the same virtual environment throughout. Run commands from this checkout unless a guide changes directory.

~~~sh
python -m pip install -r requirements.txt
python tools/city.py assets
python tools/city.py build
python tools/city.py review
python -m http.server 8000 --bind 127.0.0.1 --directory work/Gideon/atlas
~~~

Open the local server on port 8000 in a browser and select StreetEdge. Drag to orbit, right-drag to pan and scroll to zoom. Double-click a surface to centre it. Use WASD and Q/E to move. Kit isolates a mesh. Paths compares collision and rendered travel. The field register shows outstanding evidence. Locally captured stills and study pairs appear when present. Only serve the atlas folder.

* **prepare** copies authored source into a disposable execution tree. It does not fetch anything. Every other command runs this step first.
* **assets** fetches pinned Three.js modules and a CC0 sky, verifies all five hashes and stores them under work. See [dependencies](docs/dependencies.md).
* **build** generates 2K maps, the two mesh levels, site placements, height field, catalogue, assembly checks and complete skill packages. **survey** repeats the geometry steps with existing maps. Use **maps** to regenerate all materials separately.
* **review** builds the pinned Recast helper, rebuilds the survey, checks the whole site, generates inspection cameras and updates the viewer. It writes a fresh index to `work/Gideon/survey/index`. Read the reports. This command can succeed while defects remain.
* **transfer** is optional and specific to the current Skyrim and Argonia targets. See [the staging procedure](docs/argonia.md) first. It packs the city and reads the packed export back against the modular one by default, and stages object LOD candidates when a NIF writer is present. `transfer --modular` keeps one mesh per piece for editing and skips packing.

## Check an interior against its entrance

Interior work can proceed alongside exterior review for a host with a stable footprint, entry and floor levels. After running the review command, try the Ruction Ring from the top and bottom of its stair. Use a fresh output directory and pass name for each new build.

~~~sh
cd work/Gideon
python src/interiors.py
python src/roomset.py RoomTrial01 --only RuctionHall
blender -b -t 2 --python-exit-code 1 -P src/roomview.py -- RoomTrial01 --pass Check01 --raw --views RuctionEntry RuctionReturn
~~~

Inspect `RoomTrial01/RuctionHall/room.json` and the two images in `RoomTrial01/RuctionHall/Review/Check01`. Confirm the exterior slot, interior arrival, headroom and route back. The room is a separate local assembly. The kit reserves space for furniture, containers and working actors. Select the actual game references and check their animations during [integration](docs/argonia.md).

## Capture a real comparison

Run from a checkout built above. The example uses Blender's raw output to avoid an optional denoiser. Change the pass name every time. For filtered renders on the reference Linux system install oidn==0.2.1 and omit RAW. Use CLAY=1 in a separate pass for matched grey geometry.

~~~sh
cd work/Gideon
RAW=1 PASS=Trial01 VIEWS=StreetEdge,Finial,RiseMerge RES=1024 SPP=32 blender -b -t 4 --python-exit-code 1 -P src/render.py
python src/scrutiny.py
bash src/web.sh
~~~

Use a reference you have rights to use. Run the [paired crop script](review/grid-pairs.sh) with source, actual and a fresh output path. Add your observations to the register. A fresh checkout starts without the author's private image history. No screenshot is an approval. See [verification](docs/verification.md).

Generated assets, downloads, the downstream project and local review history stay in work. Source control contains the city definition and generators. Release exports should be versioned separately once verified.

## Give a building an identity

Try [three standalone signs](examples/signs.json) or edit the shop in [an attached street](examples/trades.json). In the 3D viewer open Kit, select MarkAnvil and change the board or emblem. See [how services are matched](docs/services.md).
