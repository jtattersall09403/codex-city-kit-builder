## Match study features across actual cameras

Start with the complete generated study. Read all twelve cells from left to right, A1 through D1, A2 through D2, then A3 through D3. The reference grid covers every pixel exactly once, including sky, empty ground, shadows and partial features along edges. Preserve the complete source file. Trace a feature spanning several cells through each affected region.

Identify the feature in each study cell before selecting an actual view. Search every suitable camera of the real assembly, including reverse angles, close details, undercuts and roof views. Choose the camera and rectangle that best show that exact feature. Camera crops may overlap. The same feature can sit in the upper left of the study and the lower right of a different actual view. Never assume that matching grid coordinates establish correspondence. If a feature is hidden, render another camera. A view of the wrong building or another instance of the same kit piece cannot demonstrate the intended result.

Create matches.json with exactly twelve unique keys. This fragment illustrates a single entry. Complete all remaining entries with observed evidence.

~~~json
{
  "A1": {
    "feature": "The two shoulder pegs under the crown",
    "image": "Review/Detail02/ReverseRail.png",
    "rect": [0.58, 0.44, 0.27, 0.31],
    "note": "The near peg is seated. The far peg leaves a bright gap above the shoulder.",
    "defects": ["Close the gap and check the reverse face again."],
    "missing": false,
    "measurements": {"gapPixels": 3}
  }
}
~~~

Use absolute paths or paths relative to the working directory. Give each actual rectangle as left, top, width and height in fractions of the full oriented image. The origin is the top left. Positive x runs right and positive y runs down. The tool reports pixel bounds with exclusive right and bottom edges. Include units and a measurement method when reporting dimensions. Distinguish measured pixels from world dimensions. Document scale, seams, handwork, silhouette, joins, lighting and functional constraints where visible. Write a specific observation for every tile and list outstanding defects, using an empty list when none were observed.

If an expected feature is genuinely absent, set missing to true and supply the actual camera crop showing the empty location. Explain the omission and the required repair. If evidence is unavailable, use unavailable set to true, omit image and rect, and describe the needed shot in note. Such cells remain open. An unseen feature cannot support a claim of absence.

Run the bundled script with Python and Pillow, giving each comparison a fresh directory outside the served atlas. In a prepared city checkout the script is in src.

~~~sh
python src/correspondence.py study.png matches.json Review/Compare01
python src/correspondence.py --verify Review/Compare01
~~~

Inspect pair.jpg for the full study and complete cameras. Check contact.jpg for all selected locations, rows/1.jpg through rows/3.jpg for continuity and grid/A1.jpg through grid/D3.jpg for individual enlarged pairs. Read the native-resolution tiles in reference and actual when resolving small details. The report.md article records notes, defects and measured values. The manifest.json record links each assignment to source paths, exact pixel bounds, saved tiles and SHA-256 hashes. The sources directory preserves original bytes. The files.sha256 list checks the archived contents. Preserve the digest list separately when moving the evidence.

Record findings against the actual captures in the field register. Attach measurements and unresolved defects to the appropriate camera. The tool documents assignments only. A completed grid grants no approval. Check each repair from the matching angles, retain earlier failures and repeat in a new directory. Use grid-pairs.sh only as an auxiliary check of already aligned views.
