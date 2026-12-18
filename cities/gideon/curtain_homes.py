"""Occupied curtain runs from wallhomes.json. Call after every numbered house.

Door slots stay host/entry.1. curtain.json holds the wall face, the tower and
gate keep-outs with 0.06 m of air and the porch depth. curtain-walk.json roofs
a rear service walk from a house back to the wall. Operators live in the kits.
"""
import json
from pathlib import Path
from fabric import site_plan
import backing,curtain_band

def guards(scene):
 # Packed tower collision is 5.64 m square. The gate passage is 9.6 by 6.14 m.
 return backing.guards(scene,site_plan('curtain.json')['guards'])

def place(lib,at,scene,homes,reserve):
 specs=site_plan('wallhomes.json')
 if scene is None or not specs:return []
 closed,doc=curtain_band.seat(lib,at,scene,specs,homes,reserve,guards(scene),site_plan('curtain.json')['porch'])
 Path('survey/wallhomes.json').write_text(json.dumps(doc,indent=1,default=float))
 return closed

def shelter(lib,at,scene,homes):
 specs=site_plan('curtain-walk.json')
 if scene is None or not specs:return []
 records=backing.shelter(lib,at,scene,homes,specs,site_plan('curtain.json')['wall'],guards(scene))
 Path('survey/curtain-walk.json').write_text(json.dumps(records,indent=1,default=float))
 print('Curtain walk roofs',len(records),'cover m2',round(sum(r['coverage'] for r in records),2),flush=True)
 return records
