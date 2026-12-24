"""python cities/ysan/count.py     Each piece's triangles, sheets, bounds and solids."""
import models

for k, m in models.pieces().items():
    lo, hi = m.bounds()
    print(f"{k:12}{m.count:7}{len(m.parts):4}  {lo.round(2)} {hi.round(2)}  {len(m.boxes)} boxes {len(m.hulls)} hulls")
