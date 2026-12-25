"""Stage complete isolated check from stock through readback, archives and views."""
from pathlib import Path
import sys,json,runpy,importlib
from argparse import ArgumentParser
from hashlib import sha256
p=ArgumentParser()
for name in ('root','destination','probes','maps','writer'):
    p.add_argument(name,type=Path)
p.add_argument('version')
a=p.parse_args()
here=Path(__file__).resolve().parent
import stress
a.destination.mkdir(parents=True,exist_ok=False)
stress.test(a.destination/"stress.json")
module=importlib.import_module(a.version)
sys.modules['dres_tally']=module
sys.argv=['patch_probe.py',str(a.root),str(a.destination),a.version]
runpy.run_path(str(here/'patch_probe.py'),run_name='__main__')
sys.argv=['replay.py',str(a.destination/'standalone'),str(a.maps),str(a.writer)]
runpy.run_path(str(here/'replay.py'),run_name='__main__')
sys.argv=['nif_edges.py',str(a.destination/'standalone'),str(a.destination/'nif-edges.json')]
runpy.run_path(str(here/'nif_edges.py'),run_name='__main__')
import confirm
for profile in ('game','source'):
    report=confirm.confirm(a.destination/profile,a.probes/(profile+'.json'))
    (a.destination/(profile+'-pixels.json')).write_text(json.dumps(report,indent=1)+'\n')
