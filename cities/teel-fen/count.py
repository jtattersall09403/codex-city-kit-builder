"""python cities/teel-fen/count.py     Each piece's triangles, sheets, bounds and solids; then what the brief limits, and what the whole outside costs."""
import models
import plan

LIMIT = dict(Last=17000, LastFaced=17000, Beast=40000, House=40000, Mouth=16000)

if __name__ == "__main__":
    P = models.pieces()
    for k, m in P.items():
        lo, hi = m.bounds()
        most = LIMIT.get(k, 7200 if k.startswith("Figure") else 9999)
        print(f"{k:12}{m.count:7}{len(m.parts):4}  {lo.round(2)} {hi.round(2)}  {len(m.boxes)} boxes {len(m.hulls)} hulls", "" if m.count < most else f"  OVER {most}")
    R = [r[0] for r in plan.seated()]
    print(len(R), "placed,", sum(P[k].count for k in R), "triangles,", sum(len(P[k].parts) for k in R), "draws;  far:", {k: m.count for k, m in models.far().items()})
