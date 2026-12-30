"""python try.py SCENE     Build one scene and its checks only, with the time it took; no pictures."""
import sys, time, place
t = time.time(); sc = place.made(sys.argv[1]); R = sc.refs
print(round(time.time()-t), "s;", sum(sc.models[k].count for k, _, _ in R), "triangles,", sum(len(sc.models[k].parts) for k, _, _ in R), "draws")
print("over:", [(k, m.count, len(m.parts)) for k, m in sc.models.items() if m.count > (40000 if k in sc.big else 6000)], "largest:", sorted(((m.count, k) for k, m in sc.models.items()), reverse=True)[:7])
for r in sc.rooms: print(r.id, r.mesh.count, len(r.mesh.parts), place.checked(place.record(sc, r)).strip())
for y in getattr(sc, "yards", ()): print(y.id, place.checked(place.record_yard(sc, y)).strip())
place.door_rows(sc)
