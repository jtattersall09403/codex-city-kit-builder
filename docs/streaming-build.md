# Build a second game exterior for inspection

Use this route to inspect a revised district while keeping the previous survey, rooms and review history available. The builder runs the exterior constructors under the game profile and writes one indexed gzip payload per distinct near mesh. It retains the original float32 positions, normals, UV seams, winding, material groups and placement scales. The far level remains a contiguous `city1.bin`. The viewer loads nearby pieces on demand. There is no secondary `city0.bin`.

For a single street, building or court, use the smaller [composition preview](compose-preview.md). For another settlement, see the [independent viewer](standalone.md).

## Check the shared inputs

Run from the repository root with the [reference environment](../README.md#rebuild-the-exterior-and-open-the-explorer). Use an existing prepared Gideon project with matching terrain, native colour, normal and roughness WebPs, the HDR sky, Three.js and its loaders. The commands below use `work/Gideon`. On a new checkout, install `requirements.txt`, run `python tools/city.py assets` and complete the ordinary `python tools/city.py build` once in a workspace with room for that build. An existing compatible project can supply the cache directly.

`python tools/city.py prepare` refreshes the project scripts, plans, saved cameras and viewer templates from the checkout. It also refreshes the work register. Use it in a disposable working project if local edits need preserving. Preparation alone supplies no generated textures. The maps task alone omits the district terrain. Check for the silt entry in `materials/index.json` and all three silt WebPs in `atlas`. The new build recomputes the height field and paving supports but shares the parent's terrain tint. Regenerate the shared maps separately if roads, exposure or terrain colouring change.

To inspect masked foliage, ensure `leafcards.webp`, `leafcards_n.webp` and `leafcards_r.webp` are installed. If missing, generate them once in the working cache with `(cd work/Gideon && python -B src/leaf_transfer.py)`. The opt-in switch below uses double-sided leaves with a 0.5 alpha threshold. Omit it for ordinary opaque vegetation.

## Build and verify a fresh copy

Choose a private staging location outside the served tree. On Linux, a memory filesystem can hold the secondary package. Check free space and available RAM first. The example bounds compressed near payloads at 360 million bytes. Allow extra space for distant geometry, survey files, the viewer, temporary arrays and any previous build retained for reuse.

~~~sh
SITE="$PWD/work/Gideon"
STAGE=$(mktemp -d /dev/shm/gideon.XXXXXXXX)
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B "$SITE/src/web_build.py" --source "$SITE" --output "$STAGE/a" --leafcards --budget 360000000
python -B "$SITE/src/web_build.py" --source "$SITE" --verify "$STAGE/a/atlas"
~~~

The output path must be new. Each build derives the full placement table and both detail levels. Ground fittings test the decoded near triangles against the whole scene, including obstacles above potential support surfaces. The package verifier reads every indexed payload, checks its hash and bounds, reconstructs the original near byte stream in offset order, and checks its digest, the city manifest checksum and the far file. Retain `web-build.json` alongside the `atlas` directory for verification and reuse. Never serve that parent directory.

## Inspect and compare

After successful verification, mount only the secondary atlas exactly one URL level below the shared atlas. A local Linux example follows. Use a new public name for each trial. Only create the link when the server permits it and the target contains the intended public files.

~~~sh
ln -sT "$STAGE/a/atlas" "$SITE/atlas/game-a"
python -m http.server 8000 --bind 127.0.0.1 --directory "$SITE/atlas"
~~~

Open [the game exterior](http://127.0.0.1:8000/game-a/#South). The viewer reads native maps and sky via parent-relative URLs. Keep the trailing slash. If symlinks are unavailable, map the same URL to the secondary atlas with the local server. A memory filesystem is temporary. Remove the public link before retiring its target.

Wait for geometry and textures to settle after each camera move. Use the same camera, lighting and dirt strength for both versions. A warning about distant detail indicates that the near stream is unavailable. Check browser gzip stream support and that the correct geometry index and payloads are being served. Saved cameras may need adjustment after geometry changes.

## Reuse unchanged chunks

Run the next revision in the same shell, keeping the first result intact.

~~~sh
python -B "$SITE/src/web_build.py" --source "$SITE" --output "$STAGE/b" --leafcards --reuse "$STAGE/a/atlas"
python -B "$SITE/src/web_build.py" --source "$SITE" --verify "$STAGE/b/atlas"
~~~

The builder reruns the constructors. It reuses compression and storage only after checking the actual emitted bytes against the previous decoded mesh. Identical chunks share a hard link where supported and copy across filesystems. Treat chunk files as immutable. A material reassignment can retain identical corner bytes while the new city metadata records different material groups. A damaged candidate stops reuse. Use another fresh output without `--reuse` to regenerate it.

This package supports visual inspection only. It carries no room links, path validation or inherited evidence. For modelling tools, fresh navigation, review receipts and game export, use the ordinary build with its raw streams. Verify door and room alignment after exterior edits before publishing a combined survey.
