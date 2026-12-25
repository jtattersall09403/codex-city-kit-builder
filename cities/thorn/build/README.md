# Thorn, built

The exterior of the city as real light pieces. Everything here runs in seconds on NumPy; renders use Blender's Python module.

| File | Owns |
| --- | --- |
| `ground.py` | The street level field G(x, y) and the ground outside the curtain |
| `plan.py` | Buildings, lots, floors, doors. Writes `../buildings.json` |
| `skins.py`, `paint.py` | The shared sheets: tile sizes, atlas cells, trim strips, and their painting |
| `shell.py` | House shells by building tradition |
| `walls.py`, `landmarks.py`, `harbour.py`, `streets.py`, `props.py` | Curtain and gates, civic buildings, waterfront, paving, hung and standing pieces |
| `scene.py` | Assembles the place and renders named views |
| `export.py`, `budget.py`, `walk.py` | Game files, measured cost, walking proof |

~~~sh
python -m pip install numpy scipy shapely Pillow contourpy mapbox_earcut bpy
cd cities/thorn/build
python plan.py                                   # buildings.json
python scene.py Overview Market --out /tmp/thorn # renders
~~~

Shared operators (meshes, openings, roofs, rendering) live in `kits/core/lite` and carry no Thorn shapes.
