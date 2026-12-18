# Inspect a composed assembly

Use a prepared kit and a served atlas with matching materials. The camera viewer reads the parent atlas runtime, HDR sky and native colour, normal and roughness files by relative URL. Its own documents and geometry describe just the trial assembly. The trial includes one temporary 128 px colour thumbnail per material in a single small sheet. Full maps, runtime libraries and unrelated city geometry stay outside the trial.

For a second comparison add `--fired-roofs` and `--leafcards`. Choose a new destination. Compare the same camera before and after changing detail. The roof choice retains individual ceramic ribs on supported far slopes. The foliage choice uses alpha-tested leaves. Match both settings across viewer and cost report. Check whether any other object still needs the clay texture pair before estimating a saving.

From the repository root run

~~~sh
python -B tools/compose_preview.py examples/court-market.json --output work/Gideon/atlas/market
python -m http.server 8000 --bind 127.0.0.1 --directory work/Gideon/atlas
~~~

Open [the approach](http://127.0.0.1:8000/market/#Street). Use [the arcade](http://127.0.0.1:8000/market/#Arcade), [the upper walk](http://127.0.0.1:8000/market/#Loft), [the sheltered walk](http://127.0.0.1:8000/market/#Below), [the near post](http://127.0.0.1:8000/market/#Shoe), [the bracket](http://127.0.0.1:8000/market/#Clamp) and [the roof](http://127.0.0.1:8000/market/#Roof) to compare scale and construction. Switch between near and distant meshes. Inspect shows the active maps and links to their full native files. The register opens with unreviewed piece, placement, material and camera records.

For another composition give a JSON plan with a site list understood by compose.compile_plan. Supply a camera file with --cameras, a views object in the plan, or an adjacent file ending in .views.json. Camera keys are names. Each value contains an eye point, an aim point and a lens in millimetres, as shown in [the court cameras](../examples/court-market.views.json). Without cameras, four views frame the transformed near geometry. Use --name to override the title.

Choose a fresh output directory. Use --site to select a prepared source directory with src, materials/index.json and atlas. For deeper web paths use --assets-url ../../ or the corresponding relative path from the published preview to its shared atlas. Serve both directories on the same origin. Opening the preview as a local file cannot load its modules and geometry.

The viewer uses the game profile with ordinary opaque foliage and both detail levels. Use --leafcards for the masked game stock when the matching leafcards.webp, leafcards_n.webp and leafcards_r.webp are installed in the shared atlas. The colour map must include the native alpha mask. Cutouts render on both sides at the 0.5 threshold.

Wait for Textures ready before taking a comparison. Move closer and wait again to check finer detail. The count covers the colour, normal and roughness maps at their current projected resolutions within the GPU budget. The provisional preview never counts towards readiness. Open Inspect to see each loaded width beside its native width and use Retry maps if a request failed. For automated review wait for the chosen camera and detail level plus `#status[data-phase="ready"]` and equal data-loaded and data-wanted counts. Inspect the loaded widths for close native-map checks.

The viewer does not export Skyrim files, infer room destinations or certify travel, evidence coverage or lighting. An output directory can be moved intact to another host with the same relative resource layout.
