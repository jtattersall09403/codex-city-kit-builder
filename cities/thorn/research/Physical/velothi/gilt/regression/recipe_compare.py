import hashlib,runpy,json,pathlib,sys
import numpy as np
import surface_core
def digest(obj):
 if isinstance(obj,np.ndarray):
  return [list(obj.shape),str(obj.dtype),hashlib.sha256(obj.tobytes()).hexdigest()]
 return obj
rows={}
def out(key,*args):
 rows[key]=[digest(x) for x in args]
 surface_core.meta[key]=[args[3],args[4]]
surface_core.out=out
path=pathlib.Path(sys.argv[1])
pathlib.Path('materials').mkdir(exist_ok=True)
runpy.run_path(str(path.resolve()))
print(json.dumps({'recipeInputs':rows,'nextRandomDraw':surface_core.rng.random(10).tolist()},indent=1))
