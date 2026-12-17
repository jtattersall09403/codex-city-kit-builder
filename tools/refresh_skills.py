"""Regenerate, validate and copy complete skills atomically from the actual build."""
import os,sys
from tempfile import NamedTemporaryFile
from city import ROOT, OUT, prepare, run
if __name__=='__main__':
    prepare()
    if not (OUT/'inventory.csv').exists():raise SystemExit('Run python tools/city.py build first')
    for name in ['recipes','verify_recipes']:run(sys.executable,'src/'+name+'.py')
    for name in ['build-with-gideon','derive-architecture-kit']:
        for file in ['scripts/study_prompt.py','scripts/correspondence.py','scripts/grid-pairs.sh','SKILL.md']:
            rel='skills/'+name+'/'+file
            dest=ROOT/rel
            dest.parent.mkdir(exist_ok=True,parents=True)
            content=(OUT/rel).read_bytes()
            with NamedTemporaryFile(dir=dest.parent,delete=False) as f:f.write(content)
            os.replace(f.name,dest)
            assert dest.read_bytes()==content
