#!/bin/sh
# Export only what differs between this checkout and a built city, into a folder of its own.
#   tools/change.sh work/Gideon work/change/<name> [PIECE,PIECE*...]
# The built city's stage is copied (what a link points to, never the link, or the run would write over the built city), this checkout's code laid over it, and tools/changed.py run there.
set -eu
root=$(cd "$(dirname "$0")/.." && pwd); built=$(cd "$1" && pwd); to=$2; shift 2
mkdir -p "$to/atlas" "$to/Data" "$to/Review"; to=$(cd "$to" && pwd)
cp -rL "$built/src" "$built/survey" "$built/plans" "$built/sources.json" "$to/"; ln -sfn "$built/materials" "$to/materials"
python3 - "$root" "$to" "${CITY_SITE:-$root/cities/gideon}" <<'P'
import json,shutil,sys
from pathlib import Path
root,to,site=map(Path,sys.argv[1:])
for name,source in json.loads((to/'sources.json').read_text()).items():
    if (root/source).is_file():shutil.copyfile(root/source,to/'src'/name)
# A source file written since that build.
for folder in {(root/source).parent for source in json.loads((to/'sources.json').read_text()).values() if source.endswith('.py') and not source.startswith('tools/')}|{site}:
    for f in folder.glob('*.py'):
        if not (to/'src'/f.name).exists():shutil.copyfile(f,to/'src'/f.name)
for f in site.glob('*.json'):shutil.copyfile(f,to/('survey' if f.name in ('plan.json','views.json') else 'plans')/f.name)
shutil.copytree(root/'kits/core/lite',to/'src/lite',dirs_exist_ok=True,ignore=shutil.ignore_patterns('__pycache__'))
P
cd "$to"
# In the world the South Watch and Castle Giovesse stand where the project has them, not where the plan drew them, and the roads to them follow.
# An export without that has road floors beside their own walls. PROJECT_SITE= (empty) asks for the plan's own places.
if [ -f "$built/../project/newworld/story/data/db/place.jsonl" ]; then ARGONIA=$(cd "$built/../project" && pwd -P); export ARGONIA PROJECT_SITE=${PROJECT_SITE-1}; fi
[ -n "${PROJECT_SITE:-}" ] && echo "places of the world" || echo "NOT FOR THE GAME: places of the plan alone (no project beside $built, or PROJECT_SITE is empty)" >&2
OPENBLAS_NUM_THREADS=1 CITY_SITE=${CITY_SITE:-$root/cities/gideon} PYTHONPATH="$built/../project" python "$root/tools/changed.py" "$built" "$@"
# The leaf cards' own sheet is made with the pieces that use it: a change that brings the cards into a city built without them has no other maker.
python3 - <<'P'
import re,sys
from pathlib import Path
want={m.decode().lower() for f in Path('Data').rglob('*.nif') for m in re.findall(rb'([a-z0-9]+)_?n?\.dds',f.read_bytes(),re.I)}
if 'leafcards' in want:
    sys.path[:0]=['src']
    import finish
    finish.profiles.setdefault('leafcards',finish.profiles['leaf'])
    import dds
    for normal in (False,True):dds.emit('leafcards',normal)
P
