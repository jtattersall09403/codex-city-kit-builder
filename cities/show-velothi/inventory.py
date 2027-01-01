"""Check the contents of the Velothi export before sending it to the public branch."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "tools"))
import export


def check():
    draft = HERE / "draft"
    bases = json.loads((draft / "bases.json").read_text())
    far = json.loads((draft / "lod/lod.json").read_text())
    sheets = json.loads((HERE / "materials.json").read_text())
    expected = {"meshes/" + row["model"].replace("\\", "/") for row in bases.values()}
    expected.update("LOD/meshes/" + row["lod"].replace("\\", "/") for row in far)
    # Strip assignments describe UV ranges within existing sheets.
    sheets.pop("strips", None)
    sheets.pop("plain", None)  # Declared exceptions are notes, never textures.
    for name in sheets:
        maps = [".dds", "_n.dds"]
        if name in ("VsLamp", "VsHide"):
            maps.append("_g.dds")
        expected.update(f"textures/Argonia/Velothi/{name}{suffix}" for suffix in maps)
    actual = export.files(draft / "Data")
    if expected != set(actual):
        raise ValueError(dict(missing=sorted(expected-set(actual)), extra=sorted(set(actual)-expected)))
    for name in expected:
        if not name.startswith(("meshes/Argonia/Velothi/ARGVs", "LOD/meshes/Argonia/Velothi/ARGVs",
                                "textures/Argonia/Velothi/Vs")):
            raise ValueError(name)
    print(len(bases), "models,", len(far), "far,", len(expected)-len(bases)-len(far),
          "texture files,", sum(r["bytes"] for r in actual.values()), "bytes")


if __name__ == "__main__":
    check()
