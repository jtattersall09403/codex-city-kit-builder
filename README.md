# City Kit Builder

Build modular settlements from concept art, maps and a measured architectural programme. The first full site is **Gideon, Castle Giovesse and Gideon South Watch**. Its exterior is in development. A successful build is not an artistic approval or an installable mod.

| I want to… | Start here |
| --- | --- |
| Ask Claude to work on the kit | [CLAUDE.md](CLAUDE.md) |
| Design a new town from references | [Derive an architecture kit](skills/derive-architecture-kit/SKILL.md) |
| Assemble houses, streets, huts or moored boats | [Build with Gideon](skills/build-with-gideon/SKILL.md) and [example plans](examples) |
| See what is being built | [Gideon site](cities/gideon/README.md) |
| Locate an operator, test or target | [Source map](docs/layout.md) |
| Adapt to another game or mod | [Porting](docs/porting.md) |
| Stage for skyrim-argonia | [Integration guide](docs/argonia.md) |

## Try the three-house example

Use CPython 3.12 and Bash. The assembly example uses NumPy and needs no game files. It returns the actual placement counts without generating maps or modifying a mod checkout.

~~~sh
python -m venv .venv
source .venv/bin/activate
python -m pip install numpy==2.3.5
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

Open [the local explorer](http://127.0.0.1:8000/#StreetEdge). Drag to orbit, right-drag to pan and scroll to zoom. Double-click a surface to centre it. Use WASD and Q/E to move. Kit isolates a mesh. Paths compares collision and rendered travel. The field register shows outstanding evidence. Locally captured stills and study pairs appear when present. Only serve the atlas folder.

* **prepare** copies authored source into a disposable execution tree. It does not fetch anything. Every other command runs this step first.
* **assets** fetches pinned Three.js modules and a CC0 sky, verifies all five hashes and stores them under work. See [dependencies](docs/dependencies.md).
* **build** generates 2K maps, the two mesh levels, site placements, height field, catalogue, assembly checks and complete skill packages. **survey** repeats the geometry steps with existing maps. Use **maps** to regenerate all materials separately.
* **review** builds the pinned Recast helper, rebuilds the survey, checks the whole site, generates inspection cameras and updates the viewer. Read the reports. This command can succeed while defects remain.
* **transfer** is optional and specific to the current Skyrim and Argonia targets. See [the staging procedure](docs/argonia.md) first.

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
