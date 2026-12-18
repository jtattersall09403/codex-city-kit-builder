"""Create an ungraded plans/work.json for a new place. Refine the tasks before review."""
import argparse
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from review import work


def starter(place):
    place = place.strip()
    if not place or not place.isprintable():
        raise ValueError("Supply a nonempty, single-line place name")
    levels = {"1": "Physical materials and pieces", "2": "Modular kits", "3": place}
    items = []

    def task(key, title, area, finding, action, accept, *requires):
        level = int(key[1])
        items.append(dict(id=key, level=level, title=title,
                          area=f"{place} · {area}" if level == 3 else area,
                          finding=finding, next=action, accept=accept,
                          status="queued" if level == 1 else "paused",
                          requires=list(requires), gates=[], tested=False, evidence=[], links=[]))

    task("L1-01", "Define the construction families", "Cultural references and scale",
         "The physical vocabulary needs a measured basis.",
         "Map each source feature and inferred counterpart to a builder, period, material, joint and dimension.",
         "Dated references and scaled samples account for each indoor and outdoor family. Assumptions are labelled.")
    task("L1-02", "Shape the stock and its contact surfaces", "Profiles, joints and wear",
         "Exposed edges and bearing faces need separate treatment.",
         "Build size extremes and compare close and distant grey views under raking light. Measure fit in millimetres.",
         "Edges retain their intended profiles, joints seat correctly and every exposed seam has a recorded check.",
         "L1-01")
    task("L1-03", "Check the material response", "Finishes, markings and vegetation",
         "Scale, wear and light response need verification on actual pieces.",
         "Compare textured samples with references across varied light, weathering and distances. Test cutouts on both sides where used.",
         "Grain, joints and relief agree in scale and direction. Compressed maps and distant mips preserve markings and silhouettes.",
         "L1-01")
    task("L1-04", "Verify the game stock", "Export and collision",
         "The target format and cost limits need measured trials.",
         "Export every family at near and far detail. Read back visual and collision geometry, materials and resource paths.",
         "Matched master and game views retain the character of each variant. Recorded shape, triangle and collision costs meet the agreed limits.",
         "L1-02", "L1-03")
    task("L2-01", "Exercise the building grammar", "Shells, corners and returns",
         "The kit needs compatible joints across legal variations.",
         "Assemble minimum and maximum spans, mirrored corners, backs, openings and roof returns. Measure support and clearance.",
         "Each supported combination closes cleanly, preserves contact and rejects invalid dimensions.",
         "L1-04")
    task("L2-02", "Pair enclosed and open spaces", "Rooms and circulation",
         "Building interfaces need continuous usable space.",
         "Fit entrances, windows, levels and service areas to their hosts. Test door travel, stairs, headroom and actor reservations.",
         "Openings match both sides. Usable spaces and transitions remain clear at each permitted size and orientation.",
         "L2-01")
    task("L2-03", "Prove reuse on another site", "Ground, routes and infrastructure",
         "Assemblies need a second setting with different boundaries.",
         "Vary grade, rotation and footprint. Exercise paths, drainage, permanent fittings and any crossings or landings.",
         "Two distinct plans use the shared rules without local mesh repairs. Surfaces meet, routes stay clear and variations read in matched views.",
         "L2-01", "L2-02")
    task("L3-01", "Reconcile the site plan", "Survey and history",
         "The plan needs a named inventory and evidence for its spatial decisions.",
         "Align survey anchors, boundaries and source views. Assign dates, builders, occupants, services and review cameras.",
         "Every required place and route has a stable identifier, measured location, purpose and reference or documented inference.",
         "L2-03")
    task("L3-02", "Review every installation", "Buildings, rooms and public ground",
         "Local character and fit need checks in context.",
         "Inspect each named front, return, room and open space from high and low views. Compare silhouettes, lighting, ground and fixed details.",
         "The register covers every placement. Matched images and measurements account for gaps, repetitions, historical layers and departures from sources.",
         "L3-01")
    task("L3-03", "Verify complete journeys", "Access and services",
         "Route endpoints and transitions need two-way tests.",
         "Trace each approach and return with actor and follower clearances. Check every entrance, arrival and reserved interaction space.",
         "All intended destinations connect on the delivered collision. Visual and physical obstructions and deliberate restrictions are documented.",
         "L3-01")
    task("L3-04", "Check the installed settlement", "Runtime and handoff",
         "The playable build and retained evidence need independent verification.",
         "Install into a clean target. Compare references in motion, measure performance, verify paths and audit the review archive.",
         "The release inventory matches the survey. Runtime checks meet the brief and retained evidence identifies the tested revision and outstanding work.",
         "L3-02", "L3-03")
    return dict(schema=1, levels=levels, items=items)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--out", type=Path, required=True, help="New file, typically SITE/plans/work.json")
    cli.add_argument("--place", required=True, help="Display name for the settlement")
    args = cli.parse_args()
    try:
        doc = starter(args.place)
        work.analyse(doc, args.out.parent.parent)
        data = json.dumps(doc, ensure_ascii=False, indent=2) + "\n"
        args.out.parent.mkdir(parents=True, exist_ok=True)
        with args.out.open("x", encoding="utf-8") as file:
            file.write(data)
    except (ValueError, OSError) as exc:
        cli.error(str(exc))
    print(f"Created {args.out} with {len(doc['items'])} ungraded items")


if __name__ == "__main__":
    main()
