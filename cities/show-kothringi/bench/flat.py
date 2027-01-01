import sys; sys.path[:0]=['cities/show-kothringi']
import scenes, site_, numpy as np
scenes.build()
for k,m in site_.PIECES.items():
    for h in m.hulls:
        h=np.asarray(h,float); s=np.linalg.svd(h-h.mean(0),compute_uv=False)
        if s[-1]<1e-3: print(k,h.shape,s); break
