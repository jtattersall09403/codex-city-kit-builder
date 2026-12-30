import sys; sys.path[:0]=['cities/show-kothringi']
import scenes, site_
for s in scenes.build(): pass
for k,m in site_.PIECES.items():
    if m.count>(40000 if site_.META[k].get('big') else 6000): print(k,m.count,site_.META[k])
