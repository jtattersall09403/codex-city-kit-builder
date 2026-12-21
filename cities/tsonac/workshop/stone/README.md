# Arnesian dressed stone · second trial

| Near | Geometry | Forced mid |
| --- | --- | --- |
| ![Painted lintel](revised/near.jpg) | ![Same camera in grey](revised/grey.jpg) | ![Same camera at mid](revised/mid.jpg) |

[First cut and reference](../review01/) · [Worked face](revised/detail.jpg) · [Carved face in grey](revised/detail-grey.jpg) · [Coping](revised/top.jpg) · [Rear bearing](revised/reverse.jpg) · [Soffit](revised/underside.jpg) · [Measurements](revised/report.json)

## What changed

The [stock](../../../../kits/arnesian/stone.py) has separate pier and cornice builders with local fronts facing −Y. Width, depth and height are in metres. The test span measures 3.60 m. The shaft centres are 2.76 m apart. The nominal 2.42 m pier bed seats the lintel 2 mm below the datum, with another 6 mm of concealed overlap in the upper course. The foot and capital project 70 mm on each side. The 972 mm head has a single load beam with a recessed back, three coloured facing stones and five individually worked coping stones. The lip extends 101 mm beyond the coloured ground.

The [trial](trial.py) applies four local stone losses to the camera specimen. The underlying builders accept wear, seed and bare or painted surfaces. The second cut places one pale stone under each crest. The dark rings, course bevels and two red steps remain at mid. The green tesserae collapse into a continuous band there. The terraced red and green courses carry no occupancy or faction information.

This uses the shared dressed beam, bearing and weathering tools, the Thorn material bake and its existing Tsonac deposit recipe. Mineral vertex colours reuse freestone maps. The other map pairs are basalt and patina. The offline renderer uses packed game geometry with the deposit and pigment colours interpolated from quantised vertices.

## Measured scope

| Cut | Triangles per bay | Shapes | NIF bytes | Triangles across 12 placements |
| --- | ---: | ---: | ---: | ---: |
| Source master | 209,054 | — | — | — |
| Near | 8,269 | 5 | 351,415 | 99,228 |
| Mid | 1,144 | 5 | 71,970 | 13,728 |
| Collision | 84 | 7 boxes | Included in near | 1,008 |

Across the surface groups the area-weighted median texture density ranges from 1,021.8 to 1,024.97 texels per metre. The temporary exports preserve positions within 0.001 mm and match every vertex colour byte across 24,807 near and 3,432 mid corners. A second bake reproduced the original six JPEGs byte for byte.

Twelve placements reference 60 visual shapes per cut before culling. These are multiplied static costs. The NIF tests use the shared exporter’s temporary Gideon namespace. The trial creates no placed game records.

The centred passage measures 1.80 m wide, 1.60 m deep and 2.33 m high in the test. The side and top controls move that prism 380 mm right and 250 mm up respectively. Each cut clears the centred prism and hits both controls. Six lines of depth rays at 1 mm vertical intervals sample both stacks up to 3.32 m. All 19,908 rays per cut encounter geometry. This checks visible gaps along the sampled lines. The second span in the [tests](../../../../tests/test_arnesian_stone.py) uses a 4.20 m head, other shaft dimensions and a quarter turn. The suite checks the sockets, clearance, two cuts, seed repeatability and browser pigment interpolation inputs.

## Rebuild

From the repository root, set MATERIALS to the prepared material directory containing index.json and the three colour and normal map pairs. To include SSE readback, set NIF_WRITER to the v3 writer and include the Argonia project providing tools.navmesh on PYTHONPATH. Node runs the optional viewer parity test.

~~~sh
python -B -m unittest discover -s tests -p test_arnesian_stone.py
python -B cities/tsonac/workshop/stone/trial.py "$MATERIALS" --out work/Stone/repeat
~~~

## Still open

The rear shows a broad continuous basalt face designed for a host wall. The soffit has a broad, even highlight. The light stone remains cleaner than the reference. The edges lack its pitted mineral crust and localized lichen. The green band loses individual joints at mid and the eye edges show the lower polygon count. Recheck both returns against enclosing masonry, close the adjoining shop and inspect a moving camera through the occupied passage. The static tests leave engine lighting, compressed textures, collision response, navigation and the installed cost of a complete street open.
