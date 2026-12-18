# Budget an exterior assembly for Skyrim SE

[compose_costs.py](../tools/compose_costs.py) turns an exterior composition into a report of actual game meshes. It compiles the stock registry directly, writes temporary NIFs and reads the shapes, texture paths and collision back. The caller keeps the JSON and optional depth image. No city atlas, running game or installed plugin is required.

For a second comparison add `--fired-roofs` and `--cards`. Choose a new destination. Compare the same camera before and after changing detail. The roof choice retains individual ceramic ribs on supported far slopes. The foliage choice uses alpha-tested leaves. Match both settings across viewer and cost report. Check whether any other object still needs the clay texture pair before estimating a saving.

## Run a matched comparison

Use the full repository, Python 3.12, [the dependencies](dependencies.md) and the [local writer build](site-kit.md#export-a-game-profile-trial). Set `KIT` to the repository root when building the writer. Supply the separate Skyrim Argonia checkout for its NIF readers. Leave Python assertions enabled. Run the following in Bash from the repository root.

~~~sh
set -eu
export PYTHONPATH=/absolute/path/to/skyrim-argonia
writer="$PWD/writer-build/nifwrite"
out=$(mktemp -d)
echo "$out"
cat > "$out/views.json" <<'JSON'
{
  "Approach": [[0,-4,1.65],[0,12,5.6],21],
  "East aisle": [[4.2,9,1.65],[13,13.5,2.65],23],
  "Dais": [[0,22.6,10.35],[0,30.5,11.62],23],
  "Overview": [[-30,-45,29],[0,17,5],38]
}
JSON

measure_court_market() {
    name=$1
    shift
    python -B tools/compose_costs.py examples/court-market.json \
        --writer "$writer" --origin 0 0 0 \
        --views "$out/views.json" --resolution 480 270 \
        --image "$out/$name.png" "$@" > "$out/$name.json"
}
measure_court_market base
measure_court_market mix --batch-stock ProcessionTread \
    --batch-stock ProcessionBond --batch-stock ProcessionCheek \
    --limit 150 --span 3
~~~

Replace the example with a plan containing `site` and, optionally, `definitions` and `walk`. The cost pass ignores route evidence. Use [site_costs.py](../tools/site_costs.py) for a transferred settlement with independent interiors. Camera values are local eye and target positions in metres followed by focal length in millimetres. The horizontal sensor is 36 mm. The [preview cameras](../examples/court-market.views.json) also work. Omit both `--views` and `--image` for counts alone.

Set `--origin X Y Z` in game units to match the intended registration. Each cell owns references by pivot at 4,096 units per side and 70 units per metre. Recheck grouping at the actual origin. A cell's row excludes neighbours even where their geometry extends into that cell.

## Decide whether to group

Start with `total`, then inspect `sections`, `cells` and `views`. Compare placed shapes and triangles against unique mesh bytes. Track collision triangles separately. The two detail levels describe independent inventories. Check every `missing` entry. For example, the ten ivy placements in this trial have no distant mesh.

Use `--batch-stock` only for reviewed clean statics that can share a reference. The planner combines compatible pieces within a section and cell. It excludes socketed, interactive, masked and protected stock. The span limits separation between placement origins along each axis in metres. The limit weights extra stored triangles against saved near shapes. Both settings are trial parameters. Repeat the comparison with shorter spans when grouping weakens culling. Keep local soil variants separate and review changed reference identities before plugin registration.

The following measurement used [court-market.json](../examples/court-market.json) with source SHA-256 beginning `35af948882dd`, ordinary foliage and the cameras above.

| Measure | Base | Grouped |
|---|---:|---:|
| Physical references | 449 | 398 |
| Placed shapes, near / distant | 1,865 / 1,608 | 1,610 / 1,353 |
| Stair section shapes, near / distant | 513 / 501 | 258 / 246 |
| Render triangles, near / distant | 1,241,965 / 118,450 | 1,241,965 / 118,450 |
| Near collision triangles | 8,952 | 8,952 |
| Unique NIF bytes across both levels | 25,189,174 | 25,619,789 |

The plates matched pixel for pixel. At the approach, the number of near shapes owning at least one pixel fell from 556 to 471. Counting every triangle of each such shape raised the estimate from 432,117 to 438,326. The same trade increased the distant estimate from 44,430 to 46,710. Check the target hardware before accepting the extra storage and coarser visibility.

## Interpret the evidence

The image shows near depth, distant depth and the change between them. Amber saturates at one metre of depth difference. Red marks near-only coverage and blue marks distant-only coverage. The rasterizer treats every triangle as opaque and double-sided, including optional `--cards` foliage. Use [the textured preview](compose-preview.md) to inspect cutouts and finishes. A matching depth sample cannot establish UV, normal or collision equivalence. Use [packcheck.py](../targets/skyrim-se/packcheck.py) on retained paired exports for those checks.

Pass `--data /absolute/path/to/Data` to both runs to measure unique BC1 and BC3 mip chains. Check `dds.unmeasured` first. A zero sum with missing paths means incomplete evidence. Shared maps overlap across cells and levels. Inspect `distantOnlyDDS` for extra texture loads. Verify current bake receipts separately before transfer.

Measure frame times and memory in Skyrim with the intended world LOD, occlusion, viewing distance, shadows, lights, actors and weather. Report hardware and settings with the result. Shape counts alone cannot establish a frame budget.
