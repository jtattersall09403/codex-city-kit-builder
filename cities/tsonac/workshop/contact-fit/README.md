# L1-04 · Collision along the carved head

[Measurements](report.json) · [Original transfer](../budget/weathered.json) · [Unchanged visual cuts](../patina/) · [Market assembly](../returns/)

Of the 1,528 front rays hitting collision more than 100 mm before the weathered near surface, 1,368 first struck the same box. Box 14 covered the full width and depth of the underside, including the recessed score. The median lead of all 1,528 projected onto the first collision face normal was 14.708 mm. The front view sees these faces at a shallow angle.

The [optional fit](../../../../kits/arnesian/contact_fit.py) follows the two lands, the two solid seats and three strips across the score. It also moves the necking transition down 6 mm, trims projecting pier courses by 1.5 mm per side and raises the projecting coping’s underside by 16 mm. The straight shafts retain their width. Use `contact_fit.fitted(probe.fixture)` for the whole bay or `contact_fit.fitted(stone.cornice)(f, length=4.2, weathered=True)` for an individual weathered head. The previous fixtures still build the original collision. Fitted heads shorter than 2.08 m retain a flat underside.

## SE readback

Each pair shows the original and fitted result. Early and late columns count rays with a first-hit difference over 100 mm among rays hitting both surfaces. The two silhouette columns count rays hitting only one surface. The same five 880 × 660 cameras were also checked on the packed meshes.

| Camera | Early | Late | Collision alone | Near alone | Absolute p95 in mm |
|---|---:|---:|---:|---:|---:|
| Front | 1,528 → 107 | 4 → 8 | 3,682 → 3,214 | 22 → 56 | 32.793 → 32.501 |
| Detail | 1,260 → 472 | 1 → 86 | 5,823 → 5,174 | 28 → 69 | 39.089 → 35.292 |
| Rear | 594 → 142 | 0 → 0 | 5,846 → 5,416 | 31 → 44 | 41.713 → 25.818 |
| Underside | 708 → 546 | 5 → 51 | 7,496 → 6,372 | 17 → 38 | 55.514 → 53.042 |
| Top | 1,163 → 315 | 0 → 12 | 4,124 → 3,739 | 2 → 7 | 42.705 → 41.482 |

A second check sampled 50,960 vertical rays from 1.60 m on a 5 mm grid beneath the head. Mean absolute error fell from 12.265 to 3.942 mm and p95 from 41.621 to 12.163 mm. Maximum early contact fell from 45.893 to 32.068 mm. Maximum late contact rose from 3.361 to 10.435 mm. Most residual early underside hits are on pier courses, with 467 on boxes 6, 9 and 10. Late hits and exposed visual edges increased. Check sliding and shoulder contact at the capitals in the running game.

The centred 1.80 × 1.60 × 2.33 m passage stayed clear, both displaced controls hit and all 19,908 rays through the stacks met collision. With the fitted front inserted into the nine-placement source assembly, all four route sweeps cleared and all three controls hit. Minimum overlap was 40 mm at pier returns, 26 mm at the lintel back and 11.5 mm at footings. Both packed and decoded front variants used the same neighbouring source hulls. Removing one shaft caused 4,785 missed rays. Removing the centre strip produced a 159.435 mm late contact in the packed check.

The shared near NIF grows from 324,991 to 325,807 bytes. Collision grows from 17 to 23 boxes, or 204 to 276 triangles per placement. Twelve references add 864 collision triangles. The maximum fitted box corner error is 0.000129 mm. Both visual streams, their decoded corner records, the sockets and the full mid NIF match the previous cuts. Near and mid retain 7,953 and 1,452 triangles respectively and five shapes each. The report records separate hashes for the two in-memory Tsonac material bindings. All NIFs generated here are temporary.

## Reproduction

From the repository root use the [transfer environment](../budget/) and the [weathered material set](../patina/). The audit rebuilds and checks the original NIF digests and camera counts before accepting the fit.

~~~sh
python -B cities/tsonac/workshop/contact-fit/audit.py "$PATINA_MATERIALS" cities/tsonac/workshop/contact-fit/report.json
python -B -m unittest discover -s tests -p test_arnesian_contact_fit.py
~~~
