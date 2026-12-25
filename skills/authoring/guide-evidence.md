# Turn references into measurable decisions

## Set the authority of each source

Preserve the original images, captions, dimensions, crop transforms, text and provenance. Read local dossiers before searching for period, cultural and game references. Inspect the actual images. Record the specific construction choice each supports, its date or era and confidence. Keep a few independent angles back to check the reconstruction. Treat generated images as design studies. They cannot determine a polygon budget, prove history or verify the game.

Use docs/references.md and tools/reference.py in the repository for local sources. If a reference is only visible in chat, use it directly, note approximate normalized boundaries and label unmeasured values. Never claim a pixel crop, file hash or automated comparison that could not be produced. Use a generated study for a missing angle and keep its identity separate. With only prose, turn distances, uses, neighbours, terrain and routes into explicit constraints. Draw at least a plan and two sections with a scale. Mark uncertain choices and reconcile the resulting scenes against the text.

## Establish cultural identity acceptance

Record a dated architecture brief per tradition and building family, including ordinary residences, public and work spaces, roofs and the corresponding interiors. For each source distinguish a documented construction fact, a historically plausible inference, an owner-approved design choice or an authored proposal. Use current game records for occupation, political authority, ownership, faction, signs and heraldry. Building origin, later repairs and present use are separate facts; assign mixed traditions where supported. Generated studies may test a design proposal; they cannot establish lore or building ownership.

Define the visible signatures in at least three scales relevant to that family: (1) envelope, skyline, spatial section or plan, (2) an opening, junction, support, profile or material transition, and (3) a fixed fitting, work focus, surface treatment or detail cluster. Record dimensions, structural purpose, source and exceptions. Test ordinary examples as well as landmarks. Shared techniques and documented inherited architecture remain legitimate when their reuse is explicit. A new aesthetic requirement needs an actual construction result; a palette, applied crest or generic shell with added props cannot by itself establish the identity.

Use the approved source and current actual geometry to condition fresh original subject studies. Freeze an earlier actual built sample (including a comparable predecessor-kit room or street when deriving a distinct tradition) as a **controlled predecessor comparison**. Render the new subject and earlier sample at corresponding human-height cameras, field of view, physical scale, neutral grey and ordinary daylight; hide colour, flags, signage and portable props in the neutral pass. Choose camera and sectional/underside views that expose the major construction. The reviewer must be able to identify the intended tradition from the visible form, state which actual features support it, and identify any unresolved overlap or inappropriate shared stock. Check the matching finished view for characteristic material and weathering. Legitimately common features require the recorded origin or use. Review both the first example and a held-back room or exterior with a different dimension, use or junction. Check mid and actual transition distances, and distant massing as appropriate. No overcast, dark exposure or special weather to conceal a defect.

This control complements the full fresh-study twelve-cell grey and textured correspondence below. It does not replace it. Independently measure the real geometry, collision, bearing, enclosure, thresholds, actor routes, headroom, native support/attachment and interface identity; include actual exported mesh and texture/material/UV/packing budgets. A changed physical profile invalidates its affected visual and fitted proof, and a changed finish requires a new material view. Preserve frozen sources, matched comparisons, findings, measurements and failures. Log each cultural family against applicable Level 1 subjects, Level 2 assemblies and Level 3 built spaces; use representative equivalence only for matching geometry, dimensions, material, function and viewing context. Culture-specific visual acceptance is a gate alongside existing grading, never a new numerical shortcut or inherited grade.

## Review the whole city first

Start the first city prompt with the local building traditions, terrain, direction of arrival and the desired silhouette. Describe the ordinary street walls as precisely as the monuments. Say how adjoining roofs step, where the run turns, what closes its back, which openings lead to work yards and what someone sees at a bend. Name the use, focal object, underfoot treatment and fixed detail of the open places visible in the composition. Include mundane routes, stairs and service alleys. Reserve the full ground between buildings deliberately.

Look first in the place's concept folder for the owner's own art, which outranks every generated view. Then generate the four key studies inside the fixed budget of docs/studies.md: the whole place from afar, the main approach, its one great thing and one inside. Carry one visual reference and the same landmark and shoreline controls across views. Show the images inline as they arrive. Compare each against the others. Record contradictions such as an invented channel or missing row. If approval is requested, stop here for the choice of direction. Keep the predecessor and its measurements identifiable on a restart.

After concept selection, spend what is left of the budget on the few views that matter most, with the place's own built pictures as references for shape and layout. Every other named open space is designed from its plan edges and adjoining buildings, camera, focal activity and six to eight local details, at the level of the kept studies. For a long street include the turn and the reverse approach. An alley can focus on a hoist and a delivery threshold. Show the drain, worn wheel course and tie rings that explain how it works. Track each space by ID and compare the same camera in grey and textured views. Repeat for the backs, outer approaches and waterside.

From the prepared site use the following forms. The matching check tests the saved wording only. Inspect the resulting images for the actual design.

~~~sh
python src/study_prompt.py --city "Steep view from the bay. Attached grain traders wrap the quay, stepped storehouses close the rear. A weigh beam marks the paved market bend." > city.txt
python src/study_prompt.py --city --check city.txt
python src/study_prompt.py --space "Weigh lane from the arch, facing the public balance and grain porters" --dressing "beam, weight locker, brass scale, wall rings, drain, bollards, stone bench" > weigh.txt
python src/study_prompt.py --space --check weigh.txt
~~~

## Work in broad parallel sweeps

Begin with one illustrated survey of the full commission at its current stage. A legacy build or a diagram can reveal repetition, holes and spatial conflicts while stock is being developed. Label those limitations. A survey gives no acceptance credit. Keep the established level order. Test interfaces early using temporary hosts and reserve finished site claims for the built site.

1. **Map the work before choosing a detail.** Give every object, space or use a stable ID. Record the source and role, construction family, dimensions, variants, host, expected contact, activity and exclusion zones, material and wear, camera, performance budget, dependency IDs, responsible file, reviewer, held-back case and measurable pass condition. Include missing and intentionally empty cases. Reject duplicate IDs, unresolved parents, lost exclusions and silent omissions. Reconcile against the original inventory in both directions. Tie this table to the existing work register.
2. **Select a batch by shared decisions.** Cross common construction with meaningful differences in use, scale, environment and condition. Cover typical and extreme widths, handed returns, steep grades, high reuse, exposed backs and every unique landmark. Hold back a different host or angle per family. Prioritise changes by affected placements, risk to access and silhouette, and measured rendering cost. Keep a difficult outlier visible with an owner while other independent families advance. Split a batch when one image, shared build or physical test obscures a difference.
3. **Generate and build together.** Condition fresh studies on approved inputs and current renders. A labelled multi-panel study works for related stock only when each subject has its own legible construction evidence. Obtain separate close studies as needed and retain dedicated studies for individual spaces. Agree on units, axes, sockets and seats. Give authorised parallel workers disjoint files for generators, integration and independent readback. Use one writer per output. Generate a deterministic stock library once per profile. Reuse it in a measured lineup and in context. Bake near and mid together and preserve a mapping from each placed reference to its prototype. Compare counts and hashes before and after any grouping.
4. **Inspect breadth and then depth.** Make contact sheets at the same scale, with IDs, lens, view, level and problems visible. Compare silhouettes, repeats, empty walls and broken transitions. Share visibility, shadows and ambient rays between exact camera pairs when possible. Shade grey before applying normal maps or soil. Verify against separate renders, including missing maps and diagnostic water when relevant. Preserve the original frames and separate receipts. Show images as they arrive with a direct link to the gallery if inline display fails. Open every required native grey and textured pair in all twelve cells for each distinct comparison. A sheet is an index. Continue with close, reverse, held-back, forced mid, actual transition and applicable world views.
5. **Separate reuse from acceptance.** Compare actual bytes for each cut, ordered material batches, UVs, normals, collision, sockets and behaviour before reusing a prototype measurement. Include scale and handedness. Check every transformed placement and adjacency independently. Same camera or similar pixels do not prove equal geometry. Changed light, use, wear, neighbours, occupancy or silhouette require fresh visual coverage. Measure source and exported data separately. Tally both unique cost and placement-weighted cost, then measure the actual packed result.
6. **Repair by cause and replay the affected set.** Group failures by operator, profile, assembly interface, placement or record. Keep the failing inputs and before images. Correct the earliest responsible source once. Follow reverse dependencies from each edited source, material, camera or binding to variants, assemblies, hosts, neighbouring sightlines, navigation, exports and evidence. Invalidate that entire affected set. If the dependency map is incomplete, replay the full batch. A support polygon change alone requires replaying every dependent placement even when the mesh is identical. Assert unchanged controls byte for byte where deterministic. Rebuild, rerender, inspect and measure failures and controls together. Then reveal held-back cases. Keep each failed or untested subject open and archive by scope. Never average the batch into a grade.

Use the same cycle across domains. Sweep roof runs and section changes against party lines and terrain. Pair openings with both sides of their matching interiors. Sweep materials across clean, wet, repaired and exposed samples at real texel density. Test bridge ends and drain inverts across grades and water levels. Group harvestable fields by native state and visibility. Review paths and every residual ground polygon against the surrounding activity. For lighting, packing and LOD, replay affected cells and boundaries including interactive references and adjacent sightlines.

## Repeat the visual comparison on each build loop

Keep the approved view, camera and specific features beside the current work. Show the kept study beside the corresponding build images. Make a new one only where a particular part needs it and the budget allows. Hold the silhouette, ordinary roof grain, sightlines, materials and value range. Document a correction where an image conflicts with geography, room dimensions, an access route or the game's records. Compare all twelve cells individually with corresponding grey and textured geometry. Preserve a failure view and its repaired counterpart. Label studies, measured drawings, offline renders and game captures distinctly. A new study can guide a repair without replacing the approved target.

### Keep the close-ups reproducible

A full image and twelve written observations are only the index. Save one explicit feature assignment per study cell. For a feature crossing a boundary inspect both tiles together. Include the native crop in each review. Use a reverse or low camera to inspect details hidden in the overall image. Keep that original image to judge enclosure. Mark a genuinely absent feature at its expected location. Use unavailable when there is no usable view.

Run the correspondence command below twice in fresh directories. Keep the same study, crop and camera for the grey and finished passes. Verify the underlying mesh, placement digest, pose, projection and dimensions before comparing. Open every enlarged pair. Then force the mid model at the identical lens. Look for disappearing bars, silhouettes, insets, shadow gaps and lost signs. Check the actual switch distance before accepting the trade. Zooming cannot recover missing pixels. Render closer when needed.

Freeze copies of all image-generator inputs in a digest-named study directory before the call, verify the bytes, and pass those immutable paths. Store the exact prompt and the preflight digests with the returned study. Check the same input hashes afterwards. If a live input changed before the generator completed, preserve both known revisions and label the ingested version unverified; never substitute the postflight hash as proof of the actual input. An uncertain study can guide exploration, but generate a new one with immutable inputs for acceptance.

Keep a single original per digest. Preserve the full verified review locally. When publishing a compact work-in-progress report, include source hashes, camera metadata, assignments, pixel rectangles, defects and a command to reconstruct and verify both sets. Link enlarged examples. Keep every required review artifact for grading. A matched crop records where to look. It earns no points by itself.

## Recover one physical place

1. Split compass panels before subdividing. Exclude borders, captions, scale controls and overlays from measurements. Determine whether each name indicates the observer’s position or the direction of gaze. Test both hypotheses against landmarks, winding, stable neighbours, axial routes, slopes and water.
2. On a north-up map with east-right and pixels increasing downward, use east = (x − x0) × widthMetres / widthPixels and north = (y0 − y) × depthMetres / heightPixels. Use the calibrated map bounds. Account for non-square pixels, crop, rotation and changed zoom. Fit rotation or a planar transform when needed. Hold back identified landmarks to report independent residuals in metres.
3. Assign a stable ID to each major building, block, gate, way, watercourse, plaza and remote place. Mark roofs, courtyards, stair runs, ridges, walls, bridges, piers, islands, voids, ground layers and vegetation on structures. Count bays, openings, roof breaks, storeys, parapet steps and repeated details. Examine edges where one thing meets another. A gallery or key above an arch can disappear in a thumbnail.
4. Make a conflict table with source, observation, relative authority, decision, reason, uncertainty and the camera or dimension that can falsify it. Choose one topology. Explain changes forced by circulation, credible structure or conflicting art. Keep distal locations fixed by the right map. Never average away a gate, relocate a district just to fit a lens, or count the same building twice.
5. Fit perspective separately for each view. Solve eye, target, projection, focal length and horizon using shared control points. Overlay skyline, terrain breaklines, tower tops, building footprints, route centrelines and water edges. Compare projected heights, negative space, gaps between roofs, apparent density, street-wall continuity, landmarks and characteristic detail. Report pixel error with image size and world error with its conversion. Use an adult on the same depth plane and the project clearance gauge for scale. Test the walk in both directions.
6. Reconcile the built plan with the map after every survey. `python src/macro.py` in a prepared site reports anchor residuals for each map pin and gate, the drift of every surveyed road and external way from the built routes, ridge bands for the lower town and the hill, the curtain parapet against the roofs behind it, orthographic skylines and rooflines, frontage beside each way and the approaches into each remote site. The review runs it when the site has plans/macro.json, which names the pins (with any agreed shift, as Giovesse's (+21, +45.38)), the walled town and hill, the silhouette window and the remote sites. Read Review/macro.json and the three sheets. A large residual is a decision to record in the conflict table, never a silent move.
7. Compare the landform with the destination world's ground before handing the place over. `tools/terrain_delta.py` registers the survey height field on a downstream heightmap window, reports each region the site file names and solves the smallest patch: the ground and water the built work needs and a smooth height-blend skirt with no spits or sharp edges. Its regions and required work come from the site's terrain-delta.json. See docs/terrain-delta.md for what the owner supplies and the command. It is on demand because the heightmap lives downstream.

## Generate useful studies

Use scripts/study_prompt.py bundled in the skill, or src/study_prompt.py in a prepared site. A study of an inhabited place includes one ordinary 1.83 m adult for scale. Use --empty where a person or working lights would misrepresent an abandoned space. Omit review aids and actors from delivered stock.

~~~sh
python src/study_prompt.py "35 mm view from a stone stair, 1.62 m eye, rain after dawn, imperial river warehouses built into a reused curtain, projecting timber floors, occupied corner above a gate, wet kerb and side drain"
python src/study_prompt.py "28 mm view from the bottom of a trap stair, abandoned masonry, a split pier and pale light from a return passage" --empty
~~~

Use the exact opening “A Skyrim Special Edition in-game screenshot, HUD hidden.” It asks for a gameplay screenshot, never concept art. The composer follows the scene with a request for a dense, finished build with joined neighbours, worked relief and layered wear. Name six to eight fixed dressing items with --dressing so they are drawn. Give location, construction period, building role, dimensions, surface history and viewing conditions. Specify visible supports, contacts, joinery, roughness, staining, drainage, pavements, fixed dressing and what must remain clear. Add --reference for a second study without the engine wording when the screenshot form returns plain walls or loose buildings. It gives richer surface and dressing ideas and never sets a polygon budget. Refuse franchise logos, banners with symbols and lettering in either form. A study answers questions of arrangement, dressing and level of detail. Never restyle accepted buildings to match one, never simplify the model toward a plainer study, and discard and redo any study that drifts from the site's own architecture. Studies cost money: generate one only for a view you will compare, set a budget per row and stop when the question is answered. Compare the same scene on two generators before settling on one. Keep one style paragraph in the site document naming builders, period, materials, climate, peoples and the styles to exclude. Pass it with --place on every study so results stay in the site's own architecture and never drift to stock fantasy. Use relevant ESO or Skyrim imagery to check the result. Avoid framing all studies as hero shots. Include interiors, ordinary rear yards, transitions, market corners, underside, waterline and roofscape. Capture overcast daylight and low grazing light on the same model.

## Compare the entire image

Apply a 4 by 3 grid to every panel and every generated study. Inspect A1 to D3 in row order including sky, shadow, cut-off architecture and bare ground. Follow features crossing grid lines. Keep an overall pair for proportion. For each cell identify the feature first, then choose the clearest actual camera and its own rectangle. Overlap is allowed. An upper-right detail can appear at bottom left in another view. Find the exact installed subject. If obscured, move the camera, retain the original shot and repeat.

Check the first-hit IDs and reverse-facing fraction before rendering. Sample a coarse 16 by 12 ray grid, then at least 40 by 30. Investigate occlusion within 0.4 m, especially over 14% near obstruction or 28% reverse faces. Use a dedicated station for small features. Save native render, lens, eye, target, light direction, build hash and material state. Compare grey geometry, native textured work, game export and the explorer under matched lighting. Include hard and soft light, day and night, and a moving highlight. Distinguish offline renders from runtime captures.

Write matches.json with twelve unique assignments. This is one entry.

~~~json
{
  "A1": {
    "feature": "Shoulder pegs under the crown",
    "image": "Review/Detail02/ReverseRail.png",
    "rect": [0.58, 0.44, 0.27, 0.31],
    "note": "The near peg is seated. The far peg exposes a bright gap. Width measured perpendicular to the shoulder in the full render.",
    "defects": ["Close the far bearing and inspect the reverse."],
    "missing": false,
    "measurements": {"gapPixels": 3}
  }
}
~~~

Use left, top, width and height as fractions of each oriented camera from top left. Report pixels and physical dimensions separately. For genuine absence show the empty location and set missing true. For unavailable evidence set unavailable true, give the needed shot in note and omit image and rect. Both cases remain open. Supply a specific finding and defects list for every cell.

~~~sh
python src/correspondence.py study.png matches.json Review/Compare01
python src/correspondence.py --verify Review/Compare01
~~~

Image paths in the assignment resolve from the command's working directory. For example, with study.jpg and matches.json beside the images, run from that image folder. Set TOOL to the absolute path of the bundled scripts/correspondence.py first. For each camera.jpg supply the same pose in camera-grey.jpg. For a different naming convention map the exact filenames explicitly.

~~~sh
python - <<'PYTHON'
from pathlib import Path
import json
rows = json.loads(Path('matches.json').read_text())
for item in rows.values():
    if item.get('unavailable'):
        continue
    path = Path(item['image'])
    grey = path.with_name(path.stem+'-grey'+path.suffix)
    if not grey.is_file():
        raise FileNotFoundError(grey)
    item['image'] = str(grey)
with Path('matches-grey.json').open('x') as out:
    json.dump(rows, out, indent=2)
PYTHON
python "$TOOL" study.jpg matches.json Finished
python "$TOOL" study.jpg matches-grey.json Grey
python "$TOOL" --verify Finished
python "$TOOL" --verify Grey
~~~

Inspect pair.jpg, contact.jpg, each row in rows and all twelve enlarged pairs in grid. Read native tiles in reference and actual. Keep report.md, manifest.json, sources and files.sha256. The bundled grid-pairs.sh offers a quick alignment check. Use feature correspondence for judgement. Feed each discrepancy to the responsible generator, assembly or placement. Rerender matched lenses and compare before and after, including the adjacent return. Capture a second use and a held-back view before recording the review.

## Gate imported geometry before reuse

Treat a borrowed room or exterior atlas as a candidate with provenance, even when its names and shapes look familiar. Establish the current source scope from the authored repository revision, its owning files in sources.json, the site and room plans, dependencies, selected profile and optional materials. Record those hashes alongside the imported atlas's city.json, both triangle streams, placement transforms, hulls, sockets and surface table. Require the source receipt to match that scope. A digest of the imported output alone proves which bytes were imported. Where its source cannot be reconciled, prepare and rebuild the affected scope from current sources in a fresh directory before using the geometry as a host, exporting it or grading it. Retain the failed or unbound import. An edit outside that scope can preserve the earlier proof.

When adding one fixture, preserve the frozen baseline and hash the newly generated stock independently. For an append-only assembly verify the complete unchanged buffer prefix, each appended span and its actual stock identity, and unchanged existing transforms, hulls and sockets; record both cuts and the new atlas digest. Where construction changes, remeasure the affected geometry instead. Decode the actual exported meshes and verify bounds, material names and texture paths, noncollapsed and correctly oriented packed UVs, visual/collision support and interfaces against the exact atlas revision. A valid file header, matching bounds or unchanged filename cannot establish these. Bind the camera, study correspondence, runtime handoff and work.record to the verified inputs. Fail stale scope, moved host and changed material negative controls before accepting any batch.

## Keep the isolated render loop reproducible

When a trial copies an existing room, its old clearance receipt can precede the new placements. Use a fresh destination, wait for the completed fitting index and hash the actual placement table and both mesh buffers before launching the camera jobs. Compare those hashes, placement counts and lens settings with the render receipts after both jobs finish. A reproducible early frame can document the empty room only when it matches the original buffers. Retake the equipped pair.

Share the frozen build, then launch each expensive camera/pass/cut in a separate process with a fresh output, explicit input paths and bounded resolution and sampling. Store the exit status and digest of each actual completed image before the next invocation. This releases renderer memory between work units and preserves usable results when one run fails. Retry a failed view with the same camera and inputs; change sampling only with a recorded reason and retain the failed control. Use the smallest informative camera set and inspect the actual required native crops. A missing forced-mid or finished pass stays unavailable until rendered and opened. A diagnostic with isolated material or simplified light belongs alongside the matched contextual view, with its own settings and limits.
