"""Generate and verify only the new 2K interior washes in a fresh directory."""
import json, os, sys
from pathlib import Path
from contextlib import chdir

source = Path(sys.argv[1]).resolve()
dest = Path(sys.argv[2]).resolve()
dest.mkdir(parents=True,exist_ok=False)
for folder in ('materials','atlas','Review'):
    (dest/folder).mkdir()
sys.path[:0] = [str(source/folder) for folder in ('kits/core','kits/materials')]
os.environ['SIZE']='2048'
with chdir(dest):
    from surface_core import N, meta, out
    from dres_wash import recipe
    import finish, native_maps
    scales = json.loads((source/'kits/materials/scales.json').read_text())
    for key in ('dreslime','dresochre'):
        out(*recipe(key,N))
        if meta[key] != scales[key]:
            raise ValueError((key,meta[key],scales[key]))
    Path('materials/index.json').write_text(json.dumps(meta,indent=1)+'\n')
    finish.main()
    native_maps.check()
