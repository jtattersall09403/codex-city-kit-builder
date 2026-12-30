"""Additional internal review cameras, outside the page's limit of eight."""
import json
import shutil
import subprocess
import sys
from pathlib import Path

folder = Path('work/explore/show-velothi')
source, name = sys.argv[1:]
out = folder/name
out.mkdir(exist_ok=True)
for f in (folder/source).glob("*.bin"):
    shutil.copyfile(f, out/f.name)
scene = json.loads((folder/source/"scene.json").read_text())
scene["id"] = name
def local(p, room):
    return p if room else [v-c for v,c in zip(p,scene["origin"])]


scene["views"] = [dict(name=k, room=r, eye=local(e,r), look=local(t,r), lens=lens, hour=None)
                  for k, r, e, t, lens in json.loads(Path(__file__).with_name("review.json").read_text())[name]]
(out/"scene.json").write_text(json.dumps(scene))
subprocess.run(["node", "viewer/explorer/shoot.js", str(folder.absolute()), name, "pictures"], check=True)
